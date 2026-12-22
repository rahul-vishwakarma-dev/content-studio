"""Hindi narration with word-level timing.

Primary: Microsoft neural voice via edge-tts (natural Hindi, exact word boundaries).
Fallback: Kokoro (offline). Output: voice.wav + timing.json in workdir.
"""
import asyncio, json, os, re, subprocess
import numpy as np, soundfile as sf

SR = 24000
CLAUSE_GAP = 0.14   # Kokoro only: pause after a comma-type break
SEG_GAP = 0.22      # pause between segments
EDGE_VOICE = os.environ.get("KK_VOICE", "hi-IN-MadhurNeural")
EDGE_RATE = os.environ.get("KK_VOICE_RATE", "+10%")
EDGE_PITCH = os.environ.get("KK_VOICE_PITCH", "-2Hz")


def _clauses(text):
    parts = re.split(r"(?<=[,।?!])\s+", text.strip())
    return [p for p in parts if p.strip()]


def _trim(a):
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz) == 0:
        return a
    return a[max(nz[0] - 480, 0): nz[-1] + 1200].astype(np.float32)


def _groups(n_words, max_words=4):
    """Split n words into caption lines of at most max_words, balanced."""
    k = max(1, -(-n_words // max_words))
    base, extra = divmod(n_words, k)
    out, i = [], 0
    for g in range(k):
        size = base + (1 if g < extra else 0)
        out.append((i, i + size)); i += size
    return out


def _lines_for(words):
    """Caption lines: break at clause punctuation, then balance to <=4 words."""
    lines, start = [], 0
    for i, (w, _, _) in enumerate(words):
        if re.search(r"[,।?!]$", w) or i == len(words) - 1:
            for a0, a1 in _groups(i + 1 - start):
                lines.append([start + a0, start + a1])
            start = i + 1
    return lines


# ------------------------------------------------------------------ edge-tts
async def _edge_one(text, path):
    import edge_tts
    c = edge_tts.Communicate(text, EDGE_VOICE, rate=EDGE_RATE, pitch=EDGE_PITCH, boundary="WordBoundary")
    bounds = []
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                bounds.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    return bounds


def _decode(mp3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def _align(words, bounds, dur):
    """Map our written words onto edge-tts boundaries (punctuation may differ)."""
    clean = lambda s: re.sub(r"[,।?!—.\"'’‘]", "", s)
    bw = [b for b in bounds if clean(b[0]).strip()]
    if len(bw) == len(words):
        return [[w, b[1], b[2]] for w, b in zip(words, bw)]
    # fallback: greedy match by text, else spread by length
    out, j = [], 0
    for w in words:
        cw = clean(w)
        k = next((x for x in range(j, min(j + 3, len(bw))) if clean(bw[x][0]) == cw), None)
        if k is not None:
            out.append([w, bw[k][1], bw[k][2]]); j = k + 1
        else:
            out.append([w, None, None])
    known = [i for i, x in enumerate(out) if x[1] is not None]
    if not known:
        tot = sum(len(w) + 1 for w in words); t = 0.0
        for x in out:
            d = dur * (len(x[0]) + 1) / tot; x[1], x[2] = t, t + d; t += d
        return out
    for i, x in enumerate(out):
        if x[1] is None:
            prev = out[i - 1][2] if i and out[i - 1][2] is not None else 0.0
            nxt = next((out[k][1] for k in range(i + 1, len(out)) if out[k][1] is not None), dur)
            x[1], x[2] = prev, max(prev + 0.05, min(nxt, prev + 0.4))
    return out


def synth_edge(ep, workdir):
    segs = [dict(s) for s in ep["segments"]]
    out, t = [np.zeros(int(0.15 * SR), dtype=np.float32)], 0.15
    for i, s in enumerate(segs):
        mp3 = os.path.join(workdir, f"seg{i:02d}.mp3")
        for attempt in range(3):
            try:
                bounds = asyncio.run(_edge_one(s["text"], mp3)); break
            except Exception:
                if attempt == 2: raise
        a = _decode(mp3)
        lead = 0.0
        nz = np.where(np.abs(a) > 0.008)[0]
        if len(nz):
            lead = max(nz[0] - 240, 0) / SR
            a = a[max(nz[0] - 240, 0): nz[-1] + 2400]
        dur = len(a) / SR
        words = s["text"].split()
        al = _align(words, bounds, dur + lead)
        s["start"] = t
        s["words"] = [[w, round(t + max(a0 - lead, 0), 3), round(t + max(a1 - lead, 0.05), 3)] for w, a0, a1 in al]
        s["lines"] = _lines_for(s["words"])
        out += [a.astype(np.float32), np.zeros(int(SEG_GAP * SR), dtype=np.float32)]
        t += dur
        s["end"] = t
        t += SEG_GAP
    return segs, out, t


# ------------------------------------------------------------------ ElevenLabs (studio-quality Hindi storyteller)
EL_VOICE = os.environ.get("KK_ELEVEN_VOICE", "uuyFQegRan8rpIQCGu9K")  # "Viraj - Calm Devotional Narrator" (Katha Kosh is devotional)
EL_MODEL = os.environ.get("KK_ELEVEN_MODEL", "eleven_multilingual_v2")
EL_TASK = "KK"   # key-pool task name (studio/keys.py); Kabhi Socha sets "KS"


# Hook = excited, curious, fast; story = lively storyteller (not a slow, flat katha)
EL_HOOK = {"stability": 0.28, "similarity_boost": 0.8, "style": 0.65, "use_speaker_boost": True, "speed": 1.15}
EL_STORY = {"stability": 0.35, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True, "speed": 1.12}


def _eleven_one(text, mp3, prev=None, nxt=None, hook=False, seed=None, voice=None):
    import base64
    body = {"text": text, "model_id": EL_MODEL, "voice_settings": EL_HOOK if hook else EL_STORY}
    if seed is not None: body["seed"] = seed
    if prev: body["previous_text"] = prev
    if nxt: body["next_text"] = nxt
    if EL_MODEL == "eleven_v3":   # v3 takes no style, speed or neighbouring text
        body = {k: v for k, v in body.items() if k in ("text", "model_id", "seed")}
        body["voice_settings"] = {"stability": 0.5}
    from studio.voice import eleven   # shared key pool: every ELEVENLABS_API_KEY* secret, next key when one runs out
    d, key_name = eleven.request(EL_TASK, voice or EL_VOICE, body)
    print(f"   voice via {key_name}")
    open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
    al = d.get("alignment") or d.get("normalized_alignment") or {}
    chars, st, en = al.get("characters", []), al.get("character_start_times_seconds", []), al.get("character_end_times_seconds", [])
    bounds, cur, a0 = [], "", None
    for c, t0, t1 in zip(chars, st, en):
        if c.isspace():
            if cur: bounds.append((cur, a0, last)); cur = ""
            continue
        if not cur: a0 = t0
        cur += c; last = t1
    if cur: bounds.append((cur, a0, last))
    return bounds


VOICE_CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "voice")


def _eleven_cached(ep, i, text, prev, nxt, workdir, hook=False):
    """Each line is voiced once and kept in assets/voice/<episode>/ so re-renders (backfills) cost no credits."""
    import hashlib, json, shutil
    V = ep.get("voice") or EL_VOICE   # an episode/series can pick its own voice
    h = hashlib.sha1(f"{V}|{EL_MODEL}|{EL_HOOK if hook else EL_STORY}|{text}".encode()).hexdigest()[:10]
    d = os.path.join(VOICE_CACHE, ep["id"]); mp3c = os.path.join(d, f"{i:02d}_{h}.mp3"); jc = mp3c[:-4] + ".json"
    mp3 = os.path.join(workdir, f"el{i:02d}.mp3")
    if os.path.exists(mp3c) and os.path.exists(jc):
        shutil.copy(mp3c, mp3); return mp3, [tuple(b) for b in json.load(open(jc))]
    bounds = _eleven_one(text, mp3, prev, nxt, hook, voice=V)
    if os.environ.get("KK_VOICE_QA", "1") == "1":   # proof-listen; one fresh take if it sounds wrong
        from kk import voice_qa
        ok, issue = voice_qa.check(mp3, text)
        if not ok:
            print(f"   voice QA: line {i} rejected ({issue}), recording a fresh take")
            bounds = _eleven_one(text, mp3, prev, nxt, hook, seed=1000 + i, voice=V)
            ok2, issue2 = voice_qa.check(mp3, text)
            print("   voice QA retake:", "ok" if ok2 else f"still: {issue2}")
    os.makedirs(d, exist_ok=True); shutil.copy(mp3, mp3c); json.dump(bounds, open(jc, "w"), ensure_ascii=False)
    return mp3, bounds


def synth_eleven(ep, workdir):
    from studio.voice import eleven
    if not eleven.available(EL_TASK): raise RuntimeError("no ELEVENLABS_API_KEY* in env")
    segs = [dict(s) for s in ep["segments"]]
    out, t = [np.zeros(int(0.15 * SR), dtype=np.float32)], 0.15
    for i, s in enumerate(segs):
        mp3, bounds = _eleven_cached(ep, i, s["text"], segs[i - 1]["text"] if i else None, segs[i + 1]["text"] if i + 1 < len(segs) else None, workdir, hook=bool(s.get("hook") or i == 0))
        a = _decode(mp3)
        lead = 0.0
        nz = np.where(np.abs(a) > 0.008)[0]
        if len(nz):
            lead = max(nz[0] - 240, 0) / SR
            a = a[max(nz[0] - 240, 0): nz[-1] + 2400]
        dur = len(a) / SR
        al = _align(s["text"].split(), bounds, dur + lead)
        s["start"] = t
        s["words"] = [[w, round(t + max(a0 - lead, 0), 3), round(t + max(a1 - lead, 0.05), 3)] for w, a0, a1 in al]
        s["lines"] = _lines_for(s["words"])
        out += [a.astype(np.float32), np.zeros(int(SEG_GAP * SR), dtype=np.float32)]
        t += dur
        s["end"] = t
        t += SEG_GAP
    return segs, out, t


# ------------------------------------------------------------------ Gemini (expressive storyteller)
GEM_MODELS = os.environ.get("KK_GEMINI_TTS", "gemini-3.1-flash-tts-preview,gemini-2.5-flash-preview-tts").split(",")
GEM_VOICE = os.environ.get("KK_GEMINI_VOICE", "Charon")
GEM_STYLE = os.environ.get("KK_GEMINI_STYLE",
    "Read this aloud in Hindi as a warm, deep-voiced kathavachak telling a devotional story to a family at night: "
    "natural human storytelling, emotional and expressive, brisk, gripping pace like a top Instagram reels storyteller (no dragging), with suspense in the voice, short natural pauses after commas, "
    "real wonder and devotion in the voice, never robotic or flat. Pause for about one second "
    "after each paragraph. Read exactly these words and nothing else:")


def _gemini_pcm(text):
    import base64, requests
    key = os.environ["GEMINI_API_KEY"]; errs = []
    for m in GEM_MODELS:
        for attempt in range(2):
            try:
                r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m.strip()}:generateContent",
                                  params={"key": key}, timeout=300, json={
                    "contents": [{"parts": [{"text": text}]}],
                    "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                        "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": GEM_VOICE}}}}})
                if r.status_code == 429: errs.append(f"{m}: quota"); break
                r.raise_for_status()
                part = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
                pcm = np.frombuffer(base64.b64decode(part["data"]), dtype=np.int16).astype(np.float32) / 32768
                rate = int(re.search(r"rate=(\d+)", part.get("mimeType", "rate=24000")).group(1))
                if rate != SR:
                    pcm = np.interp(np.arange(0, len(pcm), rate / SR), np.arange(len(pcm)), pcm).astype(np.float32)
                print("Gemini TTS model:", m, "voice:", GEM_VOICE)
                return pcm
            except Exception as e:
                errs.append(f"{m}: {str(e)[:120]}")
    raise RuntimeError("gemini tts failed: " + " | ".join(errs))


def _pauses(a, min_gap):
    """[(start, end)] of silent stretches (seconds) longer than min_gap."""
    hop = int(0.01 * SR)
    env = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, mode="same"))[::hop]
    quiet = env < max(0.004, np.percentile(env, 30) * 0.6)
    out, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i) * 0.01 >= min_gap: out.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    return out


