# भाई के लिए जला दिए अपने पंख

| | |
|---|---|
| Video ID | `t4_54_sampati` |
| Target slot | Sun 17 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `54_sampati` |
| Core topic and summary | Sampati shields his brother Jatayu from the Sun and loses his wings, which return when he helps find Sita |
| Opening hook | भाई को बचाने के लिए, इस पक्षी ने अपने पंख जला लिए! |
| Narrative structure | Sacrifice, race, fall, long wait, service, return |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 64 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

Sampati was a helper in the old script. He is now the hero, and the wings pay off the first line. Pairs with the morning film about Aruna, his father.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.0 s | भाई को बचाने के लिए, इस पक्षी ने अपने पंख जला लिए! | Sampati spreads huge grey wings over smaller Jatayu; the wing edges glow gold. | sky | 3% push-in | पंख जला लिए |
| 2 | 6.0 to 11.0 s | संपाती और जटायु, सूर्य तक उड़ने की होड़ लगा बैठे। | Two birds climb side by side through cloud layers. | sky | slow tilt up with them | सूर्य तक |
| 3 | 11.0 to 16.5 s | जटायु झुलसने लगा, तो संपाती ने पंख फैलाकर उसे ढक लिया। | The sun disc fills the top of frame. One shadow falls over the other bird. | sky | still, light pulses | ढक लिया |
| 4 | 16.5 to 22.5 s | पंख जल गए, और वह बरसों एक पर्वत पर अकेला पड़ा रहा। | Wingless shape on a ledge; seasons of haze pass behind him. | mountain | very slow pull-out | बरसों अकेला |
| 5 | 22.5 to 28.5 s | फिर वानर सीता को खोजते आए, और उसने लंका का पता बताया। | Vanaras lean in. Sampati looks across the dark sea to a point of gold. | ocean | slow pan to the horizon | लंका का पता |
| 6 | 28.5 to 33.5 s | उसी पल, उसके नए पंख निकल आए। | New red-gold feathers open one by one; the vanaras step back in wonder. He lifts off. | ocean | tilt up with him, hold 1.5 s | नए पंख |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |
| mountain | pine branch | snow ledge and rock seat | peaks in three hazy layers | cold moon with one warm lamp | #34435a peaks, #4c5466 snow shade, warm halo |
| ocean | dark rocks and spray | layered painted wave strips | horizon, moon or low sun | moon path on the water | #26374f sea, #4c5466 foam, #faf3e2 moon |

## Characters

- **bird_king** (to build): Great bird rig used for Garuda, Sampati and Jatayu: layered feather wings, spline neck, human-like eyes. Garuda in gold, Sampati in grey, Jatayu in brown.
- **surya** (to build): Surya on the king rig: copper skin, gold cloth, layered sun disc behind the head.
- **vanaras** (to build): Vanara group from the Hanuman rig in browns and greys: Angad, Jambavan silhouette, Sushena, Rishabha, Gavaya, Nala.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: bird_king
- New costumes or faces on an existing rig: vanaras
- New sets: none
- Props: burning feather edges as gold light, distant Lanka across the sea
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Valmiki Ramayana, Kishkindha 58 to 63: race to the Sun, wings burned while shielding Jatayu, Nishakara's prediction, wings restored after he tells of Sita.

- <https://en.wikipedia.org/wiki/Sampati>

**Take care:** Burning is shown as light at the feather edge, no suffering close-up.

## Render

```bash
# after productions/t4_54_sampati/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_54_sampati /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_54_sampati out t4_54_sampati 1005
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
