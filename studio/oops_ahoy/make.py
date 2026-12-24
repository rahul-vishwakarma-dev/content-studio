"""Oops Ahoy: stories (channels/oops_ahoy/stories/*.txt) -> film files.
    python studio/oops_ahoy/make.py film <id> <work dir>    film.json + episode.json (for studio/cartoon_kit/kokoro_voice.py)
    python studio/oops_ahoy/make.py list                    every story id in file order
    python studio/oops_ahoy/make.py next                    the first story that is neither in the bucket nor handed to YouTube (empty = all done)
    python studio/oops_ahoy/make.py queue <id>              gives a film that is in the bucket the next free slot in films.json (19:00 and 01:00 UTC)
A story in the text files:
    == <id> | <title on YouTube>
    why: <description line>            src: <links>            tags: <a, b>            music: comic (default) curious mystery warm sad epic
    n | text | cam two; hr day; captain L hips angry r=banana; sailor@3 panic shock; + banana z=.4 drop@2; ! bolt@-1; gap .4
`n` is the narrator, any other name is a character of cast.ts. "+" adds a picture prop, "-" clears them, "!" is an effect. The words are explained in script.ts."""
import datetime as dt, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
# free Kokoro voices (Apache 2.0): the narrator and the captain were approved by Rahul on 24 Dec 2026
VOICES = {"n": "am_fenrir", "captain": "bm_fable", "sailor": "am_puck", "cook": "bm_george", "old": "bm_lewis", "mate": "am_michael", "redhead": "af_heart", "lady": "bf_emma", "priest": "bm_daniel",
          "neptune": "am_onyx", "devil": "am_onyx", "witch": "bf_lily", "ghost": "am_echo", "davy": "am_onyx", "imp": "am_puck", "mermaid": "af_bella", "skipper": "bm_fable", "girl": "af_bella",
          "brown": "am_michael", "gent": "bm_george", "gent2": "bm_lewis", "cooper": "am_onyx", "steward": "af_bella", "officer": "am_michael", "hiker": "am_puck", "hiker2": "af_heart", "farmer": "am_puck", "wife": "af_heart",
          "prof": "bm_lewis", "coder": "bf_emma", "pope": "bm_george", "deadpope": "am_echo", "thief": "am_puck", "guard": "bm_daniel", "worker": "am_michael", "governor": "bm_fable", "boy": "am_puck", "painter": "am_puck", "soldier": "am_puck", "soldier2": "am_michael", "conman": "bm_fable", "greenboy": "am_puck", "greengirl": "af_bella", "greenwoman": "bf_emma", "juliane": "af_heart",
          "logger": "am_michael", "boss": "bm_george", "prisoner": "am_echo", "king": "bm_george", "major": "am_echo", "german": "bm_daniel", "fakecop": "am_michael", "fakecop2": "am_onyx", "judge": "bm_daniel", "guard2": "am_puck", "jailer": "bm_lewis", "german2": "am_puck", "guard3": "am_puck", "oldlady": "bf_lily", "signal": "bm_lewis", "agatha": "bf_emma", "husband": "bm_george", "lover": "bf_lily", "runner": "am_puck", "oldrunner": "am_michael",
          "yamaguchi": "am_michael", "yamaold": "am_michael", "jboss": "am_onyx", "persian": "am_puck", "persian2": "am_onyx", "persianking": "bm_george", "rebel": "am_michael", "ranger": "am_puck", "gi": "am_puck", "gi2": "am_michael", "doyle": "bm_george", "trapper": "am_michael", "jwife": "af_heart", "persian3": "am_michael", "oldgi": "bm_lewis", "digger": "am_michael", "young": "am_puck", "turk": "bm_george", "queen": "bf_emma", "napoleon": "bm_fable", "player": "am_puck", "prince1": "bf_lily", "prince2": "bf_lily", "uncle": "bm_george", "ludger": "am_onyx", "empress": "bf_emma", "peter": "am_onyx",
          "han": "bm_lewis", "broke": "am_michael", "norton": "am_michael", "hacker": "am_puck", "anchorman": "am_michael", "copper": "am_onyx", "violet": "bf_emma", "nurse": "bf_emma", "kaspar": "am_puck",
          "bluecoat": "am_michael", "bluecoat2": "am_onyx", "redcoat": "bm_george", "leprince": "bm_lewis", "edison": "am_onyx", "osten": "bm_lewis", "nazcan": "am_michael", "nazcan2": "af_heart", "gunter": "bm_lewis", "explorer": "bm_george", "jack": "am_puck", "poon": "am_michael", "islander": "am_onyx", "islander2": "af_heart", "mansa": "am_onyx", "malian": "am_michael", "malian2": "am_puck", "holt": "bm_lewis", "knight": "am_puck", "knight2": "am_onyx", "knight2b": "am_puck", "knight2c": "am_onyx", "hunter": "am_onyx", "hunter2": "am_michael", "huntress": "af_heart", "caraboo": "bf_lily", "elsie": "bf_emma", "frances": "bf_lily", "olga": "bf_emma", "envoy": "bm_lewis", "envoy2": "bm_george", "operator": "am_puck", "astro": "bm_george", "mary": "bf_lily", "tommy": "bm_fable", "tommy2": "bm_lewis", "fritz": "am_michael", "fritz2": "am_onyx"}
