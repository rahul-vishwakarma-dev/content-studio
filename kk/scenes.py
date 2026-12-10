"""Illustrated scene art for an episode (one image per story segment).

1. An LLM turns the Hindi script into a character sheet + one English image prompt per
   segment (cached in assets/<id>/scenes.json, editable by hand).
2. Cloudflare Workers AI FLUX.2 [klein 4B] (free 10k neurons/day ~ 60 images) draws each scene at 1080x1920. The first scene is
   passed as a reference image to the rest, so style and characters stay consistent.
Fallbacks: Pollinations (if POLLINATIONS_TOKEN set). If nothing works, the renderer
falls back to the procedural look, so posting never blocks on art.
"""
import base64, io, json, os, re, time
import requests
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
W, H = 1080, 1920
CF_IMG_MODEL = os.environ.get("KK_IMG_MODEL", "@cf/black-forest-labs/flux-2-klein-4b")
CF_LLM_MODEL = os.environ.get("KK_LLM_MODEL", "@cf/meta/llama-3.3-70b-instruct-fp8-fast")

STYLE = ("Style: flat 2D Indian paper-cut puppet illustration, like a storybook shadow-puppet theatre (tholu bommalata), "
         "characters built from flat cardstock pieces with small visible joint pins at shoulders, elbows and knees, "
         "simple flat colour shapes with subtle paper-grain texture and soft hand-painted gradients, delicate ornamental pattern details, "
         "either a warm parchment cream-and-ochre background or a deep violet-indigo night sky full of tiny golden stars, "
         "soft golden god-rays of light, minimal uncluttered background, characters in side or three-quarter profile, "
         "Clean, carefully drawn faces: both eyes the same size, level and looking the same way, small well-shaped nose, "
         "natural ears, correct hands with five fingers, correct anatomy, no extra or merged limbs. "
         "NOT photorealistic, NOT 3D, NOT anime. Full-bleed vertical 9:16 composition filling the canvas edge to edge, "
         "main subject in the upper half, calm empty space in the lower middle. "
         "No text, no letters, no watermark, no frame, no borders, no black bars.")
STYLE_VER = "puppet1"  # bump to redraw art in a new look

SYSTEM = """You are the art director of a mythology storytelling channel that tells hidden, little-known stories from the Puranas, Ramayan and Mahabharat in a flat 2D paper-puppet style.
Given an episode script split into numbered segments, return STRICT JSON:
{"characters": "<one paragraph: fixed visual description of every recurring character - age, skin tone, hair, costume colours, jewellery, divine attributes>",
 "scenes": ["<prompt for segment 1>", "<prompt for segment 2>", ...]}
Rules:
- Exactly one scene per segment, same order. Each scene prompt 30-60 English words: who is in frame (by name AND short look), what they do, setting, camera framing (close-up / medium / wide), lighting and mood.
- Show exactly the moment that line describes, with only the characters that line (or the story at that point) involves; never add characters who are not there. Vary framing between scenes.
- Hanuman and all vanaras have monkey faces (vanara), never a human face. Ravan has ten heads. Demons are stylised, not scary.
- Fire, battle and danger are shown in a gentle storybook way (glow, smoke, silhouettes), never violent.
- Deities are always shown respectfully, serene and dignified, with traditional iconography (Shiva: blue-grey skin, matted hair, crescent moon, trishul, Ganga; Krishna: blue skin, peacock feather, flute, yellow dhoti; Ram: blue-green skin, bow, saffron-gold attire; Hanuman: strong vanara with golden-orange fur, gada; Vishnu: four arms, chakra, conch). Never comical, never gore, no blood.
- No text or letters in the image.
Return only the JSON."""


def _cf():
    acc, tok = os.environ.get("CF_ACCOUNT_ID"), os.environ.get("CF_API_TOKEN")
    return (acc, tok) if acc and tok else (None, None)


def available():
    return bool(_cf()[0] or os.environ.get("POLLINATIONS_TOKEN"))


# ---------------------------------------------------------------- prompts
def _llm(messages):
    acc, tok = _cf()
    if acc:
        r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{CF_LLM_MODEL}",
                          headers={"Authorization": f"Bearer {tok}"}, json={"messages": messages, "max_tokens": 2500}, timeout=120)
        r.raise_for_status()
        res = r.json()["result"]
        return res["response"] if isinstance(res["response"], str) else json.dumps(res["response"])
    r = requests.post("https://text.pollinations.ai/openai", json={"model": "openai", "messages": messages},
                      headers={"User-Agent": "kathakosh-bot"} | ({"Authorization": "Bearer " + os.environ["POLLINATIONS_TOKEN"]}
                                                                if os.environ.get("POLLINATIONS_TOKEN") else {}), timeout=120)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def story_segments(ep):
    return [s for s in ep["segments"] if s["bg"] != "cta"]


