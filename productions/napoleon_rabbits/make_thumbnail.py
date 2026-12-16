# Thumbnail 1080x1920: graded full-size still of shot 05 (t=2.6 s, the rabbit pile) + headline at the bottom, a "TRUE STORY" badge.
#   SPP=8 OUTDIR=/tmp/thumb python productions/napoleon_rabbits/film.py still 05 2.6
#   python productions/napoleon_rabbits/make_thumbnail.py /tmp/thumb/05_0078.png
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'studio', 'toon3d', 'tools'))
from post_grade import grade
grade(sys.argv[1], '/tmp/_thumb_g.png'); im = Image.open('/tmp/_thumb_g.png').convert('RGB')
W = 1080; INK = (20, 16, 24)
def font(sz):
    f = ImageFont.truetype(os.path.join(REPO, 'fonts', 'Montserrat-Variable.ttf'), sz)
    try: f.set_variation_by_name('ExtraBold')
    except Exception: pass
    return f
band = Image.new('L', im.size, 0); ImageDraw.Draw(band).rectangle((0, 1500, W, 1920), fill=150)
im.paste((10, 8, 14), (0, 0), band.filter(ImageFilter.GaussianBlur(60))); d = ImageDraw.Draw(im)
def center(y, s, f, fill, stroke=14):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=INK)
center(1560, 'NAPOLEON VS', font(104), (255, 255, 255))
center(1690, 'RABBITS', font(150), (255, 216, 74))
f = font(64); s = 'TRUE STORY'; tw = d.textlength(s, font=f); x0 = (W - tw) / 2 - 46
d.rounded_rectangle((x0, 110, x0 + tw + 92, 220), radius=55, fill=(226, 60, 60), outline=INK, width=8)
d.text((x0 + 46, 123), s, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=INK)
out = os.path.join(HERE, 'thumbnail.jpg'); im.save(out, quality=90); print(out, im.size)
