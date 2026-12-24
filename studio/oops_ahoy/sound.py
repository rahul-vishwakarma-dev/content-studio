"""Oops Ahoy: python sound.py <work dir> <kit dir>. Lays the Kokoro lines out, writes timeline.json (the clock of the film) and sheet.json (frames to look over),
then mixes voice, effects, air and music with the kit's audio/sound.py into mix.m4a. Effects are synthesised here and placed by the same words the picture uses (film.json)."""
import json, os, re, subprocess, sys, wave
import numpy as np
D, KIT = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; FPS = 30
film = json.load(open(f"{D}/film.json")); ep = json.load(open(f"{D}/episode.json")); words = json.load(open(f"{D}/voice/lines/words.json")); V = ep["voice"]; TAIL = 1.5
def load(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout, np.float32).astype(float)
out, t, tl = [], 0.0, []
for k, l in enumerate(film["lines"]):
    v = V[l["who"]]; ws = words[v][str(k)]; y = load(f"{D}/voice/lines/{v}/{k:02d}.flac"); gap = .10 if k == 0 else l.get("gap", .22 if l.get("cam") else .15)
    a = max(0, ws[0]["a"] - .04); b = min(ws[-1]["b"] + .14, len(y)/SR); seg = y[int(a*SR):int(b*SR)].copy(); f = int(.008*SR); seg[:f] *= np.linspace(0,1,f); seg[-f:] *= np.linspace(1,0,f)
    seg *= .11/np.sqrt(np.mean(seg[np.abs(seg) > .01]**2)) * (1 if l["who"] == "n" else 1.1)
    t += gap; out += [np.zeros(int(gap*SR)), seg]
    tl.append({"who": l["who"], "words": [{"t": w["t"], "f0": round((w["a"]-a+t)*FPS), "f1": round((w["b"]-a+t)*FPS)} for w in ws]}); t += len(seg)/SR
out.append(np.zeros(int(TAIL*SR))); x = np.concatenate(out); frames = int(len(x)/SR*FPS)
json.dump({"frames": frames, "lines": tl}, open(f"{D}/timeline.json","w"), ensure_ascii=False)
sheet = [0] + [f for l in tl for f in (l["words"][0]["f0"] + 5, l["words"][-1]["f1"])] + [frames - 1]; json.dump(sorted(set(min(f, frames - 1) for f in sheet)), open(f"{D}/sheet.json","w")); print("frames", frames, round(frames/30, 1), "s")

tmp = f"{D}/audio"; lib = f"{tmp}/sfx/fx"; os.makedirs(lib, exist_ok=True)
def save(p, y): y = y/np.abs(y).max()*.89; w = wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype("<i2").tobytes()); w.close()
save(f"{tmp}/voice.wav", x); rng = np.random.default_rng(5)
T = lambda d: np.arange(int(d*SR))/SR
def band(y, lo, hi): Y = np.fft.rfft(y); f = np.fft.rfftfreq(len(y),1/SR); return np.fft.irfft(Y*((f>lo)&(f<hi)), len(y))
def glide(f0, f1, d, h=(1,.3)): u = T(d); f = f0*(f1/f0)**(u/d); ph = 2*np.pi*np.cumsum(f)/SR; return sum(a*np.sin(ph*(n+1)) for n,a in enumerate(h))
def whistle(notes, breath=.05):
    f = np.concatenate([np.full(int(d*SR), 784*2**(n/12)) for n, d in notes]); u = np.arange(len(f))/SR; w = int(.03*SR); f = np.convolve(np.pad(f, w, mode="edge"), np.ones(w)/w, "same")[w:-w]*(1+.012*np.sin(2*np.pi*5.8*u))
    env = np.concatenate([np.minimum(1, np.arange(int(d*SR))/(.018*SR))*np.minimum(1, np.arange(int(d*SR))[::-1]/(.03*SR)) for n, d in notes])
    return (np.sin(2*np.pi*np.cumsum(f)/SR) + breath*band(rng.normal(size=len(f)), 1500, 5000))*(.25+.75*env)*np.minimum(1, (u[-1]-u)*20)
