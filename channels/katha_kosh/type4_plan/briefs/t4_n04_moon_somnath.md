# चाँद घटता-बढ़ता क्यों है?

| | |
|---|---|
| Video ID | `t4_n04_moon_somnath` |
| Target slot | Mon 04 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Daksha's curse on the Moon and Shiva's half-relief at Somnath |
| Opening hook | चाँद हर महीने घटता है, क्योंकि उसे एक ससुर का श्राप लगा था! |
| Narrative structure | Everyday sight, unfair husband, curse, fading, half mercy |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 32 s, 61 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.5 s | चाँद हर महीने घटता है, क्योंकि उसे एक ससुर का श्राप लगा था! | Chandra, large, holds up a fading arm of light while the moon behind him thins. | sky | 3% push-in | ससुर का श्राप |
| 2 | 6.5 to 10.5 s | दक्ष की सत्ताईस बेटियाँ चंद्रमा की पत्नियाँ थीं। | 27 lamps in a curve, each with a faint woman's face in the flame. | heaven | slow pan along the lamps | सत्ताईस |
| 3 | 10.5 to 14.5 s | पर वह सिर्फ़ रोहिणी के पास रहते थे। | One lamp burns bright beside Chandra; the others dim. | heaven | 2% push-in to the bright lamp | रोहिणी |
| 4 | 14.5 to 20.0 s | दुखी बेटियों की बात सुनकर, दक्ष ने क्षय का श्राप दिया। | Daksha raises his staff; silver drains from Chandra's cloth. | heaven | still, colour drains | क्षय |
| 5 | 20.0 to 24.5 s | चंद्रमा ने समुद्र किनारे शिव जी की पूजा की। | A pale small Chandra kneels at a Shivling in the moonless surf. | ocean | slow pull-out | शिव जी |
| 6 | 24.5 to 32.0 s | शिव बोले, पंद्रह दिन घटोगे, पंद्रह दिन बढ़ोगे। वही जगह सोमनाथ है। | Shiva's huge soft shape over the sea; the moon fills again above the shrine. | ocean | tilt up to the moon, hold 1.5 s | सोमनाथ |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |
| heaven | soft cloud bank | lotus seat or gate on painted clouds | tall pale arches and stars | glow from the deity's halo | #4d5458 cloud, #faf3e2 light, #c99a4a gold |
| ocean | dark rocks and spray | layered painted wave strips | horizon, moon or low sun | moon path on the water | #26374f sea, #4c5466 foam, #faf3e2 moon |

## Characters

- **chandra** (to build): Chandra on the king rig: ivory skin, silver-blue cloth, thin crescent behind the crown, cool rim light instead of amber.
- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **queen** (to build): Base standing woman rig built from devotee(): full-height sari, covered head option, walk and fold-hands poses.
- **shiva** (to build): Shiva: ash-grey blue skin, tiger cloth, crescent, matted hair, snake as a quiet ornament, trident planted upright beside him. Large and dominant in frame.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: shiva
- New costumes or faces on an existing rig: chandra
- New sets: ocean
- Props: 27 star lamps, Shivling on the shore, moon phases
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Shiva Purana, Kotirudra: Daksha's curse of consumption for favouring Rohini; Shiva's relief gives a fortnight of decline and one of growth; origin of Somnath.

- <https://greenmesg.org/bharatavarsha/scriptures/puranas/shiva_purana/koti_rudra_samhita/somanatha_jyotirlinga.php>
- <https://en.wikipedia.org/wiki/Chandra>

**Take care:** Add 'पुराण कथा' on the cover so the first line is not read as science. No modern temple building in the last shot.

## Render

```bash
# after productions/t4_n04_moon_somnath/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n04_moon_somnath /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n04_moon_somnath out t4_n04_moon_somnath 960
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
