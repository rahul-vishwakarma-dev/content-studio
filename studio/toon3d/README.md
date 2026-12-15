# toon3d: hybrid 2.5D cartoon engine (Blender + Cycles, code only)

This is the shared engine behind our "4.5D" films. It mixes **illustrated 2D cartoon characters** with **rich 3D worlds**:
- The characters have drawn faces, an ink outline, stick limbs and graphic costumes.
- The worlds are dimensional 3D dioramas.

The engine is channel-agnostic, and every film lives in `productions/<film>/` on top of it.

> **Full bible: [`docs/toon3d/`](../../docs/toon3d/README.md)** (how to use, architecture, making a film, characters, scaling, troubleshooting).
>
> **Before you touch any animation asset**, read the Notion page *"Tadka Byte — Master Visual Style & Animation Production Bible"* (Content Studio → Art Style).
> It holds the locked art direction, the approval gates and the QA checklist. Never restart the art direction; refine it.

## Setup (once per machine)
Use Python 3.13, because bpy 5.3 needs it. Blender itself is not needed: `bpy` is the full Blender as a pip module.
```
python3.13 -m venv ~/bpyenv && ~/bpyenv/bin/pip install -r studio/toon3d/requirements.txt
sudo apt-get install -y ffmpeg fonts-dejavu-core      # encode + QA
```
GPU:
- `look.use_gpu()` auto-detects CUDA, OptiX or HIP and falls back to CPU.
- On CPU, a 1080×1920 frame at 20 samples takes about 1.5–2.7 minutes, so a 4.5 s shot takes about 3 hours.
- A GPU cuts this to minutes.

## Run it
| What | Command |
|---|---|
| Character catalogue / smoke test | `~/bpyenv/bin/python studio/toon3d/examples/lineup.py` (fast: `SPP=12 PCT=50`) |
| Face expression + viseme sheet | `python3 studio/toon3d/faceart.py` |
| One frame of a film | `~/bpyenv/bin/python productions/<film>/scene.py still 45` |
| Frame range | `~/bpyenv/bin/python productions/<film>/scene.py frames 0 135` |
| Range on N workers | `BPY=~/bpyenv/bin/python python3 studio/toon3d/tools/render_parallel.py productions/<film>/scene.py 0 135 2` |
| Grade + MP4 + FFprobe + QA + contact sheet (+ side-by-side) | `python3 studio/toon3d/tools/finish.py <frames_dir> <out.mp4> --cuts 45,90 [--ref ref.mp4 --pairs 2.0:0.5]` |
| Speed change without quality loss? | `python3 studio/toon3d/tools/bench_compare.py a.png b.png` (keep only if SSIM ≥ 0.99) |

Environment variables:
- `SPP`: samples.
- `PCT`: resolution %.
- `OUTDIR`: frame folder.
- `THREADS`
- `DRY=1`: no render, just the logic and diagnostics.
- `TOON3D_OUT`: output root, default `out/toon3d/`, which is git-ignored.
- `TOON3D_CACHE`: the face-image cache.

`finish.py` exits non-zero unless the file is exactly H.264, 1080×1920, 30/1 fps, with every frame present. Never ship a file it rejected, and never call a low-res preview final.

## Start a new film
1. `cp -r productions/_template productions/<film>`. The template is a complete runnable 3-shot, 4.5 s scene in five steps: world → characters → acting timeline → shots → render.
2. **Characters are data.** Pick a preset from `hybrid.CHARACTERS` (`petya`, `mechanic`, `commander`, `engineer`, `villager`), or make one:
   `dict(hybrid.PETYA, id='nina', mat_suffix='_nina', jacket='#8a3a6a', hat='none', hat_main='#2a1a14', face=dict(moustache='none', lashes=True))`.
3. **World** layers: foreground props, the action zone, and a far backdrop with haze. Reuse `env.factory`, `env.yard_ground`, the vehicles in `t34.py` / `tractor.py`, and the yard dressing in `productions/tiger_vs_tractor/scenes/yard6.py`.
4. **Acting:** `state(t)` returns a pose, a face and hands for each beat. Every action goes anticipation → action → contact → reaction → settle, and the expression changes on every beat.
5. **Shots:** `shot(t)`, 2–3 purposeful shots per 4.5 s, one lens per shot, camera always moving, ink scale set per shot.
6. Then pass the approval gates: stills → 4.5 s sample → full film.

## What is in the engine
| Module | Contents |
|---|---|
| `hybrid.py` | **Characters (V6 grammar).**<br>- `character(name, loc, rot_z, spec)` and `petya()`.<br>- Specs: `PETYA`, `CHARACTERS`.<br>- Hats: ushanka / cap / helmet / hair.<br>- 3 hand shapes (fist / open / thumb): `hand()`.<br>- `pose()`, `blend()`, `set_face()`.<br>- 2-band cel material `cel()`, inverted-hull ink `hull()`, `set_ink_scale()`.<br>- Face-turn cheat: see `yard6.apply`. |
| `faceart.py` | **Drawn faces.**<br>- 8 expressions (`EXPR`) and 8 lip-sync visemes (`VISEMES`).<br>- Blink, wink and gaze.<br>- Per-character style: `moustache` (walrus / thin / none), `brow_col`, `lashes`.<br>- Images are cached by state. |
| `look.py` | `setup()` (Cycles, sun, sky, exposure), `camera()` / `aim()` with depth of field, `render()`, `use_gpu()` |
| `core.py` | Geometry helpers (box, cyl, sphere, prism, lofts, bevel), procedural materials (paint, metal, wood, brick, glass, decals), GLB export |
| `toon.py` | Toon materials, lathe / tube / ball / sweep builders, V4/V5 character `engineer()` (kept for history), wrench prop |
| `env.py` | Factory hall, yard ground with ruts and puddles, mud |
| `t34.py`, `tractor.py` | Vehicles: T-34/76 and a Stalinets tractor |
| `tools/` | `render_parallel.py`, `finish.py`, `post_grade.py` (bloom + vignette), `bench_compare.py` (SSIM) |
| `examples/lineup.py` | Renders every character preset: catalogue and smoke test |

## Rules (from the Bible)
- No photoreal humans, no generic low-poly game look, no flat 2D cut-outs pasted on backgrounds.
- All assets are original code. Reference films are studied for film grammar only.
- Non-commercial or unlicensed code (EDStudio, 4mJ0k3r/remotionshorts) is ideas only, never copied.
- Grease Pencil crashes headless (it needs a GPU context), so outlines use the inverted hull.
- Changes to shared engine code must not change an approved character's look. Check with a before/after render; Petya must stay pixel-identical.
