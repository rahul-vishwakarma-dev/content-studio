# जब ऋषि पूरा समुद्र पी गए

| | |
|---|---|
| Video ID | `t4_n09_agastya` |
| Target slot | Mon 11 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Agastya drinks the ocean to expose demons hiding in it, and cannot give it back |
| Opening hook | एक ऋषि ने पूरा समुद्र पी लिया, और फिर लौटा नहीं पाए! |
| Narrative structure | Impossible act, hidden enemy, plea, drinking, twist |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 65 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.0 s | एक ऋषि ने पूरा समुद्र पी लिया, और फिर लौटा नहीं पाए! | Agastya, short and broad, 40% of frame, tips the whole sea from his cupped hands. | ocean | 3% push-in | पूरा समुद्र |
| 2 | 6.0 to 12.0 s | कालेय राक्षस दिन में समुद्र में छिपते, रात को ऋषियों को मारते। | Ember eyes sink under moonlit waves; a hut lamp goes out on the shore. | ocean | slow tilt down below water | समुद्र में छिपते |
| 3 | 12.0 to 15.5 s | हारे हुए देवता, अगस्त्य के पास पहुँचे। | Tall gods bend low before the small sage by his fire. | hermitage | 2% push-in | अगस्त्य |
| 4 | 15.5 to 20.5 s | अगस्त्य ने समुद्र को हथेली में भरा, और पी गए। | Wave strips fold inward one by one into his palm. | ocean | still, waves shrink | हथेली में |
| 5 | 20.5 to 26.5 s | सूखे तल पर राक्षस दिख गए, और देवताओं ने उन्हें हरा दिया। | Bare sea bed; asura silhouettes frozen in sudden light, gods advance. | ocean | slow pan over the bed | राक्षस दिख गए |
| 6 | 26.5 to 34.0 s | देवता बोले, अब जल लौटा दीजिए। ऋषि बोले, वह तो पच गया! | The gods stare; Agastya pats his belly, a calm half smile. | ocean | slow pull-out, hold 1.5 s | पच गया |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| ocean | dark rocks and spray | layered painted wave strips | horizon, moon or low sun | moon path on the water | #26374f sea, #4c5466 foam, #faf3e2 moon |
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |

## Characters

- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **asuras** (to build): Asura silhouettes with ember eyes, three heights, readable outlines, no gore.
- **indra** (to build): Indra on the king rig: taller crown, pale gold cloth, vajra held upright at the side.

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
- New costumes or faces on an existing rig: none
- New sets: none
- Props: dry sea bed with shells and stranded fish shapes, palmful of sea
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Vana Parva 105 (Ganguli): Agastya drinks the ocean, the gods slay the Kaleyas, and he says the water has been digested.

- <https://sacred-texts.com/hin/m03/m03105.htm>
- <https://en.wikipedia.org/wiki/Agastya>

**Take care:** Gentle humour in the last line only.

## Render

```bash
# after productions/t4_n09_agastya/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n09_agastya /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n09_agastya out t4_n09_agastya 1020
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
