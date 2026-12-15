# toon3d changelog

- **2026-12-15:** Engine created in the repo from the Tiger vs Tractor work (V3–V6).
  - `studio/toon3d`: data-driven character specs (Petya plus 4 experimental presets), hat styles (ushanka / cap / helmet / hair), face styles (moustache / brows / lashes), `paths.py` (no machine paths), `tools/finish.py` (ffprobe gate + QA), `tools/render_parallel.py`, `examples/lineup.py`.
  - `productions/_template`, `productions/tiger_vs_tractor`.
  - Docs in `docs/toon3d/`.
  - Verified: Petya pixel-identical to the V6 sample (max diff 1/255), finish.py reproduces the V6 QA, the yard6 dry run gives TIPCHECK 0.0.

## 2026-12-15 — Mangalyaan gate 1 (space kit, civilian cast)
- New `studio/toon3d/space.py`: `space_world()` star sky, `planet()` cel Mars/Earth (unit-direction textures, caps, Mars dark regions + cartoon craters, Earth clouds, atmosphere rim), `orbit_ring()` glowing ellipses (animate `bevel_factor_end`), `probe()` our own gold-foil orbiter (dish, solar wing, engine flame).
- `hybrid.py`: presets `asha` (lab coat, bun) and `dev` (shirt + tie, glasses); spec keys `outfit` ('tunic' | 'shirt' | 'labcoat'), `inner`, `tie`, `pen`; hair styles 'bun' / 'short' = skull shell cut by one plane (clean hairline); `set_emit(k)` dims the self-lit part for night/interior shots.
- `faceart.py`: `skin`, `nose_col`, `nose_hi`, `blush_col`, `glasses` (defaults keep Petya's cached faces).
- Petya regression after all changes: mean diff 0.014, max 1 (pixel-identical).
- Measured: room/space stills ~36-48 s per 1080x1920 frame at 20 spp on the 4-core CPU (yard was ~85 s).
