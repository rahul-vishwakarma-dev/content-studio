# राम ने अपनी ही कहानी सुनी, अपने ही बेटों से

| | |
|---|---|
| Video ID | `t4_55_luv_kush` |
| Target slot | Tue 19 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `55_luv_kush` |
| Core topic and summary | Two unknown boys sing the Ramayana in Ram's court; the listener is their father |
| Opening hook | श्री राम अपनी ही कहानी सुन रहे थे, और गाने वाले उनके बेटे थे! |
| Narrative structure | Dramatic irony, song, resemblance, refusal of gold, recognition |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 65 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

The battle over the horse is not in Valmiki and was the weakest-sourced part. The brief keeps the singing, which is in Valmiki and more emotional.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 7.0 s | श्री राम अपनी ही कहानी सुन रहे थे, और गाने वाले उनके बेटे थे! | Ram, large on the throne, leans forward. Two small singers stand in the light below, backs to us. | court | 3% push-in on Ram | उनके बेटे |
| 2 | 7.0 to 12.0 s | वाल्मीकि ने लव और कुश को पूरी रामायण सिखाई थी। | Forest hut. The sage keeps time with a finger; the boys play veena and drum. | hermitage | slow pan | लव और कुश |
| 3 | 12.0 to 16.5 s | यज्ञ की सभा में, दोनों ने गाना शुरू किया। | Musical motes drift from the veena through the pillars; courtiers fall silent one by one. | court | slow pull-out | यज्ञ की सभा |
| 4 | 16.5 to 21.0 s | लोग फुसफुसाए, ये तो बिल्कुल राम जैसे दिखते हैं। | Ram's profile and a boy's profile line up in one frame, same nose, same brow. | court | still two-profile frame | राम जैसे |
| 5 | 21.0 to 26.5 s | राम ने सोना दिया, बच्चों ने लौटा दिया, हम वनवासी हैं। | A plate of gold is pushed gently back by a small hand. | court | 2% push-in to the hand | लौटा दिया |
| 6 | 26.5 to 34.0 s | और गीत सुनते सुनते, राम जान गए, ये सीता के पुत्र हैं। | Ram rises, eyes wet; behind him a faint painted memory of Sita. | court | slow push, hold 1.5 s | सीता के पुत्र |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |

## Characters

- **luv_kush** (to build): Luv and Kush: two copies of the standing boy with different hair knots, small veena and hand drum.
- **ram** (to build): Shri Ram on the warrior rig: soft blue-grey skin #6f8797, bark cloth in the forest and ochre silk in Ayodhya, longbow vertical in the left hand.
- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **attendants** (to build): Crowd strip: five overlapping courtiers or soldiers in shadow tones, heads and shoulders only, each breathing off-beat.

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
- New costumes or faces on an existing rig: luv_kush
- New sets: none
- Props: small veena, hand drum, plate of gold
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Valmiki Ramayana, Uttara 94 to 95: the twins sing, resemble Ram, decline gold, and Ram recognises them as Sita's sons.

- <https://en.wikipedia.org/wiki/Lava_(Ramayana)>

**Take care:** Uttara-kanda is debated. Do not add judgement on Ram or Sita.

## Render

```bash
# after productions/t4_55_luv_kush/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_55_luv_kush /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_55_luv_kush out t4_55_luv_kush 1020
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
