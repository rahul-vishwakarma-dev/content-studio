from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
S=2400
YEL=(255,201,40); NAVY=(16,24,58); CORAL=(255,92,64); WHITE=(255,255,255)
im=Image.new("RGB",(S,S),YEL)
glow=Image.new("L",(S,S),0); ImageDraw.Draw(glow).ellipse([S*.15,S*.05,S*.85,S*.75],fill=110); glow=glow.filter(ImageFilter.GaussianBlur(S*.12))
im=Image.composite(Image.new("RGB",(S,S),(255,230,130)),im,glow)
f=ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",int(S*.95))
# glyph mask
m=Image.new("L",(S,S),0); md=ImageDraw.Draw(m); md.text((S*.5,S*.53),"?",font=f,fill=255,anchor="mm")
bb=m.getbbox(); print(bb)
# split dot: find gap rows
import numpy as np
a=np.array(m); rows=a.sum(1)>0; ys=np.where(rows)[0]
gaps=[y for y in range(ys[0],ys[-1]) if not rows[y]]
dot_top=gaps[-1]+1 if gaps else int(bb[3]-S*.12)
body=m.copy(); ImageDraw.Draw(body).rectangle([0,dot_top,S,S],fill=0)
dot=m.copy(); ImageDraw.Draw(dot).rectangle([0,0,S,dot_top],fill=0)
# shadow
sh=m.filter(ImageFilter.GaussianBlur(S*.012)).point(lambda v:int(v*.45))
im.paste((190,135,0),(int(S*.02),int(S*.025)),sh)
im.paste(NAVY,(0,0),body); 
db=dot.getbbox(); dc=((db[0]+db[2])/2,(db[1]+db[3])/2); dr=(db[2]-db[0])/2*1.15
d=ImageDraw.Draw(im); d.ellipse([dc[0]-dr,dc[1]-dr,dc[0]+dr,dc[1]+dr],fill=CORAL)
# eye on the hook's left tip area (top-left of glyph)
b=body.getbbox(); bw=b[2]-b[0]; bh=b[3]-b[1]
ex,ey=b[0]+bw*.52,b[1]+bh*.30; er=bw*.17
d.ellipse([ex-er,ey-er,ex+er,ey+er],fill=WHITE)
pr=er*.56; px,py=ex+er*.25,ey-er*.2; d.ellipse([px-pr,py-pr,px+pr,py+pr],fill=NAVY)
hr=pr*.33; d.ellipse([px+pr*.3-hr,py-pr*.35-hr,px+pr*.3+hr,py-pr*.35+hr],fill=WHITE)
# aha sparkles inside the safe circle (top-right)
ox,oy=b[2]-S*.01,b[1]+S*.1
for ang in (-60,-20,20):
    ra=math.radians(ang); r1,r2=S*.035,S*.1
    d.line([ox+math.cos(ra)*r1,oy+math.sin(ra)*r1,ox+math.cos(ra)*r2,oy+math.sin(ra)*r2],fill=CORAL,width=int(S*.032))
out=im.resize((800,800),Image.LANCZOS); out.save("kabhi_socha_logo.png")
pv=Image.new("RGB",(720,260),(15,15,15)); x=20
for s in [200,98,48,32]:
    mk=Image.new("L",(s,s),0); ImageDraw.Draw(mk).ellipse([0,0,s-1,s-1],fill=255)
    pv.paste(out.resize((s,s),Image.LANCZOS),(x,130-s//2),mk); x+=s+40
pv.save("preview.png")
