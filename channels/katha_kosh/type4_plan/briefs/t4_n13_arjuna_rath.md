# युद्ध जीतते ही अर्जुन का रथ जल गया

| | |
|---|---|
| Video ID | `t4_n13_arjuna_rath` |
| Target slot | Sat 16 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Krishna asks Arjuna to step down first; the moment Krishna leaves, the chariot turns to ash |
| Opening hook | महाभारत जीतते ही, अर्जुन का रथ अपने आप जलकर राख हो गया! |
| Narrative structure | Odd order, obedience, fire, explanation |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 32 s, 60 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.0 s | महाभारत जीतते ही, अर्जुन का रथ अपने आप जलकर राख हो गया! | The great chariot burns in gold light; Arjuna, large in front, turns in shock. | battlefield | 3% push-in on Arjuna | राख हो गया |
| 2 | 6.0 to 10.5 s | युद्ध खत्म हुआ, कृष्ण बोले, अर्जुन, पहले तुम उतरो। | Evening calm. Krishna holds the reins and points to the ground. | battlefield | 2% push-in | पहले तुम उतरो |
| 3 | 10.5 to 14.5 s | रोज़ कृष्ण पहले उतरते थे, आज उलटा क्यों? | Arjuna steps down, puzzled, one hand still on the rail. | battlefield | slow pan down with him | उलटा क्यों? |
| 4 | 14.5 to 19.5 s | फिर कृष्ण उतरे, और ध्वज से हनुमान भी चले गए। | Krishna's foot touches earth; Hanuman's golden shape lifts off the flag. | battlefield | slow tilt up the flag | हनुमान |
| 5 | 19.5 to 23.0 s | उसी पल पूरा रथ भस्म हो गया। | Wheel, pole and rail break into embers and rise. | battlefield | still, embers rise | भस्म |
| 6 | 23.0 to 31.5 s | कृष्ण बोले, ब्रह्मास्त्रों से यह कब का जल चुका था, बस मैं बैठा था। | Krishna's quiet face in ember light; Arjuna folds his hands. | battlefield | gentle push, hold 1.5 s | बस मैं बैठा था |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |

## Characters

- **arjuna** (to build): Arjuna on the warrior rig: white cloth, bronze armour, Gandiva bow vertical.
- **krishna** (to build): Krishna on the king rig: dusk-blue skin #5d7893, ochre dhoti, single peacock feather, no weapon unless the shot names it. Calm half smile.
- **hanuman** (to build): Hanuman: russet-gold fur #a8733f, red-brown loincloth, small gold crown, long tail as a spline, mace resting on the shoulder away from the body. Full-size and tiny-size scales.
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
- New costumes or faces on an existing rig: arjuna
- New sets: none
- Props: chariot that breaks into embers, flag with Hanuman
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Shalya Parva 62: Arjuna dismounts first, the ape vanishes, the car burns to ashes, Krishna explains it was already burnt by the weapons.

- <https://www.mahabharataonline.com/translation/mahabharata_09062.php>

**Take care:** The horses are unharnessed off-screen before the fire so no animal is shown burning.

## Render

```bash
# after productions/t4_n13_arjuna_rath/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n13_arjuna_rath /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n13_arjuna_rath out t4_n13_arjuna_rath 945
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
