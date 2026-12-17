"""Keeps the Kabhi Socha queue full, so two Shorts go out every day without anyone touching it.

  python kabhi-socha/auto_topics.py --min-days 5 --batch 10

If fewer than --min-days of future slots are queued, Gemini writes new episodes in the same shape as
make_episodes.py (Cloudflare Workers AI if Gemini is out of quota). Every episode then goes through a separate fact-check:
Gemini + Google Search while that quota lasts, otherwise an evidence check against Wikipedia (kk/factcheck.py).
Anything not confirmed is thrown away (better to post fewer than to post a wrong fact).
"""
import argparse, datetime, glob, json, os, re, sys, time
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kk.factcheck import llm_json, fact_check, evidence, quotes_ok, llm_available

HERE = os.path.dirname(os.path.abspath(__file__))
EP_DIR = os.path.join(HERE, "episodes")
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
CTA = "फॉलो करो, कभी सोचा!"
SLOTS = tuple(os.environ.get("KS_SLOTS", "13:00").split(","))   # Buffer lets this YouTube channel post once a day (was 2 until mid-Dec 2026)
COLORS = {"coral", "green", "blue", "yellow"}

WRITE = """You write viral Hindi YouTube Shorts for the channel "Kabhi Socha?" (Indian audience, 18-35, Hindi in Devanagari).
Topic = an everyday thing Indians see daily but never questioned (kitchen, trains, UPI/money, roads, phones, festivals, body, weather, shops).
Psychology that must be in it:
- Line 1 (hook, 1-2 s): a shocking, relatable question or contradiction. It must create a curiosity gap. No greeting, no "दोस्तों".
- Line 2: deepen the mystery or bust a common belief ("ज़्यादातर लोग सोचते हैं... पर"), without adding a new fact.
- Lines 3-4: the real answer, simple words, one concrete number or name the viewer can repeat to friends.
- Line 5: one bonus surprise FROM THE EVIDENCE that makes people comment or share ("और असली कमाल ये है...").
Natural, grammatically correct spoken Hindi, the way a popular Indian YouTuber talks (e.g. "क्या आपने कभी सोचा है", not "क्या आप कभी सोचे हैं").
Name the thing clearly (e.g. "मैनहोल का ढक्कन", not just "गोल कवर").
Total spoken words in lines 1-5: 45-65 (the Short must be 25-30 s). HARD LIMIT: never more than 65 words, count them. Short punchy sentences, spoken Hindi, numbers written as words.
Every fact must be true. No myths, no health advice, no politics, no religion, no brands making claims.
Topic: {topic}
Use ONLY facts written in the Wikipedia EVIDENCE below (it is fact-checked against it). Copy numbers and names exactly
from it; if the evidence doesn't say something, leave it out.
EVIDENCE:
{ev}

Reply JSON only:
{{"slug": "lowercase_ascii_two_words",
 "mood": "energetic (tech, vehicles, how-it-works) | mystery (planes, secrets, what-if, danger) | curious (home, food, body, everyday)", "title": "<Hindi question title, max 60 chars, 1 emoji at end>",
 "cover": "<Hindi 2-4 word teaser shown big on the thumbnail, ends with ?>",
 "tags": ["3 English lowercase tags"],
 "desc": "<2 Hindi sentences: the answer in plain words>",
 "proof": [{{"claim_en": "<each factual claim used anywhere above, in English>", "quote": "<the sentence from EVIDENCE that states it, copied exactly>"}}],
 "scenes": [
  {{"say": "<line 1>", "img": "<English photo prompt, realistic Indian setting, the exact subject clearly visible>"}},
  {{"say": "<line 2>", "img": "...", "badge": "<Hindi 2-5 words>", "color": "blue|coral|green|yellow"}},
  {{"say": "<line 3>", "img": "...", "title": "<Hindi 1-3 words: the name of the answer>", "sub": "<SAME IN ENGLISH CAPS>"}},
  {{"say": "<line 4>", "img": "...", "badge": "<Hindi 2-5 words with the key number>", "color": "coral"}},
  {{"say": "<line 5>", "img": "...", "chips": ["<Hindi 1-3 words>", "<...>", "<...>"]}},
  {{"say": "{cta}", "img": "<soft blurred bokeh background that fits the topic, empty center>"}}]}}"""

