"""Hindi voice of the history engine's vb_ films (Vikram and Betaal, Katha Kosh): every person is a Viraj version, never another voice.
    python studio/history/viraj_voice.py <work>/<film> <cache dir>            ElevenLabs, only ELEVENLABS_API_KEY_2 (set KEYS_ELEVENLABS). A line in the cache costs nothing
    python studio/history/viraj_voice.py <work>/<film> <cache dir> draft      no voice: a hum with guessed word times, for test pictures
Reads episode.json ("viraj": {who: "<version> <semitones> [ghost]"}), writes voice/lines/viraj_<who>/NN.flac + voice/lines/words.json like kokoro_voice.py, and voice/check.json (what a listener heard)."""
import base64, hashlib, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT)
P, CACHE = sys.argv[1:3]; DRAFT = "draft" in sys.argv[3:]; SR = 44100; PAUSE = .30
VIRAJ = {"devotional": "uuyFQegRan8rpIQCGu9K", "suspense": "K24eC7JpUgk8zMtQYrpV", "expressive": "3AMU7jXQuQa3oRvRqUmb", "energetic": "FmBhnvP58BK0vz65OOj7"}
TELL = {"stability": .35, "similarity_boost": .8, "style": .5, "use_speaker_boost": True, "speed": 1.14}; HOOK = {**TELL, "stability": .28, "style": .65, "speed": 1.15}; ACT = {**TELL, "stability": .25, "style": .75, "speed": 1.08}
ep = json.load(open(f"{P}/episode.json", encoding="utf-8")); L = ep["lines"]; words = {}
ff = lambda src, dst, af: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", str(SR), *(["-af", af] if af else []), dst], check=True)


def take(i, l, version):
    s = HOOK if i == 0 else TELL if l["who"] == "n" else ACT; body = {"text": l["text"], "model_id": "eleven_multilingual_v2", "voice_settings": s}
    h = hashlib.sha1(json.dumps([VIRAJ[version], body], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]; f = os.path.join(CACHE, ep["id"], h)
    if not os.path.exists(f + ".json"):
        from studio.voice import eleven
        if i: body["previous_text"] = L[i - 1]["text"]
        if i + 1 < len(L): body["next_text"] = L[i + 1]["text"]
        j, key = eleven.request("KK", VIRAJ[version], body); ws = eleven.words(j.get("alignment") or j["normalized_alignment"]); os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f + ".mp3", "wb").write(base64.b64decode(j["audio_base64"])); json.dump(ws, open(f + ".json", "w", encoding="utf-8"), ensure_ascii=False); print(f"  line {i}: {len(l['text'])} credits on {key}")
    return f + ".mp3", json.load(open(f + ".json", encoding="utf-8"))


if not DRAFT:
    from studio.voice import eleven
    miss = 0; plans = eleven.credits("KK")
    for c in plans: print(f"  {c['key']}: {c['tier']}, {c['status']}, {c['left']} credits left before {ep['id']}")
    if len(plans) != 1 or plans[0]["tier"] in (None, "free") or plans[0]["status"] != "active" or plans[0]["left"] < 1200: sys.exit("STOP: the paid key is missing, not active or nearly empty")
for i, l in enumerate(L):
    v = f"viraj_{l['who']}"; version, st, *more = ep["viraj"][l["who"]].split(); d = f"{P}/voice/lines/{v}"; os.makedirs(d, exist_ok=True); own = l["text"].split()
    if DRAFT:
        t, ws = .05, []
        for w in own: n = .10 + .055 * len(re.sub("[\u093a-\u094f]", "", w)); ws.append([w, t, t + n]); t += n + (.2 if w[-1] in "।!?," else .03)
        y = .1 * np.sin(np.arange(int((t + .1) * SR)) * .02); words.setdefault(v, {})[str(i)] = [{"t": w, "a": a, "b": b} for w, a, b in ws]; sf.write(f"{d}/{i:02d}.flac", y, SR); continue
    mp3, ws = take(i, l, version); assert [w[0] for w in ws] == own, (own, ws)
    ff(mp3, "/tmp/a.wav", ""); y, _ = sf.read("/tmp/a.wav"); keep = np.ones(len(y), bool); cuts = []
    for (_, _, e), (_, b, _) in zip(ws, ws[1:]):      # long pauses inside a line get shorter
        extra = b - e - PAUSE; m = (e + b) / 2
        if extra > .05 and np.abs(y[int((m - extra / 2) * SR):int((m + extra / 2) * SR)]).max() < .05: keep[int((m - extra / 2) * SR):int((m + extra / 2) * SR)] = False; cuts.append((m - extra / 2, extra))
    at = lambda t: t - sum(min(x, max(0, t - c)) for c, x in cuts); sf.write("/tmp/b.wav", y[keep], SR); r = 2 ** (float(st) / 12)
    ff("/tmp/b.wav", f"{d}/{i:02d}.flac", ",".join(([f"asetrate={int(SR * r)}", f"aresample={SR}", f"atempo={1 / r:.5f}"] if r != 1 else []) + (["aecho=0.85:0.75:55|120:0.28|0.16"] if "ghost" in more else [])))
    words.setdefault(v, {})[str(i)] = [{"t": w, "a": at(a), "b": at(b)} for w, a, b in ws]
json.dump(words, open(f"{P}/voice/lines/words.json", "w", encoding="utf-8"), ensure_ascii=False)
if not DRAFT:
    print(f"  {eleven.credits('KK')[0]['left']} credits left after {ep['id']}")
    from faster_whisper import WhisperModel   # a listener, free; it spells its own way
    import difflib, librosa
    ear = WhisperModel("medium", device="cpu", compute_type="int8"); flat = lambda w: re.sub("[^\u0905-\u0939]", "", w); heard, wrong = [], []
    y = np.concatenate([np.concatenate([librosa.load(f"{P}/voice/lines/viraj_{l['who']}/{i:02d}.flac", sr=16000)[0], np.zeros(6000, np.float32)]) for i, l in enumerate(L)]).astype(np.float32)
    heard = " ".join(s.text.strip() for s in ear.transcribe(y, language="hi", beam_size=5)[0]); said = [flat(w) for w in heard.split()]; joined = "".join(said)
    wrong = [w for l in L for w in l["text"].split() if flat(w) and flat(w) not in joined and not difflib.get_close_matches(flat(w), said, 1, .6)]
    os.makedirs(os.path.join(CACHE, ep["id"]), exist_ok=True); json.dump({"heard": heard, "maybe_wrong": wrong}, open(os.path.join(CACHE, ep["id"], "check.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("  maybe misheard:", wrong)
