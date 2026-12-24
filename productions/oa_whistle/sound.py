"""Never Whistle On A Ship · voice layout, timeline and mix.   python sound.py <kit folder> <music.mp3>
Lays the chosen Kokoro lines out with room for the gags, writes timeline.json (the clock of the film), then mixes with the kit's audio/sound.py.
The effects are synthesised here (no outside sounds)."""
import json, os, subprocess, sys, wave
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); KIT, MUSIC = sys.argv[1:3]; SR = 48000; FPS = 30
ep = json.load(open(f"{H}/episode.json")); words = json.load(open(f"{H}/voice/lines/words.json")); V = ep["voice"]
GAP = [.30, .16, .22, .20, .10, .34, .28, .26, 1.45, .75, .30, 1.15, .14, 1.0]; TAIL = 2.0
def load(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout, np.float32).astype(float)
out, t, tl = [], 0.0, []
for k, l in enumerate(ep["lines"]):
    v = V[l["who"]]; ws = words[v][str(k)]; y = load(f"{H}/voice/lines/{v}/{k:02d}.flac")
    a = max(0, ws[0]["a"] - .04); b = min(ws[-1]["b"] + .14, len(y)/SR); seg = y[int(a*SR):int(b*SR)].copy(); f = int(.008*SR); seg[:f] *= np.linspace(0,1,f); seg[-f:] *= np.linspace(1,0,f)
    rms = np.sqrt(np.mean(seg[np.abs(seg) > .01]**2)); seg *= .11/rms * (1.12 if l["who"] == "captain" else 1)   # every line at the same level
    t += GAP[k]; out += [np.zeros(int(GAP[k]*SR)), seg]
    tl.append({"who": l["who"], "words": [{"t": w["t"], "f0": round((w["a"]-a+t)*FPS), "f1": round((w["b"]-a+t)*FPS)} for w in ws]}); t += len(seg)/SR
out.append(np.zeros(int(TAIL*SR))); x = np.concatenate(out); frames = int(len(x)/SR*FPS)
json.dump({"frames": frames, "lines": tl}, open(f"{H}/timeline.json","w"), ensure_ascii=False, indent=1); print("frames", frames, round(frames/30, 1), "s")
S = lambda l: tl[l]["words"][0]["f0"]; W = lambda l, i: tl[l]["words"][i]["f0"]; E = lambda l: tl[l]["words"][-1]["f1"]
tmp = f"{H}/out/audio"; lib = f"{tmp}/sfx/fx"; os.makedirs(lib, exist_ok=True)
def save(p, y): y = y/np.abs(y).max()*.89; w = wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype("<i2").tobytes()); w.close()
save(f"{tmp}/voice.wav", x); rng = np.random.default_rng(5)
T = lambda d: np.arange(int(d*SR))/SR
def band(y, lo, hi): Y = np.fft.rfft(y); f = np.fft.rfftfreq(len(y),1/SR); return np.fft.irfft(Y*((f>lo)&(f<hi)), len(y))
def glide(f0, f1, d, h=(1,.3)): u = T(d); f = f0*(f1/f0)**(u/d); ph = 2*np.pi*np.cumsum(f)/SR; return sum(a*np.sin(ph*(n+1)) for n,a in enumerate(h))
def whistle(notes, breath=.05):   # a cheerful tune: near-pure tone with slides, vibrato and a little breath. notes = (semitones over G5, seconds)
    f = np.concatenate([np.full(int(d*SR), 784*2**(n/12)) for n, d in notes]); u = T(len(f)/SR)[:len(f)]; w = int(.03*SR); f = np.convolve(np.pad(f, w, mode="edge"), np.ones(w)/w, "same")[w:-w]*(1+.012*np.sin(2*np.pi*5.8*u))
    env = np.concatenate([np.minimum(1, np.arange(int(d*SR))/(.018*SR))*np.minimum(1, np.arange(int(d*SR))[::-1]/(.03*SR)) for n, d in notes])
    return (np.sin(2*np.pi*np.cumsum(f)/SR) + breath*band(rng.normal(size=len(f)), 1500, 5000))*(.25+.75*env)*np.minimum(1, (u[-1]-u)*20)
