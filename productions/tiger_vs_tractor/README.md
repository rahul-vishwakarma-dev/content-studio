# Tiger vs Tractor (first toon3d film)

Story: the Segment-Zero-style "Why did the Tiger lose to a tractor?" retelling, made with our own characters and code.
Status (15 Dec 2026):
- The V6 hybrid 4.5 s sample is waiting for approval.
- **No full film until it is approved.**

| Folder | What |
|---|---|
| `scenes/yard6.py` | **V6 (latest):** hybrid Petya in the dense ChTZ yard, 3 shots in 4.5 s (walk-in wide → wrench hit on the idler nut → close-up thumbs-up + wink). It reuses the world from `toon_yard5.py` (everything above its Petya section). |
| `scenes/toon_yard5.py` | V5 refined cartoon yard (locked palette and identity), V4/V5 character from `toon.py` |
| `scenes/toon_yard.py`, `turnaround.py`, `test_toon.py` | V4 cartoon stills and turnaround |
| `tests/hybrid_test.py` | V6 character, 4 views (regression render for Petya) |
| `legacy_v3/` | V3 realistic diorama (rejected 14 Dec 2026): kept for history only, never reuse the look |

## Re-make the V6 sample
```
BPY=~/bpyenv/bin/python python3 studio/toon3d/tools/render_parallel.py productions/tiger_vs_tractor/scenes/yard6.py 0 135 2
python3 studio/toon3d/tools/finish.py out/toon3d/tiger_vs_tractor/frames6 out/toon3d/tiger_vs_tractor/v6_hybrid_1080x1920_30fps.mp4 \
        --cuts 45,90 --ref <hook_720.mp4> --pairs 2.0:0.5,9.0:1.95,12.5:4.0
```
- The `DRY=1` mode prints `TIPCHECK` at frame 57: the wrench-tip-to-nut distance, which must be 0.0.
- It also prints `FEET`: foot height, about 0.08 when standing.
- Shot timings: S1 0–1.5 s, S2 1.5–3.0 s, S3 3.0–4.5 s.
- Cuts land at frames 45 and 90, and the hit at frame 57.

Reference clip and delivered files are in the project files under `tiger-vs-tractor/` (`reference/hook_720.mp4`, `v6_hybrid/`).

Next pass, from the V6 self-review:
- painted ground density;
- golden-hour grade and haze;
- card smoke without the loop pop;
- outline taper;
- finger hands;
- an overhead establishing shot.
