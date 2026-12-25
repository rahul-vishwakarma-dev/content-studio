"""Puts the Vikram and Betaal parts into the Katha Kosh 7 PM slot, one a day, and moves the evening films they replace to the first free slots after the last planned day.
    python tools/betaal_switch.py 2026-12-26 [--parts 10] [--write]      without --write it only prints the plan
Only after Rahul's yes to the films and their texts: once this is on main, daily.yml posts them. An evening film already handed to a posting service is never moved; the start day must then be later."""
import argparse, datetime as dt, glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "channels/katha_kosh/betaal")
a = argparse.ArgumentParser(); a.add_argument("start"); a.add_argument("--parts", type=int, default=10); a.add_argument("--write", action="store_true"); a = a.parse_args()
eps = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(ROOT, "episodes/*.json"))}; done = json.load(open(os.path.join(ROOT, "state/posted.json"), encoding="utf-8"))
posts = json.load(open(os.path.join(D, "posts.json"), encoding="utf-8")); src = {}; tags = {}; hook = {}; cur = None
for l in open(os.path.join(D, "series.txt"), encoding="utf-8"):
    if l.startswith("== "): cur = l[3:].split("|")[0].strip()
    elif l.startswith("src:"): src[cur] = l[4:].strip()
    elif l.startswith("tags:"): tags[cur] = [t.strip() for t in l[5:].split(",")]
    elif l.startswith("n | ") and cur not in hook: hook[cur] = l.split("|")[1].strip()
start = dt.date.fromisoformat(a.start); new, moved = {}, []
for k, p in enumerate(posts[:a.parts]):
    if p["id"] in eps: raise SystemExit(f"{p['id']} is already in the queue")
    day = str(start + dt.timedelta(days=k)); old = [e for e in eps.values() if e.get("date") == day and e.get("slot", "pm") == "pm"]
    for e in old:
        if e["id"] in done: raise SystemExit(f"{day}: {e['id']} is already with the posting services, start later")
    moved += old; last = k + 1 == len(posts)
    new[p["id"]] = {"id": p["id"], "film": True, "title": p["title"], "title_en": p["title_en"], "yt_title": f"{p['yt']} | विक्रम बेताल भाग {k + 1} #shorts", "summary": f"{p['hi']}\n{p['en']}", "tags": tags[p["id"]],
                    "segments": [{"text": hook[p["id"]], "bg": "film", "cast": [], "hook": True}], "cta_title": "", "date": day, "slot": "pm", "moral": p["ask"], "cta_line": "और पहेलियाँ सुननी हैं? फॉलो करो और कमेंट में लिखो 🔔" if last else "अगला भाग कल शाम 7 बजे। फॉलो करो, ताकि छूटे नहीं 🔔",
                    "first_comment": p["ask"], "series": "betaal", "theme": "विक्रम और बेताल", "opt": 1, "source": src[p["id"]]}
taken = {(e["date"], e.get("slot", "pm")) for e in eps.values() if e.get("date")}; day = dt.date.fromisoformat(max(d for d, _ in taken)); slots = ((str(day + dt.timedelta(days=n)), s) for n in range(1, 60) for s in ("am", "pm"))
for e in moved: e["date"], e["slot"] = next(slots)
for e in new.values(): print(e["date"], "7 PM", e["title"])
print("moved:"); [print(e["date"], e["slot"], e["id"]) for e in moved]
if a.write:
    for e in [*new.values(), *moved]: json.dump(e, open(os.path.join(ROOT, "episodes", e["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
