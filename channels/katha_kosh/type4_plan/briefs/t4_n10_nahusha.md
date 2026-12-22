# स्वर्ग का राजा अजगर कैसे बना?

| | |
|---|---|
| Video ID | `t4_n10_nahusha` |
| Target slot | Sun 27 Dec 2026, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished. Waits for Rahul's voice choice, then it is queued |
| Existing episode | none, new story |
| Core topic and summary | Nahusha rules heaven, makes sages carry him, and one word turns him into a python |
| Opening hook | यह विशाल अजगर, कभी स्वर्ग का राजा था! |
| Narrative structure | Fall from the top, sudden power, arrogance, one word, redemption |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 29 s, 55 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 4.0 s | यह विशाल अजगर, कभी स्वर्ग का राजा था! | A massive python fills the frame; the faint mark of a crown shows on its head. | forest | 3% push-in to the crown mark | स्वर्ग का राजा |
| 2 | 4.0 to 10.0 s | इंद्र छिप गए, तो देवताओं ने राजा नहुष को सिंहासन दे दिया। | Nahusha climbs pale steps and sits on a throne too large for him. | heaven | slow tilt up the steps | नहुष |
| 3 | 10.0 to 14.5 s | घमंड ऐसा चढ़ा, कि ऋषियों से अपनी पालकी उठवाई। | Old sages bend under the poles; Nahusha lounges above. | heaven | follow pan | पालकी |
| 4 | 14.5 to 18.0 s | फिर चिल्लाया, सर्प, सर्प! यानी जल्दी चलो। | He leans out and stamps his foot near a small sage, Agastya, who stops walking. | heaven | 2% push-in on Agastya | सर्प, सर्प |
| 5 | 18.0 to 22.5 s | ऋषि अगस्त्य बोले, जा, तू सर्प ही बन जा! | A falling cloth stretches and coils into a python through the clouds. | sky | slow tilt down with the fall | सर्प ही बन जा |
| 6 | 22.5 to 29.0 s | हज़ारों साल बाद, युधिष्ठिर के उत्तरों ने उसे मुक्त किया। | Yudhishthira sits facing the python, unafraid; light lifts out of the coils as a king. | forest | gentle pull-out, hold 1.5 s | युधिष्ठिर |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |
| heaven | soft cloud bank | lotus seat or gate on painted clouds | tall pale arches and stars | glow from the deity's halo | #4d5458 cloud, #faf3e2 light, #c99a4a gold |
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |

## Characters

- **king_story** (ready): The story's own king on the king rig, with a cloth colour and crown shape used only in this film.
- **sage** (ready): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **python** (ready): Massive coiled python, bronze-olive scales, faint memory of a gold crown pattern on the head.
- **yudhishthira** (ready): Yudhishthira on the king rig in plain forest cloth, spear carried upright.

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
- Props: palanquin, heaven steps
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Udyoga 11 to 17 and Vana 178 to 181: ruler of heaven in Indra's absence, palanquin of sages, the word 'sarpa', Agastya's curse, freed by Yudhishthira.

- <https://www.wisdomlib.org/hinduism/book/devi-bhagavata-purana/d/doc57234.html>
- <https://sacred-texts.com/hin/m05/m05017.htm>
- <https://en.wikipedia.org/wiki/Nahusha>

**Take care:** Do not show the kick landing on a sage's head. Leave out his pursuit of Shachi.

## Render

```bash
# after productions/t4_n10_nahusha/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n10_nahusha /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n10_nahusha out t4_n10_nahusha 870
```

The build script mixes the sound when the film folder has a `voice/` folder.

## Dependencies and approvals

- [x] Hindi lettering: Noto Serif Devanagari Bold, chosen by Rahul on 22 Dec
- [ ] Voice source settled (ElevenLabs credits or the stand-in voice)
- [ ] New rigs and sets above drawn and approved as stills
- [ ] `state/posted.json` checked: this story has not gone out in the old look meanwhile
- [ ] Chapter references rechecked at script lock
- [ ] Voice settled by Rahul. Only then is it added to `episodes/`

## Quality check

- [ ] Reads as an illustrated storybook, not 3D, anime, slides or the old puppet look
- [ ] Hook subject large and clear in the first frame, hook text readable at once
- [ ] Same face, costume and proportions in every shot; weapons and hands correct
- [ ] No sliding feet, frozen actor or repeated leaf pattern; every join is a clean cut
- [ ] Captions correct in Hindi, never on a face, readable on a phone
- [ ] Picture matches the spoken line in every shot; the story is complete in one film
- [ ] Whole MP4 watched with sound, not only stills
- [ ] ffprobe: 1080×1920, 30 fps, h264, yuv420p, expected frame count
