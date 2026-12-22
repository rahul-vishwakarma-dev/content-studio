# साँप-बिच्छू में ज़हर कहाँ से आया?

| | |
|---|---|
| Video ID | `t4_49_neelkanth` |
| Target slot | Mon 11 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `49_neelkanth` |
| Core topic and summary | Drops of Halahala that slipped from Shiva's palm were taken by snakes, scorpions and poisonous plants |
| Opening hook | साँप और बिच्छू में ज़हर, शिव जी की हथेली से गिरा था! |
| Narrative structure | Everyday question, world in danger, Shiva drinks, the spill, answer |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 33 s, 63 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

The old script tells the best-known part only. The new angle answers an everyday question from the same Bhagavata chapter.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.0 s | साँप और बिच्छू में ज़हर, शिव जी की हथेली से गिरा था! | Shiva, 45% of frame, cups a dark blue glow in his palm; one drop hangs from his fingers above a small snake. | mountain | 3% push-in on the drop | हथेली से गिरा |
| 2 | 6.0 to 10.5 s | समुद्र मंथन में अमृत से पहले, हलाहल विष निकला। | The sea darkens and blue smoke climbs. Tiny gods and asuras drop the rope and back away. | ocean | slow tilt up with the smoke | हलाहल |
| 3 | 10.5 to 16.0 s | संसार जलने लगा, तो सब शिव जी की शरण में आए। | Small figures with folded hands below Shiva's huge calm shape. | mountain | slow pull-out | शरण |
| 4 | 16.0 to 21.0 s | शिव जी ने पूरा विष हथेली में समेटकर पी लिया। | He raises the palm. A blue band of light settles at his throat and stays. Parvati watches, steady. | mountain | 2% push-in to the throat | पी लिया |
| 5 | 21.0 to 27.5 s | जो बूँदें छलक गईं, उन्हें साँप, बिच्छू और कुछ पौधों ने पी लिया। | Three drops fall on dark ground: a snake, a scorpion and a thorny plant each glow blue for a moment. | forest | pan across the three | बूँदें |
| 6 | 27.5 to 33.0 s | ज़हर उनमें रह गया, और महादेव नीलकंठ कहलाए। | Shiva in profile under the crescent, throat blue, the snake now resting quietly around his neck. | mountain | gentle push, hold 1.5 s | नीलकंठ |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| mountain | pine branch | snow ledge and rock seat | peaks in three hazy layers | cold moon with one warm lamp | #34435a peaks, #4c5466 snow shade, warm halo |
| ocean | dark rocks and spray | layered painted wave strips | horizon, moon or low sun | moon path on the water | #26374f sea, #4c5466 foam, #faf3e2 moon |
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |

## Characters

- **shiva** (to build): Shiva: ash-grey blue skin, tiger cloth, crescent, matted hair, snake as a quiet ornament, trident planted upright beside him. Large and dominant in frame.
- **parvati** (to build): Parvati on the queen rig: leaf-green and ochre sari, flowers in the hair, simple forest ornaments.
- **nagas** (to build): Three dark olive snakes with spline bodies, small hoods and flicking tongues.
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

- New rigs to draw for this film: nagas
- New costumes or faces on an existing rig: parvati
- New sets: mountain
- Props: dark blue poison as painted smoke, scorpion, thorn plant
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Bhagavata Purana 8.7: Shiva drinks Halahala; the drops that slipped were taken by scorpions, snakes, poisonous plants and other biting creatures (8.7.46).

- <https://vedabase.io/en/library/sb/8/7/46/>

**Take care:** Shiva is never shown in pain. The first line is a story claim, so the cover adds 'पुराण कथा'.

## Render

```bash
# after productions/t4_49_neelkanth/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_49_neelkanth /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_49_neelkanth out t4_49_neelkanth 990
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
