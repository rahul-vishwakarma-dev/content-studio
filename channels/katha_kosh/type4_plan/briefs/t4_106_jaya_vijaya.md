# रावण कभी विष्णु का द्वारपाल था

| | |
|---|---|
| Video ID | `t4_106_jaya_vijaya` |
| Target slot | Wed 23 Dec 2026, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Scheduled, not published (old look). Type 4 remake brief ready |
| Existing episode | `106_jaya_vijaya` |
| Core topic and summary | Jaya and Vijaya, doorkeepers of Vishnu, choose three births as enemies over seven as devotees |
| Opening hook | लंका का राजा रावण, कभी भगवान विष्णु का द्वारपाल था! |
| Narrative structure | Identity shock, mistake, curse, impossible choice, reveal |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 30 s, 56 words, 6 shots (estimate, voice sets the final timing) |

> The queued old-look episode keeps this slot. Use this brief for a remake, or if Rahul asks to hold the old version. A remake gets its own new date.

## What changed from the old brief

The choice is now the centre of the film. It gets its own silent beat before the answer, because it is the part people repeat to others.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 5.0 s | लंका का राजा रावण, कभी भगवान विष्णु का द्वारपाल था! | Ravana sits large in torch light. The shadow behind him has the shape of a doorkeeper with a planted mace. | lanka | 3% push-in on the shadow | द्वारपाल |
| 2 | 5.0 to 11.5 s | वैकुंठ में जय और विजय ने चार ऋषियों को बच्चा समझकर रोक दिया। | Two tall guards cross their maces before four small glowing boys at the gate. The boys look up calmly. | heaven | slow pan along the gate | जय और विजय |
| 3 | 11.5 to 16.0 s | ऋषियों ने श्राप दिया, जाओ, धरती पर जन्म लो। | The first Kumara lifts a palm. The guards' crowns lose their shine; the cloud floor thins under them. | heaven | 2% push-in | श्राप |
| 4 | 16.0 to 21.5 s | विष्णु बोले, सात जन्म भक्त बनो, या तीन जन्म मेरे शत्रु। | Vishnu, 42% of frame, between seven lamps on the left and three on the right. The guards kneel. | heaven | still frame, only lamps and cloth move | सात या तीन |
| 5 | 21.5 to 25.5 s | उन्होंने शत्रु बनना चुना, ताकि जल्दी लौट सकें। | The guards look at each other, then both reach to the three lamps. The seven go out one by one. | heaven | slow push to the hands | जल्दी लौट सकें |
| 6 | 25.5 to 29.5 s | जय रावण बना, विजय कुंभकर्ण। | Ravana and the sleeping bulk of his brother on the wall. For one beat the gate of Vaikuntha glows behind them. | lanka | slow pull-out, hold 1.5 s | रावण, कुंभकर्ण |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| lanka | torch and wall edge | golden gate with carved doors | towers against a night sky | wall torches and a full moon | #101722 night, #b98a2c walls, #f0a53c torches |
| heaven | soft cloud bank | lotus seat or gate on painted clouds | tall pale arches and stars | glow from the deity's halo | #4d5458 cloud, #faf3e2 light, #c99a4a gold |

## Characters

- **doorkeepers** (to build): Jaya and Vijaya on the warrior rig: matching gold crowns, maces planted on the ground.
- **kumaras** (to build): Four Kumaras: four copies of the standing boy, white cloth, soft gold halo.
- **vishnu** (to build): Vishnu: deep blue-grey skin, ochre silk, four arms with conch, discus, mace and lotus in the correct hands, tall crown, still posture.
- **ravana** (to build): Ravana: broad build, dark bronze skin, one main face with four smaller faces each side as a fan, dark red cloth. Proud, not comic.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- Not drawn today: doorkeepers, kumaras, vishnu, ravana; sets lanka, heaven. Some will exist by the time a remake is made.
- Props: Vaikuntha gate leaves that open, three and seven small lamps used as a visual count
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Curse by the Kumaras and the choice of three births as enemies or seven as devotees is the popular Puranic telling; the second birth is Ravana and Kumbhakarna. Hand-checked on 17 Dec for the existing episode.

- <https://en.wikipedia.org/wiki/Jaya-Vijaya>

**Take care:** Vishnu's four attributes in the correct hands. Kumaras are sages: calm, not childish.

## Render

```bash
# after productions/t4_106_jaya_vijaya/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_106_jaya_vijaya /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_106_jaya_vijaya out t4_106_jaya_vijaya 885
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
