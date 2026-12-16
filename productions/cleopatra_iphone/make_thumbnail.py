# Thumbnail 1080x1920: graded full-size still of shot 07 (t=1.8 s) + 3-line headline and a years badge (phone stays visible).
#   SPP=8 OUTDIR=/tmp/thumb python productions/cleopatra_iphone/film.py still 07 1.8
#   python productions/cleopatra_iphone/make_thumbnail.py /tmp/thumb/07_0054.png
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'studio', 'toon3d', 'tools'))
from post_grade import grade
grade(sys.argv[1], '/tmp/_thumb_g.png'); im = Image.open('/tmp/_thumb_g.png').convert('RGB')
d = ImageDraw.Draw(im); W = 1080; INK = (20, 16, 24)
def font(sz):
    f = ImageFont.truetype(os.path.join(REPO, 'fonts', 'Montserrat-Variable.ttf'), sz)
    try: f.set_variation_by_name('ExtraBold')
    except Exception: pass
    return f
def center(y, s, f, fill, stroke=14):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=INK)
# soft dark band behind the headline for contrast over the sky
band = Image.new('L', im.size, 0); bd = ImageDraw.Draw(band); bd.rectangle((0, 0, W, 600), fill=130)
from PIL import ImageFilter
im.paste((10, 8, 14), (0, 0), band.filter(ImageFilter.GaussianBlur(60))); d = ImageDraw.Draw(im)
center(160, 'CLEOPATRA LIVED', font(92), (255, 255, 255))
center(280, 'CLOSER TO iPHONE', font(96), (255, 216, 74))
center(400, 'THAN TO THE PYRAMID', font(70), (255, 255, 255), 10)
f = font(70); s = '2,075 vs 2,500 YRS'; tw = d.textlength(s, font=f); x0 = (W - tw) / 2 - 50
d.rounded_rectangle((x0, 1580, x0 + tw + 100, 1710), radius=65, fill=(226, 60, 60), outline=INK, width=8)
d.text((x0 + 50, 1595), s, font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=INK)
out = os.path.join(HERE, 'thumbnail.jpg'); im.save(out, quality=90); print(out, im.size)
