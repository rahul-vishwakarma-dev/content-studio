"""Katha Kosh renderer: illustrated silhouette scenes + Devanagari karaoke captions.

Each segment of an episode JSON picks a background (`bg`) and an optional
foreground symbol (`icon`), plus optional props (label, fly, grow, shrink,
wounded, glow, hut, herbs, lift, lights, lights_grow, bridge, bridge_grow,
hook).  Divine figures are never drawn as people: Shri Ram is light, a bow,
footprints; Hanuman ji is the gada.
"""
import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
HZ = 1060
NOTO = os.environ.get("KK_FONT_DIR", "/usr/share/fonts/truetype/noto/")
SERIF = lambda s: ImageFont.truetype(NOTO + "NotoSerifDevanagari-Bold.ttf", s)
SANS = lambda s: ImageFont.truetype(NOTO + "NotoSansDevanagari-Bold.ttf", s)
LATIN = lambda s: ImageFont.truetype(NOTO + "NotoSans-Bold.ttf", s)
_CZ = {}
def CINZEL(s, w=b"Bold"):
    """Classical serif caps for English captions (fonts/Cinzel.ttf, OFL)."""
    if (s, w) not in _CZ:
        f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts", "Cinzel.ttf"), s)
        f.set_variation_by_name(w); _CZ[(s, w)] = f
    return _CZ[(s, w)]
TEAL = (78, 222, 205)
GOLD = (255, 196, 74); SAFFRON = (255, 140, 30); CREAM = (255, 244, 220); INK = (28, 14, 16)
HANDLE = os.environ.get("KK_HANDLE", "@KathaKosh")


def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def eob(x):
    x = min(max(x, 0), 1); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ---------------------------------------------------------------- skies
def _grad(stops, h):
    ys = np.linspace(0, 1, h); out = np.zeros((h, 3))
    for c in range(3):
        out[:, c] = np.interp(ys, [p for p, _ in stops], [col[c] for _, col in stops])
    return out

def _sky(stops, sun_col, sun_y, sun_r, sea=((60, 30, 50), (12, 10, 26)), sun_x=W / 2):
    g = _grad(stops, H)
    a = np.repeat(g[:, None, :], W, axis=1).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - sun_x) ** 2 + (yy - sun_y) ** 2)
    a = a + np.exp(-(d / (sun_r * 3.2)) ** 2)[..., None] * (np.array(sun_col) - a) * 0.55
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    ImageDraw.Draw(img).ellipse([sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r], fill=sun_col + (255,))
    s = _grad([(0, sea[0]), (1, sea[1])], H - HZ)
    img.paste(Image.fromarray(np.repeat(s[:, None, :], W, axis=1).astype(np.uint8)).convert("RGBA"), (0, HZ))
    return img

SKIES = {
    "dusk": _sky([(0, (40, 18, 60)), (0.35, (120, 40, 70)), (0.55, (235, 110, 60)), (0.6, (255, 170, 80))], (255, 214, 140), HZ - 40, 110),
    "night": _sky([(0, (10, 8, 28)), (0.45, (40, 18, 54)), (0.6, (110, 50, 70))], (240, 230, 210), 250, 46, sea=((30, 20, 46), (8, 6, 18)), sun_x=840),
    "dawn": _sky([(0, (60, 70, 130)), (0.35, (200, 120, 130)), (0.55, (255, 180, 120)), (0.6, (255, 210, 150))], (255, 236, 190), HZ - 60, 120, sea=((80, 60, 80), (20, 16, 34))),
    "divine": _sky([(0, (90, 40, 30)), (0.4, (220, 130, 50)), (0.6, (255, 210, 130))], (255, 240, 200), HZ - 200, 150),
}

# ---------------------------------------------------------------- static layers
def _layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))

PALACE = _layer(); _pd = ImageDraw.Draw(PALACE)
PALACE_LIGHTS = []
_pc = (26, 12, 22, 255)
_pd.rectangle([0, 980, W, H], fill=_pc)
for cx, w, h, dome in ((90, 150, 180, 1), (250, 120, 260, 0), (400, 170, 220, 1), (540, 220, 360, 1), (690, 160, 240, 0), (840, 150, 200, 1), (990, 140, 280, 0)):
    top = 980 - h
    _pd.rectangle([cx - w / 2, top, cx + w / 2, 980], fill=_pc)
    if dome:
        _pd.ellipse([cx - w * 0.38, top - w * 0.38, cx + w * 0.38, top + w * 0.3], fill=_pc)
        _pd.polygon([(cx - 6, top - w * 0.36), (cx, top - w * 0.36 - 70), (cx + 6, top - w * 0.36)], fill=_pc)
    else:
        _pd.polygon([(cx - w / 2 - 10, top), (cx, top - 90), (cx + w / 2 + 10, top)], fill=_pc)
    for wy in range(int(top) + 40, 960, 70):
        for wx in (cx - w / 4, cx + w / 4):
            PALACE_LIGHTS.append((wx, wy))
    for lx in range(int(cx - w / 2) + 12, int(cx + w / 2), 34):
        PALACE_LIGHTS.append((lx, top - 6))
_r = np.random.default_rng(5); _r.shuffle(PALACE_LIGHTS)
_pd.rectangle([0, 1180, W, H], fill=(18, 8, 14, 255))

FOREST = _layer(); _fd = ImageDraw.Draw(FOREST)
_fd.rectangle([0, 1120, W, H], fill=(20, 22, 16, 255))
for x, h, w in ((-20, 760, 230), (140, 560, 170), (280, 420, 120), (820, 600, 180), (960, 780, 240), (700, 380, 110)):
    base = 1140
    for k in range(4):
        y0 = base - h + k * h * 0.2
        _fd.polygon([(x, y0), (x - w * (0.5 + k * 0.15), y0 + h * 0.35), (x + w * (0.5 + k * 0.15), y0 + h * 0.35)], fill=(16, 20, 14, 255))
    _fd.rectangle([x - 10, base - 40, x + 10, base + 20], fill=(16, 20, 14, 255))
HUT = _layer(); _hd = ImageDraw.Draw(HUT)
_hd.rectangle([600, 1030, 840, 1150], fill=(40, 24, 16, 255))
_hd.polygon([(570, 1040), (720, 930), (870, 1040)], fill=(60, 36, 20, 255))
_hd.rectangle([690, 1080, 740, 1150], fill=(255, 190, 90, 200))

RIVER = _layer(); _rd = ImageDraw.Draw(RIVER)
_rd.polygon([(0, 1000), (260, 1060), (380, 1250), (330, 1500), (0, 1600)], fill=(22, 26, 18, 255))
_rd.polygon([(W, 1020), (820, 1080), (700, 1260), (760, 1520), (W, 1640)], fill=(22, 26, 18, 255))

