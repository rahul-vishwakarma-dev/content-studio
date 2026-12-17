# Terracotta Army (complete-story remake) edit: rendered shots + voice -> the finished Short.
#   python productions/terracotta_tomb/assemble.py [--preview]      (--preview: allow missing frames, holds the last one)
#   UPTO=352 python productions/terracotta_tomb/assemble.py --preview   (only the first 352 edit frames)
# 1. voice sped to TEMPO (natural Shorts pace), cut points = start of each shot's script line (voice/words.json)
# 2. each shot trimmed to its cut length from out/toon3d/terracotta_tomb/frames/<shot>/
# 3. grade (bloom + vignette), then 2D overlays: word-group captions, month counter (06), end-card text (12)
# 4. our own synthesized music bed (no third-party audio), ducked under the voice
# 5. studio/toon3d/tools/finish.py verifies H.264 1080x1920 30 fps + frame QA, then the audio is muxed in
import json, math, os, subprocess, sys, shutil
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'studio', 'toon3d')); sys.path.insert(0, os.path.join(REPO, 'studio', 'toon3d', 'tools'))
from paths import out_dir
from post_grade import grade

TEMPO = 1.08; FPS = 30; W, H = 1080, 1920; SR = 44100
PREVIEW = '--preview' in sys.argv
OUT = out_dir('terracotta_tomb'); FR = os.path.join(OUT, 'frames')
CUT_AT = [('01', None), ('02', 'Instead of'), ('02b', 'Life-size.'), ('03', 'Then another.'), ('04', 'Today we'), ('E1', 'But who'),
          ('E1b', 'Over two'), ('E2', 'As he'), ('05', 'And he had'), ('06', 'Every soldier'), ('M1', 'But the army'), ('M1b', 'About a mile'),
          ('T1', 'An ancient'), ('T1b', 'and crossbows'), ('S1', 'Scientists tested'), ('11', 'And to this'), ('08', 'Follow for')]
words = json.load(open(os.path.join(HERE, 'voice', 'words.json')))
norm = lambda s: s.strip('.,?!').lower()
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
UPTO = int(os.environ.get('UPTO', 0))   # preview of the opening only: keep the first UPTO edit frames
if UPTO: EDIT = [(s, a, min(b, UPTO)) for s, a, b in EDIT if a < UPTO]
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
FONTS = {}; CAP = font(96); BIG = font(118); MID = font(70); HUGE = font(190); SMALL = font(54)
YELLOW = (255, 216, 74); WHITE = (255, 255, 255); INK = (20, 16, 24)

# caption groups: up to 3 words, break after punctuation; shown from the group's first word to the next group's
groups, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or w[0][-1] in '.,?!': groups.append(cur); cur = []
if cur: groups.append(cur)
G = [(g[0][1] / TEMPO, (groups[i + 1][0][1] / TEMPO) if i + 1 < len(groups) else end, g) for i, g in enumerate(groups)]
END_CARD_T = starts[-1]

# captions sit below the faces: space shots mid-frame, character shots over the torsos (above the Shorts UI zone ~1540)
# captions sit below the faces (characters' heads are in the upper-middle of every frame)
CAP_Y = {'01': 1400, '02': 1450, '02b': 1450, '03': 1450, '04': 1400, 'E1': 1450, 'E1b': 1450, 'E2': 1480, '05': 1450, '06': 1450,
         'M1': 1400, 'M1b': 1400, 'T1': 1400, 'T1b': 1400, 'S1': 1480, '11': 1450}

def text_center(d, y, s, f, fill, stroke=10):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=INK)

