# यमराज ने एक बच्चे के सामने हाथ जोड़े

| | |
|---|---|
| Video ID | `t4_52_nachiketa` |
| Target slot | Sat 26 Dec 2026, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished. Waits for Rahul's voice choice, then it is queued |
| Existing episode | `52_nachiketa` |
| Core topic and summary | Yama apologises to the boy Nachiketa for keeping him waiting three nights unfed |
| Opening hook | मृत्यु के देवता यमराज, एक बच्चे के सामने हाथ जोड़े खड़े थे! |
| Narrative structure | Reversal of power, how he got there, wait, apology, the question no wealth could stop |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 29 s, 68 words, 7 shots (estimate, voice sets the final timing) |

## What changed from the old brief

The old hook is a summary. The new hook is a picture nobody expects: Death bowing to a child.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 4.6 s | मृत्यु के देवता यमराज, एक बच्चे के सामने हाथ जोड़े खड़े थे! | Yama, 45% of frame, lowers his head and folds his hands before a small boy on the steps. | yamalok | 3% push-in from low angle | यमराज |
| 2 | 4.6 to 9.2 s | पिता ने गुस्से में कह दिया था, जा, तुझे यमराज को दिया। | The father turns from the altar fire with a raised hand; the boy stands still with his bag. | hermitage | slow pan father to son | यमराज को देता हूँ |
| 3 | 9.2 to 13.1 s | नचिकेता सचमुच यमलोक पहुँचा, और तीन रात भूखा इंतज़ार किया। | Tiny figure at a huge closed gate. Two lamps burn lower and lower to count three nights. | yamalok | very slow pull-out | तीन रात |
| 4 | 13.1 to 16.2 s | यमराज लौटे, माफ़ी माँगी, और तीन वरदान दिए। | Yama kneels to offer a water pot. Three small flames rise over his palm. | yamalok | 2% push-in to the flames | तीन वरदान |
| 5 | 16.2 to 19.6 s | बालक ने पूछा, मरने के बाद क्या होता है? | Close on the boy's calm face lit by the third flame. Yama's eyes widen. | yamalok | still frame | मरने के बाद? |
| 6 | 19.6 to 22.7 s | धन और राज्य ठुकराकर, उसने यही ज्ञान लिया। | Gold, horses and a crown appear in mist and fade as he shakes his head. Only the flame remains. | heaven | slow push to the flame, hold 1.5 s | यही ज्ञान |
| 7 | 22.7 to 29.2 s | उत्तर मिला, शरीर मिटता है, आत्मा कभी नहीं मरती। | Teacher and pupil, the flame between them stays lit. | heaven | slow pull-out, then hold | आत्मा कभी |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| yamalok | dark stone rail | tall plain gate, stone steps | olive-grey mist with faint lamps | two green-gold lamps | #121212 stone, #3e5838 mist, #c99a4a lamps |
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |
| heaven | soft cloud bank | lotus seat or gate on painted clouds | tall pale arches and stars | glow from the deity's halo | #4d5458 cloud, #faf3e2 light, #c99a4a gold |

## Characters

- **nachiketa** (ready): Nachiketa: the standing boy in white cloth with a small shoulder bag.
- **yama** (ready): Yama: large, dark olive-grey skin, muted red cloth, broad crown, noose coiled at the belt, mace planted on the ground. Grave, never monstrous.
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
- Props: thin old cows as background strip, water pot offered by Yama
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Katha Upanishad 1.1: three nights without food, Yama's salutation and three boons, the third question refused and then answered.

- <https://www.wisdomlib.org/hinduism/book/katha-upanishad-shankara-bhashya/d/doc145156.html>
- <https://en.wikipedia.org/wiki/Nachiketa>

**Take care:** Yama is dignified, not frightening. The boy is brave, not rude.

## Render

```bash
# after productions/t4_52_nachiketa/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_52_nachiketa /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_52_nachiketa out t4_52_nachiketa 875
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
