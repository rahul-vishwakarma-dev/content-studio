# Petya v6 face artwork: our own 2D illustrated face, drawn by code, projected onto the 3D head.
# One head model; expressions / visemes / blinks / gaze are just different face images (cached by state).
# Face units: head radius = 1.0; texture covers x,z in [-1, 1] seen straight from the front.
import math, os, hashlib
from paths import CACHE, out_dir
from PIL import Image, ImageDraw, ImageFilter

INK = (29, 24, 32, 255); BROW = (74, 46, 30, 255); MOUST = (92, 58, 38, 255); MOUST_HI = (122, 82, 54, 255)
WHITE = (255, 255, 255, 255); PUPIL = (24, 20, 28, 255); MOUTH_IN = (110, 30, 36, 255); TONGUE = (226, 112, 110, 255)
TEETH = (255, 252, 244, 255); NOSE = (232, 146, 124, 255); BLUSH = (240, 140, 128); SKIN = (253, 238, 222)
N = 2048; SS = N / 2.0           # pixels per face unit at the drawing size (downsampled 2x afterwards)
LW = 0.03                        # ink line width (face units)

def P(x, z): return (N / 2 + x * SS, N / 2 - z * SS)
def W(w): return max(1, int(w * SS))

def ell(d, cx, cz, rx, rz, fill=None, outline=None, lw=LW):
    x0, y0 = P(cx - rx, cz + rz); x1, y1 = P(cx + rx, cz - rz)
    d.ellipse([x0, y0, x1, y1], fill=fill, outline=outline, width=W(lw) if outline else 0)

def poly(d, pts, fill=None, outline=None, lw=LW):
    q = [P(*p) for p in pts]
    if fill: d.polygon(q, fill=fill)
    if outline: d.line(q + [q[0]], fill=outline, width=W(lw), joint='curve'); _caps(d, q + [q[0]], outline, lw)

def line(d, pts, col=INK, lw=LW):
    q = [P(*p) for p in pts]; d.line(q, fill=col, width=W(lw), joint='curve'); _caps(d, q, col, lw)

