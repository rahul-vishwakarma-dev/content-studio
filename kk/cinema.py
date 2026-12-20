"""Katha Kosh "cinematic" look (v2 proposal, 20 Dec 2026). Not used by the daily run unless KK_LOOK=cinema.

Why: from 29 Nov Instagram reels fell from ~1,200 to ~150 views and average watch time from 9-15 s to 4-8 s;
the puppet look shows one static figure on a dark stage, so viewers swipe in the first second.
What changes:
- full-frame painted cinematic shots (Cloudflare FLUX, Pollinations fallback), a NEW SHOT EVERY ~2 s, each with a slow
  camera move plus a punch-in on the cut; floating embers/dust in front for depth; warm grade, vignette, grain;
- frame 1 = the most dramatic image of the story with a 3-5 word Hindi hook in the top third;
- captions 2-3 words at a time, the spoken word in gold;
- sound: low drone + drum hit on every new line + a riser into the twist, voice on top;
- short end card so the video loops.
Entry: render(ep, work, out) after kk.tts.synth(ep, work, ...) has written voice.wav + timing.json.
"""
import json, math, os, random, re, subprocess, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, SR = 1080, 1920, 30, 48000
FONTS = os.path.join(ROOT, "katha-puppet", "public", "fonts")
SHOT_SEC = float(os.environ.get("KK_SHOT_SEC", "2.1"))

STYLE = ("Cinematic still from a high-end Indian 3D animated mythology feature film, epic and emotional, "
         "dramatic volumetric god rays and strong rim light, rich saffron, gold and deep indigo colour grade, "
         "highly detailed textures, shallow depth of field, subject large and clear in frame, "
         "beautiful well-drawn faces with both eyes level and the same size, correct hands with five fingers, correct anatomy. "
         "Vertical 9:16 full-bleed composition. No text, no letters, no watermark, no borders.")

SYSTEM = """You are the director of a hugely popular Hindi mythology Shorts channel with a cinematic 3D animated-film look.
You get a narration split into numbered lines, and how many shots each line needs. Return STRICT JSON:
{"characters": {"<Name as written in the shot prompts>": "<fixed look: age, skin, hair, costume colours, jewellery, divine attributes>", ...},
 "hook": "<4 to 6 Hindi words for the first frame: WHO + the shocking fact, like 'नंदी ने दिया रावण को श्राप'. No question mark, no generic words like विनाश or रहस्य alone>",
 "shots": [["<shot prompt>", ...], ...]}
Rules:
- shots has one list per line, with exactly the asked number of shot prompts.
- Line 1, shot 1 is the opening frame: the single most dramatic image of the WHOLE story (its climax or twist), an extreme close-up full of emotion.
- Each shot prompt 25-45 English words: who (by name, exactly as in characters; ONLY characters really present at that moment), what they do, setting, framing (extreme close-up / close-up / medium / wide / low angle / over the shoulder), light and mood.
- Vary framing every shot; use close-ups of eyes, hands, weapons, faces; make it feel like a film trailer.
- Hanuman and vanaras have monkey faces. Ravan has ten heads. Deities are dignified and serene with traditional iconography
  (Shiva: blue-grey skin, matted hair, crescent moon, trishul; Krishna: blue skin, peacock feather; Ram: blue-green skin, bow;
  Vishnu: four arms, chakra, conch; Nandi: a majestic white bull or bull-faced divine gatekeeper). No gore, no blood.
Return only the JSON."""


# ---------------------------------------------------------------- plan + art
def _shot_counts(timing):
    segs = [s for s in timing["segments"] if s.get("words")]
    return [max(1, min(4, round((s["end"] - s["start"]) / SHOT_SEC))) for s in segs]


def plan(ep, timing):
    from kk import scenes
    counts = _shot_counts(timing)
    segs = [s for s in timing["segments"] if s.get("words")]
    script = "\n".join(f"{i + 1}. ({counts[i]} shots) {s['text']}" for i, s in enumerate(segs))
    user = f"Title: {ep['title']} / {ep.get('title_en', '')}\nStory in one line: {ep.get('summary', '')}\nLines:\n{script}"
    for attempt in range(4):
        try:
            txt = scenes._llm([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}])
            d = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
            shots = d["shots"]
            if len(shots) == len(segs):
                d["shots"] = [(list(sh) + [sh[-1]] * c)[:c] for sh, c in zip(shots, counts)]
                return d
            print("cinema plan: line count mismatch", len(shots), len(segs))
        except Exception as e:
            print("cinema plan attempt", attempt, str(e)[:200])
        time.sleep(4)
    raise RuntimeError("could not plan shots")


