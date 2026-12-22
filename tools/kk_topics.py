"""Keeps the Katha Kosh queue full (2 reels/day) with new, fact-checked "untold story" episodes.
python tools/kk_topics.py [--min-days 4] [--batch 6]
Format follows what performed best (insights Nov 2026): one shocking little-known fact as the hook, ~45-58 spoken words,
twist by line 2-3, closing comment question. A separate fact-check (Gemini + Google Search while that quota lasts,
else an evidence check against Wikipedia, see kk/factcheck.py) confirms every claim; anything not confirmed is dropped."""
import datetime, glob, json, os, re, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import requests
from kk.factcheck import llm_json, fact_check, llm_available

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
BGS = ["palace", "forest", "divine", "night", "sky", "mountain", "river", "sea", "dawn", "battle", "fire"]
JAY = ["जय श्री राम", "जय श्री कृष्ण", "हर हर महादेव", "जय बजरंगबली", "जय गणेश", "जय माता दी", "ॐ नमः शिवाय", "जय श्री हरि"]

# Recurring series (one complete story per reel, the theme is the series). Picked from what reached 1,100-1,650 views on
# Instagram in Nov 2026: hidden family ties, a curse/one word that changed everything, gods who paid for karma, real names.
THEMES = [
    ("छुपे रिश्ते", "Hidden family: a little-known son, daughter, sister, wife or earlier birth of a famous figure "
                    "(top reels: 'Shiva had a daughter' 1,646 views, 'Hanuman had a son' 1,235, 'Ram had an elder sister')"),
    ("एक श्राप", "One curse, boon or single word that changed everything "
                 "(top reels: 'One wrong word' Kumbhkaran 1,203, 'One curse separated Ram and Sita' 1,152)"),
    ("भगवान ने भी चुकाया", "Even a god or great hero had to pay for karma, lost, or was humbled "
                         "(top reels: 'Even God paid for karma' 1,307, 'The god of wealth couldn't feed a child' 1,180)"),
    ("असली पहचान", "Who someone really was / how they got their name / a famous figure in an unexpected role "
                   "(top reels: 'Shiva gave Ravan that name' 1,436, 'Arjun lived a year as a woman' 1,259, 'Hanuman wrote his own Ramayan' 1,298)"),
]


def theme_for(d):
    return THEMES[d.toordinal() % len(THEMES)]


WRITE = """You write one Hindi Instagram Reel / YouTube Short for "Katha Kosh": little-known stories from Ramayana, Mahabharata,
Puranas. Audience: Indian Hindus 18-40, scrolling fast. Series for this reel: "{theme}" - {theme_hint}.
Channel data (Instagram, Nov-Dec 2026): rare stories most people have never heard got 700-1,650 views; anything the
average viewer already knows got 100-250 and 5-7 s average watch time (Eklavya, Lakshman Rekha, Ram Setu, fish eye, Kaliya,
Govardhan, Prahlad, Dhruv, Sanjeevani, Bhishma's vow, Matsya avatar, Markandeya, Ganesha and the moon, Trishanku, Bhim and the
old monkey). So pick a story the average viewer has NOT heard, or a little-known twist about a famous figure.
One complete story per reel: no "part 1/2", no cliffhanger that needs another reel.
Rules:
- 5 spoken lines in Devanagari Hindi, total 45-58 words. Line 1 (hook) max 12 words: a famous NAME + the shocking fact,
  said as a plain statement (pattern: "<famous name> की एक बेटी भी थीं।", "<famous name> को उनके अपने बेटे ने मारा था।").
  No question as line 1. The twist/explanation lands in line 2-3; line 5 is the payoff that makes people want to share it.
  Respectful tone. No greetings, no "दोस्तों", no filler opener ("क्या आपको पता है?", "बहुत कम लोग जानते हैं", "सुनकर यकीन नहीं होगा").
- Only facts found in the scriptures or widely known traditional retellings, and told in the English Wikipedia articles you list
  in "sources" (they are checked against them). No invented details, numbers or names.
- "known": honestly, how many of 10 ordinary Hindi-speaking viewers already know this exact story (0-10). Aim for 0-2.
- Do NOT repeat any of these existing stories: {used}
Reply JSON only:
{{"title": "<Hindi 2-4 words>", "title_en": "<English 2-4 words>", "subtitle": "<Hindi 2-4 words>",
 "hook_en": "<ENGLISH CAPS HOOK, 4-8 words, a famous name + the shocking fact, wrap 2 key words in *stars*>",
 "yt_en": "<English Title Case hook, 3-7 words, a famous name + the shocking fact, e.g. 'Shiva Had A Daughter'>", "known": <0-10>,
 "summary_en": "<one English sentence>", "sources": ["2-3 exact English Wikipedia article titles that tell this story"], "claims_en": "<every claim of the reel in short plain English>", "tags": ["#a", "#b", "#c", "#d", "#e"], "jay": "<one of: {jay}>",
 "lines": [{{"text": "<Hindi>", "en": "<short English, 2 key words in *stars*>", "bg": "<one of: {bgs}>"}}, ...5 items]}}"""

