"""Decide who is on screen and what they do, for every line of a Katha Kosh episode.
Gemini picks from a fixed cast + action list (so deities are always drawn from our own fixed designs);
a keyword fallback keeps it working when Gemini is unavailable. Result is cached in the episode JSON ("cast")."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

CAST = ["krishna", "kanha", "ram", "lakshman", "bharat", "sita", "hanuman", "ravana", "kumbhakarna", "shiva", "parvati", "vishnu",
        "lakshmi", "brahma", "narad", "rishi", "vyas", "arjun", "karna", "bhishma", "yudhishthir", "bhima", "draupadi", "gandhari",
        "kunti", "yashoda", "urvashi", "devi", "woman", "king", "indra", "yama", "shani", "kuber", "chandra", "kartikeya", "sugriv",
        "jambavan", "prahlad", "dhruv", "child", "asura", "hunter", "villager", "ekalavya", "dronacharya", "ganesha", "jatayu",
        "garuda", "kaliya", "shesh"]
ACTIONS = ["idle", "talk", "bless", "namaste", "point", "walk_in", "raise_weapon", "fight", "sad", "angry", "shoot", "flute", "lift",
           "kneel", "write", "break_tusk", "fly", "dance", "think", "listen", "fall", "carry", "meditate"]
ITEMS = ["bow", "arrow", "flute", "mace", "trident", "chakra", "lotus", "sword", "damaru", "kamandal", "mountain", "lamp", "scroll", "mala"]
BGS = ["palace", "forest", "divine", "night", "sky", "mountain", "river", "sea", "dawn", "battle", "fire"]

KEYS = [  # (hindi/english keyword, cast id)
    ("कान्हा", "kanha"), ("बाल कृष्ण", "kanha"), ("कृष्ण", "krishna"), ("श्री राम", "ram"), ("राम", "ram"), ("लक्ष्मण", "lakshman"),
    ("भरत", "bharat"), ("सीता", "sita"), ("हनुमान", "hanuman"), ("बजरंग", "hanuman"), ("रावण", "ravana"), ("दशग्रीव", "ravana"),
    ("कुंभकर्ण", "kumbhakarna"), ("शिव", "shiva"), ("महादेव", "shiva"), ("पार्वती", "parvati"), ("विष्णु", "vishnu"),
    ("लक्ष्मी", "lakshmi"), ("ब्रह्मा", "brahma"), ("नारद", "narad"), ("व्यास", "vyas"), ("ऋषि", "rishi"), ("मुनि", "rishi"),
    ("अर्जुन", "arjun"), ("बृहन्नला", "arjun"), ("कर्ण", "karna"), ("भीष्म", "bhishma"), ("युधिष्ठिर", "yudhishthir"), ("भीम", "bhima"),
    ("द्रौपदी", "draupadi"), ("गांधारी", "gandhari"), ("कुंती", "kunti"), ("यशोदा", "yashoda"), ("उर्वशी", "urvashi"),
    ("इंद्र", "indra"), ("यम", "yama"), ("शनि", "shani"), ("कुबेर", "kuber"), ("चंद्र", "chandra"), ("कार्तिकेय", "kartikeya"),
    ("सुग्रीव", "sugriv"), ("जाम्बवान", "jambavan"), ("प्रह्लाद", "prahlad"), ("ध्रुव", "dhruv"), ("गणेश", "ganesha"),
    ("जटायु", "jatayu"), ("संपाती", "jatayu"), ("गरुड़", "garuda"), ("कालिया", "kaliya"), ("शेषनाग", "shesh"), ("एकलव्य", "ekalavya"),
    ("द्रोण", "dronacharya"), ("शिकारी", "hunter"), ("जरा", "hunter"), ("असुर", "asura"), ("राक्षस", "asura"), ("भस्मासुर", "asura"),
    ("देवी", "devi"), ("माता", "devi"), ("राजा", "king"), ("उर्मिला", "woman"), ("मंथरा", "woman"), ("कैकेयी", "woman"),
    ("सावित्री", "woman"), ("शबरी", "woman"), ("अंबा", "woman"), ("नचिकेता", "child"), ("मार्कण्डेय", "child"), ("बर्बरीक", "karna"),
]
VERBS = [("उठा", "lift"), ("बाण", "shoot"), ("तीर", "shoot"), ("युद्ध", "fight"), ("लड़", "fight"), ("श्राप", "angry"), ("क्रोध", "angry"),
         ("वरदान", "bless"), ("आशीर्वाद", "bless"), ("प्रणाम", "namaste"), ("तपस्या", "meditate"), ("ध्यान", "meditate"), ("रो", "sad"),
         ("दुख", "sad"), ("उड़", "fly"), ("नृत्य", "dance"), ("नाच", "dance"), ("बांसुरी", "flute"), ("लिख", "write"), ("कहा", "talk"),
         ("बोले", "talk"), ("गिर", "fall"), ("सोच", "think")]


def heuristic(ep):
    names_all = []
    for s in ep["segments"]:
        for k, c in KEYS:
            if k in s.get("text", "") and c not in names_all:
                names_all.append(c)
    hero = names_all[0] if names_all else "rishi"
    out = []
    for s in ep["segments"]:
        t = s.get("text", "")
        who = []
        for k, c in KEYS:
            if k in t and c not in who:
                who.append(c)
        who = who[:2] or [hero]
        act = next((a for k, a in VERBS if k in t), "talk")
        cast = [{"who": who[0], "action": act}]
        if len(who) > 1:
            cast.append({"who": who[1], "action": "listen"})
        out.append({"bg": s.get("bg") if s.get("bg") in BGS else "divine", "cast": cast})
    return hero, out


ASK = """You stage a Hindi mythology YouTube Short as a flat 2D puppet animation.
For EACH line below choose the background, who is on screen (1-3 characters, the ones the line is about) and what each does.
Use ONLY these ids.
cast: {cast}
actions: {actions}
items (optional, only if the story needs it): {items}
backgrounds: {bgs}
Rules: Line 1 is the hook: show the most dramatic moment of the story. Be faithful to the scripture (correct character for each line,
Kanha = child Krishna, Ravana before Shiva is humble when he sings, Hanuman flies to Lanka, etc). If a person has no id, use the
closest generic one (woman, king, rishi, child, asura, hunter, villager, devi). Keep the same character on the same side across lines
(pos: left|center|right). Also pick "hero" = the main deity/character for the cover and the closing blessing, and "heroItem".
Episode title: {title}
Lines:
{lines}
Reply JSON only: {{"hero": "...", "heroItem": "...", "scenes": [{{"bg": "...", "cast": [{{"who": "...", "pos": "...", "action": "...", "item": "..."}}]}}]}}"""


def gemini_stage(ep):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    import requests
    from kk.gem import models
    lines = "\n".join(f"{i + 1}. {s.get('text', '')}" for i, s in enumerate(ep["segments"]) if s.get("text"))
    q = ASK.format(cast=", ".join(CAST), actions=", ".join(ACTIONS), items=", ".join(ITEMS), bgs=", ".join(BGS), title=ep["title"], lines=lines)
    body = {"contents": [{"parts": [{"text": q}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3}}
    for m in models():
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}", json=body, timeout=90)
            if not r.ok:
                continue
            txt = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
            return json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
        except Exception as ex:
            print("   director error:", str(ex)[:120])
    return None


def clean(d, n):
    sc = (d.get("scenes") or [])[:n]
    out = []
    for s in sc:
        cast = []
        for a in (s.get("cast") or [])[:3]:
            if a.get("who") not in CAST:
                continue
            a = {"who": a["who"], "pos": a.get("pos") if a.get("pos") in ("left", "center", "right") else None,
                 "action": a.get("action") if a.get("action") in ACTIONS else "talk", "item": a.get("item") if a.get("item") in ITEMS else None}
            cast.append({k: v for k, v in a.items() if v})
        out.append({"bg": s.get("bg") if s.get("bg") in BGS else "divine", "cast": cast})
    return out if len(out) == n and all(s["cast"] for s in out) else None


def stage(ep, force=False):
    """Fill seg["cast"], seg["bg"] and ep["hero"] (kept once decided, so re-renders look the same)."""
    segs = [s for s in ep["segments"] if s.get("text")]
    if not force and all(s.get("cast") for s in segs) and ep.get("hero"):
        return ep
    hero, fb = heuristic({"segments": segs, "title": ep["title"]})
    d = gemini_stage({"segments": segs, "title": ep["title"]})
    sc = clean(d, len(segs)) if d else None
    if sc:
        hero = d.get("hero") if d.get("hero") in CAST else hero
        ep["heroItem"] = d.get("heroItem") if d.get("heroItem") in ITEMS else None
        print("   director: gemini")
    else:
        sc = fb
        print("   director: keyword fallback")
    for s, x in zip(segs, sc):
        s["cast"], s["bg"] = x["cast"], x["bg"]
    ep["hero"] = hero
    return ep


if __name__ == "__main__":
    p = os.path.join(ROOT, "episodes", sys.argv[1] + ".json")
    ep = stage(json.load(open(p)), force="--force" in sys.argv)
    json.dump(ep, open(p, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"hero": ep["hero"], "scenes": [(s.get("bg"), s.get("cast")) for s in ep["segments"] if s.get("text")]}, ensure_ascii=False, indent=0))
