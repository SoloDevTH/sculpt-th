# Scripts: from a reference picture to a GLB
Python 3.9+, numpy, Pillow; nothing else. `python doctor.py` = is this computer ready, `python selftest.py` = every command on the made-up towns in `demo/` (3 to 6 min). Called without arguments a script tells how it is used. Exit 0 good, 1 not good, 2 wrong call.

| Command | Gives |
|---|---|
| `place.py fit SPEC` / `boxes` / `check` | camera and places in metres off the drawing; bare forms through it; faults of the plan |
| `place.py at PLAN x,y,z` | pixels of the drawing as metres |
| `place.py gate PAIR` / `colour PAIR` | does ours stand where the drawing has it; the same tones |
| `detail.py list\|sheet\|gate PARTS` | every thing of the drawing described, built, like it |
| `ways.py SPEC` | can one walk there, before anything is built |
| `fit.py SPEC` | camera and proportions of ONE piece |
| `go.py KIND ..` | builds pieces, leak check, one picture beside the drawing; `--run SCRIPT` a script of your own with the kit on its path |
| `cut.py WORK` | cliffs as one skin of rock |
| `ground.py WORK` | ground, paving, stones, water, high grass, far mountains |
| `town.py WORK` | `out/town.glb`, `out/view_<name>.png` |
| `check.py WORK` | houses in one another, doors, ways, ring of walls |
| `shot.py OUT.jpg A.glb` | picture of any GLB |
| `palette.py` `pair.py` `leak.py` | colours as numbers; two pictures in one; faces from behind |
| `changed.py A B` `specks.py` | did only that change; lone pixels |
| `verdict.py add\|state FILE` | what the person said of exactly this picture |
| `api.py [WORD]` | what the builder can do |
| `lib/atlas.py town` | picture of materials, first of all (15 s) |
| `lib/light.py HEX` | the paint that shows this colour |
| `figure/fig.py net\|cut\|build\|look\|over\|turn\|glb` | people, busts, statues; wants Blender |
| `figure/figtest.py` | the figure kit on a made-up bust |
| `package_test.py` | after changes to this package |

**Work folder**
```
set.json  {"prefix": "t1"}       pieces.json  {"h1": {"script": "homes.py", "ref": "town.png@x0,y0,x1,y1"}}
homes.py  form.py  place.json  layout.json  views.json  parts.json      out/ is made
sculpt.json (optional, also in a folder above)  {"walk": "cmd {glb}", "studio": "cmd {glb} {cam} {out}", "light": "x.npz"}
```
Order: atlas, place.py fit, ways.py, go.py, cut.py, ground.py, town.py, gates, check.py. Patterns in `demo/`: `homes.py` houses, `shapes.py` hall, gate, horse, man, `form.py` a coast, `form_steppe.py` grass, river, mountains.