MOUNTAIN = Image.new("RGBA", (W, 900), (0, 0, 0, 0)); _md = ImageDraw.Draw(MOUNTAIN)
_md.polygon([(-100, 900), (180, 380), (330, 470), (540, 120), (760, 420), (900, 330), (1180, 900)], fill=(24, 18, 34, 255))
_md.polygon([(540, 120), (470, 260), (520, 240), (560, 290), (610, 250)], fill=(220, 220, 240, 255))
HERBS = [(float(x), float(y)) for x, y in zip(np.random.default_rng(3).uniform(260, 820, 40), np.random.default_rng(4).uniform(420, 820, 40))]

RAYS = Image.new("RGBA", (2400, 2400), (0, 0, 0, 0)); _yd = ImageDraw.Draw(RAYS)
for i in range(24):
    _yd.pieslice([0, 0, 2400, 2400], i * 15, i * 15 + 6, fill=(255, 235, 170, 60))
RAYS = RAYS.filter(ImageFilter.GaussianBlur(12))

BORDER = _layer(); _bd = ImageDraw.Draw(BORDER)
_bd.rectangle([36, 36, W - 37, H - 37], outline=GOLD + (170,), width=3)
_bd.rectangle([50, 50, W - 51, H - 51], outline=GOLD + (90,), width=2)
for cx, cy in ((36, 36), (W - 37, 36), (36, H - 37), (W - 37, H - 37)):
    _bd.regular_polygon((cx, cy, 22), 4, rotation=45, fill=GOLD + (220,))
    _bd.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(60, 20, 20, 255))
_yy, _xx = np.mgrid[0:H, 0:W]
_v = np.clip(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2, 0, 1) ** 1.6
VIG = Image.new("RGBA", (W, H), (0, 0, 0, 255)); VIG.putalpha(Image.fromarray((_v * 200).astype(np.uint8)))

STONE_FONT = SERIF(34)
STONES, _x = [], -20
for i in range(16):
    STONES.append((_x, HZ + 70 + math.sin(i * 1.7) * 6, 110 + (i % 3) * 12, 58)); _x += 92 * (0.97 ** i)

PRNG = np.random.default_rng(11)
PART = [(PRNG.uniform(0, W), PRNG.uniform(0, H), PRNG.uniform(1.5, 4.5), PRNG.uniform(15, 45), PRNG.uniform(0, 6.28)) for _ in range(55)]
STARS = [(PRNG.uniform(60, W - 60), PRNG.uniform(80, 900), PRNG.uniform(1, 3), PRNG.uniform(0, 6.28)) for _ in range(70)]

CLOUDS = Image.new("RGBA", (W * 2, 520), (0, 0, 0, 0)); _cd = ImageDraw.Draw(CLOUDS)
_cr = np.random.default_rng(9)
for _ in range(26):
    cx, cy = _cr.uniform(0, W * 2), _cr.uniform(120, 420)
    rx, ry = _cr.uniform(120, 300), _cr.uniform(30, 70)
    _cd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 236, 220, int(_cr.uniform(18, 40))))
CLOUDS = CLOUDS.filter(ImageFilter.GaussianBlur(28))

def _curve(x, lift=0.0, gain=1.0):
    y = x / 255.0
    y = y * y * (3 - 2 * y) * 0.35 + y * 0.65          # gentle S-curve for contrast
    return int(max(0, min(255, (lift + y * gain) * 255)))
GRADE = [_curve(i, 0.0, 1.02) for i in range(256)] + [_curve(i, 0.0, 0.99) for i in range(256)] + [_curve(i, 0.01, 0.94) for i in range(256)]

def finish_rgb(rgb, zoom=1.0):
    """Camera push-in, bloom on highlights and warm filmic grade."""
    if zoom > 1.001:
        zw, zh = int(W * zoom), int(H * zoom)
        rgb = rgb.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    small = rgb.resize((W // 4, H // 4), Image.BILINEAR).point(lambda v: max(0, v - 165) * 3)
    glow = small.filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    rgb = Image.blend(rgb, ImageChops.screen(rgb, glow), 0.45)
    return rgb.point(GRADE)


# ---------------------------------------------------------------- icons
S = 3  # supersample

def _canvas(w=600, h=600):
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def _finish(im, rim=GOLD, rim_k=0.8):
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(10))
    glow = Image.new("RGBA", im.size, rim + (0,)); glow.putalpha(a.point(lambda v: int(v * rim_k)))
    out = Image.new("RGBA", (im.width + 60, im.height + 60), (0, 0, 0, 0))
    out.alpha_composite(glow, (30, 30)); out.alpha_composite(im, (30, 30))
    return out

def P(pts): return [(x * S, y * S) for x, y in pts]
def E(d, x0, y0, x1, y1, fill): d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill)

def icon_diya():
    im, d = _canvas()
    d.chord(P([(110, 300), (490, 520)]), 0, 180, fill=(170, 70, 24, 255), outline=GOLD + (255,), width=6 * S)
    d.rectangle(P([(130, 405), (470, 418)]), fill=(120, 44, 16, 255))
    E(d, 220, 120, 380, 400, (255, 150, 40, 110))
    d.polygon(P([(300, 150), (345, 300), (300, 360), (255, 300)]), fill=(255, 210, 90, 255))
    E(d, 278, 280, 322, 365, (255, 250, 220, 255))
    return _finish(im, rim_k=0.9)

def icon_gada():
    im, d = _canvas()
    d.line(P([(150, 520), (380, 230)]), fill=(150, 90, 30, 255), width=26 * S)
    E(d, 330, 90, 520, 280, GOLD + (255,))
    for ang in range(0, 360, 45):
        x = 425 + 95 * math.cos(math.radians(ang)); y = 185 + 95 * math.sin(math.radians(ang))
        E(d, x - 16, y - 16, x + 16, y + 16, (230, 160, 50, 255))
    E(d, 380, 140, 470, 230, (255, 230, 150, 255))
    E(d, 130, 500, 175, 545, GOLD + (255,))
    return _finish(im, (255, 120, 40))

def icon_bow(broken=False):
    im, d = _canvas()
    if broken:
        d.arc(P([(60, 80), (560, 820)]), 200, 262, fill=(160, 70, 24, 255), width=22 * S)
        d.arc(P([(80, 60), (580, 800)]), 280, 340, fill=(160, 70, 24, 255), width=22 * S)
        for ang in range(0, 360, 30):
            d.line(P([(300, 300), (300 + 90 * math.cos(math.radians(ang)), 300 + 90 * math.sin(math.radians(ang)))]), fill=(255, 240, 180, 255), width=5 * S)
    else:
        d.arc(P([(60, 70), (540, 820)]), 200, 340, fill=(160, 70, 24, 255), width=22 * S)
        x0, y0 = 300 + 240 * math.cos(math.radians(200)), 445 + 375 * math.sin(math.radians(200))
        x1, y1 = 300 + 240 * math.cos(math.radians(340)), 445 + 375 * math.sin(math.radians(340))
        d.line(P([(x0, y0), (x1, y1)]), fill=(255, 235, 180, 255), width=4 * S)
        d.line(P([(300, 520), (300, 110)]), fill=GOLD + (255,), width=8 * S)
        d.polygon(P([(300, 80), (322, 130), (278, 130)]), fill=GOLD + (255,))
    return _finish(im, (255, 200, 90))

