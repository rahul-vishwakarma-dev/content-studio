"""Download the CC0 assets the scenes use from Poly Haven (https://polyhaven.com, all CC0: free for any use, no credit needed).
Assets are not committed to git; run this once (CI does it too). Usage: python studio3d/tools/fetch_assets.py"""
import json, os, sys, urllib.request

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "assets")
CATALOG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "catalog.json")
UA = {"User-Agent": "kathakosh-studio3d/1.0"}


def get(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())


def files(asset):
    with urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{asset}", headers=UA), timeout=60) as r:
        return json.load(r)


def main():
    cat = json.load(open(CATALOG))
    for a in cat["models"]:
        g = files(a["id"])["gltf"][a.get("res", "1k")]["gltf"]
        base = os.path.join(OUT, "models", a["id"])
        get(g["url"], os.path.join(base, a["id"] + ".gltf"))
        for rel, inc in g["include"].items():
            get(inc["url"], os.path.join(base, rel))
        print("model", a["id"])
    for t in cat["textures"]:
        f = files(t["id"])
        for m in t["maps"]:   # Diffuse, nor_gl, Rough, AO, arm, Displacement
            u = f[m][t.get("res", "1k")]["jpg"]["url"]
            get(u, os.path.join(OUT, "textures", t["id"], f"{m}.jpg"))
        print("texture", t["id"])
    for h in cat["hdris"]:
        u = files(h["id"])["hdri"][h.get("res", "2k")]["hdr"]["url"]
        get(u, os.path.join(OUT, "hdri", h["id"] + ".hdr"))
        print("hdri", h["id"])


if __name__ == "__main__":
    sys.exit(main())
