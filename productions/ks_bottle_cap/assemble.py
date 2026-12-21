# Kabhi Socha sample edit in the Big Head Tales format (same steps as studio/toon3d/bht_assemble.py), with Hindi captions.
#   python productions/ks_bottle_cap/assemble.py [--preview]
# Without voice/words.json it makes the silent cut: estimated word timing, music bed + hits only.
import os, shutil, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.abspath(os.path.join(HERE, '..', '..', 'studio', 'toon3d')); REPO = os.path.abspath(os.path.join(ENGINE, '..', '..'))
sys.path.insert(0, ENGINE); sys.path.insert(0, os.path.join(ENGINE, 'tools'))
import bht  # noqa: E402
from bht_assemble import music  # noqa: E402
from paths import out_dir  # noqa: E402

W, H, SR, FPS = 1080, 1920, 44100, bht.FPS
YELLOW = (255, 216, 74); WHITE = (255, 255, 255); RED = (255, 110, 90); GREEN = (130, 230, 120); INK = (20, 16, 24)
DEVA = os.path.join(REPO, 'katha-puppet', 'public', 'fonts', 'NotoSansDevanagari-Bold.ttf')
LATIN = os.path.join(REPO, 'fonts', 'Montserrat-Variable.ttf')
_F = {}


def font(size, deva):
    k = (size, deva)
    if k not in _F:
        f = ImageFont.truetype(DEVA if deva else LATIN, size)
        if not deva:
            try: f.set_variation_by_axes([800])
            except Exception: pass
        _F[k] = f
    return _F[k]


is_deva = lambda s: any('\u0900' <= c <= '\u097f' for c in s)


