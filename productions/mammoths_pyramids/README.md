# mammoths_pyramids: "Mammoths Were Still Alive When the Great Pyramid Was Built" (Big Head Tales, ~77 s)

Complete-story Short (Story rules, 17 Dec): hook = the overlap; context = what a mammoth is, where Wrangel Island is,
why they survived there; tension = they vanish, inbreeding blamed, DNA says no; payoff = humans arrive ~400 years too late,
the last mammoths shared the planet with the pharaohs. Voice: Adam, 83.8 s raw, played at 1.10x (~77 s).

Facts with proof lines: `episode.json` (`facts`, `dropped`, `dramatization`).

| Shot | Set | Beat | Picture |
|---|---|---|---|
| 01 | giza | hook | a woolly mammoth strolls past the Great Pyramid, turns to us |
| 02 | tundra | not frozen, alive | close: blinks, trunk curls up, steps toward us |
| 03 | tundra | Ice Age elephants, African-elephant size | mammoth and African elephant side by side |
| 04 | winter | mainland, died out ~10,000 yrs ago | old tusk + skull in snow, snowfall |
| 05-06 | map | ice melted, seas rose, island cut off | the sea floods the land bridge; one mammoth swims over; island alone |
| 07 | tundra | Wrangel Island | wide coast, sea + ice floes, small herd |
| 08 | tundra | fewer than ten | the tiny herd looking around (5 adults + 2 calves) |
| 09 | tundra | no people to hunt them | a calf romps through cotton grass |
| 10 | tundra | a few hundred, 6,000 years | a big herd grazing (26 animals) |
| 11-12 | build | 2600 BC Egypt, Khufu's tomb | half-built pyramid, Khufu points, workers haul a block |
| 13 | tundra | far north, still grazing | mammoth pulls grass and chews |
| 14 | winter | ~4,000 yrs ago, vanished | empty snow, one tusk |
| 15-16 | winter | inbreeding blamed / DNA: stable | scientist at a skull with a tablet; herd-size chart overlay |
| 17 | winter | something sudden | storm; the last mammoth walks off into the snow |
| 18 | winter | nobody knows | scientist shrugs |
| 19 | winter | people ~400 yrs too late | a hunter's skin boat on the shore, he finds only a tusk |
| 20-22 | giza | shared the planet with the pharaohs / follow | Khufu turns, meets the mammoth, they wave |

Reusable: `mammoth()` rig (body, hump, fur fringe, 4 leg pivots, neck pivot, 7-joint trunk chain, curled tusks; `kind='elephant'`
= grey, big ears, short tusks, no fringe) + `m_pose()` (walk, head, turn, trunk curl/sway, ears, blink, graze);
sets `build_tundra` (Arctic summer coast), `build_winter` (snow + snowfall), `build_map` (oblique map, rising sea);
props `tusk_prop`, `skull_prop`, `boat` (skin boat), `snowfall`/`snow_at`, `grass_tufts` (cotton grass).
Commands: `SPP=8 PCT=25 ~/bpyenv/bin/python productions/mammoths_pyramids/film.py still <shot> <t>`; `BUDGET=480 bash .../render_all.sh`;
`python .../assemble.py`.
