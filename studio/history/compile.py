"""History films (C++ cartoon engine): a story in channels/oops_ahoy/history/*.txt becomes the files the engine and the sound mixer read.
    python studio/history/compile.py list | next | check          every film id in posting order | the next one to make | read all stories, report mistakes
    python studio/history/compile.py film <id> <work>             film.json (for oops_ahoy/sound.py) + episode.json (for kokoro_voice.py)
    python studio/history/compile.py scene <id> <work>            after voice and sound: film.txt, cast.txt, pics/, thumb.json (everything the engine needs)
    python studio/history/compile.py thumb <work> <still.png> <out.jpg>
    python studio/history/compile.py queue <id>                   the next free slot in films.json (01:00 and 19:00 UTC)
A story:
    == hk_x | Title            why: / src: / tags: / music: / thumb: BIG WORDS @ line.word (which moment)
    cast: name | voice | costume (people_history.inc)      or in cast.txt, for people of many films
    Ids: hk_ = Oops Ahoy (English, free voice); vb_ = Vikram and Betaal on Katha Kosh (Hindi, Viraj, HK_STORIES=channels/katha_kosh/betaal, people in cast.lst, captions drawn as pictures).
    who | text | set jroom:day; cam two; musashi L smug point; musashi@3 jump shock; + scroll x=.4 y=1 pop@2; ! shake@-1; gap .4
set PLACE:TIME and cam start a new shot. People named on that line are in it; when nobody is named, the ones before stay. @n = at the n-th word (0 first, -1 last)."""
import datetime as dt, glob, json, os, re, struct, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); STORIES = os.environ.get("HK_STORIES") or os.path.join(ROOT, "channels/oops_ahoy/history")
FACES = set("angry asleep cheerful content dazed deadpan glance grin happy laugh mean nervous nervousPeak notice panic relieved sad shock smug spot stern surprised suspicious talk terror tired wince wink".split())
POSES = set("armsUp brace cling duck flyBack handOnHip hipsHands hug hugLow pockets point relaxed seesIt shrug sitFloor slideSit slump stand star stepIn strut think tuck wave wobbly".split())
DOES = set("jump startle fall fallL lie lieL vanish appear float hang ride flyaway sweat shake calm rise".split())
SLOT = {"L": (-.56, 0), "C": (0, 0), "R": (.56, 0), "LL": (-1.0, 0), "RR": (1.0, 0), "BL": (-.6, -1.1), "B": (0, -1.2), "BR": (.6, -1.1), "FL": (-.62, .45), "FR": (.62, .45), "KING": (.24, 0), "BACK": (-.30, -.16), "KNOT": (1.05, -.08), "offL": (-2.7, 0), "offR": (2.7, 0)}
CAMS = {"duo": (1.5, 2.3, 1.42, 62, .10), "tree": (1.25, 4.1, 1.62, 68, .15), "wide": (1.5, 5.6, 1.75, 62, .16), "all": (1.45, 4.2, 1.34, 62, .14), "two": (1.4, 3.25, 1.27, 62, .12), "mid": (1.4, 2.55, 1.30, 61, .12), "close": (1.47, 1.85, 1.38, 60, .10), "low": (.45, 3.3, 1.5, 64, .12), "high": (3.3, 3.9, .75, 62, .12), "table": (1.75, 2.0, .95, 58, .08)}
PLACES = set("crypt court giza desert nile etown etemple palace tomb cell rome forum rstreet villa arena rcamp steppe jcastle jroom jstreet shore deck greece castle village hall salon china snow field forest shamshan shamtree chakra mahal gaon nadi vindhya".split())
TIMES = {"day", "dusk", "dawn", "night", "storm", "fire"}; INDOOR = {"crypt", "court", "tomb", "cell", "hall", "jroom", "villa", "salon", "etemple", "palace", "mahal"}
FX = {"star", "flash", "shake", "dark", "poof", "fire", "torch", "light", "bolt"}
ANIMS = {"pop", "drop", "rise", "inL", "inR", "outL", "outR", "bob", "sway", "shake", "beat", "spin", "tip", "tipL", "throwL", "throwR", "show", "hide", "grow", "up"}
SOUNDS = set("whoosh pop boing plop thud thunder flyoff slideup munch sting splash poof bang spark ding bell glassring smash caw meow oink squeak knock clap stir steps crack rumble fire breeze gale growl squeak".split())