IDEA = """Suggest ONE topic for "Kabhi Socha?", a Hindi YouTube Shorts channel for Indians (18-35): an everyday thing people in
India see daily but never questioned (kitchen, trains, UPI/money, roads, phones, festivals, body, weather, shops). It needs a
surprising, true answer that English Wikipedia explains clearly. No health advice, politics, religion or brand claims.
What our viewers watch most (channel data, Dec 2026): things in ordinary Indian daily life at home, on trains/roads, with
phones and money (e.g. "why the phone network drops in a lift" 928 views, "why stones under railway tracks" 546, "why water
bottles have an expiry date" 488). Topics about planes, pens and keyboards got only 40-140 views. Prefer daily-life India.
Do NOT repeat or closely resemble any of these existing topics, and pick a DIFFERENT everyday object than these (e.g. no more
ceiling fans, gas cylinders or steel utensils if they are listed): {used}
Reply JSON only: {{"topic": "<the question in English>", "answer_en": "<the answer in 2-3 English sentences, with the key fact>",
 "sources": ["2-3 exact English Wikipedia article titles that explain it, e.g. Ethanethiol"]}}"""

CHECK = """Fact-check this Hindi YouTube Short for an Indian audience. Use Google Search. Check every factual claim in "say",
"badge", "title", "chips" and "desc" (numbers, names, causes). Be strict: a claim that is a popular myth, exaggerated,
or only true in some cases is NOT ok.
{ep}
Reply with JSON only, no other text: {{"ok": true}} if everything is correct, otherwise {{"ok": false, "issue": "<short reason>"}}"""


SHORTEN = """Shorten the spoken Hindi lines ("say") of scenes 1-5 in this YouTube Short so their TOTAL is 50-62 words.
Keep every fact exactly as it is (no new facts, numbers or names), keep the hook question in line 1, spoken Hindi, numbers as words.
Return the SAME JSON with only the "say" values of scenes 1-5 changed. JSON only.
{ep}"""


def shorten(e):
    x = llm_json(SHORTEN.format(ep=json.dumps(e, ensure_ascii=False)), temp=0.3)
    if x and len(x.get("scenes") or []) == len(e["scenes"]):
        x["proof"] = e.get("proof")
        print("   tightened:", sum(len(s["say"].split()) for s in e["scenes"][:5]), "->", sum(len(s.get("say", "").split()) for s in x["scenes"][:5]), "words")
        return x
    return None


RULES = """It is a Hindi "Kabhi Socha?" Short about an everyday thing in India. Check every factual claim in "say", "badge",
"title", "chips" and "desc" (numbers, names, causes)."""


def valid(e):
    sc = e.get("scenes") or []
    if len(sc) != 6 or not all(s.get("say") and s.get("img") for s in sc): return "need 6 scenes with say+img"
    words = sum(len(s["say"].split()) for s in sc[:5])
    if not 38 <= words <= 75: return f"{words} words"
    e["slug"] = re.sub(r"[^a-z0-9]+", "_", str(e.get("slug", "")).lower()).strip("_")[:30]
    if not re.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)*", e["slug"]): return "bad slug"
    for s in sc:
        if "color" in s and s["color"] not in COLORS: s["color"] = "coral"
        if re.search(r"[a-zA-Z]{4,}", s["say"]): return "English in voice line"
    if not all(e.get(k) for k in ("title", "cover", "desc")): return "missing title/cover/desc"
    return ""


STOP = set("के की का को में से है हैं क्यों क्या ये यह वो होता होती होते और पर एक भी नहीं कैसे बनती बनता लगती लगता जाता जाती करता करते".split())


def key_words(title):
    """Content words of a Hindi title, for spotting the same topic asked in other words."""
    return {w for w in re.findall(r"[\u0900-\u097F]+|[A-Za-z0-9]+", title.replace("#shorts", "")) if w not in STOP and len(w) > 1}


def near_duplicate(title, used):
    """Same topic again (e.g. "पेन के ढक्कन में छेद" vs "बालपॉइंट पेन के कैप में छेद"): 2+ shared content words."""
    k = key_words(title)
    return next((u for u in used if len(k & key_words(u)) >= 2), None)


def slug_key(slug):
    """English subject of a slug: 'ceiling_fans' -> {'ceiling', 'fan'}."""
    return {w[:-1] if w.endswith("s") and len(w) > 3 else w for w in str(slug).lower().split("_") if len(w) > 2}


def same_subject(slug, slugs):
    """'38_ceiling_fans' and '39_ceiling_fans' are the same subject; so is 'gas_stove' vs 'gas_stoves'."""
    k = slug_key(slug)
    return next((x for x in slugs if k and (k <= slug_key(x) or slug_key(x) <= k)), None)


