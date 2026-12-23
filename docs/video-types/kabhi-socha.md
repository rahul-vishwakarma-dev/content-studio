# Type 2 · Kabhi Socha: Video Production Format

**Status: APPROVED and live.** The channel's exact name is **Kabhi Socha? (कभी सोचा?)**, with the question mark.
Notion: [02 — Kabhi Socha: Video Production Format](https://app.notion.com/p/43e75ba8649e81ac98cad1ec08e8b59c). Last reviewed: 22 Dec 2026.

## 1. Format overview
Hindi curiosity Shorts about everyday things. Each spoken line gets its own photorealistic picture, edited fast in Remotion with big word-by-word captions. About 25 to 30 seconds, answer within about 10. It is the only photoreal format in the studio: never use puppets, storybook art or big heads here.

## 2. Audience and purpose
Hindi-speaking YouTube viewers ([@KabhiSochaOfficial](https://www.youtube.com/@KabhiSochaOfficial), since 20 Nov 2026) who enjoy "why is it like that?" facts. Indian daily-life topics do best.

## 3. Visual reference and identity
- One realistic, cinematic, vertical photo per line that shows exactly what is being said.
- Yellow `#FFC928`, coral `#FF6A40`, navy `#10183A`. Logo: yellow circle with a curious question mark.
- Brand pill "कभी सोचा" at the top and a thin yellow progress bar.
- The thumbnail is the first frame: the question in the centre square, with a coral question mark.

## 4. Character design rules
No recurring character. People appear only when the scene needs them, dressed normally, never posed like models. Nothing suggestive, violent or unsafe for children. No real brands, logos or readable text inside a picture.

## 5. Environment rules
Real Indian homes, streets, kitchens, trains and shops where the topic allows. The main object must be obvious at a glance. One idea per picture. Every picture passes a Gemini vision check; a picture that was not checked is never used.

## 6. Colour palette and grading
Rich, natural photo colour. The cover adds saturation 1.25 and contrast 1.08. A soft vignette plus dark top and bottom gradients keep text readable. Badge colours: coral, green `#18a058`, blue `#3b4bd8`, dark yellow `#e0a800`.

## 7. Lighting
Realistic light that suits the place, shallow depth of field, clear subject. No fantasy glow.

## 8. Camera language
The camera moves over still photos. Each shot has a slow zoom between about 1.05 and 1.3 and a pan of 0 to 40 px, alternating in and out, eased. The template can shake on impact, but current episodes keep that off.

## 9. Animation language
Captions pop with a spring, badges bounce in at 0.6 s, chips slide in from alternate sides. Each cut has a 0.35 s soft blur and a light flash (22% at most). Energy comes from editing, not from moving characters.

## 10. Narrative and storyboard structure
| Line | Job | On screen |
|---|---|---|
| 1 | The question, in everyday words | Cover question, then captions |
| 2 | Common belief or tension | Badge |
| 3 | The answer, with its name | Title in Hindi, small English capitals below |
| 4 and 5 | Why it works, one surprising detail | Badge or up to three chips |
| 6 | "फॉलो करो, कभी सोचा!" | Logo and follow button |

Accepted length: 38 to 75 words for the first lines (`auto_topics.py`). Every fact is checked against Wikipedia evidence with a copied quote; unproven facts are dropped.

## 11. Typography
| Element | Style |
|---|---|
| Captions | Noto Sans Devanagari Bold, 94 px white, key words 108 px yellow, 10 px black stroke, y = 1330, up to 3 words |
| Cover question | Same font, 132 px yellow, 14 px black stroke, y = 1010 |
| Answer title | Noto Serif Devanagari Bold, 140 px yellow; English line in Poppins 44 px |
| Badge, chips | 64 px and 62 px in rounded pills |

Everything important on the cover stays between y = 420 and 1500, so square crops keep it.

## 12. Asset requirements
One JSON file per episode in `kabhi-socha/episodes/`: `title`, `cover`, `mood`, `tags`, `scenes` (each with `say`, `img`, and optionally `badge`, `title` and `sub`, `chips`), `date`, `time_ist`. Pictures are generated for each episode, about six per video.

## 13. Technical architecture
| Path | Role |
|---|---|
| `kabhi-socha/ks_run.py` | Voice, pictures, mix, render, posting, state |
| `kabhi-socha/auto_topics.py` | New topics with fact check |
| `kabhi-socha/remotion/src/Video.tsx` | The edit, cover and end card |
| `kk/scenes.py` | Draws pictures (Cloudflare FLUX first) |
| `kk/buffer.py`, `kk/bundle.py` | Posting |
| `studio/stock.py`, `stock.yml` | Rendering ahead |

`kabhi-socha/sound_mix.py` belongs to the first hand-made video. Current sound is made by `mix()` in `ks_run.py`.

## 14. Rendering and editing workflow
    python kabhi-socha/ks_run.py --check                          # what is due (reads only)
    python kabhi-socha/ks_run.py --episode <episode_id> --dry-run # full render, no posting

Needs `GEMINI_API_KEY` and the Cloudflare keys from GitHub Secrets, so a full render normally runs on GitHub: workflow "Kabhi Socha · YouTube Shorts" with **dry run** ticked. Without `--dry-run` it posts publicly.

## 15. Export specifications
1080×1920, 30 fps, H.264, CRF 20, AAC audio, JPEG cover. Length follows the voice.

## 16. Audio workflow
- One continuous voice take for the whole script; scene cuts come from the word timings.
- ElevenLabs Turbo v2.5, speed 1.05, voice by mood: energetic `FmBhnvP58BK0vz65OOj7`, mystery `K24eC7JpUgk8zMtQYrpV`, curious `pHG3exaXQt8bmTWbaVOs`. No other voice stands in since 22 Dec 2026: the Short waits. Only `ELEVENLABS_API_KEY_2` (Starter) is used.
- Light marimba-like pluck at 96 bpm with a soft pad and a quiet air swish on cuts. No kick drum, no heavy bass. −14 LUFS, true peak −1.5 dB.

## 17. Reusable production prompts
**Episode**

    Write one Kabhi Socha? episode (Video Type 2) as JSON like the newest file in kabhi-socha/episodes/.
    Topic: [everyday Indian thing]. Six lines: question, common belief, named answer, reason, surprising detail,
    "फॉलो करो, कभी सोचा!". Simple spoken Hindi, answer by line 3. Quote the source sentence for every fact.
    For each line write an English img prompt that shows exactly that line, with no text or logos.

**Picture** (the style ending is added by `ks_run.py`)

    [main object doing the thing], [Indian setting], ultra realistic cinematic photograph, 9:16 vertical,
    shallow depth of field, rich color grade, high detail, no text, no watermark, no logo

## 18. Quality-control checklist
- [ ] Every fact has a source
- [ ] Cover question readable at thumbnail size
- [ ] Each picture shows its own line; no gibberish text, broken hands or wrong object
- [ ] Answer reached within about 10 s
- [ ] Captions in time with the voice and correctly spelled
- [ ] One natural voice take, music quiet
- [ ] 1080×1920, 30 fps, audio present
- [ ] Topic not already used

## 19. Common failures and solutions
| Failure | Solution |
|---|---|
| Free picture allowance runs out | Stop; the next run continues. Render ahead a little each day |
| Picture check busy | Wait and retry; never post an unchecked picture |
| Prompt refused | Safer wording is tried automatically, then an object close-up |
| Wrong object in the picture | Name the object first in the prompt; remove side details |
| Buffer rejects or delays | One post per slot; failed posts return to the queue; bundle.social is the backup |
| Original 40 to 49 s edit felt slow | Keep to about 25 to 30 s |
| Queue empty (5 to 9 Dec) | Keep topics ahead; the refill job runs every 4 hours |

## 20. Known technical limitations
Two slots a day: 2 PM and 7 PM IST. Zernio posts both once Kabhi Socha's YouTube is connected there; until then Buffer's free plan posts only the 2 PM one. Free picture and checking quotas limit how many videos can be made ahead in a day. Photos are still, so real motion is not possible. Small details can be wrong in generated pictures.

## 21. Approved versus experimental decisions
| Decision | Status |
|---|---|
| Photoreal picture per line, word-pop captions, first frame as thumbnail | APPROVED |
| Voice by mood, one take | APPROVED |
| Free Edge voice when ElevenLabs is unavailable | APPROVED as a fallback |
| Shake on impact | EXPERIMENTAL (built, switched off) |
| 3D cutaway films (section 25) | EXPERIMENTAL: one sample made, waiting for Rahul's decision |
| ElevenLabs pictures, re-uploaded clips | NOT APPROVED |
| 40 to 49 s edit, kick-drum music | DEPRECATED |
| Instagram version | UNKNOWN |

## 22. Reference videos and source links
Channel: [Shorts](https://www.youtube.com/@KabhiSochaOfficial/shorts). Best so far (22 Dec 2026): why the phone loses signal in a lift 928 views, stones on railway tracks 546, water bottle expiry 488, gas cylinder 488. In the repo: `kabhi-socha/out/01_biscuit.mp4` (first version, longer than today's format).

## 23. GitHub source paths
[`kabhi-socha/`](../../kabhi-socha/README.md), [`kabhi_socha.yml`](../../.github/workflows/kabhi_socha.yml), [`stock.yml`](../../.github/workflows/stock.yml), [`kk/scenes.py`](../../kk/scenes.py).

## 24. Version history
| Date | Change |
|---|---|
| 20 Nov 2026 | Channel launched |
| Nov 2026 | Shortened from 40 to 49 s to about 25 to 30 s |
| 10 Dec 2026 | Indian daily-life topics preferred; near-duplicate titles skipped |
| Dec 2026 | Free voice fallback; render-ahead stock |
| 22 Dec 2026 | This page written |
| 23 Dec 2026 | 3D cutaway sample added (section 25); live posts unchanged |

## 25. Experimental: 3D cutaway
A glossy, toy-like 3D scene opens an everyday object and shows what happens inside. Bold flat colours, round Indian toy people, camera and characters that really move. Nothing here is posted automatically.

| Step | How |
|---|---|
| Script | `productions/ks3d_<topic>/script.json`: about 8 lines, 25 to 30 s, question first, complete ending. Example: `ks3d_lift_rassi` |
| Voice | Workflow "Storybook · voice", voice `viraj`, narrator `energetic` |
| Scenes | `film.py` in the same folder, built from `studio/cutaway3d/kit.py`; every picture depends only on its time, so frames render in any order |
| Check pictures | `job.json` = `{"mode": "stills", "frames": "5,50,300"}`, push; sheet lands on branch `render/<film>_stills` |
| Film | `{"mode": "film"}`, push; film, thumbnail and contact sheet land on branch `render/<film>` after about 75 minutes on 16 runners |
| New captions or sound only | `{"mode": "finish", "from_run": <run id>}`, about 3 minutes, within 2 days of the render |

Render only on GitHub, stills included. Keep captions off faces, one mechanism per shot, a label for every named part, and a fact source for every line.

Last reviewed: **23 Dec 2026**.
