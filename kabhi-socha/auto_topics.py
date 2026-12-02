"""Keeps the Kabhi Socha queue full, so two Shorts go out every day without anyone touching it.

  python kabhi-socha/auto_topics.py --min-days 5 --batch 10

If fewer than --min-days of future slots are queued, Gemini writes new episodes in the same shape as
make_episodes.py. Every episode then goes through a separate fact-check call with Google Search grounding.
Anything not confirmed is thrown away (better to post fewer than to post a wrong fact).
"""
import argparse, datetime, glob, json, os, re, sys, time
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
EP_DIR = os.path.join(HERE, "episodes")
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
CTA = "फॉलो करो, कभी सोचा!"
SLOTS = ("13:00", "19:00")
COLORS = {"coral", "green", "blue", "yellow"}
API = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}"

WRITE = """You write viral Hindi YouTube Shorts for the channel "Kabhi Socha?" (Indian audience, 18-35, Hindi in Devanagari).
Topic = an everyday thing Indians see daily but never questioned (kitchen, trains, UPI/money, roads, phones, festivals, body, weather, shops).
Psychology that must be in it:
- Line 1 (hook, 1-2 s): a shocking, relatable question or contradiction. It must create a curiosity gap. No greeting, no "दोस्तों".
- Line 2: deepen the mystery or bust a common belief ("ज़्यादातर लोग सोचते हैं... पर").
- Lines 3-4: the real answer, simple words, one concrete number or name the viewer can repeat to friends.
- Line 5: one bonus surprise that makes people comment or share ("और असली कमाल ये है...").
Total spoken words in lines 1-5: 45-65 (the Short must be 25-30 s). HARD LIMIT: never more than 65 words, count them. Short punchy sentences, spoken Hindi, numbers written as words.
Every fact must be true and widely verifiable. No myths, no health advice, no politics, no religion, no brands making claims.
Do NOT repeat or closely resemble any of these existing topics: {used}

Reply JSON only:
{{"slug": "lowercase_ascii_two_words",
 "mood": "energetic (tech, vehicles, how-it-works) | mystery (planes, secrets, what-if, danger) | curious (home, food, body, everyday)", "title": "<Hindi question title, max 60 chars, 1 emoji at end>",
 "cover": "<Hindi 2-4 word teaser shown big on the thumbnail, ends with ?>",
 "tags": ["3 English lowercase tags"],
 "desc": "<2 Hindi sentences: the answer in plain words>",
 "scenes": [
  {{"say": "<line 1>", "img": "<English photo prompt, realistic Indian setting, the exact subject clearly visible>"}},
  {{"say": "<line 2>", "img": "...", "badge": "<Hindi 2-5 words>", "color": "blue|coral|green|yellow"}},
  {{"say": "<line 3>", "img": "...", "title": "<Hindi 1-3 words: the name of the answer>", "sub": "<SAME IN ENGLISH CAPS>"}},
  {{"say": "<line 4>", "img": "...", "badge": "<Hindi 2-5 words with the key number>", "color": "coral"}},
  {{"say": "<line 5>", "img": "...", "chips": ["<Hindi 1-3 words>", "<...>", "<...>"]}},
  {{"say": "{cta}", "img": "<soft blurred bokeh background that fits the topic, empty center>"}}]}}"""

CHECK = """Fact-check this Hindi YouTube Short for an Indian audience. Use Google Search. Check every factual claim in "say",
"badge", "title", "chips" and "desc" (numbers, names, causes). Be strict: a claim that is a popular myth, exaggerated,
or only true in some cases is NOT ok.
{ep}
Reply with JSON only, no other text: {{"ok": true}} if everything is correct, otherwise {{"ok": false, "issue": "<short reason>"}}"""


def first_json(txt):
    """First complete JSON object in the reply (grounded answers often add text or a 2nd object after it)."""
    txt = re.sub(r"```(?:json)?", "", txt)
    dec, i = json.JSONDecoder(), txt.find("{")
    while i != -1:
        try:
            return dec.raw_decode(txt, i)[0]
        except ValueError:
            i = txt.find("{", i + 1)
    raise ValueError("no JSON object in reply")


def gemini(prompt, *, search=False, temp=0.9):
    key = os.environ["GEMINI_API_KEY"]
    body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": temp}}
    if search:
        body["tools"] = [{"google_search": {}}]
    else:
        body["generationConfig"]["responseMimeType"] = "application/json"
    for m in _gem_models():
        for _ in range(3):
            try:
                r = requests.post(API.format(m=m, k=key), json=body, timeout=90)
                if r.status_code in (429, 500, 503): print("   gemini", m, r.status_code, "(busy, next model)" + (" [search]" if search else ""), re.sub(r"\s+", " ", r.text)[:260] if r.status_code == 429 else ""); time.sleep(10); break   # busy: try the next model
                if not r.ok: print("   gemini", m, r.status_code, r.text[:400]); break
                cand = r.json()["candidates"][0]
                txt = "".join(p.get("text", "") for p in (cand.get("content") or {}).get("parts", []))
                if not txt.strip(): print("   gemini", m, "empty reply, finish:", cand.get("finishReason")); break
                return first_json(txt)
            except Exception as ex:
                print("   gemini error:", str(ex)[:120]); time.sleep(5)
    return None


SHORTEN = """Shorten the spoken Hindi lines ("say") of scenes 1-5 in this YouTube Short so their TOTAL is 50-62 words.
Keep every fact exactly as it is (no new facts, numbers or names), keep the hook question in line 1, spoken Hindi, numbers as words.
Return the SAME JSON with only the "say" values of scenes 1-5 changed. JSON only.
{ep}"""


