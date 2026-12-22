# जो अपने भाई को पकाकर खिलाता था

| | |
|---|---|
| Video ID | `t4_n21_vatapi` |
| Target slot | Wed 06 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished and queued in `episodes/` |
| Existing episode | none, new story |
| Core topic and summary | Agastya digests the demon Vatapi |
| Opening hook | एक असुर मेहमानों को अपना ही भाई पकाकर खिलाता था! |
| Narrative structure | Hook, set-up, turn, pay-off, clear ending |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 29 s, 68 words, 7 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 3.8 s | एक असुर मेहमानों को अपना ही भाई पकाकर खिलाता था! | Drawn in `productions/t4_n21_vatapi/film.js` | forest | slow push or pan | भाई |
| 2 | 3.8 to 7.3 s | वातापि मेढ़ा बन जाता, और इल्वल उसे परोस देता। | Drawn in `productions/t4_n21_vatapi/film.js` | forest | slow push or pan | वातापि, इल्वल |
| 3 | 7.3 to 11.2 s | फिर वह पुकारता, और वातापि पेट चीरकर बाहर आ जाता। | Drawn in `productions/t4_n21_vatapi/film.js` | forest | slow push or pan | पेट |
| 4 | 11.2 to 15.0 s | एक दिन अगस्त्य ऋषि आए, और सारा भोजन खा गए। | Drawn in `productions/t4_n21_vatapi/film.js` | forest | slow push or pan | अगस्त्य |
| 5 | 15.0 to 16.9 s | इल्वल चिल्लाया, वातापि, बाहर आओ! | Drawn in `productions/t4_n21_vatapi/film.js` | forest | slow push or pan | बाहर |
| 6 | 16.9 to 21.5 s | ऋषि ने पेट पर हाथ फेरा और बोले, वह तो पच गया। | Drawn in `productions/t4_n21_vatapi/film.js` | forest | slow push or pan | पच |
| 7 | 21.5 to 29.2 s | इल्वल ने हाथ जोड़े, और वह छल हमेशा के लिए खत्म हुआ। | Drawn in `productions/t4_n21_vatapi/film.js` | forest | slow push or pan | खत्म |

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

Mahabharata, Vana Parva 96-99

- <https://www.sacred-texts.com/hin/m03/m03099.htm>

**Take care:** Keep every figure respectful.

## Render

```bash
# after productions/t4_n21_vatapi/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n21_vatapi /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n21_vatapi out t4_n21_vatapi 875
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
