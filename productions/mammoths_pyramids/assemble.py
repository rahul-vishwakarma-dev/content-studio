# Edit for "Mammoths Were Still Alive When the Great Pyramid Was Built": rendered shots + voice -> the finished Short.
#   python productions/mammoths_pyramids/assemble.py [--preview]     (--preview: allow missing frames, holds the last one)
#   ASSEMBLE_TEST=30,300,700 python productions/mammoths_pyramids/assemble.py   overlays on grey frames only (to /tmp)
# 1. voice sped to TEMPO, cut points = start of each shot's script line (voice/words.json)
# 2. each shot trimmed to its cut length from out/toon3d/<film>/frames/<shot>/
# 3. grade, then 2D overlays: word-group captions (below the faces), date tags, the herd-size chart, end card
# 4. our own synthesized music bed (no third-party audio), ducked under the voice, plus two small accents
# 5. studio/toon3d/tools/finish.py verifies H.264 1080x1920 30 fps, then the audio is muxed in
import json, math, os, subprocess, sys, shutil, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'studio', 'toon3d')); sys.path.insert(0, os.path.join(REPO, 'studio', 'toon3d', 'tools'))
from paths import out_dir
from post_grade import grade

FILM = 'mammoths_pyramids'
TEMPO = 1.10; FPS = 30; W, H = 1080, 1920; SR = 44100
PREVIEW = '--preview' in sys.argv
OUT = out_dir(FILM); FR = os.path.join(OUT, 'frames')
CUT_AT = [('01', None), ('02', 'Not frozen'), ('03', 'Mammoths were shaggy'), ('04', 'On the mainland'), ('05', 'But as the ice'),
          ('06', 'cut off a lonely'), ('07', 'off Siberia. Wrangel'), ('08', 'Fewer than ten'), ('09', 'No people lived'),
          ('10', 'The herd grew'), ('11', 'Meanwhile,'), ('12', 'workers built'), ('13', 'And far to'), ('14', 'Then, about four'),
          ('15', 'Scientists long'), ('16', 'But a 2024'), ('17', 'Something sudden'), ('18', 'Nobody knows'), ('19', 'The first people'),
          ('20', 'So the last'), ('21', 'They shared'), ('22', 'Follow for')]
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
CAP_Y = {s_: 1500 for s_ in ('01', '03', '07', '08', '10', '11', '12', '19', '20', '21')}   # wide shots: under the characters

def text_center(d, y, s, f, fill, stroke=10):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=INK)

