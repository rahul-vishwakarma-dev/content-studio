# जिन्होंने स्वर्ग जाने से मना किया

| | |
|---|---|
| Video ID | `t4_n25_mudgala` |
| Target slot | Sat 09 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished and queued in `episodes/` |
| Existing episode | none, new story |
| Core topic and summary | Mudgala refuses heaven |
| Opening hook | स्वर्ग का विमान लेने आया, और ऋषि मुद्गल ने मना कर दिया! |
| Narrative structure | Hook, set-up, turn, pay-off, clear ending |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 31 s, 72 words, 7 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 4.6 s | स्वर्ग का विमान लेने आया, और ऋषि मुद्गल ने मना कर दिया! | Drawn in `productions/t4_n25_mudgala/film.js` | forest | slow push or pan | मना |
| 2 | 4.6 to 9.2 s | वे खेत में गिरे दाने चुनकर जीते, और पहले अतिथि को खिलाते। | Drawn in `productions/t4_n25_mudgala/film.js` | forest | slow push or pan | दाने |
| 3 | 9.2 to 13.8 s | दुर्वासा बार बार सब खा गए, पर मुद्गल को क्रोध नहीं आया। | Drawn in `productions/t4_n25_mudgala/film.js` | forest | slow push or pan | दुर्वासा, क्रोध |
| 4 | 13.8 to 16.5 s | तब देवदूत बोला, चलिए, स्वर्ग आपका है। | Drawn in `productions/t4_n25_mudgala/film.js` | forest | slow push or pan | स्वर्ग |
| 5 | 16.5 to 19.6 s | मुद्गल ने पूछा, वहाँ कोई दोष भी है? | Drawn in `productions/t4_n25_mudgala/film.js` | forest | slow push or pan | दोष |
| 6 | 19.6 to 23.8 s | दूत बोला, पुण्य खत्म होते ही, वहाँ से गिरना पड़ता है। | Drawn in `productions/t4_n25_mudgala/film.js` | forest | slow push or pan | पुण्य |
| 7 | 23.8 to 30.7 s | मुद्गल ने विमान लौटाया, और ध्यान से मोक्ष पा लिया। | Drawn in `productions/t4_n25_mudgala/film.js` | forest | slow push or pan | मोक्ष |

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

Mahabharata, Vana Parva 260-261

- <https://mahabharata-online.github.io/3/258.html>

**Take care:** Keep every figure respectful.

## Render

```bash
# after productions/t4_n25_mudgala/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n25_mudgala /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n25_mudgala out t4_n25_mudgala 921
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
