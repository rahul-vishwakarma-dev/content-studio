# वे फूल जो कभी नहीं मुरझाए

| | |
|---|---|
| Video ID | `t4_59_shabari` |
| Target slot | Thu 14 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `59_shabri_guru` |
| Core topic and summary | Flowers in Matanga's forest, born of his disciples' sweat, still fresh when Shabari shows them to Ram |
| Opening hook | इस जंगल के फूल मुरझाते नहीं थे, क्योंकि वे पसीने से बने थे! |
| Narrative structure | Wonder, origin, promise, lifelong wait, arrival |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 66 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

Shabari's berries were already told in episode 06. This brief uses a detail of the same meeting that few people know.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.5 s | इस जंगल के फूल मुरझाते नहीं थे, क्योंकि वे पसीने से बने थे! | White flowers glow, large in front. Behind them old Shabari touches one petal. | forest | 3% push-in through the flowers | पसीने से |
| 2 | 6.5 to 12.0 s | मतंग ऋषि के शिष्य, गुरु के लिए भारी बोझ ढोते थे। | Three disciples walk uphill with firewood; drops shine on their foreheads. | forest | follow pan | शिष्य |
| 3 | 12.0 to 17.0 s | उनके पसीने की बूँदें जहाँ गिरीं, वहाँ फूल खिल गए। | A drop meets the soil and a white flower opens in one slow move. | forest | slow tilt down to the ground | बूँदें |
| 4 | 17.0 to 22.5 s | जाते हुए गुरु ने शबरी से कहा, राम यहाँ ज़रूर आएँगे। | The old sage fades into altar light. Young Shabari bows alone. | hermitage | 2% push-in | राम आएँगे |
| 5 | 22.5 to 27.5 s | शबरी बूढ़ी हो गईं, पर हर दिन राह सजाती रहीं। | Same frame and same hut; her hair is now white, the path lined with fresh petals. | hermitage | matched frame, clean cut | हर दिन |
| 6 | 27.5 to 34.5 s | एक दिन राम आए, और शबरी ने उन्हें वही फूल दिखाए। | Ram and Lakshman stand among the flowers. Shabari, small and radiant, points to them. | forest | slow pull-out, hold 1.5 s | राम आए |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |

## Characters

- **shabari** (to build): Shabari on the queen rig, aged: white hair, bark-brown sari, leaf bowl.
- **ram** (to build): Shri Ram on the warrior rig: soft blue-grey skin #6f8797, bark cloth in the forest and ochre silk in Ayodhya, longbow vertical in the left hand.
- **lakshman** (to build): Lakshman on the warrior rig: warm fair skin, green-grey cloth, quiver, always half a head behind Ram.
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

- New rigs to draw for this film: none
- New costumes or faces on an existing rig: shabari
- New sets: none
- Props: glowing white wildflowers, leaf bowl, carry-loads of firewood
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Valmiki Ramayana, Aranya 73 (flowers from the sweat of Matanga's disciples that do not fade) and 74 (Shabari's meeting).

- <https://sanskritdocuments.org/sites/valmikiramayan/aranya/sarga73/aranya_73_prose.htm>

**Take care:** Shabari's community is not used as a label or a joke.

## Render

```bash
# after productions/t4_59_shabari/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_59_shabari /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_59_shabari out t4_59_shabari 1035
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