CHECK = """Fact-check this Hindi mythology reel strictly using Google Search. Every claim must appear in the Ramayana, Mahabharata,
a Purana or a widely known traditional retelling. Flag anything invented, distorted or contradicted.
{ep}
Reply JSON only, no other text: {{"ok": true}} or {{"ok": false, "issue": "<short>"}}"""


RULES = """It is a Hindi mythology reel. Every claim must match the Ramayana, Mahabharata, a Purana or a widely known
traditional retelling as described in the evidence. Flag anything invented, distorted or contradicted."""


def slot_dt(e):
    return datetime.datetime.fromisoformat(e["date"]).replace(hour=9 if e.get("slot") == "am" else 19, tzinfo=IST)


def main():
    # Off since 22 Dec 2026: this writes stories for the old 2D puppet look, which Rahul retired. New films come from
    # channels/katha_kosh/type4_plan. It also used up the free AI quota Kabhi Socha needs. KK_OLD_LOOK_REFILL=1 turns it on.
    if os.environ.get("KK_OLD_LOOK_REFILL") != "1":
        print("old-look story refill is off (new-look films come from the type4 plan)"); return
    min_days = float(sys.argv[sys.argv.index("--min-days") + 1]) if "--min-days" in sys.argv else 4
    batch = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 6
    eps = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.json")))]
    parked = sorted(glob.glob(os.path.join(ROOT, "episodes", "parked", "*.json")))
    now = datetime.datetime.now(IST)
    ahead = [e for e in eps if slot_dt(e) > now]
    print(f"queue: {len(ahead)} upcoming reels")
    if len(ahead) >= min_days * 2:
        return
    try:
        if os.environ.get("GEMINI_API_KEY") or os.environ.get("CF_API_TOKEN"):
            refill(eps, batch, parked)
        else:
            print("no GEMINI_API_KEY / CF_API_TOKEN")
    finally:
        unpark_if_needed(parked)


