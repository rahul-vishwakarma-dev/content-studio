# जिसे जगाया, वही भस्म

| | |
|---|---|
| Video ID | `t4_n11_muchukunda` |
| Target slot | Thu 14 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Krishna leads Kalayavana to a cave where sleeping Muchukunda burns whoever wakes him |
| Opening hook | इस सोते हुए आदमी को जो जगाता, वह भस्म हो जाता! |
| Narrative structure | Danger rule, chase, trap, mistake, meeting |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 65 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 5.5 s | इस सोते हुए आदमी को जो जगाता, वह भस्म हो जाता! | A dust-covered giant sleeper in the shaft of light; his eyelid moves. | cave | 3% push-in to the eyelid | भस्म |
| 2 | 5.5 to 12.0 s | राजा मुचुकुंद ने देवताओं के लिए युद्ध किया, और वरदान में नींद माँगी। | A tired king lowers his sword before pale gods. | heaven | 2% push-in | नींद माँगी |
| 3 | 12.0 to 15.5 s | युगों बाद, कालयवन कृष्ण के पीछे दौड़ा। | Krishna runs lightly, unarmed, shawl flying; a heavy warrior follows. | battlefield | follow pan | कालयवन |
| 4 | 15.5 to 22.0 s | कहते हैं, गुफा में कृष्ण ने अपना पीतांबर सोए राजा को ओढ़ा दिया। | The ochre cloth settles over the sleeper; Krishna steps into shadow and smiles. | cave | slow pan to Krishna | पीतांबर |
| 5 | 22.0 to 28.0 s | कालयवन ने कृष्ण समझकर ठोकर मारी, और राजा की आँख खुल गई। | A boot, the cloth slips, two amber eyes open in the dark. | cave | still, eyes light up | आँख खुल गई |
| 6 | 28.0 to 34.0 s | एक नज़र, और कालयवन राख। सामने कृष्ण खड़े थे। | Warm flash, then drifting ash. The old king kneels to Krishna in the light. | cave | slow pull-out, hold 1.5 s | एक नज़र |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| cave | black rock lip framing the shot | stone slab, hanging roots | one shaft of light at the mouth | single shaft plus ember glow | #0f131a rock, #4d5458 stone, amber shaft |
| heaven | soft cloud bank | lotus seat or gate on painted clouds | tall pale arches and stars | glow from the deity's halo | #4d5458 cloud, #faf3e2 light, #c99a4a gold |
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |

## Characters

- **krishna** (to build): Krishna on the king rig: dusk-blue skin #5d7893, ochre dhoti, single peacock feather, no weapon unless the shot names it. Calm half smile.
- **kalayavana** (to build): Kalayavana on the warrior rig: heavy foreign armour in iron grey, dark cloak.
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
- New costumes or faces on an existing rig: kalayavana
- New sets: none
- Props: Krishna's ochre shawl, dust of ages on the sleeper
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Bhagavata Purana 10.51 and Vishnu Purana 5.23: Muchukunda's boon of sleep, Kalayavana burnt by his glance, meeting with Krishna. The shawl is from popular tellings.

- <https://en.wikipedia.org/wiki/Muchukunda>

**Take care:** The shawl is from popular tellings, so its line starts with 'कहते हैं'. Ash as drifting motes, no burning body.

## Render

```bash
# after productions/t4_n11_muchukunda/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n11_muchukunda /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n11_muchukunda out t4_n11_muchukunda 1020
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
