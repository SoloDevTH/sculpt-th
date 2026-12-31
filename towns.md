# Towns: from the drawing to the finished town

**Every place comes off the drawing's pixels.** Plans that were thought out came 1.5 to 2 times too wide in every town, and everything built on them was done again. Single houses: [buildings.md](buildings.md); land and cliffs: [landscape.md](landscape.md).

`WORK` = the town's own folder; `S` = this skill's `scripts`. File forms: `S/README.md` and the head of each script.

## Four stages, a fresh agent for each
Each stage begins with the drawing (cut into its single pictures), this page and `WORK/STATE.md`; it ends with its gate passed and STATE.md rewritten (at most 3 KB: numbers, files, commands, what is open). Nothing else is handed on.

| Stage | Makes | Gate |
|---|---|---|
| **1 Design, plan, land** | `parts.json` = every thing of every picture in words; `place.json` -> plan in metres; `form.py` = form of the land | `detail.py list` PASS; `place.py gate` PASS on `place.ours.png` |
| **2 Bodies** | house kinds, walls, gates, the heart, signs and goods, each beside the drawing | `detail.py sheet` of the pieces, no leaks |
| **3 Town** | pieces laid, ground, goods; first full picture | gate PASS again on that picture; `check.py` 0 faults |
| **4 Likeness** | 5 largest differences at once; materials measured | `detail.py gate` PASS for every picture; no MATERIAL and no GRAIN flag; then whoever ordered it looks |

Gate: mean 3 % of the picture's breadth, worst 8 %, sizes x.87-1.15, houses within a tenth. NOT YET names camera, plan, size or proportion: mend THAT in this stage, whatever the colours look like. Three mended rounds without PASS: hand in with numbers and cause, do not go on.

### Stage 1
0. `parts.json` for ALL pictures of the sheet (SKILL.md, "The design"). For a town 50-80 things. Water, bridges and ways that only a side view shows get their place in the plan NOW: where they come from, where they go.
1. `python S/place.py fit WORK/place.json` (its head tells the form). Heights, fronts and right angles spread over the WHOLE picture; then the two front feet of EVERY building, all walls, gates, streets, quays, shores, fields. NOT HELD: more measures far off and across. Look once at `place.over.jpg`: do feet stand on the net's level?
2. Several pictures: the one from above gives the PLACES; every other one gives its own things, and all of them are built. Where words and drawing differ in number or size, the drawing goes first; note it in STATE.
3. Real or given ground? Then the plan is fitted into it: read its heights before you draw the land.
4. `WORK/form.py` with `land(x, y)` in the plan's frame (landscape.md). `python S/place.py boxes WORK/place.json`: land and plain houses through the drawing's own camera, beside the drawing. `python S/place.py check WORK/place.json`: 0 faults, no front closer than 1.2 m to a wall or neighbour.
5. Read 10-16 things off `place.ruler.jpg`: `python S/place.py gate WORK/gate1.json`. A drawing often has a second, flatter camera for its background: then leave far summits out of the gate and name them in STATE.

### Stage 2
Kinds: 5-8 for a village, 8-12 for a small town, 14-20 for a middle one; no two alike side by side; roof tones a third each. `python S/api.py WORD` first: walls, towers, gates, stairs and most houses exist. The heart (church, castle, hall) gets its own card and `fit.py`, and is looked at from its own camera now.
Measure on the drawing, not by habit: height of each gate way as a share of its tower, breadth of the merlons, share of plain plaster to stone and timber.

### Stage 3
1. `WORK/layout.json` from the plan by a small script of your own, again after EVERY change of form or plan.
2. `python S/cut.py WORK` (rock) and `python S/ground.py WORK paint mesh flags stones water`.
3. `python S/town.py WORK` -> `out/town.glb` and `out/view_town.png` with the drawing's camera and crop. Then `place.py gate` and `check.py`.

What the drawings show and first builds forget, look for each:
- **green between the houses**: gardens, bushes, grass strips, low walls. Bare paving from wall to wall is wrong in nearly every town.
- **streets lead somewhere**: main street 7-8 m, lanes 2.5-4.5, filled with outer stairs, awnings, benches, washing; paving calm, joints only a little darker than the stone.
- **walls closed all round**, also at the water, at bridges and at the back; gate ways as high as drawn.
- goods in groups by trade, 14-20 things within 25 m of each eye camera, none before the lens, 1.4 m free before doors.
- trodden earth, stones and tufts along the walls' feet. Smoke from one house in five.

### Stage 4
1. `python S/place.py colour WORK/gate2.json`: 12-20 boxes of ONE surface each, at least 3 of them in the shade. "should be #.." is the tone the surface needs in YOUR picture's light. Look at the boxes drawn on both pictures once: a box on a roof here and a wall there proves nothing.
2. Form differences first (five, the largest), then all flagged tones in one edit. Correct by the measured ratio, never by eye: tones set by eye got worse in the first round every time.
3. Two rounds. Under 2 points gained in a round: stop and write what blocks it.
The last picture comes from the FINAL renderer (your engine), same camera; its light differs, so measure again there.

## What went wrong in more than one town
| Seen | Cause, cure |
|---|---|
| white and black specks on roofs and walls | raised edges of 1-3 cm: slates, boards, flags nearly flat, joints in the texture |
| roof or wall reads as noise from afar | tint from piece to piece within 5 %, joints half as dark |
| masonry too coarse | 10-14 courses to a door |
| plastic look | pure strong colour: take the hex from the drawing's middle tones |
| a tint does nothing | above 1 it is cut off: take a lighter texture |
| rows like teeth, one box beside another | groups, uneven tops, three variants, fronts set back 0-.8 m |
| ground one flat colour | trodden patches, painted ruts, shade at the wall's foot |
| two greens side by side | rim, ledges and meadow take their green from ONE function |
| the town stands on a box | the land rises to the town over 100 m and more, or real cliffs carry it |
| people fall, doors shut off | rails in the hull 1.16 m and more; `check.py` after the LAST goods |
