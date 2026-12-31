"""The parts of T1's tiled and slate houses that the kit does not give: stone by stone, timbers, dormers, the mill's wheel and water, stepped gables, the garden."""
import sys, math, random
from dz import *
from build import run_of, smooth
import inside as ins

STONE = [(.80, .80, .81), (.70, .70, .72), (.83, .79, .73), (.65, .66, .68), (.89, .89, .88), (.76, .70, .63)]
ASHLAR = [(.87, .84, .78), (.81, .78, .73), (.92, .89, .83), (.77, .75, .71), (.85, .81, .73)]
QUOIN = (.94, .91, .85)
TIM = (1.0, 1.0, 1.0)
SLATE_T = (.45, .51, .63)      # slates are plaster's grain under a blue grey: the atlas' slate cannot reach the drawing's

def true_wood(k):
    """timber and boards keep the picture's own brown: warm tints (made for the old recolouring of the game) go neutral"""
    raw = k.raw
    def r(pts, cell, uv, tint=(1, 1, 1), *a, **kw):
        if cell in (BEAM, PLANK) and tint[0] >= tint[2]:
            v = min(1.0, max(tint) * 1.1); tint = (v, v * .99, v * .98)
        return raw(pts, cell, uv, tint, *a, **kw)
    k.raw = r

def mul(t, f): return tuple(min(1.0, a * f) for a in t)

def cut(rect, holes, gap=.03):
    """the rectangle (u0, z0, u1, z1) without the holes: the pieces that are left"""
    out = [rect]
    for h in holes:
        a, b, c, d = h[0] - gap, h[1] - gap, h[2] + gap, h[3] + gap; nxt = []
        for u0, z0, u1, z1 in out:
            if u1 <= a or u0 >= c or z1 <= b or z0 >= d: nxt.append((u0, z0, u1, z1)); continue
            if u0 < a: nxt.append((u0, z0, a, z1))
            if u1 > c: nxt.append((c, z0, u1, z1))
            if z0 < b: nxt.append((max(u0, a), z0, min(u1, c), b))
            if z1 > d: nxt.append((max(u0, a), d, min(u1, c), z1))
        out = nxt
    return [r for r in out if r[2] - r[0] > .07 and r[3] - r[1] > .06]

def blocks(F, z0, z1, pal=STONE, rowh=(.24, .38), lens=(.28, .7), u0=0.0, u1=None, o=.014, seed=1, gap=.028, holes=None, rough=1.0):
    """the stones of a wall laid one by one over its mortar"""
    k = F.k
    if k.far: return
    R = random.Random(seed * 977 + int(F.L * 31) + int(z0 * 7)); u1 = F.L if u1 is None else u1; holes = F.holes if holes is None else holes; z = z0
    while z < z1 - .02:
        h = min(R.uniform(*rowh), z1 - z)
        if z1 - z - h < .12: h = z1 - z
        u = u0
        while u < u1 - .02:
            w = R.uniform(*lens)
            if u1 - u - w < .18: w = u1 - u
            t = mul(R.choice(pal), R.uniform(.92, 1.08))
            for a, b, c, d in cut((u + gap / 2, z + gap / 2, u + w - gap / 2, z + h - gap / 2), holes):
                j = lambda: R.uniform(-.012, .012) * rough
                k.quad(F.P(a + j(), b + j(), o), F.P(c + j(), b + j(), o), F.P(c + j(), d + j(), o), F.P(a + j(), d + j(), o), PLASTER, t)
            u += w
        z += h

def quoins(F, z0, z1, ends=(0, 1), tint=QUOIN, wide=.52, thin=.3, hh=.36, o=.04, seed=3):
    k = F.k
    if k.far: return
    R = random.Random(seed + int(F.L * 13))
    for e in ends:
        z = z0; i = 0
        while z < z1 - .08:
            h = min(hh * R.uniform(.9, 1.15), z1 - z)
            w = wide if i % 2 else thin
            F.box(w / 2 - .03 if e == 0 else F.L - w / 2 + .03, z + h / 2, 0, w, h - .03, o, PLASTER, mul(tint, R.uniform(.92, 1.06)), "Y")
            z += h; i += 1

def beam(F, u0, z0, u1, z1, w=.19, d=.1, o=0.0, t=TIM):
    f = F.k.rnd(.9, 1.07); F.beam(u0, z0, u1, z1, w, d, o, tuple(min(1.0, a * f) for a in t))

def curve(F, a, b, bow, w=.17, d=.09, o=0.0, t=TIM):
    n = 1 if F.k.far else 6; P = smooth(a, b, bow, n)
    for p, q in zip(P, P[1:]): F.beam(p.x, p.y, q.x, q.y, w, d, o, tuple(min(1.0, v * 1.0) for v in t))

def cross(F, u0, z0, u1, z1, w=.14, d=.075):
    beam(F, u0, z0, u1, z1, w, d); beam(F, u0, z1, u1, z0, w, d - .008)

def timbers(F, z0, z1, posts=(), rails=(), braces=(), crosses=(), sill=.24, plate=.22, o=0.0):
    """one storey of a timbered wall.  rails (u0, u1, z); braces (u0, z0, u1, z1, bow); crosses (u0, z0, u1, z1)"""
    beam(F, -.03, z0 + sill / 2, F.L + .03, z0 + sill / 2, sill, .14, o); beam(F, -.03, z1 - plate / 2, F.L + .03, z1 - plate / 2, plate, .13, o)
    for u in [.1, F.L - .1] + list(posts): beam(F, u, z0 + sill - .02, u, z1 - plate + .02, .18, .11, o)
    if F.k.far: return
    for u0, u1, z in rails: beam(F, u0, z, u1, z, .15, .09, o)
    for u0, a, u1, b, bow in braces: curve(F, (u0, a), (u1, b), bow, .17, .095, o)
    for c in crosses: cross(F, *c)

def slate(k, eL, eR, rL, rR, tint=SLATE_T, seed=1, tw=.33, ch=.34, cell=PLASTER, under=(.6, 0.0, 1.0), edge=True, sag=0.0):
    return slope(k, eL, eR, rL, rR, cell, kind="slate", tw=tw, ch=ch, seed=seed, tint=tint, under=under, edge=edge)

def clay(k, eL, eR, rL, rR, seed=1, tw=.32, ch=.36, under=(.6, 0.0, 1.0), edge=True, tint=(.75, .45, .39)):
    """flat clay tiles: plaster's grain under a tile's red, each its own shade"""
    return slope(k, eL, eR, rL, rR, PLASTER, kind="slate", tw=tw, ch=ch, seed=seed, tint=tint, under=under, edge=edge)

