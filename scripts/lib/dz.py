"""Houses as a whole: rooms furnished by their use (furn), shell of walls with openings, stairs (core), tiled(..) and flat-roofed houses, oriels, pergolas, awnings, bay goods.  homekit.py is the easy way to them."""
from extras import *
from extras import _dress
import random
GR = 6; F0 = 0.18; WH = (1, 1, 1)
import light
COL = dict(red="b5614c", rose="d99a80", ochre="d9ab68", yellow="e3c67a", white="efe6d2", cream="e6d3a8", brick="9c5a46", blue="dfe0d0")          # as the drawing shows them
TINT = {n: light.tint(h) for n, h in COL.items()}
BLUE_SH, GREEN_SH, RED_SH, WOOD_SH = (.42, .72, 1.05), (.50, .85, .55), (1.0, .45, .35), (.9, .82, .75)
def furn(b, kind, x0, x1, y0, y1, z, side=1, seed=1):
    """the things of one room; side = the side wall (1 right, -1 left) that the hearth or the beds stand at"""
    do = b.do; w, d = x1 - x0, y1 - y0; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; R = random.Random(seed); xs = x1 if side > 0 else x0; col = R.choice(("dred", "teal", "gold", "linen", "navy"))
    if kind == "kitchen":
        yh = ym + min(.6, d * .1)
        with b.at(xs + side * .4, yh, 0, -90 * side): do(ins.hearth, 0, 0, z); b.light("light_hearth", 0, -.7, z + .6)
        do(ins.table, xm - side * .5, y0 + .85 if d > 3.2 else ym, z, min(1.7, w - 1.8), .8); [do(ins.loaf, V((xm - side * .5 - .4 + i * .4, (y0 + .85 if d > 3.2 else ym), z + .87)), i) for i in range(3)]
        do(ins.barrel, xs - side * .45, y0 + .45, z, .3, .85); b.keep.append((min(xs, xs - side), max(xs, xs - side), yh - 1, yh + 1, None))
        if d > 4: do(jar, xs - side * .4, y1 - .45, z, .24)
    elif kind == "hall":
        if w > 3.6 and d > 3.4: do(ins.rug, xm - 1.3, ym - 1.0, xm + 1.3, ym + 1.0, z, col, "gold"); do(furnish.long_table, xm, ym, z, min(2.4, w - 1.8), "x", seed) if d > 3.9 else do(ins.table, xm, ym, z, 1.4, .8)
        else: do(ins.table, xm, y0 + .7, z, 1.3, .7)
        do(ins.chest, xs - side * .65, y0 + .4, z, .9)
    elif kind == "shop":
        yc = ym + .3; do(ins.table, xm + side * .5, yc, z, min(2.0, w - 1.9), .7)
        for i in range(4): do(ins.jug, xm + side * .5 - .6 + i * .36, yc, z + .8, ("terra", "teal", "cream", "gold")[(i + seed) % 4])
        for i in range(3): do(ins.sack, xs - side * .4, y0 + .45 + i * .55, z, .26)
        do(ins.barrel, xs - side * .45, y1 - .5, z, .3, .9)
        with b.at(x0 if side > 0 else x1, ym, 0, 90 * side): do(ins.shelves, -1.1, 1.1, 0, z, (ins.cloth_bolts, ins.pots)[seed % 2])
        o = xs - side * w; b.keep.append((min(o, o + side * .6), max(o, o + side * .6), ym - 1.3, ym + 1.3, None))
        if d > 4.4: do(ins.rug, xm + side * .5 - 1.1, y0 + 1.0, xm + side * .5 + 1.1, yc - .7, z, col, "gold")
    elif kind == "bed":
        n = 2 if d > 4.6 else 1
        for i in range(n): do(ins.bed, xs - side * 1.15, y0 + .75 + i * 2.1, z, (col, "sack")[i % 2], "x", side)
        do(ins.chest, xs - side * .6, y1 - .45, z, .8)
        if w > 3.4 and d > 3: do(ins.rug, xm - side * .8 - .8, ym - .7, xm - side * .8 + .8, ym + .7, z, col, "gold")
    elif kind == "store":
        for i in range(3): do(ins.barrel, xs - side * .45, y0 + .5 + i * .72, z, .3, .9)
        for i in range(2): do(ins.sack, xs - side * 1.2, y0 + .45 + i * .6, z, .28)
        do(jar, xs - side * .45, y1 - .45, z, .27)
    b.n_ = getattr(b, "n_", 0) + 1; b.light("light_lamp_%d" % b.n_, xm, ym, z + 2.2)
