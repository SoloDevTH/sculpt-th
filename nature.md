# Nature: single trees, ground plants, stones, caves

A whole land, a cliff over 6 m, water: [landscape.md](landscape.md). This page makes PIECES. The recipes hold in any tool; where the project already has a builder for the kind, take that.

| Kind | Form that is right at once |
|---|---|
| Loose rock, ledge, bank up to 6 m (NEVER put together to a cliff) | 4-9 angular blocks in one body, the largest about 5 x the smallest, joints not in line, a lean; no courses, no upright pillars in a row |
| Single stone of the ground | 30-44 points on an egg -> convex hull -> merge faces under 13-14 deg -> flat faces, one tone by the face's direction; moss only where the normal looks up (z > .56) |
| Cave mouth, arch in a hillside | angular blocks 1:4.6 joined to one body, tunnel cut out, surface taken again as one mesh, about 13k triangles |
| Round tree | dark lumpy core .80-.90 of the radius, about 42 x r^2 sprig cards round it, half-size .36 r, folded .30 |
| Forest tree | egg of 14-20 clusters r 1.0-1.3 m, 2,300-3,000 cards of .34 m; 7-9k triangles near |
| Jungle tree | slim or with buttresses, 10-22 clusters of 18-20 cards |
| Pine | boughs as roof-folded strips of 4 segments, 20-22 tiers x 6, drooping, tip lifted |
| Grass, fern | every blade a bent strip of triangles, feet at uneven depth -.01 to -.09 m, outer blades lying |
| Fallen leaves | 6-point outline, .10 m, tilt under 15 deg, dry colours, many |
| Kelp, vines | 12 ribbons along curves, length 6-8 x breadth, one twist; vine leaves are single quads ON the rope |
| Maze or net patterns (brain coral, sea fan) | painted on a simple form, no geometry |

## Numbers
- Leaf normals: 55-65 % outward from the clump + 35-45 % from the crown's centre + a little up; grass and fern mostly up. Else crowns look like shredded paper. Tone = 5 hexes by height and by how far the normal looks up.
- No leaf picture darker than luminance .10. Vertex colour above 1 is cut off.
- Bark: 8-11 long tapering furrows, no spots. The trunk flares 1.5 x at the foot, roots .4 m under ground (giants 2-3 m).
- Triangles: tuft 75-80, stone 40-65, slim tree 1.3-2.5k, forest tree 7-9k, giant 12k; mid 1.0-1.7k from 35 m, far about 450 from 120 m. Far crowns: replace clumps by octahedra, do not thin them out.

## Look once at each of these, no more
1. One family member at eye height 1.7 m in a stand of 8-10, or a 10 x 10 m patch of the ground plant, beside the drawing of the LAND it stands in.
2. The same from below, against the light: black crowns show here only.
3. That one member in the final renderer. Greens turn bluer in its shade: that is light, do not sculpt against it.
Then the rest of the family: 3 shapes that differ in bones (lean, two trunks, storeys), not in scale.