def icon_arrow():
    im, d = _canvas()
    d.line(P([(90, 450), (470, 150)]), fill=GOLD + (255,), width=10 * S)
    d.polygon(P([(500, 125), (440, 150), (470, 185)]), fill=GOLD + (255,))
    for k in range(3):
        d.line(P([(90 + k * 18, 450 - k * 14), (70 + k * 18, 410 - k * 14)]), fill=(255, 120, 60, 255), width=6 * S)
    return _finish(im, (255, 140, 60))

def icon_paduka():
    im, d = _canvas()
    for cx in (220, 380):
        d.rounded_rectangle(P([(cx - 62, 110), (cx + 62, 500)]), 60 * S, fill=(150, 80, 30, 255), outline=GOLD + (255,), width=6 * S)
        E(d, cx - 20, 170, cx + 20, 210, GOLD + (255,))
        d.line(P([(cx, 210), (cx, 250)]), fill=GOLD + (255,), width=10 * S)
    return _finish(im, (255, 200, 90))

def icon_crown():
    im, d = _canvas()
    d.polygon(P([(110, 430), (140, 200), (220, 320), (300, 150), (380, 320), (460, 200), (490, 430)]), fill=GOLD + (255,))
    d.rectangle(P([(110, 420), (490, 470)]), fill=(220, 150, 40, 255))
    for x, c in ((180, (220, 40, 60)), (300, (60, 160, 220)), (420, (220, 40, 60))):
        E(d, x - 18, 427, x + 18, 463, c + (255,))
    for x, y in ((140, 200), (300, 150), (460, 200)):
        E(d, x - 16, y - 16, x + 16, y + 16, (255, 240, 200, 255))
    return _finish(im, (255, 200, 90))

def icon_lotus():
    im, d = _canvas()
    for ang, col in ((-60, (230, 120, 150)), (60, (230, 120, 150)), (-30, (245, 150, 175)), (30, (245, 150, 175)), (0, (255, 190, 205))):
        pet = Image.new("RGBA", (600 * S, 600 * S), (0, 0, 0, 0))
        ImageDraw.Draw(pet).ellipse(P([(250, 140), (350, 430)]), fill=col + (255,))
        pet = pet.rotate(-ang, center=(300 * S, 430 * S), resample=Image.BICUBIC)
        im.alpha_composite(pet)
    E(d, 240, 400, 360, 450, GOLD + (255,))
    return _finish(im, (255, 210, 150))

def icon_tulsi():
    im, d = _canvas()
    d.polygon(P([(190, 380), (410, 380), (380, 540), (220, 540)]), fill=(170, 70, 24, 255))
    d.rectangle(P([(175, 360), (425, 395)]), fill=(200, 90, 34, 255))
    d.line(P([(300, 370), (300, 120)]), fill=(40, 90, 40, 255), width=8 * S)
    for i, y in enumerate(range(140, 360, 36)):
        for sgn in (-1, 1):
            cx = 300 + sgn * (40 + (i % 2) * 12)
            E(d, cx - 34, y - 16, cx + 34, y + 16, (70 + i * 6, 150, 60, 255))
    E(d, 280, 100, 320, 140, (90, 170, 70, 255))
    return _finish(im, (190, 255, 160), 0.5)

def icon_berries():
    im, d = _canvas()
    rng = np.random.default_rng(2)
    for _ in range(26):
        x, y = rng.uniform(170, 430), rng.uniform(260, 360)
        E(d, x - 26, y - 26, x + 26, y + 26, (190 + int(rng.uniform(0, 50)), 40, 50, 255))
        E(d, x - 10, y - 18, x, y - 8, (255, 200, 200, 200))
    d.chord(P([(110, 220), (490, 520)]), 0, 180, fill=(120, 80, 40, 255), outline=GOLD + (255,), width=5 * S)
    return _finish(im, (255, 160, 120))

def icon_thali(empty=False):
    im, d = _canvas()
    E(d, 80, 220, 520, 480, GOLD + (255,)); E(d, 110, 245, 490, 455, (230, 170, 60, 255))
    if not empty:
        for (x, y, c) in ((220, 310, (240, 230, 210)), (380, 310, (210, 120, 40)), (300, 400, (250, 200, 80)), (210, 400, (120, 160, 60)), (390, 400, (200, 60, 40))):
            E(d, x - 44, y - 30, x + 44, y + 30, c + (255,))
    return _finish(im, (255, 200, 90))

def icon_footprints():
    im, d = _canvas()
    col = (255, 214, 130, 255)
    for cx, cy, flip in ((215, 330, -1), (385, 250, 1)):
        E(d, cx - 48, cy - 60, cx + 48, cy + 40, col)          # ball of foot
        E(d, cx - 34 + flip * 6, cy + 30, cx + 30 + flip * 6, cy + 150, col)   # heel
        d.polygon(P([(cx - 40, cy + 10), (cx + 44, cy + 10), (cx + 30 + flip * 6, cy + 90), (cx - 30 + flip * 6, cy + 90)]), fill=col)
        for k, r in enumerate((19, 14, 13, 12, 10)):
            ox = (-34 + k * 18) * (-flip) if flip < 0 else (-34 + k * 18)
            oy = -78 + abs(k - 1.2) * 6
            x = cx + ox; y = cy + oy
            E(d, x - r, y - r * 1.15, x + r, y + r * 1.15, col)
        E(d, cx - 10, cy - 20, cx + 10, cy + 0, (255, 150, 60, 255))
    return _finish(im, (255, 230, 150), 1.0)

def icon_stone(glow=False):
    im, d = _canvas()
    d.polygon(P([(100, 470), (130, 300), (230, 200), (380, 210), (480, 320), (500, 470)]), fill=(70, 60, 64, 255), outline=(30, 22, 26, 255))
    d.polygon(P([(150, 300), (240, 230), (360, 236), (300, 270)]), fill=(110, 96, 96, 255))
    d.text((300 * S, 380 * S), "राम", font=SERIF(80 * S), fill=SAFFRON + (255,), anchor="mm")
    return _finish(im, (255, 230, 160) if glow else (120, 80, 60), 1.0 if glow else 0.5)

