# कर्ण के कवच का पिछला जन्म

| | |
|---|---|
| Video ID | `t4_n08_sahasrakavacha` |
| Target slot | Sun 10 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Folk telling: the demon with a thousand armours loses 999 and is reborn as Karna with the last |
| Opening hook | कर्ण जिस कवच के साथ जन्मा, वह हज़ार में से आखिरी था! |
| Narrative structure | Mystery object, demon, slow war, escape, rebirth |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 64 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.0 s | कर्ण जिस कवच के साथ जन्मा, वह हज़ार में से आखिरी था! | A basket drifts at dawn; a small gold armour glows inside, large in the foreground. | river | 3% push-in to the glow | आखिरी कवच |
| 2 | 6.0 to 10.5 s | कहते हैं, एक असुर के पास हज़ार कवच थे। | The asura in layer on layer of gold plates, ember eyes, 45% of frame. | battlefield | slow tilt up the armour | हज़ार कवच |
| 3 | 10.5 to 15.5 s | एक कवच तोड़ने के लिए, बरसों का तप चाहिए था। | Two sages, Nara and Narayana: one sits in tapas while the other walks out to fight. | forest | slow pan from one to the other | बरसों का तप |
| 4 | 15.5 to 21.0 s | नर और नारायण ने, बारी बारी नौ सौ निन्यानवे तोड़ दिए। | Plates lift off as rings of light, faster and faster, then one is left. | battlefield | still, rings fly | 999 |
| 5 | 21.0 to 26.0 s | आखिरी कवच लेकर, वह सूर्यदेव की शरण में छिप गया। | A small shape vanishes into Surya's great disc. | sky | slow push into the light | सूर्यदेव |
| 6 | 26.0 to 33.5 s | वही सूर्यपुत्र कर्ण बना, और वही कवच उसे अर्जुन से बचाता रहा। | Kunti sets the basket on the water; the reflection shows a grown warrior in gold. | river | tilt down to the reflection, hold 1.5 s | सूर्यपुत्र कर्ण |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |

## Characters

- **asuras** (to build): Asura silhouettes with ember eyes, three heights, readable outlines, no gore.
- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **surya** (to build): Surya on the king rig: copper skin, gold cloth, layered sun disc behind the head.
- **warrior** (to build): Base warrior rig: bronze breastplate over dhoti, bow or mace held away from the body, kneel and draw poses.
- **queen** (to build): Base standing woman rig built from devotee(): full-height sari, covered head option, walk and fold-hands poses.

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
- New costumes or faces on an existing rig: surya
- New sets: none
- Props: armour plates that lift away, counter of 999 as fading rings, baby basket on water
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Folk and regional tradition (for example the Malayalam Krishnarjuna-vijayam). Not found in the critical Mahabharata, so 'कहते हैं' is required and the caption credits लोककथा.

- <https://sushmajee.com/biographies/bio-Sa-1/sahastrakavach.htm>

**Take care:** WEAKEST SOURCE IN THE PLAN. If no better source is found at script lock, drop it, pull the next evening film into this slot and leave that evening to the old look. Karna is not to be called evil.

## Render

```bash
# after productions/t4_n08_sahasrakavacha/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n08_sahasrakavacha /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n08_sahasrakavacha out t4_n08_sahasrakavacha 1005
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