def roomy(b, kind, x0, x1, y0, y1, z, seed=1):
    """the large rooms of the public houses"""
    do, k = b.do, b.k; w, d = x1 - x0, y1 - y0; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; R = random.Random(seed); col = ("dred", "teal", "navy")[seed % 3]; b.n_ = getattr(b, "n_", 0) + 1; b.light("light_lamp_%d" % b.n_, xm, ym, z + 2.4)
    if kind in ("dorm", "barracks"):
        n = int((w - .6) / 2.0)
        for i in range(n): do(ins.bed, x0 + 1.2 + i * 2.0, y0 + 1.25, z, (col, "sack")[i % 2], "y", -1); (i % 2) and do(ins.chest, x0 + 1.2 + i * 2.0, y0 + 2.8, z, .8)
        (d > 7) and do(furnish.long_table, xm, y1 - 3.0, z, min(4.0, w - 2), "x", seed)
    elif kind == "store":
        for i in range(int((w - 1) / .85)): do(ins.barrel, x0 + .6 + i * .85, y0 + .5, z, .34, .95)
        for j in range(min(2, max(1, int((d - 3.2) / 1.7)))):
            for i in range(int((w - 2.6) / .72)): do(ins.sack, x0 + 1.4 + i * .72, y0 + 2.2 + j * 1.7, z + 0.0, .32); (i % 3) and do(ins.sack, x0 + 1.75 + i * .72, y0 + 2.25 + j * 1.7, z + .34, .29)
    elif kind in ("guard", "armoury"):
        do(furnish.rack, xm - 1.2, y0 + .5, z, min(4.0, w - 3), "dred"); do(ins.table, xm, ym, z, 1.9, .9); [do(ins.barrel, x1 - .5, y0 + .5 + i * .75, z, .3, .9) for i in range(3)]; (kind == "armoury" and w > 7) and do(furnish.rack, xm + 1.0, y1 - 1.4, z, 3.0, "navy")
    elif kind in ("library", "office", "school"):
        for sx, x in ((1, x0), (-1, x1)):
            with b.at(x, ym, 0, 90 * sx): do(ins.shelves, -min(2.4, d / 2 - .5), min(2.4, d / 2 - .5), 0, z, (ins.pots, ins.cloth_bolts)[(sx + seed) % 2]); b.keep.append((min(x, x + sx * .6) - .1, max(x, x + sx * .6) + .1, y0, y1, None))
        do(ins.rug, xm - 1.7, ym - 1.4, xm + 1.7, ym + 1.4, z, col, "gold"); do(furnish.long_table, xm, ym, z, min(3.6, w - 3), "x", seed)
    elif kind == "smithy":
        with b.at(x0 - .4, ym, 0, 90): do(ins.hearth, 0, 0, z); b.light("light_hearth_s", 0, -.7, z + .6)
        do(lambda k, H: (k.box((xm, ym, z + .3), (.5, .5, .6), BEAM, skip="z"), k.box((xm, ym, z + .72), (.95, .34, .26), IRON, (1.3,) * 3, skip=""), H.box(xm - .5, ym - .25, z, xm + .5, ym + .25, z + .85))); do(furnish.rack, xm + .8, y0 + .5, z, 2.6, "dred"); do(ins.barrel, x1 - .5, y1 - .6, z, .32, .9)
    elif kind == "inn":
        for i in range(max(1, int(w / 4.2))): do(furnish.long_table, x0 + 2.2 + i * 4.2, ym - .2, z, 2.4, "x", seed + i)
        [do(ins.barrel, x0 + .5 + i * .75, y1 - .5, z, .32, .95) for i in range(3)]
    else: furn(b, kind if kind in ("kitchen", "hall", "shop", "bed", "store") else "hall", x0, x1, y0, y1, z, 1, seed)
def oriel(b, F, u, z, w=1.9, h=2.0, out=.85, wood=(.95, .78, .62)):
    """a closed wooden balcony with lattice, on struts, under a small roof of boards"""
    k = b.k
    if k.far: F.box(u, z + h / 2, 0, w, h, out, PLANK, wood, "Y"); return
    F.box(u, z - .06, 0, w + .16, .14, out + .06, BEAM, wood, "Y"); F.box(u, z + .42, 0, w, .82, out, PLANK, wood, "Y"); F.box(u, z + h - .1, 0, w + .1, .18, out + .04, BEAM, wood, "Y"); F.box(u, z + .84, 0, w + .1, .1, out + .04, BEAM, wood, "Y")
    k.sw(F.q(u - w / 2 + .05, z + .85, u + w / 2 - .05, z + h - .1, out - .1), "void")
    for e in (-1, 1):
        q = [F.P(u + e * (w / 2 - .06), z + .85, 0), F.P(u + e * (w / 2 - .06), z + .85, out), F.P(u + e * (w / 2 - .06), z + h - .1, out), F.P(u + e * (w / 2 - .06), z + h - .1, 0)]; k.sw(q if e > 0 else q[::-1], "void"); F.box(u + e * (w / 2 - .06), z + h / 2, out - .14, .13, h, .14, BEAM, wood, "")
        k.beam(F.P(u + e * (w / 2 - .2), z - .75, .04), F.P(u + e * (w / 2 - .2), z - .1, out - .15), .11, .11, tuple(F.U), BEAM, wood)
    n = max(4, round(w / .2))
    for i in range(1, n): F.box(u - w / 2 + w * i / n, z + h / 2 + .38, out - .07, .045, h - 1.0, .05, BEAM, wood, "Y")
    for zz in (1.15, 1.45): F.box(u, z + zz, out - .06, w - .1, .05, .05, BEAM, wood, "Y")
    a, c = F.P(u - w / 2 - .18, z + h + .02, out + .24), F.P(u + w / 2 + .18, z + h + .02, out + .24); up = F.N * -(out + .22) + Z * .34
    slope(k, a, c, a + up, c + up, RED, "pan", tw=.27, ch=.36, rows=4, per=8, seed=int(u * 10) + 3, under=None, edge=True)
def pergola(b, x0, x1, y0, y1, z, h=2.3):
    k = b.k
    for x in (x0, x1):
        for y in (y0, y1): k.box((x, y, z + h / 2), (.13, .13, h), BEAM, skip="z"); b.H.box(x - .1, y - .1, z, x + .1, y + .1, z + h)
        k.box((x, (y0 + y1) / 2, z + h), (.12, y1 - y0 + .7, .14), BEAM, skip="")
    n = max(3, round((y1 - y0) / .5))
    for i in range(n + 1): k.box(((x0 + x1) / 2, y0 + (y1 - y0) * i / n, z + h + .12), (x1 - x0 + .8, .08, .1), BEAM, skip="")
    if k.far: k.quad((x0, y0, z + h + .2), (x1, y0, z + h + .2), (x1, y1, z + h + .2), (x0, y1, z + h + .2), LEAF, (1, 1, .9)); return
    for i in range(int((x1 - x0) * (y1 - y0) * 5.5)):
        x, y = k.rnd(x0 - .25, x1 + .25), k.rnd(y0 - .25, y1 + .25)
        if math.sin(x * 2.3) + math.sin(y * 1.9 + 1) > -.6: leaf2(k, (x, y, z + h + k.rnd(.12, .3)), (0, 0, 1), k.rnd(.2, .34), BLUE if k.R.random() < .22 else LEAF)
    for x, y in ((x0, y0), (x1, y1)):
        for i in range(9): leaf2(k, (x + k.rnd(-.16, .16), y + k.rnd(-.16, .16), z + .3 + i * .24), (k.rnd(-1, 1), k.rnd(-1, 1), .2), k.rnd(.12, .2), LEAF)
