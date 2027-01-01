# Buildings: single houses, halls, walls, bridges

The order of work: "The round" in SKILL.md; a building with many things: [design.md](design.md) first; comparing: [judging.md](judging.md). Axes when building: x right, y back, front to -y, z up, metres. In another tool only "Numbers" and "What makes it live" matter.

## With the package's builder
A work folder holds `set.json` {"prefix": "x"}, `homes.py` (your kinds), `pieces.json` (drawing's crop and cameras; head of `S/go.py`). `S/demo/homes.py` shows the calls. **Take its form, not its content**: sizes, tones, openings and extras come from YOUR card.

`homekit.main({"kind": dict(...)})`, one entry a kind:

| Key | Is |
|---|---|
| `W, D, hs` | breadth, depth, heights of the storeys (at least 3.0 below, 2.7 above for rooms one walks in) |
| `walls`, `gable` | one letter a storey: s stone, t timber and plaster, p plaster alone; `gable` the same letter for the gables (else as the top storey) |
| `ridge, rh, roof` | way of the ridge x or y, height of the roof, one of your roof tones or "thatch" |
| `ops` | per storey [front, right, back, left], each a list of `Dr(u)` doors and `Wn(u, sill, w, h, shutter)` windows, u from the left as seen from outside |
| `jut, stack, dorm` | upper storey standing out, chimneys, dormers |
| `rooms` | furniture by use, a tuple a storey: `("kitchen",)`, `("bed",)`; hall shop store smithy inn library guard |
| `side` | True for a house under 5.4 m broad: the stair runs along the left wall |
| `seed` | a number of its own, so that no two kinds have the same stones |
| `more` | your function for everything that makes it THIS house: stairs outside, sheds, awnings, signs, benches |

`palette(...)` takes the drawing's own hexes for stone, mortar, plaster, trim, roofs. Town walls, towers, gates, quays: `townwalls.py`; yards, trees, stalls: `yardpieces.py`; round huts, mud walls: `roundhouse.py`; thatch, wattle, slate, timber: `thatchparts.py`, `tiledparts.py`. Search with `python S/api.py WORD` before writing anything.
Something the functions do not give (a hall, a church, a gate, a shape of its own): `S/demo/shapes.py` shows it on three pieces, with the rule which way round a face is wound. One new function a thing, from the card's profile points. An exact colour on any own face: `cell, tint = light.flat("#c2a878")`. **Ornament** (sign, capital, finial, weather vane): draw its outline as points off the enlarged drawing, 12-30 a figure, give it thickness and a raised rim; never three triangles from memory.

## Numbers
- **Colours are not guessed.** Hex from the lit side of the drawing; an even-light picture of it ([drawings.md](drawings.md)) only where its shaded sides really came out light; a tint above 1 is cut off: take a lighter texture.
- Courses: 10-14 to a door. Joints a third as strong as one would think, or the wall reads as noise from 200 m. From piece to piece within 5 %.
- Walls .30 m; door about 1.4 x 2.4; foot 2 m under the floor on uneven ground.
- To be walked: step at most .27, flight at least 1.25 broad, at least 2.0 head room, 1.4 m free at the stair's foot and before doors, rails 1.15 high to the wall's end; a flight inside wants a house 5.6 m broad, else a stair along the side wall.
- Triangles near 11-14k, far .5-1.5k as its own simple form, hull at most 700.

## What makes it live
Roof laid piece by piece with sag, beam ends, sills, shutters at different angles, runs under sills, mended plaster (few), a creeper, ladder, wood pile, pots, bench, each only where the drawing's world has it. Rooms by their use with their own rug, cover, picture. About one in four worn.

## Look for, one by one
Eaves: how far out, what holds them. Openings: arched or straight, how deep in the wall, frame, bars or panes or leaves. Corner stones. What stands on ridge and gable. Chimney: where, how high, what on top. Foot: step, plinth, grass. Which storeys stand out and on what. Side and back: at least 2-3 things each.