HI = lambda s: s["id"].startswith("vb_")
def cast_file():
    own = os.path.join(STORIES, "cast.lst"); out = people(open(os.path.join(HERE, "cast.txt"), encoding="utf-8").read().splitlines())
    return {**out, **people(open(own, encoding="utf-8").read().splitlines())} if os.path.exists(own) else out
def people(lines):
    out = {}
    for s in lines:
        if s.strip() and not s.startswith("#"): n, v, c = [x.strip() for x in s.split("|", 2)]; out[n] = (v, c)
    return out


def stories():
    out = {}
    for f in sorted(glob.glob(os.path.join(STORIES, "*.txt"))):
        cur, draft = None, False
        for no, raw in enumerate(open(f, encoding="utf-8"), 1):
            s = raw.strip(); where = f"{os.path.basename(f)}:{no}"
            if s == "# DRAFT": draft = True
            if not s or s.startswith("#"): continue
            if s.startswith("=="):
                i, title = [x.strip() for x in s[2:].split("|", 1)]; assert i[:3] in ("hk_", "vb_") and i not in out, f"{where}: id {i}"
                cur = out[i] = {"id": i, "title": title, "why": "", "src": "", "tags": "", "music": "mystery", "thumb": "", "cast": [], "lines": [], "draft": draft}; continue
            k = s.split(":", 1)[0]
            if k == "cast": cur["cast"].append(s.split(":", 1)[1].strip()); continue
            if k in ("why", "src", "tags", "music", "thumb"): cur[k] = s.split(":", 1)[1].strip(); continue
            p = [x.strip() for x in s.split("|")]; assert len(p) in (2, 3), f"{where}: {s}"; l = {"who": p[0], "text": p[1], "at": where, "do": [], "props": [], "fx": []}
            for seg in p[2].split(";") if len(p) == 3 else []:
                a, _, b = seg.strip().partition(" "); b = b.strip()
                if not a: continue
                if a in ("cam", "set"): l[a] = b
                elif a == "gap": l["gap"] = float(b)
                elif a == "+": l["props"].append(b.split())
                elif a == "!": l["fx"].append(b.split())
                else: l["do"].append((*word(a), b.split()))
            cur["lines"].append(l)
    return out


def word(s): a, _, b = s.partition("@"); return a, int(b) if b else 0
def cast_of(s): return {**cast_file(), **people(s["cast"])}
def pictures():
    out = json.load(open(f"{HERE}/pictures_old.json")); out.update(json.loads(subprocess.run(["node", f"{HERE}/pictures_new.mjs"], capture_output=True, check=True, text=True).stdout)); out.update(json.loads(subprocess.run(["node", f"{HERE}/pictures_betaal.mjs"], capture_output=True, check=True, text=True).stdout)); return out


