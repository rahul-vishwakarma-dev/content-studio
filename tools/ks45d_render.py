"""Kabhi Socha 4.5D sample renderer (local, CPU). Each photo is split into depth layers (far / mid / near) from its
depth map; hidden areas behind the near layers are filled in, then a moving camera pushes through the layers at
different speeds, with drifting specks in front, a light sweep on the hero, depth blur on the far layer, captions and a
synth sound bed. Usage: python tools/ks45d_render.py [--voice voice.wav --timing timing.json] [--out out.mp4] [--scale 1]
Without --voice it renders the silent cut with estimated line timings. Posts nothing."""
import argparse, json, math, os, subprocess, wave
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "samples", "ks45d")
FD = os.path.join(ROOT, "katha-puppet", "public", "fonts")
FPS, SR = 30, 48000
YEL = (255, 210, 40)

# line, shot, est. seconds, camera move, on-screen extra
LINES = [
    ("बोतल के ढक्कन में हमेशा 21 दांत ही क्यों होते हैं?", "01", 3.6, "push", {"hook": True}),
    ("इसे कहते हैं क्राउन कॉर्क, क्योंकि ये बिल्कुल ताज जैसा दिखता है।", "02", 3.9, "orbit_l", {"title": ("CROWN CORK", "क्राउन कॉर्क"), "at": 0.9}),
    ("1892 में विलियम पेंटर ने इसे बनाया, तब इसमें 24 दांत थे।", "03", 4.2, "drift_r", {"big": "1892", "at": 0.2, "big2": ("24", 2.6)}),
    ("ज़्यादा दांत, यानी कसी पकड़। पर पतली धातु पर हर मोड़ दबाव बढ़ाता है।", "04", 5.0, "push_slow", {"chips": [("ज़्यादा दांत = कसी पकड़", (120, 230, 120)), ("पर धातु पर दबाव", (255, 120, 100))], "at": 1.2}),
    ("कम दांत, तो पकड़ ढीली, और सोडा की गैस बाहर!", "05", 3.8, "pull", {"fizz": True}),
    ("इंजीनियरों ने बीच का रास्ता चुना: 21 दांत। पकड़ भी मज़बूत, धातु भी सलामत।", "06", 5.1, "rise", {"big": "21", "at": 1.9, "reveal": True}),
    ("और इसी कंपनी के सेल्समैन किंग जिलेट ने इसी ढक्कन से सीखकर बनाया यूज़-एंड-थ्रो रेज़र ब्लेड!", "07", 5.7, "orbit_r", {"title": ("USE & THROW", "पहला डिस्पोज़ेबल ब्लेड"), "at": 3.4}),
    ("फॉलो करो, कभी सोचा!", "08", 2.6, "push_fast", {"end": True}),
]
KEY = {"21", "क्राउन", "कॉर्क", "24", "1892", "दबाव", "ढीली", "गैस", "बाहर!", "मज़बूत,", "सलामत।", "जिलेट", "यूज़-एंड-थ्रो", "दांत"}


