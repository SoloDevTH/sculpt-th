# Towns, stages 2 to 4: bodies, town, likeness

The stages and their gates: [towns.md](towns.md). `WORK` = the town's own folder; `S` = this skill's `scripts`. **Gate:** mean 3 % of the picture's breadth, worst 8 %, sizes x.87-1.15, houses within a tenth; three mended rounds without PASS: hand in with numbers and cause.

## Stage 2
Kinds: 5-8 for a village, 8-12 for a small town, 14-20 for a middle one; no two alike side by side; roof tones a third each. `python S/api.py WORD` first: walls, towers, gates, stairs and most houses exist. The heart (church, castle, hall) gets its own card and `fit.py`, and is looked at from its own camera now.
Measure on the drawing, not by habit: height of each gate way as a share of its tower, breadth of the merlons, share of plain plaster to stone and timber.

## Stage 3
0. `python S/lib/atlas.py town` once, before the first piece is built.
1. `WORK/layout.json` from the plan by a small script of your own, again after EVERY change of form or plan.
2. `python S/cut.py WORK` (rock) and `python S/ground.py WORK` (ground, paving, stones, high grass, far mountains, water; single parts by name).
3. `python S/town.py WORK` -> `out/town.glb` and `out/view_town.png` with the drawing's camera and crop. Then `place.py gate` and `check.py`: it must name the houses it has really checked. With view names `town.py WORK VIEW ..` makes only pictures; once more without names before the hand-in.

What the drawings show and first builds forget, look for each:
- **green between the houses**: gardens, bushes, grass strips, low walls. Bare paving from wall to wall is wrong in nearly every town.
- **streets lead somewhere**: main street 7-8 m, lanes 2.5-4.5, filled with outer stairs, awnings, benches, washing; paving calm, joints only a little darker than the stone.
- **walls closed all round**, also at the water, at bridges and at the back; gate ways as high as drawn.
- goods in groups by trade, 14-20 things within 25 m of each eye camera, none before the lens, 1.4 m free before doors.
- trodden earth, stones and tufts along the walls' feet. Smoke from one house in five.

## Stage 4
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
