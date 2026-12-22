# कुछ पल रुके, धरती पर युग बीत गए

| | |
|---|---|
| Video ID | `t4_n02_kakudmi` |
| Target slot | Wed 30 Dec 2026, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | King Kakudmi takes his daughter to Brahma for advice and returns to find 27 chaturyugas gone |
| Opening hook | राजा ब्रह्मा से मिलकर लौटा, तो धरती पर युग बीत चुके थे! |
| Narrative structure | Time shock, simple errand, short wait, reveal, new world, wedding |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 65 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.0 s | राजा ब्रह्मा से मिलकर लौटा, तो धरती पर युग बीत चुके थे! | The king and his tall daughter stand at a cloud edge and look down, stunned, at a changed earth. | heaven | 3% push-in on both faces | युग बीत चुके थे |
| 2 | 6.0 to 11.5 s | राजा ककुद्मी को बेटी रेवती के लिए योग्य वर चाहिए था। | Father and daughter over a row of painted portraits; he shakes his head at each. | court | slow pan along the portraits | रेवती |
| 3 | 11.5 to 17.5 s | ब्रह्मलोक में गीत चल रहा था, तो वे कुछ पल रुक गए। | Brahma listens to music with closed eyes. The two wait politely at the side. | heaven | 2% push-in | कुछ पल |
| 4 | 17.5 to 22.0 s | ब्रह्मा हँसे, इतनी देर में सत्ताईस चतुर्युग बीत गए। | Behind Brahma, 27 small suns rise and set in one arc. | heaven | still, suns move | सत्ताईस चतुर्युग |
| 5 | 22.0 to 27.5 s | नीचे सब बदल चुका था, लोग भी छोटे हो गए थे। | On the river bank tall Revati and her father tower over small villagers and a new city. | river | slow pull-out | सब बदल चुका |
| 6 | 27.5 to 34.0 s | वहीं रेवती का विवाह, कृष्ण के भाई बलराम से हुआ। | Balarama touches her shoulder with the plough; she comes to his height. Petals fall. | river | gentle push, hold 1.5 s | बलराम |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| heaven | soft cloud bank | lotus seat or gate on painted clouds | tall pale arches and stars | glow from the deity's halo | #4d5458 cloud, #faf3e2 light, #c99a4a gold |
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |

## Characters

- **king** (to build): Base king rig, standing and seated: lean build, dusty cream dhoti, antique gold crown, one shoulder cloth in muted olive. Two-bone arms, turnable head, kneel pose.
- **revati** (to build): Revati on the queen rig at 1.35 scale: cream and gold sari, old-age jewellery.
- **brahma** (to build): Brahma on the seated sage rig: three visible faces, white beard, cream robe, manuscript and water pot, lotus seat.
- **balarama** (to build): Balarama on the king rig: fair skin, blue-grey cloth, wooden plough upright on the far shoulder.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: king, queen, sage
- New costumes or faces on an existing rig: revati, brahma, balarama
- New sets: court, heaven, river
- Props: musicians of heaven as silhouettes, ruined and new city of Kushasthali, later Dwarka
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Bhagavata Purana 9.3: Brahma says 27 chaturyugas have passed while they waited for the music to end. Balarama lowering Revati's height with his plough is in other Puranas.

- <https://en.wikipedia.org/wiki/Kakudmi>
- <https://vedabase.io/en/library/sb/9/3/32/>

**Take care:** Do not convert the wait into minutes; no text gives a modern duration.

## Render

```bash
# after productions/t4_n02_kakudmi/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n02_kakudmi /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n02_kakudmi out t4_n02_kakudmi 1020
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