HINDI = """You are a strict Hindi copy editor for a YouTube channel. Check this Short's Hindi (title, cover, desc and every "say" line).
Reject if any word is misspelled or garbled (e.g. "ब्राशन" for "बर्तन", "डेखे" for "देखे"), if a sentence is ungrammatical or unnatural
for a native Hindi speaker, or if the title is vague (e.g. just "क्या आपने कभी सोचा है?") and doesn't name the thing.
{ep}
Reply JSON only: {{"ok": true}} or {{"ok": false, "issue": "<short>"}}"""


def hindi_ok(e):
    x = llm_json(HINDI.format(ep=json.dumps({k: e[k] for k in ("title", "cover", "desc")} | {"say": [s["say"] for s in e["scenes"][:5]]},
                                            ensure_ascii=False)), temp=0)
    if x is None: return "Hindi check unavailable"
    return "" if x.get("ok") is True else (x.get("issue") or "Hindi not ok")


def requeue_missed(hours=6):
    """Unposted Shorts whose slot passed more than `hours` ago move to the end of the queue, so a missed day
    doesn't push every later Short late (Buffer only takes 1 YouTube post a day for this channel)."""
    st_path = os.path.join(HERE, "state.json")
    st = json.load(open(st_path)) if os.path.exists(st_path) else {}
    now = datetime.datetime.now(IST)
    eps = episodes()
    missed = sorted((e for e in eps if e["id"] not in st and slot_dt(e) + datetime.timedelta(hours=hours) < now), key=slot_dt)
    if not missed: return
    rest = [e for e in eps if e not in missed]
    last = max(rest, key=slot_dt) if rest else {"date": now.date().isoformat(), "time_ist": SLOTS[-1]}
    for e, (d, t) in zip(missed, next_slots(last, len(missed))):
        print(f"   requeue missed {e['id']}: {e['date']} {e['time_ist']} -> {d} {t}")
        e["date"], e["time_ist"] = d, t
        json.dump(e, open(os.path.join(EP_DIR, e["id"] + ".json"), "w"), ensure_ascii=False, indent=1)


def episodes():
    return [json.load(open(f)) for f in sorted(glob.glob(os.path.join(EP_DIR, "*.json")))]


def slot_dt(e):
    h, m = map(int, e["time_ist"].split(":"))
    return datetime.datetime.fromisoformat(e["date"]).replace(hour=h, minute=m, tzinfo=IST)


