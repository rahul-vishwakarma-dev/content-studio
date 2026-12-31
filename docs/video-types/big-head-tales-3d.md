# Type 3 · Big Head Tales: 3D Animation Format

**Status: in production and live.** Rahul said on 22 Dec 2026 that the Big Head Tales videos are going well. One formality is open: the Notion Production Bible still lists the V6 grammar as awaiting approval.
Notion: [03 — Big Head Tales: 3D Animation Format](https://app.notion.com/p/43e75ba8649e81dca764ca5222c2eb53). Last reviewed: 23 Dec 2026.

![Reference: thumbnail of the sticky rice film](reference/type3_big-head-tales.jpg)

This page is the entry point. The deep manual is [`docs/toon3d/`](../toon3d/README.md); art approvals live in the Notion Production Bible. Do not copy them here.

## 1. Format overview
True stories from the ancient world and recent past, acted by cartoon people with big cream heads and drawn faces in a warm 3D world. English only. Built entirely by code in Blender 5.3 (`bpy`) with Cycles: engine `studio/toon3d/`, grammar "V6 hybrid". It must never be turned into 2D or flattened into the Katha Kosh storybook look.

## 2. Audience and purpose
US and UK viewers of YouTube Shorts, [@BigHeadTalesTV](https://www.youtube.com/@BigHeadTalesTV), tagline "Big stories, bigger heads". Purpose: a complete, surprising, true story that holds the viewer to its ending.

## 3. Visual reference and identity
Drawn 2D faces on 3D heads, stick limbs, graphic costumes and an ink outline, set in a dimensional, sunny diorama. Not photoreal, not generic low-poly, not a copy of any other channel.

## 4. Character design rules
| Part | Rule |
|---|---|
| Head | Sphere, radius 0.275; the whole figure is about 1.76 m to the top of the hat. Same head size in every shot |
| Face | 1024 px drawn art from `faceart.py`: 8 expressions, viseme mouths, gaze, blink |
| Body | Slim body, stick limbs, mitt hands (`fist`, `open`, `thumb`) |
| Outline | Inverted hull `#1d1820`; ink scale 1.5 wide, 1.0 medium, 0.75 close |
| Material | Cel shading: about 70% flat colour, 30% soft light |
| Costume | One spec per character in `hybrid.CHARACTERS`; flat, clear colours |

Petya, the hero of the test film, is locked: jacket `#3f7d8c`, scarf `#f0b93a`, skin `#fdeede`. Never change his values; make a new spec. Long-dead historical people may be cartoons. No living people, no real logos. Skip beard props: they render as a dark plate.

## 5. Environment rules
Real 3D sets with three depth layers and a closed horizon, props near the action, and correct period details. Reuse `studio/toon3d/sets/` (`egypt.py` and `lab.py` on `main`). Other sets still live on their film branches.

## 6. Colour palette and grading
Warm, saturated and sunny. AgX "Punchy" view, then `post_grade.py`: soft bloom, 18% vignette, slight lift. Captions: white with the spoken word in yellow `#FFD84A`, ink outline.

## 7. Lighting
One sun (`#ffe2b8`, about 32° high) shared by the world and the characters through `hybrid.set_sun()`. Extra lights only when the scene has a source for them. A light that touches only the character makes it look pasted on.

## 8. Camera language
Eye-level or low three-quarter angles, one animated camera per shot (`bht.Cam`). Overhead only to establish a place. A new picture at least every 4 to 5 s. Keep faces above the caption area (y about 1420).

## 9. Animation language
Anticipation, action, contact, reaction, settle. Eased curves, an expression change on every beat, lip shapes from the word timings. Time actions to words with `S.word_at(shot, word)`. No linear moves, frozen frames or floating hands. A positive spine X bends forward; negative leans back.

## 10. Narrative and storyboard structure
1. **Hook, up to 2 s:** the most surprising true thing. No "Did you know".
2. **Context:** who, where, when and why it matters, for someone who has never heard of it.
3. **Beats:** each answers one question and opens the next.
4. **Ending:** answers everything that was opened.

Length is what the story needs, always under 3 minutes; usually 35 to 90 s. One shot per beat. Every claim is recorded in `episode.json` with a quote and a source link.

## 11. Typography
Montserrat ExtraBold. Captions of up to three words, capitals, 96 px, white and yellow, 11 px ink stroke. Titles 118 px yellow at the top. End card: FOLLOW / FOR MORE / TRUE STORIES. English only.

## 12. Asset requirements
Per film, in `productions/<id>/`: `episode.json` (script, beats, facts), `film.py` (sets, cast, acting, cameras), `assemble.py`, `voice/`, `thumbnail.jpg`, `publish.json`. No downloaded models are needed.

## 13. Technical architecture
| Path | Role |
|---|---|
| `studio/toon3d/bht.py` | Story timing, scene setup, render loop, poses, camera |
| `studio/toon3d/bht_assemble.py` | Edit, captions, music, final file |
| `studio/toon3d/hybrid.py`, `faceart.py` | Characters and faces |
| `studio/toon3d/toon.py`, `core.py`, `look.py`, `env.py` | Materials, outline, light, world |
| `studio/toon3d/sets/`, `space.py` | Reusable sets |
| `studio/toon3d/tools/finish.py` | Encode, FFprobe check, frame QA, contact sheet |
| `channels/big_head_tales/` | Topics, render queue, posting |

The template film `productions/egypt_pregnancy_test/` is on branch `film/egypt_pregnancy_test`, not on `main`.

## 14. Rendering and editing workflow
    python3.13 -m venv ~/bpyenv && ~/bpyenv/bin/pip install -r studio/toon3d/requirements.txt
    python3 productions/<id>/film.py list                                   # edit list, no Blender needed
    SPP=8 PCT=25 ~/bpyenv/bin/python productions/<id>/film.py still <shot> <t>
    SPP=4 ~/bpyenv/bin/python productions/<id>/film.py shot <shot> <f0> <f1>

Normal route: push the film as `film/<id>` with a commit starting `READY:`. `big_head_tales_render.yml` renders it in up to 16 parts, assembles it and creates `publish/big-head-tales/<id>`; `big_head_tales_upload.yml` schedules it. **A READY commit therefore leads to a public post.** Use `HOLD:` while anything is uncertain. Full runbook: [07-daily-big-head-tales.md](../toon3d/07-daily-big-head-tales.md).

## 15. Export specifications
1080×1920, 30 fps, H.264 High, yuv420p, CRF 16, AAC 192k. Cycles at 4 samples with denoising, about 8 to 10 s per frame on a GitHub runner; a 60 to 70 s film takes about 1 to 1.5 hours. `finish.py` stops on a wrong size, frame rate or frame count.

## 16. Audio workflow
Free English voice since 31 Dec 2026 (Rahul): Kokoro-82M, narrator `am_fenrir`, the same voice as Oops Ahoy, sped up by about 1.08. No key and no ElevenLabs credits. Music is synthesised in code, lowered under the voice, with drum and clink hits on story beats. `studio/voice/kokoro_en.py` makes it on a GitHub runner, with one time per script word and the loudness of the earlier voice. A film without a voice can be committed as `VOICE-PENDING:`; a daily workflow records it.

The voice log lists the words the model had to guess and what Whisper heard. Fix a wrong name with `voice.names` in episode.json (`names` in a new_film.py spec). Films voiced before 31 Dec 2026 keep ElevenLabs Adam; do not remake them. ElevenLabs is for the Hindi channels only.

## 17. Reusable production prompts
**Script**

    Write a Big Head Tales script (Video Type 3), English, US/UK viewers. True story: [topic], sources: [links].
    Hook in 2 s, full context, each beat opens the next question, an ending that answers everything.
    Under 3 minutes, no filler. Return episode.json with beats [shot, set, line] and each fact with a quote and URL.

**Film**

    Build productions/[id]/film.py on bht.py, following the film/egypt_pregnancy_test template.
    V6 hybrid characters from hybrid.CHARACTERS, 3D sets, eye-level 3/4 cameras, an expression change per beat.
    Render two stills per shot (first and last moment), fix what is wrong, then mark READY.

## 18. Quality-control checklist
- [ ] Story complete; every opened question answered; every fact sourced
- [ ] Head size, face style, outline and costume consistent
- [ ] First **and** last frame of each shot checked
- [ ] No floating contact, no walking backwards, no empty horizon
- [ ] Captions below faces and readable
- [ ] Contact sheet and final MP4 watched
- [ ] `finish.py` reports OK; FFprobe matches section 15
- [ ] Thumbnail is clear; no second post within 24 hours

## 19. Common failures and solutions
| Failure | Solution |
|---|---|
| Story feels unfinished | Follow section 10; do not cut it to a fixed 30 s |
| Character leans the wrong way | Spine X positive to stoop |
| Hidden parent still shows its children | Hide each child (`egypt.hide(o)`) |
| Character walks backwards | Compare heading and travel in stills |
| Arms cross the body or stick out | Shoulder Z about ±55 to 65 |
| Render crashes on GitHub | It retries; after two failed tries the film goes to HOLD |
| Buffer daily limit error | At least 24 hours between posts, never an extra one |
| Freestyle outlines too slow | Use the inverted hull |

More: [06-troubleshooting.md](../toon3d/06-troubleshooting.md).

## 20. Known technical limitations
CPU rendering is slow, so check stills first. Mitt hands limit fine acting. Kokoro guesses unusual names, so check the guessed words in the voice log. Buffer holds at most 10 queued posts. Google Colab GPU rendering is built but untested.

## 21. Approved versus experimental decisions
| Decision | Status |
|---|---|
| Stylised cartoon direction | APPROVED (14 Dec 2026) |
| V6 hybrid characters in 3D worlds | In production; Rahul is satisfied with the videos. Formal approval in the Bible is still open |
| Petya's design | APPROVED, locked |
| True stories, English, length as needed | APPROVED (16 and 17 Dec 2026) |
| Two posts a day, 2 PM and 7 PM IST | APPROVED (Rahul, 22 and 23 Dec 2026) |
| Presets `mechanic`, `commander`, `engineer`, `villager`; Colab GPU | EXPERIMENTAL |
| Photoreal V3 look | NOT APPROVED |
| Freestyle and Grease Pencil outlines | DEPRECATED |
| Free Kokoro voice `am_fenrir`, no ElevenLabs | APPROVED (Rahul, 31 Dec 2026) |

## 22. Reference videos and source links
[Channel Shorts](https://www.youtube.com/@BigHeadTalesTV/shorts), 590 to 1,409 views each (22 Dec 2026). Each finished film is kept on its `publish/big-head-tales/<id>` branch. First engine test: `productions/tiger_vs_tractor/`.

## 23. GitHub source paths
[`studio/toon3d/`](../../studio/toon3d/README.md), [`docs/toon3d/`](../toon3d/README.md), [`channels/big_head_tales/`](../../channels/big_head_tales/), [`productions/`](../../productions/), [`big_head_tales_render.yml`](../../.github/workflows/big_head_tales_render.yml), [`big_head_tales_upload.yml`](../../.github/workflows/big_head_tales_upload.yml).

## 24. Version history
| Version | Result |
|---|---|
| V3 | Photoreal look, rejected |
| 14 Dec 2026 | Stylised cartoon direction approved |
| V6 | Hybrid: drawn faces and ink in a 3D world; used for the channel |
| 16 Dec 2026 | Channel live |
| 17 Dec 2026 | Complete stories without a fixed length; rendering moved to GitHub; 7 PM IST |
| 22 Dec 2026 | This page written |
| 31 Dec 2026 | Free Kokoro voice for every new film |

Engine details: [CHANGELOG.md](../toon3d/CHANGELOG.md). Last reviewed: **22 Dec 2026**.
