# Type 4 · Katha Kosh: Illustrated 2D Mythological Storybook Format

**Status: APPROVED and LIVE.** Since 22 Dec 2026 every Katha Kosh post on every platform uses this look (Rahul's rule). Never post an old-look film. Two posts a day, 9 AM and 7 PM IST.
Notion: [04 — Katha Kosh: Illustrated 2D Mythological Storybook Format](https://app.notion.com/p/43e75ba8649e8134987bf96ab7a05f6e). Last reviewed: 23 Dec 2026.

![Reference: tall YouTube thumbnail](reference/type4_katha-kosh-storybook.jpg) ![Thread rule: thin black threads, never bars](reference/type4_threads.jpg)

Reference film: branch [`render/t4_n01_pippalada_shani`](https://github.com/rahul-vishwakarma-dev/content-studio/tree/render/t4_n01_pippalada_shani) (`film.mp4`).

Labels used here: **APPROVED**, **EXPERIMENTAL**, **NOT APPROVED**, **DEPRECATED**, **UNKNOWN** (needs validation).

## 1. Format overview
Hand-inked 2D cut-out characters act inside softly painted, layered, lamp-lit scenes, like an old illustrated storybook that has come alive. Engine: `studio/storybook2d/` (Canvas 2D in headless Chromium). No Blender, no AI images.

It must never become photoreal 3D, generic low-poly, anime, flat PowerPoint-style slides, static PNGs over a background, or the Big Head Tales V6 2.5D/3D diorama. It is also not Type 1: do not reuse `katha-puppet/` characters, backdrops or framing.

## 2. Audience and purpose
Hindi-speaking viewers of Katha Kosh (Instagram, YouTube Shorts, Telegram) who like rare stories from the Puranas, Ramayana and Mahabharata. Purpose: replace the old look, whose opening seconds lost about half the Instagram viewers. First sign, 23 Dec 2026: the Pippalada reel had 1,414 Instagram views in under 6 hours and 26.6% skipped it; old-look reels had 129 to 232 views and 41 to 50% skipped. The other new-look reel, posted late at night with loud music, had 397 views and 59.8% skipped. Two reels are too few to be sure, and YouTube shows no proof yet.

## 3. Visual reference and identity
| Element | Rule | Status |
|---|---|---|
| Characters | Illustrated 2D, dark hand-drawn contour, small gold joint pins | APPROVED |
| World | Softly painted, separate foreground, middle and background layers | APPROVED |
| Light | Warm practical light (diyas, halo behind the figure) against a cool night | APPROVED |
| Finish | Aged paper, fine grain, soft vignette, haze, restrained bloom | APPROVED |
| Feeling | Quiet, composed, devotional, cinematic | APPROVED |

The reference is a 60 s reel by the creator maya_effects (512×910, 30 fps), supplied by Rahul. The 10 s sample repeats its opening for comparison and is **internal R&D only**. Published films need their own story, lines and compositions.

## 4. Character design rules
- Clean silhouette that reads at phone size; natural stylised proportions, never big-headed.
- Ink `#2a1c13`, about 2.5 drawing units (5 px at 1080 wide). Inner lines are thinner than the outer contour.
- Restrained face: almond eye, small brow, closed mouth. No cartoon grin, no anime eyes.
- Traditional Indian costume and props, checked for the story. Ornament only where the figure needs it.
- Proportions, colours and costume stay identical in every shot. Draw each figure once in `puppets.js` and pose it; never redraw it per shot.
- Never generate a deity with AI.
- Kings, sages, gods and villagers are dressed from one jointed figure: `figure()` and `LOOKS` in `cast.js`, with about 60 more looks in `play.js`. Animals are in `beasts.js` and `fauna.js`. The three below came first and set the style.

| Character | Function | Main colours | Notes |
|---|---|---|---|
| Shani Dev | `shani` | skin `#646b7c`, far limb `#5a6070`, dhoti `#4d5f9e`, gold `#d9b13f`, crown feather `#b8392d`, hair `#332a2b` | Lean, plain torso, thin grey-brown strap, slim curled moustache, calm heavy eyelid, gold bow in the back hand. No red sash, scarf, pendant or belt jewels |
| Devotee | `devotee` | skin `#bd8e62`, sari `#a63a35`, blouse `#47744e` | Kneeling, long braid with flowers |
| Orphan boy | `boy` | skin `#d0a673`, cloth `#d8c79c`, hair `#3d2a20` | Seated, simple cloth, soft halo |

**APPROVED: Shani Dev's iteration 03 scale** (`SC = 0.64` in `film.js`, crown to toe about 40 to 42% of frame height, unchanged in iteration 04). Rahul called his large dominant scale intentional. The reference figure measures about 60% (shot 1) and 54% (shot 2), so do not resize him to match it. Still being refined: costume accuracy, face consistency, acting.

## 5. Environment rules
- At least four depth layers: dark foreground plants, actors and ground, midground (house, wall, well, tree), distant hills and sky.
- Village: plastered house with tiled roof, low wall, well, stepped plinth, rangoli, bells, diya rows.
- Peepal: slim trunk, limbs leaving at different heights and spreading sideways, irregular crown, separate heart-shaped leaves in several greens, a few figs. Never rows or a radial fan of identical leaves.
- Something always lives: leaf sway, flame flicker, drifting motes or petals.
- Distance is built from paler, slower layers: `farTemple`, `palm`, `groves`, `farHut` and `haze` in `village.js`.
- Period and place must fit the story. No modern objects.

## 6. Colour palette and grading
| Role | Values in code |
|---|---|
| Midnight blue sky | `#19202e` `#26374f` `#101722` `#1a2738` |
| Blue-grey atmosphere | `#4c5466` `#34435a` `#4d5458` `#5b6064` |
| Olive and natural green | `#739150` `#658449` `#597848`; lit `#aabd58` `#94a952`; deep `#48633d` `#3e5838` |
| Dusty brown | `#65573f` `#6f5d4c` `#43352b` `#2c261b` |
| Antique gold | `#d9b13f` `#b98a2c` `#c99a4a` |
| Warm amber | halo rgb(236,178,92), flame `#f0a53c` to `#ffe9ae` |
| Charcoal shadow | `#0f131a` `#121212` `#070a08` |
| Cream highlight | rgb(250,243,226) |
| Muted red accent | `#8e2f27` `#a63a35`; diya clay `#9c4a30` |

Dominant colours sampled from the reference: walk `#584d3a #2a2925 #3f392b #625c56 #816644 #41464f #aa9062`; worship `#2e291d #3c362b #4f4739 #5e564a #936d47 #a98f66`; boy `#786e52 #242115 #302e20 #636141 #262c32 #9b8e66`.

Target exposure (luma at 5/50/95/99%): about 24/74/132/161 for the walk, 27/72/140/166 for worship, 24/65/122/153 for the boy. No pure white, few pure blacks.

`Grade` in `light.js` applies bloom 0.3, paper mottling, a warm multiply `#f6e9d4`, saturation −8%, vignette, lifted blacks and grain that changes every 2 frames. Avoid the modern teal-and-orange look.

## 7. Lighting
Light comes from something in the scene: diyas, a window, the moon. A soft amber halo separates each main figure from the background. Faces stay readable; feet and ground fall into shadow. Bloom is a hint, never a glow over the whole frame. `silhouette()` in `light.js` makes cast shadows and a large looming shadow; use it for meaning, as in iteration 04, not decoration.

## 8. Camera language
Vertical 9:16, eye-level, composed like a painting. Use slow push-ins (about 2 to 5% per shot), gentle pans that follow a walking figure, and parallax between layers. One main subject per shot. Change shot when the story does, with a **clean cut**. No whip pans, shake, zoom blur or constant motion.

## 9. Animation language
- Small and motivated: weight shift, breath, blink, gaze, head turn, one clear hand action.
- Walks are planted: a foot on the ground does not slide. Shani's limp is asymmetrical (bad leg 52% stance, good leg 68%).
- Movement must not be static and must not be robotic: ease in and out, offset the parts, vary the timing.
- The environment keeps moving when the actor is still.

## 10. Narrative and storyboard structure
One complete rare story per video. No multi-part series. The sample shows a pattern, not a rule:

| Beat | Picture |
|---|---|
| Hook, 0 to 3 s | The famous figure, large and already moving, with the surprising fact |
| Question | A second character makes the stakes human |
| Reveal | A new location or a smaller figure in a wide frame |
| Story, turn, pay-off | One picture per line, each answering the last question |

Script: 60 to 75 Hindi words in 6 or 7 lines, about 27 to 35 s, facts checked. The last line closes the story. One scene per line. Full-length examples: `productions/t4_n01_pippalada_shani/`, `t4_n09_agastya/`, `t4_n03_mandhata/`, `t4_n21_vatapi/` (six lines, six shots, about 27 s).

## 11. Typography
Cinzel Bold (`fonts/Cinzel.ttf`), uppercase with small-cap feel, size 25 to 28 drawing units (about 53 to 59 px), letter spacing 0.055 em. Ivory rgb(250,243,226), key words muted turquoise rgb(122,208,197). Words brighten in turn. A soft dark veil sits behind the line; there is no caption box and no bouncing or flashing. Place text in empty sky or ground, never on a face.

**Hindi text:** Noto Serif Devanagari Bold, chosen by Rahul on 22 Dec 2026. Letter spacing must be 0, or the headline of the letters breaks. Cinzel was only used in the first English sample.

**Thumbnail:** one bright picture of the film with two short Hindi lines, first white, second yellow (`thumb` in `script.json`, drawn by `thumb.js`). YouTube gets the tall 9:16 version. The lines stay inside the 3:4 middle that Instagram shows in its grid.

## 12. Asset requirements
Everything is drawn by code; there are no image files. Per film: characters in `puppets.js`, set parts in `village.js` and `nature.js`, shots and `CAPS` in the film's own `film.js`. Look in `cast.js` and `play.js` before drawing a new figure.

## 13. Technical architecture
| File | Role |
|---|---|
| `studio/storybook2d/render_config.js` | The only place the output size is set |
| `studio/storybook2d/ink.js` | Curves, contour, limbs, two-bone IK, seeded noise |
| `studio/storybook2d/light.js` | Halo, diyas, glow, cast shadows, grade, captions |
| `studio/storybook2d/nature.js`, `village.js` | Tree, leaves, sky, hills; house, wall, rangoli, distant temple, palms, huts, haze |
| `studio/storybook2d/play.js`, `filmkit.js` | The short way to write a film: one `scene()` per line; cuts and captions from the voice |
| `studio/storybook2d/puppets.js`, `cast.js`, `beasts.js`, `fauna.js` | People, gods and animals |
| `studio/storybook2d/ashram.js`, `sea.js`, `lanka.js`, `kuan.js`, `scene.js` | More places and small effects |
| `studio/storybook2d/voice.py`, `mix.py`, `thumb.js` | Voice with word times, sound mix, thumbnail |
| `studio/storybook2d/render.mjs`, `build.sh` | Frames in parallel; encode, contact sheet, FFprobe gate |
| `productions/t4_n21_vatapi/film.js` | Best example of a full film |

`W = 512` in `ink.js` is a drawing coordinate, not the output width. Each frame depends only on its number, so any frame can be rendered alone.

## 14. Rendering and editing workflow
1. New folder `productions/<id>/` with `script.json` (lines, `narrator`, `thumb`, `sound.music`) and `index.html`.
2. Workflow "Storybook · voice" with voice `viraj`. It commits the voice and its word times.
3. Write `film.js` with `play.js`, one `scene()` per line. Check stills: hands over faces, heads out of frame and crowns behind captions are the usual faults.
4. Workflow "Storybook · render films". The film lands on branch `render/<id>`.
5. Episode file in `episodes/` with the key `storybook` and a free date and slot, merged more than 20 hours before the slot. `stock.yml` renders ahead and `daily.yml` schedules it.

Merging the dated episode file posts the film publicly. Render only on GitHub, stills included; never in Claude's cloud (Rahul, 22 Dec 2026).

## 15. Export specifications
1080×1920, 100%, 30 fps, H.264 High, yuv420p, CRF 18, bt709 limited range, faststart. Verify the real file:

    ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_read_frames,duration -of default=nw=1 out/<name>.mp4

Never report 1080p for a 512×910 file. The reference is 512×910; every delivered sample was 1080×1920.

## 16. Audio workflow
`script.json` goes to the workflow "Storybook · voice", which commits `voice/` with word times. `mix.py` adds the story's tune and soft effects to the standard below, and `build.sh` puts the sound in the film. Cuts, captions and actions follow the word times, so a new voice means a new review of the film. The voice is Viraj on `ELEVENLABS_API_KEY_2`, never a stand-in; `narrator` picks the version by the story: `devotional`, `suspense`, `expressive` or `energetic`. About 320 credits a film.

**Sound standard (Rahul, 22 Dec 2026).** Every word must be easy to follow, and music is never picked at random.

| What | Value |
|---|---|
| Tunes | Only the five in `assets/story_music/tracks.json`: calm, sorrow, wonder, mystery, brave. `sound.music` in `script.json` names the mood |
| Voice | Brought to the same level in every film before mixing |
| Music under speech / between lines | 24 dB / 20 dB below the voice, with 900 to 4000 Hz turned down |
| Effects | 15 dB below the voice |
| Finished film | -14 LUFS, true peak under -1 dB |

`mix.py` measures the result and stops the build when a film misses the limits, so it can't be posted. Plucked strings (guitar, sitar, tanpura), shrill flutes and heavy drums are not allowed. A new tune: add it to `tracks.json` and push; the workflow "Storybook · music" buys it once (about 525 ElevenLabs credits for 42 s) and a listening model describes it in `check.json`.

**Posting:** an episode file with the key `storybook` (see `episodes/held/README.md`); `run.py` renders and posts it.

## 17. Reusable production prompts
**Storyboard**

    Channel Katha Kosh, Video Type 4. Read docs/video-types/katha-kosh-illustrated-2d.md first.
    Story: [title], verified facts: [facts + sources]. Length: [n] s, Hindi.
    Write a shot table: time, line, location, subject and size in frame, action, light source, camera move,
    foreground/middle/background layers, caption position. One idea per shot, clean cuts only.
    List every character and prop that puppets.js, village.js or nature.js does not have yet.

**New character**

    Add [name] to studio/storybook2d/puppets.js as one pose-driven function, in the same construction as shani().
    Ink #2a1c13, natural proportions, restrained face, costume: [checked description]. Muted palette from section 6.
    Render a neutral pose, a profile, a walk pose and the smallest size used in the film. Change no existing character.

**Shot refinement**

    Refine, do not redesign. Keep palette, lamps, vignette, lettering, cuts and Shani Dev's iteration 03 scale.
    Fix only: [list]. Render before/after stills at the same frames, then the full film, then inspect the MP4.

## 18. Quality-control checklist
- [ ] Looks like an illustrated storybook, not V6, anime, slides or Type 1
- [ ] Hook subject is large and clear in frame 0
- [ ] Same face, costume and proportions in every shot
- [ ] Feet planted, no sliding, no robotic movement, no frozen actor
- [ ] Tree crowns irregular, no repeated leaf rows
- [ ] Clean cuts: no frame holds two shots
- [ ] Every caption readable at phone size and never on a face
- [ ] Facts, costume and props checked
- [ ] Contact sheet **and** the encoded MP4 watched, not only stills
- [ ] FFprobe: 1080×1920, 30 fps, h264, yuv420p, expected frame count
- [ ] Threads thin and black; story ends clearly; music quiet under every word
- [ ] Thumbnail readable at phone size

Shared checks: [quality-control.md](quality-control.md).

## 19. Common failures and solutions
| Failure | Solution |
|---|---|
| Confused with V6 | Use `storybook2d` only; no Blender, no big heads |
| Hanging threads look like bars over faces | Clouds, sun and moon hang on thin black threads tied with a knot: use `threads()` or `hangDisc()` in `ink.js`, never your own lines. Clouds low in the frame have none |
| Ghosting in a dissolve | Clean cut; both changes in the sample are cuts |
| Tree looks like a pattern | Grow limbs at different heights, vary leaf size, tone and spacing |
| Character changes between shots | One function per character, one scale constant |
| Child looks as important as the hero by accident | Set scale and place on purpose: small under a huge tree, soft halo |
| Dim or lost captions | Ivory on a soft veil, in an empty area |
| Static or robotic motion | Planted feet, easing, offset timing, living background |
| Fault seen only in the video | Inspect the rendered MP4, not just the viewport or stills |
| "1080p" claimed for a small file | Report FFprobe values only |
| App shows a soft copy | Compare with the original file. The low-resolution complaint was probably a compressed copy (a guess) |

## 20. Known technical limitations
A figure, animal or place that does not exist yet has to be drawn in code first. Voice credits limit how many films can be made. Telegram takes 50 MB at most, so bigger films are shrunk for it. Glow and paper layers use smaller buffers by design; ink, leaves, type and grain are full size.

## 21. Approved versus experimental decisions
| Decision | Status |
|---|---|
| Illustrated 2D storybook as the direction for upcoming Katha Kosh videos | APPROVED (22 Dec 2026) |
| Shani Dev's iteration 03 scale | APPROVED |
| Palette, lamp light, vignette, lettering style, clean cuts | APPROVED direction (Rahul asked to keep them) |
| Iteration 04 look as the base of all films | In use since 22 Dec 2026 |
| Every Katha Kosh post in this look, on every platform | APPROVED (Rahul, 22 Dec 2026) |
| Reference's shots or lines in a published film | NOT APPROVED |
| Cross-dissolves between shots | NOT APPROVED |
| Radial or patterned tree, muscular ornamented Shani (iterations 01 and 02) | DEPRECATED |
| Hindi lettering: Noto Serif Devanagari Bold | APPROVED (22 Dec 2026) |
| Narrator Viraj, version by the story's mood | APPROVED (22 Dec 2026) |
| Thin black puppet threads instead of bars | APPROVED (22 Dec 2026) |
| Lasting effect on retention | UNKNOWN: first Instagram result is good, YouTube open |

## 22. Reference videos and source links
In the project Library, `/mnt/project-files/katha-kosh/reference_style_test_10s/`: iteration 01 (`reference_style_10s_silent.mp4`), `iteration_02/`, `iteration_03/`, `iteration_04/` (video, contact sheet, `reference_vs_iteration_04.jpg`). Analysis: [`reference_analysis.md`](../../productions/shani_storybook_test/reference_analysis.md) and [`shot_plan.md`](../../productions/shani_storybook_test/shot_plan.md).

## 23. GitHub source paths
[`studio/storybook2d/`](../../studio/storybook2d/README.md), [`productions/shani_storybook_test/`](../../productions/shani_storybook_test/), [`.github/workflows/storybook_render.yml`](../../.github/workflows/storybook_render.yml), PRs #24, #25, #27 and #28.

## 24. Version history
Full history: [iteration-history.md](iteration-history.md).

| Version | Date | Result |
|---|---|---|
| 01 | 22 Dec 2026 | Promising. Patterned leaves, ghosting, dim captions, child too large |
| 02 | 22 Dec 2026 | Better tree and limp, clean cut. Shani too muscular and decorated |
| 03 | 22 Dec 2026 | Plainer Shani, spreading tree, smaller boy, size gate. Direction and Shani's scale approved |
| 04 | 22 Dec 2026 | Staged entrance, clearer acting, cast shadows, deeper village, refined costume and face. Base for all full films |
| Live | 22 and 23 Dec 2026 | Viraj's voice, soft fixed tunes, Hindi lettering, thin threads, tall thumbnails; every post in this look |

Last reviewed: **23 Dec 2026**.