def synth_gemini(ep, workdir):
    segs = [dict(s) for s in ep["segments"]]
    a = _gemini_pcm(GEM_STYLE + "\n\n" + "\n\n".join(s["text"] for s in segs))
    a = _trim(a); dur = len(a) / SR
    gaps = [g for g in _pauses(a, 0.45) if 0.3 < g[0] < dur - 0.3]
    need = len(segs) - 1
    if len(gaps) < need:
        raise RuntimeError(f"could not find {need} paragraph pauses (got {len(gaps)})")
    # the longest pauses are paragraph breaks; keep them in time order
    cut = sorted(sorted(gaps, key=lambda g: g[1] - g[0], reverse=True)[:need])
    bounds = [0.0] + [(g0 + g1) / 2 for g0, g1 in cut] + [dur]
    out, t = [np.zeros(int(0.15 * SR), dtype=np.float32)], 0.15
    for i, s in enumerate(segs):
        x = _trim(a[int(bounds[i] * SR): int(bounds[i + 1] * SR)])
        d = len(x) / SR; words = s["text"].split()
        # clause pauses inside the segment anchor the clause groups; words spread by length within a clause
        clauses, cur = [], []
        for w in words:
            cur.append(w)
            if re.search(r"[,।?!]$", w): clauses.append(cur); cur = []
        if cur: clauses.append(cur)
        inner = sorted(sorted(_pauses(x, 0.12), key=lambda g: g[1] - g[0], reverse=True)[:len(clauses) - 1])
        if len(inner) == len(clauses) - 1:
            spans = [(0.0, inner[0][0] if inner else d)] + [(inner[k][1], inner[k + 1][0] if k + 1 < len(inner) else d) for k in range(len(inner))]
        else:
            tot = sum(len("".join(c)) for c in clauses); spans, c0 = [], 0.0
            for c in clauses:
                c1 = c0 + d * len("".join(c)) / tot; spans.append((c0, c1)); c0 = c1
        s["start"] = t; s["words"] = []
        for c, (c0, c1) in zip(clauses, spans):
            w8 = [len(w) + 2 for w in c]; tw = sum(w8); wt = c0
            for w, k in zip(c, w8):
                wd = (c1 - c0) * k / tw
                s["words"].append([w, round(t + wt, 3), round(t + wt + wd, 3)]); wt += wd
        s["lines"] = _lines_for(s["words"])
        out += [x.astype(np.float32), np.zeros(int(SEG_GAP * SR), dtype=np.float32)]
        t += d; s["end"] = t; t += SEG_GAP
    return segs, out, t


