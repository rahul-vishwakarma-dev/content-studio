"""Kela Ashubh · voice layout, timeline and mix.   python sound.py <kit folder> <music.mp3>
Cuts the one voice take at its line pauses, leaves room for the fall, writes timeline.json (the clock of the film), then mixes with the kit's audio/sound.py.
The effects are synthesised here (no outside sounds)."""
import json, os, subprocess, sys, wave
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); KIT, MUSIC = sys.argv[1:3]; SR = 48000; FPS = 30
words = json.load(open(f"{H}/voice/words.json")); script = json.load(open(f"{H}/episode.json"))["script"]
ROMAN = [["naavik","maante","hain","jahaaz","par","kela","laana","ashubh","hota","hai"], ["kaptaan","chillaya","phenko","ise"], ["usne","kela","khaya","aur","chilka","vahin","phenk","diya"], ["dekha","bola","tha","na","ashubh"]]
raw = subprocess.run(["ffmpeg","-v","error","-i",f"{H}/voice/voice.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
v = np.frombuffer(raw, np.float32).astype(float)
lines, i = [], 0
for l in script: n = len(l.split()); lines.append(words[i:i+n]); i += n
GAP = [0.04, 0.16, 0.34, 2.45]; TAIL = 0.45
out, t, tl = [], 0.0, []
for k, l in enumerate(lines):
    a = max(0, l[0][1] - 0.05); nxt = lines[k+1][0][1] if k + 1 < len(lines) else len(v)/SR; b = min(l[-1][2] + 0.12, nxt - 0.02, len(v)/SR)
    seg = v[int(a*SR):int(b*SR)].copy(); f = int(.008*SR); seg[:f] *= np.linspace(0,1,f); seg[-f:] *= np.linspace(1,0,f)
    t += GAP[k]; out += [np.zeros(int(GAP[k]*SR)), seg]
    tl.append([{"t": w[0].replace("...", ""), "r": r, "f0": round((w[1]-a+t)*FPS), "f1": round((w[2]-a+t)*FPS)} for w, r in zip(l, ROMAN[k])]); t += len(seg)/SR
out.append(np.zeros(int(TAIL*SR))); x = np.concatenate(out); frames = int(len(x)/SR*FPS)
walk = tl[2][7]["f1"] - 1; contact = walk + 32; impact = contact + 15
json.dump({"frames": frames, "contact": contact, "impact": impact, "lines": tl}, open(f"{H}/timeline.json","w"), ensure_ascii=False, indent=1)
print("frames", frames, "walk", walk, "contact", contact, "impact", impact, "say", tl[3][0]["f0"])
tmp = f"{H}/out/audio"; lib = f"{tmp}/sfx/fx"; os.makedirs(lib, exist_ok=True)
def save(p, y): y = y/np.abs(y).max()*.89; w = wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype("<i2").tobytes()); w.close()
save(f"{tmp}/voice.wav", x); rng = np.random.default_rng(5)
T = lambda d: np.arange(int(d*SR))/SR
def band(y, lo, hi): Y = np.fft.rfft(y); f = np.fft.rfftfreq(len(y),1/SR); return np.fft.irfft(Y*((f>lo)&(f<hi)), len(y))
def glide(f0, f1, d, h=(1,.3)): u = T(d); f = f0*(f1/f0)**(u/d); ph = 2*np.pi*np.cumsum(f)/SR; return sum(a*np.sin(ph*(n+1)) for n,a in enumerate(h))
u=T(.16); save(f"{lib}/pop.wav", glide(320,980,.16)*np.exp(-u*26))
u=T(.2); save(f"{lib}/munch.wav", band(rng.normal(size=len(u)),350,3800)*(np.exp(-u*34)+.7*np.exp(-np.abs(u-.09)*60)))
u=T(.34); save(f"{lib}/whoosh.wav", band(rng.normal(size=len(u)),500,3000)*np.sin(np.pi*u/.34)**2)
u=T(.14); save(f"{lib}/splat.wav", band(rng.normal(size=len(u)),150,1800)*np.exp(-u*40)+.5*glide(260,90,.14)*np.exp(-u*30))
u=T(.09); save(f"{lib}/step.wav", glide(150,80,.09)*np.exp(-u*45)+.25*band(rng.normal(size=len(u)),300,1500)*np.exp(-u*70))
u=T(.5); save(f"{lib}/slip.wav", glide(420,1750,.5,(1,.15))*np.minimum(1,u*40)*np.minimum(1,(.5-u)*12))
u=T(.6); save(f"{lib}/thud.wav", 1.2*glide(130,42,.6)*np.exp(-u*9)+.6*band(rng.normal(size=len(u)),100,1400)*np.exp(-u*28)+.35*glide(310,180,.6)*np.exp(-u*22))
u=T(1.0); save(f"{lib}/stars.wav", sum(np.where(u>=k*.11, np.sin(2*np.pi*f*(u-k*.11))*np.exp(-np.maximum(0,u-k*.11)*9),0) for k,f in enumerate([1568,1976,1568,2349,1976,1568])))
u=T(.3); save(f"{lib}/sting.wav", (glide(196,185,.3,(1,.6,.4))+glide(233,220,.3,(1,.6,.4)))*np.minimum(1,u*60)*np.exp(-u*7))
sea = band(rng.normal(size=8*SR),80,900); u=T(8); save(f"{tmp}/sea.wav", sea*(.6+.4*np.sin(2*np.pi*u/4)))
L = tl; c = lambda f, s, db=-9, **k: {"f": int(f), "sfx": s, "db": db, **k}
cues = [c(0,"pop",-8), c(5,"whoosh",-15), c(L[0][7]["f0"],"sting",-9), c(L[1][0]["f0"]-2,"whoosh",-15), c(L[1][2]["f0"],"whoosh",-12)]
cues += [c(b,"munch",-9,rate=r) for b,r in zip([L[2][0]["f0"]+4,L[2][1]["f0"]+3,L[2][2]["f0"]+3],[1,1.12,.92])]
cues += [c(L[2][4]["f0"],"whoosh",-11), c(L[2][6]["f1"],"splat",-8)] + [c(walk+11*k,"step",-10,rate=1-.05*k) for k in (1,2)]
cues += [c(contact,"slip",-8), c(impact,"thud",-1), c(impact+8,"stars",-12)]
json.dump(cues, open(f"{tmp}/cues.json","w")); py=[sys.executable]
subprocess.run(py+[f"{KIT}/audio/sfxlib.py","build-index",f"{tmp}/sfx"],check=True)
subprocess.run(py+[f"{KIT}/audio/sound.py","--voice",f"{tmp}/voice.wav","--cues",f"{tmp}/cues.json","--sfx-lib",f"{tmp}/sfx","--music",MUSIC,"--music-lu","20","--ambience",f"{tmp}/sea.wav","--out",f"{tmp}/mix.wav"],check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{tmp}/mix.wav","-c:a","aac","-b:a","192k",f"{H}/voice/mix.m4a"],check=True)
