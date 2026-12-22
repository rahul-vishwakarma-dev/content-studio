# यमराज ने एक बच्चे से माफ़ी क्यों माँगी?

| | |
|---|---|
| Video ID | `t4_52_nachiketa` |
| Target slot | Fri 01 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `52_nachiketa` |
| Core topic and summary | Yama apologises to the boy Nachiketa for keeping him waiting three nights unfed |
| Opening hook | मृत्यु के देवता यमराज, एक बच्चे के सामने हाथ जोड़कर खड़े हो गए! |
| Narrative structure | Reversal of power, how he got there, wait, apology, the question no wealth could stop |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 33 s, 63 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

The old hook is a summary. The new hook is a picture nobody expects: Death bowing to a child.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.5 s | मृत्यु के देवता यमराज, एक बच्चे के सामने हाथ जोड़कर खड़े हो गए! | Yama, 45% of frame, lowers his head and folds his hands before a small boy on the steps. | yamalok | 3% push-in from low angle | यमराज |
| 2 | 6.5 to 13.5 s | नचिकेता के पिता ने गुस्से में कह दिया था, तुझे यमराज को देता हूँ। | The father turns from the altar fire with a raised hand; the boy stands still with his bag. | hermitage | slow pan father to son | यमराज को देता हूँ |
| 3 | 13.5 to 19.0 s | बालक सचमुच यमलोक पहुँचा, और तीन रात भूखा इंतज़ार करता रहा। | Tiny figure at a huge closed gate. Two lamps burn lower and lower to count three nights. | yamalok | very slow pull-out | तीन रात |
| 4 | 19.0 to 23.0 s | यमराज लौटे, क्षमा माँगी, और तीन वरदान दिए। | Yama kneels to offer a water pot. Three small flames rise over his palm. | yamalok | 2% push-in to the flames | तीन वरदान |
| 5 | 23.0 to 27.5 s | बालक ने पूछा, मरने के बाद क्या होता है? | Close on the boy's calm face lit by the third flame. Yama's eyes widen. | yamalok | still frame | मरने के बाद? |
| 6 | 27.5 to 33.0 s | धन और राज्य ठुकराकर उसने यही ज्ञान लिया। | Gold, horses and a crown appear in mist and fade as he shakes his head. Only the flame remains. | heaven | slow push to the flame, hold 1.5 s | यही ज्ञान |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| yamalok | dark stone rail | tall plain gate, stone steps | olive-grey mist with faint lamps | two green-gold lamps | #121212 stone, #3e5838 mist, #c99a4a lamps |
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |
| heaven | soft cloud bank | lotus seat or gate on painted clouds | tall pale arches and stars | glow from the deity's halo | #4d5458 cloud, #faf3e2 light, #c99a4a gold |

## Characters

- **nachiketa** (to build): Nachiketa: the standing boy in white cloth with a small shoulder bag.
- **yama** (to build): Yama: large, dark olive-grey skin, muted red cloth, broad crown, noose coiled at the belt, mace planted on the ground. Grave, never monstrous.
- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: boy_stand, yama
- New costumes or faces on an existing rig: nachiketa
- New sets: hermitage, yamalok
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
bash studio/storybook2d/build.sh productions/t4_52_nachiketa out t4_52_nachiketa 990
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
