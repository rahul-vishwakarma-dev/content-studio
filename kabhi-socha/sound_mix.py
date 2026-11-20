import json, numpy as np, soundfile as sf, subprocess
sr=48000; DUR=40.6
plan=json.load(open('plan.json'))
def wt(pre):
    for g in plan['groups']:
        for w,t,c in g['words']:
            if w.startswith(pre): return t
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','work/vo.wav','-ar',str(sr),'-ac','1','work/vo48.wav'],check=True)
vo,_=sf.read('work/vo48.wav'); n=int(DUR*sr); t=np.arange(n)/sr
V=np.zeros(n); V[:min(n,len(vo))]=vo[:n]
rng=np.random.default_rng(3)
def env(L,a=.005,d=1.): x=np.arange(L)/sr; return np.minimum(1,x/a)*np.exp(-x*d)
def add(buf,at,sig,g=1.):
    s=int(at*sr); L=min(len(sig),n-s)
    if L>0 and s>=0: buf[s:s+L]+=sig[:L]*g
# --- score: warm pluck arpeggio in D major-ish, pad, soft kick on beats (100 bpm), drops out in the dusk beat
bed=np.zeros(n); beat=60/100
chords=[[146.8,220,293.7,370],[123.5,185,246.9,311.1],[110,164.8,220,277.2],[130.8,196,261.6,329.6]]
for i in range(int(DUR/(beat/2))):
    at=i*beat/2; ch=chords[(i//8)%4]; f=ch[i%4]*2
    L=int(.6*sr); x=np.arange(L)/sr
    s=(np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*2*f*x)+.12*np.sin(2*np.pi*3*f*x))*env(L,.003,5)
    dusk=10.5<at<16.9
    add(bed,at,s,.10 if not dusk else .03)
for i in range(int(DUR/beat)):
    at=i*beat; L=int(.35*sr); x=np.arange(L)/sr
    k=np.sin(2*np.pi*np.cumsum(50+90*np.exp(-x*40))/sr)*env(L,.002,9)
    if not (10.5<at<16.9) and at<40.1: add(bed,at,k,.45)
pad=np.zeros(n)
for j,f in enumerate([73.4,110,146.8,220]): pad+=np.sin(2*np.pi*f*t*(1+.0015*np.sin(t*.7+j)))*.25
pad*=.05*(1+.5*((t>10.5)&(t<17)))
bed+=pad
# --- SFX
sfx=np.zeros(n)
def whoosh(at,L=.55,g=.35):
    m=int(L*sr); x=np.arange(m)/sr; w=rng.standard_normal(m)
    k=int(sr*.002); w=np.convolve(w,np.ones(k)/k,'same')
    e=np.sin(np.pi*np.clip(x/L,0,1))**2; add(sfx,at-L*.55,w*e,g)
def impact(at,g=.9):
    L=int(1.2*sr); x=np.arange(L)/sr
    s=np.sin(2*np.pi*np.cumsum(38+80*np.exp(-x*12))/sr)*env(L,.002,3.2)+.3*rng.standard_normal(L)*env(L,.001,25)
    add(sfx,at,s,g)
def riser(a,b,g=.25):
    L=int((b-a)*sr); x=np.arange(L)/sr; k=x/(b-a)
    s=np.sin(2*np.pi*np.cumsum(200+1400*k**2)/sr)*k**2+rng.standard_normal(L)*k**3*.4
    add(sfx,a,s,g)
def tick(at,g=.18):
    L=int(.04*sr); add(sfx,at,rng.standard_normal(L)*env(L,.0005,120),g)
def pop(at,g=.25):
    L=int(.18*sr); x=np.arange(L)/sr; add(sfx,at,np.sin(2*np.pi*(600+900*x/0.18)*x)*env(L,.002,22),g)
for c in [1.55,4.15,6.05,8.05,10.55,13.55,18.05,22.05,26.0,29.3,33.05,36.6]: whoosh(c,.45,.3)
for w in ['नहीं','टूट','डॉकिंग']: impact(wt(w)-.02)
impact(39.08,.6)
riser(29.4,30.7)


for w in ['सपाट','कुरकुरा','पका']: pop(wt(w),.3)
pop(wt('फॉलो')+.05,.35)
# crack: crunch
L=int(.5*sr); add(sfx,wt('टूट'),rng.standard_normal(L)*env(L,.001,9)*np.sign(np.sin(np.arange(L)*.9)),.35)
# --- mix: duck the bed under the voice, measure balance
act=np.convolve((np.abs(V)>.02).astype(float),np.ones(int(.25*sr))/(.25*sr),'same')
duck=1-.55*np.clip(act*3,0,1)
mix=V*1.0+bed*duck*.75+sfx*.8
fade=np.clip((DUR-t)/.6,0,1); mix*=fade
def rms_db(x): return 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
sp=act>.5
print('voice vs bed (speech regions) dB:',round(rms_db(V[sp])-rms_db((bed*duck*.75)[sp]),1))
mix/=max(1,np.abs(mix).max()/.95); sf.write('work/mix_raw.wav',mix,sr)
subprocess.run(['ffmpeg','-loglevel','error','-y','-i','work/mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','/tmp/rem/public/mix.wav'],check=True)
print('ok')
