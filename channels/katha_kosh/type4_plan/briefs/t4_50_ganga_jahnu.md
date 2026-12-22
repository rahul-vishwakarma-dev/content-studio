# एक ऋषि पूरी गंगा पी गए

| | |
|---|---|
| Video ID | `t4_50_ganga_jahnu` |
| Target slot | Fri 15 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `50_ganga_avtaran` |
| Core topic and summary | Sage Jahnu drinks the whole Ganga and releases her from his ear, so she is called Jahnavi |
| Opening hook | एक ऋषि पूरी गंगा नदी पी गए थे! |
| Narrative structure | Impossible act, why, crisis, release, name |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 29 s, 55 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

The descent through Shiva's hair goes out in the old look on 24 Dec. This film starts where that story stops: a different sage, a different event. Fits Makar Sankranti, the day of the Ganga bath.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 4.0 s | एक ऋषि पूरी गंगा नदी पी गए थे! | Jahnu, 45% of frame, raises a cupped palm; a whole river curves up into it as painted ribbons. | river | 3% push-in to the palm | पूरी गंगा |
| 2 | 4.0 to 8.5 s | भगीरथ की तपस्या से, गंगा धरती पर उतरी थीं। | Ganga flows down between peaks behind a small walking king. | mountain | slow tilt down with the water | भगीरथ |
| 3 | 8.5 to 13.0 s | रास्ते में उन्होंने जह्नु ऋषि का यज्ञ बहा दिया। | Water sweeps in; the altar fire hisses out, pots float. | hermitage | slow pan with the water | यज्ञ बहा दिया |
| 4 | 13.0 to 18.5 s | क्रोध में ऋषि ने सारा जल पी लिया, और नदी गायब। | Dry sand, one stranded lotus. Jahnu sits with closed eyes; Bhagiratha stares. | river | slow pull-out over dry bed | नदी गायब |
| 5 | 18.5 to 21.5 s | भगीरथ और देवताओं ने विनती की। | The small king kneels on cracked sand; pale divine shapes fold hands in the haze. | river | 2% push-in | विनती |
| 6 | 21.5 to 29.0 s | ऋषि ने कान से गंगा को बहा दिया, इसीलिए वे जाह्नवी कहलाईं। | A bright thread of water leaves by his ear and widens into dawn river. Ganga rises, smiling, hands folded to him. | river | follow the water, hold 1.5 s | जाह्नवी |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |
| mountain | pine branch | snow ledge and rock seat | peaks in three hazy layers | cold moon with one warm lamp | #34435a peaks, #4c5466 snow shade, warm halo |
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |

## Characters

- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **ganga** (to build): Ganga on the queen rig: white and pale turquoise sari that turns into painted water below the waist.
- **king_story** (to build): The story's own king on the king rig, with a cloth colour and crown shape used only in this film.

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
- New costumes or faces on an existing rig: ganga
- New sets: none
- Props: painted water strips that shrink to a palmful, altar washed by water
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Sage Jahnu drinks Ganga after she floods his sacrifice and releases her through his ears; hence Jahnavi (Ramayana, Bala 43).

- <https://en.wikipedia.org/wiki/Jahnu>

**Take care:** Water from the ear is drawn as light, not as a joke.

## Render

```bash
# after productions/t4_50_ganga_jahnu/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_50_ganga_jahnu /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_50_ganga_jahnu out t4_50_ganga_jahnu 870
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
