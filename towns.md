# Towns: from the drawing to the finished town

**Every place comes off the drawing's pixels.** Plans that were thought out came 1.5 to 2 times too wide in every town, and everything built on them was done again. Pages a stage: 1 this one, [design.md](design.md), [plan_from_drawing.md](plan_from_drawing.md), [landscape.md](landscape.md) · 2 [buildings.md](buildings.md), [town_build.md](town_build.md) · 3 and 4 [town_build.md](town_build.md), [judging.md](judging.md).

`WORK` = the town's own folder; `S` = this skill's `scripts`. File forms: `S/README.md` and the head of each script.

## Four stages, a fresh agent for each
Each stage begins with the drawing (cut into its single pictures), the pages of its row and `WORK/STATE.md`; it ends with its gate passed and STATE.md rewritten (at most 3 KB: numbers, files, commands, what is open). Nothing else is handed on.

| Stage | Makes | Gate |
|---|---|---|
| **1 Design, plan, land** | `parts.json` = every thing of every picture in words; `place.json` -> plan in metres; `form.py` = form of the land | `detail.py list` PASS; `place.py gate` PASS on `place.ours.png` |
| **2 Bodies** | house kinds, walls, gates, the heart, signs and goods, each beside the drawing | `detail.py sheet` of the pieces, no leaks |
| **3 Town** | pieces laid, ground, goods; first full picture | gate PASS again on that picture; `check.py` 0 faults |
| **4 Likeness** | 5 largest differences at once; materials measured | `detail.py gate` PASS for every picture; no MATERIAL and no GRAIN flag; then whoever ordered it looks |

Gate: mean 3 % of the picture's breadth, worst 8 %, sizes x.87-1.15, houses within a tenth. NOT YET names camera, plan, size or proportion: mend THAT in this stage, whatever the colours look like. Three mended rounds without PASS: hand in with numbers and cause, do not go on.