def _caps(d, q, col, lw):
    r = W(lw) / 2
    for (x, y) in (q[0], q[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=col)

def arc_pts(cx, cz, rx, rz, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]

# ------------------------------------------------------------------ expression presets (coordinated sets)
#   brow: raise (+up), tilt (+ = inner ends down = angry, - = worried), asym (+ = right brow higher)
#   lid: upper-lid closure 0..1, lidb: lower lid push-up 0..1, pup: pupil scale, mouth: shape, blush, red (anger flush)
EXPR = {
    'neutral':   dict(brow=0.0, tilt=0.0, asym=0.0, lid=0.06, lidb=0.0, pup=1.0, mouth='rest', blush=0.45, red=0.0),
    'happy':     dict(brow=0.06, tilt=-0.15, asym=0.0, lid=0.05, lidb=0.38, pup=1.0, mouth='grin', blush=0.9, red=0.0),
    'angry':     dict(brow=-0.05, tilt=1.0, asym=0.0, lid=0.32, lidb=0.12, pup=0.85, mouth='shout', blush=0.2, red=0.55),
    'confident': dict(brow=0.0, tilt=0.25, asym=0.6, lid=0.46, lidb=0.08, pup=1.0, mouth='smirk', blush=0.5, red=0.0),
    'surprised': dict(brow=0.16, tilt=-0.2, asym=0.0, lid=0.0, lidb=0.0, pup=0.62, mouth='O', blush=0.35, red=0.0),
    'confused':  dict(brow=0.04, tilt=-0.1, asym=-1.0, lid=0.2, lidb=0.0, pup=0.9, mouth='wavy', blush=0.4, red=0.0),
    'talking':   dict(brow=0.03, tilt=0.0, asym=0.0, lid=0.05, lidb=0.05, pup=1.0, mouth='A', blush=0.5, red=0.0),
    'smiling':   dict(brow=0.03, tilt=-0.1, asym=0.0, lid=0.05, lidb=0.2, pup=1.0, mouth='smile', blush=0.75, red=0.0),
}
VISEMES = ['rest', 'M', 'A', 'E', 'O', 'U', 'F', 'L']   # narration / lip-sync mouth set

# ------------------------------------------------------------------ parts
EX, EZ, ERX, ERZ = 0.31, 0.1, 0.185, 0.23             # eye centre / radii

def draw_eye(d, sx, lid, lidb, pup, gx, gz, skin=SKIN):
    cx = sx * EX
    if lid >= 0.93:                                       # closed: one confident stroke
        line(d, arc_pts(cx, EZ + 0.02, ERX * 1.05, 0.07, 200, 340), INK, LW * 1.15); return
    lay = Image.new('RGBA', (N, N), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ell(ld, cx, EZ, ERX, ERZ, fill=WHITE)
    pr = 0.085 * pup; px = cx + gx * 0.075; pz = EZ - 0.01 + gz * 0.09
    ell(ld, px, pz, pr * 0.9, pr * 1.2, fill=PUPIL)
    ell(ld, px + 0.028 * pup, pz + 0.045 * pup, 0.026 * max(pup, 0.7), 0.026 * max(pup, 0.7), fill=WHITE)
    zl = EZ + ERZ - 2 * ERZ * lid
    if lid > 0.01: poly(ld, [(cx - ERX * 1.3, EZ + ERZ * 1.3), (cx + ERX * 1.3, EZ + ERZ * 1.3), (cx + ERX * 1.3, zl), (cx - ERX * 1.3, zl)], fill=tuple(skin[:3]) + (255,))
    zb = EZ - ERZ + 2 * ERZ * lidb * 0.6
    if lidb > 0.01:
        pts = bez((cx - ERX * 1.3, zb - 0.05), (cx, zb + 0.04), (cx + ERX * 1.3, zb - 0.05))
        poly(ld, pts + [(cx + ERX * 1.3, EZ - ERZ * 1.4), (cx - ERX * 1.3, EZ - ERZ * 1.4)], fill=tuple(skin[:3]) + (255,))
    mask = Image.new('L', (N, N), 0); ell(ImageDraw.Draw(mask), cx, EZ, ERX, ERZ, fill=255)
    lay.putalpha(Image.composite(lay.getchannel('A'), Image.new('L', (N, N), 0), mask))
    d._image.alpha_composite(lay)
    # ink: visible part of the eye outline (below the lid) + lid edges
    lo = max(-90.0, min(90.0, math.degrees(math.asin(max(-1.0, min(1.0, (zl - EZ) / ERZ)))))) if lid > 0.01 else 90.0
    line(d, arc_pts(cx, EZ, ERX, ERZ, 180 - lo, 360 + lo, 48) if lo < 89.5 else arc_pts(cx, EZ, ERX, ERZ, 0, 360, 60), INK, LW * 0.9)
    if lid > 0.01:
        hw = ERX * math.sqrt(max(0.0, 1 - ((zl - EZ) / ERZ) ** 2))
        line(d, [(cx - hw * 1.12, zl + 0.008), (cx + hw * 1.12, zl + 0.008)], INK, LW * 1.15)
    if lidb > 0.01:
        line(d, bez((cx - ERX * 0.95, zb - 0.03), (cx, zb + 0.035), (cx + ERX * 0.95, zb - 0.03)), INK, LW * 0.8)

def draw_brow(d, sx, brow, tilt, asym, col=None):
    lift = brow + (asym * 0.07 if sx < 0 else -asym * 0.07) * (1 if asym > 0 else 1)
    if asym < 0: lift = brow + (0.09 if sx > 0 else -0.04)
    zc = EZ + ERZ + 0.13 + lift
    inner, outer = sx * 0.13, sx * 0.47
    t = tilt if not (asym < 0 and sx > 0) else -0.6
    zi = zc - 0.075 * t; zo = zc + 0.03 * t
    pts = bez((inner, zi), ((inner + outer) / 2, max(zi, zo) + 0.06), (outer, zo - 0.02))
    up = [(x, z + 0.045 - 0.025 * abs(x - inner) / 0.34) for x, z in pts]; dn = [(x, z - 0.03) for x, z in pts]
    poly(d, up + dn[::-1], fill=col or BROW, outline=INK, lw=LW * 0.55)

def draw_nose(d, col=NOSE, hi=(255, 205, 190, 255)):
    ell(d, 0, -0.1, 0.085, 0.07, fill=tuple(col), outline=INK, lw=LW * 0.8)
    ell(d, 0.025, -0.075, 0.022, 0.016, fill=tuple(hi))

def draw_glasses(d, col=INK):
    """Round-ish frames drawn around both eyes plus a bridge (on top of eyes and brows)."""
    for sx in (1, -1):
        cx = sx * EX
        line(d, arc_pts(cx, EZ - 0.01, ERX * 1.38, ERZ * 1.22, 0, 360, 72), col, LW * 1.1)
        line(d, [(sx * (EX + ERX * 1.36), EZ + 0.05), (sx * 0.86, EZ + 0.1)], col, LW * 0.9)
    line(d, bez((-EX + ERX * 1.36, EZ + 0.02), (0, EZ + 0.07), (EX - ERX * 1.36, EZ + 0.02)), col, LW * 1.0)

def draw_moustache(d, open_, style='walrus'):
    if style == 'none': return
    lift = 0.02 * open_
    if style == 'thin':                                   # neat pencil moustache
        for sx in (1, -1):
            line(d, bez((sx * 0.03, -0.2 + lift), (sx * 0.17, -0.17 + lift), (sx * 0.27, -0.21 + lift)), MOUST, LW * 1.4)
        return
    for sx in (1, -1):
        pts = []
        for i in range(19):
            u = i / 18; x = sx * (0.02 + 0.44 * u); z = -0.19 + lift - 0.05 * math.sin(math.pi * u) + 0.1 * u ** 3
            pts.append((x, z + 0.055 * math.sin(math.pi * (0.15 + 0.85 * u))))
        bot = []
        for i in range(19)[::-1]:
            u = i / 18; x = sx * (0.02 + 0.44 * u); z = -0.19 + lift - 0.05 * math.sin(math.pi * u) + 0.1 * u ** 3
            bot.append((x, z - 0.06 * math.sin(math.pi * (0.1 + 0.8 * u)) - 0.01))
        poly(d, pts + bot, fill=MOUST, outline=INK, lw=LW * 0.8)
        line(d, [(sx * 0.1, -0.2 + lift), (sx * 0.3, -0.21 + lift)], MOUST_HI, LW * 0.5)

MZ = -0.42
def draw_mouth(d, m):
    if m == 'rest':  line(d, bez((-0.13, MZ + 0.01), (0, MZ - 0.02), (0.13, MZ + 0.01)))
    elif m == 'M':   line(d, [(-0.12, MZ), (0.12, MZ)], INK, LW * 1.3)
    elif m == 'smile':
        line(d, bez((-0.2, MZ + 0.05), (0, MZ - 0.1), (0.2, MZ + 0.05)))
        for sx in (1, -1): line(d, [(sx * 0.2, MZ + 0.05), (sx * 0.225, MZ + 0.08)], INK, LW * 0.8)
    elif m == 'smirk':
        line(d, bez((-0.15, MZ - 0.01), (0.04, MZ - 0.06), (0.2, MZ + 0.07)))
        line(d, [(0.2, MZ + 0.07), (0.23, MZ + 0.1)], INK, LW * 0.8)
    elif m == 'frown': line(d, bez((-0.17, MZ - 0.05), (0, MZ + 0.05), (0.17, MZ - 0.05)))
    elif m == 'wavy':  line(d, [(-0.15 + 0.3 * i / 20, MZ + 0.025 * math.sin(i / 20 * 3 * math.pi)) for i in range(21)])
    else:
        shapes = {   # open mouths: outline polygon (top, bottom), teeth / tongue flags
            'grin':  (bez((-0.26, MZ + 0.06), (0, MZ + 0.02), (0.26, MZ + 0.06)), bez((0.26, MZ + 0.06), (0, MZ - 0.3), (-0.26, MZ + 0.06)), 'top', True),
            'A':     (bez((-0.13, MZ + 0.04), (0, MZ + 0.07), (0.13, MZ + 0.04)), bez((0.13, MZ + 0.04), (0, MZ - 0.26), (-0.13, MZ + 0.04)), None, True),
            'E':     (bez((-0.2, MZ + 0.03), (0, MZ + 0.05), (0.2, MZ + 0.03)), bez((0.2, MZ + 0.03), (0, MZ - 0.12), (-0.2, MZ + 0.03)), 'top', False),
            'O':     (arc_pts(0, MZ - 0.04, 0.085, 0.1, 0, 180), arc_pts(0, MZ - 0.04, 0.085, 0.1, 180, 360), None, False),
            'U':     (arc_pts(0, MZ - 0.03, 0.05, 0.06, 0, 180), arc_pts(0, MZ - 0.03, 0.05, 0.06, 180, 360), None, False),
            'F':     (bez((-0.14, MZ + 0.02), (0, MZ + 0.03), (0.14, MZ + 0.02)), bez((0.14, MZ + 0.02), (0, MZ - 0.07), (-0.14, MZ + 0.02)), 'top', False),
            'L':     (bez((-0.12, MZ + 0.03), (0, MZ + 0.05), (0.12, MZ + 0.03)), bez((0.12, MZ + 0.03), (0, MZ - 0.19), (-0.12, MZ + 0.03)), 'top', 'up'),
            'shout': (bez((-0.22, MZ + 0.05), (0, MZ + 0.1), (0.22, MZ + 0.05)), bez((0.22, MZ + 0.05), (0, MZ - 0.36), (-0.22, MZ + 0.05)), 'both', True),
            'grit':  ([(-0.24, MZ + 0.06), (0.24, MZ + 0.06)], [(0.22, MZ - 0.1), (-0.22, MZ - 0.1)], 'grit', False),
        }
        top, bot, teeth, tongue = shapes[m]; outline_pts = top + bot
        mask = Image.new('L', (N, N), 0); md = ImageDraw.Draw(mask); md.polygon([P(*p) for p in outline_pts], fill=255)
        layer = Image.new('RGBA', (N, N), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.polygon([P(*p) for p in outline_pts], fill=MOUTH_IN if teeth != 'grit' else TEETH)
        zt = max(p[1] for p in top)
        if tongue is True: ell(ld, 0, min(p[1] for p in bot) + 0.04, 0.12, 0.08, fill=TONGUE)
        if tongue == 'up': ell(ld, 0, MZ - 0.02, 0.07, 0.07, fill=TONGUE)
        if teeth in ('top', 'both'): poly(ld, [(-0.3, zt + 0.1), (0.3, zt + 0.1), (0.3, zt - 0.055), (-0.3, zt - 0.055)], fill=TEETH)
        if teeth == 'both': poly(ld, [(-0.3, min(p[1] for p in bot) - 0.1), (0.3, min(p[1] for p in bot) - 0.1), (0.3, min(p[1] for p in bot) + 0.05), (-0.3, min(p[1] for p in bot) + 0.05)], fill=TEETH)
        if teeth == 'grit':
            line(ld, [(-0.24, MZ - 0.02), (0.24, MZ - 0.02)], INK, LW * 0.6)
            for x in (-0.12, 0, 0.12): line(ld, [(x, MZ + 0.06), (x, MZ - 0.1)], INK, LW * 0.5)
        if teeth == 'top' and m == 'F': pass
        layer.putalpha(Image.composite(layer.getchannel('A'), Image.new('L', (N, N), 0), mask))
        d._image.alpha_composite(layer)
        poly(d, outline_pts, outline=INK, lw=LW * 1.05)

# ------------------------------------------------------------------ compose
def face(expr='neutral', mouth=None, gaze=(0.0, 0.0), blink=0.0, wink=None, moustache='walrus', brow_col=None, lashes=False,
         skin=None, nose_col=None, nose_hi=None, blush_col=None, glasses=None, **over):
    """Returns an RGBA face texture (1024^2). blink 0..1 closes both eyes; wink 'L'/'R' closes one.
    Character styling (set once per character via its spec): moustache 'walrus' | 'thin' | 'none',
    brow_col RGBA tuple, lashes True draws three lash flicks on each open eye.
    Skin-tone styling (None = Petya's defaults, so his cached faces are unchanged): skin RGB (eyelids), nose_col / nose_hi
    RGBA, blush_col RGB; glasses = frame RGBA or None."""
    e = dict(EXPR[expr]); e.update(over)
    if mouth: e['mouth'] = mouth
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    # cheeks / anger flush (soft, under everything)
    soft = Image.new('RGBA', (N, N), (0, 0, 0, 0)); sd = ImageDraw.Draw(soft)
    if e['red'] > 0: ell(sd, 0, -0.05, 0.85, 0.7, fill=(214, 70, 60, int(120 * e['red'])))
    for sx in (1, -1): ell(sd, sx * 0.5, -0.2, 0.15, 0.1, fill=tuple(blush_col or BLUSH)[:3] + (int(200 * e['blush']),))
    img.alpha_composite(soft.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(img)
    for s, sx in (('L', 1), ('R', -1)):
        lid = 1.0 if wink == s else max(e['lid'], blink)
        draw_eye(d, sx, lid, e['lidb'] if lid < 0.93 else 0, e['pup'], *gaze, skin=skin or SKIN)
        draw_brow(d, sx, e['brow'] - (0.04 if wink == s else 0), e['tilt'], e['asym'], brow_col)
        if lashes and lid < 0.93:
            zt = EZ + ERZ * (1 - 2 * lid) * 0.98
            for k in (0.55, 0.8, 1.0):
                x0 = sx * (EX + ERX * k * 0.95); line(d, [(x0, zt - 0.04 * k), (x0 + sx * 0.07, zt + 0.03)], INK, LW * 0.8)
    if glasses: draw_glasses(d, tuple(glasses))
    draw_nose(d, nose_col or NOSE, nose_hi or (255, 205, 190, 255))
    draw_mouth(d, e['mouth'])
    draw_moustache(d, 1.0 if e['mouth'] in ('grin', 'A', 'shout', 'O', 'L', 'E') else 0.0, moustache)
    return img.resize((1024, 1024), Image.LANCZOS)

_CACHE = os.path.join(CACHE, 'faces')
def face_file(**kw):
    os.makedirs(_CACHE, exist_ok=True)
    key = hashlib.md5(repr(sorted(kw.items())).encode()).hexdigest()[:12]; p = f'{_CACHE}/{key}.png'
    if not os.path.exists(p): face(**kw).save(p)
    return p

if __name__ == '__main__':   # expression + viseme sheet for review
    tiles = [(k, dict(expr=k)) for k in EXPR] + [(f'viseme {v}', dict(expr='talking', mouth=v)) for v in VISEMES] + \
            [('blink', dict(expr='smiling', blink=1.0)), ('wink', dict(expr='happy', wink='L')), ('look left-up', dict(expr='neutral', gaze=(-1, 0.6))), ('grit (scared)', dict(expr='surprised', mouth='grit'))]
    from PIL import ImageFont
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    cols = 5; S = 300; sheet = Image.new('RGB', (cols * S, ((len(tiles) + cols - 1) // cols) * (S + 40)), (235, 232, 226))
    for i, (name, kw) in enumerate(tiles):
        base = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); bd = ImageDraw.Draw(base)
        bd.ellipse([2, 2, 1021, 1021], fill=SKIN + (255,), outline=INK, width=16)
        base.alpha_composite(face(**kw)); x, y = (i % cols) * S, (i // cols) * (S + 40)
        sheet.paste(base.resize((S - 20, S - 20), Image.LANCZOS), (x + 10, y + 10), base.resize((S - 20, S - 20), Image.LANCZOS))
        ImageDraw.Draw(sheet).text((x + 12, y + S - 6), name, fill=(30, 30, 30), font=f)
    p = os.path.join(out_dir('engine_checks'), 'face_sheet.png'); sheet.save(p); print(p)
