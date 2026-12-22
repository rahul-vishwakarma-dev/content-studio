# भगवान मिले, फिर भी ध्रुव पछताए

| | |
|---|---|
| Video ID | `t4_48_dhruva` |
| Target slot | Sat 16 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `48_dhruv` |
| Core topic and summary | Dhruva sees God, receives everything, and goes home regretting what he asked for |
| Opening hook | भगवान सामने आए, सब कुछ दिया, फिर भी ध्रुव पछताए! |
| Narrative structure | Paradox, wound, tapas, boon, regret, meaning |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 32 s, 62 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

Everyone knows the pole star ending. The Bhagavata's next page, his regret, is rarely told and gives the story a real turn.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 5.0 s | भगवान सामने आए, सब कुछ दिया, फिर भी ध्रुव पछताए! | Small Dhruva walks away from a huge soft glow, head down, the pole star above him. | sky | 3% push-in on his face | पछताए |
| 2 | 5.0 to 12.5 s | पाँच साल के ध्रुव को, सौतेली माँ ने पिता की गोद में बैठने नहीं दिया। | The throne from a child's height. A hand stops the boy at the step. | court | low slow push | गोद |
| 3 | 12.5 to 17.0 s | वह जंगल गया, और छह महीने कठोर तप किया। | The boy stands on one spot while light and leaves around him change through seasons. | forest | still frame, light changes | छह महीने |
| 4 | 17.0 to 21.0 s | भगवान विष्णु आए, और उसे अटल स्थान दिया। | Vishnu, large, bends to touch the boy's cheek with the conch. | forest | 2% push-in | अटल स्थान |
| 5 | 21.0 to 26.5 s | लौटते हुए ध्रुव रोया, मैंने मोक्ष की जगह मान माँग लिया। | He opens his palm: a few broken grains of rice shine there like dull stars. | forest | push to the palm | मान माँग लिया |
| 6 | 26.5 to 32.5 s | जैसे राजा मिले, और कोई टूटे चावल माँग ले। | The grains rise and become the night sky; one stays fixed. | sky | slow tilt up, hold 1.5 s | टूटे चावल |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |

## Characters

- **dhruva** (to build): Dhruva: the standing boy in princely ochre, then forest cloth.
- **vishnu** (to build): Vishnu: deep blue-grey skin, ochre silk, four arms with conch, discus, mace and lotus in the correct hands, tall crown, still posture.
- **king** (to build): Base king rig, standing and seated: lean build, dusty cream dhoti, antique gold crown, one shoulder cloth in muted olive. Two-bone arms, turnable head, kneel pose.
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

- New rigs to draw for this film: vishnu
- New costumes or faces on an existing rig: dhruva
- New sets: none
- Props: pole star, handful of broken rice as an image
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Bhagavata Purana 4.8 to 4.9: six months of tapas, conch touched to the cheek, and regret with the image of broken rice asked from an emperor (4.9.29 to 35).

- <https://vedabase.net/sb/4/9/index.htm>

**Take care:** The stepmother is shown by a hand and a shadow only.

## Render

```bash
# after productions/t4_48_dhruva/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_48_dhruva /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_48_dhruva out t4_48_dhruva 975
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
