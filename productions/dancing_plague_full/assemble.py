# Edit for "The Town That Couldn't Stop Dancing" (dancing plague of 1518): rendered shots + voice -> the finished Short.
#   python productions/dancing_plague/assemble.py [--preview]     (--preview: allow missing frames, holds the last one)
#   ASSEMBLE_TEST=30,300,700 python productions/dancing_plague/assemble.py   overlays on grey frames only (to /tmp)
# 1. voice sped to TEMPO, cut points = start of each shot's script line (voice/words.json)
# 2. each shot trimmed to its cut length from out/toon3d/<film>/frames/<shot>/
# 3. grade, then 2D overlays: word-group captions (below the faces), place/date tag, "30+ DANCERS", "SEPTEMBER", end card
# 4. our own synthesized music bed (no third-party audio), ducked under the voice, plus two small accents
# 5. studio/toon3d/tools/finish.py verifies H.264 1080x1920 30 fps, then the audio is muxed in
import json, math, os, subprocess, sys, shutil, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'studio', 'toon3d')); sys.path.insert(0, os.path.join(REPO, 'studio', 'toon3d', 'tools'))
from paths import out_dir
from post_grade import grade

FILM = 'dancing_plague_full'
TEMPO = 1.08; FPS = 30; W, H = 1080, 1920; SR = 44100
PREVIEW = '--preview' in sys.argv
OUT = out_dir(FILM); FR = os.path.join(OUT, 'frames')
CUT_AT = [('01', None), ('02', 'July, Strasbourg.'), ('03', 'Within days,'), ('04', 'One chronicle'), ('05', "The city's"), ('06', 'Instead, dancers'),
          ('07', 'It only'), ('E1', 'But why'), ('E2', 'The most popular'), ('E3', "One person's"), ('08', 'Follow for')]
words = json.load(open(os.path.join(HERE, 'voice', 'words.json')))
norm = lambda s: s.strip('.,?!:').lower()
def start_of(phrase):
    ws = phrase.split()
    for i in range(len(words) - len(ws) + 1):
        if all(norm(words[i + k][0]) == norm(ws[k]) for k in range(len(ws))): return words[i][1]
    raise SystemExit('phrase not in voice: ' + phrase)

# ---------------------------------------------------------------- 1. cut list (seconds in the sped-up timeline)
starts = [0.0 if p is None else max(0.0, start_of(p) - 0.12) / TEMPO for _, p in CUT_AT]
end = (words[-1][2] + 0.9) / TEMPO
bounds = [round(s * FPS) for s in starts] + [round(end * FPS)]
EDIT = [(CUT_AT[i][0], bounds[i], bounds[i + 1]) for i in range(len(CUT_AT))]
NTOT = bounds[-1]
print('edit:', ', '.join(f'{s} {b - a}f' for s, a, b in EDIT), f'= {NTOT} frames, {NTOT / FPS:.2f} s')

# ---------------------------------------------------------------- 2+3. frames: trim, grade, overlays
FONT = os.path.join(REPO, 'fonts', 'Montserrat-Variable.ttf')
def font(size):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_name('ExtraBold')
    except Exception:
        try: f.set_variation_by_axes([800])
        except Exception: pass
    return f
FONTS = {}; CAP = font(96); BIG = font(118); MID = font(70); SMALL = font(54)
YELLOW = (255, 216, 74); WHITE = (255, 255, 255); INK = (20, 16, 24); RED = (226, 70, 50)

groups, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or w[0][-1] in '.,?!:': groups.append(cur); cur = []
if cur: groups.append(cur)
G = [(g[0][1] / TEMPO, (groups[i + 1][0][1] / TEMPO) if i + 1 < len(groups) else end, g) for i, g in enumerate(groups)]
END_CARD_T = starts[-1]
CAP_Y = {'04': 1420}          # captions over the torsos, below the faces

def text_center(d, y, s, f, fill, stroke=10):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=INK)

