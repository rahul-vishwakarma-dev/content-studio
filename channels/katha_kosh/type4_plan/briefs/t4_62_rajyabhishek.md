# राम के अभिषेक का जल कहाँ से आया?

| | |
|---|---|
| Video ID | `t4_62_rajyabhishek` |
| Target slot | Wed 20 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `62_ram_rajyabhishek` |
| Core topic and summary | Vanaras fetch water from four seas and five hundred rivers for Ram's coronation |
| Opening hook | राम के राज्याभिषेक के लिए, वानर चारों समुद्रों का जल लाए थे! |
| Narrative structure | Impossible errand, race against dawn, four seas, arrival, abhishek |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 31 s, 59 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

An event description becomes a mission with a deadline. A bright finale for the 30 days.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.0 s | राम के राज्याभिषेक के लिए, वानर चारों समुद्रों का जल लाए थे! | A vanara leaps through cloud holding a shining pot, large and joyful, the sea far below. | sky | 3% push-in, cloth streams | चारों समुद्र |
| 2 | 6.0 to 11.5 s | सुग्रीव ने सोने के घड़े दिए, कहा, सुबह से पहले लौटना। | Four vanaras take pots under brass lamps; the sky in the arch is deep night. | court | slow pan along the pots | सुबह से पहले |
| 3 | 11.5 to 16.5 s | सुषेण पूरब गए, ऋषभ दक्षिण, गवय पश्चिम, और नल उत्तर। | Four stacked strips of sea, each its own colour and moon, a small leaper in each. | ocean | slow tilt down the four strips | चार दिशाएँ |
| 4 | 16.5 to 21.0 s | और पाँच सौ नदियों का जल भी लाया गया। | Many thin rivers meet like a painted tree; pots dip in one after another. | river | slow pull-out | पाँच सौ नदियाँ |
| 5 | 21.0 to 25.0 s | भोर हुई, और सारे घड़े अयोध्या पहुँच गए। | First light through the arch. Rows of wet shining pots; Hanuman sets down the last one. | court | slow pan to Hanuman | अयोध्या |
| 6 | 25.0 to 31.0 s | उसी जल से वशिष्ठ ने राम का अभिषेक किया। | Ram seated with Sita beside him; one clear stream of water catches the dawn. Lamps rise in rows. | court | gentle pull-out, hold 1.5 s | अभिषेक |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |
| ocean | dark rocks and spray | layered painted wave strips | horizon, moon or low sun | moon path on the water | #26374f sea, #4c5466 foam, #faf3e2 moon |
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |

## Characters

- **vanaras** (to build): Vanara group from the Hanuman rig in browns and greys: Angad, Jambavan silhouette, Sushena, Rishabha, Gavaya, Nala.
- **hanuman** (to build): Hanuman: russet-gold fur #a8733f, red-brown loincloth, small gold crown, long tail as a spline, mace resting on the shoulder away from the body. Full-size and tiny-size scales.
- **ram** (to build): Shri Ram on the warrior rig: soft blue-grey skin #6f8797, bark cloth in the forest and ochre silk in Ayodhya, longbow vertical in the left hand.
- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **attendants** (to build): Crowd strip: five overlapping courtiers or soldiers in shadow tones, heads and shoulders only, each breathing off-beat.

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
- New costumes or faces on an existing rig: none
- New sets: none
- Props: jewelled water pots, four sea colours
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Valmiki Ramayana, Yuddha 128: four pots for the four seas (Sushena east, Rishabha south, Gavaya west, Nala north) and water from five hundred rivers.

- <https://sanskritdocuments.org/sites/valmikiramayan/yuddha/sarga128/yuddha_128_prose.htm>

**Take care:** Ram and Sita are shown together, front-facing, equal light.

## Render

```bash
# after productions/t4_62_rajyabhishek/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_62_rajyabhishek /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_62_rajyabhishek out t4_62_rajyabhishek 930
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
