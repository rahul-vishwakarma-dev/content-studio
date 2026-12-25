# Kabhi Socha?

Hindi curiosity Shorts about everyday things. Every new post since 24 Dec 2026 is a **3D cutaway film** (approved by Rahul, 23 Dec 2026).

- **Slots:** 2 PM and 8 PM IST since 25 Dec 2026, in `plan.json` with the film order. Each slot takes the next film that is ready in R2; if none is ready, the slot stays empty.
- **Posting:** `.github/workflows` job "Kabhi Socha" runs every 4 hours, uploads films up to 20 h ahead with our own YouTube access (`kk/youtube.py`; YouTube makes them public at their time) and records them in `state.json`.
- **A new film:** add `episodes/ks3d_<name>.json` and `productions/ks3d_<name>/` (`script.json`, voice, `film.py`), then put `ks3d_<name>` in `plan.json`.
- **Scenes:** `film.py` uses the shared kit `studio/cutaway3d/props.py` (people, animals, cars, fingers, arrows, bolts). Captions sit at 74% of the height and badges at 17%, so keep signs in the scene away from both.
- **Render:** GitHub only. Workflow "Kabhi Socha 3D · render" with `mode=sheet` makes 14 small check stills; look at them, fix, then `mode=film` makes the film and thumbnail and stores them in R2. A film takes about 8 runner jobs of 20 to 60 minutes.
- **How the look works:** `docs/video-types/kabhi-socha-3d-cutaway.md`.

## Retired: the photo method (20 Nov to 23 Dec 2026)

Hindi curiosity explainers on everyday things ("बिस्किट में छेद क्यों होते हैं?"). 40s, 1080x1920, 30fps.

1. **Script** (~40s Hindi): hook "कभी सोचा है?" + question → cause → what goes wrong without it → the fix → payoff + real name of the thing → relatable line → CTA "फॉलो करो, कभी सोचा!". Fact-check every claim.
2. **Voice**: ElevenLabs Viraj `3AMU7jXQuQa3oRvRqUmb`, eleven_multilingual_v2 (~530 credits / 40s).
3. **Word timing**: silencedetect on the VO → chunks → words spread by length (`word_timing.py` → plan.json → captions.json, 3 words per caption).
4. **Images**: 8–9 photoreal 9:16 scenes via Cloudflare FLUX (free) — `tools/gen_images.py` + `.github/workflows/ks_images.yml` (prompts in `tools/ks_biscuit.json`, style suffix adds "ultra realistic cinematic photograph…"). Do NOT use ElevenLabs images (~800 credits each).
5. **Edit in Remotion** (`remotion/src/Video.tsx`): one photo per shot with slow zoom/pan, zoom-blur + flash on every cut, shake on impact words, vignette + top/bottom gradient, yellow progress bar, brand pill, big bold Hindi captions (Noto Sans Devanagari, black stroke, key words yellow, spring pop per word), badges / glass chips / rings / arrows / serif title for key reveals, end card with logo + "फॉलो करो".
6. **Sound** (`sound_mix.py`): warm pluck + soft kick bed (drops out in the "problem" beat), whoosh on every cut, impact on punch words, riser into the reveal, pops on chips; voice ~11 dB above bed; loudnorm −14 LUFS.
7. **Render**: `npx remotion render src/index.ts Short out.mp4 --concurrency=2 --crf=20` (~5 min). Public assets: img/*.jpg, mix.wav, icon.png, fonts.

Not this: Three.js/WebGL 3D in a GPU-less sandbox (1 hour render, toy look — rejected).
