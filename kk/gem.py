"""Pick a Gemini model that this API key can actually use (Google retires model names often)."""
import os, re, functools
import requests


@functools.lru_cache(maxsize=1)
def models():
    pref = [m.strip() for m in os.environ.get("GEMINI_MODEL", "").split(",") if m.strip()]
    key = os.environ.get("GEMINI_API_KEY")
    found = []
    try:
        r = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={key}&pageSize=200", timeout=30)
        for m in r.json().get("models", []):
            n = m["name"].split("/")[-1]
            if "generateContent" not in m.get("supportedGenerationMethods", []): continue
            if not n.startswith("gemini-") or re.search(r"image|tts|live|audio|embed|thinking|exp|computer|robotics", n): continue
            found.append(n)
    except Exception as ex:
        print("   gemini model list error:", str(ex)[:120])

    def rank(n):
        v = re.search(r"gemini-(\d+(?:\.\d+)?)", n); v = float(v.group(1)) if v else 0
        return ("flash" in n, "lite" not in n, "preview" not in n, "latest" in n, v)
    found.sort(key=rank, reverse=True)
    out = pref + [n for n in found if n not in pref]
    print("   gemini models:", ", ".join(out[:3]) or "none")
    lite = [n for n in out if "lite" in n][:1]
    return tuple(dict.fromkeys(out[:3] + lite)) or ("gemini-flash-latest",)
