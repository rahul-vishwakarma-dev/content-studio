"""Build the voice track + soft devotional bed and the timing props for one Katha Kosh episode.
python katha-puppet/prep.py <episode_id>  -> katha-puppet/public/{mix.wav, props.json}"""
import glob, json, os, subprocess, sys
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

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
                    "en": s.get("en", ""), "bg": s.get("bg"), "cast": s.get("cast"), "scene": s.get("scene")})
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
    out.append({"start": round(t, 3), "end": round(t + len(a) / SR, 3), "words": words, "en": s.get("en", ""), "bg": s.get("bg"), "cast": s.get("cast"), "scene": s.get("scene")})
    voice += [a, np.zeros(int(GAP * SR))]
    t += len(a) / SR + GAP
cta_start = t
t += 3.2
voice.append(np.zeros(int(3.2 * SR)))
v = np.concatenate(voice)
n = len(v)

# light storytelling bed (see bed.py): warm major pad + sparse bright notes + shimmer on scene changes
import bed as bedlib  # noqa: E402
SRm = bedlib.SR
cuts = [x["start"] for x in out[1:]] + [cta_start]
bed = bedlib.make(n / SR, cuts, seed=sum(map(ord, ep["id"])))
L = len(bed)
bed = np.interp(np.arange(n) / SR, np.arange(L) / SRm, bed)
env = np.convolve((np.abs(v) > 0.02).astype(float), np.ones(SR // 5) / (SR // 5), "same")
bed *= 0.32 - 0.17 * np.clip(env, 0, 1)   # quiet under the voice, a little fuller in gaps
mix = v * 0.95 + bed
fade = int(1.2 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix /= max(1e-6, np.abs(mix).max()) / 0.9
pub = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
mix = mix if not NOVOICE else mix
sf.write("/tmp/_mix.wav", mix, SR)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/_mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", os.path.join(pub, "mix.wav")], check=True)
ART_STYLE = ("cinematic Indian mythology digital matte painting, epic scale, dramatic volumetric light, rich saturated colors, "
             "painterly detail, vertical 9:16 composition, the lower third is open ground for characters, "
             "no people, no gods, no animals, no text, no letters")
BG_HINT = {"palace": "golden ancient Indian palace hall with tall carved pillars and oil lamps", "forest": "dense ancient Indian forest with banyan trees and shafts of light",
           "divine": "heavenly realm above golden clouds with radiant light", "night": "moonlit ancient Indian forest clearing at night, fireflies, blue mist",
           "sky": "vast dramatic sky with glowing clouds over Himalayan peaks", "mountain": "majestic Himalayan peaks at sunrise", "river": "sacred river ghat at dusk with diyas floating",
           "sea": "stormy ocean with towering waves under a dark sky", "dawn": "ashram hermitage at dawn with mist and soft golden light", "battle": "Kurukshetra battlefield with dust, flags and fiery sky",
           "fire": "underworld hall of Yama with fire and dark stone pillars", "cta": "glowing temple sanctum with diyas"}


def paint(ep, segs):
    """Optional painted backdrops (ep['art'] or KK_ART=1): one free Cloudflare FLUX matte painting per scene, no figures in it
    (characters stay our code puppets, so deities never get distorted). Cached in assets/art/. Any failure -> classic backdrop."""
    if not (ep.get("art") or os.environ.get("KK_ART") == "1"):
        return
    import hashlib, sys as _s
    _s.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        from kk import scenes
    except Exception as e:
        print("  art: unavailable", e); return
    pub = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
    cache = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "art")
    os.makedirs(cache, exist_ok=True)
    for i, s in enumerate(segs):
        prompt = f"{s.get('scene') or BG_HINT.get(s.get('bg'), BG_HINT['divine'])}. {ART_STYLE}"
        h = hashlib.sha1(prompt.encode()).hexdigest()[:12]
        f = os.path.join(cache, h + ".jpg")
        try:
            if not os.path.exists(f):
                scenes.draw(prompt, seed=int(h[:6], 16)).convert("RGB").save(f, quality=90)
            import shutil; shutil.copy(f, os.path.join(pub, f"art_{i}.jpg")); s["img"] = f"art_{i}.jpg"
            print("  art", i, "ok")
        except Exception as e:
            print("  art", i, "failed:", str(e)[:120])


def cover_scene(ep, segs):
    """Thumbnail scene: ep["cover"] if given, else the most populated moment (ties -> earliest), so the cover shows the story."""
    if ep.get("cover"):
        return ep["cover"]
    drama = {"fight", "raise_weapon", "lift", "fly", "break_tusk", "write", "bless", "fall", "angry", "shoot"}
    score = lambda s: (min(len(s.get("cast") or []), 3) * 2 + (2 if any((a.get("action") in drama) for a in s.get("cast") or []) else 0)
                       + (1 if s.get("hook") else 0), -segs.index(s))
    best = max(segs, key=score, default=None)
    if not best or not best.get("cast"):
        return None
    return {"bg": best.get("bg"), "cast": best["cast"][:3]}


paint(ep, out)
props = {"hero": ep.get("hero"), "heroItem": ep.get("heroItem"), "coverBg": "divine", "id": ep["id"], "title": ep["title"], "subtitle": ep.get("subtitle", ""), "cta": ep.get("cta_title", "जय श्री राम"),
         "cta_line": ep.get("cta_line", ""), "segments": out, "ctaStart": round(cta_start, 3), "duration": round(t, 3), "part": ep.get("part"), "series_name": ep.get("series_name"), "theme": ep.get("theme"), "cover": cover_scene(ep, out)}
json.dump(props, open(os.path.join(pub, "props.json"), "w"), ensure_ascii=False, indent=1)
print("duration", round(t, 1), "s;", [round(s["end"] - s["start"], 1) for s in out])
