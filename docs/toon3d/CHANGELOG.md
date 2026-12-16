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

## 2026-12-15 — Mangalyaan full film pipeline
- `productions/mangalyaan/film.py`: one file per film = edit list (EDL timed to the voice) + sets (space, launch pad, night control room) + cast + per-shot acting + cameras; `still` / `shot` / `list` modes; shot renders are resumable.
- `assemble.py`: voice at 1.08x, cut points from `voice/words.json`, grade, word-group captions (current word yellow), shot overlays, our own numpy music bed ducked under the voice, `finish.py` verification, AAC mux.
- `render_all.sh`: renders every shot in order. Space shots ~32 s/frame, room ~45 s/frame on the 4-core CPU.
- Voice workflow can be started by pushing `voice/<film>`; it commits voice + `last_run_log.txt` back.
- Lesson: an ElevenLabs *key ID* is not a key (400 api_key_id_used_as_api_key); real keys start with `sk_`.

## 2026-12-16 — 1500s Europe costumes (dancing_plague)
- `hybrid.py` (additive only, Petya untouched): outfit `gown` (bodice with lacing, full skirt, optional `apron`), hats `coif` (linen cloth + band + back drape) and `beret` (flat cap over hair), presets `eu_woman`, `eu_woman2`, `eu_man`, `eu_man2`, `eu_musician`, `eu_council`. Includes the Egypt `kilt`/`dress` parts from tomb_builder_sick_notes.
- Set pieces in `productions/dancing_plague/film.py` worth moving to `studio/toon3d/sets/` later: `house()` (half-timbered), `spire()`, `bunting()`, `well()`, `barrel()`, `tree()`, wooden stage, hilltop chapel.
- Lesson: a raised arm at shoulder Z ±20° hides behind the big head from the front; use Z ±55-65° for waves and dancing arms.