def plant(k, x, y, z, s=1.0, col="terra"):
    if k.far: return
    lathe(k, x, y, z, [(.02 * s, .01), (.15 * s, 0), (.2 * s, .3 * s), (.24 * s, .32 * s), (.24 * s, .37 * s), (.19 * s, .37 * s), (.0, .33 * s)], 10, sw=col)
    for i in range(5): leaf2(k, (x + k.rnd(-.1, .1) * s, y + k.rnd(-.1, .1) * s, z + (.45 + i * .1) * s), (k.rnd(-1, 1), k.rnd(-1, 1), 1), k.rnd(.2, .3) * s, LEAF)
def washing(k, a, c, seed=1):
    """a line with washing"""
    if k.far: return
    a, c = V(a), V(c); R = random.Random(seed); n = 10; P = [a.lerp(c, i / n) - Z * (.22 * math.sin(math.pi * i / n)) for i in range(n + 1)]; [k.tube(p, q, .012, .012, 3, SWATCH, sw="sack", cap=False) for p, q in zip(P, P[1:])]; L = (c - a).length; u = .3; d = (c - a) / L
    while u < L - .5:
        w, h = R.uniform(.35, .75), R.uniform(.5, .95); p, q = [a + d * t - Z * (.22 * math.sin(math.pi * t / L)) for t in (u, min(u + w, L - .1))]; cc = R.choice(("linen", "white", "teal", "red", "cream", "amber")); n_ = d.cross(Z) * .06
        for f in (1, -1): Q = [p - Z * h + n_ * (1 + .1 * f), q - Z * h * .97 + n_ * (1 + .1 * f), q, p]; k.sw(Q if f > 0 else Q[::-1], cc, (.95,) * 3)
        u += w + R.uniform(.08, .3)
def potstack(b, x, y, z, h=1.2):
    """a slim chimney of plaster with two clay pots"""
    k = b.k; k.box((x, y, z + h / 2), (.6, .5, h), PLASTER, b.tone, skip="z"); k.box((x, y, z + h + .05), (.74, .64, .12), BRICK, (1, .95, .9), skip=""); b.H.box(x - .3, y - .25, z, x + .3, y + .25, z + h)
    if not k.far: [lathe(k, x + e, y, z + h + .1, [(.1, 0), (.09, .3), (.12, .34), (.12, .38), (.07, .38), (.07, .2)], 9, sw="terra") for e in (-.14, .14)]
    b.tell("smoke", x, y, z + h + .6)
def parapet(b, segs, z, h, t=.24):
    """low walls round a roof; segs: (x0, y0, x1, y1) rectangles"""
    k = b.k
    for x0, y0, x1, y1 in segs:
        block(k, x0, y0, z - .02, x1, y1, z + h, PLASTER, b.tone, skip="z"); block(k, x0 - .05, y0 - .05, z + h, x1 + .05, y1 + .05, z + h + .09, FLOORTILE, (1.0, .95, .9), skip="" if not k.far else "z"); b.H.box(x0, y0, z - .3, x1, y1, z + 1.2)
def shell(b, W, D, zs, ops, tint, cell=PLASTER, base=True, low=-.6):
    """the four outer walls for every storey; ops[storey][side] with side 0 front 1 right 2 back 3 left"""
    x, y = W / 2, D / 2; C = [((-x, -y), (x, -y)), ((x, -y), (x, y)), ((x, y), (-x, y)), ((-x, y), (-x, -y))]; out = []
    j = b.jut
    for i, (z0, z1) in enumerate(zip(zs, zs[1:])):
        if i == 0 and j: C0 = [((-x, -y + j), (x, -y + j)), ((x, -y + j), (x, y)), C[2], ((-x, y), (-x, -y + j))]; ops[0][1] = [(o[0], o[1] - j, *o[2:]) for o in ops[0][1] if o[1] - j > .8]
        for s, (p, q) in enumerate(C if i or not j else C0): F = b.wall(p, q, z0, z1, cell if isinstance(cell, int) else cell[i], ops[i][s], low=low if i == 0 else None, zin=F0 if i == 0 else z0, tint=tint if isinstance(tint, tuple) else tint[i]); F.side, F.storey = s, i; out.append(F)
    if base and not b.k.far:      # a foot of stones, an edge between the storeys
        for F in out[:4]:
            hs = [(h[0], h[2]) for h in F.holes if h[1] < .5]; u = 0
            for a, c in sorted(hs) + [(F.L, F.L)]:
                if a - u > .1: F.box((u + a) / 2, .06, 0, a - u, 1.0, .06, ASH, (.95, .9, .84), "Y")
                u = c
    bd = BANDS.get(b.colname); h_ = sum(map(ord, b.kind.replace("_worn", ""))) % 3
    b.band = bd if bd and base and h_ < 2 and cell == PLASTER else None
    if b.band:
        for F in out[:4]: F.panel(.54, 1.32 if h_ == 0 else 1.02, PLASTER, tint=bd, holes=F.holes, o=.012); F.paneled = (0, zs[1], PLASTER)
        if h_ == 0:
            for F in out[-4:]: F.panel(zs[-1] - .5, zs[-1] - .16, PLASTER, tint=bd, holes=F.holes, o=.012); F.paneled = (zs[-2], zs[-1], PLASTER)
    if j:      # what carries the storeys that jut out
        k = b.k; z = zs[1]; k.quad((-x, -y + j, z), (x, -y + j, z), (x, -y, z), (-x, -y, z), PLANK, (.7, .62, .52)); b.H.quad((-x, -y + j, z), (x, -y + j, z), (x, -y, z), (-x, -y, z)); n_ = max(3, round(W / .75)); k.box((0, -y + .06, z + .02), (W + .1, .22, .26), BEAM, WOOD, skip="")
        for i in range(n_ + 1):
            u = -x + .14 + (W - .28) * i / n_; k.box((u, -y + j / 2 - .06, z - .12), (.16, j + .2, .2), BEAM, WOOD, skip="")
            if i % 2 == 0 and not k.far: k.beam((u, -y + j + .02, z - .95), (u, -y + .12, z - .2), .13, .13, (1, 0, 0), BEAM, WOOD)
    return out