def moss(k, P, width, S, n=9, seed=4, tint=(.40, .52, .30)):
    """patches of moss in the joints of a roof: P(u, v, lift) as slope() gives it"""
    if k.far: return
    R = random.Random(seed)
    for _ in range(n):
        u, v = R.uniform(.4, width - .4), R.uniform(.2, S - .5)
        for i in range(R.randint(7, 15)):
            a, b = u + R.gauss(0, .28), v + R.gauss(0, .18); w, h = R.uniform(.1, .24), R.uniform(.07, .18); l = .1 + R.uniform(0, .006) + i * .0006
            k.quad(P(a, b, l), P(a + w, b + R.uniform(-.02, .02), l), P(a + w * .8, b + h, l - .025), P(a + .03, b + h * .9, l - .025), PLASTER, mul(tint, R.uniform(.85, 1.15)))

def verge(k, x, ye, ze, yr, zr, n=1, w=.26, t=(.9, .82, .74)):
    """the board along the slope of a gable's end"""
    k.beam((x, ye, ze - .08), (x, yr, zr - .04), w, .1, (n, 0, 0), BEAM, t)

def lead_win(b, F, u, z, w, h, mull=1, o=0.0, frame=TIM, sill=True, cell=BEAM):
    """a window that is only drawn (on bays and high gables): dark leaded glass in a frame with mullions"""
    k = b.k
    k.quad(*F.q(u - w / 2, z, u + w / 2, z + h, o + .02), LEAD)
    if k.far: return
    for i in range(mull + 2): F.box(u - w / 2 + w * i / (mull + 1), z + h / 2, o, .09 if i in (0, mull + 1) else .07, h + .04, .075, cell, frame, "Y")
    F.box(u, z + h + .03, o, w + .2, .11, .11, cell, frame, "Y")
    F.box(u, z + h * .66, o, w, .055, .06, cell, frame, "Y")
    if sill: F.box(u, z - .05, o, w + .24, .11, .16, cell, frame, "Y")

def gdormer(b, x, y, zf, w, ze, zr, zmain_eave, ymain_eave, sl, tint=SLATE_T, seed=5):
    """a window house with its own steep gable on a slope that faces -y; front at y, foot zf, eaves ze, ridge zr"""
    k = b.k; F = Face(k, (x - w / 2, y), (x + w / 2, y)); s, k.inside = k.inside, 0
    ww, wz, wh = w * .56, zf + .34, ze - zf - .38
    F.hole(w / 2, wz, ww, wh); F.panel(zf - .3, ze, PLASTER, tint=b.tone, holes=F.holes); F.window(w / 2, wz, ww, wh, wall=PLASTER, lead=True, frame=TIM); k.inside = s
    F.tri([(0, ze), (w, ze), (w / 2, zr - .08)], PLASTER, b.tone)
    D = (zr - zmain_eave) / sl + ymain_eave - y
    for sx in (-1, 1):
        q = [(x + sx * w / 2, y, zf - .3), (x + sx * w / 2, y + D, zf - .3 + D * .9), (x + sx * w / 2, y + D, ze), (x + sx * w / 2, y, ze)]
        k.quad(*(q if sx > 0 else q[::-1]), PLASTER, mul(b.tone, .9))
    if not k.far:
        for u in (.08, w - .08): beam(F, u, zf - .2, u, ze + .02, .15, .09)
        beam(F, 0, ze, w, ze, .15, .1); beam(F, 0, zf + .2, w, zf + .2, .15, .1)
        beam(F, w / 2, ze, w / 2, zr - .15, .12, .08); beam(F, .02, ze + .02, w / 2, zr - .12, .13, .12); beam(F, w - .02, ze + .02, w / 2, zr - .12, .13, .12)
    o, e = .24, .2; rise = zr - ze; half = w / 2 + e; z_e = zr - rise * half / (w / 2)
    a = slate(k, (x - half, y + D, z_e), (x - half, y - o, z_e), (x, y + D, zr), (x, y - o, zr), tint=tint, seed=seed, under=(.2, 0, 1), tw=.28, ch=.3)
    slate(k, (x + half, y - o, z_e), (x + half, y + D, z_e), (x, y - o, zr), (x, y + D, zr), tint=tint, seed=seed + 1, under=(.2, 0, 1), tw=.28, ch=.3)
    ridge_stones(k, (x, y - o, zr + .03), (x, y + D, zr + .03), PLASTER, tint=mul(tint, .85), r=.1)
    if not k.far:
        for sx in (-1, 1): k.beam((x + sx * half, y - o, z_e - .02), (x, y - o, zr - .02), .14, .08, (0, -1, 0), BEAM, TIM)

def sdormer(b, x, y, zf, w, h, zmain_eave, ymain_eave, sl, seed=7):
    """a low window house under a flatter piece of the tiled roof"""
    k = b.k; F = Face(k, (x - w / 2, y), (x + w / 2, y)); s, k.inside = k.inside, 0
    ww, wz, wh = w * .48, zf + .24, h - .38
    F.hole(w / 2, wz, ww, wh); F.panel(zf - .25, zf + h, PLANK, tint=(.75, .66, .56), holes=F.holes); F.window(w / 2, wz, ww, wh, wall=PLANK, frame=TIM); k.inside = s
    sd = .36; zt = zf + h; o = .28
    D = (zt + sd * 0 - (zmain_eave + (y - ymain_eave) * sl)) / (sl - sd) + .1
    for sx in (-1, 1):
        q = [(x + sx * w / 2, y, zf - .25), (x + sx * w / 2, y + D, zf - .25 + D * sl), (x + sx * w / 2, y + D, zt + D * sd), (x + sx * w / 2, y, zt)]
        k.quad(*(q if sx > 0 else q[::-1]), PLASTER, (.82, .84, .84))
    if not k.far:
        for u in (.07, w - .07, w * .5 - ww / 2 - .05, w * .5 + ww / 2 + .05): beam(F, u, zf - .1, u, zf + h, .11, .08)
        beam(F, 0, zf + .14, w, zf + .14, .14, .1)
    clay(k, (x - w / 2 - .2, y - o, zt - o * sd), (x + w / 2 + .2, y - o, zt - o * sd), (x - w / 2 - .2, y + D, zt + D * sd), (x + w / 2 + .2, y + D, zt + D * sd), seed=seed, under=(o, 0, 1), tw=.26, ch=.3)
    if not k.far:
        for sx in (-1, 1): k.beam((x + sx * (w / 2 + .2), y - o, zt - o * sd - .03), (x + sx * (w / 2 + .2), y + D, zt + D * sd - .03), .13, .08, (sx, 0, 0), BEAM, TIM)

