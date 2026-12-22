# जब पहाड़ उड़ा करते थे

| | |
|---|---|
| Video ID | `t4_n05_mainaka` |
| Target slot | Fri 25 Dec 2026, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished. Waits for Rahul's voice choice, then it is queued |
| Existing episode | none, new story |
| Core topic and summary | Mountains once had wings; Mainaka escaped Indra and later offered Hanuman rest |
| Opening hook | पहले पहाड़ों के पंख होते थे, और वे उड़ते थे! |
| Narrative structure | Wonder, danger, punishment, one survivor, repayment |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 30 s, 71 words, 7 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 3.8 s | पहले पहाड़ों के पंख होते थे, और वे उड़ते थे! | A huge mountain with painted wings glides over a tiny village. | sky | 3% push-in from below | पंख |
| 2 | 3.8 to 7.3 s | वे जहाँ उतरते, वहाँ लोग डर से काँप उठते। | A shadow slides over the houses; lamps flicker, a mother looks up. | village | slow pan with the shadow | डर |
| 3 | 7.3 to 11.2 s | तब इंद्र ने वज्र से, पहाड़ों के पंख काट दिए। | Indra raises the vajra; wings turn to drifting cloud and the mountains settle. | sky | still, one soft flash | वज्र |
| 4 | 11.2 to 15.0 s | सिर्फ़ मैनाक बचा, वायुदेव ने उसे समुद्र में छिपा दिया। | Wind ribbons push one small winged peak under the waves. | ocean | slow tilt down below water | मैनाक |
| 5 | 15.0 to 18.1 s | बरसों बाद, वायुपुत्र हनुमान समुद्र लाँघ रहे थे। | Hanuman crosses the moonlit sea, large, mace on the far shoulder. | ocean | follow pan | वायुपुत्र |
| 6 | 18.1 to 22.3 s | मैनाक बाहर आया, आपके पिता का ऋण है, थोड़ा विश्राम कीजिए। | The gold peak rises. Hanuman touches it with one hand, smiles, and flies on. | ocean | slow pull-out, hold 1.5 s | पिता का ऋण |
| 7 | 22.3 to 30.3 s | हनुमान जी ने उसे छूकर धन्यवाद दिया, और लंका की ओर उड़ चले। | Hanuman lays a hand on the golden peak, then flies on to the moon. | ocean | slow pull-out, then hold | लंका |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |
| village | dark ferns and grass | tiled house, low wall, well, rangoli | hills and dusk sky | diya rows and window glow | #4c5466 sky, #65573f ground, #d9b13f lamps |
| ocean | dark rocks and spray | layered painted wave strips | horizon, moon or low sun | moon path on the water | #26374f sea, #4c5466 foam, #faf3e2 moon |

## Characters

- **indra** (ready): Indra on the king rig: taller crown, pale gold cloth, vajra held upright at the side.
- **hanuman** (ready): Hanuman: russet-gold fur #a8733f, red-brown loincloth, small gold crown, long tail as a spline, mace resting on the shoulder away from the body. Full-size and tiny-size scales.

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
- Props: winged mountains, three sizes, Mainaka rising from the sea with a gold peak
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Valmiki Ramayana, Sundara 1: winged mountains, Indra's vajra, Vayu hides Mainaka in the ocean, Mainaka offers rest and Hanuman only touches it.

- <https://en.wikipedia.org/wiki/Mainaka>

**Take care:** Hanuman does not stop to rest: his refusal is part of the text.

## Render

```bash
# after productions/t4_n05_mainaka/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n05_mainaka /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n05_mainaka out t4_n05_mainaka 909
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