BANDS = {"yellow": (.72, .50, .40), "red": (.88, .80, .67), "rose": (.60, .68, .72), "ochre": (.90, .86, .78), "cream": (.70, .52, .40), "white": (.62, .72, .78), "brick": (.86, .78, .66)}
def core(b, W, D, zs, roof=False, w=1.2):
    """floors and the flights of stairs one over the other along the back wall: foot at the right, climbing to the left"""
    X0, X1, Y0, Y1 = -W / 2 + T, W / 2 - T, -D / 2 + T, D / 2 - T; xf = X1 - 1.25; yh = Y1 - w - .06; n = len(zs) - 1; do = b.do
    b.floor(F0, X0, X1, Y0 + b.jut, Y1, ceil=False, stone=FLOORTILE)
    for i in range(1, n + 1):
        if i == n and not roof: b.lid(zs[n] - .02, X0, X1, Y0, Y1); break
        z0 = F0 if i == 1 else zs[i - 1]; z1 = zs[i]; xt = xf - run_of(z0, z1); hole = (xt, xf + .02, yh, Y1)
        b.floor(z1 - (.02 if i == n else 0), X0, X1, Y0, Y1, hole); b.stairs(xf, Y1 - w / 2, z0, z1, -90, w - .04, sides=(1,))
        if i < n: do(ins.rail, (xt + .04, yh - .03), (xf - (.2 if i < n - 1 or roof else -.06), yh - .03), z1)
        if i == n - 1 and not roof: do(ins.rail, (xf + .06, yh), (xf + .06, Y1 - .05), z1)
        b.top = (xt, xf, yh)
    return X0, X1, Y0, Y1, yh
def hatch(b, W, D, z, wood=RED, h=2.42):
    """the small house over the head of the stairs, with its door to the roof"""
    k = b.k; xt, xf, yh = b.top; x0, x1, y0, y1 = xt - 1.32, W / 2 - .012, yh - T - .02, D / 2 - .012; c = b.tone; sv = b.keep
    b.wall((x0, y0), (x1, y0), z, z + h, PLASTER, [("way", .82, z, 1.0, 2.1)], tint=c, zin=z, trim=(T, T)); b.wall((x1, y0), (x1, y1), z, z + h, PLASTER, [], tint=c, zin=z); b.wall((x1, y1), (x0, y1), z, z + h, PLASTER, [("win", (x1 - x0) / 2, z + 1.1, .6, .6, {"lead": True})] if b.form == "none" else [], tint=c, zin=z); b.wall((x0, y1), (x0, y0), z, z + h, PLASTER, [], tint=c, zin=z)
    b.lid(z + h - .05, x0 + T, x1 - T, y0 + T, y1 - T); o = .22; do = b.do
    if not k.far and not b.inside: k.sw([(x0 + .3, y0 + .05, z), (x0 + 1.34, y0 + .05, z), (x0 + 1.34, y0 + .05, z + 2.1), (x0 + .3, y0 + .05, z + 2.1)], "void")
    slope(k, (x0 - o, y0 - o, z + h), (x1 + .05, y0 - o, z + h), (x0 - o, y1 + .04, z + h + .62), (x1 + .05, y1 + .04, z + h + .62), wood, "pan", tw=.31, ch=.5, rows=4, per=8, seed=5, under=(o, 0, 1))
    for x, s in ((x0, -1), (x1, 1)): q = [(x, y0, z + h - .02), (x, y1, z + h - .02), (x, y1, z + h + .55)]; k.poly((x, 0, 0), (0, s, 0), (0, 0, 1), [(s * p[1], p[2]) for p in (q if s > 0 else q[::-1])], PLASTER, c)
    k.quad((x1, y1, z + h - .02), (x0, y1, z + h - .02), (x0, y1, z + h + .56), (x1, y1, z + h + .56), PLASTER, c); b.hat = (x0, x1, y0, y1)
def split(b, rooms, z0, z1, X0, X1, Y0, yh, yc=None, xs=None, dx=None, dy=None):
    """the inner walls of a storey: yc across the house, xs from front to back in the part before it"""
    do = b.do; yb = yc if yc is not None else yh
    if yc is not None: do(ins.partition, yc, X0, X1, z0, z1, dx, dx + 1.1)
    if xs is not None:
        if yc is None: do(ins.partition_y, xs, Y0, yb - 1.0 if False else yb, z0, z1, dy, dy + 1.1)
        else: do(ins.partition_y, xs, Y0, yc - .07, z0, z1, dy, dy + 1.1)
W_ = lambda u, z, w=.85, h=1.15, sh=BLUE_SH: ("win", u, z, w, h, {"lead": True, "shutter": sh} if sh else {"lead": True})
def tone(b, col):          # a name of COL, the drawing's hex ("d9ab68"), or a tint (r, g, b)
    if not isinstance(col, str): TINT["own"] = tuple(col); col = "own"
    elif col not in TINT: TINT[col] = light.tint(col)
    b.tone = TINT[col]; b.colname = col; b.jut = getattr(b, 'jut', 0); b.k.plaster_tint = TINT[col]; b.intint = (.93, .9, .84) if col not in ("red", "brick") else (.95, .88, .80); return b.tone
