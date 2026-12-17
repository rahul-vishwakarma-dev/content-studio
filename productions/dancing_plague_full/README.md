# The Town That Couldn't Stop Dancing (Big Head Tales)

The dancing plague of 1518 in Strasbourg, ~33 s. Script, facts (with proof lines) and dropped claims: `episode.json`.

| Shot | Set | Line | Picture |
|---|---|---|---|
| 01 | town | In 1518, a whole city caught a dancing plague. | the market square full of wild dancers, slow push in ("STRASBOURG, 1518") |
| 02 | town | July, Strasbourg... nearly a week. | Frau Troffea in front of her house: foot taps, she dances, neighbours stare; cut to her a week on, exhausted, still dancing ("DAY 6...") |
| 03 | town | Within days, more than thirty people join her. | the crowd catches the dance one by one, camera pulls back ("30+ DANCERS") |
| 04 | town | One chronicle counts four hundred within a month. | a chronicler fills a book with tally marks, then a red "400" |
| 05 | town | The city's fix? Hire musicians and build stages... | a councillor points; drummer + piper on a new stage, dancers on it |
| 06 | town | Instead, dancers collapsed from exhaustion. | the music stops, three dancers flop down on the stage |
| 07 | shrine | It only ended in September... shrine to pray. | dancers kneel before a hilltop chapel, red shoes on their feet ("SEPTEMBER") |
| 08 | town | Follow for more stories like this. | Frau smiles, one last twirl, waves; end card |

New engine parts (studio/toon3d/hybrid.py): outfit `gown` (bodice + full skirt, optional apron), hats `coif` and `beret`,
presets `eu_woman`, `eu_woman2`, `eu_man`, `eu_man2`, `eu_musician`, `eu_council` (additive; Petya untouched).
Reusable set pieces in film.py: `house()` (half-timbered), `spire()`, `bunting()`, `well()`, `barrel()`, `tree()`, stage, chapel.

Render: `BUDGET=570 bash productions/dancing_plague_full/render_all.sh` (repeat), then `python productions/dancing_plague_full/assemble.py`.
