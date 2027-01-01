# Landscape: a whole land, or the land round a town

**Big form first, then rock, then ground, then plants, then air.** Colour was near in most lands while they still looked wrong: what was missing was form that throws shade, small litter at the feet, water, and land that goes on to the horizon. Single trees, stones: [nature.md](nature.md).

`WORK` = your folder with `form.py`; `S` = this skill's `scripts`.

## Card, before anything
View by view: horizon line (share of the height) · big masses from back to front, each with height, breadth, lean · where shade lies and how much · water: level, breadth, colour, still or white · ground: three tones with hex and shares · what lies on the ground within 5 m · plants: kinds, height, how closed · air: mist where, how far one sees.
Is there a land already? **Photograph it first**: often it is nearer to the drawing than a new one.

## The order of work
1. **Same camera.** `S/place.py fit` with "up" (men 1.75, doors 2.0-2.4, trees of known height, near AND far) and "horizon". It stays for all rounds.
2. **Form** as heights `land(x, y)` in `form.py`: lowland + ribs + terraces + cones of scree between the ribs + water cut in + coast + a soft run-out of 300 m and more. Natural lines: no ring, no box, no equal bumps, no even steps. Look at it with `S/place.py boxes` beside the drawing and correct the FORM here; later it costs ten times as much.
3. **Gate:** 10-16 things (summits, ends of cliffs, bends of the water, edges of woods) through `S/place.py gate` ("land": true when there are no houses). PASS before any rock or plant.
4. **Rock** (below). 5. **Ground**: painted by slope, height, wetness; worn ways; litter. 6. **Water.** 7. **Plants** in groups with clearings. 8. **Air**: mist in low bands between the masses, not one veil.
9. All standpoints in ONE picture, the 5 largest differences, all corrected at once. Three such rounds at most. Near colours but "not like it" means steps 2 and 5-8, not another tint.

## Cliffs and mountains: ONE continuous skin
Great rock is never made of pieces. Blocks laid by hand or rule, upright pillars and courses failed every time: organ pipes, teeth, heaps of boxes, curtains.
- `python S/cut.py WORK` cuts the steep land of `form.py` along leaning joints into one skin; `python S/ground.py WORK ..` makes the models. In an own tool: a solid cut by three families of leaning joints (masses, slabs, blocks), its surface taken as one mesh.
- **Read the masses off the drawing one by one**: x, breadth, turn, lean, how far out, height of the head. `Block`, `solid`, `slab`, `row` in `S/landkit.py` put them on the height form; heights alone give flutes and spikes. Usual faults, in this order: too FEW and too BROAD bodies, heads all at one height, faces quite flat, a straight crack that runs over several bodies.
- Three sizes: bodies (6-20 m), clefts that split each body in 2-4, small breaks only at edges and feet. No small plates over the whole face: they read as a mosaic. Tall cells, few tones, true shade in the clefts.
- Grass: one green for meadow, rim and ledges, from one function. The turf runs over the edge as a soft uneven lip with short tongues; no polygon patches, no scraps in the middle of a face; grass only on real ledges.
- Foot: hundreds of countable stones of .3-2.5 m and some lower broken bodies on darker ground, never a grey stain. Edge: bushes where grass meets rock.
- Far mountains that nobody reaches: BACKDROP in `form.py` (example `S/demo/form_steppe.py`), not land; their foot stands in mist or behind a hill, never on a bare line. Mountains one walks on: one joined body, ribs standing out, grass and scree as tongues between; behind them two or three rows, each paler.
- Hill with crags: a smooth grass slope, single slabs in it. Snow: few pointed slanting strips in hollows. Basalt: dark, few tones, columns broken at uneven heights and leaning in groups.
- Rock in the drawing's own tone, measured on its lit side. Far cliffs go paler and bluer by the AIR, not by paint.
The cliff belongs to the whole surroundings (300-1000 m), not to a collar round the town. Never lift a town on a box.

## The standpoints and what each usually lacks
| View | Look for |
|---|---|
| eye 1.7 m | stand on a bank or path, not in leaves; layers: near plant, trunks, mist, far edge |
| ground close by (weakest of all) | roots, twigs, wet earth, dead leaves in SMALL pieces, many; not an even ground with a few large leaves |
| 8 m up | crowns with gaps; paths, pools and lanes that lead somewhere |
| 70 m up | the land goes on to the horizon or to hills; crowns in clumps with deep gaps; patches of 5-40 m lighter and darker |
| evening, night | glints on water; no floor lit flat; night not black |

## Kinds of land
- **Woods:** closed crowns need about 2.6 times the ground in crown area. Trunks grey-beige, darker at the foot; never white.
- **Jungle, thicket:** three storeys, vines, buttresses, logs, net of roots; light in spots.
- **Marsh, swamp, mangrove:** pools and lanes joined to each other, wet dark mud with a glint, few bright greens, roots standing in the water.
- **Desert:** crest sharp, lee 32-34 deg, windward 8-12 deg, 4-15 m high, 40-120 m apart, winding; flat pans between.
- **Badlands, canyon:** steps 1.5-6 m upright, treads 15-60 m, edge jagged by 2-8 m, dark band under each hard bed, gullies that join downhill.
- **Savanna, steppe:** high grass as a cover of its own (`GROUND["grass"]` in `form.py`, kept off the ways by `NOGRASS`; example `S/demo/form_steppe.py`), leaning one way, thinner on trodden ways; patches in the ground, bushes, mounds, stone heaps; from 70 m never bare brown.
- **Alpine:** few large calm faces, long ribs from the crest, crumble only at the feet and in gullies.
- **Ice fronts:** blocks with upright breaks, blue only in the clefts.

## Water
The final renderer's own water where it has one; a plane only in previews. Falls in two or three ledges, boulders on the lips (a smooth channel shows no white), wet dark band at the edge, stones and weed; the sea bed 5 m deep at a quay, shallow and lighter toward a beach.

## Marks
One's own marks were 15 to 25 points too high wherever they were checked. Write instead what a stranger would first see as different.