def wear(b, out, seed):
    """what rain and hands do to lime: runs under the eaves and the spouts, mended places in another tone, a darker foot, on the sides a gutter pipe, a shelf of pots, a leaning ladder or poles"""
    k = b.k; R = random.Random(seed * 7 + 1); t = b.tone; n = max(getattr(F, "storey", 0) for F in out)
    clear = lambda F, u0, u1, z0, z1: 0.05 < u0 and u1 < F.L - .05 and not any(h[0] - .5 < u1 and h[2] + .5 > u0 and h[1] - .35 < z1 and h[3] + .35 > z0 for h in F.holes)
    def flatp_(F, pts, f, o, t=t): k.poly(F.p0 + F.N * o, F.U, Z, pts, PLASTER, tuple(v * f for v in t))
    for F in out:
        z0, z1, cell = F.paneled
        if cell != PLASTER: continue
        for i in range(int(F.L / 1.6)):      # runs from above
            u = R.uniform(.3, F.L - .3); w = R.uniform(.05, .16); l = R.uniform(.5, 1.7)
            if clear(F, u - w, u + w, z1 - l, z1 - .1): flatp_(F, [(u - w, z1 - .1), (u - w * .7, z1 - l * .7), (u, z1 - l), (u + w * .5, z1 - l * .6), (u + w, z1 - .1)], .84, .006 + .0004 * i)
        for i in range(2 if F.side else 1):      # mended places
            w, h = R.uniform(.35, .9), R.uniform(.25, .6); u, z = R.uniform(1, F.L - 1), R.uniform(z0 + .9, z1 - .7)
            if clear(F, u - w, u + w, z - h, z + h): m = 9; flatp_(F, [(u + w * math.cos(6.2832 * j / m) * R.uniform(.75, 1.05), z + h * math.sin(6.2832 * j / m) * R.uniform(.75, 1.05)) for j in range(m)], R.choice((1.1, .9, 1.14)), .011) if getattr(F, "storey", 0) or not b.band or z - h > 1.4 else None
        if getattr(F, "storey", 0) == 0 and not k.worn:      # the splashed foot
            u = .1
            while u < F.L - .5: w = R.uniform(.5, 1.3); w = min(w, F.L - .1 - u); h = R.uniform(.15, .5); clear(F, u, u + w, .5, .56 + h) and flatp_(F, [(u, .56), (u + w, .56), (u + w * .8, .56 + h), (u + w * .3, .56 + h * .8)], .86, .015, b.band or t); u += w * .9
        if getattr(F, "storey", 0) == 0 and F.side in (1, 3):
            u = R.choice((.45, F.L - .45)); (clear(F, u - .1, u + .1, .6, z1)) and [F.box(u, (.1 + z1 * (n + 1) * .98) / 2, 0, .13, z1 * (n + 1) * .98 - .1, .13, SWATCH, (.62, .74, .8), "Y", "clay")] + [F.box(u, zz, 0, .24, .07, .17, IRON, (1.2,) * 3, "Y") for zz in (1.4, 3.4, 5.2) if zz < z1 * (n + 1)]
            for _ in range(8):
                u = R.uniform(1.2, F.L - 1.2); q = R.randrange(4)
                if not clear(F, u - .9, u + .9, .2, 2.3): continue
                if q == 0: F.box(u, 1.5, 0, 1.3, .06, .3, PLANK, WOOD, ""); [F.box(u + e, 1.38, 0, .06, .24, .24, BEAM, WOOD, "Y") for e in (-.5, .5)]; [plant(k, *(lambda p: (p.x, p.y))(F.P(u + e, 0, .16)), 1.53, .55, ("terra", "teal", "clay")[j]) for j, e in enumerate((-.42, 0, .42))]
                elif q == 1: [k.beam(F.P(u - .5 + i * .16, 0, .5 - .02 * i), F.P(u - .3 + i * .16 + R.uniform(-.1, .1), 2.5 + R.uniform(-.3, .3), .07), .07, .07, tuple(F.U), BEAM, WOOD) for i in range(6)]
                elif q == 2: [k.beam(F.P(u + e, 0, .65), F.P(u + e, 2.7, .08), .08, .06, tuple(F.U), BEAM, WOOD) for e in (-.24, .24)]; [F.box(u, .3 + j * .34, .60 - (.3 + j * .34) * .21, .5, .05, .05, BEAM, WOOD, "") for j in range(7)]
                else: p = F.P(u, 0, .36); ins.barrel(k, p.x, p.y, 0, .3, .85); p = F.P(u + .75, 0, .34); crate(k, p.x, p.y, 0, .5)
                break
def dressing(b, out, patches=5, ivy=0, seed=3):
    """what time did to the walls: lost plaster over bricks, runs, creeper"""
    k = b.k; R = random.Random(seed)
    if k.far: return
    got = 0; seen = []
    for _ in range(60):
        if got >= patches: break
        F = R.choice(out); z0, z1 = F.paneled[0], F.paneled[1]; big = got < patches * .4; ru, rz = (R.uniform(.6, 1.05), R.uniform(.4, .7)) if big else (R.uniform(.25, .5), R.uniform(.18, .36)); u, z = R.choice((R.uniform(.3, 1.0), F.L - R.uniform(.3, 1.0), R.uniform(1, F.L - 1))), R.choice((z0 + .45 + rz * .5, z1 - .35 - rz * .5, R.uniform(z0 + .6, z1 - .6)))
        ru = min(ru, u - .06, F.L - u - .06)
        if ru < .2 or any(h[0] - .3 - ru < u < h[2] + .3 + ru and h[1] - .25 - rz < z < h[3] + .25 + rz for h in F.holes) or any(G_ is F and abs(u - a) < ru + c + .1 and abs(z - d) < rz + e + .1 for G_, a, d, c, e in seen): continue
        F.patch(u, z, ru, rz, BRICK if R.random() < (.75 if b.tone[1] > .45 else .15) else RUBBLE, loose=3); seen.append((F, u, z, ru, rz)); got += 1
    wear(b, out, seed)
    for i in range(ivy): F = out[R.randrange(4)]; F.ivy(R.choice((.5, F.L - .5)), 0, R.uniform(2.4, 5.0), .9)
