# sculpt-from-reference

A skill for [Claude Code](https://claude.com/claude-code): build towns, houses, cliffs and landscapes as 3D models **after a reference picture**, and prove that they are like it.

![demo](docs/demo.jpg)

*Left: the "drawing" of the demo town. Right: the town built from what was measured in it. Both made by the scripts in this repository; no foreign art inside.*

## What it does
- **Every thing in words first.** `detail.py` refuses a design in which something the picture shows has not been described, and later one in which it is missing or of another shape.
- **Places off the pixels.** `place.py fit` solves the camera of the drawing and gives every house, wall and street in metres; `place.py gate` proves that yours stands where the drawing has it.
- **Colours without the light.** `place.py colour` takes sun and shadow out before it compares, so that only faults of the material count.
- **Builders** for houses with rooms, town walls, gates, quays, cliffs as one skin, ground, and a renderer of its own. Output is GLB: Godot, Unity, Unreal, Blender, three.js.

People, animals and monsters are not covered.

## Install
Python 3.9 or newer with `numpy` and `Pillow`. No engine, no Blender, no graphics card.

```
pip install numpy pillow
git clone https://github.com/SoloDevTH/sculpt-from-reference ~/.claude/skills/sculpt-from-reference
```
Check the installation (2 to 4 minutes): `python ~/.claude/skills/sculpt-from-reference/scripts/selftest.py`

For one project only, clone into `<project>/.claude/skills/`. Then ask Claude Code, for example: *"Build this village after sheet.png with the skill sculpt-from-reference."*

## Pages
| | |
|---|---|
| [SKILL.md](SKILL.md) | the method: design, round, what counts as a fault |
| [towns.md](towns.md) | a whole town in four stages with gates |
| [landscape.md](landscape.md) | land, cliffs, water |
| [buildings.md](buildings.md) | houses, walls, small ironwork |
| [nature.md](nature.md) | trees, plants, stones |
| `scripts/` | the tools; the head of each file says how to use it |

Paths, engine and limits of your own project go into `<project>/.claude/sculpt-project.md`; the skill reads it if it is there.

## License
[MIT](LICENSE)