def floors(b, rects, zs, attic=False):
    """floors of storeys of different footprints and the flights along the back wall (all rects share the back line)"""
    n = len(zs) - 1; do = b.do; X0, X1, Y0, Y1 = rects[0]; xf = min(r[1] for r in rects) - 1.25; y1 = min(r[3] for r in rects); yh = y1 - 1.26
    b.floor(F0, *rects[0], ceil=False, stone=FLOORTILE)
    for i in range(1, n + 1):
        if i == n: b.lid(zs[n] - .02, *rects[n - 1]); break
        z0 = F0 if i == 1 else zs[i - 1]; z1 = zs[i]; xt = xf - run_of(z0, z1); hole = (xt, xf + .02, yh, y1)
        b.floor(z1, *rects[i], hole); b.stairs(xf, y1 - .6, z0, z1, -90, 1.16, sides=(1,))
        if i < n: do(ins.rail, (xt + .04, yh - .03), (xf - (.2 if i < n - 1 else -.06), yh - .03), z1)
        if i == n - 1: do(ins.rail, (xf + .06, yh), (xf + .06, y1 - .05), z1)
    return yh

def stack_stone(b, x, y, z0, z1, w=.9, d=.8, pal=STONE, pots=2, brick=False, seed=2):
    """a chimney laid stone by stone, a cap and clay pots"""
    k = b.k; cell = BRICK if brick else PLASTER
    core = (.92, .78, .70) if brick else ((.56, .53, .48) if not k.far else pal[0])
    k.box((x, y, (z0 + z1) / 2), (w, d, z1 - z0), cell, core, skip="z")
    if not k.far and not brick:
        C = [((x - w / 2, y - d / 2), (x + w / 2, y - d / 2)), ((x + w / 2, y - d / 2), (x + w / 2, y + d / 2)), ((x + w / 2, y + d / 2), (x - w / 2, y + d / 2)), ((x - w / 2, y + d / 2), (x - w / 2, y - d / 2))]
        for i, (p, q) in enumerate(C):
            F = Face(k, p, q); k.faces.remove(F); blocks(F, z0, z1, pal, (.22, .32), (.26, .5), seed=seed + i, holes=[], rough=.6)
    k.box((x, y, z1 + .08), (w + .24, d + .24, .16), PLASTER, QUOIN if not brick else (.86, .88, .9))
    if k.far: return
    k.box((x, y, z1 - .22), (w + .12, d + .12, .1), cell, mul(core, 1.05) if brick else QUOIN)
    for i in range(pots):
        dx = (i - (pots - 1) / 2) * w * .46; h = k.rnd(.48, .66)
        k.tube((x + dx, y, z1 + .16), (x + dx, y, z1 + .16 + h), .15, .12, 8, BRICK, (1.0, .72, .58), cap=False)
        k.tube((x + dx, y, z1 + .1 + h), (x + dx, y, z1 + .22 + h), .165, .165, 8, BRICK, (.85, .6, .5), cap=False)
        k.sw([V((x + dx + .11 * math.cos(a), y + .11 * math.sin(a), z1 + .15 + h)) for a in (0, 1.57, 3.14, 4.71)], "void")