def overlay(img, n, shot, local):
    t = n / FPS; d = ImageDraw.Draw(img)
    if t < END_CARD_T:
        for a, b, g in G:
            if a <= t < b:
                toks = [w[0].upper().rstrip(',') for w in g]; f = CAP
                gap = lambda f: 0.28 * f.size + 22          # word gap clears the 11 px ink stroke on both words
                while sum(d.textlength(x_, font=f) + gap(f) for x_ in toks) - gap(f) > 990: f = FONTS.setdefault(f.size - 6, font(f.size - 6))
                widths = [d.textlength(x_, font=f) + gap(f) for x_ in toks]
                x = (W - sum(widths) + gap(f)) / 2; y = CAP_Y.get(shot, 1400)
                for (w, tok, wd) in zip(g, toks, widths):
                    on = w[1] / TEMPO <= t < (w[2] / TEMPO + 0.08)
                    d.text((x, y), tok, font=f, fill=YELLOW if on else WHITE, stroke_width=11, stroke_fill=INK); x += wd
                break
    sh = dict((e[0], e) for e in EDIT)
    def since(name): return (n - sh[name][1]) / FPS if name in sh else -1
    lt = local / FPS
    if shot == '01' and 0.3 < lt:
        k = min(1.0, (lt - 0.3) / 0.25); text_center(d, 300 - int(40 * (1 - k)), '1974', HUGE, YELLOW, 14)
    if shot == '04':
        u = min(1.0, lt / 1.6); v = int(round(8000 * (u * u * (3 - 2 * u)) / 100.0) * 100)
        text_center(d, 250, f'{v:,}' + ('+' if u >= 1 else ''), HUGE, YELLOW, 14); text_center(d, 450, 'SOLDIERS', MID, WHITE, 8)
    if shot == 'E1' and lt > 1.4:
        text_center(d, 230, 'QIN SHI HUANG', BIG, YELLOW, 12); text_center(d, 380, 'FIRST EMPEROR OF CHINA', SMALL, WHITE, 7)
    if shot == 'E1b' and lt > 3.6: text_center(d, 250, '221 BC', BIG, YELLOW, 12)
    if shot == 'E2' and lt > 0.5: text_center(d, 230, 'ELIXIR OF LIFE?', MID, YELLOW, 8)
    if shot == '05' and lt > 0.4: text_center(d, 250, '210 BC', BIG, YELLOW, 12)
    if shot == 'M1b' and lt > 1.0: text_center(d, 250, '1.5 KM AWAY', BIG, YELLOW, 12)
    if shot == 'T1' and lt > 0.3: text_center(d, 230, "HISTORIAN'S ACCOUNT", SMALL, WHITE, 7)
    if shot == 'S1' and lt > 3.0: text_center(d, 230, 'MERCURY: HIGH', BIG, YELLOW, 12)
    if shot == '11' and lt > 1.0: text_center(d, 230, 'STILL SEALED', BIG, YELLOW, 12)
    if shot == '08':
        k = min(1.0, (t - END_CARD_T) / 0.35)
        if k > 0:
            text_center(d, 1150, 'FOLLOW', BIG, YELLOW, 12); text_center(d, 1290, 'FOR MORE', BIG, WHITE, 12)
            text_center(d, 1430, 'TRUE STORIES', MID, WHITE, 8)
    return img

if os.environ.get('ASSEMBLE_TEST'):   # e.g. ASSEMBLE_TEST=30,700,1500: overlays on a grey frame only, to /tmp
    for n in map(int, os.environ['ASSEMBLE_TEST'].split(',')):
        shot, a, b = next(e for e in EDIT if e[1] <= n < e[2])
        overlay(Image.new('RGB', (W, H), (70, 90, 120)), n, shot, n - a).save(f'/tmp/assemble_test_{n}.png')
    sys.exit(0)
EDIT_DIR = os.path.join(OUT, 'edit')
if not os.environ.get('RESUME'): shutil.rmtree(EDIT_DIR, ignore_errors=True)
os.makedirs(EDIT_DIR, exist_ok=True)
missing = 0; n = 0; last = None
for shot, a, b in EDIT:
    for k in range(b - a):
        src = os.path.join(FR, shot, f'{k:04d}.png')
        if not os.path.exists(src):
            missing += 1
            if not PREVIEW: raise SystemExit(f'missing frame {src}')
            src = last
        dst = os.path.join(EDIT_DIR, f'{n:04d}.png')
        if os.environ.get('RESUME') and os.path.exists(dst) and os.path.getsize(dst) > 100000: n += 1; last = src; continue
        if src is None:
            img = Image.new('RGB', (W, H), (8, 8, 16))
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
tt = np.arange(L) / SR; rng = np.random.default_rng(5)
def env(t0, t1, fade=0.4): return np.clip((tt - t0) / fade, 0, 1) * np.clip((t1 - tt) / fade, 0, 1)
def tone(f, amp, t0, t1, harm=(1, 0.5, 0.25), fade=0.6):
    s = sum(a / (i + 1) * np.sin(2 * np.pi * f * (i + 1) * tt) for i, a in enumerate(harm)); return amp * s * env(t0, t1, fade)