def problems(s, cast, pics):
    e, live, first = [], set(), True
    for l in s["lines"]:
        bad = lambda m: e.append(f"{l['at']}: {m}")
        n = len(l["text"].split()); at = lambda k: -n <= k < n
        if l["who"] != "n" and l["who"] not in cast: bad(f"who is {l['who']}?")
        if "set" in l:
            p, _, t = l["set"].partition(":")
            if p not in PLACES or (t or "day") not in TIMES: bad(f"set {l['set']}")
        if "cam" in l and (l["cam"].split("+")[0].split(":")[0] not in CAMS): bad(f"cam {l['cam']}")
        if first and not ("set" in l and "cam" in l): bad("the first line needs set and cam")
        first = False; cut = "set" in l or "cam" in l; named = {a for a, _, _ in l["do"]}
        if cut and named: live = named
        for a, k, ts in l["do"]:
            if a not in cast: bad(f"who is {a}?")
            elif a not in live: bad(f"{a} is not in this shot")
            if not at(k): bad(f"{a}@{k}: only {n} words")
            for t in ts:
                base = t.lstrip(">")
                if base in SLOT or t in FACES | POSES | DOES or re.fullmatch(r"-?[\d.]+,-?[\d.]+", base) or re.fullmatch(r"(look=(cam|L|R|up|down)|h=[\d.]+|tilt=-?\d+|lean=-?\d+)", t): continue
                m = re.fullmatch(r"(r|l|up|on)=(\w+)", t)
                if not m or m[2] not in pics and m[2] != "0": bad(f"{a}: {t}")
        for p in l["props"]:
            if p[0] not in pics: bad(f"no picture {p[0]}")
            for t in p[1:]:
                k, w = word(t)
                if not (k in ANIMS and at(w) or t == "flip" or re.fullmatch(r"[xyzs]=-?[\d.]+", t)): bad(f"{p[0]}: {t}")
        for f in l["fx"]:
            k, w = word(f[0])
            if k not in FX | SOUNDS or not at(w): bad(f"! {f[0]}")
        if l["who"] != "n" and l["who"] not in live: bad(f"{l['who']} speaks but is not in the shot")
    for k in ("why", "src", "tags"):
        if not s[k]: e.append(f"{s['id']}: no {k}")
    if len(s["title"]) > 90: e.append(f"{s['id']}: long title")
    w = sum(len(l["text"].split()) for l in s["lines"])
    if not 75 <= w <= 175: e.append(f"{s['id']}: {w} words")
    return e


def names():
    sys.path.insert(0, os.path.join(ROOT, "studio/oops_ahoy")); import make
    return {**make.NAMES, **json.load(open(f"{HERE}/names.json", encoding="utf-8"))}


def film(i, out):
    s = stories()[i]; cast = cast_of(s); os.makedirs(out, exist_ok=True); lines = []; who = {l["who"] for l in s["lines"]}
    for l in s["lines"]:
        q = {"who": l["who"], "text": l["text"]}
        if "gap" in l: q["gap"] = l["gap"]
        if "set" in l or "cam" in l: q["cam"] = "x"
        if "set" in l: p, _, t = l["set"].partition(":"); q["in"] = "ship" if p == "deck" else "beach" if p == "shore" else "room" if p in INDOOR else "town"; q["hr"] = "storm" if t == "storm" else "day"
        for a, k, ts in l["do"]: ts = [("startle" if t == "startle" else "fall" if t in ("fall", "fallL") else t) for t in ts]; q.setdefault("do", {})[f"{a}@{k}"] = " ".join(t for t in ts if t in ("jump", "startle", "fall", "rise") or t[0] == ">" or t[:2] in ("r=", "l="))
        for p in l["props"]: q.setdefault("set", []).append(" ".join(p))
        for f in l["fx"]: k, w = word(f[0]); q.setdefault("fx", []).append(f"{k}@{w}" if k not in ("shake", "dark", "light", "torch", "star") else f"{'bang' if k == 'shake' else 'spark' if k == 'star' else 'none'}@{w}")
        lines.append(q)
    json.dump({"id": i, "music": s["music"], "lines": lines}, open(f"{out}/film.json", "w"), ensure_ascii=False, indent=1)
    V = {w: "am_fenrir" if w == "n" else cast[w][0] for w in who} if not HI(s) else {w: f"viraj_{w}" for w in who}
    json.dump({"id": i, "lines": [{"who": l["who"], "text": l["text"]} for l in s["lines"]], "voice": {**V, "speed": {w: 1.06 if w == "n" else 1.04 for w in who}, "names": {} if HI(s) else names()}, **({"viraj": {w: "suspense 0" if w == "n" else cast[w][0] for w in who}} if HI(s) else {})}, open(f"{out}/episode.json", "w"), ensure_ascii=False, indent=1)


