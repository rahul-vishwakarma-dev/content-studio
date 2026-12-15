# toon3d changelog

- **2026-12-15:** Engine created in the repo from the Tiger vs Tractor work (V3–V6).
  - `studio/toon3d`: data-driven character specs (Petya plus 4 experimental presets), hat styles (ushanka / cap / helmet / hair), face styles (moustache / brows / lashes), `paths.py` (no machine paths), `tools/finish.py` (ffprobe gate + QA), `tools/render_parallel.py`, `examples/lineup.py`.
  - `productions/_template`, `productions/tiger_vs_tractor`.
  - Docs in `docs/toon3d/`.
  - Verified: Petya pixel-identical to the V6 sample (max diff 1/255), finish.py reproduces the V6 QA, the yard6 dry run gives TIPCHECK 0.0.