def next_slots(last, n):
    d, t = datetime.date.fromisoformat(last["date"]), last["time_ist"]
    today = datetime.datetime.now(IST).date()
    if d < today: d, t = today - datetime.timedelta(days=1), SLOTS[-1]
    out, now = [], datetime.datetime.now(IST)
    while len(out) < n:
        i = SLOTS.index(t) if t in SLOTS else len(SLOTS) - 1   # a time no longer in SLOTS counts as the day's last slot
        if i + 1 < len(SLOTS): t = SLOTS[i + 1]
        else: d, t = d + datetime.timedelta(days=1), SLOTS[0]
        h, m = map(int, t.split(":"))
        if datetime.datetime.combine(d, datetime.time(h, m), IST) > now:   # never fill a slot that has already gone by
            out.append((d.isoformat(), t))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-days", type=float, default=5)
    ap.add_argument("--batch", type=int, default=10)
    ap.add_argument("--dry", action="store_true", help="write + fact-check but only print, don't save")
    ap.add_argument("--budget-min", type=float, default=13, help="stop starting new topics after this many minutes (job limit is 20)")
    a = ap.parse_args()
    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("CF_API_TOKEN")):
        print("no GEMINI_API_KEY / CF_API_TOKEN, skipping refill"); return
    requeue_missed()
    eps = episodes()
    now = datetime.datetime.now(IST)
    ahead = [e for e in eps if slot_dt(e) > now]
    print(f"queue: {len(ahead)} upcoming Shorts")
    if len(ahead) >= a.min_days * len(SLOTS) and not a.dry:
        return
    import kk.factcheck as F
    F.CF_MAX_CALLS = min(F.CF_MAX_CALLS, 10 if len(ahead) < 4 else 5)   # queue not urgent: spend less of the shared free allowance
    used = [e["title"].replace(" #shorts", "") for e in eps] + [e["topic_en"] for e in eps if e.get("topic_en")]
    slugs = [e["id"].split("_", 1)[1] for e in eps[-60:]]   # recent subjects (same subject again = skip)
    seq = max(int(e["id"].split("_")[0]) for e in eps) + 1
    slots = next_slots(max(eps, key=slot_dt), a.batch)
    made, tries = 0, 0
    t0 = time.time()
    while made < a.batch and tries < a.batch * 3:
        if time.time() - t0 > a.budget_min * 60:
            print(f"time budget reached after {made} new episodes, stopping cleanly"); break
        if not llm_available():
            print("no AI quota left this run (Gemini + Cloudflare), stopping"); break
        tries += 1
        idea = llm_json(IDEA.format(used="; ".join(used[-80:])))
        if not idea or not idea.get("topic"): continue
        used.append(idea["topic"])   # never offer the same idea twice in a run
        ev = evidence((idea.get("sources") or [])[:3], idea.get("answer_en", "") + " " + idea["topic"])
        if len(ev) < 400:
            print("   skip (no Wikipedia evidence):", idea["topic"]); continue
        e = llm_json(WRITE.format(topic=idea["topic"], ev=ev, cta=CTA))
        if not e: continue
        sc = e.get("scenes") or []
        if len(sc) >= 5 and all(x.get("say") and x.get("img") for x in sc[:5]):   # keep 5 story scenes + CTA (CTA text is overwritten anyway)
            sc = sc[:5] + [{"say": CTA, "img": sc[4]["img"]}]; e["scenes"] = sc
        bad = valid(e)
        if bad and bad.endswith(" words") and int(bad.split()[0]) > 75:
            e = shorten(e) or e; bad = valid(e)   # newer Gemini models write long: one tightening pass instead of throwing the topic away
        if bad: print("   skip (format):", bad); continue
        dup = near_duplicate(e["title"], used) or same_subject(e["slug"], slugs)
        if dup: print("   skip (same topic as):", e["title"], "~", dup); used.append(e["title"]); continue
        core = re.sub(r"[^\u0900-\u097F ]", "", e["title"]).strip()
        if len(core) < 12 or "कभी सोचा" in core: print("   skip (vague title):", e["title"]); continue
        bad = hindi_ok(e)
        if bad: print("   skip (Hindi):", e["title"], "->", bad); used.append(e["title"]); continue
        e["scenes"][-1]["say"] = CTA
        if e.get("mood") not in ("energetic", "mystery", "curious"): e["mood"] = "curious"
        bad = quotes_ok(e.get("proof"), ev)
        if bad: print("   skip (proof):", e["title"], "->", bad); used.append(e["title"]); continue
        ep_json = json.dumps({"title": e["title"], "desc": e["desc"], "proof": e["proof"],
                              "scenes": [{k: v for k, v in x.items() if k != "img"} for x in e["scenes"]]}, ensure_ascii=False)
        fc = fact_check(ep_json, search_prompt=CHECK.format(ep=ep_json), rules=RULES,
                        queries=[], ev=ev)
        if not fc.get("ok"):
            print(f"   skip (fact-check via {fc['via']}):", e["title"], "->", fc.get("issue", "no answer"))
            used.append(e["title"]); continue   # don't let the writer offer the same topic again
        print(f"   fact-check ok via {fc['via']}")
        e.pop("proof", None)
        e["checked_via"] = fc["via"]
        e["topic_en"] = idea["topic"]
        d, t = slots[made]
        e["id"] = f"{seq:02d}_{e['slug']}"; seq += 1
        e["date"], e["time_ist"] = d, t
        tags = " ".join("#" + re.sub(r"\W", "", x) for x in e.get("tags", [])[:3])
        e["description"] = (f"{e['desc']}\n\nऐसी ही रोज़ की चीज़ों की छुपी वजह जानने के लिए @KabhiSochaOfficial को सब्सक्राइब करें 🔔\n\n"
                            f"#KabhiSocha #facts #hindifacts #didyouknow {tags} #shorts")
        e["title"] = e["title"] + " #shorts"
        if a.dry: print(json.dumps(e, ensure_ascii=False, indent=1))
        else: json.dump(e, open(os.path.join(EP_DIR, e["id"] + ".json"), "w"), ensure_ascii=False, indent=1)
        used.append(e["title"]); slugs.append(e["slug"]); made += 1
        print(f"   + {e['id']}  {d} {t}  {e['title']}")
    print(f"added {made} episodes")
    left = len(ahead) + made
    if made == 0 and left < 2:   # red only when Shorts will really stop; otherwise just a warning
        print(f"::error::Kabhi Socha queue has {left} Shorts left and no new topic passed writing + fact-check"); sys.exit(1)
    if made < a.batch and not a.dry:
        print(f"::warning::Kabhi Socha refill added {made}/{a.batch} topics; queue now {left} Shorts")


if __name__ == "__main__":
    main()

