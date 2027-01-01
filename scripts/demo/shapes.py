"""Pieces that are NO house: a hall with a bowed ridge, a gate with two towers, a horse in three poses, a man.   python shapes.py KIND | all        Copy this file into the work folder and change it; in pieces.json: {"gate2": {"script": "shapes.py"}}
A PIECE = a function (form, name).  form: "in" (one walks in; also writes the hull and the json), "near" (what the town shows), "far" (light, seen from far).  Things nobody enters: near is enough.
  b = B(name, 6, form)       b.k = the kit that draws, b.H = the hull that stops a walker (boxes are enough), b.far = True in the light form
  b.save(w, d, h, {..})      ALWAYS last: breadth, depth, height in metres -> OUT/name.glb.  Form "in" also writes OUT/name_hull.glb and OUT/name.json, which check.py reads: {"role": "gate" | "wall" | "tower"} belongs to the ring;  "in": False = no house
  b.tell("doors", x, y, sill, n="", w=1.2, h=2.0, out=[0, -1], sill=.1)      a door: middle of its sill, breadth, height, the way OUT of the house (here to the front); check.py walks to it
AXES       x right, y BACK, z up, metres; the front looks to -y, z 0 = the ground.  Middle of the piece = 0, 0
WINDING    corners COUNTERCLOCKWISE as seen from OUTSIDE.  The other way round the face is invisible from outside (leak.py finds it).  One face has one side: a board that is seen from both sides is a box
COLOURS    flat("#8a6a44") = (cell, tint) for walls, flat("#..", 1) for what looks up: written with a star, *flat(..), it stands for the last two arguments below.  Hexes = what the eyedropper gives in the drawing's light
DRAWING    k.quad(a, b, c, d, cell, tint)      k.box(middle, (x, y, z), cell, tint)      k.tube(a, b, r0, r1, n, cell, tint)      k.extrude(o, U, V, W, [(u, v) ..], depth, cell, tint): an outline in the plane U V, `depth` thick along W
           k.raw([points], cell, [(u, v) ..], tint)      loft(k, sections, n) round bodies, sheet(k, P, nu, nv, thick, top, under, rim) bent slabs (lib/loft.py)      with b.at(x, y, z, turn): all in it stands there
Materials of the picture (PLANK, BEAM, THATCH, SLATE, ASH ..) stand in place of flat's cell: k.box(m, size, PLANK, (1, .9, .8)).   Everything else: python api.py WORD."""
import sys, os, math
sys.path.insert(0, os.environ.get("SCULPT_LIB") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from homekit import main
from build import B
from light import flat
from loft import loft, sheet
WOOD, POST, DARK, STRAW, STRAW_D = "#98744a", "#6c4e30", "#33261a", "#c29a4c", "#8f7038"
def boards(k, a, b, z0, top, n, col=WOOD, th=.07):
    """upright boards from a to b (plan points), top(t) = their height at t 0..1; boxes, so they are seen from both sides"""
    L = math.dist(a, b); turn = math.atan2(b[1] - a[1], b[0] - a[0]); from_ = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    from mathutils import Matrix
    for i in range(n): t = (i + .5) / n; h = top(t); f = (1, .93, 1.04, .97)[i % 4]; c, s = flat(col); x, y = from_(t); h > z0 + .05 and k.box((x, y, (z0 + h) / 2), (L / n - .015, th, h - z0), c, tuple(v * f for v in s), rot=Matrix.Rotation(turn, 3, "Z"))
def hall(form, name, L=16.0, D=8.4, eave=2.1, ridge=6.2, bow=.9):
    """a long hall: thatch bowed to both sides, the ridge higher towards the ends, the right gable open"""
    b = B(name, 6, form); k = b.k; far = b.far; top = lambda x: ridge + bow * (2 * x / L) ** 2; X = L / 2 + .7          # the roof reaches .7 m over the gables
    def half(s):          # one side of the roof: u along the ridge, v from the eaves up, a bend like a ship's side
        def P(u, v): x = (-X + 2 * X * u) * -s; return (x, s * (D / 2 + .55) * (1 - v) ** .66, eave - .25 + (top(x) - eave + .25) * v)          # seen from above u must run to the right of v: so it turns with the side
        return P
    for s in (-1, 1): sheet(k, half(s), 6 if far else 16, 4 if far else 8, .32, STRAW, STRAW_D, STRAW_D)
    n = 4 if far else 11          # the bound ridge: short sticks laid over it, crossed
    for i in range(n): x = -X + .3 + (2 * X - .6) * i / (n - 1); [k.tube((x - .25 * s, s * .75, top(x) - .75), (x + .1 * s, -s * .3, top(x) + .28), .07, .05, 5, *flat(POST)) for s in (-1, 1)]
    for s in (-1, 1): k.box((0, s * D / 2, eave / 2), (L, .2, eave), *flat(WOOD)); [k.tube((x, s * (D / 2 + .75), 0), (x, s * (D / 2 + .1), eave - .1), .12, .1, 6, *flat(POST)) for x in ([] if far else [-L / 2 + 1.0 + i * 2 for i in range(8)])]          # low walls and their slanting props
    g = lambda t: eave - .3 + (top(L / 2) - eave) * (1 - abs(2 * t - 1) ** 1.25)          # gable under the roof's line
    boards(k, (-L / 2, D / 2), (-L / 2, -D / 2), 0, g, 8 if far else 26)          # left gable shut
    open_ = lambda t: g(t) if abs(2 * t - 1) > .42 else 0          # right gable: boards beside the way in, a round beam over it
    boards(k, (L / 2, -D / 2), (L / 2, D / 2), 0, open_, 8 if far else 26); A = [(L / 2, D * .21 * math.cos(a), 3.0 + 1.1 * math.sin(a)) for a in [math.pi * i / 8 for i in range(9)]]; [k.tube(p, q, .13, .13, 6, *flat(POST)) for p, q in zip([(L / 2, D * .21, 0)] + A, A + [(L / 2, -D * .21, 0)])]
    boards(k, (L / 2, D * .21), (L / 2, -D * .21), 4.15, g, 3 if far else 9)          # over the arch
    k.quad((-L / 2, -D / 2, .1), (L / 2, -D / 2, .1), (L / 2, D / 2, .1), (-L / 2, D / 2, .1), *flat("#7a6040", 1))          # the floor inside
    for s in (-1, 1): b.H.box(-L / 2, s * D / 2 - .15, -.3, L / 2, s * D / 2 + .15, eave); b.H.box(L / 2 - .15, min(s * D * .21, s * D / 2), -.3, L / 2 + .15, max(s * D * .21, s * D / 2), 5)
    b.H.box(-L / 2 - .15, -D / 2, -.3, -L / 2 + .15, D / 2, 5); b.H.quad((-L / 2, -D / 2, .1), (L / 2, -D / 2, .1), (L / 2, D / 2, .1), (-L / 2, D / 2, .1))          # what stops a walker, and the floor he stands on
    b.tell("doors", L / 2 + .1, 0, .1, n="", w=3.4, h=4.0, out=[1, 0], sill=.1); b.save(L, D, top(L / 2))
def gate(form, name, way=3.6, H=4.2):
    """two towers of logs, a way of `way` metres between, a deck over it, a roof on posts on each tower"""
    b = B(name, 6, form); k = b.k; far = b.far; w = 3.2; X = way / 2 + w / 2; n = 4 if far else 12; log = "#8b6842"
    for s in (-1, 1):
        with b.at(s * X, 0):
            for i in range(n): z = H * (i + .5) / n; r = H / n / 2 * 1.06; [k.tube((-w / 2 - .25, y, z), (w / 2 + .25, y, z), r, r, 7, *flat(log)) for y in (-w / 2, w / 2)]; [k.tube((x, -w / 2 - .25, z + r * .5), (x, w / 2 + .25, z + r * .5), r, r, 7, *flat(log)) for x in (-w / 2, w / 2)]          # logs laid crosswise, their ends stand out
            k.box((0, 0, H), (w + .5, w + .5, .16), *flat("#a98a5c", 1)); b.H.box(-w / 2, -w / 2, -.3, w / 2, w / 2, H + .08)
            for x in (-w / 2, w / 2): [k.tube((x, y, H), (x, y, H + 2.6), .13, .13, 6, *flat(POST)) for y in (-w / 2, w / 2)]; boards(k, (x, w / 2), (x, -w / 2), H, lambda t: H + 1.0, 4 if far else 10)
            boards(k, (-w / 2, -w / 2), (w / 2, -w / 2), H, lambda t: H + 1.0, 4 if far else 10)
            for t in (-1, 1): sheet(k, lambda u, v, t=t: ((-1 + 2 * u) * -t * (w / 2 + .5), t * (w / 2 + .6) * (1 - v), H + 2.5 + 1.2 * v), 2 if far else 7, 1, .12, "#a48460", POST)          # the two slopes
    for y in (-w / 2 + .2, w / 2 - .2): k.box((0, y, H - .25), (way + .4, .3, .3), *flat(POST)); [k.tube((-way / 2, y, H + z), (way / 2, y, H + z), .07, .07, 5, *flat(POST)) for z in (.55, 1.0)]
    [k.box((-way / 2 + (i + .5) * way / 9, 0, H), (way / 9 - .03, w - .2, .1), *flat("#a98a5c", 1)) for i in range(9)]; b.H.box(-way / 2, -w / 2, H - .4, way / 2, w / 2, H + .05)          # the deck; the way under it stays free
    b.save(way + 2 * w, w, H + 3.7, {"role": "gate", "in": False})
def at(f, z, x=0.0): return (x, -f, z)          # animals look to the front, -y: f = metres forward
def horse(k, pose="stand", coat="#7a4a2a", mane="#2e2018", legs=None):
    """a horse of 1.5 m at the withers, some 600 triangles; pose stand | graze | walk"""
    low = legs or mane; step = {"walk": ((.22, .12), (-.20, 0), (-.24, 0), (.20, .10))}.get(pose, ((.03, 0), (-.05, 0), (-.05, 0), (.06, 0)))          # each foot: how far forward, how high
    loft(k, [(at(-.84, 1.16), .10, .15, coat), (at(-.72, 1.18), .23, .29), (at(-.45, 1.18), .29, .35), (at(-.10, 1.12), .29, .34), (at(.24, 1.10), .28, .35), (at(.50, 1.15), .25, .36), (at(.68, 1.18), .18, .28), (at(.78, 1.18), .09, .16)], 10)
    if pose == "graze": N, E = [(.50, 1.24, .15, .29), (.80, 1.05, .11, .22), (1.05, .78, .085, .165), (1.17, .60, .075, .14)], [(1.13, .60, .075, .12), (1.20, .46, .095, .135), (1.27, .28, .075, .10), (1.31, .12, .055, .075), (1.32, .05, .045, .055)]
    else: N, E = [(.48, 1.26, .15, .30), (.68, 1.50, .11, .22), (.86, 1.72, .085, .165), (.95, 1.86, .075, .13)], [(.88, 1.88, .07, .10), (1.00, 1.83, .095, .135), (1.17, 1.68, .075, .105), (1.31, 1.55, .055, .08), (1.37, 1.49, .045, .055)]
    loft(k, [(at(f, z), a, h, coat) for f, z, a, h in N], 8); loft(k, [(at(f, z), a, h, coat if i < 3 else low) for i, (f, z, a, h) in enumerate(E)], 8)
    d = (-.10, .05) if pose == "graze" else (-.10, .12); loft(k, [(at(f + d[0] * q, z + d[1] * q), .03, .10 if i % 3 else .06, mane) for i, (f, z, q) in enumerate([(N[0][0] - .1, N[0][1] + .12, 1), (N[1][0], N[1][1], 1.25), (N[2][0], N[2][1], 1.1), (N[3][0] + .02, N[3][1] + .02, .9)])], 4)          # the mane stands on the crest of the neck
    for s in (-1, 1): e = (E[1][0] - .10, E[1][1] + .10); loft(k, [(at(e[0], e[1], s * .06), .03, .035, coat), (at(e[0] - .02, e[1] + (.08 if pose == "graze" else .15), s * .075), .008, .01)], 4)
    loft(k, [(at(-.80, 1.32), .035, .04, mane), (at(-.93, 1.18), .06, .06), (at(-1.0, .85), .075, .07), (at(-.98, .5), .02, .02)], 5)          # tail
    for (s, fore), (go, up) in zip(((-1, 1), (1, 1), (-1, 0), (1, 0)), step):
        J = [(.50, 1.06, .10, .17), (.49 + go * .3, .80, .075, .10), (.50 + go * .75 + up, .47 + up * .5, .055, .062), (.49 + go * .9, .22 + up, .036, .042), (.50 + go, .09 + up, .045, .05), (.53 + go, up, .055, .07)] if fore else [(-.52, 1.06, .13, .24), (-.50 + go * .3, .80, .10, .15), (-.70 + go * .7, .50 + up * .5, .052, .072), (-.67 + go * .9, .25 + up, .038, .045), (-.65 + go, .09 + up, .045, .05), (-.61 + go, up, .055, .07)]
        loft(k, [(at(f, z, s * (.15 if i else .13)), a, h, coat if i < 2 else low) for i, (f, z, a, h) in enumerate(J)], 6)
def man(k, coat="#7a3b30", legs="#4a3626", skin="#c99a78", hair="#5a3c22", stride=0.0):
    """a man of 1.75 m in a belted coat, some 400 triangles"""
    for s in (-1, 1): loft(k, [(at(0, .86, s * .09), .09, .10, legs), (at(s * stride * .4, .48, s * .10), .07, .075), (at(s * stride, .10, s * .10), .055, .06), (at(s * stride + .05, .02, s * .10), .06, .13)], 6)
    loft(k, [(at(0, .62), .23, .17, coat), (at(0, .92), .19, .14), (at(0, 1.02), .175, .13), (at(0, 1.28), .22, .15), (at(0, 1.44), .17, .11), (at(0, 1.50), .07, .07, skin)], 8)
    for s in (-1, 1): loft(k, [(at(0, 1.42, s * .20), .07, .08, coat), (at(-.03 - s * stride * .3, 1.14, s * .29), .055, .06), (at(.08 - s * stride * .6, .90, s * .30), .045, .05, skin), (at(.10 - s * stride * .6, .82, s * .30), .04, .05)], 6)
    loft(k, [(at(.01, 1.52), .055, .06, skin), (at(.02, 1.60), .08, .095), (at(.01, 1.68), .085, .10, hair), (at(0, 1.75), .06, .07)], 7)
def living(draw, w, d, h, **kw):
    """a living thing: the near form only, no hull, so nobody is stopped by it"""
    def f(form, name):
        if form == "near": b = B(name, 6, form); draw(b.k, **kw); b.save(w, d, h)
    return f
KINDS = {"longhall": hall, "gate2": gate, "man": living(man, .7, .5, 1.8), "man_walk": living(man, .7, .8, 1.8, coat="#4c5a66", stride=.22),
         "horse_stand": living(horse, .6, 2.3, 2.0), "horse_graze": living(horse, .6, 2.3, 1.6, pose="graze", coat="#5c3c28"), "horse_walk": living(horse, .6, 2.3, 2.0, pose="walk", coat="#d9d4c8", mane="#a9a294", legs="#8f897c")}
if __name__ == "__main__": main(KINDS)