# how the model should say names it does not know (Kokoro's American sound letters: A = ay, I = eye, O = oh, W = ow, Y = oy)
NAMES = {"Mansa": "mˈɑnsə", "Musa": "mˈusə", "Mecca": "mˈɛkə", "Mali": "mˈɑli", "Olga": "ˈOlɡə", "Kiev": "kˈiɛv", "Javasu": "ʤˌævəsˈu", "Caraboo": "kˌæɹəbˈu", "Tambora": "tæmbˈɔɹə", "Günter": "ɡˈʊntəɹ", "Modena": "mˈOdənə", "Bologna": "bəlˈOnjə", "Fawcett": "fˈɔsɪt", "Nanas": "nˈænəs", "Hans": "hˈɑns", "Poon": "pˈun", "Klaus": "klˈWs", "Martinique": "mˌɑɹtɪnˈik", "Ludger": "luʤˈɛɹ", "Vermeer": "vəɹmˈɪɹ", "Kaspar": "kˈæspəɹ", "Britannic": "bɹɪtˈænɪk", "Shizo": "ʃˈizO", "Kanakuri": "kˌɑnəkˈuɹi", "Baychimo": "bˈAʧˌimO", "Tsutomu": "tsˈutOmˌu", "Yamaguchi": "jˌɑməɡˈuʧi", "Nagasaki": "nˌɑɡəsˈɑki", "Hiroshima": "hˌɪɹəʃˈimə", "Wojtek": "vˈYtɛk", "Poyais": "pOjˈIs", "Tunguska": "tʊŋɡˈuskə", "Juliane": "jˌuliˈɑnə", "Dyatlov": "djˈɑtlɔf", "Voynich": "vˈYnɪʧ", "Peruggia": "pɛɹˈuʤə", "Glyndwr": "ɡlˈɪndʊɹ", "Louvre": "lˈuvɹə", "Croatoan": "kɹˌOətˈOən", "Roanoke": "ɹˈOənˌOk", "Tiber": "tˈIbəɹ"}
SPEED = {"n": 1.08, "neptune": 0.95, "davy": 0.92, "ghost": 0.92, "imp": 1.12}


