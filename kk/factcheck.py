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
CF_MODEL = os.environ.get("KK_FACT_MODEL", "@cf/openai/gpt-oss-120b")   # writes Hindi + reasons far better than llama-3.3
UA = {"User-Agent": "KathaKoshBot/1.0 (automated fact-check; github actions)"}
_dead = {"search": False, "gemini": False, "cf": False}
# Cloudflare's free 10,000 neurons/day are shared with the scene images, so cap what one run may spend on text.
CF_MAX_CALLS = int(os.environ.get("KK_FACT_CF_MAX_CALLS", "10"))
_cf_calls = [0]


def llm_available():
    cf = bool(os.environ.get("CF_API_TOKEN")) and not _dead["cf"] and _cf_calls[0] < CF_MAX_CALLS
    return cf or (bool(os.environ.get("GEMINI_API_KEY")) and not _dead["gemini"])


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


def _cf_text(res):
    if isinstance(res, dict) and "response" in res:
        return res["response"]
    if isinstance(res, dict) and res.get("choices"):
        return res["choices"][0]["message"].get("content") or ""
    if isinstance(res, dict) and res.get("output"):   # Responses API shape
        return "".join(c.get("text", "") for o in res["output"] if o.get("type") == "message" for c in o.get("content", []))
    return res if isinstance(res, str) else json.dumps(res)


def cloudflare(prompt, *, temp=0.7):
    acc, tok = os.environ.get("CF_ACCOUNT_ID"), os.environ.get("CF_API_TOKEN")
    if not (acc and tok) or _dead["cf"]:
        return None
    if _cf_calls[0] >= CF_MAX_CALLS:
        print(f"   cloudflare: {CF_MAX_CALLS} calls used this run, leaving the rest of the free allowance for images"); return None
    _cf_calls[0] += 1
    for _ in range(2):
        try:
            r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/{CF_MODEL}",
                              headers={"Authorization": f"Bearer {tok}"}, timeout=180,
                              json={"messages": [{"role": "system", "content": "Reply with one JSON object only, no other text."},
                                                 {"role": "user", "content": prompt}], "max_tokens": 6000, "temperature": temp})
            if r.status_code == 429 and "daily free allocation" in r.text:
                _dead["cf"] = True; print("   cloudflare daily free allowance used up -> no Cloudflare text for the rest of this run"); return None
            if not r.ok: print("   cloudflare", r.status_code, r.text[:200]); time.sleep(5); continue
            res = _cf_text(r.json().get("result"))
            return res if isinstance(res, dict) else first_json(res)
        except Exception as ex:
            print("   cloudflare error:", str(ex)[:120]); time.sleep(3)
    return None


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


def _page(lang, title, keys, chars=4500):
    """Article text via the normal /wiki/ page (CDN-cached, not the rate-limited API), best-matching paragraphs first."""
    from urllib.parse import quote
    try:
        r = requests.get(f"https://{lang}.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}", headers=UA, timeout=25)
        if r.status_code != 200: print("   wikipedia page", r.status_code, title); return None
    except Exception as ex:
        print("   wikipedia page error:", str(ex)[:100]); return None
    paras = []
    for m in re.finditer(r"<(p|li)\b[^>]*>(.*?)</\1>", r.text, re.S):
        t = re.sub(r"\[\d+\]|\[[a-z]\]", "", re.sub(r"<[^>]+>", "", m.group(2)))
        t = re.sub(r"\s+", " ", t.replace("&#160;", " ").replace("&amp;", "&")).strip()
        if len(t) > 60: paras.append(t)
    if not paras: return None
    score = lambda t: sum(k in t.lower() for k in keys)
    keep, size = [], 0
    for i in sorted(range(len(paras)), key=lambda i: (i > 0, -score(paras[i]), i)):   # lead paragraph, then most relevant
        if size > chars: break
        keep.append(i); size += len(paras[i])
    return "\n".join(paras[i] for i in sorted(keep))


def evidence(titles, claims_en="", limit=12000):
    keys = {w for w in re.findall(r"[a-z]{4,}", (claims_en or "").lower())} - {"that", "with", "this", "from", "they", "their", "which", "have"}
    out, seen = [], set()
    for t in [t for t in titles if t][:3]:
        txt = _page("en", t, keys)
        if not txt:   # title not exact: one search call to find it
            hits = _wget("https://en.wikipedia.org/w/api.php", {"action": "query", "list": "search", "srsearch": t, "srlimit": 1})
            hit = [h["title"] for h in hits.get("query", {}).get("search", [])]
            t = hit[0] if hit else t
            txt = _page("en", t, keys) if hit else None
        if txt and t not in seen:
            seen.add(t); out.append(f"### Wikipedia: {t}\n{txt}")
        time.sleep(1)
    return "\n\n".join(out)[:limit]


JUDGE = """You are a strict fact-checker. Below is a short Hindi video script and EVIDENCE copied from Wikipedia.
{rules}
Use ONLY the evidence text, not your own memory. A claim is ok only if the evidence states it or directly implies it
(numbers, names and causes must match). If any factual claim is missing from the evidence, contradicted, exaggerated or a
popular myth, the script is NOT ok. Not claims (ignore them): hook questions, the "most people think..." setup line, opinions
like "amazing", and the call-to-action. Approximate wording is fine when the meaning matches the evidence.

SCRIPT:
{ep}

EVIDENCE:
{ev}

Reply JSON only: {{"ok": true}} or {{"ok": false, "issue": "<short reason, name the unsupported claim>"}}"""


def _norm(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def quotes_ok(proof, ev):
    """Every claim must come with a sentence copied from the evidence; returns '' or the first bad quote."""
    if not proof: return "no proof quotes"
    n = _norm(ev)
    for p in proof:
        q = _norm(p.get("quote") if isinstance(p, dict) else p)
        if len(q) < 15 or q not in n: return f"quote not in evidence: {str(p)[:100]}"
    return ""


def fact_check(ep_json, *, search_prompt, rules, queries, claims_en="", ev=None):
    """ep_json: the script as a JSON string; queries: English Wikipedia titles. Returns {"ok", "issue", "via"}."""
    fc = gemini(search_prompt, search=True, temp=0)
    if fc is not None:
        return {**fc, "via": "google-search"}
    ev = ev or evidence(queries, claims_en)
    if len(ev) < 400:
        return {"ok": False, "issue": "no Wikipedia evidence found for " + ", ".join(q for q in queries if q)[:120], "via": "wikipedia"}
    fc = llm_json(JUDGE.format(rules=rules, ep=ep_json, ev=ev), temp=0)
    if fc is None:
        return {"ok": False, "issue": "no answer from judge", "via": "wikipedia"}
    return {**fc, "via": "wikipedia"}
