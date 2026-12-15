# 6. Troubleshooting and hard-won lessons

| Symptom | Cause / fix |
|---|---|
| Crash with EEVEE, the compositor or Grease Pencil when headless | No GPU/Vulkan/EGL context in the container. Use Cycles only; outlines use the inverted hull, and grading runs in `post_grade.py` (PIL), not the compositor |
| Render very slow (about 1.5–2.7 min per 1080×1920 frame at 20 spp) | CPU-only. Settings tweaks (light tree, caustics, fast denoise) gave no gain. 2 workers via `render_parallel.py` give about 6% with identical pixels. The real fix is a GPU (`look.use_gpu()` picks it up automatically). Keep a speed change only if `bench_compare.py` SSIM ≥ 0.99 |
| Freestyle lines are slow | Freestyle is single-core, about 12 s per frame. V6+ characters use hulls instead |
| Two characters share colours unexpectedly | Same `mat_suffix`: the materials are cached by name in `core._M` |
| Face shows on the back of the head / missing | The face projects only where object y < −0.02 (front). The head must face −Y in its rest pose |
| Face not updating | The face cache is keyed on the state kwargs. Delete `$TOON3D_CACHE/faces` after editing `faceart.py` drawing code |
| Ink lines too thin or thick in a shot | Set `hybrid.set_ink_scale(k)` per shot (about 1.5 wide, 1.0 medium, 0.75 close) |
| Hand or tool misses its target | Run with `DRY=1` and print the world position of the tool tip against the target (see `TIPCHECK` in yard6). Fix the stand position and facing first; aiming the body at the target made the solver drift |
| Character looks pasted on | Check: one sun with `hybrid.set_sun(sun)`, contact shadows, feet z ≈ 0.08, cel `k` about 0.3 so shadows land, the same grade |
| Smoke "pops" | Looping puffs reset position at the wrap. Fade scale/alpha to 0 before the wrap (open item from V6) |
| `finish.py` exits 1 | Wrong size, fps or frame count, or a missing frame. Re-render the missing frames; never ship it |
| Trousers read as a skirt | Keep the seat plus separate pant legs (fixed in V6) |
| Overexposed vehicles | `toonify_all(k=0.2)`, not 0.3 |

Licensing notes:
- Segment Zero / codedshorts: film grammar only.
- EDStudio: PolyForm Noncommercial, so ideas only, no code.
- 4mJ0k3r/remotionshorts: no licence, so ideas only.
- Poly Haven / ambientCG are blocked by the container proxy; we generate our own textures in code.
