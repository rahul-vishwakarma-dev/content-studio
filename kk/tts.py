"""Hindi narration with word-level timing.

Primary: Microsoft neural voice via edge-tts (natural Hindi, exact word boundaries).
Fallback: Kokoro (offline). Output: voice.wav + timing.json in workdir.
"""
import asyncio, json, os, re, subprocess
import numpy as np, soundfile as sf

SR = 24000
CLAUSE_GAP = 0.14   # Kokoro only: pause after a comma-type break
SEG_GAP = 0.35      # pause between segments
EDGE_VOICE = os.environ.get("KK_VOICE", "hi-IN-MadhurNeural")
EDGE_RATE = os.environ.get("KK_VOICE_RATE", "-6%")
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
    out, t = [np.zeros(int(0.5 * SR), dtype=np.float32)], 0.5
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
    engine = "edge"
    try:
        if os.environ.get("KK_TTS", "edge") != "edge": raise RuntimeError("edge disabled")
        segs, out, t = synth_edge(ep, workdir)
    except Exception as e:
        print("edge-tts unavailable, using Kokoro:", e)
        engine = "kokoro"
        segs, out, t = synth_kokoro(ep, models_dir)
    sf.write(os.path.join(workdir, "voice.wav"), np.concatenate(out), SR)
    timing = {"segments": segs, "duration": t, "engine": engine}
    json.dump(timing, open(os.path.join(workdir, "timing.json"), "w"), ensure_ascii=False, indent=1)
    print("TTS engine:", engine, f"{t:.1f}s")
    return timing
