# Reference analysis

Source: the attached MP4. FFprobe: 60.00 s, 512 × 910, 30 fps, 1,800 frames, H.264 yuv420p, plus an AAC audio stream (not listened to).
Method: 24-still contact sheet of the full minute, the first 10 s at 5 fps, frame-by-frame stills around the first cut, and 3× crops of the characters, tree and type. Timings marked ~ are estimates.

## What the style is
It is a **jointed paper-puppet theatre**. Limbs are separate cut-outs with visible brass pins, and clouds and the sun hang on threads. Later scenes switch to a true shadow-play look (black figures on a lit cream screen, ~28-33 s and ~45 s).

| Element | Finding |
|---|---|
| Line | Even dark-brown contour of about 2.5 px at 512 wide, never pure black |
| Fill | Flat colour with a soft darker edge inside each piece |
| Faces | Strict profile with one large eye, big round earring, simple brow and mouth |
| Separation | A blurred amber halo behind each puppet. This is what makes them read on a dark set |
| Tree | Square-topped trunk, fan of boughs, individually drawn heart leaves with a yellow-green rim, figs in twos and threes |
| Grade | Blacks are lifted (5th percentile luma ~24/255), median ~65-74, 99th ~153-166. Low saturation, strong vignette, fine grain |
| Light | Cool navy at the top, dusty cream at the horizon, amber pool around the diyas |
| Type | Cinzel-like small capitals. The line starts dim, then each word turns teal as it is spoken and settles to ivory |

## Opening 10 seconds
| Time | What happens |
|---|---|
| 0.0-3.3 s | Shani walks right and stays left of centre while the set slides past. Tree canopy grows in from the upper right. One step cycle is ~1.3 s |
| 3.3 s | Hard cut to a wider frame of the same set |
| 3.3-7.2 s | Woman worships. Shani enters from the left from ~3.7 s. No cut |
| ~5.5-6.8 s | Large soft shadow arms creep over the trunk and the woman, then withdraw |
| ~7.1-7.4 s | Dissolve to the boy |
| 7.4-10 s | Slow push-in on the boy, fern silhouettes in front. The next shot begins at ~10.4 s |

Shot changes found later in the minute (scene-change detector, so soft dissolves may be missed): ~10.4, 14.7, 18.5, 21.5, 23.3, 25.0, 31.1, 52.3, 56.5 s.

## Measured match of iteration 01 (reference → our render)
| Frame | Mean RGB | Luma 5/50/95/99 % |
|---|---|---|
| Walk | 81,74,62 → 80,72,60 | 24/74/132/161 → 28/68/135/156 |
| Worship | 86,74,58 → 83,72,56 | 27/72/140/166 → 29/69/137/164 |
| Boy | 71,68,52 → 73,69,53 | 24/65/122/153 → 25/65/129/167 |