def noise(d, lo, hi, env): u = T(d); return band(rng.normal(size=len(u)), lo, hi)*env(u)
S = np.sin; P = np.pi; tau = 2*P
def bell(f, d, k=3): u = T(d); return sum(a*S(tau*f*m*u)*np.exp(-u*k*m**.6) for m, a in ((1,1),(2.0,.6),(2.76,.45),(5.4,.2)))
def animal(f0, f1, d, wob=0, h=(1,.7,.5,.3)): u = T(d); f = (f0+(f1-f0)*S(P*u/d))*(1+wob*S(tau*18*u)); ph = tau*np.cumsum(f)/SR; return sum(a*S(ph*(n+1)) for n,a in enumerate(h))*S(P*u/d)**.6
SFX = {"tune": whistle([(0,.16),(4,.16),(7,.16),(12,.32),(9,.16),(7,.30),(4,.16),(5,.16),(7,.42)]), "bigblow": whistle([(-5,.10),(12,.7),(14,.25),(-12,.35)], .5), "sour": glide(620,250,.45,(1,.4,.2))*np.exp(-T(.45)*4),
 "inhale": noise(1.0,500,2600,lambda u:(u**1.6)*np.minimum(1,(1-u)*25))+.10*glide(180,620,1.0)*T(1.0), "breeze": noise(.7,900,3200,lambda u:S(P*u/.7)**2), "whoosh": noise(.30,400,3000,lambda u:S(P*u/.30)**2),
 "pop": glide(320,980,.16)*np.exp(-T(.16)*26), "boing": glide(240,520,.4,(1,.4))*np.exp(-T(.4)*7)*(1+.5*S(tau*22*T(.4))), "plop": glide(300,90,.18)*np.exp(-T(.18)*24), "thud": glide(130,45,.28,(1,.5))*np.exp(-T(.28)*14)+.25*noise(.28,100,1200,lambda u:np.exp(-u*40)),
 "thunder": noise(2.2,30,420,lambda u:np.exp(-u*1.9)*(1+.6*S(tau*7*u)**2))+.8*noise(2.2,200,6000,lambda u:np.exp(-u*16)), "gale": noise(5.0,180,1500,lambda u:(.6+.4*S(tau*.55*u))*np.minimum(1,u*4)*np.minimum(1,(5-u)*2)),
 "flyoff": glide(1500,260,.9,(1,.2))*np.minimum(1,T(.9)*20)*(1-T(.9)/.9)**.7, "slideup": glide(260,1300,.5,(1,.2))*np.minimum(1,T(.5)*20)*(1-T(.5)/.5)**.5, "munch": noise(.2,350,3800,lambda u:np.exp(-u*34)+.7*np.exp(-np.abs(u-.09)*60)),
 "sting": (glide(196,185,.3,(1,.6,.4))+glide(233,220,.3,(1,.6,.4)))*np.minimum(1,T(.3)*60)*np.exp(-T(.3)*7), "splash": noise(.9,300,7000,lambda u:np.minimum(1,u*40)*np.exp(-u*5))+.5*np.pad(glide(260,80,.25)*np.exp(-T(.25)*14),(0,int(.9*SR)-int(.25*SR))),
 "poof": noise(.35,200,2400,lambda u:np.minimum(1,u*50)*np.exp(-u*11)), "bang": noise(.4,60,3000,lambda u:np.exp(-u*18))+glide(180,50,.4,(1,.6))*np.exp(-T(.4)*13), "spark": sum(np.pad(bell(f,.5,7),(int(i*.07*SR),int((3-i)*.07*SR))) for i,f in enumerate((1318,1568,2093,2637))),
 "ding": bell(880,1.2), "bell": bell(330,2.2,1.6), "glassring": S(tau*1240*T(1.4))*np.exp(-T(1.4)*1.5)+.4*S(tau*2480*T(1.4))*np.exp(-T(1.4)*3), "smash": noise(.6,2500,11000,lambda u:np.exp(-u*9))+sum(.4*np.pad(bell(f,.4,10),(int(i*.05*SR),int((3-i)*.05*SR)+int(.05*SR)))[:int(.6*SR)] for i,f in enumerate((2100,2900,3500,2500))),
 "meow": animal(420,760,.6,.01), "caw": animal(700,1000,.35,.12), "crow": np.concatenate([animal(520,620,.16),animal(620,700,.14),animal(700,1050,.55,.03)]), "oink": np.concatenate([noise(.14,150,1400,lambda u:S(P*u/.14)*(1+S(tau*45*u))),np.zeros(2400),noise(.2,150,1600,lambda u:S(P*u/.2)*(1+S(tau*52*u)))]), "squeak": animal(1700,2500,.18), "tweet": np.concatenate([animal(2300,3300,.09,0,(1,)),np.zeros(1900),animal(2600,3700,.12,0,(1,))]), "growl": noise(1.0,50,300,lambda u:S(P*u)*(1+.8*S(tau*24*u)))+.3*animal(60,82,1.0,.05),
 "achoo": np.concatenate([noise(.4,700,2600,lambda u:u*2), noise(.45,500,6000,lambda u:np.exp(-u*9))]), "snip": np.concatenate([noise(.05,3000,9000,lambda u:np.exp(-u*60)),np.zeros(3000),noise(.05,3000,9000,lambda u:np.exp(-u*60))]), "knock": np.concatenate([glide(420,300,.1)*np.exp(-T(.1)*40),np.zeros(4000),glide(420,300,.1)*np.exp(-T(.1)*40),np.zeros(4000),glide(420,300,.1)*np.exp(-T(.1)*40)]),
 "clap": np.concatenate([np.concatenate([noise(.06,900,5000,lambda u:np.exp(-u*60)),np.zeros(8000)]) for _ in range(3)]), "stir": np.concatenate([np.concatenate([bell(1900+200*(i%2),.12,18),np.zeros(1500)]) for i in range(5)]), "steps": np.concatenate([np.concatenate([glide(170,90,.07)*np.exp(-T(.07)*45),np.zeros(8600)]) for _ in range(4)]), "sad": np.concatenate([glide(330,311,.28,(1,.5,.3)),glide(294,277,.28,(1,.5,.3)),glide(262,220,.6,(1,.5,.3))*np.exp(-T(.6)*3)]), "tada": np.concatenate([bell(523,.14,4),bell(659,.14,4),bell(784,.9,3)])}