def cloth_line(k, a, c, cols, seed=3):
    """a line with the washing of the drawing: white, ochre, blue, rose"""
    if k.far: return
    a, c = V(a), V(c); R = random.Random(seed); n = 10
    P = [a.lerp(c, i / n) - Z * (.18 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for p, q in zip(P, P[1:]): k.tube(p, q, .014, .014, 4, SWATCH, sw="brown", cap=False)
    d = c - a; L = d.length; d = d / L; nrm = d.cross(Z).normalized(); u = .35
    for i, (col, tint, w, h) in enumerate(cols):
        m = 4
        pts = []
        for j in range(m + 1):
            t = u + w * j / m; top = a + d * t - Z * (.18 * math.sin(math.pi * t / L)); wav = nrm * (.06 * math.sin(j * 1.9 + i)); pts.append((top, top - Z * (h - .05 * (j % 2)) + wav * 1.6))
        for (p0, q0), (p1, q1) in zip(pts, pts[1:]):
            for f in (1, -1):
                Q = [q0 + nrm * .004 * f, q1 + nrm * .004 * f, p1 + nrm * .004 * f, p0 + nrm * .004 * f]; k.sw(Q if f > 0 else Q[::-1], col, tint)
        for t in (u + .06, u + w - .06):
            p = a + d * t - Z * (.18 * math.sin(math.pi * t / L)); k.box(p, (.05, .05, .11), PLANK, (.9, .8, .65))
        u += w + .22

def workbench(b, x, y, turn=0, L=1.7, tools=True):
    k = b.k
    with b.at(x, y, 0, turn):
        for i in range(3): k.box((0, -.24 + i * .24, .82), (L, .23, .09), PLANK, (.95, .82, .66))
        for sx in (-1, 1):
            for sy in (-1, 1): k.beam((sx * (L / 2 - .2), sy * .16, .8), (sx * (L / 2 - .06), sy * .34, 0), .09, .09, (sx, 0, 0), BEAM, TIM)
        k.box((0, 0, .34), (L - .36, .08, .1), BEAM, TIM)
        b.H.box(-L / 2, -.36, 0, L / 2, .36, 1.15)
        if tools and not k.far:
            k.box((-.45, .02, .91), (.34, .09, .08), PLANK, (.7, .55, .4)); k.box((-.3, .02, .93), (.1, .2, .11), IRON, (.8, .8, .85))
            k.box((.2, -.1, .89), (.5, .07, .045), IRON, (.9, .9, .95))
            jar_low(k, .6, .08, .865, "grey", .8); jar_low(k, .36, .15, .865, "terra", .6)

def lowbench(b, x, y, turn=0, L=1.8, wares=()):
    k = b.k
    with b.at(x, y, 0, turn):
        k.box((0, 0, .48), (L, .42, .09), PLANK, (.95, .82, .66))
        for sx in (-1, 1):
            for sy in (-1, 1): k.beam((sx * (L / 2 - .22), sy * .1, .46), (sx * (L / 2 - .12), sy * .2, 0), .09, .09, (sx, 0, 0), BEAM, TIM)
        b.H.box(-L / 2, -.22, 0, L / 2, .22, .55)
        if not k.far:
            for i, w in enumerate(wares): k.box((-L / 3 + i * L / 3.2, 0, .57), (.3, .18, .09), PLANK, (.85, .7, .52) if w else (.6, .45, .34))

def bucket(k, x, y, z=0.0, r=.19, iron=False):
    if k.far: return
    k.tube((x, y, z), (x, y, z + .34), r * .85, r, 10, IRON if iron else PLANK, (.95, .95, 1.0) if iron else (.85, .7, .52), cap=False)
    for zz in (.07, .28): k.tube((x, y, z + zz), (x, y, z + zz + .035), r * (.89 + zz * .35), r * (.9 + zz * .35), 10, IRON, (.6, .6, .65), cap=False)
    k.sw([V((x + r * .9 * math.cos(a * .785), y + r * .9 * math.sin(a * .785), z + .26)) for a in range(8)], "void")

def turned_(k, x, y, z, prof, n, cell, tint):
    """rings of (radius, height) joined: a round thing in few triangles"""
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for i in range(n):
            a, c = 6.2832 * i / n, 6.2832 * (i + 1) / n
            P = lambda t, r, h: V((x + r * math.cos(t), y + r * math.sin(t), z + h))
            f = 1.0 + .09 * ((i * 5) % 3 - 1)
            k.quad(P(a, r0, h0), P(c, r0, h0), P(c, r1, h1), P(a, r1, h1), cell, mul(tint, f))

def cask(b, x, y, z=0.0, r=.36, h=.95):
    k = b.k; b.H.box(x - r, y - r, z, x + r, y + r, z + 1.15); n = 6 if k.far else 11
    turned_(k, x, y, z, [(r * .82, 0), (r, h * .5), (r * .82, h)] if k.far else [(r * .82, 0), (r * .96, h * .24), (r, h * .5), (r * .96, h * .76), (r * .82, h)], n, PLANK, (.86, .68, .50))
    k.sw([V((x + r * .82 * math.cos(6.2832 * i / n), y + r * .82 * math.sin(6.2832 * i / n), z + h - .02)) for i in range(n)], "dbrown", (1.0, .95, .9))
    if k.far: return
    for zz, rr in ((.07, .86), (.27, .985), (.68, .985), (.88, .86)):
        turned_(k, x, y, z, [(r * rr + .012, h * zz), (r * rr + .012, h * zz + .055)], n, IRON, (.55, .55, .6))

def jar_low(k, x, y, z, col="terra", s=1.0):
    if k.far: return
    prof = [(.07, 0), (.11, .1), (.09, .18), (.05, .23), (.065, .27)]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for i in range(7):
            a, c = .898 * i, .898 * (i + 1); P = lambda t, r, h: V((x + r * s * math.cos(t), y + r * s * math.sin(t), z + h * s))
            k.sw([P(a, r0, h0), P(c, r0, h0), P(c, r1, h1), P(a, r1, h1)], col, (1.0 - .05 * (i % 3),) * 3)

def apron(b, x0, x1, y0, y1, cell=COBBLE, z=.015, tint=(.9, .86, .78), name="yard"):
    """paving round the house: a node of its own, the land may be painted instead"""
    from yardkit import ground
    ground(b, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], cell, z, tint, 2.0, name)

def stones_on_ground(k, pts, seed=5, tint=(.84, .87, .92), s=(.3, .6), z=.035):
    """flat paving stones along a path of points"""
    if k.far: return
    R = random.Random(seed)
    for (ax, ay, w), (bx, by, _) in zip(pts, pts[1:]):
        d = V((bx - ax, by - ay, 0)); L = d.length; d /= L; n = V((-d.y, d.x, 0)); u = 0
        while u < L:
            step = R.uniform(*s); v = -w / 2
            while v < w / 2 - .1:
                ww = R.uniform(*s)
                ww = min(ww, w / 2 - v)
                P = lambda a, c: V((ax, ay, z + R.uniform(0, .008))) + d * a + n * c
                k.quad(P(u + .03, v + .03), P(u + step - .03, v + R.uniform(.02, .07)), P(u + step - R.uniform(.02, .07), v + ww - .03), P(u + .04, v + ww - .04), PLASTER, mul(tint, R.uniform(.86, 1.1)))
                v += ww
            u += step

# ------------------------------------------------------------------ the mill
def wheel(k, r=2.1, wd=.92, spokes=8, seed=9):
    """the water wheel about the origin, axle along x: two wooden rims, spokes, floats and buckets, a great hub bound with iron"""
    R = random.Random(seed); n = 24 if not k.far else 10
    P = lambda x, a, rr: V((x, rr * math.cos(a), rr * math.sin(a)))
    wood = (.86, .82, .76); dark = (.62, .60, .56)
    def ring(x0, x1, r0, r1, t, sides=True):
        for i in range(n):
            a, e = 6.2832 * i / n, 6.2832 * (i + 1) / n; f = R.uniform(.9, 1.08); c = mul(t, f)
            if sides:
                k.quad(P(x0, a, r0), P(x0, e, r0), P(x0, e, r1), P(x0, a, r1), PLANK, c)
                k.quad(P(x1, a, r0), P(x1, a, r1), P(x1, e, r1), P(x1, e, r0), PLANK, c)
            k.quad(P(x0, a, r1), P(x0, e, r1), P(x1, e, r1), P(x1, a, r1), PLANK, mul(c, .9))
            k.quad(P(x1, a, r0), P(x1, e, r0), P(x0, e, r0), P(x0, a, r0), PLANK, mul(c, .7))
    for x in (-wd / 2, wd / 2 - .14):
        ring(x, x + .14, r * .80, r * .99, wood)
    ring(-wd / 2 + .13, wd / 2 - .13, r * .77, r * .81, dark, False)      # the soal the buckets sit on
    m = 24 if not k.far else 10
    for i in range(m):      # floats, set aslant so that they hold water
        a = 6.2832 * i / m
        p0, p1 = P(0, a, r * .80), P(0, a + .10, r * 1.0)
        d = p1 - p0; mid = (p0 + p1) / 2; up = d.normalized(); side = V((1, 0, 0)); nn = side.cross(up)
        rot = Matrix((side, up, nn)).transposed()
        k.box(mid, (wd - .2, d.length, .055), PLANK, mul((.92, .80, .64), R.uniform(.85, 1.08)), rot, "")
    for i in range(spokes):
        a = 6.2832 * i / spokes + .2; up = V((0, math.cos(a), math.sin(a))); rot = Matrix((V((1, 0, 0)), up, V((1, 0, 0)).cross(up))).transposed()
        for x in (-wd / 2 + .07, wd / 2 - .07): k.box(P(x, a, (.2 + r * .82) / 2), (.11, r * .82 - .2, .18), PLANK, mul(wood, R.uniform(.92, 1.06)), rot, "")
    k.tube((-wd / 2 - .1, 0, 0), (wd / 2 + .1, 0, 0), .33, .33, 12, BEAM, dark)
    for x in (-wd / 2 - .1, wd / 2 + .04):
        k.tube((x, 0, 0), (x + .06, 0, 0), .37, .37, 12, IRON, (.6, .6, .65))
    k.tube((-wd / 2 - .46, 0, 0), (wd / 2 + .46, 0, 0), .17, .17, 10, BEAM, (.75, .62, .5))
    for x in (-wd / 2 - .5, wd / 2 + .44): k.tube((x, 0, 0), (x + .07, 0, 0), .1, .1, 8, IRON, (.8, .8, .85))

def water(k, x0, x1, y0, y1, z, seed=3, foam=()):
    """flat water with streaks of light; foam = (x, y, radius) where it breaks"""
    R = random.Random(seed); n = max(1, round((y1 - y0) / 1.2))
    for i in range(n):
        a, c = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        k.sw([V((x0, a, z)), V((x1, a, z)), V((x1, c, z)), V((x0, c, z))], "grey", (.66, .92, 1.0))
    if k.far: return
    for _ in range(int((x1 - x0) * (y1 - y0) * 3)):
        x, y = R.uniform(x0 + .1, x1 - .1), R.uniform(y0 + .1, y1 - .4); w, l = R.uniform(.02, .06), R.uniform(.2, .6); c = R.choice(("teal", "teal", "blue", "linen", "white"))
        k.sw([V((x, y, z + .006)), V((x + w, y, z + .006)), V((x + w, y + l, z + .006)), V((x, y + l, z + .006))], c, (.95, 1.0, 1.0))
    for fx, fy, r in foam:
        for _ in range(int(130 * r * r) + 20):
            x, y = fx + R.gauss(0, r * .5), fy + R.gauss(0, r * .6); s = R.uniform(.03, .11); h = max(0, .55 - math.hypot(x - fx, y - fy) * .6) * R.random()
            k.sw([V((x - s, y, z + .02 + h)), V((x, y - s, z + .02 + h)), V((x + s, y, z + .03 + h)), V((x, y + s, z + .03 + h))], R.choice(("white", "white", "linen")))

def stream_wall(b, p, q, h, th=.42, seed=4, hull=True):
    """a bank wall of rough blocks"""
    k = b.k; p, q = V((*p, 0)), V((*q, 0)); d = q - p; L = d.length; ang = math.degrees(math.atan2(d.y, d.x))
    with b.at(p.x, p.y, 0, ang):
        if hull: b.H.box(0, -th / 2, -1.6, L, th / 2, max(h, .5))
        k.box((L / 2, 0, h / 2 - .1), (L - .02, th - .06, h + .2), PLASTER, (.52, .50, .46), skip="z")
        if k.far: return
        for i, (a, c) in enumerate((((0, -th / 2 + .02), (L, -th / 2 + .02)), ((L, th / 2 - .02), (0, th / 2 - .02)), ((L, -th / 2), (L, th / 2)), ((0, th / 2), (0, -th / 2)))):
            F = Face(k, a, c); k.faces.remove(F); blocks(F, -.15, h - .1, STONE, (.2, .3), (.3, .6), seed=seed + i, holes=[], rough=1.6, o=.02)
        R = random.Random(seed); u = 0
        while u < L - .05:
            w = min(R.uniform(.35, .7), L - u); k.box((u + w / 2, 0, h - .03 + R.uniform(-.015, .02)), (w - .03, th + .1 + R.uniform(-.04, .04), .14), PLASTER, mul(R.choice(STONE), 1.08)); u += w

def flume(b, x, y0, y1, z, w=.72, seed=6):
    """the wooden trough on trestles that brings the water over the wheel, from y1 (far) down to y0"""
    k = b.k; R = random.Random(seed); L = y1 - y0; n = max(1, round(L / 1.9))
    if k.far:
        k.box((x, (y0 + y1) / 2, z + .14), (w + .14, L, .4), PLANK, (.66, .60, .54))
        for yy in (y0 + 2.0, (y0 + y1) / 2 + 1.0, y1 - .3): k.box((x, yy, z / 2 - .1), (.9, .14, z + .1), BEAM, TIM); b.H.box(x - .75, yy - .12, 0, x + .75, yy + .12, 1.15)
        return
    for i in range(n):
        a, c = y0 + L * i / n, y0 + L * (i + 1) / n
        k.box((x, (a + c) / 2, z), (w, c - a - .01, .09), PLANK, mul((.9, .76, .6), R.uniform(.85, 1.05)))
        for s in (-1, 1):
            for j in range(2): k.box((x + s * (w / 2 + .03), (a + c) / 2, z + .14 + j * .17), (.08, c - a - .012, .155), PLANK, mul((.88, .74, .58), R.uniform(.82, 1.05)))
    for i in range(n + 1):
        yy = y0 + .12 + (L - .24) * i / n
        if not k.far:
            for s in (-1, 1): k.box((x + s * (w / 2 + .1), yy, z + .2), (.1, .12, .56), BEAM, TIM)
            k.box((x, yy, z + .5), (w + .34, .09, .09), BEAM, TIM) if i % 2 else None
        k.box((x, yy, z - .1), (w + .46, .14, .14), BEAM, TIM)
        if yy > y0 + 1.2:
            for s in (-1, 1): k.beam((x + s * (w / 2 + .12), yy, z - .12), (x + s * (w / 2 + .28), yy, -.2), .15, .15, (0, -1, 0), BEAM, TIM)
            if not k.far: k.beam((x - w / 2 - .2, yy - .02, z - 1.4), (x + w / 2 + .14, yy - .02, z - .2), .1, .08, (0, -1, 0), BEAM, TIM)
            b.H.box(x - .75, yy - .12, 0, x + .75, yy + .12, 1.15)
    if not k.far: k.beam((x - w / 2 - .08, y0 + .1, z - .14), (x - w / 2 - .08, y1, z - .14), .12, .1, (-1, 0, 0), BEAM, TIM)
    water(k, x - w / 2 + .02, x + w / 2 - .02, y0, y1, z + .17, seed)
    if k.far: return
    # the water leaping onto the wheel
    pts = [(y0, z + .16), (y0 - .28, z - .02), (y0 - .5, z - .4), (y0 - .62, z - .95), (y0 - .68, z - 1.6)]
    for (ya, za), (yb, zb) in zip(pts, pts[1:]):
        for j in range(5):
            xa = x - w / 2 + .05 + j * (w - .1) / 5; c = ("white", "linen", "teal", "linen", "teal")[j]
            Q = [V((xa, ya, za)), V((xa + (w - .1) / 5 - .025, ya, za)), V((xa + (w - .1) / 5 - .03, yb, zb)), V((xa + .01, yb, zb))]; k.sw(Q, c); k.sw(Q[::-1], c)

def leanto(b, x0, x1, y0, y1, zw, ze, seed=8):
    """a tiled roof on posts against the wall at x0, falling to x1"""
    k = b.k
    for y in (y0 + .15, y1 - .15):
        k.box((x1 - .2, y, ze / 2 - .1), (.19, .19, ze), BEAM, TIM); b.H.box(x1 - .3, y - .1, 0, x1 - .1, y + .1, 2.0)
        if not k.far: k.beam((x1 - .2, y, ze - .7), (x1 - .75, y, ze - .08), .12, .12, (0, 1, 0), BEAM, TIM); k.beam((x0, y, zw - .08), (x1, y, ze - .08), .13, .15, (0, -1, 0), BEAM, TIM)
    k.beam((x1 - .2, y0, ze - .02), (x1 - .2, y1, ze - .02), .16, .18, (1, 0, 0), BEAM, TIM)
    clay(k, (x1 + .2, y0 - .15, ze - .02), (x1 + .2, y1 + .15, ze - .02), (x0, y0 - .15, zw), (x0, y1 + .15, zw), seed=seed, under=(1.2, 0, 1), tw=.28, ch=.34)

# ------------------------------------------------------------------ the manor
def step_gable(b, x, n, D, H, sl, bands, top, th=.46, seed=11, pal=ASHLAR):
    """a crow-stepped gable standing across the end of the roof; bands = [(outer |y|, inner |y|, z of the step)], n = which way is outside (+1 / -1)"""
    k = b.k; xc = x - n * th / 2
    spans = []
    for a, c, z in bands: spans += [(-a, -c, z), (c, a, z)]
    spans.append((-top[0], top[0], top[1]))
    for y0, y1, z in spans:
        k.box((xc, (y0 + y1) / 2, (H + z) / 2), (th - .03, y1 - y0, z - H), PLASTER, (.62, .59, .53) if not k.far else pal[0], skip="z")
        k.box((xc, (y0 + y1) / 2, z + .08), (th + .18, y1 - y0 + .14, .17), PLASTER, QUOIN) if not k.far else None
        if not k.far:
            k.box((xc, (y0 + y1) / 2, z + .2), (th + .06, y1 - y0 + .02, .08), PLASTER, mul(QUOIN, .92))
            for s, (p, q) in enumerate((((x, y0), (x, y1)) if n > 0 else ((x, y1), (x, y0)), ((x - n * th, y1), (x - n * th, y0)) if n > 0 else ((x - n * th, y0), (x - n * th, y1)))):
                F = Face(k, p, q); k.faces.remove(F)
                blocks(F, H if s == 0 else max(H, z - 2.2), z, pal, (.3, .38), (.4, .8), seed=seed + s + int(z * 3), holes=[], rough=.4, o=.012)

def arch_surround(b, F, u, z, w, h, rise=.8, tint=QUOIN):
    """a pointed arch of cut stones round a door: the leaf is square below, the tympanum is closed with wood"""
    k = b.k
    if k.far: return
    z1 = z + h; spring = z1 - .12
    for e in (-1, 1):
        zz = z; i = 0
        while zz < spring - .05:
            hh = min(.38, spring - zz); ww = .36 if i % 2 else .26
            F.box(u + e * (w / 2 + ww / 2 - .02), zz + hh / 2, 0, ww, hh - .025, .13 if i % 2 else .11, PLASTER, mul(tint, k.rnd(.93, 1.05)), "Y"); zz += hh; i += 1
    n = 6
    def arc(e, t, off):      # e side, t 0..1 from the spring to the point
        a = t * 1.0
        x = (w / 2 + off) * (1 - a ** 1.6); y = spring + (rise + off * 1.3) * math.sin(a * 1.5708) ** .95
        return (u + e * x, y)
    for e in (-1, 1):
        for i in range(n):
            a, c = i / n, (i + 1) / n
            q = [arc(e, a, 0), arc(e, a, .42), arc(e, c, .42), arc(e, c, 0)]
            if e < 0: q = q[::-1]
            F.tri(q, PLASTER, mul(tint, k.rnd(.9, 1.04)), o=.1)
            F.tri([arc(e, a, .42), arc(e, a, .49), arc(e, c, .49), arc(e, c, .42)][::e], PLASTER, (.38, .35, .30), o=.102)
            F.tri([arc(e, a, 0), arc(e, c, 0), (u, spring)] if e > 0 else [arc(e, c, 0), arc(e, a, 0), (u, spring)], PLANK, (.66, .52, .40), o=.05)
    for e in (-1, 1): beam(F, u, spring, u + e * w * .26, spring + rise * .62, .07, .05, .05, (.75, .62, .5))
    beam(F, u, spring, u, spring + rise * .88, .08, .05, .05, (.75, .62, .5))
    F.box(u, z1 + .02, 0, w + .1, .14, .14, BEAM, (.8, .68, .55), "Y")

def stone_frame(b, F, u, z, w, h, lights=4, arched=True, tint=QUOIN):
    """the carved stone round a window with its mullions; round-headed lights"""
    k = b.k
    if k.far: return
    for e in (-1, 1): F.box(u + e * (w / 2 + .09), z + h / 2, 0, .2, h + .1, .12, PLASTER, tint, "Y")
    F.box(u, z + h + .12, 0, w + .42, .22, .15, PLASTER, tint, "Y"); F.box(u, z + h + .27, 0, w + .56, .09, .2, PLASTER, mul(tint, .94), "Y")
    F.box(u, z - .09, 0, w + .44, .17, .2, PLASTER, tint, "Y")
    lw = w / lights
    for i in range(1, lights): F.box(u - w / 2 + lw * i, z + h / 2, -.1, .11, h, .12, PLASTER, tint, "Y")
    if arched:
        for i in range(lights):
            a = u - w / 2 + lw * i; top = z + h
            F.tri([(a, top - .22), (a + lw * .5, top - .04), (a + lw * .5, top), (a, top)], PLASTER, tint, o=-.04)
            F.tri([(a + lw * .5, top - .04), (a + lw, top - .22), (a + lw, top), (a + lw * .5, top)], PLASTER, tint, o=-.04)

def flower_box(b, x, y, L=1.6, d=.5, seed=2, hull=True, h=.34, cols=("red", "pink", "purple", "amber", "white"), turn=0, leafy=1.0):
    k = b.k; R = random.Random(seed)
    with b.at(x, y, 0, turn):
        if hull: b.H.box(-L / 2, -d / 2, 0, L / 2, d / 2, .5)
        for s in (-1, 1):
            k.box((0, s * (d / 2 - .04), h / 2), (L, .08, h), PLANK, (.96, .70, .50)); k.box((s * (L / 2 - .04), 0, h / 2), (.08, d - .16, h), PLANK, (.90, .66, .48))
        k.box((0, 0, h - .08), (L - .14, d - .14, .04), PLANK, (.50, .38, .28))
        if k.far: return
        for i in range(int(L * 9 * leafy)):
            px, py = R.uniform(-L / 2 + .1, L / 2 - .1), R.uniform(-d / 2 + .08, d / 2 - .08)
            k.leafs((px, py, h + R.uniform(-.02, .14)), (R.uniform(-.5, .5), R.uniform(-.8, .2), 1), R.uniform(.11, .18), 1, (1.0, 1.0, .9))
        c = R.choice(cols)
        for i in range(int(L * 9)):
            px, py, pz = R.uniform(-L / 2 + .1, L / 2 - .1), R.uniform(-d / 2 + .04, d / 2 - .08), h + R.uniform(.1, .24); s = R.uniform(.022, .04)
            if R.random() < .25: c = R.choice(cols)
            k.sw([V((px - s, py, pz)), V((px, py - s, pz + .01)), V((px + s, py, pz)), V((px, py + s, pz + .02))], c)

def topiary(b, x, y, r=.38, s=1.0):
    k = b.k
    from inside import lathe
    b.H.box(x - .25, y - .25, 0, x + .25, y + .25, 1.15)
    if k.far:
        k.box((x, y, .6), (.5, .5, 1.2), LEAF, (.9, .9, .8)); return
    lathe(k, x, y, 0, [(.02, .01), (.2 * s, 0), (.31 * s, .46 * s), (.36 * s, .49 * s), (.36 * s, .57 * s), (.27 * s, .57 * s), (.0, .5 * s)], 12, sw="terra")
    k.tube((x, y, .5 * s), (x, y, .85 * s), .05, .045, 6, BEAM, TIM)
    ball(k, (x, y, .9 * s + r * .7), r, r * 1.05)

def ball(k, c, rx, rz, seed=4, tint=(1.0, 1.02, .9), n=None):
    """a clipped or wild crown of leaves: a dark heart and leaves all over it"""
    R = random.Random(seed + int(c[0] * 17) + int(c[1] * 5)); c = V(c)
    for j in range(3):
        a0, a1 = -1.2 + j * .8, -1.2 + (j + 1) * .8
        for i in range(8):
            t0, t1 = i * .785, (i + 1) * .785
            P = lambda t, a: c + V((math.cos(t) * math.cos(a) * rx * .72, math.sin(t) * math.cos(a) * rx * .72, math.sin(a) * rz * .72))
            k.quad(P(t0, a0), P(t1, a0), P(t1, a1), P(t0, a1), LEAF, mul(tint, .62))
    for i in range(n or int(60 * rx * rz / .16)):
        t, z = R.uniform(0, 6.283), R.uniform(-.95, .97); q = math.sqrt(1 - z * z); d = V((math.cos(t) * q, math.sin(t) * q, z))
        f = .8 + .22 * max(0, d.z)
        k.leafs(c + V((d.x * rx, d.y * rx, d.z * rz)), tuple(d + Z * .35), R.uniform(.11, .17), 1, mul(tint, f))

def cypress(b, x, y, h=2.8, r=.45):
    k = b.k; b.H.box(x - .3, y - .3, 0, x + .3, y + .3, 1.6)
    k.tube((x, y, 0), (x, y, .5), .08, .07, 6, BEAM, TIM)
    for i in range(5 if not k.far else 2):
        t = i / (4 if not k.far else 1); ball(k, (x, y, .75 + t * (h - 1.15)), r * (1 - .72 * t), r * 1.1 * (1 - .15 * t), seed=i, tint=(.70, .80, .62), n=48 if not k.far else 8)

def shrub(b, x, y, r=.5, z=.0, flower=None, seed=1):
    k = b.k
    if k.far: return
    ball(k, (x, y, z + r * .65), r, r * .72, seed=seed, n=int(70 * r))
    if flower:
        R = random.Random(seed)
        for i in range(int(30 * r)):
            t, e = R.uniform(0, 6.283), R.uniform(0, 1.4); p = V((x + math.cos(t) * math.cos(e) * r * 1.02, y + math.sin(t) * math.cos(e) * r * 1.02, z + r * .65 + math.sin(e) * r * .76)); s = .035
            k.sw([p + V((-s, 0, 0)), p + V((0, -s, .01)), p + V((s, 0, 0)), p + V((0, s, .02))], flower)

def garden_wall(b, p, q, h=1.05, th=.36, seed=13):
    """a low wall of squared stones with a coping"""
    k = b.k; p, q = V((*p, 0)), V((*q, 0)); d = q - p; L = d.length; ang = math.degrees(math.atan2(d.y, d.x))
    with b.at(p.x, p.y, 0, ang):
        b.H.box(0, -th / 2, -1.6, L, th / 2, 1.2)
        k.box((L / 2, 0, h / 2 - .2), (L, th - .03, h + .4), PLASTER, (.60, .57, .51) if not k.far else ASHLAR[1], skip="z")
        k.box((L / 2, 0, h + .06), (L + .06, th + .14, .13), PLASTER, mul(QUOIN, .98))
        if k.far: return
        for i, (a, c) in enumerate((((0, -th / 2), (L, -th / 2)), ((L, th / 2), (0, th / 2)))):
            F = Face(k, a, c); k.faces.remove(F); blocks(F, 0, h, ASHLAR, (.3, .38), (.45, .85), seed=seed + i, holes=[], rough=.5)

def pillar(b, x, y, h=1.6, a=.58, seed=17):
    """a gate pillar: squared stones, a cap, a ball"""
    k = b.k; b.H.box(x - a / 2, y - a / 2, -1.6, x + a / 2, y + a / 2, h)
    k.box((x, y, h / 2 - .1), (a - .02, a - .02, h + .2), PLASTER, (.60, .57, .51) if not k.far else ASHLAR[1], skip="z")
    k.box((x, y, h + .09), (a + .18, a + .18, .18), PLASTER, QUOIN)
    if k.far: return
    ins.lathe(k, x, y, h + .18, [(.1, 0), (.12, .07), (.06, .12), (.17, .18), (.23, .3), (.21, .42), (.12, .5), (0.0, .53)], 10, cell=PLASTER, tint=QUOIN)
    C = [((x - a / 2, y - a / 2), (x + a / 2, y - a / 2)), ((x + a / 2, y - a / 2), (x + a / 2, y + a / 2)), ((x + a / 2, y + a / 2), (x - a / 2, y + a / 2)), ((x - a / 2, y + a / 2), (x - a / 2, y - a / 2))]
    for i, (p, q) in enumerate(C):
        F = Face(k, p, q); k.faces.remove(F); blocks(F, 0, h, ASHLAR, (.3, .36), (.5, .7), seed=seed + i, holes=[], rough=.4)

def iron_leaf(b, x, y, turn, w=1.0, h=1.75):
    """one leaf of an iron gate, hinged at x, y and running along its own x"""
    k = b.k; dark = (.42, .42, .48)
    with b.at(x, y, 0, turn):
        b.H.box(0, -.04, 0, w, .04, 1.2)
        if k.far: k.box((w / 2, 0, .8), (w, .05, 1.4), IRON, dark); return
        n = 7
        top = lambda t: h - .34 * (1 - t) ** 2
        for i in range(n):
            t = i / (n - 1); px = .05 + (w - .1) * t; z1 = top(t)
            k.box((px, 0, (z1 + .1) / 2), (.035, .035, z1 - .1), IRON, dark)
            if not k.far: ins.lathe(k, px, 0, z1, [(.018, 0), (.045, .05), (0.0, .16)], 6, cell=IRON, tint=dark)
        for zz in (.22, .42, 1.22):
            k.box((w / 2, 0, zz), (w, .05, .05), IRON, dark)
        if k.far: return
        for i in range(n - 1):
            a, c = .05 + (w - .1) * i / (n - 1), .05 + (w - .1) * (i + 1) / (n - 1)
            k.tube((a, 0, top(i / (n - 1)) - .16), (c, 0, top((i + 1) / (n - 1)) - .16), .02, .02, 4, IRON, dark, cap=False)
            if i % 2 == 0:
                for j in range(8):
                    u, v = 6.283 * j / 8, 6.283 * (j + 1) / 8
                    k.tube(((a + c) / 2 + .07 * math.cos(u), 0, 1.0 + .09 * math.sin(u)), ((a + c) / 2 + .07 * math.cos(v), 0, 1.0 + .09 * math.sin(v)), .014, .014, 4, IRON, dark, cap=False)

def roofed_well(b, x, y, turn=0):
    k = b.k
    with b.at(x, y, 0, turn):
        b.H.box(-.8, -.8, 0, .8, .8, 1.2)
        n = 14
        P = lambda a, r, z: V((r * math.cos(a), r * math.sin(a), z))
        k.sw([P(6.283 * i / n, .55, .55) for i in range(n)], "night", (.8, .9, 1.0))
        R = random.Random(21)
        for row in range(3):
            z0, z1 = row * .24, (row + 1) * .24
            for i in range(n):
                a, c = 6.283 * (i + .5 * (row % 2)) / n + .012, 6.283 * (i + 1 + .5 * (row % 2)) / n - .012; t = mul(R.choice(ASHLAR), R.uniform(.9, 1.06))
                k.quad(P(a, .78, z0 + .012), P(c, .78, z0 + .012), P(c, .78, z1 - .012), P(a, .78, z1 - .012), PLASTER, t)
        for i in range(n):
            a, c = 6.283 * i / n, 6.283 * (i + 1) / n
            k.quad(P(a, .76, 0), P(c, .76, 0), P(c, .76, .72), P(a, .76, .72), PLASTER, (.55, .52, .47))
            k.quad(P(a, .58, .72), P(a, .84, .72), P(c, .84, .72), P(c, .58, .72), PLASTER, QUOIN)
            k.quad(P(a, .84, .64), P(c, .84, .64), P(c, .84, .72), P(a, .84, .72), PLASTER, mul(QUOIN, .85))
            k.quad(P(c, .58, .5), P(a, .58, .5), P(a, .58, .72), P(c, .58, .72), PLASTER, (.55, .53, .48))
        for s in (-1, 1):
            k.box((s * .7, 0, 1.35), (.14, .14, 1.5), BEAM, TIM)
            if not k.far:
                for t in (-1, 1): k.beam((s * .7, t * .38, 1.74), (s * .7, 0, 1.4), .08, .08, (s, 0, 0), BEAM, TIM)
        k.box((0, 0, 2.07), (1.62, .12, .12), BEAM, TIM)
        if not k.far:
            k.tube((-.6, 0, 1.72), (.6, 0, 1.72), .07, .07, 8, PLANK, (.85, .7, .55)); k.tube((0, 0, 1.72), (0, 0, 1.22), .012, .012, 4, SWATCH, sw="tan", cap=False); bucket(k, 0, 0, .9, .17)
        for s in (-1, 1):
            a, c = (-.98 * s, -.72 * s, 2.02), (.98 * s, -.72 * s, 2.02); r0, r1 = (-.98 * s, 0, 2.62), (.98 * s, 0, 2.62)
            slate(k, a, c, r0, r1, seed=31 + s, tw=.24, ch=.26, under=(.6, 0, 1))
            for xx in (-.98, .98): k.beam((xx, -.72 * s, 2.0), (xx, 0, 2.6), .12, .07, (1 if xx > 0 else -1, 0, 0), BEAM, TIM)
        for xx in (-.7, .7): k.poly(V((xx, 0, 0)), V((0, 1, 0)), Z, [(-.55, 2.08), (.55, 2.08), (0, 2.56)], PLANK, (.8, .66, .52)) ; k.poly(V((xx, 0, 0)), V((0, -1, 0)), Z, [(-.55, 2.08), (.55, 2.08), (0, 2.56)], PLANK, (.8, .66, .52))
        ridge_stones(k, (-1.0, 0, 2.64), (1.0, 0, 2.64), PLASTER, tint=mul(SLATE_T, .85), r=.08)
