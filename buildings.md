# Buildings: single houses, halls, walls, bridges

`S` = this skill's `scripts`. A work folder holds `homes.py` (your kinds), `pieces.json` (form: head of `S/go.py`), optionally `set.json`; results go to `out/`. Axes when building: x right, y back, the front looks to -y, z up, metres. In Blender or another tool the numbers and lists below hold just the same.

## A house in a few lines
```python
import sys; sys.path.insert(0, "<S>/lib"); from homekit import *
palette(stone=("c2b08c", "b8a683", "cbb996"), mortar="9a8a69", plaster="eadbb8", roofs={"a": "b0604a", "b": "9c5240"})   # hex off the drawing's LIT side
main({"h1": dict(W=5.8, D=6.8, hs=(3.0, 2.8), walls="st", ridge="x", rh=3.0, roof="a", seed=11, jut=.45,
     ops=[[[Dr(1.7), Wn(4.2, 1.15)], [Wn(3.0, 1.2)], [], [Wn(3.2, 1.2)]],                 # ground floor: front, right, back, left
          [[Wn(1.7, 3.9), Wn(4.3, 3.9, sh=OAK)], [], [Wn(3.0, 3.9)], []]],                # upper floor
     rooms=[("kitchen",), ("bed",)], stack=[(-1.7, .9)], dorm=[(1.3, 1)])})
```
Once a folder `python S/lib/atlas.py town` (the picture of materials), then `python S/go.py h1`. Rooms, stairs, hull, near and far form come by themselves. What every word means: `sed -n 1,12p S/lib/homekit.py`. A pattern with three kinds: `S/demo/homes.py`.

| Wanted | In `S/lib` |
|---|---|
| whole houses, stone, plaster, half-timber, tiles, thatch | `homekit.py` |
| town walls, towers, gates, stairs to the walk, quays, moles | `townwalls.py` (`size`, `tones` first) |
| stalls, fences, lamps, signs, sheds, trees, bushes | `yardpieces.py`, `props.py`, `yardkit.py` |
| dressed stone in any colour, round arches, domes | `ashlar.py` |
| round huts, thatch cones, mud walls, other doors | `roundhouse.py` |
| furniture, rooms by their use | `furnish.py`, `inside.py` |

`python S/api.py WORD` gives signatures; new code only for what none of them has.

## Numbers
- **Colours are not guessed.** `tint("d9ab68")` of `S/lib/light.py` paints so that the package's renderer SHOWS that colour. Another engine shows other colours: measure there with `S/place.py colour` and correct by its "should be".
- Texture about 170 px/m; joints quiet (contrast a third), or the wall reads as bricks from 200 m.
- Walls .30 m; door 1.42 x 2.38, sill .18; foot 2 m under the floor; scale of one kind in a town .85-1.2.
- To be walked through: step at most .27, flight at least 1.25 wide, 2.0 head room, 1.45 m free at the stair's foot, rails 1.15 in the hull, no door leaf in the hull.
- Near form 11-14k triangles (more where it is seen), far .5-1.5k as its own simple form, hull at most 700.

## What makes it live
Roof laid tile by tile with sag and gaps, beam ends, sills, shutters at different angles, runs under sills, mended plaster, ivy, ladder, wood pile, pots, bench; rooms by their use with their own rug, bed cover, picture. About one in four worn.

## Signs, lamps, ironwork
Small and near the eye: here a wrong shape is seen first. Enlarge x6, write outline, rim, relief, number of points, arm and chains into `parts.json`, build them as raised forms, and compare each alone beside its crop.

A whole town: [towns.md](towns.md). Cliffs and land: [landscape.md](landscape.md).
