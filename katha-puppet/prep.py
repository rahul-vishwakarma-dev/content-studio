"""Build the voice track + soft devotional bed and the timing props for one Katha Kosh episode.
python katha-puppet/prep.py <episode_id>  -> katha-puppet/public/{mix.wav, props.json}"""
import glob, json, os, subprocess, sys
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from kk.music import _pluck, _bell  # noqa: E402

SR = 48000
GAP = 0.35
ep = json.load(open(os.path.join(ROOT, "episodes", sys.argv[1] + ".json")))
vdir = os.path.join(ROOT, "assets", "voice", ep["id"])
segs = [s for s in ep["segments"] if s.get("text")]


def load_mp3(p):
    wav = "/tmp/_seg.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-ar", str(SR), "-ac", "1", wav], check=True)
    a, _ = sf.read(wav)
    return a


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import director  # noqa: E402
director.stage(ep)
segs = [s for s in ep["segments"] if s.get("text")]
NOVOICE = "--no-voice" in sys.argv
WORK = sys.argv[sys.argv.index("--work") + 1] if "--work" in sys.argv else None
voice, t, out = [np.zeros(int(0.4 * SR))], 0.4, []
if WORK:  # voice already made by kk.tts.synth (ElevenLabs etc.): use its single track + word timings
    tm = json.load(open(os.path.join(WORK, "timing.json")))
    a, sr0 = sf.read(os.path.join(WORK, "voice.wav"))
    if a.ndim > 1: a = a.mean(1)
    a = np.interp(np.arange(int(len(a) * SR / sr0)) / SR, np.arange(len(a)) / sr0, a)
    voice = [np.zeros(int(0.4 * SR)), a, np.zeros(int(GAP * SR))]
    tsegs = [x for x in tm["segments"] if x.get("text")]
    for s, x in zip(segs, tsegs):
        out.append({"start": round(x["start"] + 0.4, 3), "end": round(x["end"] + 0.4, 3),
                    "words": [{"w": w, "t": round(b0 + 0.4, 3), "e": round(b1 + 0.4, 3)} for w, b0, b1 in x["words"]],
                    "en": s.get("en", ""), "bg": s.get("bg"), "cast": s.get("cast")})
    t = 0.4 + len(a) / SR + GAP
for i, s in enumerate([] if WORK else segs):
    if NOVOICE:  # layout preview: fake timings, silence
        ws = s["text"].split(); a = np.zeros(int(len(ws) * 0.38 * SR) + SR // 2)
        bounds = [[w, k * 0.38, k * 0.38 + 0.3] for k, w in enumerate(ws)]
    else:
        mp3 = sorted(glob.glob(os.path.join(vdir, f"{i:02d}_*.mp3")), key=os.path.getmtime)[-1]
        bounds = json.load(open(mp3[:-4] + ".json"))
        a = load_mp3(mp3)
    nz = np.where(np.abs(a) > 0.01)[0]
    lead = max(nz[0] - 480, 0) / SR if len(nz) else 0
    a = a[int(lead * SR): (nz[-1] + 4800) if len(nz) else None]
    words = [{"w": w, "t": round(t + max(b0 - lead, 0), 3), "e": round(t + max(b1 - lead, 0.05), 3)} for w, b0, b1 in bounds]
    out.append({"start": round(t, 3), "end": round(t + len(a) / SR, 3), "words": words, "en": s.get("en", ""), "bg": s.get("bg"), "cast": s.get("cast")})
    voice += [a, np.zeros(int(GAP * SR))]
    t += len(a) / SR + GAP
cta_start = t
t += 3.2
voice.append(np.zeros(int(3.2 * SR)))
v = np.concatenate(voice)
n = len(v)

# soft bed: tanpura cycle (Pa Sa Sa Sa) + low drone + a bell at every scene change. No drums, no bass hits.
SRm = 24000
L = int(n / SR * SRm) + SRm
bed = np.zeros(L)
sa = 138.6
notes = [sa * 1.5 / 2, sa, sa, sa / 2]
step = 0.9
k = 0
while k * step * SRm < L:
    st = int(k * step * SRm); ln = min(int(3.5 * SRm), L - st)
    bed[st:st + ln] += 0.22 * _pluck(notes[k % 4], ln, decay=0.9)
    k += 1
tt = np.arange(L) / SRm
bed += 0.05 * np.sin(2 * np.pi * sa / 2 * tt) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.1 * tt))
for s in out[1:] + [{"start": cta_start}]:
    st = int(s["start"] * SRm); ln = min(int(4 * SRm), L - st)
    bed[st:st + ln] += 0.12 * _bell(ln, 660)
bed = np.interp(np.arange(n) / SR, np.arange(L) / SRm, bed)
env = np.convolve((np.abs(v) > 0.02).astype(float), np.ones(SR // 5) / (SR // 5), "same")
bed *= 0.55 - 0.3 * np.clip(env, 0, 1)
mix = v * 0.95 + bed * 0.5
fade = int(1.2 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix /= max(1e-6, np.abs(mix).max()) / 0.9
pub = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
mix = mix if not NOVOICE else mix
sf.write("/tmp/_mix.wav", mix, SR)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/_mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", os.path.join(pub, "mix.wav")], check=True)
props = {"hero": ep.get("hero"), "heroItem": ep.get("heroItem"), "coverBg": "divine", "id": ep["id"], "title": ep["title"], "subtitle": ep.get("subtitle", ""), "cta": ep.get("cta_title", "जय श्री राम"),
         "cta_line": ep.get("cta_line", ""), "segments": out, "ctaStart": round(cta_start, 3), "duration": round(t, 3)}
json.dump(props, open(os.path.join(pub, "props.json"), "w"), ensure_ascii=False, indent=1)
print("duration", round(t, 1), "s;", [round(s["end"] - s["start"], 1) for s in out])