def pluck(f, t0, amp=0.25, dec=6.0):
    out = np.zeros(L); i0 = int(t0 * SR); n_ = min(L - i0, int(1.2 * SR))
    if n_ <= 0: return out
    x = np.arange(n_) / SR; out[i0:i0 + n_] = amp * np.exp(-x * dec) * (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)); return out
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
S = dict(zip([c for c, _ in CUT_AT], starts)); T_END = end
mus = np.zeros(L)
def drum(t0, amp=0.35, f0=70):
    out = np.zeros(L); i0 = int(t0 * SR); x = np.arange(min(L - i0, int(0.8 * SR))) / SR
    out[i0:i0 + len(x)] = amp * np.exp(-x * 7) * np.sin(2 * np.pi * np.cumsum(f0 + 50 * np.exp(-x * 20)) / SR); return out
def clink(t0, amp=0.3):
    out = np.zeros(L); i0 = int(t0 * SR); x = np.arange(min(L - i0, int(0.6 * SR))) / SR
    out[i0:i0 + len(x)] = amp * np.exp(-x * 14) * (np.sin(2 * np.pi * 2300 * x) + 0.6 * np.sin(2 * np.pi * 3170 * x) + 0.3 * np.sin(2 * np.pi * 5100 * x)); return out
# soft pentatonic pluck bed (our own synth), low drone; a drum on the reveal, a clink on the spade, pops for the rising army
PENTA = [62, 64, 67, 69, 72, 74, 76, 79]; beat = 60 / 96
pat = [0, 2, 4, 3, 5, 4, 2, 1, 0, 2, 4, 6, 5, 4, 3, 2]
for i in range(int((T_END + 0.5) / (beat / 2))):
    t0 = i * beat / 2
    if i % 2 == 0 or t0 > S['04']: mus += pluck(NOTE(PENTA[pat[i % 16]]), t0, 0.12 if i % 2 == 0 else 0.07, 6)
for k in range(int(T_END / (8 * beat)) + 1):
    t0 = k * 8 * beat; root = (50, 47, 45, 47)[k % 4]
    mus += tone(NOTE(root), 0.05, t0, t0 + 8 * beat + 0.4, (1, 0.4, 0.2), 0.6) + tone(NOTE(root + 7), 0.03, t0, t0 + 8 * beat + 0.4, (1, 0.3), 0.6)
mus += drum(S['04'], 0.45, 60) + drum(S['E1'] + 1.2, 0.4, 55) + drum(S['M1'], 0.35, 60) + drum(S['11'], 0.4, 55) + drum(S['08'], 0.3, 80)
mus += clink(S['02'] + 1.45, 0.35) + clink(S['T1b'] + 2.55, 0.3)
for k in range(6): mus += drum(S['E1b'] + 1.0 + k * 0.45, 0.18, 90)
for k in range(5): mus += pluck(NOTE(86), S['03'] + 0.15 + k * 0.2, 0.06, 18)
for k in range(8): mus += pluck(NOTE(88), S['03'] + 1.2 + k * 0.11, 0.05, 20)
mus *= env(0, NTOT / FPS + 0.2, 0.05)
# duck under the voice
ve = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / (0.15 * SR), 'same'); duck = 1 - 0.55 * np.clip(ve / 0.08, 0, 1)
mix = voice + mus / (np.abs(mus).max() + 1e-9) * 0.32 * duck
mix = mix / max(1.0, np.abs(mix).max() / 0.95)
mix_p = os.path.join(OUT, 'mix.wav')
with wave.open(mix_p, 'wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((np.clip(mix[:int(NTOT / FPS * SR)], -1, 1) * 32767).astype('<i2').tobytes())

# ---------------------------------------------------------------- 5. encode + verify, then mux
silent = os.path.join(OUT, 'terracotta_tomb_video_only.mp4')
cuts = ','.join(str(a) for _, a, _ in EDIT[1:])
subprocess.run([sys.executable, os.path.join(REPO, 'studio', 'toon3d', 'tools', 'finish.py'), EDIT_DIR, silent, '--no-grade', '--cuts', cuts], check=True)
final = os.path.join(OUT, 'terracotta_tomb_1080x1920_30fps' + ('_PREVIEW' if PREVIEW and missing else '') + '.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', mix_p, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                '-movflags', '+faststart', final], check=True)
print('FINAL', final)
