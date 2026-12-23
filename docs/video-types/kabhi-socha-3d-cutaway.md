# Type 5 · Kabhi Socha: 3D Cutaway Format

**Status: APPROVED (Rahul, 23 Dec 2026).** Every Kabhi Socha? post from now on uses this look. It replaces the photo look ([Type 2](kabhi-socha.md)) for new posts.
Notion: [05 — Kabhi Socha: 3D Cutaway Format](https://app.notion.com/p/43f75ba8649e8143950ad602544d275f). Last reviewed: 23 Dec 2026.

![Reference: thumbnail of the approved sample](reference/type5_kabhi-socha-3d.jpg)

Reference film: branch [`render/ks3d_lift_rassi`](https://github.com/rahul-vishwakarma-dev/content-studio/tree/render/ks3d_lift_rassi) (`film.mp4`, `thumbnail.jpg`, `contact_sheet.jpg`).

## 1. Format overview
A glossy, toy-like 3D scene opens an everyday object and shows what happens inside, with round Indian toy people reacting to it. Hindi voice, big word-by-word captions, 25 to 30 seconds. Built by code in Blender (`bpy` 5.3.1, Cycles); engine `studio/cutaway3d/`. No photos, no AI pictures, no downloaded models.

It is not Big Head Tales: no big cream heads, no drawn 2D faces, no ink outline, no English.

## 2. Audience and purpose
Hindi-speaking YouTube viewers of [@KabhiSochaOfficial](https://www.youtube.com/@KabhiSochaOfficial) who like "why is it like that?" questions about daily life. The purpose is to stop the swipe in the first second. On 23 Dec 2026, 31.5% of Kabhi Socha viewers stayed instead of swiping, against 55.6% on Big Head Tales (an English channel, so not a clean comparison). Whether this look lifts reach is **UNKNOWN** until films are live. Suggested pass mark: 45% stay, and median views clearly above 118.

## 3. Visual reference and identity
- One object, cut open, large in the frame, with its working parts in strong separate colours.
- Rounded edges, glossy plastic and brushed steel, soft studio light. It should look like an expensive toy.
- Channel marks: brand pill "कभी सोचा" at the top, thin yellow progress bar, yellow key words, coral follow card with the logo.

## 4. Character design rules
- Use `Person` from `kit.py`: about 1.5 m tall, round head, white eyes with black pupils, simple mouth, tube arms and legs.
- Indian people by default: `saree()`, `schoolbag()`, hair styles `short`, `bun`, `plait`, `uncle` (moustache) and `beard`, optional `hat`.
- The sample family: mother in a pink saree, father in blue with a moustache, child in green with a school bag. Reuse them.
- `pose()` sets fear, smile, arms, look direction, lean and hop. Faces must change with the story: fear, then relief.
- Fear is comic. No injury, blood or death.

## 5. Environment rules
- Build only what the camera sees. One mechanism per shot.
- Real parts in the right places. If something is simplified, say so in the comment at the top of `film.py`.
- Text inside a scene must be true: in the sample the floor numbers count down while the lift falls.
- Keep sets small: a long shaft full of small glowing lamps made frames about three times slower.

## 6. Colour palette and grading
| Use | Value |
|---|---|
| Channel | navy `#10183A`, yellow `#FFC928`, coral `#FF5A36`, teal `#12B5B0`, cream `#FFF3DC` |
| Metal and dark | steel `#C9D2DC`, dark `#20263F` |
| Badge colours | green `#18a058`, purple `#3b2a9a`, blue `#3b4bd8`, coral `#FF5A36` |
| Backgrounds in the sample | blue `#1C3E9E` to `#0B1030`, orange `#FF8A3D` to red `#C22A4A`, purple `#3C2A9A` to `#1A1145` |

One bold background colour per scene, changed at each new idea, so a cut reads at once. The moving part gets the brightest colour. View transform: Khronos PBR Neutral. There is no separate grading pass.

## 7. Lighting
`studio()` gives a big warm key from the upper left, a cool rim from the right and a weak front fill, all area lights. Avoid many emissive objects. A strong light close to a figure on a dark set burns out the face.

## 8. Camera language
The camera always moves a little: a push toward the mechanism, a drop with the falling lift, a short shake on impact. Lens 50 mm. Clean cuts, one shot per idea. Faces and the mechanism stay above y = 1250 of 1920, because captions sit at y = 1415.

## 9. Animation language
- Objects really move: spinning wheel, sliding wedges, snapping ropes, sparks. Never a still model with a zoom.
- Use the helpers `ease`, `out`, `spring` and `ring`. Things overshoot and settle.
- Action lands on the spoken word: read its time from `voice/track.json` (`word(line, n)`).
- Motion blur is on. Moving objects must be registered with `move()`, or they do not blur.

## 10. Narrative and storyboard structure
About 8 spoken lines, 25 to 30 s.

| Part | Rule | In the sample |
|---|---|---|
| Question | In the first second, with the danger already on screen | The rope snaps and the family falls |
| Answer | By about second 4 | "नहीं!" One rope alone can hold the lift |
| How it works | One mechanism per line, each part named on a badge | Speed governor, then safety brake |
| Pay-off | The result, with a visible reaction | The lift stops, the family cheers |
| True story or surprise | A real person, place and year | Otis has the rope cut in front of a crowd, 1854 |
| Last line | Closes the story | "और वो भी नहीं गिरे। कभी सोचा था?" |

Every line needs a source, listed in `script.json` under `sources`. Indian daily-life topics did best on this channel (lift, railway stones, gas cylinder).

## 11. Typography
| Element | Style |
|---|---|
| Captions | Noto Sans Devanagari Bold, up to 3 words; white 100 px, key words yellow 118 px, dark stroke `#0B0F22`; unspoken words dimmed; y = 1415 |
| Badge | Coloured pill with white border at y = 330: Hindi 66 px, small English capitals in Poppins below |
| Follow card | "फॉलो करो" with the logo on coral, after the last word; the last caption leaves at that moment |
| Thumbnail | Two short Hindi lines, first yellow 230 px, second white 200 px, thick dark stroke, slightly tilted |

Everything is drawn by `overlay.mjs` from `script.json`: `key`, `overlay.badges`, `overlay.flashes`, `overlay.replace`, `thumb`.

## 12. Asset requirements
One folder `productions/ks3d_<topic>/`: `script.json`, `film.py`, `job.json`, and `voice/` (made by the workflow). Fonts and logo come from `kabhi-socha/remotion/public/`.

## 13. Technical architecture
| Path | Role |
|---|---|
| `studio/cutaway3d/kit.py` | Shapes, materials, lights, camera, toy people, rendering |
| `studio/cutaway3d/overlay.mjs` | Captions, badges, brand pill, progress bar, follow card, thumbnail |
| `studio/cutaway3d/finish.sh` | Sound mix, captions, encode, checks |
| `studio/storybook2d/mix.py`, `assets/story_music/` | Shared sound standard and tunes |
| `productions/ks3d_lift_rassi/` | The approved example; copy it for a new film |
| `.github/workflows/cutaway3d.yml` | "Kabhi Socha 3D · render" |
| `kabhi-socha/plan.json`, `kabhi-socha/ks_run.py` | Posting slots and order; posting |
| `.github/workflows/storybook_voice.yml` | "Storybook · voice" |

A film is a list of shots. Each shot builds its scene once and is posed for any time `t`, so frames render in any order on many machines.

Building blocks in `kit.py`: `box`, `prism`, `lathe`, `cyl`, `ball`, `Tube` (ropes, arms, levers), `text`, `mat`, `steel`, `empty`, `area`, `studio`, `aim`, `camera`, `Person`.

## 14. Rendering and editing workflow
1. Write `script.json`, checked against sources.
2. Run the workflow "Storybook · voice": voice `viraj`, narrator `energetic`. It commits `voice/` with the word times.
3. Write `film.py`: one class per shot, with `a` and `b` as start and end.
4. Set `job.json` to `{"mode": "stills", "frames": "5,50,300"}` and push to a `claude/**` branch. Choose the cut points and the key actions. The sheet lands on branch `render/<film>_stills`.
5. Fix what is wrong. Then set `{"mode": "film"}` and push once. Film, thumbnail and contact sheet land on branch `render/<film>`.
6. New captions or sound only: `{"mode": "finish", "from_run": RUN_ID}`, about 3 minutes, within 3 days of the render.
7. To post it: an episode file `kabhi-socha/episodes/<film>.json` with `"film": true`, title, tags and description (copy `ks3d_lift_rassi.json`), and the film's name in `order` in `kabhi-socha/plan.json`. **Once both are on `main`, it is posted publicly in the next free slot.** A slot with no finished film stays empty.

Render only on GitHub, stills included (Rahul's rule). The render workflow itself posts nothing: it puts the finished film on its branch and in the R2 bucket. The sample's 813 frames took about 75 minutes on 16 runners. Time follows the scene, not the length: simple scenes 22 to 33 s a frame, the long lift shaft 63 to 85 s.

## 15. Export specifications
1080×1920, 30 fps, H.264 High, yuv420p, CRF 18, bt709, AAC audio, faststart. Cycles, 12 samples with denoising. `finish.sh` stops if the size, frame count or audio is wrong. The sample measured 1080×1920, 30 fps, 813 frames, 27.1 s, h264 and aac.

## 16. Audio workflow
- **Voice:** Viraj, `energetic`, only on `ELEVENLABS_API_KEY_2`, never a stand-in. About 400 credits for 27 s.
- **Music:** one of the five fixed tunes, named in `sound.music` (sample: `mystery`), 24 dB below speech and 20 dB below between lines.
- **Effects:** `sound.fx`, placed by line and second: `snap`, `fall`, `clank`, `brake`, `whoosh`.
- Finished film −14 LUFS. `mix.py` fails the build when a film misses the limits. Full table: [Type 4, section 16](katha-kosh-illustrated-2d.md).

## 17. Reusable production prompts
**Script**

    Write one Kabhi Socha? film (Video Type 5) as script.json like productions/ks3d_lift_rassi/script.json.
    Topic: [everyday Indian thing]. About 8 short spoken Hindi lines, 25-30 s. Line 1: the scary or surprising question.
    Answer by second 4. Then one mechanism per line, each part named. A true story or surprise near the end; the last line closes it.
    Give a source for every fact. Mark key words, badges, sound effects and two short thumbnail lines.

**Film**

    Build productions/ks3d_[topic]/film.py from studio/cutaway3d/kit.py, following ks3d_lift_rassi.
    One small scene per idea, one bold background colour each, the moving part brightest. Time every action to its word.
    Keep faces and the mechanism above y 1250. Few emissive objects.
    First a stills job at every cut and key action. Fix, then one film job. Do not post.

## 18. Quality-control checklist
- [ ] The question and the danger are visible in the first second
- [ ] Answer by about second 4; the story has a clear ending
- [ ] Every fact has a source; text inside scenes is true
- [ ] Each mechanism is correct and named; simplifications noted
- [ ] No caption over a face or the mechanism
- [ ] Faces react; nothing important stands still
- [ ] Clean cuts, a new colour for each new idea
- [ ] White flashes at 0.32 strength or less
- [ ] Contact sheet and the finished MP4 watched with sound
- [ ] FFprobe matches section 15
- [ ] Thumbnail shows fear or surprise and reads at phone size

## 19. Common failures and solutions
| Failure | Solution |
|---|---|
| Captions hide a person | Raise the camera target; keep faces above y 1250 |
| Render far too slow | Smaller set, area lights, few emissive objects |
| Face burnt out on a dark set | Move the light back or lower its power |
| White flash hurts the eyes | 0.32 strength at most |
| Moving part has no blur | Register it with `move()` |
| Mechanism hard to follow | One part per shot, brightest colour on it, badge with its name |
| Whole film rendered with a mistake | Stills first, at the cuts and key actions |
| Only a caption or sound is wrong | `finish` mode reuses the frames |

## 20. Known technical limitations
Every topic needs its own objects written in code, which is the main work. The toy people have simple hands and cannot do fine actions. A render needs about 75 minutes of 16 GitHub runners. Only one film existed when this page was written.

## 21. Approved versus experimental decisions
| Decision | Status |
|---|---|
| 3D cutaway look for every new Kabhi Socha? post | APPROVED (Rahul, 23 Dec 2026) |
| Viraj `energetic` | APPROVED with the sample |
| Thumbnail from a rendered frame with two Hindi lines | APPROVED with the sample |
| Photo look for new posts | DEPRECATED (23 Dec 2026) |
| Rendering in Claude's cloud, stand-in voices | NOT APPROVED |
| Effect on reach | UNKNOWN until films are live |

## 22. Reference videos and source links
Sample "लिफ्ट की रस्सी टूट जाए तो?": project Library, folder `kabhi-socha/3d-sample/`, and branch `render/ks3d_lift_rassi`. The Notion page holds a smaller 720p copy, because the workspace accepts files up to 5 MB.

## 23. GitHub source paths
[`studio/cutaway3d/`](../../studio/cutaway3d/), [`productions/ks3d_lift_rassi/`](../../productions/ks3d_lift_rassi/), [`cutaway3d.yml`](../../.github/workflows/cutaway3d.yml), PR #78.

## 24. Version history
| Date | Change |
|---|---|
| 23 Dec 2026 | Research, first sample (PR #78), approved by Rahul the same day; this page written |

Last reviewed: **23 Dec 2026**.
