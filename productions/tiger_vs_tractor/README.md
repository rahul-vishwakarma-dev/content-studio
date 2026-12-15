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

## Episode 1 for the new English cartoon channel (~45 s): shot plan v1
The channel name is still pending (Big Head Tales proposed), so the CTA stays neutral until it is picked.
Script, sources and voice settings: `episode.json`. Voice: run the **"Animation · voice (ElevenLabs key 2)"** workflow (manual). It writes `voice/voice.mp3` + `voice/words.json`, and the word timings set the cut points.

| # | Line (beat) | Shot | Set / assets | Acting |
|---|---|---|---|---|
| 1 | "Germany's scariest tank… lost… to tractors." (hook, 0–3 s) | Low hero angle on the Tiger looming, then a whip-pan to a tiny tractor puttering past | Tiger I (new asset), tractor | Tank commander smug, then a double-take |
| 2 | "kill a T-34 from almost a mile away" | Wide: the 88 fires, tracer across a field, far T-34 hit | Field set, FX | Commander grin |
| 3 | "built like watches. Precise. Slow. Expensive." | German workshop: engineer polishing one bolt with a loupe; pocket-watch insert | Workshop (new), tools | Fussy, proud |
| 4 | "wheels overlapped… pulling off nine others" | Side close-up: wheels pop off one by one with counter 1–9 | Tiger wheels | Engineer exhausted, sweating |
| 5 | "mud could freeze between them solid" | Winter: Tiger stuck, ice crust over the wheels | Snow pass on the field set | Shivering, angry |
| 6 | "built T-34s in a tractor factory. Simple. Rough. Fast." | **Our V6 ChTZ yard**: Petya whacks a nut home (V6 hit beat), T-34s rolling out | Existing yard6 + Petya | Confident, wink |
| 7 | "about thirteen hundred… around eighty thousand" | Split screen: a short row of Tigers vs an endless line of T-34s; counters | Instanced tanks | — |
| 8 | "fixed with parts from the next wreck" | Petya pulls a road wheel off a wreck and hammers it on | Yard, wreck | Happy, thumbs-up |
| 9 | "A broken Tiger waited." | Engineer sitting on the stuck Tiger, snow falling, a clock ticking | Winter set | Sad, sigh |
| 10 | "The Tiger won the duels. The tractors won the war." | Pull back: the Tiger alone vs a horizon of T-34s and tractors | All | Petya salutes |
| 11 | "Who won, who lost, and why? Follow for more." | Channel end card with Petya | Logo (after the name is picked) | Wave |

New assets needed:
- Tiger I (toon3d, our own model);
- a German engineer/commander character spec (our own design: grey uniform, cap; **no Nazi symbols**);
- workshop set;
- winter pass;
- wreck variant of the T-34.

Approval gates: stills of shots 1, 4, 6 and 10 first, then a 4.5 s sample.