def shorten(e):
    x = gemini(SHORTEN.format(ep=json.dumps(e, ensure_ascii=False)), temp=0.3)
    if x and len(x.get("scenes") or []) == len(e["scenes"]):
        print("   tightened:", sum(len(s["say"].split()) for s in e["scenes"][:5]), "->", sum(len(s.get("say", "").split()) for s in x["scenes"][:5]), "words")
        return x
    return None


def valid(e):
    sc = e.get("scenes") or []
    if len(sc) != 6 or not all(s.get("say") and s.get("img") for s in sc): return "need 6 scenes with say+img"
    words = sum(len(s["say"].split()) for s in sc[:5])
    if not 38 <= words <= 75: return f"{words} words"
    if not re.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)*", e.get("slug", "")): return "bad slug"
    for s in sc:
        if "color" in s and s["color"] not in COLORS: s["color"] = "coral"
        if re.search(r"[a-zA-Z]{4,}", s["say"]): return "English in voice line"
    if not all(e.get(k) for k in ("title", "cover", "desc")): return "missing title/cover/desc"
    return ""


def episodes():
    return [json.load(open(f)) for f in sorted(glob.glob(os.path.join(EP_DIR, "*.json")))]


def slot_dt(e):
    h, m = map(int, e["time_ist"].split(":"))
    return datetime.datetime.fromisoformat(e["date"]).replace(hour=h, minute=m, tzinfo=IST)


def next_slots(last, n):
    d, t = datetime.date.fromisoformat(last["date"]), last["time_ist"]
    today = datetime.datetime.now(IST).date()
    if d < today: d, t = today - datetime.timedelta(days=1), SLOTS[-1]
    out = []
    for _ in range(n):
        if t == SLOTS[0]: t = SLOTS[1]
        else: d, t = d + datetime.timedelta(days=1), SLOTS[0]
        out.append((d.isoformat(), t))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-days", type=float, default=5)
    ap.add_argument("--batch", type=int, default=10)
    ap.add_argument("--dry", action="store_true", help="write + fact-check but only print, don't save")
    ap.add_argument("--budget-min", type=float, default=13, help="stop starting new topics after this many minutes (job limit is 20)")
    a = ap.parse_args()
    if not os.environ.get("GEMINI_API_KEY"):
        print("no GEMINI_API_KEY, skipping refill"); return
    eps = episodes()
    now = datetime.datetime.now(IST)
    ahead = [e for e in eps if slot_dt(e) > now]
    print(f"queue: {len(ahead)} upcoming Shorts")
    if len(ahead) >= a.min_days * len(SLOTS) and not a.dry:
        return
    used = [e["title"].replace(" #shorts", "") for e in eps]
    seq = max(int(e["id"].split("_")[0]) for e in eps) + 1
    slots = next_slots(max(eps, key=slot_dt), a.batch)
    made, tries = 0, 0
    t0 = time.time()
    while made < a.batch and tries < a.batch * 3:
        if time.time() - t0 > a.budget_min * 60:
            print(f"time budget reached after {made} new episodes, stopping cleanly"); break
        tries += 1
        e = gemini(WRITE.format(used="; ".join(used[-80:]), cta=CTA))
        if not e: continue
        sc = e.get("scenes") or []
        if len(sc) >= 5 and all(x.get("say") and x.get("img") for x in sc[:5]):   # keep 5 story scenes + CTA (CTA text is overwritten anyway)
            sc = sc[:5] + [{"say": CTA, "img": sc[4]["img"]}]; e["scenes"] = sc
        bad = valid(e)
        if bad and bad.endswith(" words") and int(bad.split()[0]) > 75:
            e = shorten(e) or e; bad = valid(e)   # newer Gemini models write long: one tightening pass instead of throwing the topic away
        if bad: print("   skip (format):", bad); continue
        e["scenes"][-1]["say"] = CTA
        if e.get("mood") not in ("energetic", "mystery", "curious"): e["mood"] = "curious"
        fc = gemini(CHECK.format(ep=json.dumps({k: e[k] for k in ("title", "desc", "scenes")}, ensure_ascii=False)), search=True, temp=0)
        if not fc or not fc.get("ok"):
            print("   skip (fact-check):", e["title"], "->", (fc or {}).get("issue", "no answer")); continue
        d, t = slots[made]
        e["id"] = f"{seq:02d}_{e['slug']}"; seq += 1
        e["date"], e["time_ist"] = d, t
        tags = " ".join("#" + re.sub(r"\W", "", x) for x in e.get("tags", [])[:3])
        e["description"] = (f"{e['desc']}\n\nऐसी ही रोज़ की चीज़ों की छुपी वजह जानने के लिए @KabhiSochaOfficial को सब्सक्राइब करें 🔔\n\n"
                            f"#KabhiSocha #facts #hindifacts #didyouknow {tags} #shorts")
        e["title"] = e["title"] + " #shorts"
        if a.dry: print(json.dumps(e, ensure_ascii=False, indent=1))
        else: json.dump(e, open(os.path.join(EP_DIR, e["id"] + ".json"), "w"), ensure_ascii=False, indent=1)
        used.append(e["title"]); made += 1
        print(f"   + {e['id']}  {d} {t}  {e['title']}")
    print(f"added {made} episodes")
    if made == 0: sys.exit(1)


def _gem_models():
    try:
        from kk.gem import models
    except ImportError:
        import sys as _s; _s.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))); from kk.gem import models
    return models()


if __name__ == "__main__":
    main()

