# Towns, stage 1: the plan off the drawing's pixels

Use it when a town came out too wide, too loose or with things in the wrong place, and for every new plan. Gate and the other stages: [towns.md](towns.md). Tried on five towns (a village of 11 houses, a pit with four levels, a ring of round huts, a walled isle, a ring of reefs): one or two rounds each, mean error .5 to 2.3 % of the picture, where thought-out plans had failed two or three rounds. `S` = this skill's `scripts`, `WORK` = the town's folder.

## Order of work (the points 1-19 below say how)
- **Step A.** `parts.json` for ALL pictures of the sheet ([design.md](design.md)). For a town 50-80 things. Water, bridges and ways that only a side view shows get their place in the plan NOW: where they come from, where they go.
- **Step B.** `python S/place.py fit WORK/place.json` (its head tells the form). Heights, fronts and right angles spread over the WHOLE picture; then every building: its two front feet where they are seen, or the two ENDS OF ITS RIDGE with the ridge's height ("ridges"), which is surer under large roofs and in slanting views; all walls, gates, streets, quays, shores, fields. A round wall has no corners: its diameter along and across goes into "known", and any point of the circle seen from the two ends of a diameter gives a right angle for "square". NOT HELD: more measures far off and across. Look once at `place.over.jpg`: do feet stand on the net's level?
- **Step C.** Several pictures: the one from above gives the PLACES; every other one gives its own things, and all of them are built. Where words and drawing differ in number or size, the drawing goes first; note it in STATE. A building that is MIRRORED or has another form in its close view: place and direction from above, form from the close view, and it stands among the open points at the top of the answer.
- **Step D.** Real or given ground? Then the plan is fitted into it: read its heights before you draw the land.
- **Step E.** `WORK/form.py` with `land(x, y)` in the plan's frame (landscape.md). `python S/place.py boxes WORK/place.json`: land and plain houses through the drawing's own camera, beside the drawing. `python S/place.py check WORK/place.json`: 0 faults, no front closer than 1.2 m to a wall or neighbour. `python S/ways.py WORK/place.json`: every door, gate, quay, well reached on foot; look at the red.
- **Step F.** Read 10-16 things off `place.ruler.jpg`: `python S/place.py gate WORK/gate1.json`. A drawing often has a second, flatter camera for its background; sign: the fitted camera shows no sky, but the drawing does. Then far mountains do not belong to the land: give them as BACKDROP in `form.py` with "screen" = where the drawing has their foot and top, and leave them out of the gate.
  Pixels to metres for your own layout: `python S/place.py at WORK/place.plan.json x,y`, in a script `from place import metres`.

## Reading
1. **Cut and enlarge** the picture x5 with its own pixel numbers on it. Read every point there, never off the small sheet.
2. **Three points a building:** back-left corner, near corner, right corner of the foot, and the side its door is on. Feet hidden (close-built town): the same three corners of the ROOF, with its height z. Round things: middle of the foot and breadth.
3. **Roads, fences, walls, folds, wells, stalls, carts, even each animal** as pixels too.
4. **Silhouettes, not one house with other roofs:** one line a house: breadth and height in pixels, form, wall, roof. The size of the piece comes from there.
5. **Count the levels** before land is taken over from an older plan; read lip and foot of every rock face.
6. A second picture shows things the first does not (a channel, a hole, a back yard): find their place in the first plan where they disturb least, and give them a camera of their own on the sheet.

## Fitting
7. `place.py fit`: both fronts of every building as "known" (the size your real piece has), its three corners as "square", 5 to 8 upright edges as "up". A pond, yard or wall known to be round goes in along AND across. Leave "horizon" out when the sky is drawn with another, flatter camera; a fitted horizon far above the picture is normal then.
8. Look at `place.over.jpg` once. Drawings contradict themselves (back houses as large as front ones): take PLACE and TURN from the fit, SIZE from your pieces. A mean fault of 10 to 17 % among the measures is usual and did not hurt.
9. `from place import metres; g = metres("place.plan.json")` turns pixels into metres inside the plan script; on levels `g(x, y, z)` with the level's z. Check that lips and feet of the faces follow one another.

## Laying
10. Finished houses go on those places: middle of the front read, half the piece's depth behind it, the read turn. Who lives there stays.
11. Pieces too large for a crowded row: push them apart as circles, off lanes and wall, with a weak pull back to the read place. Never spread the whole plan.
12. Houses the order wants but the drawing does not show stand OUTSIDE its picture, on its roads.
13. **Packing closer:** scale the whole plan AND its camera by one factor, houses unchanged; then push whole bodies with their stairs apart, and let every shut-in house turn another side to a lane. About a seventh was the most the doors bore.
14. Ledges and terraces: stair 1.3 m wide AND 1 m free beside it; goods only where 1 m stays free; ledges closed round their corners; porches open 1.5 m at their ends.

## Proof
15. Camera of the sheet = the fitted camera; correct it by the land's height under eye and target, or all stands too high or too low. Crop ours to the drawing's shape.
16. Plain picture of the real pieces first, then `place.py gate` with 12 to 17 boxes read in OUR picture. Only then goods, light, colours.
17. **The gate knows place and size only.** Look at every drawn view beside ours as well: a town once passed the gate and looked nothing like its drawing (wrong story: water where the lake was dry, an upright tower where it leans).
18. **A town with levels needs a walk in three dimensions.** A check that knows one height a place called 11 of 11 doors reached where nobody could get down into the pit. Keep the search inside the town, else it runs over the plain and stops too early; a low number then proves nothing.
19. Do not change a plan while its build runs, and let a chain of steps STOP at the first one that fails: else old pieces stand in the new picture and nobody sees it.
