"""Shorts optimiser for upcoming Katha Kosh episodes (rules from tools/claude-youtube/references/shorts-playbook.md):
- completion is the #1 signal -> total voice ~45-58 words (~28-32 s), the twist inside the first ~10 s
- hook in the first 1-3 s: line 1 is a short shocking claim
- comments/shares beat likes -> closing on-screen question that is easy to answer
Gemini tightens the script; a second Gemini call checks that no new claim was added. If anything fails, the original stays.
python tools/optimize_scripts.py [--days 4]"""
import datetime, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import requests
from kk.gem import models

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
TIGHT = """You edit narration for a Hindi mythology YouTube Short / Instagram Reel (spoken Hindi, Devanagari).
Rewrite these {n} lines so the whole thing is 45-58 words, keeping exactly {n} lines in the same order (each line goes with its own scene).
Rules:
- Line 1 = hook, max 14 words: the most shocking, little-known claim of the story, said with energy. No "दोस्तों", no greeting, no filler opener ("क्या आपको पता है?", "बहुत कम लोग जानते हैं", "सुनकर यकीन नहीं होगा"): start with the fact itself.
- The surprising twist/answer must already be clear by line 2 or 3.
- Keep the scripture facts exactly; you may only shorten, merge clauses or reorder words. Do NOT add any new fact, name, number or detail.
- Short spoken sentences, commas for natural pauses, numbers as words.
Original lines:
{lines}
Reply JSON only: {{"lines": ["...", "..."]}}"""
GUARD = """Original Hindi story lines:
{a}
Shortened version:
{b}
Does the shortened version state anything (fact, name, number, cause, event) that is NOT in the original, or change the meaning of the story?
Reply JSON only: {{"ok": true}} if it only removes/condenses, else {{"ok": false, "why": "<short>"}}"""


def ask(prompt):
    key = os.environ["GEMINI_API_KEY"]
    body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
    for m in models():
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}", json=body, timeout=90)
            if r.ok:
                txt = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
                return json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
        except Exception as ex:
            print("   gemini:", str(ex)[:100])
    return None


def slot(e):
    return datetime.datetime.fromisoformat(e["date"]).replace(hour=9 if e.get("slot") == "am" else 19, tzinfo=IST)


def main():
    days = float(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 4
    now = datetime.datetime.now(IST)
    for f in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.json"))):
        e = json.load(open(f))
        if e.get("opt") or not (now < slot(e) <= now + datetime.timedelta(days=days)):
            continue
        segs = [s for s in e["segments"] if s.get("text")]
        orig = [s["text"] for s in segs]
        words = sum(len(t.split()) for t in orig)
        new = None
        cand, nw = [], 0
        if words > 58:
          for attempt in range(4):
            extra = "" if not cand else f"\nYour last version had {nw} words. Too long: cut harder, max {max(5, 52 // len(orig) + 2)} words per line."
            d = ask(TIGHT.format(n=len(orig), lines="\n".join(f"{i+1}. {t}" for i, t in enumerate(orig))) + extra)
            cand = (d or {}).get("lines") or []
            nw = sum(len(t.split()) for t in cand)
            if not (len(cand) == len(orig) and 38 <= nw <= 66 and all(c.strip() for c in cand)):
                continue
            g = ask(GUARD.format(a="\n".join(orig), b="\n".join(cand)))
            if g and g.get("ok"):
                new = cand; break
            print(f"   {e['id']}: rejected by fact guard ({(g or {}).get('why', 'no check')})")
          else:
            print(f"   {e['id']}: no usable rewrite ({len(cand)} lines, {nw} words), will retry next run")
        if new:
            for s, t in zip(segs, new):
                s["text_orig"] = s["text"]; s["text"] = t.strip()
            for s in segs:
                s.pop("cast", None)
            e.pop("hero", None)
        e["cta_line"] = "ये कथा उस दोस्त को भेजें जिसे ये नहीं पता 🙏"
        if new or words <= 58:
            e["opt"] = 1
        json.dump(e, open(f, "w"), ensure_ascii=False, indent=1)
        print(f"   {e['id']}: {words} -> {sum(len(s['text'].split()) for s in segs)} words")


if __name__ == "__main__":
    main()
