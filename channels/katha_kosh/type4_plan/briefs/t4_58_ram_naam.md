# जब हनुमान श्री राम के सामने खड़े हो गए

| | |
|---|---|
| Video ID | `t4_58_ram_naam` |
| Target slot | Sat 09 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Draft (parked episode). Brief revised for Type 4 |
| Existing episode | `58_ram_naam_mahima` |
| Core topic and summary | Hanuman protects a king from Ram's arrows with nothing but Ram's name |
| Opening hook | हनुमान, अपने ही प्रभु राम के सामने खड़े हो गए! |
| Narrative structure | Impossible face-off, promise, dilemma, arrows, meaning |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 66 words, 6 shots (estimate, voice sets the final timing) |

## What changed from the old brief

The old hook gives the answer in the first line. The new one opens on the confrontation and saves the meaning for the end.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 5.0 s | हनुमान, अपने ही प्रभु राम के सामने खड़े हो गए! | Hanuman, large, stands with folded hands between a frightened king and Ram's drawn bow. | battlefield | 3% push-in | प्रभु राम के सामने |
| 2 | 5.0 to 13.0 s | कहते हैं, एक राजा से ऋषि का अपमान हुआ, और राम ने दंड का वचन दिया। | The sage points at the king; Ram, still and grave, lays a hand on his bow. | court | slow pan | वचन |
| 3 | 13.0 to 19.0 s | राजा ने हनुमान से रक्षा माँगी, पर राम का नाम नहीं बताया। | The king falls at Hanuman's feet. Hanuman lifts him, then hears the truth and freezes. | forest | 2% push-in on Hanuman's face | रक्षा |
| 4 | 19.0 to 23.5 s | हनुमान ने हथियार नहीं उठाया, बस राम नाम जपा। | Mace laid on the ground. Hanuman closes his eyes; a warm ring of light spreads with each breath. | battlefield | still, light ring grows | राम नाम |
| 5 | 23.5 to 28.0 s | राम के बाण, उस नाम के आगे रुक गए। | Arrows of light slow down at the ring and hang still, then settle on the ground like petals. | battlefield | slow pull-out | रुक गए |
| 6 | 28.0 to 34.5 s | तभी से कहते हैं, राम से बड़ा राम का नाम। | Ram lowers the bow, smiles, and draws Hanuman up from his feet. | battlefield | gentle push, hold 1.5 s | राम का नाम |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |

## Characters

- **hanuman** (to build): Hanuman: russet-gold fur #a8733f, red-brown loincloth, small gold crown, long tail as a spline, mace resting on the shoulder away from the body. Full-size and tiny-size scales.
- **ram** (to build): Shri Ram on the warrior rig: soft blue-grey skin #6f8797, bark cloth in the forest and ochre silk in Ayodhya, longbow vertical in the left hand.
- **king_story** (to build): The story's own king on the king rig, with a cloth colour and crown shape used only in this film.
- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: warrior
- New costumes or faces on an existing rig: ram
- New sets: none
- Props: arrows of light that stop in the air
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Folk and devotional tradition, not Valmiki. Every claim is framed with 'कहते हैं'. The story is also known as Ramanjaneya Yuddham; the way the arrows stop is our visual, not a textual claim.

- <https://en.wikipedia.org/wiki/Sri_Ramanjaneya_Yuddham>
- <https://hindubooks.org/templesofindia/hindu_ethos_vol_ii/concepts/namamahima_vs_banabala/page2.htm>

**Take care:** Never show Hanuman attacking Ram. Folded hands throughout.

## Render

```bash
# after productions/t4_58_ram_naam/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_58_ram_naam /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_58_ram_naam out t4_58_ram_naam 1035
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