MOOD = {"angry": "angry", "mean": "angry", "stern": "angry", "happy": "happy", "laugh": "happy", "grin": "happy", "cheerful": "happy", "smug": "happy", "terror": "shout", "panic": "shout", "shock": "shout"}
HAND = {"r": (.36, 1.10, .14), "l": (-.36, 1.10, .14), "up": (.42, 1.62, .14)}
SIDE = .335   # half the width of the frame at distance 1
D = .56   # the size unit of the pictures: one head


def scene(i, out):
    s = stories()[i]; cast = cast_of(s); pics = pictures(); T = json.load(open(f"{out}/timeline.json")); o = []; caps = []; used = set(); n = len(s["lines"]); W = [l["words"] for l in T["lines"]]; end = T["frames"] / 30
    start = [0 if k == 0 else min(W[k][0]["f0"] - 2, W[k][0]["f0"] - round(s["lines"][k].get("gap", .15) * 18)) / 30 for k in range(n)]
    cuts = [k for k, l in enumerate(s["lines"]) if "set" in l or "cam" in l]; P = lambda *a: o.append(" ".join(f"{round(x, 5):.9g}" if isinstance(x, float) else str(x) for x in a)); state = {}; place, cam = "", ""
    for c, k0 in enumerate(cuts):
        k1 = cuts[c + 1] if c + 1 < len(cuts) else n; t0 = start[k0]; t1 = start[k1] if k1 < n else end; L = s["lines"][k0]; place = L.get("set", place); cam = L.get("cam", cam); pl, _, tm = place.partition(":"); tm = tm or "day"
        if any(a for a, _, _ in L["do"]): live = list(dict.fromkeys(a for a, _, _ in L["do"]))
        else: live = [a for a in state if a in live] if state else []
        old, state = state, {}
        for a in live:   # how everybody stands when the shot begins
            q = {**{"x": 0, "z": 0, "face": "deadpan", "pose": "relaxed", "h": 1.0, "look": "", "tilt": 0, "lean": 0}, **{k: v for k, v in old.get(a, {}).items() if k in ("x", "z", "h", "face", "pose")}}; state[a] = q
            for b, w, ts in L["do"]:
                if b == a and w == 0: take(q, ts)
        name, _, extra = cam.partition("+"); name, _, who = name.partition(":"); y, d, ly, fov, creep = CAMS[name]; cx = cz = 0.0
        if who: cx, cz = (float(state[who]["x"]), float(state[who]["z"])) if who in state else (float(who), 0.0); y, ly = [v * (state[who]["h"] if who in state else 1) for v in (y, ly)]
        elif len(live) == 1 and name in ("mid", "close"): cx, cz = float(state[live[0]]["x"]), float(state[live[0]]["z"])
        props = [picture(p) for k in range(k0, k1) for p in s["lines"][k]["props"]]; props = [(p, v, 1.24 * pics[p][0] * D * v["s"] * .42) for p, v, a in props if v["z"] > -.35 and abs(v["x"]) < 1.2 and not {q for q, _ in a} & {"outL", "outR"}]   # the frame opens until every near picture is in it
        cx += max(-.16, min(.16, sum(v["x"] - cx for _, v, _ in props) / len(props) * .4)) if props and (who or len(live) == 1) else 0
        need = max([(abs(v["x"] - cx) + hw) / SIDE + v["z"] - cz for _, v, hw in props] or [0]) / .84; d = max(d, min(need, d * 1.3)); room = lambda v, hw: max(0.0, (.84 * d + cz - v["z"]) * SIDE - hw)
        if "out" in extra: creep = -creep
        if "fast" in extra: creep *= 1.8 if name == "duo" else 3
        P("S", f"s{c:02d}", t0, t1, pl, tm, float((c * 7 + len(i)) % 13), cx + .05 * (-1) ** c, float(y), d + cz + (.35 if creep < 0 else 0), cx, float(ly), cz, float(fov), creep)
        at = lambda k, w: 0.0 if (k == k0 and w == 0) else (start[k] if w == 0 else W[k][w]["f0"] / 30) - t0
        def yaw(a, talk=False):
            q = state[a]; lk = q["look"]
            if lk == "cam" or (not lk and len(live) == 1): return .12, 0, 0
            if lk in ("up", "down"): return .1, 0, -.8 if lk == "up" else .8
            others = [state[b]["x"] for b in live if b != a and abs(state[b]["x"]) < 2.2]; dirn = {"L": -1, "R": 1}.get(lk) or (1 if (sum(others) / len(others) if others else 0) > q["x"] else -1)
            return dirn * (.26 if talk else .48), dirn * (.35 if talk else .65), 0
        def key(a, t, dur, *kv, ease="inOut"): P("K", ids[a], round(max(0.0, t), 3), float(dur), ease, *kv)
        ids = {a: j for j, a in enumerate(live)}; hold = []
        for a in live: q = state[a]; P("A", a, float(q["x"]), 0.0, float(q["z"]), float(q["h"]))
        for a in live: q = state[a]; Y, gx, gy = yaw(a); key(a, 0, 0, f"face={q['face']}", f"pose={q['pose']}", f"yaw={Y:.2f}", f"gaze={gx:.2f},{gy:.2f}", f"tilt={q['tilt']}", f"lean={q['lean']}")
        acts = [(k, w, a, ts) for k in range(k0, k1) for a, w, ts in s["lines"][k]["do"]]; talks = [(k, s["lines"][k]["who"]) for k in range(k0, k1) if s["lines"][k]["who"] != "n"]
        for k, w, a, ts in sorted(acts, key=lambda q: at(q[0], q[1])):
            t = at(k, w); q = state[a]; opening = k == k0 and w == 0
            if not opening: take(q, [x for x in ts if x[0] != ">" and x not in SLOT])
            kv = []
            if not opening:
                Y, gx, gy = yaw(a); fresh = {x for x in ts}
                if fresh & FACES: kv.append(f"face={q['face']}")
                if fresh & POSES: kv.append(f"pose={q['pose']}")
                if any(x.startswith("look") for x in ts): kv += [f"yaw={Y:.2f}", f"gaze={gx:.2f},{gy:.2f}"]
                if any(x[:4] in ("tilt", "lean") for x in ts): kv += [f"tilt={q['tilt']}", f"lean={q['lean']}"]
            for x in ts:
                if x in ("jump", "startle"): kv.append("pop=1.3")
                elif x == "sweat": kv.append("sweat=1")
                elif x == "shake": kv.append("shake=1.6")
                elif x == "calm": kv += ["shake=0", "sweat=0"]
            if kv: key(a, t, .13, *kv, ease="back" if any(x in POSES for x in ts) else "inOut")
            if any(x in ("jump", "startle") for x in ts): key(a, t + .16, .16, "pop=0")
            h = q["h"]
            for x in ts:
                if x in ("fall", "fallL", "lie", "lieL"): m = -1 if x.endswith("L") else 1; P("O", ids[a], t, .4 if x[0] == "f" else 0.0, m * .05, -.62 * h, float(m * 86))
                elif x == "hang": P("O", ids[a], -1.0, 0.0, 0.0, .92, 180.0)   # by the feet from the old tree
                elif x == "ride": P("O", ids[a], -1.0, 0.0, 0.0, .47, 0.0)     # on the king's back
                elif x == "flyaway": P("O", ids[a], t, .75, -.9, 3.6, 40.0)
                elif x == "float": P("O", ids[a], t, .8, 0.0, .28, 0.0)
                elif x == "rise": P("O", ids[a], t, .7, 0.0, .9, 0.0)
                elif x in ("vanish", "appear"): P("V", ids[a], t, int(x == "appear"))
                elif x[0] == ">":
                    nx, nz = spot(x[1:]); dist = ((nx - q["x"]) ** 2 + (nz - q["z"]) ** 2) ** .5; dur = max(.45, dist / 1.75); m = 1 if nx > q["x"] else -1
                    key(a, t, .12, f"yaw={m * .85:.2f}", f"gaze={m * .5:.2f},0"); key(a, t + .001, dur, f"at={nx:.3f},0,{nz:.3f}", "walk=1", ease="soft")
                    for z in hold:
                        if z["a"] == a and z["on"]: z["mv"].append((t, dur, nx - q["x"]))
                    q["x"], q["z"] = nx, nz
                    if abs(nx) < 2.2: Y, gx, gy = yaw(a); key(a, t + dur, .15, f"yaw={Y:.2f}", f"gaze={gx:.2f},{gy:.2f}")
                elif re.match(r"(r|l|up|on)=", x):
                    w0, pic = x.split("="); side = "up" if w0 == "up" else w0
                    for z in hold:
                        if z["a"] == a and z["side"] == side: z["on"], z["off"] = False, t
                    if w0 != "on":
                        if pic == "0": key(a, t, .15, f"pose={q['pose']}"); continue
                        dx, dy, dz = HAND[w0]; g = (q["x"] + dx * h, dy * h, q["z"] + dz); key(a, max(t, .001), .02 if opening else .15, f"grip{'L' if w0 == 'l' else 'R'}={g[0]:.3f},{g[1]:.3f},{g[2]:.3f}")
                    else:
                        if pic == "0": continue
                        g = (q["x"], 2.02 * h, q["z"])
                    hold.append({"a": a, "side": side, "pic": pic, "t": t, "g": g, "on": True, "off": None, "mv": [], "open": opening})
        for k, a in talks:
            f, b = W[k][0]["f0"] / 30 - t0, W[k][-1]["f1"] / 30 - t0; mood = MOOD.get(state[a]["face"], "calm"); Y, gx, gy = yaw(a, True)
            key(a, f, .1, f"talk={mood}", f"yaw={Y:.2f}", f"gaze={gx:.2f},{gy:.2f}"); key(a, b - .06, .06, "talk=off")
        for z in hold:
            card(P, pics, z["pic"], (z["g"][0], z["g"][1], z["g"][2] + .08), 1, False, False, used)
            if not z["open"]: P("M", z["t"], .25, "pop")
            if z["side"] == "on": P("M", 0.0, 0.0, "bob", .03)
            for t, dur, dx in z["mv"]: P("M", t, dur, "to", dx)
            if z["off"] is not None: P("M", z["off"], 0.0, "hide")
        for k in range(k0, k1):
            for p in s["lines"][k]["props"]:
                _, v, anim = picture(p)
                if v["z"] > -.35 and abs(v["x"]) < 1.2: q = room(v, 1.24 * pics[p[0]][0] * D * v["s"] * .42); v["x"] = max(cx - q, min(cx + q, v["x"]))
                card(P, pics, p[0], (v["x"], v["y"], v["z"]), v["s"], "flip" in p, v["y"] == 0, used); t = at(k, 0); born = False
                for a, w in anim:
                    u = at(k, w) if w else t
                    if a in ("inL", "inR"): P("M", u, .55, "in", -3.0 if a == "inL" else 3.0); born = True
                    elif a in ("outL", "outR"): P("M", u, .7, "out", -3.2 if a == "outL" else 3.2)
                    elif a in ("throwL", "throwR"): P("M", u, .7, "throw", -2.4 if a == "throwL" else 2.4)
                    elif a in ("tip", "tipL"): P("M", u, .35, "tip", 1.5 if a == "tip" else -1.5)
                    elif a == "spin": P("M", u, .7, "spin", 1.0)
                    elif a == "shake": P("M", u, .7, "shake")
                    elif a == "grow": P("M", u, .5, "scale", 1.5)
                    elif a == "up": P("M", u, .9, "to", 0.0, 1.0)
                    else: P("M", u, .45 if a == "rise" else .28, a); born |= a in ("pop", "drop", "rise", "show")
                if not born and k > k0: P("M", t, .28, "pop")
            for f in s["lines"][k]["fx"]:
                a, w = word(f[0]); t = at(k, w); v = {"x": 0, "y": 0, "z": .3, "s": 1, **{x[0]: float(x[2:]) for x in f[1:]}}
                if a == "bolt": P("F", "flash", t, 0, 0, 0, 1)
                elif a in FX: P("F", a, t, float(v["x"]), float(v["y"]), float(v["z"]), float(v["s"]))
    for k, ws in enumerate(W):   # captions: two words at most
        cur = []
        for j, x in enumerate(ws):
            if HI(s): break
            cur.append(x); txt = " ".join(y["t"] for y in cur); nxt = ws[j + 1]["t"] if j + 1 < len(ws) else ""
            if not nxt or re.search(r"[.!?,]$", x["t"]) or len(txt + " " + nxt) > 13 or len(cur) == 2: caps.append([cur[0]["f0"] / 30, x["f1"] / 30, txt.upper()]); cur = []
    if HI(s): import hindi; caps = hindi.captions(W, out)
    for j, (a, b, t) in enumerate(caps): P("W", f"{a:.3f}", f"{(min(caps[j + 1][0], b + .3) if j + 1 < len(caps) else b + .9):.3f}", t)
    open(f"{out}/film.txt", "w", encoding="utf-8").write("\n".join(o) + "\n"); open(f"{out}/cast.txt", "w", encoding="utf-8").write("".join(f"{a} | {cast[a][1]}\n" for a in sorted({x.split()[1] for x in o if x[0] == "A"}) if cast[a][1] != "builtin"))
    draw(pics, used, out); words, _, when = s["thumb"].partition("@"); a, _, b = (when.strip() or "0.3").partition("."); ws = W[int(a)]; json.dump({"words": words.strip() or s["title"], "t": round(ws[min(int(b or 0), len(ws) - 1)]["f0"] / 30 + .3, 2), **({"part": int(i[3:5])} if HI(s) else {})}, open(f"{out}/thumb.json", "w"))


