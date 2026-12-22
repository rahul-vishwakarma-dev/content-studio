# Big Head Tales edit, shared by every film: rendered shots + voice -> the finished Short.
#   from bht_assemble import assemble; assemble(__file__, cap_y={...}, titles=[...], hits=[...], key=...)
# 1. voice sped to the film's tempo; cut points = first word of each beat (bht.Story, voice/words.json)
# 2. each shot trimmed to its cut from out/toon3d/<id>/frames/<shot>/
# 3. grade (bloom + vignette), word-group captions (current word yellow), title cards, end card on the last beat
# 4. our own synthesized music bed in the story's mood (episode.json music.mood), ducked under the voice, hits on story beats
# 5. studio/toon3d/tools/finish.py verifies H.264 1080x1920 30 fps + frame QA, then the audio is muxed in
# Env: --preview (allow missing frames), UPTO=n (first n edit frames), RESUME=1, ASSEMBLE_TEST=30,700 (overlays on grey).
import os, shutil, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ENGINE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(ENGINE, '..', '..'))
sys.path.insert(0, ENGINE); sys.path.insert(0, os.path.join(ENGINE, 'tools'))
from paths import out_dir  # noqa: E402
import bht  # noqa: E402

W, H, SR, FPS = 1080, 1920, 44100, bht.FPS
YELLOW = (255, 216, 74); WHITE = (255, 255, 255); INK = (20, 16, 24)
FONT = os.path.join(REPO, 'fonts', 'Montserrat-Variable.ttf')
_FONTS = {}


def font(size):
    if size not in _FONTS:
        f = ImageFont.truetype(FONT, size)
        try: f.set_variation_by_name('ExtraBold')
        except Exception:
            try: f.set_variation_by_axes([800])
            except Exception: pass
        _FONTS[size] = f
    return _FONTS[size]


