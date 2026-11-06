"""Hindi narration for one episode with Kokoro (offline), with word-level timing.

Each segment is split into clauses at , । ? ! and every clause is synthesised
separately, so clause boundaries in the captions are exact. Inside a clause,
word times are spread by phoneme count (closer to real speech than letters).
"""
import json, os, re
import numpy as np, soundfile as sf

SR = 24000
CLAUSE_GAP = 0.14   # pause after a comma-type break
SEG_GAP = 0.45      # pause between segments


def _clauses(text):
    parts = re.split(r"(?<=[,।?!])\s+", text.strip())
    return [p for p in parts if p.strip()]


def _trim(a):
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz) == 0:
        return a
    return a[max(nz[0] - 480, 0): nz[-1] + 1200].astype(np.float32)


def _groups(n_words, max_words=4):
    """Split a clause of n words into caption lines of at most max_words, balanced."""
    k = max(1, -(-n_words // max_words))
    base, extra = divmod(n_words, k)
    out, i = [], 0
    for g in range(k):
        size = base + (1 if g < extra else 0)
        out.append((i, i + size)); i += size
    return out


def synth(ep, workdir, models_dir, voice="hm_omega", speed=1.0):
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
    sf.write(os.path.join(workdir, "voice.wav"), np.concatenate(out), SR)
    timing = {"segments": segs, "duration": t}
    json.dump(timing, open(os.path.join(workdir, "timing.json"), "w"), ensure_ascii=False, indent=1)
    return timing
