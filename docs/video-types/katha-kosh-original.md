# Type 1 · Katha Kosh: Original Video Format

**Status: RETIRED for new posts since 22 Dec 2026.** Every Katha Kosh post now uses [Type 4](katha-kosh-illustrated-2d.md), on every platform. Never send out a video in this old look, not even to fill an empty slot. This page stays as history.
Notion: [01 — Katha Kosh: Original Video Format](https://app.notion.com/p/43e75ba8649e81a68408f3224de2b2f5). Last reviewed: 23 Dec 2026. The Notion page has a reference photo and video.

## 1. Format overview
Flat 2D paper-puppet figures, drawn in code, on dark glowing backdrops, with Hindi narration and large Hindi captions. One rare mythological story in 25 to 35 seconds. Engine: Python plus Remotion (React) in `katha-puppet/`. It is not the storybook engine: no painted village, no ink-and-paper grade.

## 2. Audience and purpose
Hindi-speaking viewers, mostly 18 to 40, scrolling fast on Instagram ([@kathakosh_official](https://www.instagram.com/kathakosh_official)), YouTube Shorts ([@kathaakoshofficial](https://www.youtube.com/@kathaakoshofficial)) and [Telegram](https://t.me/kathakosh_official). The promise: a story from the Puranas, Ramayana or Mahabharata that most people have never heard.

## 3. Visual reference and identity
- Flat cut-out figures with a dark outline, gold ornaments and a soft glow behind them. Original inspiration: the Instagram page "The Lost Puranas".
- Dark gradient backdrop per place, a glowing centre, drifting particles, a diya on each side.
- Brand strip at the top: `॥ कथा कोश · theme ॥` in gold.
- **DEPRECATED:** the earlier illustrated look (parchment and starry violet sky, English captions, `kk/illus.py`, `kk/render.py`). Do not delete `kk/scenes.py`: Kabhi Socha still draws its pictures with it. The Notion channel row of 18 Nov still describes it.

## 4. Character design rules
- Figures come from `CAST` in `chars.tsx` (51 roles the staging can use); unknown names fall back to a villager. Ganesha and Vyasa have their own drawings in `puppets.tsx`.
- Ink `#1b130e`, gold `#e7b94c`, stroke 4. Joints are seamless: no visible rivets.
- Iconography must be right: Ganesha's trunk in the centre and his right tusk broken; weapons held properly and never pointing into a body.
- At most 3 figures. Scale 0.86 for one, 0.72 for two, 0.6 for three; children ×0.78.
- **NOT APPROVED:** AI-generated deities, wooden rivets, a lone waving hero on the cover.

## 5. Environment rules
Eleven backdrops: palace, forest, divine, night, sky, mountain, river, sea, dawn, battle, fire (plus the end card). Each is a gradient, a glow and simple shapes. Optional painted backdrops without figures (Cloudflare FLUX, `KK_ART=1` or `ep.art`) are **EXPERIMENTAL**.

## 6. Colour palette and grading
| Place | Top / bottom / glow |
|---|---|
| Palace | `#140c06` `#3a220d` `#ffb54a` |
| Forest | `#06120d` `#123426` `#5fe0a0` |
| Divine | `#0d0818` `#2b1546` `#f6c75a` |
| Night | `#03060f` `#0f1a33` `#7fb0ff` |
| Sky | `#0a1430` `#2a4a7a` `#ffe08a` |
| Mountain | `#0a0f14` `#22303a` `#a8d8ff` |
| River, sea | `#04101a` `#0f3346` `#6fd6e8` |
| Battle | `#140404` `#3a0e0a` `#ff6a3a` |
| Fire | `#140404` `#3a140a` `#ff8a3a` |
| Dawn | `#1a0d14` `#5a2a2a` `#ffb070` |
| End card | `#120a04` `#3b1d08` `#ffcf5a` |

There is no separate grading pass: colour comes from these palettes, the glow and the drop shadow.

## 7. Lighting
One coloured glow behind the figures, a glow-coloured drop shadow on them and two diyas at the sides. Dark edges keep attention in the centre.

## 8. Camera language
A new framing every 3.0 s, cycling zoom 1.0, 1.32 and 1.14 with a 0.35 s eased move, plus a slow 3% push. Scenes fade in over 0.35 s and out over 0.3 s. The first frame is never black.

## 9. Animation language
Named actions from `actions.ts` (23, such as talk, bless, walk_in or fight), breathing and blinking, and a small idle movement. Movement supports the line being spoken.

## 10. Narrative and storyboard structure
Five spoken lines, 45 to 58 words (limit 40 to 62 when written by AI), about 25 to 35 s.
1. **Hook, at most 12 words:** a famous name plus the shocking fact, as a statement. Not a question, no greeting, no "क्या आपको पता है?".
2. **Lines 2 and 3:** the twist or explanation.
3. **Lines 4 and 5:** the pay-off that makes people share.
4. **End card, about 3 s:** asks the viewer to send it to a friend.

One complete story per video: multi-part series are **NOT APPROVED**. Rare stories only; famous ones stay in `episodes/parked/` and are used only when a slot would be empty.

## 11. Typography
Noto Serif Devanagari Bold. Captions 92 px (hook 84), `#fff4dc`, two or three words at a time, from y = 300. The whole hook line is on screen from frame 0. Cover title 132 px `#ffe19a`, English subtitle in Cinzel 54 px. Captions are Hindi; English captions were tried and rejected.

## 12. Asset requirements
One JSON file per episode in `episodes/`: `id`, `title`, `title_en`, `subtitle`, `summary`, `moral`, `tags`, `segments` (text, en, bg, cast), `cta_line`, `first_comment`, `date`, `slot` (`am` or `pm`). Voice files are cached in `assets/voice/`, so a re-render does not pay for the voice again.

## 13. Technical architecture
| Path | Role |
|---|---|
| `run.py` | Scheduler, render, posting |
| `katha-puppet/prep.py` | Voice, music, timings, props |
| `katha-puppet/director.py` | Chooses cast, action, item and backdrop per line (Gemini, with a keyword fallback) |
| `katha-puppet/bed.py` | Music bed |
| `katha-puppet/src/Video.tsx`, `chars.tsx`, `puppets.tsx`, `actions.ts` | The picture |
| `kk/tts.py`, `kk/factcheck.py`, `kk/` publishers | Voice, fact check, posting |
| `tools/kk_topics.py`, `tools/optimize_scripts.py` | New stories, tighter scripts |
| `studio/stock.py` | Stores videos rendered ahead |

## 14. Rendering and editing workflow
    python run.py --check                               # what is due (reads only)
    python katha-puppet/prep.py <episode_id> --no-voice # layout preview without voice credits
    python run.py --episode <episode_id> --dry-run      # full render, no posting

Workflows: `daily.yml` (posts), `stock.yml` (renders ahead), `kk_optimize.yml` (stories and scripts), `kk_admin.yml`. Running `run.py --episode` **without** `--dry-run` posts publicly.

## 15. Export specifications
1080×1920, 30 fps, H.264, CRF 20 from Remotion, AAC audio, plus a cover image. Check the finished file with the FFprobe command in [quality-control.md](quality-control.md).

## 16. Audio workflow
- **Voice:** ElevenLabs "Viraj, Calm Devotional Narrator" (`uuyFQegRan8rpIQCGu9K`), speed 1.12, hook 1.15. No fallback since 22 Dec 2026 (Rahul): a reel without Viraj is not posted. Reels of about 20 to 22 Dec carry a stand-in voice because ElevenLabs refuses library voices on free plans.
- **Music:** `bed.py`, soft pad with sparse notes, nothing below about 140 Hz, volume 0.32 falling to 0.15 under the voice.
- **Mix:** −14 LUFS, true peak −1.5 dB; 0.4 s lead, 0.35 s between lines.
- **NOT APPROVED:** tanpura or heavy guitar "satsang" music.

## 17. Reusable production prompts
**Episode**

    Write one Katha Kosh episode (Video Type 1) as JSON like the newest file in episodes/.
    Rare story: [topic]. Five Hindi lines, 45-58 words. Line 1: famous name + shocking fact, max 12 words, a statement.
    Twist by line 3, pay-off in line 5. Every claim must be in the sources: [links]. No multi-part story.
    For each line give bg (one of the eleven backdrops) and cast (who, pos, action, item) from director.py's lists.

**Fix**

    Fix [problem] in katha-puppet/ only. Keep the flat puppet look, palettes, caption style and voice.
    Render episode [id] with --dry-run, inspect a contact sheet and the MP4, and report FFprobe values.

## 18. Quality-control checklist
- [ ] The story is rare, complete and fact-checked
- [ ] Frame 0 is bright, shows the figure and the full hook line
- [ ] Right figure, costume, weapon and iconography
- [ ] No limb through a body, no figure cut by the edge
- [ ] Hindi captions correct and clear of the brand strip
- [ ] Voice natural, words correct, music quiet
- [ ] 1080×1920, 30 fps, audio present, 25 to 35 s
- [ ] Not a duplicate of an earlier episode

## 19. Common failures and solutions
| Failure | Solution |
|---|---|
| About half of Instagram viewers leave in 1 to 2 s | The opening picture is the weak point. Topic changes alone did not fix it; this led to Type 4 |
| Famous story gets few views | Use rare stories; parked ones are a last resort |
| Unknown name shows a villager | Add the figure to `chars.tsx` or pick an existing role |
| Gemini staging fails | The keyword fallback runs; check the result by eye |
| ElevenLabs credits out | Stand-in voice; the cache avoids paying twice |
| Scheduled job runs late | The posting window catches up; nothing is posted twice (`state/posted.json`) |

## 20. Known technical limitations
Limited set of figures and actions, flat backdrops, little facial acting. Instagram, YouTube and Telegram get both daily videos (Instagram got only the 9 AM one from 17 to 22 Dec, `KK_IG_SLOTS`). Direct posting through Meta's API is blocked, so Zernio and Upload-Post are used within their free limits.

## 21. Approved versus experimental decisions
| Decision | Status |
|---|---|
| Flat puppet look, seamless joints, dark glowing backdrops | APPROVED (21 Nov 2026) |
| Hindi captions, whole hook line in frame 0 | APPROVED |
| Rare stories, one complete story per video | APPROVED (10 Dec 2026) |
| 9 AM and 7 PM IST on YouTube and Instagram | APPROVED (evening Instagram back on 23 Dec 2026) |
| AI-painted backdrops without figures | EXPERIMENTAL |
| AI deities, English captions, multi-part series | NOT APPROVED |
| Parchment and violet-sky look | DEPRECATED |
| This look for new posts | DEPRECATED (22 Dec 2026); replaced by Type 4 |

## 22. Reference videos and source links
Published videos: [YouTube](https://www.youtube.com/@kathaakoshofficial/shorts) and [Instagram](https://www.instagram.com/kathakosh_official). Results: Instagram reels 700 to 1,400 views from 20 Nov to 1 Dec 2026, then 115 to 245. The rare batch of 18 to 21 Dec reached 370 to 1,030 on YouTube but only 129 to 231 on Instagram.

## 23. GitHub source paths
[`katha-puppet/`](../../katha-puppet/), [`run.py`](../../run.py), [`kk/`](../../kk/), [`episodes/`](../../episodes/), [`daily.yml`](../../.github/workflows/daily.yml), [`stock.yml`](../../.github/workflows/stock.yml).

## 24. Version history
| Date | Change |
|---|---|
| Nov 2026 | First illustrated look, later replaced |
| 21 Nov 2026 | Flat puppet look approved |
| 10 Dec 2026 | Rare stories only, no series; YouTube gets both daily videos |
| 17 Dec 2026 | Instagram once a day |
| 22 Dec 2026 | Type 4 chosen as the new direction; this page written. The same evening Rahul moved every post to Type 4 |

Last reviewed: **23 Dec 2026**.
