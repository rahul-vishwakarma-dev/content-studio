# शिव जी ने अपनी ही बुराई की

| | |
|---|---|
| Video ID | `t4_61_parvati` |
| Target slot | Mon 28 Dec 2026, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `61_shiv_parvati` |
| Core topic and summary | Shiva visits Parvati in disguise and insults himself to test her |
| Opening hook | शिव जी एक बार, अपनी ही बुराई करने पहुँच गए! |
| Narrative structure | Playful paradox, setting, insults, anger, reveal |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 32 s, 75 words, 7 shots (estimate, voice sets the final timing) |

## What changed from the old brief

The test was one line of the old script. It is the only scene with dialogue and comedy, so it becomes the whole film.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 3.8 s | शिव जी एक बार, अपनी ही बुराई करने पहुँच गए! | An old brahmin leans on his staff, sly eyes. His shadow on the snow wears a crescent and trident. | mountain | 3% push-in from man to shadow | अपनी ही बुराई |
| 2 | 3.8 to 7.7 s | पार्वती उन्हें पाने के लिए कठोर तप कर रही थीं। | Parvati sits perfectly still, snow on her shoulders, one lamp in front. | mountain | 2% push-in | कठोर तप |
| 3 | 7.7 to 13.1 s | बूढ़ा बोला, वह तो भस्म लगाता है, साँप पहनता है, घर भी नहीं है। | He counts on his fingers. Each item appears as a small painted sign in the mist. | mountain | slow pan along the signs | भस्म, साँप |
| 4 | 13.1 to 16.9 s | पार्वती क्रोधित हुईं, शिव की निंदा सुनना भी पाप है। | She stands, turns away and raises a palm to stop him. Her attendant steps in. | mountain | still frame, cloth moves | निंदा |
| 5 | 16.9 to 20.4 s | वह जाने लगीं, तो बूढ़े ने रास्ता रोक लिया। | The staff in his hand slowly becomes a trident. | mountain | push to the staff | रास्ता रोक लिया |
| 6 | 20.4 to 24.6 s | सामने स्वयं शिव खड़े थे, बोले, अब मुझे छोड़कर कहाँ जाओगी? | Shiva, large and gentle, moonlight and warm halo together. Parvati looks up; the snow stops. | mountain | slow pull-out, hold 1.5 s | स्वयं शिव |
| 7 | 24.6 to 31.8 s | पार्वती जी का तप सफल हुआ, और दोनों का विवाह हुआ। | Shiva and Parvati together before the snow peaks. | mountain | slow pull-out, then hold | विवाह |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| mountain | pine branch | snow ledge and rock seat | peaks in three hazy layers | cold moon with one warm lamp | #34435a peaks, #4c5466 snow shade, warm halo |

## Characters

- **sage** (ready): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **shiva** (to build): Shiva: ash-grey blue skin, tiger cloth, crescent, matted hair, snake as a quiet ornament, trident planted upright beside him. Large and dominant in frame.
- **parvati** (to build): Parvati on the queen rig: leaf-green and ochre sari, flowers in the hair, simple forest ornaments.
- **devotee** (ready): Kneeling woman, sari #a63a35, blouse #47744e, long braid. Reused as mother or attendant when seated.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). Chosen by Rahul on 22 Dec.
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: shiva
- New costumes or faces on an existing rig: parvati
- New sets: mountain
- Props: water pot and umbrella of the disguised brahmin
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Shiva Purana, Parvati-khanda 26 to 28: Shiva as a brahmin student or elder criticises Shiva; Parvati refuses to listen; he reveals himself and asks where she will go.

- <https://www.wisdomlib.org/hinduism/book/shiva-purana-english/d/doc226091.html>
- <https://www.wisdomlib.org/hinduism/book/shiva-purana-english/d/doc226092.html>

**Take care:** Warm humour, no mockery. He blocks the path by standing there; he does not grab her.

## Render

```bash
# after productions/t4_61_parvati/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_61_parvati /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_61_parvati out t4_61_parvati 955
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
