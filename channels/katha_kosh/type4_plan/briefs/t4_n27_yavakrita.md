# रेत से गंगा पर बाँध

| | |
|---|---|
| Video ID | `t4_n27_yavakrita` |
| Target slot | Sun 10 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished and queued in `episodes/` |
| Existing episode | none, new story |
| Core topic and summary | Indra dams the Ganga with sand to teach Yavakrita |
| Opening hook | एक बूढ़ा मुट्ठी भर रेत से, गंगा पर बाँध बना रहा था! |
| Narrative structure | Hook, set-up, turn, pay-off, clear ending |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 29 s, 68 words, 7 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 4.6 s | एक बूढ़ा मुट्ठी भर रेत से, गंगा पर बाँध बना रहा था! | Drawn in `productions/t4_n27_yavakrita/film.js` | river | slow push or pan | रेत |
| 2 | 4.6 to 9.2 s | पास ही यवक्रीत, बिना पढ़े वेद पाने को तप कर रहा था। | Drawn in `productions/t4_n27_yavakrita/film.js` | river | slow push or pan | बिना, पढ़े |
| 3 | 9.2 to 12.7 s | वह हँसा, बाबा, रेत से गंगा कभी नहीं बँधेगी। | Drawn in `productions/t4_n27_yavakrita/film.js` | river | slow push or pan | हँसा, हँसा, |
| 4 | 12.7 to 15.8 s | बूढ़ा बोला, तो बिना मेहनत, विद्या कैसे मिलेगी? | Drawn in `productions/t4_n27_yavakrita/film.js` | river | slow push or pan | विद्या |
| 5 | 15.8 to 17.7 s | वह बूढ़ा देवराज इंद्र थे। | Drawn in `productions/t4_n27_yavakrita/film.js` | river | slow push or pan | इंद्र |
| 6 | 17.7 to 22.3 s | ज़िद से उसे वरदान तो मिला, पर घमंड ने उसे डुबो दिया। | Drawn in `productions/t4_n27_yavakrita/film.js` | river | slow push or pan | घमंड |
| 7 | 22.3 to 29.2 s | देवताओं ने समझाया, मेहनत से सीखी विद्या ही बड़ी है। | Drawn in `productions/t4_n27_yavakrita/film.js` | river | slow push or pan | मेहनत |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |

## Characters

- **sage** (ready): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **indra** (ready): Indra on the king rig: taller crown, pale gold cloth, vajra held upright at the side.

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

Mahabharata, Vana Parva 135-138

- <https://sacred-texts.com/hin/m03/m03135.htm>

**Take care:** Keep every figure respectful.

## Render

```bash
# after productions/t4_n27_yavakrita/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n27_yavakrita /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n27_yavakrita out t4_n27_yavakrita 875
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
