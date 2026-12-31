"""Free English voice for Big Head Tales: Kokoro-82M (Apache 2.0), narrator am_fenrir, the same voice as Oops Ahoy. No key, no credits.
Rahul, 31 Dec 2026: Big Head Tales uses this voice, ElevenLabs is kept for the Hindi channels. Runs on a GitHub runner (never in Claude's cloud).

    synth(script_lines, names=...)  -> (mp3_bytes, words[[w, start, end]], meta)      # same shape as studio/voice/eleven.py synth()
    python studio/voice/kokoro_en.py names <episode.json> ...                         # only lists the words the model has to guess, with how it says them

words has exactly one entry per script word (the film's cut points count words). A word the model did not say, or a time that makes no sense, stops the run.
Needs: pip install "torch==2.7.1" (cpu), "kokoro>=0.9.4" soundfile, faster-whisper (only for the check), plus espeak-ng and ffmpeg.
"""
import json, os, re, subprocess, sys, tempfile

VOICE, SPEED = "am_fenrir", 1.0      # the edit speeds the take up by the film's tempo (1.08), which gives Oops Ahoy's narrator speed
SR = 24000
GAP = 0.2                            # seconds between two script lines
LUFS = -16.7                         # with peaks at 0.89: the level of the channel's earlier voice (measured on 6 films, -16.4 to -17.1)
# How to say names the model gets wrong (its American sound letters: A = ay, I = eye, O = oh, W = ow, Y = oy). One film's own: episode.json voice.names
NAMES = {"Ptahmes": "tˈɑmɛs", "Pierre": "piˈɛɹ", "Hiero": "hˈIəɹO", "Bubastis": "bjubˈæstɪs", "Mithridates": "mˌɪθɹədˈATiz", "Kushim": "kˈuʃɪm", "Berthier": "bˌɛɹtiˈA",
         "Djoser": "ʤˈOsəɹ", "Menkaure": "mɛnkˈWɹA", "Catullus": "kətˈʌləs", "Hesy-Ra": "hˌɛsi ɹˈɑ"}

_pipe = None
GUESSED = {}      # {word: how the model will say it}, filled while it reads


def pipe(names=None):
    global _pipe
    if _pipe is None:
        from kokoro import KPipeline
        _pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
        ask = _pipe.g2p.fallback             # only asked for words that are in none of the model's dictionaries
        def noted(tk):
            r = ask(tk); GUESSED[tk.text] = r[0]; return r
        _pipe.g2p.fallback = noted
    _pipe.g2p.lexicon.golds.update({**NAMES, **(names or {})})
    return _pipe


def chars(s):
    return re.sub(r"[\W_]", "", s.lower())


def align(line, tokens):
    """[[word, start, end]] for each word of the line, from the model's tokens [(text, start, end)]: matched letter by letter, so the
    way the model splits "2,000-year-old" does not matter."""
    said = [(c, a, b) for t, a, b in tokens for c in chars(t)]
    if "".join(c for c, _, _ in said) != chars(line):
        raise ValueError(f"the voice does not match the script line: {line!r} / {' '.join(t for t, _, _ in tokens)!r}")
    out, i, last = [], 0, 0.0
    for w in line.split():
        n = len(chars(w))
        ts = [(a, b) for _, a, b in said[i:i + n] if a is not None and b is not None]; i += n
        if n and not ts: raise ValueError(f"no time for {w!r} in {line!r}")
        a, b = (ts[0][0], ts[-1][1]) if ts else (last, last)      # a lone dash is a word of the script, but silent
        out.append([w, a, b]); last = b
    return out


def check(words, script):
    if [w for w, _, _ in words] != script.split(): raise ValueError("voice words != script words")
    for (w, a, b), nxt in zip(words, words[1:] + [None]):
        if chars(w) and not 0.02 < b - a < 3: raise ValueError(f"{w!r} takes {b - a:.2f} s")
        if nxt and nxt[1] < b - 0.05: raise ValueError(f"{nxt[0]!r} starts before {w!r} ends")


def master(y):
    """Samples -> mp3 bytes at the channel's voice level: light compression, then a gain into a limiter at 0.89."""
    import soundfile as sf
    with tempfile.TemporaryDirectory() as d:
        raw, wav, mp3 = (os.path.join(d, n) for n in ("raw.wav", "c.wav", "v.mp3"))
        sf.write(raw, y, SR)
        comp = "highpass=f=60,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120"
        def loud(path, af="anull"):
            e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", af + ",ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
            return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
        gain = LUFS - loud(raw, comp)
        for _ in range(3):              # the limiter takes a little loudness away: correct for it
            af = f"{comp},volume={gain:.2f}dB,aresample=96000,alimiter=limit=0.89:level=false:attack=3:release=60,aresample=44100"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, wav], check=True)
            got = loud(wav); gain += LUFS - got
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-b:a", "128k", mp3], check=True)
        return open(mp3, "rb").read(), got


def heard(y, script):
    """What Whisper hears and the share of words it hears differently. Names and years always differ a little: a note for a person, not a gate."""
    import numpy as np
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", "16000", "-f", "f32le", "-"],
                         input=y.tobytes(), capture_output=True, check=True).stdout      # not faster_whisper's own reader: it breaks with newer PyAV
    x = np.frombuffer(raw, np.float32)
    text = " ".join(s.text.strip() for s in WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(x, language="en")[0])
    norm = lambda s: re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("’", "'")).split()
    a, b = norm(script), norm(text); d = list(range(len(b) + 1))
    for i, p in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, q in enumerate(b, 1): prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (p != q))
    return text, round(d[-1] / max(1, len(a)), 3)


def synth(lines, voice=VOICE, speed=SPEED, names=None):
    import numpy as np
    p = pipe(names); GUESSED.clear(); out, words, t = [], [], 0.0
    for line in lines:
        audio, toks, t0 = [], [], 0.0
        for r in p(line, voice=voice, speed=speed):
            for k in r.tokens or []:
                ok = k.start_ts is not None and k.end_ts is not None
                toks.append((k.text, k.start_ts + t0 if ok else None, k.end_ts + t0 if ok else None))
            a = r.audio.numpy(); audio.append(a); t0 += len(a) / SR
        y = np.concatenate(audio); ws = align(line, toks)
        a, b = max(0.0, ws[0][1] - 0.04), min(ws[-1][2] + 0.14, len(y) / SR)     # cut the silence around the line
        y = y[int(a * SR):int(b * SR)].copy(); f = int(0.008 * SR)
        y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
        words += [[w, round(s - a + t, 3), round(e - a + t, 3)] for w, s, e in ws]
        out += [y, np.zeros(int(GAP * SR), np.float32)]; t += (len(y) + int(GAP * SR)) / SR
    y = np.concatenate(out).astype(np.float32); script = " ".join(lines)
    check(words, script)
    mp3, lufs = master(y); text, err = heard(y, script)
    meta = {"engine": "kokoro", "model": "Kokoro-82M", "voice_id": voice, "speed": speed, "seconds": round(len(y) / SR, 1), "lufs": lufs,
            "words_per_s": round(len(words) / words[-1][2], 2), "guessed_words": dict(GUESSED), "word_error": err, "heard": text}
    return mp3, words, meta


if __name__ == "__main__" and sys.argv[1:2] == ["names"]:
    for path in sys.argv[2:]:
        ep = json.load(open(path)); p = pipe((ep.get("voice") or {}).get("names")); GUESSED.clear()
        for line in ep["script"]: p.g2p(line)
        print(ep.get("id", path), json.dumps(GUESSED, ensure_ascii=False))
