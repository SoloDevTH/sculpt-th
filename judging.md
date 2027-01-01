# Judging and correcting: what is a fault, what is not

`S` = this skill's `scripts`. List the 5 largest differences, form first, correct ALL in one edit, look again.

## Before every look
| Check | |
|---|---|
| Did the build succeed? | delete the old picture first, chain with `&&` |
| Edited by script? | assert that the text was found exactly once |
| First colours | almost always too light, too red, too yellow: hex from the drawing, never by feeling |
| Side walls, back, foot | 2-3 things on each |
| Repeats | the same tree, stain, rug in every piece: 3 variants at least |
| Eye height | look from 1.7 m in its street or stand too, not only alone and from above |
| Foreign colours | anything in a colour the drawing has nowhere (blue pipe, neon grass) goes out |

## What counts as a fault
- **A thing missing or of another shape** always. Proof: `S/detail.py gate`.
- **Form, place, size, count** always. Proof: `S/place.py gate`, or `S/fit.py` for one piece.
- **Material and grain**, with the picture's light taken out: `python S/place.py colour PAIR.json` (the gate's file with 12-20 boxes of ONE surface each in both pictures; form: head of `S/place.py`). Flag `<- MATERIAL` = the surface has the wrong tone whatever the light (more than 10 off); `<- GRAIN` = its pattern is more than 1.8 x too strong or too weak. No flag left = done.
- **Not a fault of the sculpting:** sun, shadow, exposure, haze, bloom, the engine's own water and sky. Do not sculpt against them; set the light once (turn of the sun as in the drawing, then brightness) and go on.
- Shade that is PAINTED into the model is the model's: keep it to clefts, joints, under eaves and at the wall's foot. Never paint a whole face dark to copy the drawing's shadow.
- **Did only that change?** After every correction `python S/changed.py BEFORE AFTER --mine x0,y0,x1,y1`: names what else moved, no look needed when it says ONLY WHAT WAS WANTED. Specks: `python S/specks.py --gate gate.json`.
- **The word of whoever ordered it** goes into `verdicts.jsonl`, word for word, bound to the exact picture (`python S/verdict.py add ..`). `gates` shows which of your marks agree with that person; one that does not is only a warning. A changed picture is not judged.
- A number is no proof of beauty. Before the hand-in look at the pair at full size and say what a stranger would see first; and give the picture to whoever ordered it.