TUNE = [(0,.16),(4,.16),(7,.16),(12,.32),(9,.16),(7,.30),(4,.16),(5,.16),(7,.42)]
save(f"{lib}/tuneA.wav", whistle(TUNE)); save(f"{lib}/tuneB.wav", whistle([(7,.16),(4,.16),(0,.4)])); save(f"{lib}/tuneC.wav", whistle(TUNE+[(9,.16),(7,.16),(5,.16),(4,.16),(2,.16),(0,.5)]))
save(f"{lib}/bigblow.wav", whistle([(-5,.10),(12,.7),(14,.25),(-12,.35)], .5)); save(f"{lib}/sour.wav", glide(620,250,.45,(1,.4,.2))*np.exp(-T(.45)*4))
u=T(1.0); save(f"{lib}/inhale.wav", band(rng.normal(size=len(u)),500,2600)*(u**1.6)*np.minimum(1,(1-u)*25)+.10*glide(180,620,1.0)*u)
u=T(.7); save(f"{lib}/breeze.wav", band(rng.normal(size=len(u)),900,3200)*np.sin(np.pi*u/.7)**2)
u=T(.30); save(f"{lib}/whoosh.wav", band(rng.normal(size=len(u)),400,3000)*np.sin(np.pi*u/.30)**2)
u=T(.16); save(f"{lib}/pop.wav", glide(320,980,.16)*np.exp(-u*26)); save(f"{lib}/boing.wav", glide(240,520,.4,(1,.4))*np.exp(-T(.4)*7)*(1+.5*np.sin(2*np.pi*22*T(.4))))
u=T(.18); save(f"{lib}/plop.wav", glide(300,90,.18)*np.exp(-u*24))
u=T(2.2); save(f"{lib}/thunder.wav", band(rng.normal(size=len(u)),30,420)*np.exp(-u*1.9)*(1+.6*np.sin(2*np.pi*7*u)**2)+.8*band(rng.normal(size=len(u)),200,6000)*np.exp(-u*16))
u=T(5.5); save(f"{lib}/gale.wav", band(rng.normal(size=len(u)),180,1500)*(.6+.4*np.sin(2*np.pi*.55*u))*np.minimum(1,u*4)*np.minimum(1,(5.5-u)*2)+.05*np.sin(2*np.pi*np.cumsum(520+160*np.sin(2*np.pi*.4*u))/SR)*np.minimum(1,u*3)*np.minimum(1,(5.5-u)*2))
u=T(.9); save(f"{lib}/flyoff.wav", glide(1500,260,.9,(1,.2))*np.minimum(1,u*20)*(1-u/.9)**.7)
u=T(.32); save(f"{lib}/rip.wav", band(rng.normal(size=len(u)),900,6000)*np.sign(np.sin(2*np.pi*60*u))*np.exp(-u*7))
u=T(.2); save(f"{lib}/munch.wav", band(rng.normal(size=len(u)),350,3800)*(np.exp(-u*34)+.7*np.exp(-np.abs(u-.09)*60)))
u=T(.3); save(f"{lib}/sting.wav", (glide(196,185,.3,(1,.6,.4))+glide(233,220,.3,(1,.6,.4)))*np.minimum(1,u*60)*np.exp(-u*7))
u=T(.35); save(f"{lib}/gulp.wav", glide(210,120,.35,(1,.5))*np.sin(np.pi*u/.35)**2*(1+.8*np.sin(2*np.pi*11*u)))
sea = band(rng.normal(size=8*SR),80,900); u=T(8); save(f"{tmp}/sea.wav", sea*(.6+.4*np.sin(2*np.pi*u/4)))
c = lambda f, s, db=-9, **k: {"f": int(max(0, f)), "sfx": s, "db": db, **k}
blow, nothing, stop, fin = W(7,-1), S(8)-14, S(13)-16, E(13)
cues = [c(0,"tuneA",-9), c(W(0,-1),"sting",-10), c(W(1,7),"breeze",-15), c(S(2)-3,"whoosh",-15), c(S(3)-3,"whoosh",-16), c(S(4),"boing",-14), c(S(5)-2,"tuneB",-9), c(W(5,3),"breeze",-9), c(W(5,3)+8,"pop",-12)]
cues += [c(S(6)-3,"whoosh",-15), c(blow-34,"inhale",-7), c(blow,"bigblow",-4), c(nothing+18,"plop",-9), c(nothing+19,"sour",-13), c(W(9,-1),"thunder",-3), c(S(10)-3,"gale",-9), c(W(10,4)-9,"thunder",-10), c(W(10,4),"whoosh",-6), c(W(10,7),"rip",-6), c(W(10,8)+2,"boing",-9)]
cues += [c(W(10,-1)+8,"flyoff",-6), c(W(10,-1)+11,"thunder",-7), c(S(11)-3,"tuneC",-10), c(S(12)+10,"tuneA",-13)] + [c(stop+g,"munch",-8,rate=r) for g, r in ((1,1),(8,1.1),(15,.92))] + [c(stop+22,"sting",-13), c(fin+8,"gulp",-7), c(fin+26,"tuneA",-8)]
json.dump(cues, open(f"{tmp}/cues.json","w")); py=[sys.executable]
subprocess.run(py+[f"{KIT}/audio/sfxlib.py","build-index",f"{tmp}/sfx"],check=True)
subprocess.run(py+[f"{KIT}/audio/sound.py","--voice",f"{tmp}/voice.wav","--cues",f"{tmp}/cues.json","--sfx-lib",f"{tmp}/sfx","--music",MUSIC,"--music-lu","20","--ambience",f"{tmp}/sea.wav","--out",f"{tmp}/mix.wav"],check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{tmp}/mix.wav","-c:a","aac","-b:a","192k",f"{H}/voice/mix.m4a"],check=True)
