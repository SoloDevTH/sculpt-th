# Figures: a person, bust or statue after ONE drawing

For a grown person that is looked at: statue, bust, portrait, hero or villain in armour, robe or cape, tall or short. Still figures; no bones (see "Open"). `S` = this skill's `scripts`; the kit is `S/figure/`, it builds and renders inside Blender 5 (free; its own Python has all that is wanted).

Look at `S/figure/demo/` first: a made-up guard, 100 lines, all calls once. `python S/figure/figtest.py --keep FOLDER` builds it in 2 minutes. Take the calls, never the looks.
Measured: a man in full armour with long hair and torn cape off one view of 496 x 552 points: first sample after 30 minutes, two rounds of mending of 15 to 20. Somebody new with the page alone: breastplate, shoulders and cape of a short knight in 6 minutes.

## What decided it: trace, do not invent
| Traced off the drawing's points: right at the first look | Thought up: came back as a fault |
|---|---|
| plates, rims, wing ornament, light lines, belt, straps | breastplate laid over the muscles: two round breasts |
| camera, heights, breadths of the body | cape by formula: too narrow, wrong tears, stiff from the side |
| in round 2: the cape's torn edge, 28 locks, breadths of the face | 1,100 locks by rule: a straight curtain |

So before anything is built: **every outline the drawing shows is read as points**, also cloth, hair and face. A formula only fills what the drawing hides.

