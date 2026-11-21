"""English on-screen captions (Hindi voice stays). Style: centred serif ALL CAPS, 2-4 word chunks,
one word per chunk highlighted in teal (mark it in the script as *WORD*, else the longest word).

Episode segments may carry "en": "English line with *highlight* words". Episodes without it are
translated once at render time (Gemini, then Cloudflare LLM) and cached in the workdir."""
import json, os, re
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STOP = {"the", "a", "an", "and", "of", "to", "in", "on", "his", "her", "he", "she", "it", "was", "is",
        "for", "with", "that", "this", "but", "as", "at", "by", "from", "they", "their", "had", "has", "own", "my", "your", "him", "into", "who"}


def chunks(text, maxw=4, maxc=20):
    """Split into short caption chunks: list of [(WORD, highlighted), ...]."""
    toks = text.replace("—", " — ").split()
    out, cur = [], []
    punct = lambda w: bool(re.search(r"[.,!?;:…]$", w.strip("*"))) or w == "—"
    for j, tk in enumerate(toks):
        cur.append(tk)
        clen = len(" ".join(w.strip("*") for w in cur))
        end = punct(tk)
        lone = j + 1 < len(toks) and punct(toks[j + 1]) and len(cur) < maxw + 1 and clen < maxc + 10
        if (len(cur) >= maxw or clen >= maxc) and lone and not end: continue  # don't orphan "WEAPON."
        if len(cur) >= maxw or clen >= maxc or end:
            carry = []
            # never end a chunk on a little word ("A THOUSAND LOTUSES A")
            while not end and len(cur) > 1 and cur[-1].strip("*").lower() in STOP:
                carry.insert(0, cur.pop())
            out.append(cur); cur = carry
    if cur:
        if out and len(cur) == 1 and len(out[-1]) < maxw: out[-1] += cur
        else: out.append(cur)
    res = []
    for ch in out:
        words = [w for w in ch if w != "—"]
        if not words: continue
        marked = [w.startswith("*") for w in words]
        clean = [re.sub(r"[*]", "", w).upper() for w in words]
        if not any(marked):
            cand = [(len(re.sub(r"\W", "", c)), i) for i, c in enumerate(clean) if c.lower().strip(".,!?") not in STOP]
            if cand and max(cand)[0] >= 4: marked[max(cand)[1]] = True
        res.append(list(zip(clean, marked)))
    return res


def timed(seg):
    """[(start, end, chunk)] spread over the segment's spoken span by length."""
    cs = chunks(seg["en"])
    st, en = seg["start"], seg["end"]
    if seg.get("words"):
        st, en = seg["words"][0][1], seg["words"][-1][2]
    lens = [sum(len(w) for w, _ in c) + 3 for c in cs]
    tot = sum(lens) or 1; t = st; out = []
    for c, l in zip(cs, lens):
        d = (en - st) * l / tot
        out.append((t, t + d, c)); t += d
    return out


# ---------------------------------------------------------------- translation
PROMPT = """Translate each numbered Hindi line of a mythology reel into short, punchy, natural English
for on-screen captions (same meaning, simple words, max 18 words per line). In every line wrap the 1-2
most dramatic words in *asterisks*. Keep names (Krishna, Shiva, Hanuman...). Return STRICT JSON:
{"lines": ["...", "..."], "hook": "<4-7 word ALL CAPS hook for the first line>"}"""


def _gemini(user):
    key = os.environ.get("GEMINI_API_KEY")
    if not key: raise RuntimeError("no gemini key")
    for m in _gem_models():
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}",
                          json={"contents": [{"parts": [{"text": PROMPT + "\n\n" + user}]}],
                                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}}, timeout=90)
        if r.ok:
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    raise RuntimeError(f"gemini {r.status_code}")


def _cfllm(user):
    from kk import scenes
    return scenes._llm([{"role": "system", "content": PROMPT}, {"role": "user", "content": user}])


def ensure(ep, workdir=None):
    """Fill seg['en'] (and ep['hook_en']) for any story/cta segment that lacks it. Never raises."""
    segs = ep["segments"]
    need = [i for i, s in enumerate(segs) if not s.get("en")]
    if not need: return ep
    cache = os.path.join(workdir, "en.json") if workdir else None
    data = None
    if cache and os.path.exists(cache):
        data = json.load(open(cache))
    if not data:
        user = "\n".join(f"{i + 1}. {s['text']}" for i, s in enumerate(segs))
        for fn in (_gemini, _cfllm):
            try:
                txt = fn(user)
                d = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
                if len(d["lines"]) == len(segs): data = d; break
            except Exception as e:
                print("translate:", fn.__name__, e)
        if data and cache: json.dump(data, open(cache, "w"), ensure_ascii=False)
    if data:
        for i in need: segs[i]["en"] = data["lines"][i]
        ep.setdefault("hook_en", data.get("hook"))
    return ep


def _gem_models():
    try:
        from kk.gem import models
    except ImportError:
        import sys as _s; _s.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))); from kk.gem import models
    return models()