def unpark_if_needed(parked, hours=36):
    """Never let a slot go empty: if the AI refill could not write enough new stories, bring back parked
    (older, well-known-story) episodes for the next slots. Better a famous story than no post.
    Off since 22 Dec 2026: those stories are being remade in the storybook look, and a slot waits rather than post
    without the Viraj voice (Rahul). KK_UNPARK=1 turns it on again."""
    if os.environ.get("KK_UNPARK") != "1":
        return
    eps = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.json")))]
    now = datetime.datetime.now(IST)
    soon = [e for e in eps if now < slot_dt(e) <= now + datetime.timedelta(hours=hours)]
    need = max(0, int(hours // 12) - len(soon))
    left = [p for p in parked if os.path.exists(p)]
    if not need or not left:
        return
    last = max(eps, key=slot_dt)
    d, sl = datetime.date.fromisoformat(last["date"]), last.get("slot", "pm")
    if slot_dt(last) < now:   # queue ran dry: restart from the next slot that is still ahead
        d, sl = now.date() - datetime.timedelta(days=1), "pm"
    for p in left:
        if need <= 0: break
        while True:
            sl, d = ("pm", d) if sl == "am" else ("am", d + datetime.timedelta(days=1))
            if slot_dt({"date": d.isoformat(), "slot": sl}) > now + datetime.timedelta(hours=1): break
        ep = json.load(open(p)); ep["date"], ep["slot"] = d.isoformat(), sl
        ep["famous"] = True   # well-known story: YouTube/Telegram only, kept off Instagram (see run.py slot_ok)
        json.dump(ep, open(os.path.join(ROOT, "episodes", os.path.basename(p)), "w"), ensure_ascii=False, indent=1)
        os.remove(p); need -= 1
        print(f"   unparked {ep['id']} for {d} {sl} (AI refill was short)")


def refill(eps, batch, parked):
    now = datetime.datetime.now(IST)
    last = max(eps, key=slot_dt)
    d, sl = datetime.date.fromisoformat(last["date"]), last.get("slot", "pm")
    seq = max(int(e["id"].split("_")[0]) for e in eps) + 1
    used = [f"{e['title']} ({e.get('title_en', '')})" for e in eps + [json.load(open(p)) for p in parked]]
    made = tries = 0
    t0 = time.time()
    while made < batch and tries < batch * 3:
        if time.time() - t0 > 8 * 60:   # the optimiser job has 15 min and still has to tighten scripts after this
            print(f"time budget reached after {made} new stories, stopping cleanly"); break
        if not llm_available():
            print("no AI quota left this run, stopping"); break
        tries += 1
        nsl, nd = ("pm", d) if sl == "am" else ("am", d + datetime.timedelta(days=1))
        theme, hint = theme_for(nd)
        x = llm_json(WRITE.format(used="; ".join(used[-120:]), jay=", ".join(JAY), bgs=", ".join(BGS), theme=theme, theme_hint=hint))
        lines = (x or {}).get("lines") or []
        words = sum(len(l.get("text", "").split()) for l in lines)
        if len(lines) != 5 or not 40 <= words <= 62 or not x.get("title"):
            print("   skip (format)", len(lines), words); continue
        try:
            known = float(x.get("known", 0))
        except (TypeError, ValueError):
            known = 0
        if known > 3 or len(lines[0].get("text", "").split()) > 13 or lines[0].get("text", "").strip().endswith("?"):
            print(f"   skip (hook: known={known}, line 1 too long or a question):", x.get("title"))
            used.append(f"{x['title']} ({x.get('title_en', '')})"); continue
        ep_json = json.dumps({"title": x["title"], "lines": [l["text"] for l in lines]}, ensure_ascii=False)
        fc = fact_check(ep_json, search_prompt=CHECK.format(ep=ep_json), rules=RULES,
                        queries=(x.get("sources") or [])[:3] or [x.get("title_en", "")], claims_en=str(x.get("claims_en", "")))
        if not fc.get("ok"):
            print(f"   skip (fact-check via {fc['via']}):", x["title"], fc.get("issue", "no answer"))
            used.append(f"{x['title']} ({x.get('title_en', '')})"); continue
        sl, d = ("pm", d) if sl == "am" else ("am", d + datetime.timedelta(days=1))
        while slot_dt({"date": d.isoformat(), "slot": sl}) < now + datetime.timedelta(hours=1):   # queue ran dry: skip slots already gone
            sl, d = ("pm", d) if sl == "am" else ("am", d + datetime.timedelta(days=1))
        slug = re.sub(r"[^a-z0-9]+", "_", x.get("title_en", "katha").lower()).strip("_")[:24] or "katha"
        segs = [{"text": l["text"].strip(), "en": l.get("en", ""), "bg": l.get("bg") if l.get("bg") in BGS else "divine"} for l in lines]
        segs[0]["hook"] = True
        segs.append({"text": "", "bg": "cta"})
        ep = {"id": f"{seq}_{slug}", "title": x["title"], "title_en": x.get("title_en", ""), "subtitle": x.get("subtitle", ""),
              "hook_en": x.get("hook_en", ""), "yt_title": f"{x.get('yt_en', x.get('title_en', ''))} 😲 | {x['title']} #shorts",
              "summary": f"{x.get('summary_en', '')}\n{lines[0]['text']}", "moral": "क्या आप ये कथा पहले जानते थे? 🤔 Did you know this one?",
              "palette": ["dawn", "night", "dusk"][seq % 3], "tags": (x.get("tags") or [])[:5] or ["#hindumythology"], "segments": segs,
              "cta_title": x.get("jay") if x.get("jay") in JAY else "जय श्री हरि",
              "cta_line": "ये कथा उस दोस्त को भेजें जिसे ये नहीं पता 🙏",
              "first_comment": "क्या आपने ये कथा पहले सुनी थी? 👇 Did you know this story?",
              "series": "untold", "theme": theme, "date": d.isoformat(), "slot": sl, "opt": 1, "auto": True}
        json.dump(ep, open(os.path.join(ROOT, "episodes", ep["id"] + ".json"), "w"), ensure_ascii=False, indent=1)
        used.append(f"{ep['title']} ({ep['title_en']})"); seq += 1; made += 1
        print(f"   + {ep['id']} {d} {sl} {ep['title']} ({words} words)")
    print("added", made)


if __name__ == "__main__":
    main()