def icon_serpent():
    im, d = _canvas()
    pts = [(300 + 170 * math.sin(k / 10) * (1 - k / 90), 520 - k * 4.2) for k in range(90)]
    for i in range(len(pts) - 1):
        wd = int((34 - i * 0.25) * S)
        d.line(P([pts[i], pts[i + 1]]), fill=(30, 70, 50, 255), width=wd)
    hx, hy = pts[-1]
    E(d, hx - 50, hy - 40, hx + 50, hy + 30, (30, 70, 50, 255))
    E(d, hx - 70, hy - 70, hx + 70, hy + 10, (40, 90, 60, 255))
    E(d, hx - 25, hy - 30, hx - 10, hy - 15, (255, 220, 80, 255)); E(d, hx + 10, hy - 30, hx + 25, hy - 15, (255, 220, 80, 255))
    return _finish(im, (160, 255, 170), 0.6)

def icon_bird(wounded=False):
    im, d = _canvas(700, 500)
    c = INK + (255,)
    E(d, 280, 220, 440, 310, c)
    E(d, 420, 180, 500, 250, c)
    d.polygon(P([(495, 205), (560, 225), (495, 240)]), fill=(210, 160, 60, 255))
    if not wounded:
        d.polygon(P([(320, 240), (90, 60), (160, 230), (40, 200), (330, 290)]), fill=c)
        d.polygon(P([(400, 240), (640, 70), (560, 230), (680, 220), (400, 290)]), fill=c)
    else:
        d.polygon(P([(320, 260), (200, 230), (240, 290), (330, 300)]), fill=c)
    d.polygon(P([(290, 270), (180, 330), (290, 300)]), fill=c)
    E(d, 462, 200, 476, 214, (255, 230, 180, 255))
    return _finish(im, GOLD)

def icon_boat():
    im, d = _canvas(700, 500)
    d.polygon(P([(60, 300), (640, 300), (560, 400), (140, 400)]), fill=INK + (255,))
    d.line(P([(350, 300), (350, 60)]), fill=INK + (255,), width=10 * S)
    d.polygon(P([(360, 70), (520, 260), (360, 260)]), fill=(70, 40, 40, 255))
    d.line(P([(500, 300), (640, 180)]), fill=INK + (255,), width=8 * S)
    return _finish(im, GOLD)

def icon_squirrel(stripes=0.0):
    im, d = _canvas(760, 600)
    c = INK + (255,)
    for (cx, cy, rx, ry) in ((160, 400, 90, 110), (110, 290, 110, 130), (115, 160, 110, 115), (175, 70, 95, 80), (255, 50, 70, 55)):
        E(d, cx - rx, cy - ry, cx + rx, cy + ry, c)
    E(d, 190, 300, 500, 500, c); E(d, 160, 380, 330, 520, c); E(d, 445, 225, 590, 350, c); E(d, 540, 265, 625, 335, c)
    E(d, 468, 190, 512, 248, c); E(d, 420, 400, 470, 520, c); E(d, 450, 495, 520, 525, c); E(d, 200, 500, 300, 530, c)
    E(d, 535, 258, 557, 280, (250, 235, 210, 255)); E(d, 542, 263, 554, 275, (10, 5, 5, 255))
    for i, off in enumerate((-26, 0, 26)):
        p = min(max(stripes * 3 - i, 0), 1)
        if p <= 0: continue
        pts = [(230 + u * 260, 330 + off * 0.9 - math.sin(u * math.pi) * 38 + u * u * 10) for u in np.linspace(0, p, 30)]
        d.line(P(pts), fill=(255, 220, 120, 255), width=11 * S, joint="curve")
    return _finish(im, GOLD)

def icon_ring():
    im, d = _canvas()
    d.ellipse(P([(170, 230), (430, 490)]), outline=GOLD + (255,), width=34 * S)
    d.polygon(P([(300, 120), (360, 200), (300, 265), (240, 200)]), fill=(80, 170, 230, 255), outline=(255, 240, 200, 255))
    d.polygon(P([(300, 140), (335, 200), (300, 235)]), fill=(170, 225, 255, 255))
    d.text((300 * S, 405 * S), "राम", font=SERIF(64 * S), fill=GOLD + (255,), anchor="mm")
    return _finish(im, (255, 210, 120), 0.9)

def icon_sindoor():
    im, d = _canvas()
    d.chord(P([(130, 280), (470, 520)]), 0, 180, fill=(190, 140, 40, 255), outline=GOLD + (255,), width=6 * S)
    d.pieslice(P([(160, 250), (440, 470)]), 180, 360, fill=(235, 70, 30, 255))
    rng = np.random.default_rng(1)
    for _ in range(40):
        x, y = rng.uniform(190, 410), rng.uniform(230, 360)
        E(d, x - 5, y - 5, x + 5, y + 5, (255, 110, 40, 200))
    return _finish(im, (255, 120, 60), 0.9)

def icon_deer():
    im, d = _canvas(700, 600)
    g = (240, 185, 60, 255)
    E(d, 220, 260, 480, 380, g)
    E(d, 440, 170, 540, 250, g); d.polygon(P([(450, 250), (500, 230), (470, 300)]), fill=g)
    d.polygon(P([(535, 205), (590, 225), (540, 238)]), fill=g)
    for x0 in (240, 290, 420, 460):
        d.line(P([(x0, 360), (x0 + 8, 520)]), fill=g, width=14 * S)
    for sx in (-1, 1):
        d.line(P([(490 + sx * 12, 175), (470 + sx * 40, 90), (450 + sx * 70, 60)]), fill=g, width=8 * S)
        d.line(P([(475 + sx * 30, 115), (500 + sx * 60, 100)]), fill=g, width=6 * S)
    d.line(P([(225, 300), (180, 270)]), fill=g, width=12 * S)
    rng = np.random.default_rng(4)
    for _ in range(22):
        x, y = rng.uniform(250, 460), rng.uniform(280, 360)
        E(d, x - 7, y - 7, x + 7, y + 7, (255, 240, 170, 255))
    E(d, 505, 195, 517, 207, (40, 20, 10, 255))
    return _finish(im, (255, 220, 120), 1.0)

def icon_flute():
    im, d = _canvas()
    d.line(P([(90, 470), (510, 150)]), fill=(150, 90, 40, 255), width=34 * S)
    for k in range(6):
        x, y = 200 + k * 50, 386 - k * 38
        E(d, x - 9, y - 9, x + 9, y + 9, (40, 20, 10, 255))
    for x, y in ((150, 425), (455, 192)):
        d.line(P([(x - 10, y - 18), (x + 10, y + 18)]), fill=GOLD + (255,), width=12 * S)
    pk = [(470, 140), (540, 60), (560, 120)]
    E(d, 495, 60, 575, 150, (40, 140, 120, 255)); E(d, 515, 82, 555, 128, (40, 70, 160, 255)); E(d, 527, 96, 543, 114, (240, 200, 60, 255))
    return _finish(im, (255, 210, 120))

