# Screen artwork for the Mangalyaan control room, drawn with PIL (our own graphics, no real agency logos or UI).
# Each function returns a PNG path (cached in TOON3D_CACHE/screens); the set maps them onto emissive panels.
import os, math, hashlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from paths import CACHE

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
BG = (6, 18, 34); GRID = (20, 60, 90); CYAN = (90, 220, 255); AMBER = (255, 190, 70); GREEN = (90, 255, 150); RED = (255, 80, 70)

def _f(p, s): return ImageFont.truetype(p, s)
def _cache(name, **kw):
    d = os.path.join(CACHE, 'screens'); os.makedirs(d, exist_ok=True)
    return os.path.join(d, name + '_' + hashlib.md5(repr(sorted(kw.items())).encode()).hexdigest()[:10] + '.png')

def _grid(d, w, h, step=64):
    for x in range(0, w, step): d.line([(x, 0), (x, h)], fill=GRID, width=1)
    for y in range(0, h, step): d.line([(0, y), (w, y)], fill=GRID, width=1)

def wall(countdown='T-00:00:12', status='MARS ORBIT INSERTION', state='wait', w=1600, h=900):
    """Big wall screen. Top centre: huge countdown (reads behind the characters' heads). Lower left: Mars + the incoming
    path + the capture orbit. Lower right: three bars. Bottom: status bar.
    state: 'wait' (amber, burn pending) | 'done' (green, orbit drawn closed)."""
    p = _cache('wall2', countdown=countdown, status=status, state=state, w=w, h=h)
    if os.path.exists(p): return p
    img = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(img); _grid(d, w, h)
    col = GREEN if state == 'done' else AMBER
    # countdown, top centre
    f = _f(MONO, 190); tw = d.textlength(countdown, font=f); d.text(((w - tw) / 2, 20), countdown, font=f, fill=col)
    lab = 'ENGINE BURN' if state != 'done' else 'BURN COMPLETE'
    f2 = _f(FONT, 40); tw = d.textlength(lab, font=f2); d.text(((w - tw) / 2, 230), lab, font=f2, fill=CYAN)
    # Mars, path, orbit (lower left)
    cx, cy, R = int(w * 0.3), int(h * 0.6), int(h * 0.11)
    box = [cx - R * 2.6, cy - R * 1.5, cx + R * 2.6, cy + R * 1.5]
    if state == 'done': d.ellipse(box, outline=GREEN, width=6)
    else:
        for a in range(0, 360, 12): d.arc(box, a, a + 6, fill=(120, 110, 70), width=4)
    pts = [(cx + R * 2.6 + (1 - t) ** 2 * 420, cy - (1 - t) * 200) for t in [i / 30 for i in range(31)]]
    d.line(pts, fill=CYAN, width=6); px, py = pts[-1]; d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=col)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(214, 100, 52), outline=(255, 170, 120), width=3)
    d.ellipse([cx - R * 0.6, cy - R * 0.3, cx - R * 0.1, cy + R * 0.1], fill=(170, 70, 38))
    d.chord([cx - R, cy - R, cx + R, cy + R], 240, 300, fill=(250, 235, 225))
    d.text((cx - 40, cy + R + 10), 'MARS', font=_f(FONT, 30), fill=CYAN)
    # bars (lower right)
    x0 = int(w * 0.62)
    for i, (lab, v) in enumerate((('FUEL', 0.32), ('SPEED', 0.78), ('SIGNAL', 0.55))):
        y = int(h * 0.36) + i * 95
        d.text((x0, y), lab, font=_f(FONT, 30), fill=CYAN)
        d.rectangle([x0, y + 42, x0 + 440, y + 66], outline=CYAN, width=2)
        d.rectangle([x0 + 4, y + 46, x0 + 4 + int(432 * v), y + 62], fill=col)
    d.rectangle([0, h - 110, w, h], fill=(10, 34, 60)); d.rectangle([0, h - 110, w, h - 104], fill=col)
    f3 = _f(FONT, 58); tw = d.textlength(status, font=f3); d.text(((w - tw) / 2, h - 92), status, font=f3, fill=col)
    img.save(p); return p

def console(kind=0, w=640, h=400, tint=CYAN):
    """Small desk monitor: kind 0 = waveform, 1 = telemetry text, 2 = mini orbit map."""
    p = _cache('con', kind=kind, w=w, h=h, tint=tint)
    if os.path.exists(p): return p
    img = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(img); _grid(d, w, h, 40)
    if kind == 0:
        for k, c in enumerate((tint, AMBER)):
            pts = [(x, h * (0.4 + 0.25 * k) + 40 * math.sin(x / (30 + 20 * k)) * math.cos(x / 97.0)) for x in range(0, w, 4)]
            d.line(pts, fill=c, width=4)
    elif kind == 1:
        f = _f(MONO, 30)
        for i, line in enumerate(('ENGINE  ARMED', 'ATTITUDE  OK', 'TEMP  NOMINAL', 'LINK  OK', 'BURN  READY')):
            d.text((24, 24 + i * 70), line, font=f, fill=tint if i != 4 else AMBER)
    else:
        d.ellipse([w / 2 - 60, h / 2 - 60, w / 2 + 60, h / 2 + 60], fill=(214, 100, 52))
        d.ellipse([w / 2 - 220, h / 2 - 140, w / 2 + 220, h / 2 + 140], outline=tint, width=4)
        d.ellipse([w / 2 + 200, h / 2 - 20, w / 2 + 236, h / 2 + 16], fill=AMBER)
    img.save(p); return p