def plan(ep):
    segs = story_segments(ep)
    script = "\n".join(f"{i + 1}. {s['text']}" for i, s in enumerate(segs))
    user = f"Episode title: {ep['title']} ({ep.get('yt_title', '')})\nSummary: {ep.get('summary', '')}\nSegments:\n{script}"
    for attempt in range(3):
        try:
            txt = _llm([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}])
            data = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
            if len(data["scenes"]) == len(segs):
                return data
            print("scene count mismatch", len(data["scenes"]), len(segs))
        except Exception as e:
            print("plan attempt", attempt, e)
        time.sleep(4)
    raise RuntimeError("could not plan scenes")


# ---------------------------------------------------------------- images
def _trim_bars(im):
    """Cut flat dark/light letterbox bands the model sometimes paints at the edges."""
    import numpy as np
    a = np.asarray(im.convert("L")).astype(float); rows = a.mean(1); var = a.std(1)
    flat = (var < 6) & ((rows < 30) | (rows > 235))
    b = len(rows)
    while b > len(rows) * 0.5 and flat[b - 1]: b -= 1
    t = 0
    while t < len(rows) * 0.3 and flat[t]: t += 1
    return im.crop((0, t, im.width, b)) if (t or b < len(rows)) else im


def _fit(data):
    im = Image.open(io.BytesIO(data)).convert("RGB") if isinstance(data, (bytes, bytearray)) else data.convert("RGB")
    im = _trim_bars(im)
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def _cf_image(prompt, seed, ref=None):
    acc, tok = _cf()
    files = {"prompt": (None, prompt), "width": (None, os.environ.get("KK_IMG_W", "864")), "height": (None, os.environ.get("KK_IMG_H", "1536")), "seed": (None, str(seed))}
    if ref is not None:
        b = io.BytesIO(); r = ref.copy(); r.thumbnail((288, 511)); r.save(b, "JPEG", quality=90)
        files["input_image_0"] = ("ref.jpg", b.getvalue(), "image/jpeg")
    r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{CF_IMG_MODEL}",
                      headers={"Authorization": f"Bearer {tok}"}, files=files, timeout=180)
    if r.status_code >= 400:
        raise RuntimeError(f"CF {r.status_code}: {r.text[:300]}")
    if r.headers.get("content-type", "").startswith("image/"):
        return r.content
    res = r.json().get("result", {})
    return base64.b64decode(res["image"])


def _poll_image(prompt, seed):
    import urllib.parse
    url = (f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}"
           f"?width=1080&height=1920&model=flux&nologo=true&safe=true&seed={seed}")   # safe=true: Pollinations' NSFW filter
    r = requests.get(url, headers={"Authorization": "Bearer " + os.environ["POLLINATIONS_TOKEN"], "User-Agent": "kathakosh-bot"}, timeout=180)
    r.raise_for_status()
    return r.content


_CF_OUT = [False]


def draw(prompt, seed, ref=None):
    errs = []
    for attempt in range(3):
        if errs and "flagged" in errs[-1]: break
        if _cf()[0] and not _CF_OUT[0]:
            try:
                return _fit(_cf_image(prompt, seed, ref))
            except Exception as e:
                errs.append(str(e))
                if "4006" in str(e) or "daily" in str(e).lower():  # free allocation used up: Pollinations for the rest of the run
                    _CF_OUT[0] = True; print("   cloudflare image allowance used up -> Pollinations")
        if os.environ.get("POLLINATIONS_TOKEN"):
            try:
                return _fit(_poll_image(prompt, seed))
            except Exception as e:
                errs.append(str(e))
        time.sleep(6 * (attempt + 1))
    raise RuntimeError("image failed: " + " | ".join(errs[-3:]))


QA_PROMPT = ("You are the art QA reviewer for a 2D storybook illustration (flat paper-puppet style is intended, keep that). "
             "Reject ONLY clear drawing errors a viewer would notice: eyes misaligned, different sizes or pointing in different "
             "directions, melted or lopsided faces, blob/round deformed noses or ears, missing or extra eyes, extra or missing "
             "limbs or fingers, bodies merged together, garbled text or letters, black borders. "
             'Reply with JSON only: {"ok": true} or {"ok": false, "issue": "<short description>"}')


