---
name: sculpt-from-reference
description: Use when a house, town, castle, street, plant, rock, cliff, landscape or other lifeless 3D model has to be planned, built, corrected or judged against a reference picture (concept art, photo, sheet); when a model "is not like the drawing", when rounds of correction do not end, when a town comes out too wide or in the wrong places, when cliffs look like stacked boxes, or when sculpting eats too many tokens.
---

# Sculpt from a reference

**Write down EVERY thing the drawing shows, measure it, build with shared functions, look once, correct everything at once.** Whoever does this is near in 1-2 rounds. Whoever looks and turns one screw at a time takes 5-10.

If the project has `.claude/sculpt-project.md`, read it after this page: its paths, engine, limits and finished pieces go before the defaults here. If it has none and the work will go on for days, write one (engine and how to take a picture in it, scale, triangle limits, where finished families lie).

`S` below = the folder `scripts` beside this page. They need Python with numpy and Pillow, nothing else; they write GLB, which Godot, Unity, Unreal, Blender and three.js read. First time on a machine: `python S/selftest.py`. Work in Blender or in an engine's own editor is just as good: then `S/place.py`, `S/fit.py` and the gates below still hold, on pictures of YOUR renderer.

| Work | Page |
|---|---|
| a whole town, village, castle with its ground | [towns.md](towns.md) |
| land, mountains, cliffs, water | [landscape.md](landscape.md) |
| one house, hall, wall, bridge | [buildings.md](buildings.md) |
| one tree, plant, stone, cave mouth | [nature.md](nature.md) |

People, animals and monsters are not covered: they need other methods.

## The design: every thing in words, before anything is built
Places and sizes are half a design. A town that stood within .6 % of the drawing's places was still refused: a river with an arcade over it had been left out, a crown sign was three triangles. Nobody had written down what the pictures show, so nobody missed it.
1. Cut the sheet into its single pictures and **enlarge each to about 1200 px** before you describe it; small things (signs, lamps, rims) x6. At the sheet's own size a crown is 40 px and looks like three spikes.
2. `parts.json` (form: head of `S/detail.py`): one entry a thing, 15-30 a picture. `is` holds the shape from top to bottom, counts, proportion, profile, colours in hex, what it hangs on or stands in: "crown: band with a rim above and below, one red lozenge, FIVE slender points, the middle one highest, a ball on each", never "crown sign".
3. `python S/detail.py list parts.json`: nothing without words and numbers, no field of the picture undescribed.
4. **Shown in one picture, absent in another: it is built.** Find where it fits so that the other picture still holds. Only whoever ordered the work may leave a thing out; until then it is an open point at the TOP of your answer, not a line at the end of a state file.
5. Whoever builds gets the entries word for word plus the enlarged crop. Afterwards fill in `ours` and `state`, `python S/detail.py sheet parts.json`: every thing side by side. "Present" is not "same". `detail.py gate` PASS = nothing undescribed, missing or different.

## The round (one piece or one family; towns and lands have their own order in their pages)
1. **Card** (one look at the drawing, cropped large). Write `<piece>.md`, at most 25 lines, every slot filled:
   - scale: what gives metres (man 1.75 m, door 2.0-2.4 m); width, depth, height, eave height; the roof's share of the height
   - counts: storeys, roofs, windows a side, steps, posts, clumps
   - 8-14 points in pixels with their place in metres -> `fit.json`
   - 4-8 materials: hex of the lit side and of the shaded side
   - the 5 things that make it THIS piece; what is on each side wall, at the foot, on the roof
   - contradictions and hidden sides: decide now, one line each
2. **Proportion before any detail:** `python S/fit.py fit.json` solves sizes and camera from the points in one call. Every point under 5 %.
3. **Find the builder:** `python S/api.py` (names), `python S/api.py WORD` (signatures). New code only for what no function gives, one function a thing.
4. **Build and look:** `python S/go.py KIND ..` builds, checks and leaves ONE picture beside the drawing.
5. **List the 5 largest differences, form first,** then colour. Correct ALL of them in one edit, build again.
6. **Hand in** after the second or third look; open points become a line, not another round. The same point fails twice: take another construction. A third turn of the same screw never helped.

First piece of a family all the way to the final renderer, then the others with the same functions.

## What counts as a fault
- **A thing missing or of another shape** always. Proof: `S/detail.py gate`.
- **Form, place, size, count** always. Proof: `S/place.py gate`, or `S/fit.py` for one piece.
- **Material and grain**, with the picture's light taken out: `S/place.py colour`. Flag `<- MATERIAL` = the surface has the wrong tone whatever the light; `<- GRAIN` = its pattern is more than 1.8 x too strong or too weak. No flag left = done.
- **Not a fault of the sculpting:** sun, shadow, exposure, haze, bloom, the engine's own water and sky. Do not sculpt against them; set the light once (turn of the sun as in the drawing, then brightness) and go on.
- Shade that is PAINTED into the model is the model's: keep it to clefts, joints, under eaves and at the wall's foot. Never paint a whole face dark to copy the drawing's shadow.
- A number is no proof of beauty. Before the hand-in look at the pair at full size and say what a stranger would see first; and give the picture to whoever ordered it.

## Tokens
Measured over nine long sculpting sessions: 56-71 % went into re-reading the own long history at every call, 20-27 % into calls that only waited, 20-31 % into pictures. So:
- **A fresh subagent for each family or stage,** with the drawing's path and crop, folder, sizes, and "use the skill sculpt-from-reference". It answers in 10 lines; the caller looks at one picture.
- **Few calls:** build + check + picture is one command. Long jobs run in the background and wake you when done: no `sleep`, no loop that asks.
- **Pictures cost width x height / 750 tokens and stay in the history:** one contact picture of at most 1200 px a round; the card replaces a second look at the drawing.
- **At most 60k tokens read before the first file is written.** No script over 8 KB whole: `python S/api.py --in FILE-or-FOLDER [-- WORD]`, then `sed -n` of the one function.
- State file at most 3 KB: done, in hand, next.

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
