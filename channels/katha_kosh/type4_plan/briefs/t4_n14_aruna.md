# सूर्य के सारथी के पैर क्यों नहीं हैं?

| | |
|---|---|
| Video ID | `t4_n14_aruna` |
| Target slot | Sun 17 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Aruna, hatched too early by an impatient mother, becomes the dawn |
| Opening hook | सूर्यदेव का रथ चलाने वाले के पैर ही नहीं हैं! |
| Narrative structure | Strange charioteer, impatience, half-formed son, curse, dignity |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 32 s, 60 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 5.0 s | सूर्यदेव का रथ चलाने वाले के पैर ही नहीं हैं! | Aruna, large and proud, holds the reins; below the waist he is dawn cloud. | sky | 3% push-in | पैर ही नहीं |
| 2 | 5.0 to 10.5 s | माँ विनता के दो अंडे, पाँच सौ साल तक नहीं फूटे। | Vinata sits by two great eggs; seasons turn in the window. | hermitage | slow pull-out | पाँच सौ साल |
| 3 | 10.5 to 14.5 s | अधीर होकर उन्होंने एक अंडा खुद तोड़ दिया। | Her hand hesitates, then touches one shell. A line of red light opens. | hermitage | push to the hand | अधीर |
| 4 | 14.5 to 17.5 s | अंदर अरुण थे, आधे बने हुए। | A half-formed glowing son looks up at her; she covers her mouth. | hermitage | 2% push-in | आधे बने हुए |
| 5 | 17.5 to 24.0 s | दुखी अरुण बोले, माँ, दूसरे अंडे को समय देना, वही तुम्हें मुक्त करेगा। | He rises and looks back at the second egg, where a wing shadow stirs. | sky | slow tilt up | समय देना |
| 6 | 24.0 to 31.5 s | और वह सूर्य के आगे बैठ गए, रोज़ की पहली लाली बनकर। | The sun chariot lifts; Aruna's red spreads over the hills before the disc appears. | sky | slow pull-out, hold 1.5 s | पहली लाली |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |

## Characters

- **aruna** (to build): Aruna: upper body from the king rig in dawn red, lower body fading into cloud, reins in both hands.
- **queen** (to build): Base standing woman rig built from devotee(): full-height sari, covered head option, walk and fold-hands poses.
- **surya** (to build): Surya on the king rig: copper skin, gold cloth, layered sun disc behind the head.
- **horses** (to build): Four-horse team, side view, white or dawn-red, planted gallop and standing idle.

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
- New costumes or faces on an existing rig: aruna
- New sets: none
- Props: two great eggs, one glowing, sun chariot
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Adi Parva 16: Vinata breaks one egg after 500 years, Aruna is undeveloped below, curses her to slavery until the second son frees her, and becomes Surya's charioteer.

- <https://en.wikipedia.org/wiki/Aruna_(Hinduism)>

**Take care:** Disability with dignity: he opens and closes the film as the strongest figure. The curse is kept as a hint ('मुक्त करेगा') and completed in the next day's film without calling it a part two.

## Render

```bash
# after productions/t4_n14_aruna/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n14_aruna /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n14_aruna out t4_n14_aruna 945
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