def qa(im):
    """Vision check for anatomy errors (Gemini). Returns (ok, issue). Never blocks if unavailable."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key or os.environ.get("KK_ART_QA", "1") == "0": return True, ""
    b = io.BytesIO(); r = im.copy(); r.thumbnail((576, 1024)); r.save(b, "JPEG", quality=88)
    body = {"contents": [{"parts": [{"text": QA_PROMPT}, {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    for m in _gem_models():
        try:
            resp = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}", json=body, timeout=60)
            if not resp.ok: continue
            d = json.loads(resp.json()["candidates"][0]["content"]["parts"][0]["text"])
            return bool(d.get("ok", True)), d.get("issue", "")
        except Exception as e:
            print("  qa error:", str(e)[:120])
    return True, ""


def draw_checked(prompt, seed, ref=None, tries=None):
    """Draw, check anatomy, redraw with a new seed (max KK_ART_QA_TRIES) if faces/bodies are broken."""
    tries = int(os.environ.get("KK_ART_QA_TRIES", "2")) if tries is None else tries
    im = draw(prompt, seed, ref)
    for k in range(tries):
        ok, issue = qa(im)
        if ok: return im
        print(f"  qa reject ({issue}); redrawing")
        im = draw(prompt + f"\nAvoid this mistake: {issue}. Draw faces and hands carefully and correctly.", seed + 1000 * (k + 1), ref)
    return im


def asset_dir(ep):
    return os.path.join(ASSETS, ep["id"])


def _style_ok(d):
    pj = os.path.join(d, "scenes.json")
    return os.path.exists(pj) and json.load(open(pj)).get("style") == STYLE_VER


def ready(ep):
    d = asset_dir(ep)
    return _style_ok(d) and all(os.path.exists(os.path.join(d, f"scene_{i:02d}.jpg")) for i in range(len(story_segments(ep))))


def prepare(ep, budget=None):
    """Plan + draw any missing scenes. Returns number of images drawn."""
    d = asset_dir(ep); os.makedirs(d, exist_ok=True)
    pj = os.path.join(d, "scenes.json")
    if os.path.exists(pj):
        meta = json.load(open(pj))
        if meta.get("style") != STYLE_VER:  # old look: keep it as a fallback, redraw in the new style
            od = os.path.join(d, "old"); os.makedirs(od, exist_ok=True)
            for f in os.listdir(d):
                if f.startswith("scene_") and f.endswith(".jpg"): os.replace(os.path.join(d, f), os.path.join(od, f))
            meta["style"] = STYLE_VER; json.dump(meta, open(pj, "w"), ensure_ascii=False, indent=1)
    else:
        meta = plan(ep); meta["style"] = STYLE_VER; json.dump(meta, open(pj, "w"), ensure_ascii=False, indent=1)
    seed = sum(map(ord, ep["id"])) % 100000
    n = 0; ref = None
    first = os.path.join(d, "scene_00.jpg")
    if os.path.exists(first): ref = Image.open(first)
    for i, sc in enumerate(meta["scenes"]):
        p = os.path.join(d, f"scene_{i:02d}.jpg")
        if os.path.exists(p): continue
        if budget is not None and n >= budget: break
        prompt = f"{sc}\nCharacters: {meta['characters']}\n{STYLE}"
        if ref is not None:
            prompt = "Keep the exact art style, colour palette and character designs of the reference image. " + prompt
        try:
            im = draw_checked(prompt, seed + i, ref)
        except RuntimeError as e:
            if "flagged" not in str(e): raise
            try:  # safety filter: retry once with a softer prompt and no reference
                im = draw(f"{sc}\nGentle, peaceful, family-friendly devotional storybook scene.\n{STYLE}", seed + 100 + i)
            except RuntimeError:
                prev = os.path.join(d, f"scene_{i - 1:02d}.jpg") if i else None
                if not prev or not os.path.exists(prev): raise
                print("  flagged twice, reusing previous scene for", i)
                im = Image.open(prev).transpose(Image.FLIP_LEFT_RIGHT)
        im.save(p, "JPEG", quality=90, optimize=True); n += 1
        if ref is None: ref = im
        print("  drew", p)
    return n


def _gem_models():
    try:
        from kk.gem import models
    except ImportError:
        import sys as _s; _s.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))); from kk.gem import models
    return models()
