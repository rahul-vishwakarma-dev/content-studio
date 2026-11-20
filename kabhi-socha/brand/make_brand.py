from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
N="/usr/share/fonts/truetype/noto/"
DEV=lambda s: ImageFont.truetype(N+"NotoSansDevanagari-Bold.ttf", s)
LAT=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", s)
NAVY=(14,22,52); NAVY2=(30,46,102); YEL=(255,201,40); CORAL=(255,99,88); WHITE=(245,246,250); LINE=(120,140,210)

def grad(w,h):
    im=Image.new("RGB",(w,h)); d=ImageDraw.Draw(im)
    cx,cy=w/2,h/2; R=math.hypot(cx,cy)
    for y in range(0,h,2):
        for x in range(0,w,8): pass
    # radial: draw concentric ellipses
    for i in range(120,0,-1):
        t=i/120; c=tuple(int(NAVY[k]+(NAVY2[k]-NAVY[k])*(1-t)) for k in range(3))
        d.ellipse([cx-R*t*1.1,cy-R*t*0.9,cx+R*t*1.1,cy+R*t*0.9],fill=c)
    return im

# ---- doodles of everyday things (outline style)
def biscuit(d,x,y,s,c,w):
    d.rounded_rectangle([x-s,y-s*0.7,x+s,y+s*0.7],radius=s*0.15,outline=c,width=w)
    for i in range(-2,3):
        for j in (-1,0,1): d.ellipse([x+i*s*0.35-w,y+j*s*0.35-w,x+i*s*0.35+w,y+j*s*0.35+w],fill=c)