def icon_chakra():
    im, d = _canvas()
    E(d, 120, 120, 480, 480, GOLD + (255,)); E(d, 160, 160, 440, 440, (255, 120, 40, 255)); E(d, 200, 200, 400, 400, GOLD + (255,))
    for ang in range(0, 360, 20):
        x1 = 300 + 180 * math.cos(math.radians(ang)); y1 = 300 + 180 * math.sin(math.radians(ang))
        x2 = 300 + 215 * math.cos(math.radians(ang + 10)); y2 = 300 + 215 * math.sin(math.radians(ang + 10))
        x3 = 300 + 180 * math.cos(math.radians(ang + 20)); y3 = 300 + 180 * math.sin(math.radians(ang + 20))
        d.polygon(P([(x1, y1), (x2, y2), (x3, y3)]), fill=GOLD + (255,))
    for ang in range(0, 360, 30):
        d.line(P([(300, 300), (300 + 100 * math.cos(math.radians(ang)), 300 + 100 * math.sin(math.radians(ang)))]), fill=(200, 80, 20, 255), width=6 * S)
    E(d, 270, 270, 330, 330, (255, 240, 200, 255))
    return _finish(im, (255, 170, 60), 1.0)

def icon_shankh():
    im, d = _canvas()
    body = (250, 242, 230, 255); shade = (225, 205, 185, 255)
    d.polygon(P([(90, 300), (200, 220), (360, 190), (480, 240), (520, 320), (470, 400), (330, 420), (190, 380)]), fill=body)
    for k, x in enumerate((230, 290, 350, 410)):
        d.polygon(P([(x - 22, 222 - k * 4), (x, 170 - k * 6), (x + 22, 218 - k * 6)]), fill=body)
    for k in range(4):
        r = 70 - k * 15
        d.arc(P([(110 + k * 8 - r, 300 - r), (110 + k * 8 + r, 300 + r)]), 90, 330, fill=shade, width=7 * S)
    d.polygon(P([(90, 300), (40, 285), (55, 320)]), fill=body)
    d.chord(P([(330, 300), (520, 440)]), 180, 360, fill=(245, 180, 160, 255))
    d.line(P([(200, 360), (470, 395)]), fill=GOLD + (255,), width=10 * S)
    return _finish(im, (255, 230, 180), 0.9)

def icon_trishul():
    im, d = _canvas()
    g = (210, 210, 225, 255)
    d.line(P([(300, 560), (300, 170)]), fill=g, width=18 * S)
    d.polygon(P([(300, 40), (330, 160), (300, 190), (270, 160)]), fill=g)
    for sx in (-1, 1):
        d.arc(P([(300 + sx * 30 - 110, 90), (300 + sx * 30 + 110, 300)]), 180 if sx < 0 else 270, 270 if sx < 0 else 360, fill=g, width=16 * S)
        d.polygon(P([(300 + sx * 140, 80), (300 + sx * 160, 190), (300 + sx * 120, 190)]), fill=g)
    d.rectangle(P([(255, 240), (345, 270)]), fill=GOLD + (255,))
    E(d, 270, 300, 330, 360, (120, 70, 40, 255))
    return _finish(im, (190, 210, 255), 0.8)

def icon_star():
    im, d = _canvas()
    pts = []
    for k in range(10):
        r = 230 if k % 2 == 0 else 95
        a = math.radians(-90 + k * 36)
        pts.append((300 + r * math.cos(a), 300 + r * math.sin(a)))
    d.polygon(P(pts), fill=(255, 240, 180, 255))
    E(d, 255, 255, 345, 345, (255, 255, 240, 255))
    return _finish(im, (255, 240, 170), 1.0)

def icon_kalash():
    im, d = _canvas()
    E(d, 160, 220, 440, 500, GOLD + (255,))
    d.rectangle(P([(230, 160), (370, 240)]), fill=(220, 150, 40, 255))
    E(d, 210, 140, 390, 190, GOLD + (255,))
    for k, ang in enumerate((-50, -20, 20, 50)):
        d.polygon(P([(300, 150), (300 + 150 * math.sin(math.radians(ang)), 150 - 110 * math.cos(math.radians(ang))), (300 + 40 * math.sin(math.radians(ang + 15)), 120)]), fill=(70, 150, 60, 255))
    E(d, 255, 50, 345, 140, (180, 110, 50, 255))
    d.text((300 * S, 370 * S), "ॐ", font=SERIF(90 * S), fill=(170, 40, 20, 255), anchor="mm")
    return _finish(im, (255, 200, 90))

_ICON_FUNCS = {
    "diya": icon_diya, "gada": icon_gada, "bow": icon_bow, "bow_broken": lambda: icon_bow(True), "arrow": icon_arrow,
    "paduka": icon_paduka, "crown": icon_crown, "lotus": icon_lotus, "tulsi": icon_tulsi, "berries": icon_berries,
    "thali": icon_thali, "thali_empty": lambda: icon_thali(True), "footprints": icon_footprints, "stone": icon_stone,
    "stone_glow": lambda: icon_stone(True), "serpent": icon_serpent, "bird": icon_bird, "bird_wounded": lambda: icon_bird(True),
    "boat": icon_boat, "squirrel": icon_squirrel, "ring": icon_ring, "sindoor": icon_sindoor, "deer": icon_deer,
    "stone_plain": lambda: icon_stone(False), "flute": icon_flute, "chakra": icon_chakra, "shankh": icon_shankh,
    "trishul": icon_trishul, "star": icon_star, "kalash": icon_kalash,
}
_icons = {}
def get_icon(name):
    if name not in _icons: _icons[name] = _ICON_FUNCS[name]()
    return _icons[name]


# ---------------------------------------------------------------- text
_tc = {}
def text_img(text, fnt, fill, stroke=0, stroke_fill=(0, 0, 0), glow=None):
    key = (text, fnt.path, fnt.size, fill, stroke, glow)
    if key in _tc: return _tc[key]
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bb = d.textbbox((0, 0), text, font=fnt, stroke_width=stroke)
    pad = 50
    im = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gc = (glow or (0, 0, 0)) + (200,)
    ImageDraw.Draw(sh).text((pad - bb[0], pad - bb[1] + 6), text, font=fnt, fill=gc, stroke_width=stroke + 4, stroke_fill=gc)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16 if glow else 10)))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), text, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    _tc[key] = im
    return im

