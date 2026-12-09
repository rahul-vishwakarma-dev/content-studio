"""Shared LLM + fact-check helpers for the topic writers (Kabhi Socha + Katha Kosh).

Why this exists: Gemini's free "Grounding with Google Search" quota runs out (HTTP 429 "exceeded your current quota"),
and from late Nov 2026 every grounded call failed, so no new topic passed the fact-check and the Kabhi Socha queue ran dry.

Order of work, all free:
  1. Gemini + Google Search (best). After the first quota 429 it is switched off for the rest of the run,
     so we don't burn 4 models x 30 tries on a dead quota.
  2. Evidence check: pull the matching English + Hindi Wikipedia articles (free, no key) and ask an LLM to confirm
     every claim USING ONLY that text. Anything the evidence doesn't state is rejected.
LLM for writing / judging: Gemini (no search) first, then Cloudflare Workers AI (CF_ACCOUNT_ID / CF_API_TOKEN) as backup.
"""
import json, os, re, sys, time
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kk.gem import models

API = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}"
CF_MODEL = os.environ.get("KK_LLM_MODEL", "@cf/meta/llama-3.3-70b-instruct-fp8-fast")
UA = {"User-Agent": "KathaKoshBot/1.0 (automated fact-check; github actions)"}
_dead = {"search": False, "gemini": False}


def first_json(txt):
    """First complete JSON object in a reply (grounded answers often add text or a 2nd object after it)."""
    txt = re.sub(r"```(?:json)?", "", txt or "")
    dec, i = json.JSONDecoder(), txt.find("{")
    while i != -1:
        try:
            return dec.raw_decode(txt, i)[0]
        except ValueError:
            i = txt.find("{", i + 1)
    raise ValueError("no JSON object in reply")


def gemini(prompt, *, search=False, temp=0.9, timeout=60):
    key = os.environ.get("GEMINI_API_KEY")
    if not key or _dead["gemini"] or (search and _dead["search"]):
        return None
    body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": temp}}
    if search:
        body["tools"] = [{"google_search": {}}]
    else:
        body["generationConfig"]["responseMimeType"] = "application/json"
    quota_hits = 0
    for m in models():
        for _ in range(1):
            try:
                r = requests.post(API.format(m=m, k=key), json=body, timeout=timeout)
                if r.status_code == 429:
                    quota_hits += 1
                    print("   gemini", m, "429" + (" [search]" if search else ""))
                    if search and "quota" in r.text.lower():   # grounding quota gone: stop asking for it this run
                        _dead["search"] = True
                        print("   google-search grounding quota used up -> Wikipedia evidence check for the rest of this run")
                        return None
                    time.sleep(5); break
                if r.status_code in (500, 503): print("   gemini", m, r.status_code, "(busy, next model)"); time.sleep(5); break
                if not r.ok: print("   gemini", m, r.status_code, r.text[:300]); break
                cand = r.json()["candidates"][0]
                txt = "".join(p.get("text", "") for p in (cand.get("content") or {}).get("parts", []))
                if not txt.strip(): print("   gemini", m, "empty reply, finish:", cand.get("finishReason")); break
                return first_json(txt)
            except Exception as ex:
                print("   gemini error:", str(ex)[:120]); time.sleep(3)
    if not search and (quota_hits or os.environ.get("CF_API_TOKEN")):
        _dead["gemini"] = True   # every model busy / out of quota: don't keep waiting on it, Cloudflare for the rest of this run
        print("   gemini unavailable -> Cloudflare Workers AI for the rest of this run")
    return None


def cloudflare(prompt, *, temp=0.7):
    acc, tok = os.environ.get("CF_ACCOUNT_ID"), os.environ.get("CF_API_TOKEN")
    if not (acc and tok):
        return None
    try:
        r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{CF_MODEL}",
                          headers={"Authorization": f"Bearer {tok}"}, timeout=120,
                          json={"messages": [{"role": "system", "content": "Reply with one JSON object only."},
                                             {"role": "user", "content": prompt}], "max_tokens": 3000, "temperature": temp})
        if not r.ok: print("   cloudflare", r.status_code, r.text[:200]); return None
        res = r.json()["result"]["response"]
        return res if isinstance(res, dict) else first_json(res)
    except Exception as ex:
        print("   cloudflare error:", str(ex)[:120]); return None


def llm_json(prompt, *, temp=0.9):
    """Write/judge without search: Gemini first, Cloudflare Workers AI as free backup."""
    return gemini(prompt, temp=temp) or cloudflare(prompt, temp=min(temp, 0.7))


# ---------------------------------------------------------------- evidence (Wikipedia)
def _wget(base, params):
    for i in range(3):
        try:
            r = requests.get(base, headers=UA, timeout=20, params={**params, "format": "json", "maxlag": 5})
            if r.ok and r.headers.get("content-type", "").startswith("application/json"):
                return r.json()
            print("   wikipedia", r.status_code, re.sub(r"\s+", " ", r.text)[:120])
        except Exception as ex:
            print("   wikipedia error:", str(ex)[:100])
        time.sleep(3 * (i + 1))
    return {}


def _wiki(lang, query, n=2, chars=4000):
    base = f"https://{lang}.wikipedia.org/w/api.php"
    s = _wget(base, {"action": "query", "list": "search", "srsearch": query, "srlimit": n})
    titles = [h["title"] for h in s.get("query", {}).get("search", [])]
    if not titles: return []
    p = _wget(base, {"action": "query", "prop": "extracts", "explaintext": 1, "titles": "|".join(titles), "redirects": 1})
    return [(f"{lang}:{pg['title']}", pg.get("extract", "")[:chars]) for pg in p.get("query", {}).get("pages", {}).values()
            if pg.get("extract")]


def evidence(queries, langs=("en", "hi"), limit=16000):
    seen, out, size = set(), [], 0
    for q in [q for q in queries if q][:4]:
        for lang in langs:
            for title, txt in _wiki(lang, q):
                if title in seen: continue
                seen.add(title); out.append(f"### {title}\n{txt}"); size += len(txt)
                if size > limit: return "\n\n".join(out)
    return "\n\n".join(out)


JUDGE = """You are a strict fact-checker. Below is a short Hindi video script and EVIDENCE copied from Wikipedia.
{rules}
Use ONLY the evidence text, not your own memory. A claim is ok only if the evidence states it or directly implies it
(numbers, names and causes must match). If any factual claim is missing from the evidence, contradicted, exaggerated or a
popular myth, the script is NOT ok. Hooks, questions and the call-to-action are not claims.

SCRIPT:
{ep}

EVIDENCE:
{ev}

Reply JSON only: {{"ok": true}} or {{"ok": false, "issue": "<short reason, name the unsupported claim>"}}"""


def fact_check(ep_json, *, search_prompt, rules, queries):
    """ep_json: the script as a JSON string. Returns {"ok": bool, "issue": str, "via": str}."""
    fc = gemini(search_prompt, search=True, temp=0)
    if fc is not None:
        return {**fc, "via": "google-search"}
    ev = evidence(queries)
    if len(ev) < 400:
        return {"ok": False, "issue": "no Wikipedia evidence found for " + ", ".join(q for q in queries if q)[:120], "via": "wikipedia"}
    fc = llm_json(JUDGE.format(rules=rules, ep=ep_json, ev=ev), temp=0)
    if fc is None:
        return {"ok": False, "issue": "no answer from judge", "via": "wikipedia"}
    return {**fc, "via": "wikipedia"}