SFX.update({"static": noise(.55,1200,9000,lambda u:np.minimum(1,u*80)*(.7+.3*np.sign(S(tau*37*u)))*np.minimum(1,(.55-u)*20)), "buzz": sum(S(tau*110*k*T(.9))/k for k in range(1,9))*np.minimum(1,T(.9)*30)*np.minimum(1,(.9-T(.9))*12),
 "crack": np.concatenate([noise(.09,1500,9000,lambda u:np.exp(-u*55)), np.zeros(5200), noise(.07,2200,10000,lambda u:np.exp(-u*60)), np.zeros(2600), noise(.16,900,8000,lambda u:np.exp(-u*28))]), "rumble": noise(2.0,25,160,lambda u:S(P*u/2.0)**.6),
 "fire": noise(1.8,300,5000,lambda u:S(P*u/1.8)*(.35+.65*(rng.random(len(u)//900+1).repeat(900)[:len(u)]>.72)))})
for n, y in SFX.items(): save(f"{lib}/{n}.wav", y)
# the air of each place: sea on the ship and the beach, soft wind on land, almost nothing indoors
sea = band(rng.normal(size=len(x)),80,900)*(.6+.4*S(tau*np.arange(len(x))/SR/4)); wind = band(rng.normal(size=len(x)),150,600)*(.75+.25*S(tau*np.arange(len(x))/SR/7)); lev = np.zeros((2, len(x))); place = "ship"
for i, l in enumerate(film["lines"]):
    if l.get("cam"): place = l.get("in", place)
    p0 = place.split(":")[0]; at0 = 0 if i == 0 else int(tl[i]["words"][0]["f0"]/FPS*SR); lev[:, at0:] = np.array([[1.0 if p0 in ("ship", "beach") else 0], [0 if p0 in ("ship", "beach") else .12 if p0 in ("room", "hall", "cell") else .6]])
save(f"{tmp}/air.wav", sum(np.convolve(v[::480], np.ones(41)/41, "same").repeat(480)[:len(x)]*n for v, n in zip(lev, (sea, wind))) + 1e-4*sea)
DB = {"tune": -11, "bigblow": -5, "sour": -13, "inhale": -8, "breeze": -10, "whoosh": -16, "pop": -12, "boing": -14, "plop": -10, "thud": -7, "thunder": -4, "gale": -11, "flyoff": -8, "slideup": -13, "munch": -10, "sting": -13, "splash": -9, "poof": -9, "bang": -4, "spark": -13, "ding": -14, "bell": -9, "glassring": -11, "smash": -8, "meow": -12, "caw": -14, "crow": -13, "oink": -10, "squeak": -15, "tweet": -16, "growl": -8, "achoo": -7, "snip": -10, "knock": -8, "clap": -9, "stir": -14, "steps": -15, "sad": -14, "tada": -13}
DB.update({"static": -16, "buzz": -20, "crack": -9, "rumble": -7, "fire": -14})
ACT = {"startle": "boing", "jump": "boing", "faint": "thud", "faintL": "thud", "punchL": "bang", "punchR": "bang", "throwL": "whoosh", "throwR": "whoosh", "blow": "bigblow", "inhale": "inhale", "sneeze": "achoo", "fall": "thud", "flyR": "flyoff", "flyL": "flyoff", "clap": "clap", "stir": "stir", "eat": "munch", "rise": "slideup", "sink": "plop", "spin": "slideup", "facepalm": "plop"}
LATE = {"faint": 9, "faintL": 9, "punchL": 7, "punchR": 7, "throwL": 8, "throwR": 8, "fall": 10}
FX = {"bolt": "thunder", "breeze": "breeze", "wind": "breeze", "splash": "splash", "poof": "poof", "spark": "spark", "bang": "bang", "flash": "sting"}
PIC = {"cat": "meow", "whitecat": "meow", "gingercat": "meow", "gull": "caw", "albatross": "caw", "rooster": "crow", "pig": "oink", "rat": "squeak", "swallow": "tweet", "wren": "tweet", "bell": "bell", "coin": "ding", "coins": "ding", "broken": "smash", "mirrorbroken": "smash", "shark": "growl", "kraken": "growl", "tentacle": "growl", "tick": "ding", "nope": "sour", "q": "pop", "tombstone": "thud", "stormcloud": "thunder", "hammer": "knock"}
ANIM = {"drop": ("thud", 11), "pop": ("pop", 0), "rise": ("slideup", 0), "inL": ("whoosh", 0), "inR": ("whoosh", 0), "outL": ("whoosh", 0), "outR": ("whoosh", 0), "roll": ("whoosh", 0), "blowL": ("whoosh", 0), "blowR": ("whoosh", 0), "up": ("slideup", 0), "tip": ("thud", 6), "tipL": ("thud", 6), "grow": ("slideup", 0), "ring": ("bell", 0), "fallover": ("splash", 18)}
cues, seen = [], set()
def cue(f, s, db=0, rate=1):
    f = int(max(0, f))
    if s in SFX and f < frames - 3 and not any((s, g) in seen for g in range(f - 4, f + 5)): seen.add((s, f)); cues.append({"f": f, "sfx": s, "db": DB[s] + db, "rate": rate})
hr = "day"
for i, l in enumerate(film["lines"]):
    ws = tl[i]["words"]; start = 0 if i == 0 else min(ws[0]["f0"] - 2, ws[0]["f0"] - int(l.get("gap", .15)*30*.6 + .5)); at = lambda n: start if n == 0 else ws[n if -len(ws) <= n < len(ws) else -1]["f0"]
    sp = lambda s: (s.split("@")[0], int(s.split("@")[1]) if "@" in s else 0)
    if l.get("cam") and i: cue(start - 2, "whoosh")
    if l.get("hr"):
        if l["hr"] == "storm": cue(start, "gale"); cue(start + 4, "thunder", -2)
        hr = l["hr"]
    elif hr == "storm" and l.get("cam"): cue(start, "gale", -3)
    for key, spec in l.get("do", {}).items():
        _, n = sp(key); f = at(n)
        for w in spec.split():
            if w in ACT: cue(f + LATE.get(w, 0), ACT[w])
            elif w == "whistling": cue(f + 2, "tune")
            elif w[0] == ">": cue(f + 2, "steps")
            elif re.match(r"(r|l|on|over)=\w\w", w) and n != 0: cue(f, PIC.get(w.split("=")[1], "pop"), -2)
    for s in l.get("set", []):
        name, *ts = s.split(" "); hits = 0
        for w in ts:
            k, n = sp(w)
            if k in ANIM: cue(at(n) + ANIM[k][1], ANIM[k][0]); hits = 1
        first = next((at(sp(w)[1]) for w in ts if sp(w)[0] in ("drop", "pop", "rise", "inL", "inR", "at", "flyby")), start)
        if name in PIC: cue(first + 3, PIC[name])
    for s in l.get("fx", []):
        k, n = sp(s); k = k.split(":")[0]
        if k in FX: cue(at(n), FX[k])
        elif k in SFX: cue(at(n), k)
json.dump(cues, open(f"{tmp}/cues.json","w")); py = [sys.executable]
subprocess.run(py+[f"{KIT}/audio/sfxlib.py","build-index",f"{tmp}/sfx"],check=True)
subprocess.run(py+[f"{KIT}/audio/sound.py","--voice",f"{tmp}/voice.wav","--cues",f"{tmp}/cues.json","--sfx-lib",f"{tmp}/sfx","--music",f"{HERE}/music/{film.get('music') or 'comic'}.mp3","--music-lu","20","--ambience",f"{tmp}/air.wav","--out",f"{tmp}/mix.wav"],check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{tmp}/mix.wav","-c:a","aac","-b:a","192k",f"{D}/mix.m4a"],check=True)