def text_center(d, y, s, size, fill, stroke=None):
    f = font(size)
    while d.textlength(s, font=f) > 1000 and size > 40: size -= 6; f = font(size)
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2, y), s, font=f, fill=fill, stroke_width=stroke or max(6, size // 10), stroke_fill=INK)


def assemble(film_file, cap_y=None, titles=(), hits=(), key=None, bpm=None, overlay_fn=None, end_lines=('FOLLOW', 'FOR MORE', 'TRUE STORIES')):
    """titles: [(shot, t_from, text, size, colour, y)] shown from t_from s into the shot to its end (size 'big'|'mid'|'huge'|'small' or px).
    hits: [(shot, t, kind)] kind 'drum' | 'boom' | 'clink' | 'pop' (t = seconds into the shot, or a word of its line).
    key: MIDI root of the pentatonic bed (62 = D). overlay_fn(d, shot, lt, t): extra drawing per frame (counters etc.)."""
    HERE = os.path.dirname(os.path.abspath(film_file))
    S = bht.Story(HERE); TEMPO = S.tempo
    if not S.voiced: raise SystemExit('no voice yet (voice/words.json): this film is VOICE-PENDING')
    from post_grade import grade
    PREVIEW = '--preview' in sys.argv
    OUT = out_dir(S.id); FR = os.path.join(OUT, 'frames')
    EDIT = [(s, *S.cuts[s]) for s in S.order]; NTOT = S.total
    UPTO = int(os.environ.get('UPTO', 0))
    if UPTO: EDIT = [(s, a, min(b, UPTO)) for s, a, b in EDIT if a < UPTO]
    print('edit:', ', '.join(f'{s} {b - a}f' for s, a, b in EDIT), f'= {NTOT} frames, {NTOT / FPS:.2f} s')
    cap_y = cap_y or {}
    words = S.words; end = S.end
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in '.,?!;:': groups.append(cur); cur = []
    if cur: groups.append(cur)
    G = [(g[0][1] / TEMPO, (groups[i + 1][0][1] / TEMPO) if i + 1 < len(groups) else end, g) for i, g in enumerate(groups)]
    last = S.order[-1]; has_end_card = S.lines[last].lower().startswith('follow')
    END_CARD_T = S.starts[last] if has_end_card else 1e9
    SIZES = {'huge': 190, 'big': 118, 'mid': 70, 'small': 54}

    def overlay(img, n, shot, local):
        t = n / FPS; d = ImageDraw.Draw(img); lt = local / FPS
        if t < END_CARD_T:
            for a, b, g in G:
                if a <= t < b:
                    toks = [w[0].upper().rstrip(',;:') for w in g]; size = 96; f = font(size)
                    gap = lambda f: 0.28 * f.size + 22
                    while sum(d.textlength(x_, font=f) + gap(f) for x_ in toks) - gap(f) > 990: size -= 6; f = font(size)
                    widths = [d.textlength(x_, font=f) + gap(f) for x_ in toks]
                    x = (W - sum(widths) + gap(f)) / 2; y = cap_y.get(shot, 1420)
                    for (w, tok, wd) in zip(g, toks, widths):
                        on = w[1] / TEMPO <= t < (w[2] / TEMPO + 0.08)
                        d.text((x, y), tok, font=f, fill=YELLOW if on else WHITE, stroke_width=11, stroke_fill=INK); x += wd
                    break
        for ti in titles:
            sh, t0, txt, size, col, y = (list(ti) + [None, None, None])[:6]
            if sh != shot: continue
            t0 = S.word_at(shot, t0) if isinstance(t0, str) else t0
            if lt < t0: continue
            px = SIZES.get(size, size) if size else 118
            k = min(1.0, (lt - t0) / 0.2)
            text_center(d, (y if y is not None else 250) - int(30 * (1 - k)), txt, px, col or YELLOW)
        if overlay_fn: overlay_fn(d, shot, lt, t)
        if shot == last and has_end_card:
            k = min(1.0, (t - END_CARD_T) / 0.35)
            if k > 0:
                text_center(d, 1150, end_lines[0], 118, YELLOW); text_center(d, 1290, end_lines[1], 118, WHITE)
                if len(end_lines) > 2: text_center(d, 1430, end_lines[2], 70, WHITE)
        return img

    if os.environ.get('ASSEMBLE_TEST'):
        for n in map(int, os.environ['ASSEMBLE_TEST'].split(',')):
            shot, a, b = next(e for e in EDIT if e[1] <= n < e[2])
            overlay(Image.new('RGB', (W, H), (70, 90, 120)), n, shot, n - a).save(f'/tmp/assemble_test_{n}.png')
        return
    EDIT_DIR = os.path.join(OUT, 'edit')
    if not os.environ.get('RESUME'): shutil.rmtree(EDIT_DIR, ignore_errors=True)
    os.makedirs(EDIT_DIR, exist_ok=True)
    missing = 0; n = 0; lastsrc = None
    for shot, a, b in EDIT:
        for k in range(b - a):
            src = os.path.join(FR, shot, f'{k:04d}.png')
            if not os.path.exists(src):
                missing += 1
                if not PREVIEW: raise SystemExit(f'missing frame {src}')
                src = lastsrc
            dst = os.path.join(EDIT_DIR, f'{n:04d}.png')
            if os.environ.get('RESUME') and os.path.exists(dst) and os.path.getsize(dst) > 100000: n += 1; lastsrc = src; continue
            if src is None: img = Image.new('RGB', (W, H), (8, 8, 16))
            else:
                tmp = os.path.join(EDIT_DIR, '_g.png'); grade(src, tmp); img = Image.open(tmp).convert('RGB'); lastsrc = src
            overlay(img, n, shot, k).save(dst, compress_level=1); n += 1
    if os.path.exists(os.path.join(EDIT_DIR, '_g.png')): os.remove(os.path.join(EDIT_DIR, '_g.png'))
    print('frames', n, 'missing (held)', missing)

    # ------------------------------------------------------------ audio
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(HERE, 'voice', 'voice.mp3'), '-filter:a', f'atempo={TEMPO}',
                          '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    voice = np.frombuffer(raw, dtype=np.float32).astype(np.float64); L = int(NTOT / FPS * SR) + SR
    voice = np.pad(voice, (0, max(0, L - len(voice))))[:L]; voice = voice / (np.abs(voice).max() + 1e-9) * 0.89
    mus = music(L, end, S, hits, key, bpm)
    mus *= np.clip((np.arange(L) / SR) / 0.05, 0, 1) * np.clip((NTOT / FPS + 0.2 - np.arange(L) / SR) / 0.05, 0, 1)
    ve = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / (0.15 * SR), 'same'); duck = 1 - 0.55 * np.clip(ve / 0.08, 0, 1)
    mix = voice + mus / (np.abs(mus).max() + 1e-9) * 0.24 * duck   # soft bed, well under the voice
    mix = mix / max(1.0, np.abs(mix).max() / 0.95)
    mix_p = os.path.join(OUT, 'mix.wav')
    with wave.open(mix_p, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(mix[:int(NTOT / FPS * SR)], -1, 1) * 32767).astype('<i2').tobytes())
    silent = os.path.join(OUT, f'{S.id}_video_only.mp4')
    cuts = ','.join(str(a) for _, a, _ in EDIT[1:])
    subprocess.run([sys.executable, os.path.join(ENGINE, 'tools', 'finish.py'), EDIT_DIR, silent, '--no-grade', '--cuts', cuts], check=True)
    final = os.path.join(OUT, f'{S.id}_1080x1920_30fps' + ('_PREVIEW' if PREVIEW and missing else '') + '.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', mix_p, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                    '-movflags', '+faststart', final], check=True)
    print('FINAL', final)


MOODS = {   # episode.json "music": {"mood": ...} picks the bed; each story gets the tone that fits it (no guitar-like plucks)
    'comic':   dict(key=67, bpm=104, scale=(0, 2, 4, 7, 9, 12, 14, 16), bass=True, pad=0.020, bell=0.075, every=1),
    'curious': dict(key=62, bpm=88, scale=(0, 2, 4, 7, 9, 12, 14, 16), bass=False, pad=0.030, bell=0.060, every=2),
    'mystery': dict(key=57, bpm=66, scale=(0, 3, 5, 7, 10, 12, 15, 17), bass=False, pad=0.045, bell=0.050, every=4),
    'epic':    dict(key=50, bpm=76, scale=(0, 3, 5, 7, 10, 12, 15, 17), bass=False, pad=0.050, bell=0.040, every=4, timpani=True),
    'warm':    dict(key=60, bpm=72, scale=(0, 2, 4, 7, 9, 12, 14, 16), bass=False, pad=0.040, bell=0.045, every=2),
    'sad':     dict(key=57, bpm=60, scale=(0, 2, 3, 7, 8, 12, 14, 15), bass=False, pad=0.045, bell=0.040, every=4),
}


