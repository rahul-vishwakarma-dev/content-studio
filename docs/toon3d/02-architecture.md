# 2. Architecture

```
studio/toon3d/                  shared engine (channel-agnostic, never imports a production)
  paths.py                      ENGINE / REPO / out_dir() / CACHE   (env TOON3D_OUT, TOON3D_CACHE)
  core.py                       bpy helpers: reset, empty, box, cyl, sphere, prism, lofts, bevel; procedural materials
                                (paint, metal, wood, brick, glass, decal_text, star); _M material cache; export_glb
  look.py                       setup() Cycles + sun + sky + AgX, use_gpu(), camera(), aim(), render()
  toon.py                       toon() material, lathe/tube/ball/sweep builders, V4/V5 character (history), wrench, freestyle
  hybrid.py                     V6 characters: specs, character(), hats, hands, pose/blend, set_face, cel(), hull()
  faceart.py                    2D face drawing (PIL): expressions, visemes, blink/wink/gaze, styles, cache
  env.py                        factory hall, yard ground with ruts and puddles, mud
  t34.py, tractor.py            vehicles
  tools/                        render_parallel.py, finish.py, post_grade.py, bench_compare.py
  examples/lineup.py            character catalogue / smoke test
productions/<film>/             one folder per film: scenes, tests, README (shot list, facts, status)
productions/_template/scene.py  the contract every film follows
docs/toon3d/                    this bible
```

## The film contract (every scene file)
A scene is one Python script that Blender runs headless. It builds everything from nothing each time (`reset()`), so it is deterministic.
```
setup  -> look.setup(samples, sun...)              render settings, sky, sun (+ hybrid.set_sun)
world  -> sets, props, dressing, FX pools          built once
cast   -> hybrid.character(name, loc, rot, spec)   one rig dict per character
state(t) -> pose dict, face kwargs, hands, root    pure function of time: the acting
apply(t) -> pose(), set_face(), hand(), FX         writes state into the scene
shot(t)  -> camera position/look/lens/f-stop/ink   pure function of time: the directing
loop   -> for f in frames: apply, shot, frame_set, render PNG
```
Command-line modes are `still <f>`, `frames <f0> <f1>` and `list a,b,c`.
- `DRY=1` skips the render but runs the logic and prints diagnostics.
- `SPP` sets samples, `PCT` the resolution %, `OUTDIR` the frame folder and `THREADS` the thread count.

## How the hybrid character works
- **Rig:** a tree of empties (`hips → spine → neck → head`, `shoulder/elbow/wrist.L/R`, `hip/knee/ankle.L/R`). Pose = Euler degrees per joint.
  - Convention: on arms and legs, +X rotation swings the limb **back**.
  - With the arm forward, the wrist's local −Y points up (used for the thumbs-up).
  - `blend(A, B, k)` lerps two poses.
- **Face:**
  - `faceart.face()` draws a 1024² RGBA face in head units: radius 1, x/z in [−1, 1].
  - `cel(..., face=scale)` projects it planar onto the front of the head sphere through object coordinates, only where y < −0.02 (front half).
  - `set_face(R, **state)` swaps the image node. Images are cached on disk by an md5 of the state, so each expression is drawn once.
- **Face-turn cheat:** in 3/4 views the head sphere turns up to ±35° (55% of the camera angle) so the features slide toward camera. This is a classic 2D-cel convention; see `yard6.apply`.
- **Cel material:** emission of colour × smoothstep(N·sun), about 70%, mixed with diffuse principled, about 30%. Cast shadows still land, and the band follows the real sun.
- **Ink:**
  - The inverted hull is a Solidify modifier with flipped normals and offset 1, using the `ink_hull` material.
  - That material is black emission on back faces for camera rays only, and transparent otherwise, so it never shadows.
  - `set_ink_scale(k)` rescales every hull per shot.
- **Materials are cached by name in `core._M`.** Two characters with different colours need different `mat_suffix` values, or they will share materials.

## Finishing pipeline
```
frames/*.png -> post_grade (quarter-res bloom + vignette + mid lift) -> x264 crf 16 yuv420p faststart
             -> ffprobe gate (h264, WxH, fps, frame count) -> QA (frozen frames, biggest jumps, luma steps)
             -> contact sheet (8 frames) -> optional side-by-side vs reference -> <out>_qa.json
```