def art(ep, timing, work):
    d = os.path.join(work, "cinema"); os.makedirs(d, exist_ok=True)
    pj = os.path.join(d, "plan.json")
    meta = json.load(open(pj)) if os.path.exists(pj) else plan(ep, timing)
    json.dump(meta, open(pj, "w"), ensure_ascii=False, indent=1)
    from kk import scenes
    seed = sum(map(ord, ep["id"])) % 100000
    paths, k = [], 0
    for i, line in enumerate(meta["shots"]):
        row = []
        for j, sp in enumerate(line):
            p = os.path.join(d, f"shot_{i:02d}_{j}.jpg")
            if not os.path.exists(p):
                prompt = f"{sp}\n{_cast(meta, sp)}{STYLE}"
                try:
                    im = scenes.draw_checked(prompt, seed + k)
                except RuntimeError as e:
                    print("  shot failed, reusing previous:", str(e)[:120])
                    prev = (row or (paths[-1] if paths else []))
                    if not prev: raise
                    im = Image.open(prev[-1]).transpose(Image.FLIP_LEFT_RIGHT)
                im.save(p, "JPEG", quality=92); print("  shot", i, j)
            row.append(p); k += 1
        paths.append(row)
    return meta, paths


def _cast(meta, shot):
    """Only the looks of characters named in this shot, so absent heroes are not drawn into it."""
    ch = meta.get("characters")
    if isinstance(ch, dict):
        looks = [f"{n}: {d}" for n, d in ch.items() if n.split()[0].lower() in shot.lower()]
        return ("Characters in this shot (draw only these): " + "; ".join(looks) + "\n") if looks else "No named characters in this shot.\n"
    return f"Character looks for reference (draw only those named in the shot): {ch}\n"


# ---------------------------------------------------------------- text
def _font(size, bold=True, serif=False):
    name = ("NotoSerifDevanagari-Bold.ttf" if serif else "NotoSansDevanagari-Bold.ttf") if bold else "NotoSansDevanagari-Regular.ttf"
    try:
        return ImageFont.truetype(os.path.join(FONTS, name), size, layout_engine=ImageFont.Layout.RAQM)
    except Exception:
        return ImageFont.truetype(os.path.join(FONTS, name), size)