def flat(form, name, W, D, hs, col, ops, rooms, seed=1, roofthings=None, awnings=(), oriels=(), par=.62, patches=5, ivy=1, yc=None, xs=None, trim=None, split_up=True, sh=BLUE_SH, jut=0, extra=None, size=None):
    b = B(name, GR, form); b.jut = jut; k = b.k; t = tone(b, col); zs = [0.0]
    for h in hs: zs.append(round(zs[-1] + h, 3))
    n = len(hs); Zr = zs[-1]; out = shell(b, W, D, zs, ops, t); X0, X1, Y0, Y1, yh = core(b, W, D, zs, True)
    x, y = W / 2, D / 2; hatch(b, W, D, Zr); hx = b.hat[0]; k.quad((-x + .2, -y + .2, Zr + .004), (x - .2, -y + .2, Zr + .004), (x - .2, b.hat[2] + .05, Zr + .004), (-x + .2, b.hat[2] + .05, Zr + .004), FLOORTILE, (1, .98, .95)); k.quad((-x + .2, b.hat[2] + .05, Zr + .004), (hx + .05, b.hat[2] + .05, Zr + .004), (hx + .05, y - .2, Zr + .004), (-x + .2, y - .2, Zr + .004), FLOORTILE, (1, .98, .95))
    th = .24; e = .03; parapet(b, [(-x - e, -y - e, x + e, -y + th), (x - th, -y + th, x + e, b.hat[2]), (-x - e, y - th, hx, y + e), (-x - e, -y + th, -x + th, y - th)], Zr, par)
    b.keep.append((b.top[0] - .3, X1 + .4, yh - .2, Y1 + .4, None))
    for i in range(n):
        z0, z1 = (F0 if i == 0 else zs[i]), zs[i + 1] - .16; R_ = rooms[i]; Y0 = -D / 2 + T + (jut if i == 0 else 0)
        if yc is not None and (i == 0 or split_up):
            split(b, R_, z0, z1, X0, X1, Y0, yh, yc, xs, X0 + 1.0, Y0 + .9 if (yc - Y0) > 4 else (Y0 + yc) / 2 - .55)
            cells_ = [(X0, xs - .08, Y0, yc - .07), (xs + .08, X1, Y0, yc - .07)] if xs is not None else [(X0, X1, Y0, yc - .07)]; b.room(R_[-1], z0, z1 - z0, X0, X1, yc + .07, yh if yh - yc > 1 else Y1)
            for j, (c, r) in enumerate(zip(R_, cells_)): furn(b, c, *r, z0, -1 if (j == 0 and xs is not None) else 1, seed + i * 3 + j); b.room(c, z0, z1 - z0, *r)
        else: furn(b, R_[0], X0, X1, Y0, yh - 1.0, z0, 1 if i % 2 else -1, seed + i); b.room(R_[0], z0, z1 - z0, X0, X1, Y0, yh)
    if not k.far:
        for F in out[4 * (n - 1):]:      # spouts, a drawn edge under the parapet
            for u in ((1.0, F.L - 1.0) if F.side != 0 else (F.L / 2,)): k.tube(F.P(u, Zr - .12, 0), F.P(u, Zr - .2, .42), .07, .06, 7, SWATCH, sw="terra")
        for i in range(1, n): [F.box(F.L / 2, zs[i] - .02, 0, F.L, .1, .05, PLASTER, tuple(.9 * v for v in t), "Y") for F in out if getattr(F, "storey", 0) == i]
    dressing(b, out, patches, ivy, seed)
    for s, i, u, z, w in oriels: oriel(b, out[i * 4 + s], u, z, w)
    for s, u0, u1, z, cols in awnings: awn(b, out[s], u0, u1, z, 1.35, .55, cols, max(4, round((u1 - u0) / .42)))
    if not k.far: brass_lamp(b, out[0], ops[0][0][0][1] + 1.25, 2.75, .45, "light_lamp_door")
    if form != 'far': front(b, W, D, out[0], name)
    if roofthings: roofthings(b, Zr, X0, X1, Y0, b.hat[2], hx)
    if extra: extra(b, out, Zr)
    b.dress(_dress); b.save(*(size or (W, D)), Zr + 3.1, {"storeys": n, "roof": round(Zr, 2)}); return b
