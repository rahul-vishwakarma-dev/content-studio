# सावित्री को मौत की तारीख पता थी

| | |
|---|---|
| Video ID | `t4_51_savitri` |
| Target slot | Tue 19 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `51_savitri` |
| Core topic and summary | Savitri married Satyavan knowing the exact day he would die, and out-thought Yama with her boons |
| Opening hook | सावित्री को पता था, उनके पति किस दिन मरेंगे, फिर भी विवाह किया! |
| Narrative structure | Dread with a date, countdown, pursuit, boons, trap closes |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 65 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

Tells the viewer the date at the start so every shot counts down to it. Adds the first, unselfish boon (her father-in-law's sight), which the old script skipped.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.5 s | सावित्री को पता था, उनके पति किस दिन मरेंगे, फिर भी विवाह किया! | Savitri, large, watches Satyavan chop wood; one dry leaf falls between them. | forest | 3% push-in on her eyes | किस दिन मरेंगे |
| 2 | 6.5 to 11.0 s | ठीक एक साल बाद, सत्यवान जंगल में गिर पड़े। | The same tree now bare. He rests his head in her lap; the axe lies flat. | forest | slow tilt down | एक साल बाद |
| 3 | 11.0 to 15.5 s | यमराज प्राण लेकर चले, सावित्री पीछे पीछे चल पड़ीं। | Yama walks into mist carrying a small thread of light. Savitri follows, foot after planted foot. | forest | follow pan | पीछे पीछे |
| 4 | 15.5 to 21.0 s | प्रसन्न होकर यम बोले, पति के प्राण छोड़, कुछ भी माँगो। | Yama turns, very tall; she folds her hands without lowering her eyes. | yamalok | 2% push-in | कुछ भी माँगो |
| 5 | 21.0 to 26.5 s | उन्होंने ससुर की आँखें माँगीं, राज्य माँगा, फिर सौ पुत्र माँगे। | Three lights appear one after another over Yama's palm. On the third, his expression changes. | yamalok | still, lights rise | सौ पुत्र |
| 6 | 26.5 to 34.0 s | पति के बिना सौ पुत्र कैसे? यमराज हार गए, सत्यवान जी उठे। | Dawn. Satyavan opens his eyes; new leaves open on the bare branch. | forest | slow pull-out, hold 1.5 s | यमराज हार गए |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |
| yamalok | dark stone rail | tall plain gate, stone steps | olive-grey mist with faint lamps | two green-gold lamps | #121212 stone, #3e5838 mist, #c99a4a lamps |

## Characters

- **savitri** (to build): Savitri on the queen rig: marigold sari, red bangles, steady face.
- **satyavan** (to build): Satyavan on the king rig without crown: bark cloth, axe laid flat on the ground.
- **yama** (to build): Yama: large, dark olive-grey skin, muted red cloth, broad crown, noose coiled at the belt, mace planted on the ground. Grave, never monstrous.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: none
- New costumes or faces on an existing rig: savitri, satyavan
- New sets: none
- Props: axe laid flat, thread of light carried by Yama, year shown by one tree through seasons
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Vana Parva 295 (Ganguli): she remembers Narada's words about the day; boons for the father-in-law's sight and kingdom, sons for her father, her own sons, then Satyavan's life.

- <https://sacred-texts.com/hin/m03/m03295.htm>

**Take care:** The boon list is shortened: her father's hundred sons are left out, nothing is invented. Yama 'हार गए' is affectionate; he blesses her in the picture.

## Render

```bash
# after productions/t4_51_savitri/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_51_savitri /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_51_savitri out t4_51_savitri 1020
```

The build script accepts silent films only today, so the audio step has to be added first.

## Dependencies and approvals

- [ ] Rahul approves the Hindi lettering (the iteration 04 look is the accepted base)
- [ ] Voice source settled (ElevenLabs credits or the stand-in voice)
- [ ] New rigs and sets above drawn and approved as stills
- [ ] `state/posted.json` checked: this story has not gone out in the old look meanwhile
- [ ] Chapter references rechecked at script lock
- [ ] Rahul approves the finished film. Only then is it added to `episodes/`

## Quality check

- [ ] Reads as an illustrated storybook, not 3D, anime, slides or the old puppet look
- [ ] Hook subject large and clear in the first frame, hook text readable at once
- [ ] Same face, costume and proportions in every shot; weapons and hands correct
- [ ] No sliding feet, frozen actor or repeated leaf pattern; every join is a clean cut
- [ ] Captions correct in Hindi, never on a face, readable on a phone
- [ ] Picture matches the spoken line in every shot; the story is complete in one film
- [ ] Whole MP4 watched with sound, not only stills
- [ ] ffprobe: 1080×1920, 30 fps, h264, yuv420p, expected frame count
