"""Word-pop captions (one bold word at a time)."""
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .config import W, FONT_CAPTION as FONT
from .core import clamp, out_back

_CAP = {}
def cap_surface(word):
    if word in _CAP: return _CAP[word]
    f = ImageFont.truetype(FONT, 118); f.set_variation_by_axes([900])
    wpx = int(f.getlength(word)) + 80; img = Image.new("RGBA", (wpx, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.text((wpx // 2 + 4, 116), word, font=f, fill=(0, 0, 0, 160), anchor="mm", stroke_width=14, stroke_fill=(0, 0, 0, 160))
    d.text((wpx // 2, 110), word, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(14, 10, 20))
    a = np.array(img).astype(np.float32); a[..., :3] *= a[..., 3:4] / 255
    bgra = np.ascontiguousarray(a[..., [2, 1, 0, 3]].astype(np.uint8))
    s = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, wpx, 220)
    _CAP[word] = s; return s

def captions(ctx, t, words):
    cur = None
    for k, (w, a, b) in enumerate(words):
        nb = words[k + 1][1] if k + 1 < len(words) else b + 0.6
        if a <= t < min(nb, b + 0.5): cur = (w, a)
    if not cur: return
    w, a = cur; w = w.strip(".,").replace("...", "")
    if not w: return
    s = cap_surface(w); k = 1.0 if a < 0.3 else out_back((t - a) / 0.14, 2.0)
    sc = 0.6 + 0.4 * k
    if s.get_width() * sc > W - 60: sc = (W - 60) / s.get_width()
    ctx.save(); ctx.translate(W / 2, 1210); ctx.scale(sc, sc)
    ctx.set_source_surface(s, -s.get_width() / 2, -110); ctx.paint_with_alpha(clamp(k * 1.4)); ctx.restore()
