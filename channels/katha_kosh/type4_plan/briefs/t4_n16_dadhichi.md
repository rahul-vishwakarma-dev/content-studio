# इंद्र का वज्र हड्डियों से बना था

| | |
|---|---|
| Video ID | `t4_n16_dadhichi` |
| Target slot | Wed 20 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Dadhichi gives up his body so the gods can make the vajra |
| Opening hook | इंद्र का वज्र, एक ऋषि की हड्डियों से बना था! |
| Narrative structure | Strange weapon, unbeatable enemy, unbearable request, yes, victory |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 29 s, 55 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 5.0 s | इंद्र का वज्र, एक ऋषि की हड्डियों से बना था! | The vajra, large, turns slowly in Indra's hand; a sage's calm face shows in its light. | sky | 3% push-in to the weapon | हड्डियों से |
| 2 | 5.0 to 10.0 s | वृत्रासुर को, कोई भी हथियार हरा नहीं पा रहा था। | Vritra's shape blocks half the sky; small gods lower broken weapons. | battlefield | slow tilt up | वृत्रासुर |
| 3 | 10.0 to 14.0 s | उपाय एक ही था, दधीचि ऋषि की हड्डियाँ। | Indra stands at the hut door, unable to speak. | hermitage | 2% push-in on Indra | दधीचि |
| 4 | 14.0 to 18.0 s | देवता कैसे माँगते? पर दधीचि मुस्कुराकर मान गए। | The old sage smiles, sets his staff aside and touches the ground. | hermitage | slow pan to his face | मुस्कुराकर |
| 5 | 18.0 to 22.0 s | उन्होंने ध्यान में बैठकर, अपनी देह छोड़ दी। | He sits by the river of light; the lamp flame grows steady, then rises. | hermitage | still, only light moves | देह छोड़ दी |
| 6 | 22.0 to 29.0 s | उसी वज्र से वृत्र हारा, और दधीचि सबसे बड़े दानी कहलाए। | One clean line of light parts the dark sky; morning over a quiet hut. | sky | slow pull-out, hold 1.5 s | सबसे बड़े दानी |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |

## Characters

- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **indra** (to build): Indra on the king rig: taller crown, pale gold cloth, vajra held upright at the side.
- **asuras** (to build): Asura silhouettes with ember eyes, three heights, readable outlines, no gore.
- **king** (to build): Base king rig, standing and seated: lean build, dusty cream dhoti, antique gold crown, one shoulder cloth in muted olive. Two-bone arms, turnable head, kneel pose.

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
- Props: vajra, Vritra as a mountain-high silhouette
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Vana Parva 100 (Ganguli): Dadhicha gives up his body willingly and Tvashtri makes the vajra from the bones to kill Vritra.

- <https://sacred-texts.com/hin/m03/m03100.htm>
- <https://en.wikipedia.org/wiki/Dadhichi>

**Take care:** No bones or body on screen. 'सबसे बड़े दानी' is praise from tradition, not a quotation.

## Render

```bash
# after productions/t4_n16_dadhichi/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n16_dadhichi /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n16_dadhichi out t4_n16_dadhichi 870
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