def spot(t): return SLOT[t] if t in SLOT else tuple(float(v) for v in t.split(","))
def take(q, ts):
    for t in ts:
        if t in SLOT or re.fullmatch(r"-?[\d.]+,-?[\d.]+", t): q["x"], q["z"] = spot(t)
        elif t in FACES: q["face"] = t
        elif t in POSES: q["pose"] = t
        elif t == "startle": q["face"] = "shock"
        elif t[:5] == "look=": q["look"] = t[5:]
        elif t[:2] == "h=": q["h"] = float(t[2:])
        elif t[:5] in ("tilt=", "lean="): q[t[:4]] = int(t[5:])
def picture(p):
    v = {"x": 0.0, "y": 0.0, "z": .3, "s": 1.0}; anim = []
    for x in p[1:]:
        if "=" in x: v[x[0]] = float(x[2:])
        elif x != "flip": anim.append(word(x))
    return p[0], v, anim
def card(P, pics, n, at, s, flip, shadow, used):
    h, gx, gy, _ = pics[n]; used.add(n); H = 1.24 * h * D * s; P("P", n, float(H), float(H), (gx + 12) / 124, (gy + 12) / 124, *[float(v) for v in at], int(flip), int(shadow))


def draw(pics, used, out):
    import io, resvg_py; from PIL import Image; import numpy as np
    os.makedirs(f"{out}/pics", exist_ok=True)
    for n in used:
        px = 900 if pics[n][0] > 1.6 else 640; svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="-12 -12 124 124"><g stroke="#321D26" stroke-width="5" stroke-linejoin="round" stroke-linecap="round">{pics[n][3]}</g></svg>'.replace("Arial Black, Arial, sans-serif", "Archivo Black")
        a = np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, font_dirs=[f"{HERE}/engine/assets/fonts"], skip_system_fonts=True)))).convert("RGBA")).astype(np.uint16); a = np.dstack([a[..., :3] * a[..., 3:] // 255, a[..., 3:]]).astype(np.uint8)
        with open(f"{out}/pics/{n}.rgba", "wb") as f: f.write(struct.pack("<ii", px, px)); f.write(a.tobytes())


def thumb(work, still, out):
    if re.search("[\u0900-\u097f]", json.load(open(f"{work}/thumb.json"))["words"]): import hindi; return hindi.thumb(work, still, out)
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(still).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im); words = json.load(open(f"{work}/thumb.json"))["words"].upper().split(); rows, cur = [], ""
    for w in words:
        if cur and len(cur + " " + w) > 11: rows.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    rows.append(cur); y = H * .055
    for k, r in enumerate(rows):
        z = int(W * .19)
        while ImageFont.truetype(f"{HERE}/engine/assets/fonts/ArchivoBlack-Regular.ttf", z).getlength(r) > W * .88: z -= 4
        f = ImageFont.truetype(f"{HERE}/engine/assets/fonts/ArchivoBlack-Regular.ttf", z); d.text((W / 2, y), r, font=f, anchor="ma", fill="#FFD93B" if k % 2 == 0 else "#FFFFFF", stroke_width=int(z * .10), stroke_fill="#1d1218"); y += z * 1.06
    im.save(out, quality=92)


def waiting():
    sys.path.insert(0, ROOT); from studio import stock
    if not stock.can_read(): raise SystemExit("no R2_PUBLIC_BASE: cannot see the bucket")
    posted = json.load(open(os.path.join(ROOT, "channels/oops_ahoy/posted.json"), encoding="utf-8")); return next((i for i, s in stories().items() if not s["draft"] and i not in posted and not stock.meta("oa", i)), "")


def queue(i, now=None):
    p = os.path.join(ROOT, "channels/oops_ahoy/films.json"); films = json.load(open(p, encoding="utf-8")); s = stories()[i]; utc = dt.timezone.utc
    if i in films and not now: return
    t = dt.datetime.now(utc) + dt.timedelta(minutes=30) if now else None
    if not now:
        taken = {f["publish_at"] for n, f in films.items() if n.startswith("hk_")}; t = dt.datetime.now(utc) + dt.timedelta(hours=5)   # the first free slot, not the last: a film that failed once fills its hole
        t = next(x for d in range(90) for h in (1, 19) if (x := t.replace(hour=h, minute=0, second=0, microsecond=0) + dt.timedelta(days=d)) > t and x.strftime("%Y-%m-%dT%H:%M:%SZ") not in taken)
    films[i] = {"publish_at": t.strftime("%Y-%m-%dT%H:%M:00Z"), "title": s["title"], "tags": [x.strip() for x in s["tags"].split(",")], "description": f"{s['why']}\n\nSources: {' , '.join(s['src'].split())}\n\nOops Ahoy: history's strangest true stories and mysteries, told as cartoons.\n#shorts #history #mystery"}
    json.dump(films, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print(films[i]["publish_at"], i)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "list": print("\n".join(stories()))
    elif a[0] == "next": print(waiting())
    elif a[0] == "check":
        pics = pictures(); bad = [e for s in stories().values() for e in problems(s, cast_of(s), pics)]; print("\n".join(bad) or f"{len(stories())} stories fine"); sys.exit(bool(bad))
    elif a[0] == "queue": queue(a[1], len(a) > 2 and a[2] == "now")
    elif a[0] == "thumb": thumb(*a[1:])
    else: {"film": film, "scene": scene}[a[0]](a[1], a[2])