def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def ease_io(x):
    x = min(1.0, max(0.0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)


def font(name, size, wght=None):
    f = ImageFont.truetype(name, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f


MONT = os.path.join(ROOT, "fonts", "Montserrat-Variable.ttf")
DEVA = os.path.join(FD, "NotoSansDevanagari-Bold.ttf")
CINZ = os.path.join(ROOT, "fonts", "Cinzel.ttf")


def text_img(parts, f, stroke=10, shadow=True, pad=40):
    """parts: [(text, rgb)] laid out on one line -> premultiplied float RGBA array."""
    widths = [f.getlength(t) for t, _ in parts]; sp = f.getlength(" ")
    w = int(sum(widths) + sp * (len(parts) - 1)) + pad * 2; asc, desc = f.getmetrics(); h = asc + desc + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); x = pad
    for (t, c), tw in zip(parts, widths):
        if shadow: dr.text((x + 5, pad + 7), t, font=f, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        dr.text((x, pad), t, font=f, fill=c + (255,), stroke_width=stroke, stroke_fill=(12, 10, 16, 255))
        x += tw + sp
    a = np.asarray(im).astype(np.float32) / 255; a[..., :3] *= a[..., 3:4]
    return a


def blit(frame, src, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.01: return
    if abs(scale - 1) > 0.01:
        src = cv2.resize(src, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = src.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(frame.shape[1], x0 + w), min(frame.shape[0], y0 + h)
    if fx1 <= fx0 or fy1 <= fy0: return
    s = src[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0] * alpha
    frame[fy0:fy1, fx0:fx1] = frame[fy0:fy1, fx0:fx1] * (1 - s[..., 3:4]) + s[..., :3]


# ------------------------------------------------------------------ layers
class Shot:
    def __init__(s, sid, W, H):
        img = cv2.imread(os.path.join(D, "img", sid + ".jpg"))[..., ::-1].astype(np.float32) / 255
        dep = cv2.imread(os.path.join(D, "depth", sid + ".png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
        dep = dep / max(1.0, dep.max()); img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
        dep = cv2.resize(dep, (W, H)); dep = cv2.GaussianBlur(dep, (0, 0), 3)
        q1, q2 = np.quantile(dep, 0.45), np.quantile(dep, 0.78)
        near = np.clip((dep - q2) / 0.06 + 0.5, 0, 1)
        mid = np.clip((dep - q1) / 0.08 + 0.5, 0, 1)
        near = cv2.GaussianBlur(near, (0, 0), 2.0); mid = cv2.GaussianBlur(mid, (0, 0), 3.0)
        s.far = s._fill(img, mid, 14); s.far = cv2.GaussianBlur(s.far, (0, 0), 5 * W / 1080)   # depth blur behind
        midp = s._fill(img, near, 10)
        s.mid = np.dstack([midp * mid[..., None], mid])
        s.near = np.dstack([img * near[..., None], near])
        s.hero = near; s.W, s.H = W, H

    @staticmethod
    def _fill(img, mask, grow):
        m = (cv2.dilate((mask > 0.3).astype(np.uint8), np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8)) * 255)
        sm = cv2.resize((img * 255).astype(np.uint8), None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
        mm = cv2.resize(m, (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_NEAREST)
        fill = cv2.inpaint(sm, mm, 9, cv2.INPAINT_TELEA)
        fill = cv2.resize(fill, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        mf = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), grow * 0.6)[..., None]
        return img * (1 - mf) + fill * mf


MOVES = {  # (zoom from, zoom to, pan x from, to, pan y from, to) in layer units; near layer moves most
    "push": (0.00, 0.16, 0, 0, 0.00, -0.02), "push_slow": (0.02, 0.12, 0.02, -0.02, 0, 0),
    "push_fast": (0.00, 0.22, 0, 0, 0, 0), "pull": (0.16, 0.02, 0, 0, -0.02, 0.01),
    "orbit_l": (0.06, 0.12, 0.05, -0.05, 0, 0), "orbit_r": (0.06, 0.12, -0.05, 0.05, 0, 0),
    "drift_r": (0.05, 0.10, -0.04, 0.04, 0.01, -0.01), "rise": (0.04, 0.14, 0, 0, 0.05, -0.04),
}
MOVES = {k: tuple(x * 1.35 for x in v) for k, v in MOVES.items()}   # a little stronger after the first look
K = (0.25, 0.62, 1.0)   # parallax depth of far / mid / near


def warp(layer, z, px, py, W, H, base=1.10):
    s = base * (1 + z)
    M = np.float32([[s, 0, W / 2 - s * W / 2 + px * W], [0, s, H / 2 - s * H / 2 + py * H]])
    return cv2.warpAffine(layer, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------ main render
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--voice"); ap.add_argument("--timing")
    ap.add_argument("--out", default=os.path.join(D, "silent.mp4")); ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--stills", default="")
    a = ap.parse_args(); W, H = int(1080 * a.scale) // 2 * 2, int(1920 * a.scale) // 2 * 2; sc = W / 1080

    # line timings
    if a.timing:
        tj = json.load(open(a.timing)); spans = [(x["start"], x["end"]) for x in tj["lines"]]
    else:
        t, spans = 0.25, []
        for ln in LINES: spans.append((t, t + ln[2] - 0.3)); t += ln[2]
    starts = [0.0] + [spans[i][0] - 0.12 for i in range(1, len(LINES))]
    total = spans[-1][1] + 1.6
    ends = starts[1:] + [total]
    print(f"length {total:.1f}s")

    shots = {ln[1]: Shot(ln[1], W, H) for ln in LINES}
    rng = np.random.default_rng(7)
    specks = rng.random((70, 5))   # x, y, size, speed, phase
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vign = (1 - 0.55 * np.clip(((xx / W - 0.5) ** 2 * 1.3 + (yy / H - 0.52) ** 2) * 2.2, 0, 1) ** 1.4)[..., None]
    grain = rng.normal(0, 1, (8, H // 2, W // 2)).astype(np.float32)

    # text sprites
    hook = text_img([("WHY ALWAYS", (255, 255, 255))], font(MONT, int(118 * sc), 900), stroke=int(12 * sc))
    hook2 = text_img([("21 TEETH?", YEL)], font(MONT, int(170 * sc), 900), stroke=int(14 * sc))
    capf = font(DEVA, int(84 * sc)); bigf = font(CINZ, int(400 * sc)); titf = font(MONT, int(96 * sc), 900); subf = font(DEVA, int(64 * sc))
    pill = text_img([("कभी सोचा?", (255, 255, 255))], font(DEVA, int(44 * sc)), stroke=int(6 * sc), shadow=False, pad=int(22 * sc))
    icon = np.asarray(Image.open(os.path.join(ROOT, "kabhi-socha", "brand", "kabhi_socha_icon.png")).convert("RGBA").resize((int(300 * sc), int(300 * sc)))).astype(np.float32) / 255
    icon[..., :3] *= icon[..., 3:4]
    follow = text_img([("फॉलो करो,", (255, 255, 255)), ("कभी सोचा!", YEL)], font(DEVA, int(96 * sc)), stroke=int(10 * sc))
    # captions: 3 words at a time, words spread over the line by length
    caps = []
    for (ln, *_), (a0, a1) in zip(LINES, spans):
        wds = ln.split(); L = sum(len(w) + 1 for w in wds); t = a0
        times = []
        for w in wds: dt = (a1 - a0) * (len(w) + 1) / L; times.append((w, t, t + dt)); t += dt
        for i in range(0, len(wds), 3):
            grp = times[i:i + 3]
            caps.append((grp[0][1], grp[-1][2], text_img([(w, YEL if w.strip("?,।!:") in {k.strip("?,।!:") for k in KEY} else (255, 255, 255)) for w, _, _ in grp], capf, stroke=int(10 * sc))))
    sprites = {}
    for ln in LINES:
        ex = ln[4]
        if "big" in ex: sprites[ex["big"]] = text_img([(ex["big"], YEL)], bigf, stroke=int(14 * sc))
        if "big2" in ex: sprites[ex["big2"][0]] = text_img([(ex["big2"][0], YEL)], bigf, stroke=int(14 * sc))
        if "title" in ex:
            sprites[ex["title"][0]] = text_img([(ex["title"][0], (255, 255, 255))], titf, stroke=int(10 * sc))
            sprites[ex["title"][1]] = text_img([(ex["title"][1], YEL)], subf, stroke=int(8 * sc))
        for c, col in ex.get("chips", []):
            sprites[c] = text_img([(c, col)], subf, stroke=int(8 * sc))

    stills = [float(x) for x in a.stills.split(",") if x]
    nfr = int(total * FPS)
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", a.out + ".v.mp4"], stdin=subprocess.PIPE)
    frames = [int(s * FPS) for s in stills] if stills else range(nfr)
    for fi in frames:
        t = fi / FPS
        k = max(i for i in range(len(LINES)) if starts[i] <= t)
        ln, sid, _, mv, ex = LINES[k]; sh = shots[sid]
        u = (t - starts[k]) / (ends[k] - starts[k]); ue = ease_io(u)
        z0, z1, x0, x1, y0, y1 = MOVES[mv]
        z, px, py = z0 + (z1 - z0) * ue, x0 + (x1 - x0) * ue, y0 + (y1 - y0) * ue
        # cut punch: first 0.35 s of each shot eases in from a little closer, last 0.2 s pushes forward
        tin, tout = t - starts[k], ends[k] - t
        if k > 0: z += 0.10 * (1 - ease(tin / 0.35))
        if k < len(LINES) - 1: z += 0.08 * ease(1 - tout / 0.22)
        fr = warp(sh.far, z * K[0], px * K[0], py * K[0], W, H)
        for lay, kk in ((sh.mid, K[1]), (sh.near, K[2])):
            l = warp(lay, z * kk, px * kk, py * kk, W, H)
            fr = fr * (1 - l[..., 3:4]) + l[..., :3]
        # light sweep across the hero (near layer)
        hm = warp(sh.hero, z, px, py, W, H)
        band = np.exp(-(((xx / W) * 0.8 + (yy / H) * 0.45 - (-0.3 + 1.6 * ((tin * 0.55) % 1.6))) / 0.06) ** 2)
        fr += (hm * band * 0.22)[..., None] * np.array([1.0, 0.95, 0.85], np.float32)
        # drifting specks in front (bokeh dust; bubbles in the fizz shot)
        for x, y, s, sp, ph in specks:
            yv = (y - t * (0.04 + 0.08 * sp) * (-1.6 if ex.get("fizz") else 1)) % 1.0
            xv = (x + 0.02 * math.sin(t * 0.7 + ph * 6) + px * 1.6) % 1.0
            r = (3 + s * 16) * sc * (1.5 if ex.get("fizz") else 1)
            x0p, y0p = int(xv * W - r * 2), int(yv * H - r * 2); x1p, y1p = x0p + int(r * 4), y0p + int(r * 4)
            if x0p < 0 or y0p < 0 or x1p >= W or y1p >= H: continue
            gy, gx = np.mgrid[y0p:y1p, x0p:x1p]; g = np.exp(-(((gx - xv * W) ** 2 + (gy - yv * H) ** 2) / (r * r)))
            fr[y0p:y1p, x0p:x1p] += (g * (0.10 + 0.12 * s))[..., None] * np.array([1, 0.92, 0.75], np.float32)
        # flash on the reveal
        if ex.get("reveal"):
            ta = tin - ex["at"]; fr = fr + max(0.0, 0.35 * (1 - ta / 0.25)) * (ta >= 0)
        # grade: contrast, vignette, grain
        fr = np.clip((fr - 0.5) * 1.08 + 0.5, 0, None) * vign
        fr += cv2.resize(grain[fi % 8], (W, H))[..., None] * 0.018
        fr = np.clip(fr, 0, 1)

        # overlays
        blit(fr, pill, int(40 * sc) + pill.shape[1] // 2, int(120 * sc), 0.92)
        pw = int(W * min(1, t / total)); fr[int(40 * sc):int(52 * sc), :pw] = np.array(YEL, np.float32) / 255
        if ex.get("hook"):
            pop = 0.85 + 0.15 * ease(t / 0.18) if t > 0 else 1
            ha = 1.0 if tout > 0.25 else ease(tout / 0.25)
            blit(fr, hook, W // 2, int(400 * sc), ha, pop if t > 0.02 else 1.0)
            blit(fr, hook2, W // 2, int(570 * sc), ha, pop if t > 0.02 else 1.0)
        if "big" in ex:
            ta = tin - ex["at"]; big2 = ex.get("big2")
            name = big2[0] if big2 and tin >= big2[1] else ex["big"]
            tb = tin - (big2[1] if big2 and tin >= big2[1] else ex["at"])
            if ta >= 0: blit(fr, sprites[name], W // 2, int(560 * sc), ease(tb / 0.15) * (ease(tout / 0.2) if tout < 0.2 else 1), 1.25 - 0.25 * ease(tb / 0.2))
        if "title" in ex:
            ta = tin - ex["at"]
            if ta >= 0:
                al = ease(ta / 0.2); a2 = ease((ta - 0.15) / 0.2)
                blit(fr, sprites[ex["title"][0]], W // 2, int(520 * sc - 40 * sc * (1 - al)), al)
                blit(fr, sprites[ex["title"][1]], W // 2, int(640 * sc), a2)
        for j, (c, _) in enumerate(ex.get("chips", [])):
            ta = tin - ex["at"] - j * 1.4
            if ta >= 0: blit(fr, sprites[c], W // 2, int((500 + j * 120) * sc), ease(ta / 0.2), 0.8 + 0.2 * ease(ta / 0.2))
        if ex.get("end"):
            ta = tin - 0.2
            if ta >= 0:
                blit(fr, icon, W // 2, int(640 * sc), ease(ta / 0.3), 0.7 + 0.3 * ease(ta / 0.3))
        for c0, c1, spr in caps:
            if c0 <= t < c1 + 0.12 and not ex.get("end"):
                blit(fr, spr, W // 2, int(1560 * sc), 1.0, 0.82 + 0.18 * ease((t - c0) / 0.12)); break
        if ex.get("end"): blit(fr, follow, W // 2, int(1560 * sc), ease((tin - 0.3) / 0.3))

        out = (fr * 255).astype(np.uint8)
        if stills:
            p = os.path.join(D, "check", f"still-{t:05.2f}.jpg"); os.makedirs(os.path.dirname(p), exist_ok=True)
            Image.fromarray(out).save(p, quality=88); print(p)
        else:
            ff.stdin.write(out.tobytes())
            if fi % 150 == 0: print(f"frame {fi}/{nfr}", flush=True)
    if stills: return
    ff.stdin.close(); ff.wait()
    mix = sound(total, starts, spans, a.voice)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.out + ".v.mp4", "-i", mix, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", a.out], check=True)
    os.remove(a.out + ".v.mp4"); print("wrote", a.out)


# ------------------------------------------------------------------ sound
def sound(total, starts, spans, voice):
    n = int(total * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32); rng = np.random.default_rng(3)
    # warm pluck bed: Am - F - C - G, one chord per 2 s, soft kick on the beat, drops out before the 21 reveal
    chords = [(220, 261.6, 329.6), (174.6, 220, 261.6), (196, 261.6, 329.6), (196, 246.9, 293.7)]
    bed = np.zeros(n, np.float32); beat = 0.5
    for bi in range(int(total / beat)):
        b0 = bi * beat; c = chords[(bi // 4) % 4]; f = c[bi % 3] * (2 if bi % 2 else 1)
        i0 = int(b0 * SR); L = min(n - i0, int(0.9 * SR)); tt = np.arange(L) / SR
        bed[i0:i0 + L] += (np.sin(2 * np.pi * f * tt) * 0.5 + np.sin(4 * np.pi * f * tt) * 0.15) * np.exp(-tt * 5) * 0.12
        if bi % 2 == 0:
            Lk = min(n - i0, int(0.25 * SR)); tk = np.arange(Lk) / SR
            bed[i0:i0 + Lk] += np.sin(2 * np.pi * (50 + 60 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 14) * 0.22
    rev = LINES.index(next(l for l in LINES if l[4].get("reveal")))
    tr = starts[rev] + LINES[rev][4]["at"]
    duck = np.ones(n, np.float32); duck[(t > tr - 1.3) & (t < tr)] = 0.15; duck = np.convolve(duck, np.ones(2400) / 2400, "same")
    out += bed * duck

    def add(at, sig, g=1.0):
        i = int(at * SR); L = min(len(sig), n - i)
        if i >= 0 and L > 0: out[i:i + L] += sig[:L] * g

    def whoosh(L=0.45):
        m = int(L * SR); nz = rng.normal(0, 1, m).astype(np.float32); env = np.sin(np.linspace(0, np.pi, m)) ** 2
        nz = np.convolve(nz, np.ones(18) / 18, "same"); return nz * env * 0.5

    def tink(f=2400, L=0.6):
        tt = np.arange(int(L * SR)) / SR
        return sum(np.sin(2 * np.pi * f * r * tt) * np.exp(-tt * d) for r, d in ((1, 9), (2.76, 14), (5.4, 22))).astype(np.float32) * 0.18

    def hit():
        tt = np.arange(int(0.8 * SR)) / SR
        return (np.sin(2 * np.pi * (45 + 80 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 5) * 0.7 + rng.normal(0, 1, len(tt)) * np.exp(-tt * 30) * 0.2).astype(np.float32)

    def riser(L=1.3):
        tt = np.arange(int(L * SR)) / SR; f = 300 + 1500 * (tt / L) ** 2
        return (rng.normal(0, 1, len(tt)) * 0.12 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.08).astype(np.float32) * (tt / L) ** 2

    for s in starts[1:]: add(s - 0.2, whoosh(), 0.55)
    add(0.05, tink(2600), 1.0)                                   # cap on the counter
    add(starts[1] + 0.9, tink(1900), 0.8)                        # CROWN CORK title
    add(starts[2] + 0.2, hit(), 0.5); add(starts[2] + 2.6, tink(2200), 0.7)
    add(starts[3] + 1.2, tink(1500), 0.5); add(starts[3] + 2.6, tink(1300), 0.5)
    f5 = starts[4]; L5 = int(2.4 * SR); fz = rng.normal(0, 1, L5).astype(np.float32)
    fz = fz - np.convolve(fz, np.ones(6) / 6, "same"); add(f5 + 0.3, fz * np.exp(-np.arange(L5) / SR * 1.2) * 0.35)   # fizz hiss
    add(tr - 1.3, riser(), 1.0); add(tr, hit(), 1.0); add(tr, tink(2800), 0.9)
    add(starts[6] + LINES[6][4]["at"], tink(3200), 0.7)
    add(starts[7] + 0.15, tink(2500), 0.8); add(starts[7] + 0.2, whoosh(0.3), 0.4)
    if voice:
        import soundfile as sf
        v, vsr = sf.read(voice, dtype="float32")
        if v.ndim > 1: v = v.mean(1)
        if vsr != SR: v = np.interp(np.arange(int(len(v) * SR / vsr)) / SR, np.arange(len(v)) / vsr, v).astype(np.float32)
        vv = np.zeros(n, np.float32); L = min(n, len(v)); vv[:L] = v[:L]
        out = out * 0.30 + vv * 1.0
    out = np.tanh(out * 1.2) * 0.8
    p = os.path.join(D, "mix.wav"); pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    with wave.open(p + ".raw.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p + ".raw.wav", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", str(SR), p], check=True)
    os.remove(p + ".raw.wav"); return p


if __name__ == "__main__":
    main()
