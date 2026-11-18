"""Illustrated renderer: full-frame scene art (assets/<id>/scene_XX.jpg) with Ken Burns motion,
soft crossfades, light particles and big bold karaoke captions (modern reel look).
Falls back to the procedural renderer when an episode has no art."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kk import render as R
from kk.render import W, H, FPS, GOLD, CREAM, SERIF, SANS, CINZEL, TEAL, text_img, paste, eob, eio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XF = 0.55  # crossfade seconds

# bottom + top shade for text legibility
_g = np.zeros((H, 1), np.float32)
_y = np.arange(H)
_g[:, 0] = np.clip((_y - H * 0.62) / (H * 0.38), 0, 1) ** 1.4 * 215 + np.clip((260 - _y) / 260, 0, 1) * 120
SHADE = Image.new("RGBA", (W, H), (0, 0, 0, 255)); SHADE.putalpha(Image.fromarray(np.repeat(_g, W, 1).astype(np.uint8)))
_yy, _xx = np.mgrid[0:H, 0:W]
_v = np.clip(((_xx - W / 2) / (W * 0.7)) ** 2 + ((_yy - H / 2) / (H * 0.7)) ** 2, 0, 1) ** 2
VIG = Image.new("RGBA", (W, H), (0, 0, 0, 255)); VIG.putalpha(Image.fromarray((_v * 150).astype(np.uint8)))


def scene_paths(ep):
    d = os.path.join(ROOT, "assets", ep["id"])
    n = sum(1 for s in ep["segments"] if s["bg"] != "cta")
    for sub in ("", "old"):  # new-style art first, previous look as fallback
        ps = [os.path.join(d, sub, f"scene_{i:02d}.jpg") for i in range(n)]
        if ps and all(os.path.exists(p) for p in ps): return ps
    return None


class IllusRenderer(R.Renderer):
    def __init__(self, ep, timing):
        super().__init__(ep, timing)
        self.cap_font = SANS(84)
        self.imgs = []
        for p in scene_paths(ep):
            im = Image.open(p).convert("RGB")
            # 12% oversize so the camera can move without showing edges
            self.imgs.append(im.resize((int(W * 1.16), int(H * 1.16)), Image.LANCZOS))
        self.story = [i for i, s in enumerate(self.segs) if s["bg"] != "cta"]
        last = self.imgs[-1].resize((W, H), Image.BILINEAR)
        self.cta_bg = Image.blend(last.filter(ImageFilter.GaussianBlur(14)), Image.new("RGB", (W, H), (20, 6, 4)), 0.45)
        self.num = text_img(f"कथा #{ep['num']}", SANS(46), (255, 255, 255), stroke=4, stroke_fill=(120, 20, 10), glow=(0, 0, 0)) if ep.get("num") else None
        self.next = text_img(f"अगली कथा: {ep['next_title']}", SANS(52), (255, 255, 255), stroke=5, stroke_fill=(10, 5, 5), glow=(0, 0, 0)) if ep.get("next_title") else None
        self.title_big = text_img(ep["title"], SERIF(108 if len(ep["title"]) < 16 else 86), GOLD, stroke=5, stroke_fill=(60, 15, 5), glow=(0, 0, 0))
        self.en_cy = 1290
        if ep.get("hook_en") and os.environ.get("KK_CAPTIONS", "hi") == "en":
            from kk import english
            words = [w for ch in english.chunks(ep["hook_en"], maxw=9, maxc=99) for w in ch]
            self.title_big = self.en_img(words, size=104)
            if ep.get("num"): self.num = text_img(f"KATHA #{ep['num']}", CINZEL(44), (255, 250, 238), stroke=3, stroke_fill=(20, 14, 22), glow=(0, 0, 0))
            nt = ep.get("next_title_en")
            if nt: self.next = text_img(f"NEXT: {nt.upper()}", CINZEL(50), TEAL, stroke=3, stroke_fill=(20, 14, 22), glow=(0, 0, 0))

    def _shot(self, k, lt, span):
        """Ken Burns: alternate push-in / pull-out and pan direction per scene."""
        im = self.imgs[k]
        p = eio(min(max(lt / (span + XF), 0), 1))
        z0, z1 = (1.0, 1.10) if k % 2 == 0 else (1.10, 1.02)
        z = z0 + (z1 - z0) * p
        dx = (1 if k % 3 == 0 else -1 if k % 3 == 1 else 0) * 40 * (p - 0.5)
        dy = (-30 if k % 2 else 30) * (p - 0.5)
        cx, cy = im.width / 2 + dx, im.height / 2 + dy
        # window of W/z x H/z inside the 1.16x image, scaled to the frame
        ww, hh = W / z, H / z
        x0 = max(0, min(im.width - ww, cx - ww / 2)); y0 = max(0, min(im.height - hh, cy - hh / 2))
        return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + ww, y0 + hh))

    def _scene_at(self, t):
        """(image index, local time, span) for every scene visible at t (1 or 2 when crossfading)."""
        out = []
        for k, si in enumerate(self.story):
            s = self.segs[si]
            st = 0.0 if k == 0 else s["start"] - XF / 2
            nxt = self.segs[si + 1]["start"] - XF / 2 if si + 1 < len(self.segs) else self.dur
            if st - XF <= t < nxt + XF / 2:
                out.append((k, t - st, nxt - st, st, nxt))
        return out

    def frame(self, t):
        i, seg = self.seg_at(t)
        lt = t - (seg["start"] - 0.2)
        if seg["bg"] == "cta":
            c = self.cta_bg.copy().convert("RGBA")
            k = self.story[-1]
            if lt < XF:  # dissolve from last scene
                last = self._shot(len(self.imgs) - 1, t - self.segs[k]["start"], 6).convert("RGBA")
                c = Image.blend(last, c, eio(lt / XF))
            self.cta(c, t, lt)
            if self.next: paste(c, self.next, W / 2, 1500, 1, min(1, max(0, (lt - 0.8) / 0.4)))
            self.embers(c, t, (255, 230, 170), 0.9)
        else:
            vis = self._scene_at(t)
            c = None
            for k, ltk, span, st, nxt in vis:
                a = 1.0
                if k > 0 and t < st + XF: a = eio((t - st) / XF)
                im = self._shot(k, ltk, span).convert("RGBA")
                c = im if c is None else Image.blend(c, im, a)
            if c is None: c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            self.embers(c, t, (255, 225, 160), 0.35)
        c.alpha_composite(VIG); c.alpha_composite(SHADE)
        paste(c, self.brand, W / 2, 110, 0.9, 0.85)
        if t < 3.2 and seg.get("hook") or (i == 0 and t < 3.2):
            a = min(1, t / 0.4) * min(1, (3.2 - t) / 0.5)
            paste(c, self.title_big, W / 2, 330 + max(0, self.title_big.height / 2 - 150), 0.9 + 0.1 * eob(min(t / 0.5, 1)), a)
            if self.num: paste(c, self.num, W / 2, 200, 1, a)
        if not (self.ep.get("hook_en") and os.environ.get("KK_CAPTIONS", "hi") == "en" and i == 0 and t < 3.2 and self.segs[0].get("en")):
            self.caption(c, t, cy=1500)  # English chunks use self.en_cy
        a = min(1, max(0, (self.dur - t) / 0.8))  # no fade-in: frame 0 is the reel's default cover
        if a < 0.999:
            c = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), c, a)
        return c.convert("RGB")

    def _line_img(self, si, li, active):
        """Bold white subtitle with thick dark outline; the spoken word glows gold."""
        key = (si, li, active)
        if key in self._lines: return self._lines[key]
        seg = self.segs[si]; a0, a1 = seg["lines"][li]
        words = [w for w, _, _ in seg["words"][a0:a1]]
        f = self.cap_font; d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        sp = d.textlength(" ", font=f) + 10
        ws = [d.textlength(w, font=f) for w in words]
        tot = int(sum(ws) + sp * (len(ws) - 1)); pad = 50; hgt = 260; base = 170
        im = Image.new("RGBA", (tot + pad * 2, hgt), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); x = pad
        for w, wd in zip(words, ws):
            sd.text((x, base + 8), w, font=f, fill=(0, 0, 0, 230), anchor="ls", stroke_width=12, stroke_fill=(0, 0, 0, 230)); x += wd + sp
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        dr = ImageDraw.Draw(im); x = pad
        for i, (w, wd) in enumerate(zip(words, ws)):
            col = GOLD if a0 + i == active else (255, 255, 255)
            dr.text((x, base), w, font=f, fill=col, anchor="ls", stroke_width=7, stroke_fill=(15, 8, 8)); x += wd + sp
        self._lines[key] = im
        return im


def make_covers(ep, workdir):
    ps = scene_paths(ep)
    base = Image.open(ps[0]).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    v = base.copy(); v.alpha_composite(VIG); v.alpha_composite(SHADE)
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = np.clip((700 - np.arange(H)) / 700, 0, 1) ** 1.3 * 170
    top.putalpha(Image.fromarray(np.repeat(g[:, None], W, 1).astype(np.uint8))); v.alpha_composite(top)
    paste(v, text_img("॥ कथा कोश ॥", SERIF(56), GOLD, stroke=2, stroke_fill=(50, 15, 10)), W / 2, 200)
    if ep.get("hook_en") and os.environ.get("KK_CAPTIONS", "hi") == "en":
        from kk import english
        class _C: _lines = {}
        words = [w for ch in english.chunks(ep["hook_en"], maxw=9, maxc=99) for w in ch]
        hk = R.Renderer.en_img(_C(), words, size=118)
        paste(v, hk, W / 2, 330 + hk.height / 2 - 120)
    else:
        tf = SERIF(124); lines = R._wrap(ep["title"], tf, 940); y = 380
        for ln in lines:
            paste(v, text_img(ln, tf, GOLD, stroke=6, stroke_fill=(50, 12, 5), glow=(0, 0, 0)), W / 2, y); y += 160
    if ep.get("subtitle"):
        paste(v, text_img(ep.get("title_en", "").upper() if ep.get("hook_en") and ep.get("title_en") else ep["subtitle"], CINZEL(64) if ep.get("hook_en") and ep.get("title_en") else SANS(62), (255, 255, 255), stroke=6, stroke_fill=(10, 5, 5), glow=(0, 0, 0)), W / 2, 1560)
    vp = os.path.join(workdir, "cover_vertical.jpg"); v.convert("RGB").save(vp, quality=92)

    h = base.crop((0, 300, W, 300 + 608)).resize((1280, 720), Image.LANCZOS)
    sh = Image.new("RGBA", (1280, 720), (0, 0, 0, 0)); g = np.clip((760 - np.arange(1280)) / 760, 0, 1) * 200
    sh.putalpha(Image.fromarray(np.repeat(g[None, :], 720, 0).astype(np.uint8))); h.alpha_composite(sh)
    hf = SERIF(96); hl = R._wrap(ep["title"], hf, 620); y = 330 - (len(hl) - 1) * 62
    for ln in hl:
        paste(h, text_img(ln, hf, GOLD, stroke=5, stroke_fill=(50, 12, 5), glow=(0, 0, 0)), 380, y); y += 125
    paste(h, text_img("॥ कथा कोश ॥", SERIF(42), CREAM, stroke=2, stroke_fill=(50, 15, 10)), 380, 640)
    hp = os.path.join(workdir, "cover_landscape.jpg"); h.convert("RGB").save(hp, quality=92)
    return vp, hp


def render(ep, workdir, out_path, stills=None):
    return R.render(ep, workdir, out_path, stills=stills, cls=IllusRenderer)
