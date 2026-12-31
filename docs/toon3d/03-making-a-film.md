# 3. Making a film, step by step

The pipeline is **Script → Voice → Shot planning → Still frames → Animatic → Final 3D animation → Sound design → QA → Export.**
Rahul approves at two gates: the **stills** and the **4.5 s sample**.

## 0. Setup (once per machine)
```
python3.13 -m venv ~/bpyenv
~/bpyenv/bin/pip install -r studio/toon3d/requirements.txt     # bpy 5.3.1, numpy, pillow
sudo apt-get install -y ffmpeg fonts-dejavu-core
SPP=12 PCT=50 ~/bpyenv/bin/python studio/toon3d/examples/lineup.py   # must render out/toon3d/engine_checks/character_lineup.png
```

## 1. Script and voice
- Check every fact against a source. Keep the facts table in the film's README.
- Shorts run 30–60 s, with the hook in the first 1–2 seconds.
- Voice: Big Head Tales uses the free Kokoro voice `am_fenrir` (`studio/voice/kokoro_en.py`), made by the "Animation · voice" workflow. Any other film uses ElevenLabs with the voice set in `episode.json`, only on `ELEVENLABS_API_KEY_2`. **Ask before spending credits.**
- Keep the word timings (`voice/words.json`). They drive cuts and lip-sync; see 05-scaling for the planned auto lip-sync.

## 2. Shot plan
- Write a table in `productions/<film>/README.md`: shot, time range, camera (lens, height, move), action beats, expressions, props.
- Plan 2–3 purposeful shots per 4.5 s. Each beat: anticipation → action → contact → reaction → settle.

## 3. Build the film folder
```
cp -r productions/_template productions/<film>
```
Then edit `scene.py`:
1. **World:** reuse `env.factory`, `env.yard_ground`, the vehicles, and dressing ideas from `productions/tiger_vs_tractor/scenes/yard6.py` (rocks, weeds, puddles, crane, flags, smoke, backdrop ring). Fill all three depth layers.
2. **Cast:** `hybrid.character('name', loc, rot_z, spec)` with a preset or your own spec. See doc 4.
3. **Acting:** in `state(t)`, give each beat its pose, face and hands.
4. **Directing:** in `shot(t)`, set the camera, lens, f-stop and ink scale per shot.

## 4. Stills (gate 1)
```
SPP=8 PCT=25 ~/bpyenv/bin/python productions/<film>/scene.py still 45     # seconds per frame: compose and iterate
SPP=20 ~/bpyenv/bin/python productions/<film>/scene.py list 20,60,110     # full-res key stills for review
DRY=1 ~/bpyenv/bin/python productions/<film>/scene.py list 57            # logic + contact diagnostics only
```
Send the key stills with an honest self-review that scores character, world, integration, expressions, props, camera and life.
**Wait for approval.**

## 5. The 4.5 s sample (gate 2)
```
BPY=~/bpyenv/bin/python python3 studio/toon3d/tools/render_parallel.py productions/<film>/scene.py 0 135 2
python3 studio/toon3d/tools/finish.py out/toon3d/<film>/frames out/toon3d/<film>/<film>_sample_1080x1920_30fps.mp4 \
        --cuts 45,90 [--ref reference.mp4 --pairs 2.0:0.5,9.0:1.95]
```
`finish.py` must print `OK`. Deliver the MP4 with:
- the contact sheet;
- the side-by-side;
- the QA json;
- the self-review.

**Wait for approval.**

## 6. Full film
- Render shot by shot, in order. Re-run `finish.py` per shot, then once on the whole film.
- Lay voice, music bed and SFX in the edit step. Voice sits about 11 dB over the bed, at −14 LUFS.
- Report the final ffprobe line in the delivery message.

## 7. After delivery
- Add a dated line to `docs/toon3d/CHANGELOG.md` if the engine changed.
- Add lessons to the Notion Bible's changelog.
- If you made a reusable asset (prop, set piece, preset), move it into `studio/toon3d/`. See 05-scaling.