# ------------------------------------------------------------------ Kokoro
def synth_kokoro(ep, models_dir, voice="hm_omega", speed=1.0):
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(models_dir, "kokoro-v1.0.onnx"), os.path.join(models_dir, "voices-v1.0.bin"))
    voice = ep.get("voice", voice); speed = ep.get("speed", speed)

    def plen(word):
        try:
            return max(1, len(k.tokenizer.phonemize(re.sub(r"[,।?!—]", "", word), lang="hi")))
        except Exception:
            return len(word)

    segs = [dict(s) for s in ep["segments"]]
    out, t = [np.zeros(int(0.6 * SR), dtype=np.float32)], 0.6
    for s in segs:
        s["start"] = t
        s["words"], s["lines"] = [], []
        clauses = _clauses(s["text"])
        for ci, cl in enumerate(clauses):
            a, _ = k.create(cl, voice=voice, speed=speed, lang="hi")
            a = _trim(a)
            dur = len(a) / SR
            words = cl.split()
            w8 = [plen(w) + 1 for w in words]
            tot = sum(w8); wt = t
            first = len(s["words"])
            for w, x in zip(words, w8):
                d = dur * x / tot
                s["words"].append([w, round(wt, 3), round(wt + d, 3)]); wt += d
            for a0, a1 in _groups(len(words)):
                s["lines"].append([first + a0, first + a1])
            gap = CLAUSE_GAP if ci < len(clauses) - 1 else 0
            out += [a, np.zeros(int(gap * SR), dtype=np.float32)]
            t += dur + gap
        s["end"] = t
        out.append(np.zeros(int(SEG_GAP * SR), dtype=np.float32))
        t += SEG_GAP
    return segs, out, t


