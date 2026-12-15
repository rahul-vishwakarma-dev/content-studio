# Mangalyaan edit: rendered shots + voice -> the finished Short.
#   python productions/mangalyaan/assemble.py [--preview]      (--preview: allow missing frames, holds the last one)
#   UPTO=352 python productions/mangalyaan/assemble.py --preview   (only the first 352 edit frames)
# 1. voice sped to TEMPO (natural Shorts pace), cut points = start of each shot's script line (voice/words.json)
# 2. each shot trimmed to its cut length from out/toon3d/mangalyaan/frames/<shot>/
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
OUT = out_dir('mangalyaan'); FR = os.path.join(OUT, 'frames')
CUT_AT = [('01', None), ('02', 'In 2013'), ('03', 'So ISRO'), ('04', 'The probe circled'), ('05', 'Then one'), ('06', 'Ten months'),
          ('07', 'September 2014'), ('07b', 'If it failed'), ('08', 'It worked'), ('09', 'and the first nation'), ('10', 'Total cost'),
          ('11', 'It was built'), ('12', 'Follow for')]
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
FONTS = {}; CAP = font(96); BIG = font(118); MID = font(70)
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
SHOTSET = {'01': 'space', '02': 'pad', '04': 'space', '05': 'space', '06': 'space', '07b': 'space', '12': 'space'}
CAP_Y = {'space': 1170, 'pad': 1400, None: 1400}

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
                x = (W - sum(widths) + gap(f)) / 2; y = CAP_Y.get(SHOTSET.get(shot), 1170)
                for (w, tok, wd) in zip(g, toks, widths):
                    on = w[1] / TEMPO <= t < (w[2] / TEMPO + 0.08)
                    d.text((x, y), tok, font=f, fill=YELLOW if on else WHITE, stroke_width=11, stroke_fill=INK); x += wd
                break
    if shot == '06':     # ten months in the dark: a month counter
        m = min(10, 1 + int(local / max(1, (EDIT[5][2] - EDIT[5][1]) - 6) * 10))
        text_center(d, 330, f'MONTH {m}', BIG, WHITE)
    if shot == '12':
        k = min(1.0, (t - END_CARD_T) / 0.35)
        if k > 0:
            text_center(d, 360, 'FOLLOW', BIG, YELLOW, 12); text_center(d, 500, 'FOR MORE', BIG, WHITE, 12)
            text_center(d, 650, 'TRUE STORIES', MID, WHITE, 8)
    return img

if os.environ.get('ASSEMBLE_TEST'):   # e.g. ASSEMBLE_TEST=30,700,1500: overlays on a grey frame only, to /tmp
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
S = starts + [end]; T_ORBIT, T_DEP, T_DARK, T_COUNT, T_BURN, T_WIN, T_COST, T_END = S[3], S[4], S[5], S[6], S[7], S[8], S[10], S[12]
mus = np.zeros(L)
# curious pizzicato + pad (intro, rockets, idea)
prog = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]
beat = 60 / 104
for i in range(int(T_DARK / beat)):
    ch = prog[(i // 8) % 4]; t0 = i * beat
    mus += pluck(NOTE(ch[i % 3] + (12 if i % 4 == 3 else 0)), t0, 0.16)
    if i % 8 == 0: mus += sum(tone(NOTE(m - 12), 0.035, t0, t0 + 8 * beat + 0.3) for m in ch)
# orbit section: add an arpeggio pulse that speeds up
for i in range(int((T_DARK - T_ORBIT) / (beat / 2))):
    mus += pluck(NOTE((72, 76, 79, 84)[i % 4]), T_ORBIT + i * beat / 2, 0.07, 9)
# the dark: low drone only
mus += tone(NOTE(36), 0.09, T_DARK, T_WIN, (1, 0.3), 0.8) + tone(NOTE(43), 0.05, T_DARK, T_WIN, (1, 0.2), 0.8)
# countdown: clock ticks + rising pitch
for i in range(int((T_WIN - T_COUNT) / 0.5)):
    mus += pluck(2000, T_COUNT + i * 0.5, 0.05, 60)
rise = env(T_COUNT, T_WIN, 0.3) * 0.05 * np.sin(2 * np.pi * np.cumsum(NOTE(48) * (1 + 0.5 * np.clip((tt - T_COUNT) / (T_WIN - T_COUNT), 0, 1))) / SR)
mus += rise
# "It worked": hit + triumphant chords, then bright plucks to the end
hit = np.zeros(L); i0 = int(T_WIN * SR); x = np.arange(min(L - i0, SR)) / SR
hit[i0:i0 + len(x)] = 0.45 * np.exp(-x * 5) * np.sin(2 * np.pi * np.cumsum(50 + 60 * np.exp(-x * 8)) / SR); mus += hit
for k, ch in enumerate([(60, 64, 67, 72), (65, 69, 72, 77), (67, 71, 74, 79), (60, 64, 67, 72)]):
    t0 = T_WIN + k * (T_END + 1 - T_WIN) / 4
    mus += sum(tone(NOTE(m), 0.03, t0, t0 + (T_END + 1 - T_WIN) / 4 + 0.4, (1, 0.4, 0.2), 0.3) for m in ch)
for i in range(int((T_END + 1.5 - T_WIN) / (beat / 2))):
    mus += pluck(NOTE((72, 76, 79, 76)[i % 4]), T_WIN + 0.4 + i * beat / 2, 0.08, 7)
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
silent = os.path.join(OUT, 'mangalyaan_video_only.mp4')
cuts = ','.join(str(a) for _, a, _ in EDIT[1:])
subprocess.run([sys.executable, os.path.join(REPO, 'studio', 'toon3d', 'tools', 'finish.py'), EDIT_DIR, silent, '--no-grade', '--cuts', cuts], check=True)
final = os.path.join(OUT, 'mangalyaan_1080x1920_30fps' + ('_PREVIEW' if PREVIEW and missing else '') + '.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', mix_p, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                '-movflags', '+faststart', final], check=True)
print('FINAL', final)