## Order
1. **Cut and enlarge** to about 1500 high: `python S/figure/fig.py cut sheet.png x0,y0,x1,y1 2 drawing.png` (the working drawing; all points below are its points). The sheet has more views: the front one is the working drawing, the side one gives the depths: read its rows with the same heights. `python S/figure/fig.py net drawing.png x0,y0,x1,y1 2 net.png` for chest, legs, arm, cape, face, one each; read from these.
2. **Camera** -> `figure.json` (form: `S/figure/demo/figure.json`, head of `S/figure/fields.py`):
   - `ppm` = points from chin to crown of the SKULL (hair is some 20 points higher) / .235 m, ONLY for 7-8 heads; else, or under a helmet: points from sole to top / the height in metres · `y0`, `z0` = row and height of the crown
   - `x0` = middle between the outer edges of both shoulders
   - `turn` = asin(points from x0 to the breast's middle line / (ppm x .13)); + when that line lies to the viewer's left
   - test: with 7-8 heads the crotch lies at .47-.49 of the height, the same turn fits belt buckle and breastbone. The head has a turn of its own.
3. **Body as a field**, both halves from |x|, joints read off the drawing: `rows([(z, half breadth, y in front, y behind), ..])` for trunk and skirts, round cones and ellipsoids joined by `smin` for the rest. `fig.py look b.jpg "ref|front|side" body --grey`, `fig.py over o.png body` (our outline on the drawing). Correct breadths here, not later.
4. **Two hands at once**, a contract of numbers between them: one agent head and hair (height of crown and chin, axis, turn, where the collar covers), the other body, armour, cloth. Each writes only its own parts. No seam was seen.
5. **Plates** (`S/figure/plates.py`): `Suit(field, chart).add(points, t=height, rim, orn, cut, glow)`; points of the better seen side, the other is its mirror. Ask of every traced edge: is it the plate's real EDGE, or only where its form turns away (silhouette)? A silhouette belongs into the field's breadth; the plate itself runs on behind it with ('m', u, v) points.
   **Shoulder:** `f, c = dome(centre, radii, axis)`, `Suit(f, c)`; edge points in front off the drawing, stop at u = 0, the back is its mirror: `suit.add(suit.both(points))`; 2-3 domes, each a little lower and smaller, make the lames. A standing rim is a flat disc joined to the dome by `smin` and painted from its own form: it lies outside the chart. What lies OVER the cape is not in its `under` list; give the cape a lower edge there instead. Armour that is flat in the drawing gets a body of flat faces (`flat([...])`), never the muscles under it.
6. **Hair** (`S/figure/locks.py`): every lock one can count, from under to over, as (x, y, depth, half breadth); then `comb()` only for the under layers and the back, `cap()` for the scalp. The hairline is a traced line too (peak, recesses); locks leave the brow UPWARDS, then fall.
7. **Face** (`S/figure/face.py`, a whole head with numbers of its own): `Face(crown, chin, turn, breadth=[(z, half breadth) ..], upper=, lower=, brow=, mouth=, hairline=)`. Outline breadths at 7-10 heights first, it corrects itself until they measure so; then lids, brows, mouth at the drawing's rows; then colours. Calm by default. A hard stare = the upper lid covers a third of the iris, dark iris, shade between lid and brow, inner ends of the brows low. Too much of that shade looks like make-up.
8. **Cloth:** scarf = 8-9 closed loops with hard creases (`smin` .0016), dark in the creases, no noise. Cape, coat tail, banner = `S/figure/hang.py`: cut along the traced edge, depth from you, lifted off everything under it.
9. **Ink:** `figshot.py` lays the drawing's black line round every part. Cheap, and nearer to a drawn reference than any change of light.

## Every look
`python S/figure/fig.py build PART PART ..` (your part scripts, side by side; hair after scarf and chest in a second call), then `fig.py look out/x.jpg "ref|side|qb"`; near: `--crop` for one piece. **Side and back from the first cloth on**: the stiff cape and a scarf that came through it were seen only there. List the largest differences, correct all at once.

**Before it is sent:** write your own list of weak points. Whatever on it can be cured by tracing is traced FIRST. Lists of four such points each, handed over with the sample, were cured in 15-20 minutes afterwards: the person should not have had to ask.
Say what is invented (back, everything below the cut), what is missing (bones), and keep the last version (`v1/`, `v2/`) before each round.

## Traps
| Seen | Cause | Mend |
|---|---|---|
| a plate grows over half the arm | one point lies beside the body, its ray misses | the build now names such points ("mm beside the body"): widen the body there, or give hidden corners as ('m', u, v) |
| point of a rhomb or V on the middle line becomes flat | 'c' points lie a little beyond the middle | apex as ('m', 0, v) and mirror points ('m', -u, v) |
| wedge open in a shoulder piece | front edge traced past the axis, then mirrored | stop at u = 0, mirror from there |
| scarf looks like fur, trousers like a zebra | noise and waves of one length everywhere | folds as forms of their own; creases only at crotch, elbow, knee, 2 mm |
| silver chrome-white or black | metal .9 under few lights | metal .35-.55, roughness .4; ornament lighter in COLOUR |
| red light looks salmon | emission over 1 in all channels | (.6, .016, .018), a pale core only in the middle |
| hair tips all black | the ink line is thicker than the tip | tips as a part of their own without ink (`Locks.save`) |
| dark slit at the hairline | the cap ends before the locks begin | pale scalp paint, locks start on the line, short fine hairs |
| cheek black | hard shade of the hair | move locks off the cheek; face glows .05 of its own colour |
| steps along a torn edge | points dropped, not moved | edge points are moved ONTO the line (`S/figure/hang.py`) |
| a picture fails while others build, tips vanish | a part file read while it is written, or kept open | `save()` writes beside and swaps; close what `np.load` opened |
| breadths along the body come out wrong | `trunk(cy, r)`: r is not the body's half breadth | take it from the rows |
| one build takes 90 s | every plate asked everywhere | box test per plate is in `Suit`; fineness .0015 is enough |

## Numbers
Fineness: body .0025, plates .0015-.0018, hands .0011, face .0008, eye .0005 m. Chin to crown .235, crown 1.85, shoulder joint 1.46, crotch .90 m. One build 15-60 s, one picture 5-15 s. 8 million triangles with ink; GLB thinned to .16: 1.4 million, 35 MB, colours in the points, no texture.

## Open
No bones, no bending. Too heavy for a game as it is: a light mesh with the detail baked into a picture was not tried. Hands, boots and bare bodies have no ready form: round cones joined by `smin`, 1.1 mm fine for hands. Only people of human build were made with it.