def front(b, W, D, F, name):
    """what stands along the front: pots with plants, a bench, jars, a broom, wares of the shop (all within 0.7 m of the wall)"""
    k = b.k; hs = sorted((h[0], h[2]) for h in F.holes if h[1] < .5); y = F.p0.y - .34; x = lambda u: u - W / 2; dr = hs[0] if hs else (0, 0); q = sum(map(ord, name)) % 5
    room_ = lambda u, w: .2 < u - w / 2 and u + w / 2 < W - .2 and not (dr[0] - .35 < u + w / 2 and u - w / 2 < dr[1] + .35)
    if "shop" in name or "bridge" in name:
        for i in range(3):
            u = dr[1] + 1.0 + i * .95
            if room_(u, .6): crate(k, x(u), y - .02, 0, .55); fruit(k, x(u), y - .02, .5, ("red", "amber", "green", "orange")[(i + len(name)) % 4])
        plant(k, x(W - .6), y, 0, 1.2)
    else:
        us = [u for u in (dr[1] + 1.5, dr[0] - 1.4, dr[1] + 3.4, dr[1] + 5.2) if room_(u, 1.7)]
        if us and q in (0, 2, 3): u = us[0]; ins.bench(k, x(u), y + .06, 0, 1.6); b.H.box(x(u) - .8, y - .14, 0, x(u) + .8, y + .3, .5)
        if us and q in (1, 4): u = us[0]; [jar(k, x(u) - .5 + i * .52, y + .04 * (-1) ** i, 0, (.25, .19, .22)[i], ("terra", "clay", "terra")[i]) for i in range(3)]
        if len(us) > 1: u = us[1]; crate(k, x(u), y, 0, .55) if q % 2 else jar(k, x(u), y, 0, .27)
        for u, s_, c_ in ((dr[1] + .5, 1.2, "terra"), (.45, 1.0, "clay")): room_(u, .4) and plant(k, x(u), y + .02, 0, s_, c_)
        if q == 3: k.tube((x(dr[0] - .35), y + .1, 0), (x(dr[0] - .3), y + .3, 1.6), .025, .022, 5, BEAM, WOOD); k.tube((x(dr[0] - .36), y + .06, .02), (x(dr[0] - .35), y + .12, .42), .13, .05, 7, THATCH)
def fruit(k, x, y, z, col):
    for i in range(12):
        a = i * 2.4; r = .055 * math.sqrt(i); p = V((x + r * math.cos(a), y + r * math.sin(a), z + .1 - r * .25)); s = .065
        for j in range(4): u, w = math.radians(90 * j), math.radians(90 * j + 90); k.sw([p + V((s * math.cos(u), s * math.sin(u), 0)), p + V((s * math.cos(w), s * math.sin(w), 0)), p + V((0, 0, s))], col, (1.0 - .1 * (j % 2),) * 3)
D_ = lambda u, **kw: ("door", u, F0, 1.42, 2.38, {"stone": True, **kw})
def hip(b, W, D, z, rh, cell, ov=.5, seed=1):
    """a hipped roof of round pans"""
    k = b.k; x, y = W / 2 + ov, D / 2 + ov; P = pan_roof(k); L = max(0, W / 2 - D / 2 * .85); z += .05
    A, B_, C, E = (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z); r0, r1 = (-L, 0, z + rh), (L, 0, z + rh)
    for i, q in enumerate(((A, B_, r0, r1), (C, E, r1, r0), (B_, C, r1, r1), (E, A, r0, r0))): slope(k, *q, cell, seed=seed + i, under=(ov * 1.1, 0, 1), **P)
    for a, c in ((r0, r1), (A, r0), (E, r0), (B_, r1), (C, r1)): (V(a) - V(c)).length > .3 and ridge_stones(k, V(a) + Z * .04, V(c) + Z * .06, cell, r=.17, step=.45, n=6)
def eaves(b, out, z, n=.62):
    if b.k.far: return
    for F in out: [F.box(u, z - .12, 0, .1, .14, .5, BEAM, WOOD, "Y") for u in [.25 + i * (F.L - .5) / max(1, round((F.L - .5) / n)) for i in range(max(1, round((F.L - .5) / n)) + 1)]]
def tiled(form, name, W, D, hs, col, ops, rooms, seed=1, roof="hip", rh=1.9, cell=RED, awnings=(), oriels=(), patches=4, ivy=1, yc=None, xs=None, split_up=True, tim=(), stackat=None, frontfn=True, shift=None, extra=None, size=None, par=None, jut=0):
    b = B(name, GR, form); b.jut = jut; k = b.k; t = tone(b, col); zs = [0.0]; ctx = b.at(*(shift or (0, 0))); ctx.__enter__()
    for h in hs: zs.append(round(zs[-1] + h, 3))
    n = len(hs); H = zs[-1]; out = shell(b, W, D, zs, ops, t); X0, X1, Y0, Y1, yh = core(b, W, D, zs, False); x, y = W / 2, D / 2
    b.keep.append((b.top[0] - .3, X1 + .4, yh - .2, Y1 + .4, None)) if n > 1 else None
    for i in range(n):
        z0, z1 = (F0 if i == 0 else zs[i]), zs[i + 1] - .16; R_ = rooms[i]; Y0 = -D / 2 + T + (jut if i == 0 else 0)
        if yc is not None and (i == 0 or split_up):
            split(b, R_, z0, z1, X0, X1, Y0, yh, yc, xs, X0 + 1.0, Y0 + .9 if (yc - Y0) > 4 else (Y0 + yc) / 2 - .55)
            cells_ = [(X0, xs - .08, Y0, yc - .07), (xs + .08, X1, Y0, yc - .07)] if xs is not None else [(X0, X1, Y0, yc - .07)]; b.room(R_[-1], z0, z1 - z0, X0, X1, yc + .07, yh if yh - yc > 1 else Y1)
            for j, (c, r) in enumerate(zip(R_, cells_)): furn(b, c, *r, z0, -1 if (j == 0 and xs is not None) else 1, seed + i * 3 + j); b.room(c, z0, z1 - z0, *r)
        else: furn(b, R_[0], X0, X1, Y0, yh - 1.0, z0, 1 if i % 2 else -1, seed + i); b.room(R_[0], z0, z1 - z0, X0, X1, Y0, yh)
    if roof == "hip": hip(b, W, D, H, rh, cell, seed=seed); eaves(b, out[4 * (n - 1):], H)
    elif roof == "gable":      # the ridge along the street
        Gable(b, -x, x, -y, y, H, rh, .5, .35, tw=.31, ch=.5, rows=4, per=8).lay(cell, kind="pan", seed=seed); eaves(b, [out[4 * (n - 1)], out[4 * (n - 1) + 2]], H)
        for p, q in (((x, -y), (x, y)), ((-x, y), (-x, -y))): gable_tint(b, p, q, H, rh, t)
    else:      # the gable to the street
        with b.at(0, 0, 0, 90): Gable(b, -y, y, -x, x, H, rh, .45, .4, tw=.31, ch=.5, rows=4, per=8).lay(cell, kind="pan", seed=seed)
        eaves(b, [out[4 * (n - 1) + 1], out[4 * (n - 1) + 3]], H)
        for p, q in (((-x, -y), (x, -y)), ((x, y), (-x, y))): gable_tint(b, p, q, H, rh, t, (.6, .8, H + .5))
    for s_, i in tim: F = out[i * 4 + s_]; hh = F.holes; frame(F, zs[i], zs[i + 1], [u for u in [F.L * j / round(F.L / 1.3) for j in range(1, round(F.L / 1.3))] if not any(h[0] - .15 < u < h[2] + .15 for h in hh)], [q for a, c in ((.2, 1.05), (F.L - .2, F.L - 1.05)) for q in [(a, 0, c, .95, .1)] if not any(h[0] - .3 < u < h[2] + .3 for h in hh for u in (a, c, (a + c) / 2))])
    if not k.far:
        for i in range(1, n): [F.box(F.L / 2, zs[i] - .02, 0, F.L, .1, .05, PLASTER, tuple(.9 * v for v in t), "Y") for F in out if getattr(F, "storey", 0) == i and (F.side, i) not in tim]
    dressing(b, [F for F in out if (F.side, getattr(F, "storey", 0)) not in tim], patches, ivy, seed)
    for s, i, u, z, w in oriels: oriel(b, out[i * 4 + s], u, z, w)
    for s, u0, u1, z, cols in awnings: awn(b, out[s], u0, u1, z, 1.25, .5, cols, max(4, round((u1 - u0) / .42)))
    if stackat: sx, sy = stackat; stack(b, sx, sy, H + .2, H + rh + .7, .7, .6, BRICK, False); b.tell("smoke", sx, sy, H + rh + 1.2)
    if not k.far: brass_lamp(b, out[0], min(W - .3, ops[0][0][0][1] + 1.25), 2.75, .45, "light_lamp_door"); (frontfn and front(b, W, D, out[0], name))
    b.dress(_dress); ctx.__exit__(None, None, None); extra and extra(b, out, H); b.save(*(size or (W, D)), H + rh, {"storeys": n}); return b