def pill(d, y, s, f, bg, fg=WHITE):
    tw = d.textlength(s, font=f); x0 = (W - tw) / 2 - 34; h = f.size + 34
    d.rounded_rectangle((x0, y, x0 + tw + 68, y + h), radius=h // 2, fill=bg, outline=INK, width=6)
    d.text((x0 + 34, y + 12), s, font=f, fill=fg)

def overlay(img, n, shot, local):
    t = n / FPS; d = ImageDraw.Draw(img)
    if t < END_CARD_T:
        for a, b, g in G:
            if a <= t < b:
                toks = [w[0].upper().rstrip(',:') for w in g]; f = CAP
                gap = lambda f: 0.28 * f.size + 22
                while sum(d.textlength(x_, font=f) + gap(f) for x_ in toks) - gap(f) > 990: f = FONTS.setdefault(f.size - 6, font(f.size - 6))
                widths = [d.textlength(x_, font=f) + gap(f) for x_ in toks]
                x = (W - sum(widths) + gap(f)) / 2; y = CAP_Y.get(shot, 1400)
                for (w, tok, wd) in zip(g, toks, widths):
                    on = w[1] / TEMPO <= t < (w[2] / TEMPO + 0.08)
                    d.text((x, y), tok, font=f, fill=YELLOW if on else WHITE, stroke_width=11, stroke_fill=INK); x += wd
                break
    if shot == '01' and local > 4: pill(d, 230, 'STRASBOURG, 1518', MID, (40, 110, 150))
    if shot == '02' and local < 75: pill(d, 230, 'JULY 1518', MID, (40, 110, 150))
    if shot == '02' and local > 162: pill(d, 230, 'DAY 6...', BIG, (176, 52, 36))
    if shot == '03' and local > 8: pill(d, 230, '30+ DANCERS', BIG, (176, 52, 36))
    if shot == '07' and local > 6: pill(d, 230, 'SEPTEMBER', MID, (60, 120, 70))
    if shot == 'E1' and local > 10: pill(d, 230, 'BUT WHY?', BIG, (176, 52, 36))
    if shot == 'E2' and local > 40: pill(d, 230, 'MASS HYSTERIA?', MID, (176, 52, 36))
    if shot == 'E2' and local > 110: pill(d, 330, 'HUNGER + DISEASE', MID, (40, 110, 150))
    if shot == 'E3' and local > 20: pill(d, 230, 'COPIED BY HUNDREDS', MID, (60, 120, 70))
    if shot == '08':
        k = min(1.0, (t - END_CARD_T) / 0.35)
        if k > 0:
            text_center(d, 330, 'FOLLOW', BIG, YELLOW, 12); text_center(d, 470, 'FOR MORE', BIG, WHITE, 12)
            text_center(d, 620, 'TRUE STORIES', MID, WHITE, 8)
    return img

if os.environ.get('ASSEMBLE_TEST'):
    for n in map(int, os.environ['ASSEMBLE_TEST'].split(',')):
        shot, a, b = next(e for e in EDIT if e[1] <= n < e[2])
        overlay(Image.new('RGB', (W, H), (70, 90, 120)), n, shot, n - a).save(f'/tmp/assemble_test_{n}.png')
    sys.exit(0)
EDIT_DIR = os.path.join(OUT, 'edit'); shutil.rmtree(EDIT_DIR, ignore_errors=True); os.makedirs(EDIT_DIR)
missing = 0; n = 0; last = None
for shot, a, b in EDIT:
    for k in range(b - a):
        src = os.path.join(FR, shot, f'{k:04d}.png')
        if not os.path.exists(src):
            missing += 1
            if not PREVIEW: raise SystemExit(f'missing frame {src}')
            src = last
        if src is None: img = Image.new('RGB', (W, H), (8, 8, 16))
        else:
            tmp = os.path.join(EDIT_DIR, '_g.png'); grade(src, tmp); img = Image.open(tmp).convert('RGB'); last = src
        overlay(img, n, shot, k).save(os.path.join(EDIT_DIR, f'{n:04d}.png'), compress_level=1); n += 1
if os.path.exists(os.path.join(EDIT_DIR, '_g.png')): os.remove(os.path.join(EDIT_DIR, '_g.png'))
print('frames', n, 'missing (held)', missing)

# ---------------------------------------------------------------- 4. audio: voice + our own music bed
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(HERE, 'voice', 'voice.mp3'), '-filter:a', f'atempo={TEMPO}',
                      '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], check=True, capture_output=True).stdout
voice = np.frombuffer(raw, dtype=np.float32).astype(np.float64); L = int(NTOT / FPS * SR) + SR
voice = np.pad(voice, (0, max(0, L - len(voice))))[:L]; voice = voice / (np.abs(voice).max() + 1e-9) * 0.89
tt = np.arange(L) / SR
def env(t0, t1, fade=0.4): return np.clip((tt - t0) / fade, 0, 1) * np.clip((t1 - tt) / fade, 0, 1)
def tone(f, amp, t0, t1, harm=(1, 0.5, 0.25), fade=0.6):
    s = sum(a / (i + 1) * np.sin(2 * np.pi * f * (i + 1) * tt) for i, a in enumerate(harm)); return amp * s * env(t0, t1, fade)
def pluck(f, t0, amp=0.25, dec=6.0):
    out = np.zeros(L); i0 = int(t0 * SR); n_ = min(L - i0, int(1.2 * SR))
    if n_ <= 0: return out
    x = np.arange(n_) / SR; out[i0:i0 + n_] = amp * np.exp(-x * dec) * (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(4 * np.pi * f * x) + 0.1 * np.sin(6 * np.pi * f * x)); return out
def drum(t0, amp=0.2, f=110, dec=18):
    out = np.zeros(L); i0 = int(t0 * SR); n_ = min(L - i0, int(0.4 * SR))
    if n_ <= 0: return out
    x = np.arange(n_) / SR; rng = np.random.default_rng(int(t0 * 1000))
    out[i0:i0 + n_] = amp * np.exp(-x * dec) * (np.sin(2 * np.pi * f * x * (1 + 0.5 * np.exp(-x * 30))) + 0.3 * rng.standard_normal(n_) * np.exp(-x * 40)); return out
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
S = starts + [end]; T_FIX = S[4]; T_FALL = S[5]; T_SHRINE = S[6]
mus = np.zeros(L)
scale = [62, 64, 66, 67, 69, 71, 73, 74, 76]        # D major: our own little jig (6/8 feel)
riff = [0, 2, 4, 2, 4, 5, 4, 2, 1, 3, 5, 3, 4, 2, 1, 0, 0, 2, 4, 7, 6, 4, 5, 3, 2, 4, 3, 1, 2, 0, 1, 0]
step = 60 / 138 / 1.5
t0 = 0.0; i = 0
while t0 < T_SHRINE:
    slow = 1.0 + 0.9 * max(0.0, (t0 - T_FALL) / max(0.5, T_SHRINE - T_FALL))   # the tune winds down as they collapse
    amp = 0.12 * (1.0 if t0 < T_FALL else max(0.0, 1 - (t0 - T_FALL) / (T_SHRINE - T_FALL)))
    mus += pluck(NOTE(scale[riff[i % 32]] + 12), t0, amp, 7)
    if i % 3 == 0: mus += drum(t0, 0.15 * amp / 0.12, 100)
    if i % 6 == 4: mus += drum(t0, 0.06 * amp / 0.12, 190, 30)
    t0 += step * slow; i += 1
mus += tone(NOTE(50), 0.04, 0, T_SHRINE + 0.3, (1, 0.4, 0.2), 0.8) + tone(NOTE(57), 0.025, 0, T_SHRINE + 0.3, (1, 0.3), 0.8)
mus += pluck(NOTE(86), T_FIX + 0.4, 0.18, 3) + pluck(NOTE(81), T_FIX + 0.48, 0.14, 3)          # "fix?": a bright ting
x = np.arange(int(0.6 * SR)) / SR; i0 = int((T_FALL + 1.3) * SR)                                     # collapse: falling slide
if i0 + len(x) < L: mus[i0:i0 + len(x)] += 0.2 * np.exp(-x * 4) * np.sin(2 * np.pi * np.cumsum(700 - 500 * x / 0.6) / SR)
for k, ch in enumerate([(62, 66, 69), (67, 71, 74), (62, 66, 69)]):                                  # shrine + end: calm chords
    a_ = T_SHRINE + k * (end + 0.5 - T_SHRINE) / 3
    mus += sum(tone(NOTE(m - 12), 0.03, a_, a_ + (end + 0.5 - T_SHRINE) / 3 + 0.3, (1, 0.4, 0.2), 0.3) for m in ch)
mus *= env(0, NTOT / FPS + 0.2, 0.05)
ve = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / (0.15 * SR), 'same'); duck = 1 - 0.55 * np.clip(ve / 0.08, 0, 1)
mix = voice + mus / (np.abs(mus).max() + 1e-9) * 0.30 * duck
mix = mix / max(1.0, np.abs(mix).max() / 0.95)
mix_p = os.path.join(OUT, 'mix.wav')
with wave.open(mix_p, 'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((np.clip(mix[:int(NTOT / FPS * SR)], -1, 1) * 32767).astype('<i2').tobytes())

# ---------------------------------------------------------------- 5. encode + verify, then mux
silent = os.path.join(OUT, f'{FILM}_video_only.mp4')
cuts = ','.join(str(a) for _, a, _ in EDIT[1:])
subprocess.run([sys.executable, os.path.join(REPO, 'studio', 'toon3d', 'tools', 'finish.py'), EDIT_DIR, silent, '--no-grade', '--cuts', cuts], check=True)
final = os.path.join(OUT, f'{FILM}_1080x1920_30fps' + ('_PREVIEW' if PREVIEW and missing else '') + '.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', mix_p, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                '-movflags', '+faststart', final], check=True)
print('FINAL', final)
