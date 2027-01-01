# Drawings: ordering, mending and measuring the reference

For whoever has an image model at hand (any). Without one: skip to "Reading". The drawing decides everything after it, so an hour here saves days later.

**An image model fills in what nobody said with what it has painted most often.** So an order names what must be seen, what must NOT be seen, and hands over a measured picture whenever one exists. Never take a sentence, colour or number for an order from an example in these pages: ask the person who wants the thing, or its own passed drawings.

## Five orders that help
| Need | Attach | Words |
|---|---|---|
| **Material apart from light** | the passed drawing | "Reproduce this picture exactly: same framing, every outline at its place. THE ONLY CHANGE: completely even light from everywhere, no sun, no cast shadow, no shaded side, no glow, no haze; every surface shows only its own material colour." |
| **Depth of walls, gates, relief** | the passed drawing | "Reproduce the outlines exactly, but as a depth map: flat greys only, nearest white, farthest black, every thing one even grey; parts that stand out a step lighter than the wall behind them." |
| **All views agree, right size, fits the land** | a plain grey picture of YOUR form (`place.ours.png`, the grey body from front, slant, side, back on one sheet) | "Paint over this. Every form stays at its place, in its size, inside its outline. Do not copy the grey." + what it is, materials, what must not appear |
| **A missing side** | one picture, passed view on the left, right half empty | "THE ONLY CHANGE: add a SECOND view of the SAME thing from ...; top and foot on the same two lines." |
| **One fault** | the drawing with the fault | "Reproduce the FIRST image exactly. THE ONLY CHANGE: ..." + the list of what stays |

- **Mend by edit, never paint anew.** One change an order. A new painting loses everything that had been passed.
- One picture an order, one subject a chat; ask for the largest size. The outline drifted: say so once; drifted again: use the picture only for what is still in place.
- Even-light and depth pictures are TOOLS: never show them as the look, never build the light from them.
- Two pictures contradict each other: the passed one goes first; decide once, in the card.

**Tried once (31 Dec 2026, one painter, two drawings of 484 x 408):** outlines stayed within 1 px and the picture came back twice as sharp, so ask for it first when a sheet is small. The depth picture was right for walls, pilasters, balconies, windows, arches; wrong for people and stair treads. Even light worked only half: haze, glow and lamp light went, shaded faces stayed dark. So read material colours still from lit faces, and take the light out by `S/place.py colour`.

## Measure what came back
- Same outlines? `python S/changed.py PASSED NEW` on both; or 8 things through `S/place.py gate` ("drawing" = the passed one, "ours" = the new one): mean under 1 %. Else its colours may be read, its places not.
- Even-light picture good: use it as "drawing" in `S/place.py colour`; then a flag is the material's fault, not the light's.
- Depth: order of the greys is reliable, metres are not. Read off which part stands before which, and how many steps there are.
- Form painted over a grey body: share of the outline in common (both / either) .85 and more, else the painter changed the build.

## Reading
Enlarge every single picture to about 1200 px, small things x6, BEFORE describing it ([design.md](design.md)).