def gable_tint(b, p, q, H, rh, t, win=None):
    k = b.k; F = Face(k, p, q); L = F.L; top = lambda u: H + rh * (1 - abs(2 * u / L - 1)) + .04; k.faces.remove(F); F.tri([(0, H), (L, H), (L, top(L)), (L / 2, top(L / 2)), (0, top(0))], PLASTER, t)
    if win and not k.far: w, h, z = win; k.sw(F.q(L / 2 - w / 2, z, L / 2 + w / 2, z + h, .012), "void"); [F.box(L / 2 + e * w / 2, z + h / 2, 0, .1, h + .1, .08, BEAM, WOOD, "Y") for e in (-1, 0, 1)]; [F.box(L / 2, zz, 0, w + .2, .1, .1, BEAM, WOOD, "Y") for zz in (z, z + h)]
RC_ = {"white": RED, "cream": BROWN, "brick": RED, "red": RED, "ochre": BROWN, "blue": SLATE}
def hoist(b, F, u, z, drop):
    """a beam with a pulley over the water, a rope and a basket"""
    k = b.k
    if k.far: F.box(u, z, 0, .16, .2, 1.2, BEAM, WOOD, "Y"); return
    F.box(u, z, 0, .18, .2, 1.35, BEAM, WOOD, "Y"); k.beam(F.P(u, z - .7, .04), F.P(u, z - .08, .8), .12, .12, tuple(F.U), BEAM, WOOD); p = F.P(u, z - .2, 1.15); k.tube(p - F.U * .06, p + F.U * .06, .14, .14, 10, BEAM, WOOD); k.tube(F.P(u, z - .3, 1.15), F.P(u, z - drop, 1.15), .02, .02, 4, SWATCH, sw="sack", cap=False); q = F.P(u, z - drop - .5, 1.15); lathe(k, q.x, q.y, q.z, [(0, 0), (.26, .02), (.36, .4), (.38, .46), (.3, .42)], 9, THATCH, (.9, .75, .55))
SIGNS = {"fish": ("teal", [[(-.7, 0), (-.2, .38), (.35, .1), (.75, .4), (.75, -.4), (.35, -.1), (-.2, -.38)]], "lsilver"), "loaf": ("dred", [[(-.65, -.2), (.65, -.2), (.6, .15), (.3, .38), (-.3, .38), (-.6, .15)]], "crust"), "key": ("navy", [[(-.08, -.75), (.08, -.75), (.08, .1), (-.08, .1)], [(-.3, .1), (.3, .1), (.3, .65), (-.3, .65)], [(.08, -.7), (.35, -.7), (.35, -.5), (.08, -.5)]], "brass"), "jug": ("dgreen", [[(-.35, -.6), (.35, -.6), (.48, 0), (.2, .4), (.28, .65), (-.28, .65), (-.2, .4), (-.48, 0)]], "terra"), "shoe": ("tan", [[(-.6, -.45), (.7, -.45), (.7, -.1), (.1, .05), (-.05, .6), (-.6, .6)]], "dbrown"), "star": ("purple", [[(0, .7), (.18, .2), (.68, .2), (.28, -.12), (.42, -.62), (0, -.3), (-.42, -.62), (-.28, -.12), (-.68, .2), (-.18, .2)]], "amber")}
def sign_of(b, F, u, z, what):
    f, figs, c = SIGNS[what]; k = b.k
    def draw(P, s): poly2(k, P, [(-1, -1), (1, -1), (1, 1), (-1, 1)], f, s, .041); [poly2(k, P, g, c, s, .05) for g in figs]
    signboard(b, F, u, z, 1.0, .85, .8, draw)