def pill(d, y, s, f, bg, fg=WHITE):
    tw = d.textlength(s, font=f); x0 = (W - tw) / 2 - 34; h = f.size + 34
    d.rounded_rectangle((x0, y, x0 + tw + 68, y + h), radius=h // 2, fill=bg, outline=INK, width=6)
    d.text((x0 + 34, y + 12), s, font=f, fill=fg)

def chart(d, k):
    """Shot 16: herd size from the DNA study, drawn in with k 0..1: a crash to < 10, a climb to ~300, flat for ~6,000 years, then a sudden end."""
    x0, x1, y0, y1 = 120, 960, 230, 560
    d.rounded_rectangle((x0 - 40, y0 - 110, x1 + 40, y1 + 90), radius=30, fill=(250, 246, 236), outline=INK, width=6)
    d.text((x0, y0 - 90), 'HERD SIZE (DNA STUDY)', font=SMALL, fill=INK)
    pts = [(0.0, 0.97), (0.06, 0.97), (0.1, 0.25), (0.16, 0.25), (0.2, 0.24), (0.94, 0.24), (0.97, 1.0), (1.0, 1.0)]
    pts = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v) for u, v in pts]
    n = max(2, int(len(pts) * min(1.0, k) + 0.999)); seg_ = pts[:n]
    d.line([(x0, y1), (x1, y1)], fill=(150, 140, 130), width=4)
    if len(seg_) > 1: d.line(seg_, fill=(60, 120, 200), width=12, joint='curve')
    d.text((x0, y1 + 14), 'CUT OFF', font=font(40), fill=INK); tw = d.textlength('~4,000 YRS AGO', font=font(40)); d.text((x1 - tw, y1 + 14), '~4,000 YRS AGO', font=font(40), fill=INK)
    if k > 0.55: d.text((x0 + 330, y0 + 20), 'STABLE  ~300', font=font(46), fill=(40, 110, 60))
    if k > 0.95: d.text((x1 - 150, y0 + 150), 'END', font=font(46), fill=RED)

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
    if shot == '03' and local > 10:
        pill(d, 230, 'MAMMOTH', MID, (122, 74, 44)); pill(d, 360, '= SIZE OF AN ELEPHANT', SMALL, (90, 90, 96))
    if shot == '04': pill(d, 230, '~10,000 YEARS AGO', MID, (40, 110, 150))
    if shot == '04' and local > 20: pill(d, 360, 'MAINLAND SIBERIA', SMALL, (90, 90, 96))
    if shot == '05': pill(d, 230, 'SEAS RISING', MID, (40, 110, 150))
    if shot == '06' and local > 20: pill(d, 230, 'WRANGEL ISLAND', MID, (176, 52, 36))
    if shot == '07': pill(d, 230, 'WRANGEL ISLAND', MID, (176, 52, 36)); pill(d, 360, 'ARCTIC OCEAN', SMALL, (40, 110, 150))
    if shot == '08' and local > 8: pill(d, 230, 'FEWER THAN 10', BIG, (176, 52, 36))
    if shot == '10' and local > 10: pill(d, 230, '~300 MAMMOTHS', MID, (122, 74, 44))
    if shot == '10' and local > 70: pill(d, 360, '+6,000 YEARS', MID, (40, 110, 150))
    if shot == '11' and local > 18: pill(d, 230, 'c. 2600 BC', BIG, (176, 52, 36))
    if shot == '11' and local > 50: pill(d, 400, 'EGYPT', MID, (200, 150, 60))
    if shot == '13': pill(d, 230, 'MEANWHILE, UP NORTH', SMALL, (40, 110, 150))
    if shot == '14': pill(d, 230, '~4,000 YEARS AGO', MID, (40, 110, 150))
    if shot == '16' and local > 12: chart(d, (local - 12) / 75)
    if shot == '19' and local > 30: pill(d, 230, '~400 YEARS TOO LATE', MID, (176, 52, 36))
    if shot == '21': pill(d, 230, 'SAME PLANET, SAME TIME', SMALL, (176, 52, 36))
    if shot == '22':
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
S = starts + [end]; T_VAN = start_of('vanished.') / TEMPO; T_EGY = S[10]; T_TWIST = S[19]
mus = np.zeros(L)
scale = [45, 48, 50, 52, 55, 57, 60, 62]          # A minor pentatonic: our own slow "ice age" riff (Egypt part uses the same notes, brighter)
riff = [0, 2, 3, 4, 3, 2, 1, 2, 4, 5, 4, 3, 2, 3, 1, 0]
beat = 60 / 92
for i in range(int((end + 0.5) / (beat / 2))):
    t0 = i * beat / 2; dark_ = T_VAN - 0.3 < t0 < T_TWIST - 0.2
    if i % 2 == 0 and not (dark_ and i % 4 == 2): mus += pluck(NOTE(scale[riff[(i // 2) % 16]] + 12 + (5 if T_EGY <= t0 < S[12] else 0)), t0, 0.11, 5)
    if i % 4 == 0: mus += drum(t0, 0.15, 85)
    if i % 4 == 3 and not dark_: mus += drum(t0, 0.06, 170, 30)
mus += tone(NOTE(33), 0.05, 0, end + 0.5, (1, 0.4, 0.2), 0.8) + tone(NOTE(40), 0.03, 0, end + 0.5, (1, 0.3), 0.8)
mus += pluck(NOTE(69), T_VAN, 0.22, 2.5) + pluck(NOTE(64), T_VAN + 0.12, 0.18, 2.5) + pluck(NOTE(57), T_VAN + 0.24, 0.16, 2.0)   # "vanished": a falling sting
for k, ch in enumerate([(57, 60, 64), (53, 57, 60), (55, 59, 62), (57, 61, 64)]):                     # the payoff + end: warm chords
    t0 = T_TWIST + k * (end + 0.5 - T_TWIST) / 4
    mus += sum(tone(NOTE(m - 12), 0.03, t0, t0 + (end + 0.5 - T_TWIST) / 4 + 0.3, (1, 0.4, 0.2), 0.3) for m in ch)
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
