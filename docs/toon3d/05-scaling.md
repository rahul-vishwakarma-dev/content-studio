# 5. Scaling roadmap

Goal: many films and many channels (Tiger vs Tractor first, then more true-story cartoons) without rebuilding anything. Each item is additive and keeps rule 2: Petya stays pixel-identical.

## Phase A: grow the asset library (now)
| Step | What | Why |
|---|---|---|
| A1 | Promote the yard dressing from `productions/tiger_vs_tractor/scenes/yard6.py` into `studio/toon3d/dressing.py`: `rock`, `weed`, `blob` (puddles), `track_link`, `cloth`+`flutter`, crane, exhaust/dust pools, backdrop ring, cel clouds, `toonify_all`, `hull_tree` | Every film needs dense, living sets; today they are buried in one scene |
| A2 | `studio/toon3d/anim.py`: ease curves, `facing()`, walk-cycle generator, nod/breathe/blink helpers, the face-turn cheat as a function | Each scene re-implements them now |
| A3 | `studio/toon3d/sets/`: one module per reusable location (factory yard, trench, village street, office, sky/battlefield) that returns anchors (hero marks, camera marks) | New film = pick a set + dress it |
| A4 | `studio/toon3d/props/`: wrench, crates, barrels, tools, flags, vehicles (move `t34.py` and `tractor.py` in with a re-export shim) | One place to browse props |
| A5 | Approve presets one by one: render the lineup, get a yes, then mark them approved in Notion | Characters become reusable cast |

## Phase B: faster production
| Step | What |
|---|---|
| B1 | **GPU render.** `look.use_gpu()` already auto-detects. Run on Rahul's NVIDIA PC (Remote Control) or a rented GPU (needs approval). Expected minutes instead of about 3 h per 4.5 s. Google Colab route: [`studio/colab/`](../../studio/colab/README.md) |
| B2 | **Shot-list files.** `productions/<film>/shots.yaml` (time ranges, camera marks, lens, beats) read by a generic `director.py`, so most films need little Python |
| B3 | **Auto lip-sync.** Map ElevenLabs word/character timings to visemes (rest/M/A/E/O/U/F/L) in `studio/toon3d/lipsync.py`, feeding `set_face(mouth=...)` per frame |
| B4 | **Audio and edit.** Reuse `studio/scene25d` encode/captions or the Remotion edit for voice, bed, SFX and captions over the rendered frames |
| B5 | **Cheaper previews.** `PCT=25 SPP=8` animatic pass for the whole film before the full render (already supported by env vars) |

## Phase C: automation and safety
| Step | What |
|---|---|
| C1 | **Regression CI.** A GitHub workflow on `studio/toon3d/**` that renders `hybrid_test.py` + `lineup.py` at low res and compares against stored PNGs (PSNR > 40 dB), the same golden-frame rule as ARCHITECTURE.md |
| C2 | **Per-film workflow** `.github/workflows/<film>.yml` (manual dispatch only, own concurrency group) to render previews on GitHub runners |
| C3 | **Channel hook-up.** Once the new English cartoon channel has a cadence, add `channels/<channel>/` with posting, reusing the shared publishers |

## Conventions that keep it scalable
- The engine never imports a production. Productions import the engine through the `sys.path` line in the template.
- New behaviour goes behind a new function or an optional parameter whose default is the old behaviour.
- Every new reusable asset gets a line in the doc 4 tables or the README module table, plus a CHANGELOG entry.
- Big binaries (renders, MP4s) never go in git. They go in `out/` (ignored), project files or Releases.
