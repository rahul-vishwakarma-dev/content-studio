# मिट्टी के ढेर में दो आँखें

| | |
|---|---|
| Video ID | `t4_n24_sukanya` |
| Target slot | Sat 09 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished and queued in `episodes/` |
| Existing episode | none, new story |
| Core topic and summary | Sukanya, Chyavana and the Ashvins |
| Opening hook | मिट्टी के ढेर में दो आँखें चमकीं, राजकुमारी ने काँटा चुभा दिया! |
| Narrative structure | Hook, set-up, turn, pay-off, clear ending |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 31 s, 73 words, 7 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 4.6 s | मिट्टी के ढेर में दो आँखें चमकीं, राजकुमारी ने काँटा चुभा दिया! | Drawn in `productions/t4_n24_sukanya/film.js` | forest | slow push or pan | आँखें |
| 2 | 4.6 to 8.5 s | वह ढेर नहीं, तप में बैठे बूढ़े च्यवन ऋषि थे। | Drawn in `productions/t4_n24_sukanya/film.js` | forest | slow push or pan | च्यवन |
| 3 | 8.5 to 12.3 s | भूल का मान रखकर, सुकन्या ने उन्हीं से विवाह किया। | Drawn in `productions/t4_n24_sukanya/film.js` | forest | slow push or pan | सुकन्या |
| 4 | 12.3 to 16.9 s | अश्विनी कुमार बोले, इन्हें जवान कर देंगे, पर पति को पहचानना होगा। | Drawn in `productions/t4_n24_sukanya/film.js` | forest | slow push or pan | जवान |
| 5 | 16.9 to 20.4 s | तीनों सरोवर में उतरे, और एक जैसे होकर निकले। | Drawn in `productions/t4_n24_sukanya/film.js` | forest | slow push or pan | तीनों |
| 6 | 20.4 to 24.6 s | सुकन्या ने ध्यान से देखा, और सही पति को चुन लिया। | Drawn in `productions/t4_n24_sukanya/film.js` | forest | slow push or pan | सही |
| 7 | 24.6 to 31.1 s | च्यवन को जवानी मिली, और दोनों सुख से रहे। | Drawn in `productions/t4_n24_sukanya/film.js` | forest | slow push or pan | सुख |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |

## Characters

- **sage** (ready): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.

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

Mahabharata, Vana Parva 122-123

- <https://en.wikipedia.org/wiki/Sukanya>

**Take care:** Keep every figure respectful.

## Render

```bash
# after productions/t4_n24_sukanya/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n24_sukanya /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n24_sukanya out t4_n24_sukanya 932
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