def stories():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "channels/oops_ahoy/stories/*.txt"))):
        cur, draft = None, False   # stories below a line "# DRAFT" are not looked at yet: the stock run leaves them alone
        for no, raw in enumerate(open(f, encoding="utf-8"), 1):
            s = raw.strip()
            if s == "# DRAFT": draft = True
            if not s or s.startswith("#"): continue
            if s.startswith("=="):
                i, title = [x.strip() for x in s[2:].split("|", 1)]
                assert i not in out, f"{i} twice"; cur = out[i] = {"id": i, "title": title, "lines": [], "why": "", "src": "", "tags": "", "music": "comic", "draft": draft}; continue
            if s.split(":", 1)[0] in ("why", "src", "tags", "music"): k, v = s.split(":", 1); cur[k] = v.strip(); continue
            parts = [x.strip() for x in s.split("|")]; assert len(parts) in (2, 3), f"{f}:{no}: {s}"
            l = {"who": parts[0], "text": parts[1]}
            for seg in (parts[2].split(";") if len(parts) == 3 else []):
                seg = seg.strip()
                if not seg: continue
                a, _, b = seg.partition(" "); b = b.strip()
                if a in ("cam", "hr", "bg", "in"): l[a] = "" if b == "none" else b
                elif a == "gap": l["gap"] = float(b)
                elif a == "+": l.setdefault("set", []).append(b)
                elif a == "-": l.setdefault("set", []).insert(0, "-")
                elif a == "!": l.setdefault("fx", []).append(b)
                else: assert a.split("@")[0] in VOICES, f"{f}:{no}: who is {a}?"; l.setdefault("do", {})[a] = b
            cur["lines"].append(l)
    return out


def film(i, out):
    s = stories()[i]; os.makedirs(out, exist_ok=True); who = {l["who"] for l in s["lines"]}
    json.dump(s, open(f"{out}/film.json", "w"), ensure_ascii=False, indent=1)
    json.dump({"id": i, "lines": [{"who": l["who"], "text": l["text"]} for l in s["lines"]], "voice": {**{w: VOICES[w] for w in who}, "speed": {w: SPEED.get(w, 1.02) for w in who}, "names": NAMES}}, open(f"{out}/episode.json", "w"), ensure_ascii=False, indent=1)


# Rahul, 24 Dec 2026: the history films (channels/oops_ahoy/history) have both slots for 30 days; these 60 go on after them.
RESUME, MAKE_FROM = dt.datetime(2027, 1, 26, tzinfo=dt.timezone.utc), dt.datetime(2027, 1, 20, tzinfo=dt.timezone.utc)


def waiting():
    if dt.datetime.now(dt.timezone.utc) < MAKE_FROM: return ""
    sys.path.insert(0, ROOT); from studio import stock
    if not stock.can_read(): raise SystemExit("no R2_PUBLIC_BASE: cannot see the bucket")
    posted = json.load(open(os.path.join(ROOT, "channels/oops_ahoy/posted.json"), encoding="utf-8"))
    return next((i for i, s in stories().items() if not s["draft"] and i not in posted and not stock.meta("oa", i)), "")


SLOTS = (1, 19)   # UTC: evening in New York, evening in London (research of 24 Dec 2026)


def queue(i):
    p = os.path.join(ROOT, "channels/oops_ahoy/films.json"); films = json.load(open(p, encoding="utf-8")); utc = dt.timezone.utc
    t = max([RESUME, dt.datetime.now(utc) + dt.timedelta(hours=6)] + [dt.datetime.fromisoformat(f["publish_at"].replace("Z", "+00:00")) for n, f in films.items() if not n.startswith("hk_")])
    s = stories()[i]
    if i not in films:
        t = min(x for d in (0, 1, 2) for h in SLOTS if (x := t.replace(hour=h, minute=0, second=0, microsecond=0) + dt.timedelta(days=d)) > t)
        films[i] = {"publish_at": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "title": s["title"], "tags": [x.strip() for x in s["tags"].split(",")],
                    "description": f"{s['why']}\n\nSource: {s['src'].replace(' ', ' , ')}\n\nOops Ahoy: history's strangest true stories and mysteries, told as cartoons.\n#shorts #history #mystery"}
        print(films[i]["publish_at"], i)
    json.dump(films, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    if sys.argv[1] == "list": print("\n".join(stories()))
    elif sys.argv[1] == "next": print(waiting())
    elif sys.argv[1] == "queue": queue(sys.argv[2])
    else: film(sys.argv[2], sys.argv[3])
