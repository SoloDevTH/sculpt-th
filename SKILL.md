---
name: sculpt-from-reference
description: Use when a house, town, castle, street, plant, rock, cliff, landscape or other lifeless 3D model, or a still figure (person, bust, statue, hero in armour, cape, long hair) has to be planned, built, corrected or judged against a reference picture (concept art, photo, sheet); when a model "is not like the drawing", when rounds of correction do not end, when a town comes out too wide or in the wrong places, when cliffs look like stacked boxes, or when sculpting eats too many tokens.
---

# Sculpt from a reference

**Write down EVERY thing the drawing shows, measure it, build with shared functions, look once, correct everything at once.** Whoever does this is near in 1-2 rounds. Whoever looks and turns one screw at a time takes 5-10.

Read this page, then ONLY the row of your work, its pages in one call. If the project has `.claude/sculpt-project.md`, its paths, engine, limits and finished pieces go before the defaults here; if it has none and the work will go on for days, write one (engine and how to take a picture in it, scale, triangle limits, where finished families lie).

| Your work | Read | Begin with |
|---|---|---|
| what does the drawing show; an order for somebody who builds | [design.md](design.md) | `detail.py list` |
| one house, hall, wall, bridge, sign | [buildings.md](buildings.md) | the round below, `fit.py` |
| one tree, plant, stone, cave mouth | [nature.md](nature.md) | the round below |
| land, mountains, cliffs, water | [landscape.md](landscape.md) | `place.py fit` |
| town, village, castle: plan and land | [towns.md](towns.md) + [design.md](design.md) + [plan_from_drawing.md](plan_from_drawing.md), for its land [landscape.md](landscape.md) | `detail.py list`, then `place.py fit` |
| the same: its houses and walls | [buildings.md](buildings.md) + "Stage 2" of [town_build.md](town_build.md) | `api.py WORD` |
| the same: put together, made alike | [town_build.md](town_build.md) + [judging.md](judging.md) | `town.py`, `place.py gate` |
| "not like the drawing", compare, correct, hand in | [judging.md](judging.md) | form: `detail.py gate`; colour: `place.py colour` |
| a person, bust, statue; armour, cape, hair exactly as drawn | [figure.md](figure.md) | `figure/fig.py net` |
| the reference is missing, too small, contradicts itself, one wants it without its light | [drawings.md](drawings.md) | |

`S` in all pages = the folder `scripts` beside this page; what each command does: `S/README.md`. Python with numpy and Pillow, nothing else (only the figure kit wants Blender); they write GLB, which Godot, Unity, Unreal, Blender and three.js read. First time on a machine `python S/doctor.py` (seconds); `python S/selftest.py` (minutes) only after changes to the scripts. Blender or an engine's own editor is just as good: then `S/place.py`, `S/fit.py` and the gates still hold, on pictures of YOUR renderer.

Not covered: animals, monsters, anything that has to move. Small people in a town (30 m and farther): `S/demo/shapes.py` has a man and a horse in several poses, no figure kit wanted; mark them "small figure" in `parts.json`.

## Always
- The numbers of these pages are measures and limits, not a look. Style, materials, colours, kinds of houses come from the drawing in hand and from the person who ordered it, never from a page, a demo or another town. Before the hand-in: what five things does a stranger see first, and who asked for them?
- **Shown in one picture, absent in another: it is built.** Only whoever ordered the work may leave a thing out.
- A fault is a thing missing, or of another form, place, size, count, material or grain. Sun, shadow, haze, exposure are not: never sculpt or paint against them.
- No number and no mark is a pass: the word of whoever ordered it is.

## The round: one piece or one family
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

## Tokens
Measured over nine long sculpting sessions: 56-71 % went into re-reading the own long history at every call, 20-27 % into calls that only waited, 20-31 % into pictures. So:
- **A fresh subagent for each family or stage,** with the drawing's path and crop, folder, sizes, and "use the skill sculpt-from-reference". It answers in 10 lines; the caller looks at one picture.
- **Few calls:** build + check + picture is one command. Long jobs run in the background and wake you when done: no `sleep`, no loop that asks.
- **Pictures cost width x height / 750 tokens and stay in the history:** one contact picture of at most 1200 px a round (a sheet of several views: only the views the round has changed, all of them once at the end); the card replaces a second look at the drawing.
- **At most 60k tokens read before the first file is written.** No script over 8 KB whole: `python S/api.py --in FILE-or-FOLDER [-- WORD]`, then `sed -n` of the one function.
- State file at most 3 KB: done, in hand, next.
