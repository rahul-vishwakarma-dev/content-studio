# एक मुक्का, और लंका का अंत तय हो गया

| | |
|---|---|
| Video ID | `t4_57_lankini` |
| Target slot | Sun 27 Dec 2026, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished. Waits for Rahul's voice choice, then it is queued |
| Existing episode | `57_hanuman_lanka_pravesh` |
| Core topic and summary | Lankini, guardian of Lanka, falls to one blow and realises an old prophecy has begun |
| Opening hook | हनुमान जी के एक मुक्के से, लंका का अंत तय हो गया! |
| Narrative structure | Threat, scale contrast, blow, unexpected relief, prophecy |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 33 s, 79 words, 7 shots (estimate, voice sets the final timing) |

## What changed from the old brief

The prophecy used to be a footnote in the last line. Now the first line promises it, and Lankini's face carries the turn.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 4.6 s | हनुमान जी के एक मुक्के से, लंका का अंत तय हो गया! | Lankini, 45% of frame, bends down over a tiny Hanuman at her feet by the golden gate. | lanka | 3% push-in down to him | लंका का अंत |
| 2 | 4.6 to 7.7 s | समुद्र पार करके, वे रात को लंका पहुँचे। | Moon path on the sea. A small figure lands on the rocks and looks up at far towers. | ocean | slow tilt up to the city | छोटे रूप में |
| 3 | 7.7 to 11.5 s | नगर की रक्षक लंकिनी ने रोका, और पहला वार किया। | Her spear comes down across the gate. Torch flames lean with the movement. | lanka | slow pan along the spear | लंकिनी |
| 4 | 11.5 to 16.2 s | हनुमान जी ने क्रोध नहीं किया, बाएँ हाथ से हल्का मुक्का मारा। | Hanuman's left arm, a short clean arc; dust jumps, then she sits down heavily, more stunned than hurt. | lanka | tiny 1% push, no shake | हल्का सा |
| 5 | 16.2 to 22.3 s | गिरते ही ब्रह्मा जी का वचन याद आया, वानर हराए, तो लंका का अंत निकट है। | Memory in pale gold: Brahma speaks, a painted vanara shadow crosses the wall. | heaven | 2% push-in | अंत निकट है |
| 6 | 22.3 to 25.4 s | उसने हाथ जोड़े, जाओ, सीता माता को खोजो। | She rises, opens the gate herself and bows. Hanuman's small shadow enters a golden city. | lanka | slow pull-out, hold 1.5 s | सीता को खोजो |
| 7 | 25.4 to 33.4 s | उसी रात अशोक वाटिका में, हनुमान जी ने माता सीता को खोज लिया। | Sita sits under the Ashoka tree; Hanuman bows to her. | lanka | slow pull-out, then hold | माता सीता |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| lanka | torch and wall edge | golden gate with carved doors | towers against a night sky | wall torches and a full moon | #101722 night, #b98a2c walls, #f0a53c torches |
| ocean | dark rocks and spray | layered painted wave strips | horizon, moon or low sun | moon path on the water | #26374f sea, #4c5466 foam, #faf3e2 moon |
| heaven | soft cloud bank | lotus seat or gate on painted clouds | tall pale arches and stars | glow from the deity's halo | #4d5458 cloud, #faf3e2 light, #c99a4a gold |

## Characters

- **hanuman** (ready): Hanuman: russet-gold fur #a8733f, red-brown loincloth, small gold crown, long tail as a spline, mace resting on the shoulder away from the body. Full-size and tiny-size scales.
- **lankini** (ready): Lankini (LOOKS.lankini in cast.js): tall city guardian, grey-olive skin, dark green sari, bronze crown, spear planted upright beside her.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). Chosen by Rahul on 22 Dec.
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: none
- New costumes or faces on an existing rig: none
- New sets: none
- Props: Lanka gate doors, full moon
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Valmiki Ramayana, Sundara 3: left fist, gently because she is a woman, Brahma's words, permission to enter.

- <https://sanskritdocuments.org/sites/valmikiramayan/sundara/sarga3/sundara_3_prose.htm>
- <https://en.wikipedia.org/wiki/Lankini>

**Take care:** No gloating over hitting a woman: the blow is light and the respect returns at once. Mace stays off this film.

## Render

```bash
# after productions/t4_57_lankini/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_57_lankini /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_57_lankini out t4_57_lankini 1002
```

The build script mixes the sound when the film folder has a `voice/` folder.

## Dependencies and approvals

- [x] Hindi lettering: Noto Serif Devanagari Bold, chosen by Rahul on 22 Dec
- [ ] Voice source settled (ElevenLabs credits or the stand-in voice)
- [ ] New rigs and sets above drawn and approved as stills
- [ ] `state/posted.json` checked: this story has not gone out in the old look meanwhile
- [ ] Chapter references rechecked at script lock
- [ ] Voice settled by Rahul. Only then is it added to `episodes/`

## Quality check

- [ ] Reads as an illustrated storybook, not 3D, anime, slides or the old puppet look
- [ ] Hook subject large and clear in the first frame, hook text readable at once
- [ ] Same face, costume and proportions in every shot; weapons and hands correct
- [ ] No sliding feet, frozen actor or repeated leaf pattern; every join is a clean cut
- [ ] Captions correct in Hindi, never on a face, readable on a phone
- [ ] Picture matches the spoken line in every shot; the story is complete in one film
- [ ] Whole MP4 watched with sound, not only stills
- [ ] ffprobe: 1080×1920, 30 fps, h264, yuv420p, expected frame count
