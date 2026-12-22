"""Stills check for a film in prep, run on a GitHub runner (never in Claude's cloud).
    python channels/big_head_tales/stills.py <film> [shot ...]
Renders each shot at 35% and 85% of its length (SPP 8, 25% size), then writes a contact sheet to
productions/<film>/review/stills_sheet.jpg (shot + time on every tile). The workflow commits the sheet back to the branch.
If productions/<film>/thumb.json exists ({"shot": "05", "t": 2.1, "lines": ["LINE ONE", "LINE TWO"], "badge": "TRUE STORY"}),
it also renders that frame at full size and writes productions/<film>/thumbnail.jpg with tools/bht_thumb.py."""
import json
import glob, os, subprocess, sys
from PIL import Image, ImageDraw

REPO = os.environ.get("BHT_REPO", os.getcwd())
film = sys.argv[1]; want = sys.argv[2:]
fp = os.path.join(REPO, "productions", film, "film.py")
lst = subprocess.run([sys.executable, fp, "list"], capture_output=True, text=True, check=True).stdout
shots = []
for line in lst.splitlines():
    p = line.split()
    if len(p) > 3 and p[2].endswith("s") and (not want or p[0] in want):
        shots.append((p[0], float(p[2][:-1])))
env = dict(os.environ, SPP="8", PCT="25")
fails = []
for sh, d in shots:
    r = subprocess.run([sys.executable, fp, "still", sh, str(round(d * 0.35, 2)), str(round(d * 0.85, 2))], env=env, capture_output=True, text=True)
    if r.returncode:
        fails.append(sh); print(f"shot {sh} FAILED\n" + (r.stdout + r.stderr)[-3000:])
    else:
        print(f"shot {sh} ok")
out = os.path.join(REPO, "out", "toon3d", film, "stills")
fs = sorted(glob.glob(os.path.join(out, "*.png")))
ims = [Image.open(f).convert("RGB").resize((270, 480)) for f in fs]
cols = 6; rows = max(1, (len(ims) + cols - 1) // cols)
sheet = Image.new("RGB", (cols * 270, rows * 500), (30, 30, 30)); d = ImageDraw.Draw(sheet)
for i, (im, f) in enumerate(zip(ims, fs)):
    x, y = (i % cols) * 270, (i // cols) * 500
    sheet.paste(im, (x, y + 20)); d.text((x + 4, y + 4), os.path.basename(f), fill=(255, 255, 0))
rv = os.path.join(REPO, "productions", film, "review"); os.makedirs(rv, exist_ok=True)
sheet.save(os.path.join(rv, "stills_sheet.jpg"), quality=82)
open(os.path.join(rv, "stills_log.txt"), "w").write(lst + ("\nFAILED: " + " ".join(fails) if fails else "\nall shots ok") + "\n")
print("sheet", len(ims), "tiles;", "failed:", fails or "none")
tj = os.path.join(REPO, "productions", film, "thumb.json")
if os.path.exists(tj) and (not want or "thumb" in want or json.load(open(tj))["shot"] in want):
    th = json.load(open(tj)); before = set(glob.glob(os.path.join(out, "*.png")))
    subprocess.run([sys.executable, fp, "still", th["shot"], str(th["t"])], env=dict(os.environ, SPP="16", PCT="100"), check=True)
    new = sorted(set(glob.glob(os.path.join(out, "*.png"))) - before, key=os.path.getmtime) or sorted(before, key=os.path.getmtime)
    subprocess.run([sys.executable, os.path.join(REPO, "studio", "toon3d", "tools", "bht_thumb.py"), film, new[-1], *th["lines"][:2]]
                   + ([th["badge"]] if th.get("badge") else []), check=True)
    print("thumbnail written")