def synth(ep, workdir, models_dir):
    """Viraj (ElevenLabs) only: every Katha Kosh post uses his voice, and no other voice stands in (Rahul, 22 Dec 2026).
    KK_TTS names other engines for a silent-draft test; nothing that posts sets it."""
    order = os.environ.get("KK_TTS", "eleven").split(",")
    if not os.environ.get("GEMINI_API_KEY") and "gemini" in order: order.remove("gemini")
    from studio.voice import eleven
    if not eleven.available(EL_TASK) and "eleven" in order: order.remove("eleven")
    fns = {"eleven": lambda: synth_eleven(ep, workdir), "gemini": lambda: synth_gemini(ep, workdir), "edge": lambda: synth_edge(ep, workdir),
           "kokoro": lambda: synth_kokoro(ep, models_dir)}
    for engine in order:
        try:
            segs, out, t = fns[engine.strip()](); break
        except Exception as e:
            print(f"TTS {engine} unavailable:", e)
    else:
        raise RuntimeError("no TTS engine worked")
    sf.write(os.path.join(workdir, "voice.wav"), np.concatenate(out), SR)
    timing = {"segments": segs, "duration": t, "engine": engine}
    json.dump(timing, open(os.path.join(workdir, "timing.json"), "w"), ensure_ascii=False, indent=1)
    print("TTS engine:", engine, f"{t:.1f}s")
    return timing
