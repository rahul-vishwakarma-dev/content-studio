# Iteration history

## Type 4: Katha Kosh illustrated storybook
**Why it exists.** On 22 Dec 2026 Rahul asked for a full redesign of Katha Kosh because Instagram engagement had fallen, and supplied a reference reel in a paper-puppet storybook style.

**Reference analysis.** 512×910, 60 s, 30 fps. Jointed paper puppets in strict profile, brass pins, amber halo, painted night village, fern foreground, serif captions in ivory and turquoise. Shani measured about 60% of frame height in shot 1 and 54% in shot 2. Full notes: [`reference_analysis.md`](../../productions/shani_storybook_test/reference_analysis.md).

| | Iteration 01 (PR #24) | Iteration 02 (PR #25) | Iteration 03 (PR #27) |
|---|---|---|---|
| Improved | Look, layers and light recognisable | Regrown Peepal, asymmetrical limp, all seven phrases, wider shot 2 | Slimmer plain Shani, sideways branches, separate leaves, slim trunk |
| Failed | Leaf rows, ghosting in the dissolve, dim captions, child too large | Shani too muscular and decorated, tree radial and dark, boy still prominent | Costume and face, tree, devotee's entrance, acting and depth still need work |
| Corrected | | Dissolve replaced by a clean cut, boy 28% smaller | Boy 22.6% smaller, one size setting with a check on every frame |
| Decision | Refine, do not redesign | Refine | Direction and Shani's scale approved |

**Technical problem: resolution.** Rahul saw a low-resolution copy. FFprobe showed 1080×1920 for every delivered file; only the reference is 512×910. A compressed copy in the app is the likely cause, but that is a guess. Since iteration 03 the size is set in one file and checked per frame and after encoding.

**Rejected.** Photoreal, V6 3D, anime, patterned trees, dissolves between shots, red sash and extra jewels on Shani.

**Unresolved after iteration 03.** Costume accuracy, face consistency, natural Peepal, the devotee's entrance and timing, the boy's placement, acting and depth (all worked on in iteration 04), plus Hindi lettering, audio and films longer than 10 s.

**Lessons**
1. Do not confuse this format with V6 3D.
2. Clean shot changes beat ghosting and dissolves.
3. Tree canopies must be natural and irregular.
4. Characters keep their proportions.
5. A child's reveal needs intentional scale and placement.
6. Story text stays readable.
7. Movement must be neither static nor robotic.
8. Inspect the rendered video, not just the viewport.
9. Never report 1080p if the export is 512×910.
10. Native resolution and FFprobe verification are mandatory.

### Iteration 04 (PR #28, 22 Dec 2026), then used as the base of all full films
- **Improved:** the devotee is alone at the cut, Shani enters at about 3.9 s and stops behind her at about 6.3 s; she offers the lamp and bows, he looks down and half raises a hand; his great shadow rises and withdraws; distant temple, palms and huts add depth; captions have stronger shade over leaves.
- **Refined:** Shani's skin, cloth, bow, plume, moustache and face; the boy sits closer to the trunk.
- **Kept:** Shani's scale, wording, lettering, clean cuts, vignette, no audio.
- **Since then (22 and 23 Dec):** full films with Viraj's voice, fixed soft tunes and Hindi lettering are live; the first music mix was too loud and the threads looked like bars, both fixed.

Details: [`CHANGES.md`](../../productions/shani_storybook_test/CHANGES.md).

## Type 1: Katha Kosh original
Early illustrated look (Nov 2026, deprecated), then flat code-drawn puppets approved on 21 Nov 2026. Rejected on the way: AI deities, wooden rivets, English captions, satsang music, multi-part stories. Retired for new posts on 22 Dec 2026.

## Type 2: Kabhi Socha?
A Three.js 3D test was rejected (slow, toy-like). The photoreal method was approved on 20 Nov 2026 at about 40 s, then shortened to about 25 to 30 s. On 23 Dec 2026 Rahul approved the 3D cutaway look instead ([Type 5](kabhi-socha-3d-cutaway.md)); it is a new engine, not the rejected Three.js test.

## Type 3: Big Head Tales
Photoreal V3 was rejected; the stylised cartoon direction was approved on 14 Dec 2026; V6 hybrid carries the channel. Engine history: [`docs/toon3d/CHANGELOG.md`](../toon3d/CHANGELOG.md).
