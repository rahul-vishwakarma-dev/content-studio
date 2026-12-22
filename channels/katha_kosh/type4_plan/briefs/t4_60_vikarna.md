# एक कौरव द्रौपदी के लिए बोला था

| | |
|---|---|
| Video ID | `t4_60_vikarna` |
| Target slot | Wed 13 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `60_draupadi_raksha` |
| Core topic and summary | Vikarna, a Kaurava prince, is the one who protests in the dice hall |
| Opening hook | पूरी सभा चुप थी, पर एक कौरव द्रौपदी के लिए खड़ा हुआ! |
| Narrative structure | Unexpected ally, silence, protest, Krishna's grace, price of honesty |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 32 s, 61 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

Moves the camera from the humiliation to the one voice against it. Krishna's protection stays, so the original devotion is intact.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.0 s | पूरी सभा चुप थी, पर एक कौरव द्रौपदी के लिए खड़ा हुआ! | Vikarna rises, large, in a hall of seated shadows. One lamp lights only him. | court | 3% push-in | एक कौरव |
| 2 | 6.0 to 10.0 s | जुए में हारकर, पांडव सिर झुकाए बैठे थे। | Dice on the board in the foreground, bowed heads behind. Draupadi stands straight in the far light. | court | rack from dice to Draupadi by layer shift | जुए में |
| 3 | 10.0 to 14.5 s | विकर्ण बोला, यह अधर्म है, द्रौपदी दासी नहीं हैं। | Vikarna's open palm toward the elders. Bhishma's silhouette lowers its eyes. | court | slow pan along the elders | यह अधर्म है |
| 4 | 14.5 to 20.0 s | पर किसी ने नहीं सुना, तब द्रौपदी ने कृष्ण को पुकारा। | Draupadi closes her eyes and folds her hands. The lamps bend toward her. | court | 2% push-in | कृष्ण |
| 5 | 20.0 to 25.5 s | साड़ी का अंत ही नहीं आया, और अन्याय थककर गिर पड़ा। | Crimson cloth flows around the pillars like a river; Krishna's calm shape glows above. Draupadi remains fully covered and upright. | court | slow pull-out | अंत ही नहीं आया |
| 6 | 25.5 to 32.0 s | युद्ध में विकर्ण को मारकर, भीम भी दुखी हुए थे। | Dusk. Bhima kneels by a fallen violet cloth, head bowed. | battlefield | gentle push, hold 1.5 s | विकर्ण |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |

## Characters

- **vikarna** (to build): Vikarna on the king rig: young Kaurava prince, muted violet cloth.
- **draupadi** (to build): Draupadi on the queen rig: crimson sari, open dark hair, dignified standing pose, always fully draped.
- **krishna** (to build): Krishna on the king rig: dusk-blue skin #5d7893, ochre dhoti, single peacock feather, no weapon unless the shot names it. Calm half smile.
- **attendants** (to build): Crowd strip: five overlapping courtiers or soldiers in shadow tones, heads and shoulders only, each breathing off-beat.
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

- New rigs to draw for this film: attendants
- New costumes or faces on an existing rig: vikarna, draupadi
- New sets: none
- Props: dice board, endless cloth as a river of crimson
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Sabha Parva: Vikarna alone among the Kauravas argues for Draupadi; later Bhima kills him with regret (Drona Parva).

- <https://en.wikipedia.org/wiki/Vikarna>

**Take care:** No pulling at cloth in close-up and no leering. Dushasana appears only as a shadow.

## Render

```bash
# after productions/t4_60_vikarna/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_60_vikarna /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_60_vikarna out t4_60_vikarna 960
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
