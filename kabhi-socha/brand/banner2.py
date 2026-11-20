from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
W,H=2560,1440; CY=H//2
NAVY=(14,20,52); YEL=(255,201,40); CORAL=(255,92,64); WHITE=(255,255,255)
DEV=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",s)
SER=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Bold.ttf",s)
POP=lambda s: ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",s)
# background: deep navy with warm spotlight behind the title
bg=Image.new("RGB",(W,H),NAVY)
g=Image.new("L",(W,H),0); ImageDraw.Draw(g).ellipse([W/2-900,CY-420,W/2+900,CY+420],fill=255); g=g.filter(ImageFilter.GaussianBlur(220))
bg=Image.composite(Image.new("RGB",(W,H),(52,48,120)),bg,g)
d=ImageDraw.Draw(bg)
# faint dotted pattern of tiny question marks (texture)
random.seed(2)
for i in range(260):
    x,y=random.randint(0,W),random.randint(0,H); d.text((x,y),"?",font=POP(random.randint(22,46)),fill=(40,48,100))
def tile(path,label,ang,sz=255):
    ph=Image.open(path).convert("RGB"); w,h=ph.size; s=min(w,h); ph=ph.crop(((w-s)//2,(h-s)//2+int(s*.05),(w+s)//2,(h+s)//2+int(s*.05)) if h>w else None).resize((sz,sz))
    card=Image.new("RGBA",(sz+30,sz+100),(255,255,255,255)); card.paste(ph,(15,15))
    cd=ImageDraw.Draw(card); cd.text(((sz+30)//2,sz+57),label,font=DEV(34),fill=NAVY,anchor="mm")
    # coral "?" sticker
    st=Image.new("RGBA",(96,96)); sd=ImageDraw.Draw(st); sd.ellipse([0,0,95,95],fill=CORAL); sd.text((48,46),"?",font=POP(66),fill=WHITE,anchor="mm")
    card.alpha_composite(st,(sz-60,-0) if False else (sz-62,4))
    card=card.rotate(ang,expand=True,resample=Image.BICUBIC)
    shadow=Image.new("RGBA",card.size,(0,0,0,0)); shadow.putalpha(card.getchannel("A").point(lambda v:int(v*.55)))
    return card, shadow.filter(ImageFilter.GaussianBlur(14))
def place(p,l,a,x,y,sz=255):
    c,s=tile(p,l,a,sz)
    bg.paste((0,0,0),(int(x-c.width//2+14),int(y-c.height//2+22)),s)
    bg.paste(c,(int(x-c.width//2),int(y-c.height//2)),c)
# desktop side zones (outside the 1546 safe area): one full card each
place("b/b_button.jpg","4 छेद क्यों?",-6,255,CY)
place("b/b_cap.jpg","21 दाँते क्यों?",6,2305,CY)
# TV bands: card rows above and below
top=[("b/b_jeans.jpg","छोटी जेब क्यों?",5),("b/x_chai.jpg","चाय में डुबाओ?",-4),("b/b_window.jpg","खिड़की में छेद?",6),("b/x_oven.jpg","ओवन का राज़?",-5),("b/b_pencil.jpg","पेंसिल का रबर?",4),("b/x_roller.jpg","ये मशीन क्या है?",-6)]
bot=[("b/b_biscuit.jpg","बिस्किट में छेद?",-5),("b/x_hook.jpg","ये छेद क्यों?",6),("b/b_button.jpg","4 छेद क्यों?",-4),("b/b_cap.jpg","21 दाँते क्यों?",5),("b/b_jeans.jpg","छोटी जेब क्यों?",-6),("b/b_window.jpg","खिड़की में छेद?",4)]
for i,(p,l,a) in enumerate(top): place(p,l,a,215+i*426,CY-470,240)
for i,(p,l,a) in enumerate(bot): place(p,l,a,215+i*426+(110 if i%2 else 0)*0,CY+470,240)
d=ImageDraw.Draw(bg)
# center lockup inside the 1546x423 safe zone: logo | title / tagline / pill
LS=330
logo=Image.open("kabhi_socha_logo.png").resize((LS,LS),Image.LANCZOS)
mk=Image.new("L",(LS,LS),0); ImageDraw.Draw(mk).ellipse([0,0,LS-1,LS-1],fill=255)
title="कभी सोचा?"; tf=SER(165); tw=d.textlength(title,font=tf)
sub="रोज़ की चीज़ों के पीछे छुपी असली वजह"; sf=DEV(56); sw=d.textlength(sub,font=sf)
blk=max(tw,sw); gx=W/2-(LS+50+blk)/2
ring=Image.new("L",(LS+18,LS+18),0); ImageDraw.Draw(ring).ellipse([0,0,LS+17,LS+17],fill=255)
bg.paste(WHITE,(int(gx)-9,CY-LS//2-9),ring); bg.paste(logo,(int(gx),CY-LS//2),mk)
tx=gx+LS+50
d.text((tx+5,CY-80+7),title,font=tf,fill=(0,0,0),anchor="lm"); d.text((tx,CY-80),title,font=tf,fill=YEL,anchor="lm")
d.text((tx,CY+55),sub,font=sf,fill=WHITE,anchor="lm")
pf=DEV(40); a,b="हर दिन एक नया सवाल","60 सेकंड में जवाब"; wa=d.textlength(a,font=pf); wb=d.textlength(b,font=pf)
d.rounded_rectangle([tx,CY+100,tx+wa+wb+100,CY+164],radius=28,fill=CORAL)
d.text((tx+32,CY+132),a,font=pf,fill=WHITE,anchor="lm"); d.text((tx+68+wa,CY+132),b,font=pf,fill=WHITE,anchor="lm")
d.ellipse([tx+44+wa,CY+126,tx+56+wa,CY+138],fill=WHITE)
ov=Image.new("L",(W,H),0); od=ImageDraw.Draw(ov); od.rectangle([0,0,W,CY-212],fill=70); od.rectangle([0,CY+212,W,H],fill=70)
bg=Image.composite(Image.new("RGB",(W,H),NAVY),bg,ov)
bg.save("kabhi_socha_banner.png")
# previews: mobile crop (1546x423 center) and desktop band (2560x423)
bg.crop(((W-1546)//2,CY-212,(W+1546)//2,CY+211)).save("prev_mobile.png")
bg.crop((0,CY-212,W,CY+211)).resize((1280,212)).save("prev_desktop.png")
