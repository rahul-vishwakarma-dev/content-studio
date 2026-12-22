# भीष्म ने उत्तरायण का इंतज़ार क्यों किया?

| | |
|---|---|
| Video ID | `t4_n12_bhishma_uttarayan` |
| Target slot | Fri 15 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Bhishma waits on the arrow bed for 58 nights until the Sun turns north |
| Opening hook | बाणों पर लेटे भीष्म, अट्ठावन रातें मौत को रोके रहे! |
| Narrative structure | Superhuman wait, boon, wait, teaching, the Sun turns |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 30 s, 58 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 5.0 s | बाणों पर लेटे भीष्म, अट्ठावन रातें मौत को रोके रहे! | Bhishma's calm profile fills the lower frame on a bed of arrows, a low red sun behind. | battlefield | 3% push-in on his open eyes | अट्ठावन रातें |
| 2 | 5.0 to 10.5 s | पिता से उन्हें वरदान मिला था, मृत्यु उनकी इच्छा से आएगी। | Memory: young Devavrata bows; his father's hand rests on his head. | river | 2% push-in | इच्छा से |
| 3 | 10.5 to 16.5 s | वह गिरे, तब सूर्य दक्षिण की ओर था, इसलिए वे रुक गए। | The painted sun arc leans south; Bhishma watches it. | battlefield | slow pan along the arc | दक्षिण की ओर |
| 4 | 16.5 to 20.5 s | उन रातों में, उन्होंने युधिष्ठिर को धर्म सिखाया। | Yudhishthira sits at his side by one lamp; Krishna stands behind. | battlefield | slow pull-out | धर्म |
| 5 | 20.5 to 24.5 s | फिर सूर्य उत्तर की ओर मुड़ा, उत्तरायण आया। | The sun disc turns on its arc and warm light crosses the clouds. | sky | slow tilt up | उत्तरायण |
| 6 | 24.5 to 30.5 s | और भीष्म ने, अपनी इच्छा से देह छोड़ दी। | Dawn over the field; the eyes close, one light rises to the sky. | battlefield | gentle pull-out, hold 1.5 s | अपनी इच्छा से |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |

## Characters

- **bhishma** (to build): Bhishma on the warrior rig: long white beard, white cloth, silver armour. Lying pose on the arrow bed, no blood.
- **yudhishthira** (to build): Yudhishthira on the king rig in plain forest cloth, spear carried upright.
- **krishna** (to build): Krishna on the king rig: dusk-blue skin #5d7893, ochre dhoti, single peacock feather, no weapon unless the shot names it. Calm half smile.
- **surya** (to build): Surya on the king rig: copper skin, gold cloth, layered sun disc behind the head.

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
- New costumes or faces on an existing rig: bhishma
- New sets: none
- Props: arrow bed, Sun's path as a painted arc
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Anushasana 167: 58 nights on the arrows, waiting for the northern course, Magha. Boon of choosing the time of death from Shantanu.

- <https://en.krishnakosh.org/krishna/Mahabharata_Anushasna_Parva_Chapter_167:2>
- <https://en.wikipedia.org/wiki/Bhishma_Ashtami>

**Take care:** DATE CHECK: he died in Magha, observed as Bhishma Ashtami, not on Makar Sankranti itself. The script says 'उत्तरायण' only. No blood.

## Render

```bash
# after productions/t4_n12_bhishma_uttarayan/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n12_bhishma_uttarayan /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n12_bhishma_uttarayan out t4_n12_bhishma_uttarayan 915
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
