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

def message(lines, col=GREEN, sub=None, w=1600, h=900, tick=False):
    """Big centred headline lines (e.g. FIRST ASIAN NATION AT MARS / FIRST TRY), optional small sub line, optional tick."""
    p = _cache('msg', lines=tuple(lines), col=col, sub=sub, w=w, h=h, tick=tick)
    if os.path.exists(p): return p
    img = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(img); _grid(d, w, h)
    y = 120
    for i, ln in enumerate(lines):
        f = _f(FONT, 120 if i == 0 else 150)
        while d.textlength(ln, font=f) > w - 120: f = _f(FONT, f.size - 6)
        tw = d.textlength(ln, font=f); d.text(((w - tw) / 2, y), ln, font=f, fill=col if i else CYAN); y += f.size + 60
    if tick:
        cx, cy = w // 2, y + 110; d.line([(cx - 90, cy), (cx - 20, cy + 70), (cx + 110, cy - 80)], fill=GREEN, width=34, joint='curve')
    if sub:
        f = _f(FONT, 44); tw = d.textlength(sub, font=f); d.text(((w - tw) / 2, h - 90), sub, font=f, fill=CYAN)
    img.save(p); return p

def bars(title, rows, w=1600, h=900):
    """Comparison bars: rows = [(label, value 0..1, colour, value_text)]."""
    p = _cache('bars', title=title, rows=tuple(rows), w=w, h=h)
    if os.path.exists(p): return p
    img = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(img); _grid(d, w, h)
    f = _f(FONT, 76); tw = d.textlength(title, font=f); d.text(((w - tw) / 2, 50), title, font=f, fill=CYAN)
    for i, (lab, v, c, txt) in enumerate(rows):
        y = 250 + i * 300
        d.text((90, y), lab, font=_f(FONT, 58), fill=(230, 240, 255))
        d.rectangle([90, y + 90, 90 + int((w - 520) * v), y + 210], fill=c)
        d.text((110 + int((w - 520) * v), y + 105), txt, font=_f(FONT, 80), fill=c)
    img.save(p); return p

def plan(w=1600, h=900):
    """The idea: loops around Earth, each wider, then the arrow to Mars."""
    p = _cache('plan', w=w, h=h)
    if os.path.exists(p): return p
    img = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(img); _grid(d, w, h)
    ex, ey = 330, 470
    for i, (a, b) in enumerate(((130, 100), (190, 130), (260, 165), (340, 200), (430, 240))):
        d.ellipse([ex - 70, ey - b, ex - 70 + 2 * a, ey + b], outline=AMBER if i < 4 else GREEN, width=6)
    d.ellipse([ex - 55, ey - 55, ex + 55, ey + 55], fill=(60, 130, 220), outline=CYAN, width=4)
    d.line([(ex + 790, ey), (1380, 250)], fill=GREEN, width=10); d.polygon([(1380, 250), (1330, 255), (1365, 295)], fill=GREEN)
    d.ellipse([1360, 150, 1500, 290], fill=(214, 100, 52))
    f = _f(FONT, 64); d.text((90, 50), 'PLAN: GO ROUND AND ROUND, THEN GO', font=f, fill=CYAN)
    d.text((ex - 60, ey + 90), 'EARTH', font=_f(FONT, 34), fill=CYAN); d.text((1365, 300), 'MARS', font=_f(FONT, 34), fill=CYAN)
    img.save(p); return p

def whiteboard(w=1200, h=800):
    """Hand-drawn marker sketch on white: Earth, growing loops, an arrow to Mars, a happy little probe."""
    p = _cache('wb', w=w, h=h)
    if os.path.exists(p): return p
    img = Image.new('RGB', (w, h), (246, 246, 240)); d = ImageDraw.Draw(img); BLUE = (40, 70, 160); RED_ = (200, 50, 40)
    ex, ey = 300, 430
    for a, b in ((100, 80), (150, 110), (210, 140), (280, 175)):
        d.ellipse([ex - 60, ey - b, ex - 60 + 2 * a, ey + b], outline=BLUE, width=7)
    d.ellipse([ex - 45, ey - 45, ex + 45, ey + 45], outline=BLUE, width=8)
    d.line([(ex + 500, ey - 20), (1000, 200)], fill=RED_, width=9); d.polygon([(1000, 200), (950, 205), (985, 245)], fill=RED_)
    d.ellipse([990, 110, 1120, 240], outline=RED_, width=8)
    f = _f(FONT, 54); d.text((60, 40), 'LOOP... LOOP... LOOP... GO!', font=f, fill=BLUE)
    d.text((1000, 260), 'MARS', font=_f(FONT, 40), fill=RED_)
    img.save(p); return p
