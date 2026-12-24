# Type 6 · Cartoon Kit: 2D Characters in a Painted 3D World

**Status: IN USE by Oops Ahoy (English, approved by Rahul 24 Dec 2026), two films a day.** The sample below is in Hindi; every film for the channel is in English, with the free Kokoro voice.

**How Oops Ahoy films are made:** one text file holds the script and the shot list (`channels/oops_ahoy/stories/*.txt`, in posting order), the engine is `studio/oops_ahoy/`, and GitHub makes, schedules and uploads them (`oops_ahoy_render.yml`, `oops_ahoy_post.yml`). Stories below a line `# DRAFT` are never made automatically. Each story: hook in the first two seconds, one problem, a clear ending, 40 to 50 s, facts checked, legends called legends.
Notion: [06 — Cartoon Kit: 2D Characters in a Painted 3D World](https://app.notion.com/p/43f75ba8649e81c08d58d1f215faff36). Last reviewed: 23 Dec 2026.

![Reference: first frame of the sample film](reference/type6_cartoon-kit.jpg)

Reference film: "जहाज़ पर केला अशुभ" (a banana on a ship is bad luck), 15 s, source in [`productions/kela_ashubh/`](../../productions/kela_ashubh/). The video is on the Notion page.

## 1. Format overview
Flat, ink-outlined cartoon characters act inside a detailed 3D world that is painted by code. Short comic stories about something real, with a clear gag and a clear ending. Built with the third-party [cartoon-shorts-kit](https://github.com/WinkLore/cartoon-shorts-kit) (MIT licence), which runs three.js inside Remotion. No AI pictures and no AI video.

It is not Big Head Tales (solid 3D people, Blender) and not the Katha Kosh storybook (flat painted 2D world). Do not mix them.

## 2. Audience and purpose
A world audience on Shorts and Reels, in English. Best for funny "did you know" stories: superstitions, odd history, silly rules, everyday science. Not for Katha Kosh: the stick arms and legs look wrong in serious stories. How well it holds viewers is **UNKNOWN**, because the first film goes public on 24 Dec 2026.

## 3. Visual reference and identity
- White, almost round heads with thick dark ink, small black eyes, brows that do the acting, and dark ball hands.
- Two to four big, saturated clothing shapes per character. The hat, hair or moustache says who it is.
- A sunny, clean, warm world with real depth: planks, rope, barrels, sea and sky.
- One story object, large and in a colour nothing else has. In the sample only the banana is yellow.
- Invent every character. Never copy another channel's characters, shots, script or sound.

## 4. Character design rules
Sizes are in **D**, the width of the head. Full sheet: `references/character_sheet.md` in the kit.

| Part | Rule |
|---|---|
| Whole figure | 3.3 to 3.6 heads tall, no neck |
| Body | narrow bean, 0.65 to 0.85 D wide, about 1.08 D tall |
| Line | about 0.06 D, colour `#321D26`, never pure black |
| Arms and legs | curved sticks, never straight or parallel; one knee more bent |
| Hands | dark ball `#2E1415`, 0.13 to 0.20 D, no fingers; busy most of the time |
| Skin | near white `#FEF9F6`, cool lilac shadow `#EDE2EE` |
| Face | always to the camera, both eyes visible; no nose, no ears, at most one mark |

A character is a flat card with a 3D skeleton under it. It turns only around the vertical axis and is never a solid 3D puppet. The cast is data only: `cast.ts` (style and resting face). The sample has a captain (maroon coat, green sash, tricorn hat, moustache) and a young sailor (teal stripes, orange polka-dot bandana, earring).

## 5. Environment rules
- Places that exist: ship, snow, town, hall, room, cell, desert, jungle, forest, field, beach, plane, sky, rail (`studio/oops_ahoy/set/places.ts`). A new place must be coded first.
- Build with the kit's parts: `Builder`, `paintedWood`, `Ropes`, `cloth`, `inkOutline`, `Sea`.
- Dress what the camera sees, with 4 or 5 depth layers and at least two moving things in a shot.
- Floors are never plain. Repeated parts vary a little in colour, turn and size.
- Signs in the world are in English and must be true.

## 6. Colour palette and grading
| Use | Value |
|---|---|
| Captain | coat `#A3223A`, hat `#5A1530`, trim and buttons `#F2B92E`, sash `#1E8F72`, shirt `#F8EEDF` |
| Sailor | stripes `#0E97A0` and `#F7F0E8`, bandana `#F0662A` |
| Captions | white, spoken word `#FFD23A`, crash word `#FF4B2E`, outline `#1A1010` |

Clothes are more saturated than the background. Neutral tone mapping, a light warm vignette, no sepia cast. In a wide shot no colour family fills more than about 80% of the frame.

## 7. Lighting
One preset per time of day; the sample uses "afternoon". A strong warm key with a crisp shadow, a blue fill, and a painted sky over a free Poly Haven sky. Every light comes from something visible. Night is blue and bright, never black. The face is among the brightest things in the frame and gets a cool lilac shade on the side away from the light.

## 8. Camera language
- Wide lens close to the characters. The kit suggests a vertical field near 88°, never below 70° unless on purpose.
- Camera at chest height, everything sharp, no motion blur and no depth blur.
- Slow drift or push almost all the time. Shake only on a physical hit, never for emotion.
- Hard cuts. The sample has five shots in 15 s: both men, captain, sailor eating, low shot of the peel, and the fall.
- Keep faces out of the caption band, about 67 to 75% down the frame.

## 9. Animation language
- Pose: in over 2 to 6 frames, hold 7 to 14, back over 5 to 12. No squash and stretch, no bounce.
- The face changes in one frame, on the word. The lead gets a new face every 12 to 25 frames.
- Reactions run in a chain: one shouts, the next reacts 2 to 6 frames later.
- Feet stay planted. Hands touch the real object.
- One big exaggeration per film. In the sample it is the captain's slip.
- The mouth moves only on a character's own lines.

## 10. Narrative and storyboard structure
The sample, 14.8 s, four lines:

| Beat | What happens |
|---|---|
| Hook | "Sailors believe a banana on a ship is bad luck!" The sailor holds up a banana, laughing |
| Conflict | The captain shouts "Throw it out!" |
| Set-up | The sailor eats it and drops the peel on the deck |
| Gag | The captain steps on the peel and crashes: "धड़ाम!" |
| Ending | From the floor: "See? I told you... unlucky!" |

For a longer film: a hook of at most 15 words that says what someone did, a mocker, a first turn before 9 s, one real mechanism explained simply, and a last line that returns to the first picture. No moral and no call to action. Check every fact in two sources and list them in `episode.json`.

**Length:** the kit aims at 55 to 65 s and the project's Shorts rule is 25 to 35 s. Only 15 s has been tested. Start at 25 to 35 s unless Rahul says otherwise.

## 11. Typography
- Hindi sample: Noto Serif Devanagari, weight 900, 92 px, thick dark outline, a phrase at a time, spoken word in yellow. The crash word is 170 px, red, slightly tilted.
- English films: use `fonts/Montserrat-Variable.ttf` at ExtraBold (the kit's suggestion; the file is already in the repo). **Not tested yet.** `studio/cartoon_kit/render.sh` copies only the Hindi font, so add the English one there.
- Captions are always on, near 70% of the height.

## 12. Assets
- From the kit: ship set, sea, sky, wood, rope, cloth, hats, character system.
- Made for the sample: banana, peeled banana, peel, stars, dust (`props.ts`).
- Downloaded at render time: free CC0 skies and one linen texture from Poly Haven.
- The kit has no voices, sound effects or music. The sample's effects are made by code in `sound.py`.

## 13. Technical architecture
| Path | Job |
|---|---|
| `.claude/skills/cartoon-shorts-kit/` | The kit. Read `SKILL.md`, then only the reference for your step. **Do not edit it** |
| `productions/<film>/` | One film: `episode.json` (script, voice, facts), `cast.ts`, `layout.ts` (marks, timing, camera), `acting.ts`, `props.ts`, `set/`, `Film.tsx`, `checks.ts`, `sound.py`, `render.json` |
| `studio/cartoon_kit/` | `render.sh` and `finish.sh`, used by the workflow |
| `.github/workflows/cartoon_kit_film.yml` | "Cartoon kit · film (never posts)" |

Claude skill in Rahul's account: `cartoon-shorts`. Say "make a cartoon short" and it follows this page's steps.

Licence: the kit is MIT. Remotion has its own licence: free for individuals and small companies, paid for larger ones ([remotion.dev/license](https://www.remotion.dev/license)).

## 14. Rendering workflow
Never render on Claude's machine. Copy `productions/kela_ashubh/` to `productions/<film>/`, work on a `claude/` branch, then push a change of `render.json`:

| Step | `render.json` | Result |
|---|---|---|
| Voice | `{"mode": "voice"}` | ElevenLabs voice and word times. **Uses paid credits: ask first** |
| Test sheet | `{"mode": "stills", "scale": 0.4, "frames": [0, 60]}` | `out/stills.jpg` |
| Film | `{"mode": "film", "chunks": 16, "scale": 1}` | film, thumbnail and contact sheet in `out/` |
| New sound only | `{"mode": "join", "run": <run id>}` | same frames, new sound (frames are kept 2 days) |

The checks run at the start of every render but do not stop it, so read their result in the log. The sample's 445 frames took about 4 minutes on 16 GitHub runners. Take the result, then remove `out/` from git before merging. The workflow never posts.

## 15. Export
1080×1920, 30 fps, H.264, yuv420p, AAC. The thumbnail is the first frame, so frame 0 must show a face, the object and the action.

## 16. Audio
- Voice: ElevenLabs, `ELEVENLABS_API_KEY_2` only, one natural take. The sample uses Viraj (Hindi). English films use the free Kokoro-82M model (Apache 2.0, no key, no credits): `{"mode": "kokoro"}` in `render.json` runs `studio/cartoon_kit/kokoro_voice.py`. First film: narrator `am_fenrir`, captain `bm_fable` (Claude's pick from measurements, Rahul's review pending). Example: `productions/oa_whistle/`.
- Mix: -14 LUFS, music about 20 LU under the voice, each effect on its frame, a sound on frame 0.
- No effect that sounds like a voice.
- In `sound.py`, the `ROMAN` list spells the Hindi words in Latin letters for the mouth shapes. For English, put the spoken words there.

## 17. Prompts
```txt
Make a cartoon short with the cartoon-shorts skill (Video Type 6).
Language: English, world audience.
Topic: <one real superstition, rule or odd fact>, with two sources.
Length: 25 to 35 seconds. One big gag. A clear ending that returns to the first picture.
Place: ship set (or name a new place; it must be coded).
Show me the script and one still before the full render. Do not post.
```

## 18. Quality checklist
- [ ] Every fact has two sources, listed in `episode.json`
- [ ] English voice, captions and signs
- [ ] The first second shows a face, the object and the action
- [ ] `checks.ts` ends in `RESULT: PASS`
- [ ] Hands touch objects, feet do not slide, nothing floats
- [ ] Faces are clear of the captions
- [ ] The main gag reads with the sound off
- [ ] 1080×1920, 30 fps, about -14 LUFS (see [quality-control.md](quality-control.md))
- [ ] `out/` removed from git before the merge

## 19. Failures and solutions
| Problem | Fix |
|---|---|
| Fall dust looks like beads (visible in the sample) | Redraw the dust as fewer, larger, soft puffs before the next film |
| First frames of a render chunk have different light | `render.sh` starts four frames early and drops them; keep that |
| Flicker where two surfaces touch | Leave a small gap between them |
| Characters look like coat hangers | Curve and bend the limbs, never a symmetric pose |
| Characters too small on a phone | Bring the camera closer at chest height |
| Only the sound changed | Use `join`; do not render again |

More in the kit's `references/known_errors.md`.

## 20. Limitations
- One set (a ship) and one 15 s sample. An English film has not been made.
- New places, props and gestures are code, so the first film in a new place takes the most work.
- Thin arms and legs limit serious or emotional stories.
- The kit draws soft blob shadows, not the character's real outline.

## 21. Approved and experimental
| Item | Label |
|---|---|
| The look, as a type to reuse | APPROVED by Rahul, 23 Dec 2026 |
| English for new films | APPROVED by Rahul, 23 Dec 2026 |
| Channel, channel name | UNKNOWN, being discussed |
| English narrator, English caption font, film length | UNKNOWN, to be tested |
| Sets other than the ship | EXPERIMENTAL |
| Use for Katha Kosh stories | NOT APPROVED (not recommended) |
| Posting a film | Only when Rahul asks |

## 22. References
- Kit: [github.com/WinkLore/cartoon-shorts-kit](https://github.com/WinkLore/cartoon-shorts-kit), which builds on Mr omi's Claude Animated Shorts (both MIT; see `NOTICE.md`).
- Sample's facts: [Snopes, banana ban](https://www.snopes.com/fact-check/banana-ban/) and [HowStuffWorks, fishing superstitions](https://people.howstuffworks.com/fishing-superstition.htm).

## 23. GitHub paths
`.claude/skills/cartoon-shorts-kit/`, `productions/kela_ashubh/`, `studio/cartoon_kit/`, `.github/workflows/cartoon_kit_film.yml`, `docs/video-types/cartoon-kit.md`. Added in PR #84.

## 24. Version history
| Date | Change |
|---|---|
| 23 Dec 2026 | Kit installed, 15 s Hindi sample made, Rahul liked it and asked for it as its own type, in English |
