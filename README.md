# sculpt-from-reference

A skill for [Claude Code](https://claude.com/claude-code): build towns, houses, cliffs and landscapes as 3D models **after a reference picture**, and prove that they are like it.

![demo](docs/demo.jpg)

*Left: the "drawing" of the demo town. Right: the town built from what was measured in it. Both made by the scripts in this repository; no foreign art inside.*

## What it does
- **Every thing in words first.** `detail.py` refuses a design in which something the picture shows has not been described, and later one in which it is missing or of another shape.
- **Places off the pixels.** `place.py fit` solves the camera of the drawing and gives every house, wall and street in metres; `place.py gate` proves that yours stands where the drawing has it.
- **Colours without the light.** `place.py colour` takes sun and shadow out before it compares, so that only faults of the material count.
- **Builders** for houses with rooms, town walls, gates, quays, cliffs as one skin, ground, and a renderer of its own. Output is GLB: Godot, Unity, Unreal, Blender, three.js.

- **Figures after one drawing.** `figure/`: body, armour, face, hair and cape from outlines traced in the drawing, built in Blender.

![figure](docs/figure.jpg)

*Left: the flat "drawing" of the made-up guard. The others: what the kit builds from its traced outlines.*

Animals, monsters and anything that has to move are not covered.

## Install
Python 3.9 or newer with `numpy` and `Pillow`. No engine, no Blender, no graphics card. Only the figure kit wants [Blender](https://www.blender.org) 5.

```
pip install numpy pillow
git clone https://github.com/SoloDevTH/sculpt-th ~/.claude/skills/sculpt-from-reference
```
Check the installation: `python ~/.claude/skills/sculpt-from-reference/scripts/doctor.py` (seconds), or every command on two made-up places: `selftest.py` in the same folder (3 to 6 minutes)

For one project only, clone into `<project>/.claude/skills/`. Then ask Claude Code, for example: *"Build this village after sheet.png with the skill sculpt-from-reference."*

## Pages
[SKILL.md](SKILL.md) is the front page: the method in short and a table that sends each kind of work to its own page, so that only what is needed is read.

| Work | Page |
|---|---|
| describe every thing of the drawing before building | [design.md](design.md) |
| a town, village or castle: four stages and their gates | [towns.md](towns.md) |
| stage 1: the plan off the drawing's pixels | [plan_from_drawing.md](plan_from_drawing.md) |
| stages 2 to 4: houses, town, likeness | [town_build.md](town_build.md) |
| land, cliffs, water | [landscape.md](landscape.md) |
| houses, walls, signs | [buildings.md](buildings.md) |
| trees, plants, stones | [nature.md](nature.md) |
| a person, bust or statue | [figure.md](figure.md) |
| compare, correct, hand in | [judging.md](judging.md) |
| order, mend and measure the drawing itself | [drawings.md](drawings.md) |
| the tools | [scripts/README.md](scripts/README.md) |

Paths, engine and limits of your own project go into `<project>/.claude/sculpt-project.md`; the skill reads it if it is there.

## License
[MIT](LICENSE)