def _wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def _text_layer(lines_spec):
    """lines_spec: list of (y_center, [(word, colour)], font, stroke). Returns RGBA layer."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    for yc, words, font, stroke in lines_spec:
        sp = font.getlength(" ")
        widths = [font.getlength(w) for w, _ in words]
        x = (W - (sum(widths) + sp * (len(words) - 1))) / 2
        for (w, col), ww in zip(words, widths):
            dr.text((x, yc), w, font=font, fill=col, anchor="lm", stroke_width=stroke, stroke_fill=(10, 6, 2, 255))
            x += ww + sp
    return lay


GOLD, WHITE = (255, 200, 70, 255), (255, 255, 255, 255)


def _groups(words, n=3):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == n or re.search(r"[,।!?]$", w[0]): out.append(cur); cur = []
    if cur: out.append(cur)
    return out


# ---------------------------------------------------------------- look
def _vignette():
    y, x = np.ogrid[:H, :W]
    r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H * 0.45) / (H * 0.62)) ** 2)
    return np.clip(1.15 - 0.55 * r ** 2, 0.35, 1.0)[..., None].astype(np.float32)


def _ease(t):
    return t * t * (3 - 2 * t)


class Embers:
    def __init__(self, n=55, seed=7):
        rnd = random.Random(seed)
        self.p = [(rnd.random() * W, rnd.random() * H, rnd.uniform(2, 7), rnd.uniform(25, 90), rnd.uniform(0, 6.28), rnd.random()) for _ in range(n)]

    def draw(self, dr, t):
        for x0, y0, r, v, ph, br in self.p:
            y = (y0 - v * t * (0.6 + r / 7)) % (H + 40) - 20
            x = x0 + 18 * math.sin(t * 0.8 + ph)
            a = int(90 + 140 * br * (0.6 + 0.4 * math.sin(t * 3 + ph)))
            dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 170 + int(60 * br), 80, a))


# ---------------------------------------------------------------- sound
def _bed(dur, cuts, twist, seed):
    n = int(dur * SR); t = np.arange(n) / SR; rnd = np.random.default_rng(seed)
    drone = sum(a * np.sin(2 * np.pi * f * t + rnd.random() * 6) for f, a in [(55, .5), (82.4, .25), (110, .2), (164.8, .08)])
    drone *= 0.55 + 0.45 * np.sin(2 * np.pi * t / 7.0) ** 2
    out = drone * 0.22
    def boom(at, gain):
        i = int(at * SR); L = int(1.6 * SR)
        if i >= n: return
        tt = np.arange(min(L, n - i)) / SR
        f = 48 + 70 * np.exp(-tt * 9)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.2) + 0.25 * rnd.standard_normal(len(tt)) * np.exp(-tt * 28)
        out[i:i + len(tt)] += gain * s
    boom(0.0, 1.0)
    for c in cuts: boom(c, 0.55)
    if twist:
        i0, i1 = int(max(0, twist - 2.2) * SR), int(twist * SR)
        if i1 > i0:
            tt = np.arange(i1 - i0) / SR; L = tt[-1] + 1e-6
            out[i0:i1] += 0.18 * rnd.standard_normal(len(tt)) * (tt / L) ** 2
        boom(twist, 1.1)
    return out


def _mix(work, dur, cuts, twist, seed):
    import soundfile as sf
    v, sr = sf.read(os.path.join(work, "voice.wav"))
    if v.ndim > 1: v = v.mean(1)
    if sr != SR: v = np.interp(np.arange(int(len(v) * SR / sr)) / SR, np.arange(len(v)) / sr, v)
    n = int(dur * SR); vv = np.zeros(n); vv[:min(n, len(v))] = v[:n]
    bed = _bed(dur, cuts, twist, seed)
    env = np.convolve((np.abs(vv) > 0.02).astype(float), np.ones(SR // 5) / (SR // 5), "same")
    mix = vv + bed * (0.55 - 0.3 * np.clip(env, 0, 1))
    f = int(0.6 * SR); mix[-f:] *= np.linspace(1, 0, f)
    mix /= max(1e-6, np.abs(mix).max()) / 0.9
    raw = os.path.join(work, "cinema_mix_raw.wav"); sf.write(raw, mix, SR)
    out = os.path.join(work, "cinema_mix.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), out], check=True)
    return out


# ---------------------------------------------------------------- render
def render(ep, work, out_path, stills=None, meta=None, paths=None):
    timing = json.load(open(os.path.join(work, "timing.json")))
    if paths is None:
        meta, paths = art(ep, timing, work)
    segs = [s for s in timing["segments"] if s.get("words")]
    end_card = 1.3
    dur = segs[-1]["end"] + 0.35 + end_card
    # shot timeline: split each line evenly across its shots; the first shot starts at 0
    timeline = []
    for i, (s, row) in enumerate(zip(segs, paths)):
        a = 0.0 if i == 0 else s["start"] - 0.12
        b = segs[i + 1]["start"] - 0.12 if i + 1 < len(segs) else dur
        step = (b - a) / len(row)
        for j, p in enumerate(row):
            timeline.append((a + j * step, a + (j + 1) * step, p, i, j))
    imgs = {}
    def img(p):
        if p not in imgs:
            im = Image.open(p).convert("RGB")
            s = max(W * 1.22 / im.width, H * 1.22 / im.height)
            imgs[p] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        return imgs[p]
    vig = _vignette(); emb = Embers(seed=sum(map(ord, ep["id"])))
    rng = np.random.default_rng(1)
    hook = (meta or {}).get("hook") or ep.get("hook_hi") or ep["title"]
    hook_font, cap_font, brand_font = _font(104, serif=True), _font(78), _font(38)
    hook_lines = _wrap(hook, hook_font, W - 140)[:2]
    words = [(w, b0, b1) for s in segs for w, b0, b1 in s["words"]]
    groups = []
    for s in segs:
        for g in _groups(s["words"]): groups.append((g[0][1], g[-1][2], g))
    theme = ep.get("theme") or ""
    brand = "कथा कोश" + (f" | {theme}" if theme else "")
    twist_seg = max(1, len(segs) - 2)
    twist = segs[twist_seg]["start"] if len(segs) > 2 else None
    cuts = [s["start"] for s in segs[1:]]

    def frame(t):
        sh = next((x for x in timeline if x[0] <= t < x[1]), timeline[-1])
        a, b, p, li, j = sh
        u = (t - a) / max(1e-3, b - a)
        k = (li * 3 + j) % 4
        z = 1.0 + 0.10 * _ease(u) if k != 2 else 1.10 - 0.08 * _ease(u)   # push in, or pull out
        z *= 1.0 + 0.07 * max(0.0, 1 - (t - a) / 0.25) ** 2                  # punch-in on the cut
        dx = {0: 0.0, 1: -0.05, 2: 0.0, 3: 0.05}[k] * (_ease(u) - 0.5)
        dy = -0.03 * (_ease(u) - 0.5) if k in (0, 2) else 0.0
        src = img(p); sw, shh = src.size
        cw, ch = sw / 1.22 / z, shh / 1.22 / z
        cx, cy = sw / 2 + dx * sw, shh / 2 + dy * shh
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        fr = src.transform((W, H), Image.EXTENT, box, Image.BILINEAR)
        arr = np.asarray(fr, dtype=np.float32)
        arr = arr * np.array([1.06, 1.0, 0.9], dtype=np.float32)              # warm grade
        arr = arr * vig
        fl = max(0.0, 1 - (t - a) / 0.12) if (j == 0 and li > 0) else 0.0      # flash on a new line
        if fl: arr = arr + 120 * fl
        arr += rng.normal(0, 4, (H // 4, W // 4, 1)).repeat(4, 0).repeat(4, 1)  # grain
        fr = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        emb.draw(dr, t)
        ov = ov.filter(ImageFilter.GaussianBlur(1.2))
        fr = Image.alpha_composite(fr, ov)
        top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(top).text((W / 2, 92), brand, font=brand_font, fill=(255, 215, 140, 230), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, 200))
        fr = Image.alpha_composite(fr, top)
        if t < 2.4:   # hook: big, top third
            sc = min(1.0, 0.85 + t / 0.25 * 0.15)
            f2 = hook_font if sc >= 1 else _font(int(104 * sc), serif=True)
            spec = [(330 + k2 * 125, [(w, GOLD if k2 == len(hook_lines) - 1 else WHITE) for w in ln.split()], f2, 9) for k2, ln in enumerate(hook_lines)]
            fr = Image.alpha_composite(fr, _text_layer(spec))
        g = next((g for g in groups if g[0] - 0.05 <= t <= g[1] + 0.25), None)
        if g and 2.4 <= t < segs[-1]["end"] + 0.3:
            spec = [(1390, [(w, GOLD if b0 <= t <= b1 + 0.08 else WHITE) for w, b0, b1 in g[2]], cap_font, 8)]
            fr = Image.alpha_composite(fr, _text_layer(spec))
        if t > dur - end_card:
            e = min(1.0, (t - (dur - end_card)) / 0.3)
            dim = Image.new("RGBA", (W, H), (0, 0, 0, int(150 * e)))
            fr = Image.alpha_composite(fr, dim)
            spec = [(860, [("पूरी", WHITE), ("कथा", WHITE)], _font(70), 6), (980, [("कथा", GOLD), ("कोश", GOLD)], _font(120, serif=True), 8),
                    (1110, [("फॉलो", WHITE), ("करें", WHITE)], _font(60), 6)]
            fr = Image.alpha_composite(fr, _text_layer(spec))
        return fr.convert("RGB")

    if stills is not None:
        outs = []
        for st in stills:
            p = os.path.join(work, f"cinema_still_{st:05.2f}.jpg"); frame(st).save(p, quality=90); outs.append(p)
        return outs
    mix = _mix(work, dur, cuts, twist, sum(map(ord, ep["id"])))
    n = int(dur * FPS)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", mix, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-shortest", "-movflags", "+faststart", out_path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n):
        pr.stdin.write(frame(f / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    if pr.returncode: raise RuntimeError("ffmpeg failed")
    cover = os.path.join(work, "cinema_cover.jpg"); frame(0.6).save(cover, quality=92)
    return out_path
