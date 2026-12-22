# कैकेयी ने पहले दशरथ की जान बचाई थी

| | |
|---|---|
| Video ID | `t4_53_kaikeyi` |
| Target slot | Thu 07 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `53_kaikeyi_vardan` |
| Core topic and summary | The queen everyone blames once saved Dasharatha in battle, which is where the two boons came from |
| Opening hook | जिस कैकेयी को सब कोसते हैं, उसी ने दशरथ की जान बचाई थी! |
| Narrative structure | Reputation reversed, battle, rescue, reward, irony |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 65 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

Leads with the reversal (villain as rescuer) instead of a question, and ends on the irony of the same boons.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.5 s | जिस कैकेयी को सब कोसते हैं, उसी ने दशरथ की जान बचाई थी! | Kaikeyi, large, drives the chariot straight at us with the king slumped behind her. | battlefield | 3% push-in, chariot sways | जान बचाई |
| 2 | 6.5 to 12.5 s | देवताओं के लिए लड़ते हुए राजा दशरथ बुरी तरह घायल हो गए। | Asura silhouettes in dust. Dasharatha's bow drops; he holds the rail. | battlefield | slow pan with the falling bow | दशरथ |
| 3 | 12.5 to 19.0 s | कहते हैं, रथ का पहिया निकला, तो कैकेयी ने अपना हाथ लगा दिया। | Close on her hand set firmly at the wheel hub, her face steady above it. No injury shown. | battlefield | 2% push-in to the hand | अपना हाथ |
| 4 | 19.0 to 22.0 s | वह राजा को सुरक्षित निकाल लाईं। | The chariot rests under trees. She gives him water in warm slanting light. | forest | gentle pan | सुरक्षित |
| 5 | 22.0 to 27.5 s | राजा ने दो वरदान दिए। कैकेयी बोलीं, समय आने पर माँगूँगी। | Two small lights rest in his palms. She closes his fingers over them. | forest | push to the hands | दो वरदान |
| 6 | 27.5 to 34.0 s | और उन्हीं दो वरदानों ने राम को वनवास भेज दिया। | Years later. The two lights now burn red beside the throne; Ram's silhouette walks out through the arch. | court | slow pull-out, hold 1.5 s | राम को वनवास |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |

## Characters

- **kaikeyi** (to build): Kaikeyi on the queen rig: deep green silk, reins in both hands.
- **dasharatha** (to build): Dasharatha on the king rig: greying beard, bronze armour.
- **horses** (to build): Four-horse team, side view, white or dawn-red, planted gallop and standing idle.
- **asuras** (to build): Asura silhouettes with ember eyes, three heights, readable outlines, no gore.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: horses, asuras
- New costumes or faces on an existing rig: kaikeyi, dasharatha
- New sets: battlefield, forest
- Props: war chariot with separate wheel and axle
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Two boons for saving the wounded king: Valmiki Ramayana, Ayodhya 9. The hand at the axle is from later tellings (Brahma Purana), so the line says 'कहते हैं'.

- <https://sanskritdocuments.org/sites/valmikiramayan/ayodhya/sarga9/ayodhya_9_prose.htm>
- <https://en.wikipedia.org/wiki/Kaikeyi>

**Take care:** Neither excuse nor abuse her. No mangled hand.

## Render

```bash
# after productions/t4_53_kaikeyi/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_53_kaikeyi /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_53_kaikeyi out t4_53_kaikeyi 1020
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
