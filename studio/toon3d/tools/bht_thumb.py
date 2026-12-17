"""Big Head Tales thumbnail (1080x1920, also the Short's first 0.5 s): a full-size still + 2-line headline + a badge.
    python studio/toon3d/tools/bht_thumb.py <film> <still.png> "LINE ONE" "LINE TWO" [BADGE]
Writes productions/<film>/thumbnail.jpg. Renders the still first with: SPP=8 film.py still <shot> <t>.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bht_assemble import font, YELLOW, WHITE, INK, REPO

film, src, l1, l2 = sys.argv[1:5]; badge = sys.argv[5] if len(sys.argv) > 5 else None
im = Image.open(src).convert('RGB').resize((1080, 1920))
sys.path.insert(0, os.path.join(REPO, 'studio', 'toon3d', 'tools'))
try:
    from post_grade import grade
    grade(src, '/tmp/_thumb_g.png'); im = Image.open('/tmp/_thumb_g.png').convert('RGB').resize((1080, 1920))
except Exception as e:
    print('no grade:', e)
shade = Image.new('L', (1080, 1920), 0); ds = ImageDraw.Draw(shade)
for y in range(620): ds.line([(0, y), (1080, y)], fill=int(200 * (1 - y / 620) ** 1.4))
im = Image.composite(Image.new('RGB', im.size, (12, 10, 18)), im, shade)
d = ImageDraw.Draw(im)
def fit(s, size):
    f = font(size)
    while d.textlength(s, font=f) > 1000 and size > 50: size -= 6; f = font(size)
    return f
for y, s, col, size in ((130, l1, WHITE, 120), (275, l2, YELLOW, 132)):
    f = fit(s, size); w = d.textlength(s, font=f); d.text(((1080 - w) / 2, y), s, font=f, fill=col, stroke_width=12, stroke_fill=INK)
if badge:
    f = font(84); w = d.textlength(badge, font=f); x0, y0 = 1080 - w - 110, 1500
    d.rounded_rectangle([x0 - 30, y0 - 18, x0 + w + 30, y0 + 104], 34, fill=(214, 52, 44), outline=INK, width=8)
    d.text((x0, y0), badge, font=f, fill=WHITE)
out = os.path.join(REPO, 'productions', film, 'thumbnail.jpg'); im.save(out, quality=90); print('thumbnail', out)
