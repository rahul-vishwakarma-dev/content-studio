"""Render a whole Big Head Tales film on a Colab GPU (first choice since 22 Dec 2026; GitHub runners are the fallback).
    FILM=<id> BHT_REPO=<checkout of the film commit> CTL=<checkout of main> python colab_render.py
Builds a studio/colab job for every shot of the film (SPP 4, GPU picked by look.use_gpu()), runs it with
studio/colab/run_job.py, and brings the frames back as quality-95 JPEGs (a 60 s film as PNG is ~8 GB, too big to
download), turned back into PNG at out/toon3d/<id>/frames/<shot>/NNNN.png for the normal finish step.
Exits non-zero if Colab fails or any frame is missing, so the workflow falls back to the GitHub runners."""
import glob, json, os, shutil, subprocess, sys
from PIL import Image

FILM = os.environ["FILM"]; REPO = os.environ.get("BHT_REPO", os.getcwd()); CTL = os.environ.get("CTL", REPO)
MAX_MIN = int(os.environ.get("COLAB_MAX_MIN", 170))
# film branches made before 22 Dec carry an old look.py (denoise on the CPU: ~24 s a frame on Colab): use main's
shutil.copy(os.path.join(CTL, "studio", "toon3d", "look.py"), os.path.join(REPO, "studio", "toon3d", "look.py"))
lst = subprocess.run([sys.executable, f"{REPO}/productions/{FILM}/film.py", "list"], capture_output=True, text=True, check=True).stdout
shots = [(p[0], int(p[3][:-1])) for p in (l.split() for l in lst.splitlines()) if len(p) > 3 and p[2].endswith("s") and p[3].endswith("f")]
total = sum(n for _, n in shots)
print(f"{FILM}: {len(shots)} shots, {total} frames -> Colab", flush=True)
to_jpg = ("python -c \"import glob,os;from PIL import Image\n"
          f"for p in sorted(glob.glob('out/toon3d/{FILM}/frames/*/*.png')):\n"
          " q=p.replace('out/toon3d/','colab_frames/').replace('.png','.jpg');os.makedirs(os.path.dirname(q),exist_ok=True)\n"
          " Image.open(p).convert('RGB').save(q,quality=95,subsampling=0)\"")
job = {
    "about": f"Big Head Tales film {FILM}: every shot at SPP 4",
    "gpu": ["L4", "T4"], "max_minutes": MAX_MIN, "setup": "toon3d",
    "include": ["studio", "fonts", f"productions/{FILM}"], "env": {"SPP": "4"},
    "commands": [f"for s in {' '.join(s for s, _ in shots)}; do echo \"== shot $s $(date +%T)\"; "
                 f"python productions/{FILM}/film.py shot $s 2>&1 | grep -E '^FRAME|Error|Traceback' | tail -n 1; done",
                 to_jpg],
    "outputs": ["colab_frames"],
}
json.dump(job, open(f"{REPO}/colab_job.json", "w"), indent=1)
r = subprocess.run([sys.executable, "-u", f"{CTL}/studio/colab/run_job.py", f"{REPO}/colab_job.json"], cwd=REPO,
                   env=dict(os.environ, COLAB_REPO=REPO))
if r.returncode: raise SystemExit("Colab job failed: the GitHub runners take over")
got, missing = 0, []
for s, n in shots:
    d = f"{REPO}/out/toon3d/{FILM}/frames/{s}"; os.makedirs(d, exist_ok=True)
    for f in range(n):
        j = f"{REPO}/colab_out/colab_frames/{FILM}/frames/{s}/{f:04d}.jpg"
        if os.path.exists(j): Image.open(j).save(f"{d}/{f:04d}.png", compress_level=1); got += 1
        else: missing.append(f"{s}/{f:04d}")
print(f"frames back from Colab: {got}/{total}", flush=True)
if missing: raise SystemExit(f"{len(missing)} frames missing (first: {missing[:5]}): the GitHub runners take over")
