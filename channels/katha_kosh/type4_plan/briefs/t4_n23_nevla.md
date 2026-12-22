# आधे सोने का नेवला

| | |
|---|---|
| Video ID | `t4_n23_nevla` |
| Target slot | Fri 08 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished and queued in `episodes/` |
| Existing episode | none, new story |
| Core topic and summary | The half-golden mongoose at Yudhishthira’s sacrifice |
| Opening hook | इस नेवले का आधा शरीर सोने का था! |
| Narrative structure | Hook, set-up, turn, pay-off, clear ending |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 32 s, 75 words, 7 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 3.1 s | इस नेवले का आधा शरीर सोने का था! | Drawn in `productions/t4_n23_nevla/film.js` | court | slow push or pan | सोने |
| 2 | 3.1 to 8.8 s | युधिष्ठिर के यज्ञ में वह बोला, यह यज्ञ मुट्ठी भर सत्तू के बराबर भी नहीं। | Drawn in `productions/t4_n23_nevla/film.js` | court | slow push or pan | सत्तू |
| 3 | 8.8 to 12.7 s | अकाल में एक गरीब परिवार को, थोड़ा सत्तू मिला था। | Drawn in `productions/t4_n23_nevla/film.js` | court | slow push or pan | गरीब |
| 4 | 12.7 to 17.3 s | तभी भूखा अतिथि आया, और चारों ने अपना हिस्सा उसे दे दिया। | Drawn in `productions/t4_n23_nevla/film.js` | court | slow push or pan | अतिथि |
| 5 | 17.3 to 21.2 s | वह अतिथि स्वयं धर्म थे, और पूरा परिवार स्वर्ग गया। | Drawn in `productions/t4_n23_nevla/film.js` | court | slow push or pan | धर्म |
| 6 | 21.2 to 25.0 s | उसी सत्तू में लोटकर, नेवला आधा सोने का हो गया। | Drawn in `productions/t4_n23_nevla/film.js` | court | slow push or pan | आधा |
| 7 | 25.0 to 31.8 s | बाकी आधा नहीं हुआ, क्योंकि वैसा दान फिर नहीं मिला। | Drawn in `productions/t4_n23_nevla/film.js` | court | slow push or pan | दान |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |

## Characters

- **king** (ready): Base king rig, standing and seated: lean build, dusty cream dhoti, antique gold crown, one shoulder cloth in muted olive. Two-bone arms, turnable head, kneel pose.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). Chosen by Rahul on 22 Dec.
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: none
- New costumes or faces on an existing rig: none
- New sets: none
- Props: see film.js
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Ashvamedhika Parva 90

- <https://www.sacred-texts.com/hin/m14/m14090.htm>

**Take care:** Keep every figure respectful.

## Render

```bash
# after productions/t4_n23_nevla/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n23_nevla /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n23_nevla out t4_n23_nevla 955
```

The build script mixes the sound when the film folder has a `voice/` folder.

## Dependencies and approvals

- [x] Hindi lettering: Noto Serif Devanagari Bold, chosen by Rahul on 22 Dec
- [ ] Viraj version chosen for the mood
- [ ] New rigs and sets above drawn and approved as stills
- [ ] `state/posted.json` checked: this story has not gone out in the old look meanwhile
- [ ] Chapter references rechecked at script lock
- [ ] Ending, music and thumbnail checked. Only then is it added to `episodes/`

## Quality check

- [ ] Reads as an illustrated storybook, not 3D, anime, slides or the old puppet look
- [ ] Hook subject large and clear in the first frame, hook text readable at once
- [ ] Same face, costume and proportions in every shot; weapons and hands correct
- [ ] No sliding feet, frozen actor or repeated leaf pattern; every join is a clean cut
- [ ] Captions correct in Hindi, never on a face, readable on a phone
- [ ] Picture matches the spoken line in every shot; the story is complete in one film
- [ ] Whole MP4 watched with sound, not only stills
- [ ] ffprobe: 1080×1920, 30 fps, h264, yuv420p, expected frame count
