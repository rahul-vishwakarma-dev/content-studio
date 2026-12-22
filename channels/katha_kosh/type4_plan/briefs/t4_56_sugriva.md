# सुग्रीव ने श्री राम की परीक्षा ली थी

| | |
|---|---|
| Video ID | `t4_56_sugriva` |
| Target slot | Tue 12 Jan 2027, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `56_sugriv_mitrata` |
| Core topic and summary | Sugriva doubts Ram's strength and tests him with Dundubhi's skeleton and the sal trees |
| Opening hook | सुग्रीव को श्री राम की ताकत पर शक था! |
| Narrative structure | Surprising doubt, reason, test one, test two, trust |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 32 s, 60 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

Friendship summary replaced by a scene with conflict: a frightened ally asks Ram to prove himself.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 4.5 s | सुग्रीव को श्री राम की ताकत पर शक था! | Sugriva, close and worried, looks sideways at Ram, who stands calm and large beside him. | mountain | 3% push-in on Sugriva | शक था |
| 2 | 4.5 to 10.5 s | भाई बालि इतना बलवान था, कि सुग्रीव उससे छिपकर जी रहे थे। | Bali's huge shadow passes over the cave mouth; Sugriva presses against the rock. | cave | slow pan with the shadow | बालि |
| 3 | 10.5 to 14.0 s | उन्होंने राक्षस दुंदुभि का विशाल कंकाल दिखाया। | Wide shot. Sugriva points at pale ribs as large as a hill. | mountain | slow pull-out for scale | दुंदुभि |
| 4 | 14.0 to 19.5 s | राम ने पैर के अँगूठे से उसे कोसों दूर फेंक दिया। | Ram's foot, one light push; the shape lifts into haze and is gone. Dust settles. | mountain | still, then a slow pan right | अँगूठे से |
| 5 | 19.5 to 25.5 s | फिर एक ही बाण, सात साल के पेड़ों के पार निकल गया। | One line of light threads seven trunks in turn; leaves shiver one after another. | forest | long slow pan along the trees | सात पेड़ |
| 6 | 25.5 to 31.5 s | सुग्रीव का डर टूटा, और मित्रता पक्की हो गई। | Sugriva bows; Ram lifts him by the shoulders beside a small fire. | mountain | gentle push, hold 1.5 s | मित्रता |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| mountain | pine branch | snow ledge and rock seat | peaks in three hazy layers | cold moon with one warm lamp | #34435a peaks, #4c5466 snow shade, warm halo |
| cave | black rock lip framing the shot | stone slab, hanging roots | one shaft of light at the mouth | single shaft plus ember glow | #0f131a rock, #4d5458 stone, amber shaft |
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |

## Characters

- **ram** (to build): Shri Ram on the warrior rig: soft blue-grey skin #6f8797, bark cloth in the forest and ochre silk in Ayodhya, longbow vertical in the left hand.
- **lakshman** (to build): Lakshman on the warrior rig: warm fair skin, green-grey cloth, quiver, always half a head behind Ram.
- **sugriva** (to build): Sugriva on the Hanuman rig: lighter gold fur, plain cloth, no crown while in exile.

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
- New costumes or faces on an existing rig: lakshman, sugriva
- New sets: cave
- Props: giant buffalo skeleton as pale rock-like shape, seven sal trees in a row, one arrow of light
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Valmiki Ramayana, Kishkindha 11 (skeleton moved with the toe, ten yojanas) and 12 (one arrow through seven sal trees).

- <https://www.valmikiramayan.net/utf8/kish/sarga12/kishkindharoman12.htm>
- <https://www.wisdomlib.org/hinduism/book/the-ramayana-of-valmiki/d/doc424185.html>

**Take care:** 'साल' is the tree and also means year: the caption must read 'साल के पेड़'. The skeleton looks like stone, not gore.

## Render

```bash
# after productions/t4_56_sugriva/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_56_sugriva /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_56_sugriva out t4_56_sugriva 945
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