def button(d,x,y,s,c,w):
    d.ellipse([x-s,y-s,x+s,y+s],outline=c,width=w); d.ellipse([x-s*0.75,y-s*0.75,x+s*0.75,y+s*0.75],outline=c,width=max(1,w//2))
    for a,b in ((-1,-1),(1,-1),(-1,1),(1,1)): r=s*0.13; d.ellipse([x+a*s*0.25-r,y+b*s*0.25-r,x+a*s*0.25+r,y+b*s*0.25+r],fill=c)
def window(d,x,y,s,c,w):
    d.rounded_rectangle([x-s*0.7,y-s,x+s*0.7,y+s],radius=s*0.6,outline=c,width=w)
    d.rounded_rectangle([x-s*0.5,y-s*0.78,x+s*0.5,y+s*0.78],radius=s*0.45,outline=c,width=max(1,w//2))
    r=s*0.06; d.ellipse([x-r,y+s*0.55-r,x+r,y+s*0.55+r],fill=c)
def pencil(d,x,y,s,c,w):
    d.rectangle([x-s*1.2,y-s*0.22,x+s*0.8,y+s*0.22],outline=c,width=w)
    d.polygon([(x+s*0.8,y-s*0.22),(x+s*1.3,y),(x+s*0.8,y+s*0.22)],outline=c,width=w)
    d.line([x-s*0.9,y-s*0.22,x-s*0.9,y+s*0.22],fill=c,width=w)
def cap(d,x,y,s,c,w):
    pts=[]
    for i in range(42):
        a=i/42*2*math.pi; r=s if i%2 else s*0.88; pts.append((x+r*math.cos(a),y+r*math.sin(a)))
    d.polygon(pts,outline=c,width=w); d.ellipse([x-s*0.6,y-s*0.6,x+s*0.6,y+s*0.6],outline=c,width=max(1,w//2))
def key(d,x,y,s,c,w,f):
    d.rounded_rectangle([x-s,y-s,x+s,y+s],radius=s*0.25,outline=c,width=w)
    d.text((x,y-s*0.1),"F",font=LAT(int(s*1.1)),fill=c,anchor="mm"); d.line([x-s*0.3,y+s*0.6,x+s*0.3,y+s*0.6],fill=c,width=w)
def bulb(d,x,y,s,c,w):
    d.ellipse([x-s*0.7,y-s,x+s*0.7,y+s*0.4],outline=c,width=w)
    d.rectangle([x-s*0.35,y+s*0.4,x+s*0.35,y+s*0.8],outline=c,width=w)
    for a in range(-60,61,30):
        r=math.radians(a-90); d.line([x+math.cos(r)*s*1.0,y-s*0.3+math.sin(r)*s*1.0,x+math.cos(r)*s*1.35,y-s*0.3+math.sin(r)*s*1.35],fill=c,width=w)
DOOD=[biscuit,button,window,pencil,cap,key,bulb]

def qmark(d,cx,cy,s,col,dotfn=None):
    # big "?" drawn with arcs
    w=int(s*0.24)
    d.arc([cx-s*0.62,cy-s*1.15,cx+s*0.62,cy+s*0.05],start=180,end=40,fill=col,width=w)
    # stem curve
    d.line([(cx+s*0.47,cy-s*0.35),(cx+s*0.05,cy+s*0.08)],fill=col,width=w)
    d.line([(cx+s*0.05,cy+s*0.02),(cx+s*0.05,cy+s*0.42)],fill=col,width=w)
    for p in [(cx+s*0.05,cy+s*0.08),(cx+s*0.05,cy+s*0.42),(cx-s*0.62+w/2,cy-s*0.55)]:
        d.ellipse([p[0]-w/2,p[1]-w/2,p[0]+w/2,p[1]+w/2],fill=col)
    return (cx+s*0.05, cy+s*0.78, w)

SS=2
# ================= BANNER 2560x1440 (safe 1546x423 centered)
W,H=2560*SS,1440*SS
im=grad(W,H).convert("RGBA")
lay=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(lay)
random.seed(4)
spots=[]
for gx in range(0,W,int(330*SS)):
    for gy in range(0,H,int(330*SS)):
        x=gx+random.randint(40,260)*SS; y=gy+random.randint(40,260)*SS
        if abs(x-W/2)<900*SS and abs(y-H/2)<420*SS: continue
        f=random.choice(DOOD); s=random.randint(48,78)*SS
        c=LINE+(70,)
        if f is key: f(d,x,y,s*0.7,c,4*SS,None)
        else: f(d,x,y,s,c,4*SS)
im=Image.alpha_composite(im,lay)
# glow behind title
g=Image.new("RGBA",(W,H)); gd=ImageDraw.Draw(g)
gd.ellipse([W/2-950*SS,H/2-330*SS,W/2+950*SS,H/2+330*SS],fill=(255,201,40,40))
im=Image.alpha_composite(im,g.filter(ImageFilter.GaussianBlur(160*SS)))
d=ImageDraw.Draw(im)
title="कभी सोचा"
f=DEV(250*SS)
tw=d.textlength(title,font=f)
qx=W/2+ (tw/2) - 60*SS
x0=W/2-tw/2-110*SS; ty=H/2-55*SS
d.text((x0+8*SS,ty+10*SS),title,font=f,fill=(0,0,0,120),anchor="lm")
d.text((x0,ty),title,font=f,fill=YEL,anchor="lm")
# coral circle with ?
cx=x0+tw+185*SS; r=150*SS
d.ellipse([cx-r,ty-r,cx+r,ty+r],fill=CORAL)
d.text((cx,ty+8*SS),"?",font=LAT(250*SS),fill=WHITE,anchor="mm")
sub="रोज़ की चीज़ों के पीछे छुपी वजह"
d.text((W/2,H/2+165*SS),sub,font=DEV(78*SS),fill=WHITE,anchor="mm")
# pill
pf=DEV(42*SS); a,b="हर दिन","एक नया सवाल"; wa,wb=d.textlength(a,font=pf),d.textlength(b,font=pf); gap=50*SS
pw=wa+gap+wb; py=H/2+270*SS; x=W/2-pw/2
d.rounded_rectangle([x-40*SS,py-38*SS,x+pw+40*SS,py+38*SS],radius=38*SS,outline=YEL,width=4*SS)
d.text((x,py),a,font=pf,fill=YEL,anchor="lm"); d.text((x+wa+gap,py),b,font=pf,fill=YEL,anchor="lm")
r=7*SS; cx2=x+wa+gap/2; d.ellipse([cx2-r,py-r+4*SS,cx2+r,py+r+4*SS],fill=YEL)
im.convert("RGB").resize((2560,1440),Image.LANCZOS).save("kabhi_socha_banner.png")

# ================= ICON 800x800
S=800*SS
ic=grad(S,S).convert("RGBA"); d=ImageDraw.Draw(ic)
r=330*SS; d.ellipse([S/2-r,S/2-r,S/2+r,S/2+r],fill=YEL)
d.text((S/2,S/2-70*SS),"?",font=LAT(430*SS),fill=NAVY,anchor="mm")
# small coral spark (curiosity) top-right
for a in (-70,-40,-10):
    rr=math.radians(a); x1=S/2+math.cos(rr)*350*SS; y1=S/2+math.sin(rr)*350*SS
    d.line([x1,y1,S/2+math.cos(rr)*395*SS,S/2+math.sin(rr)*395*SS],fill=CORAL,width=18*SS)
d.text((S/2,S/2+215*SS),"कभी सोचा",font=DEV(88*SS),fill=NAVY,anchor="mm")
ic.convert("RGB").resize((800,800),Image.LANCZOS).save("kabhi_socha_icon.png")