def paste(canvas, im, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale <= 0.01 or alpha <= 0.01: return
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 0.99:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# ---------------------------------------------------------------- renderer
class Renderer:
    def __init__(self, ep, timing):
        self.ep = ep
        self.segs = timing["segments"]
        self.dur = timing["duration"] + 1.0
        self.cap_font = SANS(70)
        self._lines = {}
        self.title = text_img(ep["title"], SERIF(92 if len(ep["title"]) < 18 else 76), GOLD, stroke=3, stroke_fill=(60, 20, 10), glow=(120, 40, 10))
        self.sub = text_img(ep.get("subtitle", ""), SANS(50), CREAM, stroke=3, stroke_fill=(40, 10, 10)) if ep.get("subtitle") else None
        self.brand = text_img("॥ कथा कोश ॥", SERIF(44), GOLD, stroke=2, stroke_fill=(50, 15, 10))
        self.handle = text_img(HANDLE, LATIN(44), CREAM, stroke=2, stroke_fill=(40, 10, 10))
        self.edges = [s["start"] - 0.2 for s in self.segs[1:]
                      if (s["bg"], s.get("icon")) != (self.segs[self.segs.index(s) - 1]["bg"], self.segs[self.segs.index(s) - 1].get("icon"))]

    def seg_at(self, t):
        idx = 0
        for i, s in enumerate(self.segs):
            if t >= s["start"] - 0.2: idx = i
        return idx, self.segs[idx]

    def _line_img(self, si, li, active):
        key = (si, li, active)
        if key in self._lines: return self._lines[key]
        seg = self.segs[si]; a0, a1 = seg["lines"][li]
        words = [w for w, _, _ in seg["words"][a0:a1]]
        f = self.cap_font; d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        sp = d.textlength(" ", font=f) + 14
        ws = [d.textlength(w, font=f) for w in words]
        tot = int(sum(ws) + sp * (len(ws) - 1)); pad = 40; hgt = 230; base = 150
        im = Image.new("RGBA", (tot + pad * 2, hgt), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        x = pad
        for w, wd in zip(words, ws):
            sd.text((x, base + 6), w, font=f, fill=(0, 0, 0, 210), anchor="ls", stroke_width=9, stroke_fill=(0, 0, 0, 210)); x += wd + sp
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
        dr = ImageDraw.Draw(im); x = pad
        for i, (w, wd) in enumerate(zip(words, ws)):
            col = GOLD if a0 + i == active else CREAM
            dr.text((x, base), w, font=f, fill=col, anchor="ls", stroke_width=5, stroke_fill=(30, 10, 10)); x += wd + sp
        self._lines[key] = im
        return im

    def en_img(self, chunk, size=96):
        """One caption chunk: centred serif caps, soft shadow, highlighted word in teal; wraps to 2 lines."""
        key = ("en", tuple(chunk), size)
        if key in self._lines: return self._lines[key]
        f = CINZEL(size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        sp = d.textlength(" ", font=f) + 6
        rows, cur, cw = [], [], 0
        for w, h in chunk:
            ww = d.textlength(w, font=f)
            if cur and cw + sp + ww > W - 160: rows.append(cur); cur, cw = [], 0
            cur.append((w, h, ww)); cw += ww + (sp if len(cur) > 1 else 0)
        rows.append(cur)
        lh = int(size * 1.22); pad = 40
        wid = int(max(sum(x[2] for x in r) + sp * (len(r) - 1) for r in rows)) + pad * 2
        im = Image.new("RGBA", (wid, lh * len(rows) + pad * 2), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); dr = ImageDraw.Draw(im)
        for pass_ in (0, 1):
            for ri, r in enumerate(rows):
                rw = sum(x[2] for x in r) + sp * (len(r) - 1); x = (wid - rw) / 2; y = pad + ri * lh + size * 0.92
                for w, h, ww in r:
                    if pass_ == 0:
                        sd.text((x, y + 5), w, font=f, fill=(0, 0, 0, 235), anchor="ls", stroke_width=9, stroke_fill=(0, 0, 0, 235))
                    else:
                        dr.text((x, y), w, font=f, fill=TEAL if h else (255, 250, 238), anchor="ls", stroke_width=3, stroke_fill=(20, 14, 22))
                    x += ww + sp
            if pass_ == 0: im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        self._lines[key] = im
        return im

    def en_caption(self, c, t, cy):
        from kk import english
        for si, s in enumerate(self.segs):
            if not s.get("en") or not (s["start"] - 0.05 <= t <= s["end"] + 0.4): continue
            if "_en" not in s: s["_en"] = english.timed(s)
            ts = s["_en"]
            for k, (st, en, ch) in enumerate(ts):
                nxt = ts[k + 1][0] if k + 1 < len(ts) else en + 0.4
                if st - 0.05 <= t < nxt:
                    im = self.en_img(ch)
                    p = min(1, max(0, (t - st) / 0.16))
                    paste(c, im, W / 2, cy + 18 * (1 - eo(p)), min(1.0, (W - 90) / im.width), eo(p))
                    return True
            return True
        return False

    def caption(self, c, t, cy=1560):
        if os.environ.get("KK_CAPTIONS", "hi") == "en" and self.en_caption(c, t, getattr(self, "en_cy", cy)): return
        for si, s in enumerate(self.segs):
            if not (s["start"] - 0.05 <= t <= s["end"] + 0.4): continue
            words = s["words"]
            for li, (a0, a1) in enumerate(s["lines"]):
                st, en = words[a0][1], words[a1 - 1][2]
                last = li == len(s["lines"]) - 1
                nxt = words[s["lines"][li + 1][0]][1] if not last else en + 0.4
                if st - 0.05 <= t < max(en, nxt):
                    active = next((a0 + i for i, (_, ws_, we_) in enumerate(words[a0:a1]) if ws_ <= t < we_), -1)
                    im = self._line_img(si, li, active)
                    sc = min(1.0, (W - 150) / im.width) * (0.92 + 0.08 * eob((t - st) / 0.18))
                    paste(c, im, W / 2, cy, sc)
                    return

    def embers(self, c, t, col=GOLD, k=1.0):
        d = ImageDraw.Draw(c)
        for x, y, r, sp, ph in PART:
            yy = (y - t * sp) % H; xx = x + math.sin(t * 0.8 + ph) * 20
            a = int((110 + 100 * math.sin(t * 2 + ph)) * k)
            if a > 0: d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=col + (a,))

    def shimmer(self, c, t, col=(255, 200, 120), x_c=W / 2, k=1.0):
        d = ImageDraw.Draw(c); rng = np.random.default_rng(3)
        for i in range(70):
            y = HZ + 8 + (i ** 1.35) * 1.1
            if y > H: break
            width = 40 + (y - HZ) * 0.9 * rng.uniform(0.3, 1)
            x = x_c + math.sin(t * 1.3 + i * 0.7) * (8 + (y - HZ) * 0.05) + rng.uniform(-60, 60)
            a = int(max(0, 170 - (y - HZ) * 0.22) * (0.6 + 0.4 * math.sin(t * 3 + i)) * k)
            d.line([x - width / 2, y, x + width / 2, y], fill=col + (max(a, 0),), width=3)

    def bridge(self, c, prog):
        d = ImageDraw.Draw(c); kf = prog * len(STONES)
        for i, (sx, sy, sw, sh) in enumerate(STONES):
            f = kf - i
            if f <= 0: break
            y = sy - (1 - eob(min(f, 1))) * 220; x = sx + 60
            d.rounded_rectangle([x - sw / 2, y - sh / 2, x + sw / 2, y + sh / 2], int(sh * 0.45), fill=(70, 58, 62, 255), outline=(30, 22, 26, 255), width=3)
            d.text((x, y + 2), "राम", font=STONE_FONT, fill=SAFFRON + (255,), anchor="mm")

    def background(self, seg, t, lt, prog):
        bg = seg["bg"]; pal = self.ep.get("palette", "dusk")
        sky = {"divine": "divine", "cta": "divine", "night": "night", "dusk_sky": "dusk"}.get(bg, pal)
        c = SKIES[sky].copy()
        if sky == "night":
            d = ImageDraw.Draw(c)
            for x, y, r, ph in STARS:
                a = int(120 + 120 * math.sin(t * 1.5 + ph))
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 245, 220, max(a, 0)))
        if sky != "divine":
            off = int((t * 10) % W)
            c.alpha_composite(CLOUDS.crop((off, 0, off + W, 520)), (0, 160))
        if bg in ("divine", "cta"):
            paste(c, RAYS.rotate(lt * 6, resample=Image.BILINEAR).crop((300, 300, 2100, 2100)), W / 2, 760, 1, eo(lt / 1.0))
            halo = _layer(); ImageDraw.Draw(halo).ellipse([W / 2 - 230, 530, W / 2 + 230, 990], fill=(255, 245, 210, 140))
            c.alpha_composite(halo.filter(ImageFilter.GaussianBlur(40)))
        if bg in ("sea", "night", "dusk_sky", "divine", "cta", "sky"):
            self.shimmer(c, t, (255, 235, 180) if bg in ("divine", "cta") else (255, 200, 120))
        if bg == "sea":
            b = seg.get("bridge", 0)
            if seg.get("bridge_grow"): b = eio(prog)
            if b: self.bridge(c, b)
        elif bg == "palace":
            c.alpha_composite(PALACE)
            lv = seg.get("lights", 0.35)
            if seg.get("lights_grow"): lv = 0.1 + 0.9 * eio(prog)
            d = ImageDraw.Draw(c)
            for i, (x, y) in enumerate(PALACE_LIGHTS[:int(len(PALACE_LIGHTS) * lv)]):
                fl = 1 + 0.25 * math.sin(t * 9 + i)
                d.ellipse([x - 14 * fl, y - 14 * fl, x + 14 * fl, y + 14 * fl], fill=(255, 150, 40, 70))
                d.ellipse([x - 5, y - 8 * fl, x + 5, y + 4], fill=(255, 215, 110, 255))
            fv = seg.get("fire", 0)
            if seg.get("fire_grow"): fv = 0.15 + 0.85 * eio(prog)
            if fv:
                fl = _layer(); fd = ImageDraw.Draw(fl)
                n = int(len(PALACE_LIGHTS) * fv * 0.6)
                for i, (x, y) in enumerate(PALACE_LIGHTS[:n]):
                    h = 60 + 50 * math.sin(t * 7 + i * 1.3)
                    fd.polygon([(x - 26, y + 10), (x, y - h), (x + 26, y + 10)], fill=(255, 120 + (i % 3) * 40, 30, 200))
                c.alpha_composite(fl.filter(ImageFilter.GaussianBlur(5)))
                glow = _layer(); ImageDraw.Draw(glow).rectangle([0, 600, W, 1000], fill=(255, 90, 20, int(70 * fv)))
                c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
        elif bg == "forest":
            c.alpha_composite(FOREST)
            if seg.get("hut"): c.alpha_composite(HUT)
        elif bg == "river":
            self.shimmer(c, t)
            c.alpha_composite(RIVER)
        elif bg == "mountain":
            up = eio(prog) * 520 if seg.get("lift") else 0
            m = MOUNTAIN
            c.alpha_composite(m, (0, int(HZ - 900 + 120 - up)))
            if seg.get("herbs"):
                d = ImageDraw.Draw(c)
                for i, (x, y) in enumerate(HERBS):
                    yy = y + HZ - 900 + 120 - up
                    a = int(140 + 110 * math.sin(t * 4 + i))
                    d.ellipse([x - 7, yy - 7, x + 7, yy + 7], fill=(170, 255, 170, max(a, 0)))
            if up:
                ImageDraw.Draw(c).rectangle([0, HZ, W, H], fill=(14, 10, 22, 255))
        return c

    def foreground(self, c, seg, t, lt, prog):
        name = seg.get("icon")
        if name:
            if name == "stone" and (seg.get("glow") or seg["bg"] == "divine"): name = "stone_glow"
            if name == "bird" and seg.get("wounded"): name = "bird_wounded"
            ic = get_icon(name)
            base = 1.0
            cx, cy = W / 2, (1170 if name == "boat" else 1000)
            if seg["bg"] == "mountain" and seg.get("lift"):
                cy = 1250 - eio(prog) * 300
            sc = base * (1.0 if seg.get("hook") else eob(lt / 0.45))
            if seg.get("grow"): sc *= 1 + 0.45 * eio(prog)
            if seg.get("shrink"): sc *= 1 - 0.65 * eio(prog * 1.6) + 0.25 * eio((prog - 0.75) * 4)
            rot = -20 if seg.get("wounded") else 0
            if seg.get("fly"):
                p = eio(prog)
                cx = 140 + 800 * p; cy = 1250 - 600 * p
                d = ImageDraw.Draw(c)
                for k in range(14):
                    q = max(0, p - k * 0.02)
                    tx, ty = 140 + 800 * q, 1250 - 600 * q
                    r = 30 - k * 1.8
                    d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(255, 210, 120, int(120 - k * 8)))
                sc *= 0.75
            float_y = math.sin(t * 1.6) * 12
            paste(c, ic, cx, cy + float_y, sc, 1, rot)
        if seg.get("hook"):
            paste(c, self.title, W / 2, 330)
            if self.sub: paste(c, self.sub, W / 2, 450)
        elif seg.get("label"):
            lab = text_img(seg["label"], SERIF(130), GOLD, stroke=4, stroke_fill=(70, 20, 10), glow=(150, 50, 10))
            paste(c, lab, W / 2, 400, eob((lt - 0.2) / 0.45))

    def cta(self, c, t, lt):
        jsr = text_img(self.ep.get("cta_title", "जय श्री राम"), SERIF(150), GOLD, stroke=4, stroke_fill=(90, 30, 10), glow=(200, 80, 10))
        paste(c, jsr, W / 2, 700, (0.6 + 0.4 * eob(lt / 0.6)) * (1 + 0.02 * math.sin(lt * 3)))
        chip = Image.new("RGBA", (560, 120), (0, 0, 0, 0)); cd = ImageDraw.Draw(chip)
        cd.rounded_rectangle([0, 0, 559, 119], 60, fill=(200, 40, 30, 255), outline=GOLD + (255,), width=4)
        cd.text((280, 58), "फॉलो करें", font=SANS(58), fill=CREAM, anchor="mm")
        paste(c, chip, W / 2, 930, eob((lt - 1.0) / 0.4) * (1 + 0.03 * math.sin(lt * 7)))
        paste(c, self.handle, W / 2, 1050, 1, min(1, max(0, (lt - 1.3) / 0.4)))
        diya = get_icon("diya")
        for i, dx in enumerate((200, 400, 680, 880)):
            paste(c, diya, dx, 1250, 0.32 * (1 + 0.05 * math.sin(t * 11 + i * 2)))

    def frame(self, t):
        i, seg = self.seg_at(t)
        lt = t - (seg["start"] - 0.2)
        span = max(seg["end"] - seg["start"], 0.1)
        prog = min(max((t - seg["start"]) / span, 0), 1)
        c = self.background(seg, t, lt, prog)
        if seg["bg"] == "cta":
            self.cta(c, t, lt)
        else:
            self.foreground(c, seg, t, lt, prog)
        self.embers(c, t, (255, 240, 190) if seg["bg"] in ("divine", "cta") else GOLD, 1.0 if seg["bg"] in ("divine", "cta") else 0.6)
        zoom = 1.0 + 0.045 * eio(min(max(lt / (span + 0.6), 0), 1))
        c = finish_rgb(c.convert("RGB"), zoom).convert("RGBA")
        c.alpha_composite(VIG); c.alpha_composite(BORDER)
        paste(c, self.brand, W / 2, 112, 1, 0.9)
        self.caption(c, t)
        dip = 0
        for e in self.edges:
            dd = abs(t - e)
            if dd < 0.25: dip = max(dip, 1 - dd / 0.25)
        a = min(1, max(0, (self.dur - t) / 0.8)) * (1 - 0.7 * dip)
        if a < 0.999:
            c = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), c, a)
        return c.convert("RGB")