def music(L, T_END, S, hits, key=None, bpm=None):
    """Soft bed in the story's mood (our own synth: sine pad + mallet/bell notes, no plucked strings), plus hits on story beats.
    Mood from episode.json "music": {"mood": comic|curious|mystery|epic|warm|sad} (default curious)."""
    M = dict(MOODS.get((S.ep.get('music') or {}).get('mood', 'curious'), MOODS['curious']))
    key = key if key is not None and (S.ep.get('music') or {}).get('mood') is None else M['key']
    bpm = bpm if bpm is not None and (S.ep.get('music') or {}).get('mood') is None else M['bpm']
    tt = np.arange(L) / SR
    def env(t0, t1, fade=0.4): return np.clip((tt - t0) / fade, 0, 1) * np.clip((t1 - tt) / fade, 0, 1)
    def tone(f, amp, t0, t1, harm=(1, 0.5, 0.25), fade=0.6):
        s = sum(a / (i + 1) * np.sin(2 * np.pi * f * (i + 1) * tt) for i, a in enumerate(harm)); return amp * s * env(t0, t1, fade)
    def burst(t0, n_s, fn):
        out = np.zeros(L); i0 = int(t0 * SR)
        if i0 >= L: return out
        x = np.arange(min(L - i0, int(n_s * SR))) / SR; out[i0:i0 + len(x)] = fn(x); return out
    # mallet: pure sine + a quiet 4x partial that dies fast (marimba/bell, not a string)
    mallet = lambda f, t0, amp=0.1, dec=4.0: burst(t0, 1.6, lambda x: amp * (np.exp(-x * dec) * np.sin(2 * np.pi * f * x) + 0.15 * np.exp(-x * dec * 4) * np.sin(8 * np.pi * f * x)) * np.clip(x / 0.004, 0, 1))
    pluck = lambda f, t0, amp=0.25, dec=6.0: mallet(f, t0, amp, dec)
    drum = lambda t0, amp=0.35, f0=70: burst(t0, 0.8, lambda x: amp * np.exp(-x * 7) * np.sin(2 * np.pi * np.cumsum(f0 + 50 * np.exp(-x * 20)) / SR))
    clink = lambda t0, amp=0.3: burst(t0, 0.6, lambda x: amp * np.exp(-x * 14) * (np.sin(2 * np.pi * 2300 * x) + 0.6 * np.sin(2 * np.pi * 3170 * x) + 0.3 * np.sin(2 * np.pi * 5100 * x)))
    NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
    SC = [key + o for o in M['scale']]; beat = 60 / bpm
    pat = [0, 2, 4, 3, 5, 4, 2, 1, 0, 2, 4, 6, 5, 4, 3, 2]
    mus = np.zeros(L)
    for i in range(int((T_END + 0.5) / beat)):           # mallet line, sparse for slow moods
        if i % M['every']: continue
        mus += mallet(NOTE(SC[pat[(i // M['every']) % 16]]), i * beat, M['bell'], 3.0 if M['every'] > 1 else 5.0)
    minor = M['scale'][1] == 3 or M['scale'][2] == 3
    for k in range(int(T_END / (8 * beat)) + 1):        # pad chords, 2 bars each
        t0 = k * 8 * beat; root = (key - 12, key - 16 if not minor else key - 15, key - 17, key - 14 if not minor else key - 16)[k % 4]
        third = 3 if minor else 4
        for iv, a in ((0, 1.0), (third, 0.6), (7, 0.7)):
            mus += tone(NOTE(root + iv), M['pad'] * a, t0, t0 + 8 * beat + 0.8, (1, 0.15), 1.2) + tone(NOTE(root + iv) * 1.003, M['pad'] * a * 0.6, t0, t0 + 8 * beat + 0.8, (1,), 1.2)
        if M.get('bass'):
            for j in range(4): mus += mallet(NOTE(root), t0 + j * 2 * beat, 0.07, 6.0)
        if M.get('timpani'):
            for j in range(2): mus += drum(t0 + j * 4 * beat, 0.22, 55)
    for sh, t, kind in hits:
        t = S.word_at(sh, t) if isinstance(t, str) else t
        t0 = S.starts[sh] + t
        if kind == 'drum': mus += drum(t0, 0.4, 60)
        elif kind == 'boom': mus += drum(t0, 0.6, 45)
        elif kind == 'clink': mus += clink(t0, 0.32)
        elif kind == 'pop':
            for k in range(5): mus += pluck(NOTE(key + 24), t0 + k * 0.12, 0.06, 18)
    mus += drum(S.starts[S.order[-1]], 0.3, 80)
    return mus
