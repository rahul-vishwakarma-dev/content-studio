# napoleon_rabbits: "Napoleon Was Chased by Rabbits" (Big Head Tales)

Prep run 16 Dec 2026. Script + facts with proof lines: `episode.json` (no date given: popular "1807, Tilsit" vs the earliest
1800 version disagree; no rabbit count; the memoir source is named on screen). Voice: Adam, one take, 31.5 s (x1.08 -> 30.0 s).
Render: `render_next.py` (render_all.sh prints `== all done`), then `assemble.py`. Thumbnail: `make_thumbnail.py` (made: `thumbnail.jpg`).
Check stills (SPP 8, 25 %): `check_stills.jpg`. Full-size test frame: ~23 s/frame at SPP 8 on 4 cores (901 frames) -> ~12 s at SPP 4.

Rules: Napoleon (grey greatcoat, sideways bicorne with a tricolour cockade), Berthier (blue coat, red sash, gold-trimmed bicorne) and
a servant are our own cartoon designs, not portrait copies. Rabbits, crates, carriage, chateau: our own code models.
Everything is built inside film.py (no engine change), so studio/toon3d/hybrid.py stays untouched.

| # | Line | Picture | Acting |
|---|---|---|---|
| 01 | Napoleon beat whole armies... but he was chased by rabbits (hook) | Napoleon proud in the park; at 2.3 s rabbits pour in at him | smug -> shocked, arms up, steps back; pill "FRANCE, EARLY 1800s" |
| 02 | His chief of staff, Berthier, set up a rabbit hunt for him | Berthier bows, presents the field + crates; Napoleon with gun | bow, present, talk; Napoleon pleased |
| 03 | But his man bought tame hutch rabbits, not wild ones | servant carries a hutch crate in, rabbits peek from crates | proud servant; pill "TAME, NOT WILD" |
| 04 | So when they were let loose, the rabbits didn't run away | crate doors drop, rabbits hop out, sit and stare; Napoleon aims | wink-aim -> confused |
| 05 | They rushed straight at Napoleon, and piled onto his legs | low camera: rabbits converge, pile on his boots | flail, wobble, shout |
| 06 | Some even climbed onto his carriages | the coach with rabbits on the roof and bench, one hops on the step | |
| 07 | It comes from one general's memoirs, so it may be stretched | Napoleon glares (rabbit on his hat), Berthier shrugs | pill "SOURCE: A GENERAL'S MEMOIRS (THIÉBAULT)" |
| 08 | but it's the one charge Napoleon never saw coming | close: Napoleon looks up at the hat rabbit, pats it, small smile | |
| 09 | Follow for more stories like this | both wave, rabbits hop | end card |