def text_center(d, y, s, size, fill, badge=True):
    """Kabhi Socha sticker title: text on a rounded badge (yellow badge + dark text, or dark badge + coloured text)."""
    dv = is_deva(s); f = font(size, dv)
    while d.textlength(s, font=f) > 900 and size > 40: size -= 6; f = font(size, dv)
    tw = d.textlength(s, font=f); x = (W - tw) / 2
    if not badge:
        d.text((x, y), s, font=f, fill=fill, stroke_width=max(6, size // 10), stroke_fill=INK); return
    l, t, r, b = d.textbbox((x, y), s, font=f); px, py = 0.35 * size, 0.18 * size
    yellow = fill == YELLOW
    d.rounded_rectangle((l - px + 8, t - py + 10, r + px + 8, b + py + 10), radius=int(0.4 * size), fill=INK)          # sticker shadow
    d.rounded_rectangle((l - px, t - py, r + px, b + py), radius=int(0.4 * size), fill=YELLOW if yellow else (24, 22, 34), outline=WHITE, width=6)
    d.text((x, y), s, font=f, fill=INK if yellow else fill)


# (shot, from seconds or a word of the line, text, px, colour, y)
TITLES = [('02', 0.0, '21', 240, YELLOW, 230),
          ('04', 0.3, '1892', 200, YELLOW, 230), ('04', 'अमेरिका', 'बाल्टीमोर, अमेरिका', 70, WHITE, 520),
          ('05', 'क्राउन', 'CROWN CORK', 118, YELLOW, 220), ('05', 'ताज।', '= ताज', 80, WHITE, 420),
          ('06', 0.0, '24', 240, WHITE, 230),
          ('07', 0.4, 'ज़्यादा दांत = कसी पकड़', 76, GREEN, 230), ('07', 'पर', 'पर धातु कमज़ोर', 76, RED, 380),
          ('08', 0.4, 'कम दांत = गैस बाहर', 76, RED, 230),
          ('09', 'इक्कीस', '21', 240, YELLOW, 230), ('09', 'इक्कीस', 'बीच का रास्ता', 70, WHITE, 560),
          ('10', 0.3, 'पकड़ पक्की + धातु सलामत', 70, GREEN, 230),
          ('11', 'किंग', 'KING GILLETTE', 110, YELLOW, 230),
          ('12', 'यूज़', 'यूज़ एंड थ्रो ब्लेड', 90, YELLOW, 230)]
CAP_Y = {'01': 1480, '02': 1480, '06': 1480, '07': 1480, '08': 1480, '09': 1480, '03': 1500, '10': 1520, '13': 1520, '11': 1500, '12': 1500}
HITS = [('01', 0.2, 'clink'), ('02', 0.0, 'boom'), ('04', 0.3, 'drum'), ('05', 'क्राउन', 'clink'), ('06', 0.0, 'drum'),
        ('07', 'पर', 'drum'), ('08', 0.5, 'pop'), ('09', 1.0, 'boom'), ('10', 1.0, 'pop'), ('11', 'ट्विस्ट!', 'boom'), ('12', 'यूज़', 'clink')]


def main():
    S = bht.Story(HERE); TEMPO = S.tempo; PREVIEW = '--preview' in sys.argv
    from post_grade import grade
    OUT = out_dir(S.id); FR = os.path.join(OUT, 'frames')
    EDIT = [(s, *S.cuts[s]) for s in S.order]; NTOT = S.total
    words = S.words; end = S.end
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in '.,?!;:।': groups.append(cur); cur = []
    if cur: groups.append(cur)
    G = [(g[0][1] / TEMPO, (groups[i + 1][0][1] / TEMPO) if i + 1 < len(groups) else end, g) for i, g in enumerate(groups)]
    last = S.order[-1]; END_T = S.starts[last]
    icon = Image.open(os.path.join(REPO, 'kabhi-socha', 'brand', 'kabhi_socha_icon.png')).convert('RGBA').resize((300, 300))

    def overlay(img, n, shot, local):
        t = n / FPS; d = ImageDraw.Draw(img); lt = local / FPS
        if t < END_T:
            for a, b, g in G:
                if a <= t < b:
                    toks = [w[0].rstrip(',;:।') for w in g]; size = 92; f = font(size, True)
                    gap = lambda f: 0.28 * f.size + 18
                    while sum(d.textlength(x_, font=f) + gap(f) for x_ in toks) - gap(f) > 990: size -= 6; f = font(size, True)
                    widths = [d.textlength(x_, font=f) + gap(f) for x_ in toks]
                    x = (W - sum(widths) + gap(f)) / 2; y = CAP_Y.get(shot, 1480)
                    tot = sum(widths) - gap(f); asc = f.getbbox('कभी')
                    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)      # translucent caption pill
                    od.rounded_rectangle((x - 34, y + asc[1] - 26, x + tot + 34, y + asc[3] + 30), radius=46, fill=(16, 14, 24, 170))
                    for w, tok, wd in zip(g, toks, widths):    # spoken word: yellow chip with dark text
                        if w[1] / TEMPO <= t < (w[2] / TEMPO + 0.08):
                            bb = od.textbbox((x, y), tok, font=f); od.rounded_rectangle((bb[0] - 14, y + asc[1] - 14, bb[2] + 14, y + asc[3] + 18), radius=30, fill=YELLOW + (255,))
                        x += wd
                    img.paste(Image.alpha_composite(img.convert('RGBA'), ov).convert('RGB')); d = ImageDraw.Draw(img)
                    x = (W - sum(widths) + gap(f)) / 2
                    for w, tok, wd in zip(g, toks, widths):
                        on = w[1] / TEMPO <= t < (w[2] / TEMPO + 0.08)
                        d.text((x, y), tok, font=f, fill=INK if on else WHITE); x += wd
                    break
        for sh, t0, txt, px, col, y in TITLES:
            if sh != shot: continue
            t0 = S.word_at(shot, t0) if isinstance(t0, str) else t0
            if lt < t0: continue
            k = min(1.0, (lt - t0) / 0.2); text_center(d, y - int(30 * (1 - k)), txt, px, col)
        if shot == '01':      # tooth counter, in step with the teeth lighting up in the film
            k = int(21 * max(0.0, min(1.0, (lt - 0.2) / max(0.1, S.dur('01') - 0.45))) + 0.001)
            if k: text_center(d, 230, str(k), 240, YELLOW)
        if shot == '06':
            pass
        # brand: "कभी सोचा?" pill top-left + yellow progress bar (Kabhi Socha house style)
        d.rounded_rectangle((36, 92, 352, 176), radius=42, fill=(16, 14, 24)); d.text((64, 100), 'कभी सोचा?', font=font(54, True), fill=YELLOW)
        d.rectangle((0, 40, int(W * min(1.0, t / (NTOT / FPS))), 52), fill=YELLOW)
        if shot == last:
            k = min(1.0, max(0.0, (t - END_T) / 0.35))
            if k > 0:
                img.paste(icon, (W // 2 - 150, 330), icon)
                d = ImageDraw.Draw(img); text_center(d, 1120, 'फॉलो करो,', 110, WHITE, badge=False); text_center(d, 1290, 'कभी सोचा!', 120, YELLOW)
        return img

    if os.environ.get('ASSEMBLE_TEST'):
        for n in map(int, os.environ['ASSEMBLE_TEST'].split(',')):
            shot, a, b = next(e for e in EDIT if e[1] <= n < e[2])
            overlay(Image.new('RGB', (W, H), (70, 90, 120)), n, shot, n - a).save(f'/tmp/ks_assemble_{n}.png')
        return
    ED = os.path.join(OUT, 'edit'); shutil.rmtree(ED, ignore_errors=True); os.makedirs(ED)
    n = 0; lastsrc = None; missing = 0
    for shot, a, b in EDIT:
        for k in range(b - a):
            src = os.path.join(FR, shot, f'{k:04d}.png')
            if not os.path.exists(src):
                missing += 1
                if not PREVIEW: raise SystemExit(f'missing frame {src}')
                src = lastsrc
            if src is None: img = Image.new('RGB', (W, H), (8, 8, 16))
            else:
                tmp = os.path.join(ED, '_g.png'); grade(src, tmp); img = Image.open(tmp).convert('RGB'); lastsrc = src
            overlay(img, n, shot, k).save(os.path.join(ED, f'{n:04d}.png'), compress_level=1); n += 1
    if os.path.exists(os.path.join(ED, '_g.png')): os.remove(os.path.join(ED, '_g.png'))
    print('frames', n, 'missing', missing)

    L = int(NTOT / FPS * SR) + SR
    mus = music(L, end, S, HITS, 62, 96)
    mus *= np.clip((np.arange(L) / SR) / 0.05, 0, 1) * np.clip((NTOT / FPS + 0.2 - np.arange(L) / SR) / 0.05, 0, 1)
    if S.voiced:
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(HERE, 'voice', 'voice.mp3'), '-filter:a', f'atempo={TEMPO}',
                              '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], check=True, capture_output=True).stdout
        voice = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
        voice = np.pad(voice, (0, max(0, L - len(voice))))[:L]; voice = voice / (np.abs(voice).max() + 1e-9) * 0.89
        ve = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / (0.15 * SR), 'same'); duck = 1 - 0.55 * np.clip(ve / 0.08, 0, 1)
        mix = voice + mus / (np.abs(mus).max() + 1e-9) * 0.32 * duck
    else:
        mix = mus / (np.abs(mus).max() + 1e-9) * 0.7
    mix = mix / max(1.0, np.abs(mix).max() / 0.95)
    mp = os.path.join(OUT, 'mix.wav')
    with wave.open(mp, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(mix[:int(NTOT / FPS * SR)], -1, 1) * 32767).astype('<i2').tobytes())
    silent = os.path.join(OUT, f'{S.id}_video_only.mp4')
    subprocess.run([sys.executable, os.path.join(ENGINE, 'tools', 'finish.py'), ED, silent, '--no-grade', '--cuts', ','.join(str(a) for _, a, _ in EDIT[1:])], check=True)
    final = os.path.join(OUT, f'{S.id}_{"voiced" if S.voiced else "silent"}.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', mp, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                    '-movflags', '+faststart', final], check=True)
    print('FINAL', final)


if __name__ == '__main__':
    main()
