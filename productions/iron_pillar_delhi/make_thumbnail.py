# Thumbnail 1080x1920: graded full-size still of shot 01 (t=3.6 s, looking up the pillar) + 2-line headline, sub-line box and a date badge.
#   SPP=8 OUTDIR=/tmp/thumb python productions/iron_pillar_delhi/film.py still 01 3.6
#   python productions/iron_pillar_delhi/make_thumbnail.py /tmp/thumb/01_0108.png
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
band = Image.new('L', im.size, 0); bd = ImageDraw.Draw(band); bd.rectangle((0, 0, W, 560), fill=120)
from PIL import ImageFilter
im.paste((10, 8, 14), (0, 0), band.filter(ImageFilter.GaussianBlur(60))); d = ImageDraw.Draw(im)
center(160, '1,600 YEARS OLD', font(86), (255, 255, 255))
center(285, 'BARELY RUSTED', font(104), (255, 216, 74))
f = font(62); y0 = 1210
d.rounded_rectangle((40, y0, W - 40, y0 + 240), radius=36, fill=(255, 255, 255), outline=INK, width=8)
for i, s in enumerate(('THE IRON PILLAR', 'OF DELHI')):
    tw = d.textlength(s, font=f); d.text(((W - tw) / 2, y0 + 38 + i * 88), s, font=f, fill=INK)
f = font(84); s = 'c. 400 AD'; tw = d.textlength(s, font=f); x0 = (W - tw) / 2 - 50
d.rounded_rectangle((x0, 1520, x0 + tw + 100, 1650), radius=65, fill=(226, 60, 60), outline=INK, width=8)
d.text((x0 + 50, 1535), s, font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=INK)
out = os.path.join(HERE, 'thumbnail.jpg'); im.save(out, quality=90); print(out, im.size)
