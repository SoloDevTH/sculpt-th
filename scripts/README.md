# The scripts
Python 3.9+, numpy, Pillow. The head of each file says its arguments and file forms (`sed -n 1,30p FILE`).

| Command | Gives |
|---|---|
| `detail.py list / sheet / gate parts.json` | is every thing the drawing shows described, built and like it? |
| `place.py fit / boxes / check / gate / colour FILE.json` | camera and places off the drawing's pixels; proof of places, sizes, materials |
| `fit.py fit.json` | sizes and camera of ONE piece |
| `api.py [WORD]` | what the builder can do |
| `lib/atlas.py town` | the picture of materials, once a work folder |
| `go.py KIND ..` | builds pieces, one picture beside the drawing |
| `cut.py WORK`, `ground.py WORK` | cliffs as one skin; painted ground, paving, stones, water |
| `town.py WORK [VIEW ..]` | `out/town.glb`, `out/view_<name>.png` with the drawing's camera |
| `check.py WORK` | houses in one another, doors reachable on foot, walls closed |
| `shot.py OUT.jpg MODEL.glb` | a picture of any GLB |
| `palette.py`, `pair.py`, `leak.py` | colours as numbers; two pictures side by side; faces seen from behind |
| `selftest.py` | runs all of it on `demo/` |

A work folder: `place.json` (readings) -> `place.plan.json`; `parts.json`; `form.py` (`land(x, y)`); `homes.py` (kinds); `layout.json` (pieces with x, y, z, turn, size); results in `out/`. `demo/` shows each of them.
After a change of a builder build the pieces again before `check.py`: it reads their hulls.