def _wrap(text, fnt, maxw):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); lines, cur = [], ""
    for w in text.split():
        tst = (cur + " " + w).strip()
        if d.textlength(tst, font=fnt) <= maxw: cur = tst
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def make_covers(ep, workdir):
    """Instagram Reel / Shorts cover (1080x1920) and a 16:9 thumbnail (1280x720)."""
    hook = next((s for s in ep["segments"] if s.get("hook")), ep["segments"][0])
    timing = {"segments": [dict(hook, start=0, end=4, words=[], lines=[])], "duration": 4}
    r = Renderer(ep, timing)
    seg = timing["segments"][0]
    bg = r.background(seg, 2.0, 2.0, 0.6)
    r.embers(bg, 2.0, k=0.8)
    plain = finish_rgb(bg.convert("RGB")).convert("RGBA")
    c = bg.copy()
    if hook.get("icon"):
        paste(c, get_icon(hook["icon"]), W / 2, ep.get("cover_icon_y", 1120), ep.get("cover_icon_scale", 1.35))
    base = finish_rgb(c.convert("RGB")).convert("RGBA")

    v = base.copy(); v.alpha_composite(VIG); v.alpha_composite(BORDER)
    paste(v, text_img("॥ कथा कोश ॥", SERIF(58), GOLD, stroke=2, stroke_fill=(50, 15, 10)), W / 2, 360)
    tf = SERIF(124)
    lines = _wrap(ep["title"], tf, 900)
    y = 560 - (len(lines) - 1) * 80
    for ln in lines:
        paste(v, text_img(ln, tf, GOLD, stroke=5, stroke_fill=(70, 20, 10), glow=(160, 50, 10)), W / 2, y); y += 165
    if ep.get("subtitle"):
        sub = text_img(ep["subtitle"], SANS(54), CREAM, stroke=0)
        pill = Image.new("RGBA", (sub.width + 10, sub.height - 20), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.width - 1, pill.height - 1], pill.height // 2, fill=(170, 30, 30, 235), outline=GOLD + (255,), width=4)
        pill.alpha_composite(sub, (5, -10))
        paste(v, pill, W / 2, 1480)
    vp = os.path.join(workdir, "cover_vertical.jpg"); v.convert("RGB").save(vp, quality=92)

    h = Image.new("RGBA", (1280, 720), (0, 0, 0, 255))
    crop = plain.crop((0, 560, W, 560 + 608)).resize((1280, 720), Image.LANCZOS); h.alpha_composite(crop)
    if hook.get("icon"):
        paste(h, get_icon(hook["icon"]), 980, 390, 0.95 * ep.get("cover_icon_scale", 1.35) / 1.35)
    hf = SERIF(96); y = 300 - (len(_wrap(ep["title"], hf, 640)) - 1) * 60
    for ln in _wrap(ep["title"], hf, 640):
        paste(h, text_img(ln, hf, GOLD, stroke=4, stroke_fill=(70, 20, 10), glow=(160, 50, 10)), 400, y); y += 125
    paste(h, text_img("॥ कथा कोश ॥", SERIF(44), CREAM, stroke=2, stroke_fill=(50, 15, 10)), 400, 620)
    hp = os.path.join(workdir, "cover_landscape.jpg"); h.convert("RGB").save(hp, quality=92)
    return vp, hp


def render(ep, workdir, out_path, stills=None, cls=None):
    timing = json.load(open(os.path.join(workdir, "timing.json")))
    r = (cls or Renderer)(ep, timing)
    if stills:
        paths = []
        for ts in stills:
            p = os.path.join(workdir, f"still_{ts:05.1f}.png"); r.frame(ts).save(p); paths.append(p)
        return paths
    nfr = int(r.dur * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", os.path.join(workdir, "mix.wav"),
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high", "-tune", "animation",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                          "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path], stdin=subprocess.PIPE)
    for k in range(nfr):
        p.stdin.write(r.frame(k / FPS).tobytes())
        if k % 300 == 0: print(f"  frame {k}/{nfr}", flush=True)
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError("ffmpeg failed")
    return out_path
