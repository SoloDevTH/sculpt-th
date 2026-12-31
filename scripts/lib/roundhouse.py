"""What the houses of set T6 share: round mud and reed walls, cones of thatch, painted bands, yard walls, granaries, pots, and the things in the rooms.
Axes: x right, y back, z up, front to -y.  Angles of a round wall: degrees from the front, to the right."""
import sys, math, random
from dz import *
from build import T
import light
from extras import jar
THM = "cfaa6a"      # the middle colour of the painted straw
TH = lambda h: light.tint(h, THM, up=1)      # a tint that turns the roof's straw into h
TW = lambda h: light.tint(h, THM)            # the same for straw on a wall or a thing
RM = 8               # the atlas cell of straw seen on a roof
ROOFC = 7            # packed earth seen from above
SHUT = (.95, .84, .70)

# ------------------------------------------------------------------ round walls
def P(cx, cy, r, a, z): a = math.radians(a); return V((cx + r * math.sin(a), cy - r * math.cos(a), z))
def sides(R, specials, step=26.0):
    """(a0, a1, key) all round; specials = [(angle, chord, key)]"""
    S = sorted(((a % 360, math.degrees(math.asin(min(.98, c / 2 / R))), key) for a, c, key in specials)); out = []
    for i, (a, h, key) in enumerate(S):
        out.append((a - h, a + h, key)); b_, h2, _ = S[(i + 1) % len(S)]; g0 = a + h; g1 = b_ - h2 + (360 if i == len(S) - 1 else 0)
        n = max(1, math.ceil((g1 - g0) / step))
        for j in range(n): out.append((g0 + (g1 - g0) * j / n, g0 + (g1 - g0) * (j + 1) / n, None))
    return out
def ring(b, cx, cy, R, z1, specials, ops, cell=PLASTER, tint=(1, 1, 1), z0=0.0, step=26.0):
    """the wall of a round hut as flat sides; ops[key] = list of openings without u (they sit in the middle of their side).  Returns {key: Face}, [(a0, a1, key)]"""
    S = sides(R, specials, step); n = len(S); out = {}; faces = []
    for i, (a0, a1, key) in enumerate(S):
        d = a1 - a0; dp = S[i - 1][1] - S[i - 1][0]; dn = S[(i + 1) % n][1] - S[(i + 1) % n][0]
        t0 = T * math.tan(math.radians((dp + d) / 4)); t1 = T * math.tan(math.radians((d + dn) / 4))
        p, q = P(cx, cy, R, a0, 0), P(cx, cy, R, a1, 0); L = (q - p).length
        O = [(o[0], L / 2, *o[1:]) for o in ops.get(key, [])]
        F = b.wall((p.x, p.y), (q.x, q.y), z0, z1, cell, O, trim=(t0, t1), tint=tint, low=-.6, zin=F0); faces.append(F)
        if key: out[key] = F
    return out, S
def band(b, cx, cy, prof, skip=(), cell=PLASTER, tint=(1, 1, 1), jit=.03, seed=4, step=15.0):
    """a ring of clay round the foot: prof = [(radius, z), ..] from the ground up; skip = [(a0, a1)] left open for doors"""
    k = b.k; R_ = random.Random(seed); n = int(360 / step)
    if k.far: return
    J = [R_.uniform(-jit, jit) for _ in range(n)]
    for i in range(n):
        a0, a1 = 360 * i / n, 360 * (i + 1) / n; spans = [(a0, a1)]
        for s0, s1 in skip:
            new = []
            for u, v in spans:
                for off in (-360, 0, 360):
                    lo, hi = s0 + off, s1 + off
                    if hi > u and lo < v:
                        if lo > u: new.append((u, lo))
                        u = hi
                if v - u > .5: new.append((u, v))
            spans = new
        for u, v in spans:
            j0, j1 = J[i], J[(i + 1) % n]; t = tuple(x * (.95 + .1 * ((i * 7) % 5) / 4) for x in tint)
            for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
                k.quad(P(cx, cy, r0 + j0, u, z0), P(cx, cy, r0 + j1, v, z0), P(cx, cy, r1 + j1, v, z1), P(cx, cy, r1 + j0, u, z1), cell, t)
            for e, s in ((u, -1), (v, 1)):      # closed ends beside a door
                if any(abs((e - x + 180) % 360 - 180) < .1 for sp in skip for x in sp):
                    q = [P(cx, cy, r, e, z) for r, z in prof] + [P(cx, cy, prof[-1][0] - .3, e, prof[0][1])]
                    k.poly(q[0], (P(cx, cy, 1, e, 0) - V((cx, cy, 0))), Z, [((p - q[0]).dot(P(cx, cy, 1, e, 0) - V((cx, cy, 0))), (p - q[0]).z) for p in (q if s < 0 else q[::-1])], cell, t) if False else k.raw(q if s < 0 else q[::-1], cell, [(.1, .1)] * len(q), t)
def disc(b, cx, cy, R, z, cell=CREAM, tint=(1, 1, 1), n=16):
    """a round floor, drawn in the form with rooms, solid in every one"""
    k = b.k; pts = [P(cx, cy, R, 360 * i / n, z) for i in range(n)]
    if b.inside: k.poly((cx, cy, z), (1, 0, 0), (0, 1, 0), [(p.x - cx, p.y - cy) for p in pts], cell, tint)
    for i in range(0, n, 2): b.H.quad((cx, cy, z), tuple(pts[i]), tuple(pts[(i + 1) % n]), tuple(pts[(i + 2) % n]))
def lid_round(b, cx, cy, R, z, n=12):
    for i in range(0, n, 2): b.H.quad((cx, cy, z), tuple(P(cx, cy, R, 360 * (i + 2) / n, z)), tuple(P(cx, cy, R, 360 * (i + 1) / n, z)), tuple(P(cx, cy, R, 360 * i / n, z)))

# ------------------------------------------------------------------ thatch
def cone(b, cx, cy, ze, Re, za, tiers=4, n=40, col="d6ae6c", holes=(), grey=None, seed=3, knot=True, hull=True, inner=True, bulge=.10, blades=True, wall=None):
    """a roof of straw in steps, ragged at every edge.  holes = [(a0, a1, f0, f1)] (f = share of the height): the straw is gone, the poles show.  grey = [(a0, a1, f0, f1, hex)] old patches"""
    k = b.k; R_ = random.Random(seed); base = TH(col); H = za - ze
    r = lambda f: max(.16, Re * (1 - f) * (1 + bulge * math.sin(math.pi * f)))
    zz = lambda f: ze + H * f
    inh = lambda a, f, L, j=0.0: any((a - h[0] - j * 25) % 360 < (h[1] - h[0]) and h[2] + j * .06 < f < h[3] + j * .06 for h in L)
    if k.far:
        m = 12
        for i in range(m):
            a0, a1 = 360 * i / m, 360 * (i + 1) / m
            for f0, f1 in ((0, .5), (.5, 1)):
                if holes and inh((a0 + a1) / 2, (f0 + f1) / 2, holes): k.quad(P(cx, cy, r(f0) - .05, a0, zz(f0)), P(cx, cy, r(f0) - .05, a1, zz(f0)), P(cx, cy, r(f1) - .05, a1, zz(f1)), P(cx, cy, r(f1) - .05, a0, zz(f1)), RM, tuple(.4 * v for v in base)); continue
                k.quad(P(cx, cy, r(f0) + (.1 if f0 else 0), a0, zz(f0)), P(cx, cy, r(f0) + (.1 if f0 else 0), a1, zz(f0)), P(cx, cy, r(f1), a1, zz(f1)), P(cx, cy, r(f1), a0, zz(f1)), RM, tuple(v * (1.04 if i % 2 else .94) for v in base))
        if inner: k.quad(P(cx, cy, Re - .1, 0, ze - .02), P(cx, cy, Re - .1, 270, ze - .02), P(cx, cy, Re - .1, 180, ze - .02), P(cx, cy, Re - .1, 90, ze - .02), RM, tuple(.3 * v for v in base))
        if knot: k.tube((cx, cy, za - .15), (cx, cy, za + .5), .22, .3, 6, RM, base)
    else:
        for t in range(tiers):
            f0 = max(0.0, t / tiers - (.035 if t else 0)); f1 = (t + 1) / tiers; lip = .15 if t else .03
            J = [R_.uniform(-.09, .04) for _ in range(n)]; Jr = [R_.uniform(-.035, .045) for _ in range(n)]
            off = (t * 4.7) % (360 / n)
            for i in range(n):
                a0, a1 = 360 * i / n + off, 360 * (i + 1) / n + off; am = (a0 + a1) / 2; j = R_.uniform(-1, 1)
                f_ = R_.uniform(.9, 1.08); c = tuple(v * f_ for v in base)
                if grey:
                    for g in grey:
                        if inh(am, (f0 + f1) / 2, [g[:4]], j * .6): c = tuple(v * f_ for v in TH(g[4]))
                u0 = R_.uniform(0, .6); du = min(.38, 6.2832 * r(f0) / n / 2)
                for s in range(3):
                    ga, gb = f0 + (f1 - f0) * s / 3, f0 + (f1 - f0) * (s + 1) / 3
                    if holes and inh(am, (ga + gb) / 2, holes, j):
                        if not b.inside: k.quad(P(cx, cy, r(ga) - .06, a0, zz(ga)), P(cx, cy, r(ga) - .06, a1, zz(ga)), P(cx, cy, r(gb) - .06, a1, zz(gb)), P(cx, cy, r(gb) - .06, a0, zz(gb)), RM, tuple(.16 * v for v in base))      # dark under the hole
                        continue
                    ra = r(ga) + lip * (1 - s / 3); rb = r(gb) + lip * (1 - (s + 1) / 3)
                    za0 = zz(ga) + (J[i] if s == 0 else 0); za1 = zz(ga) + (J[(i + 1) % n] if s == 0 else 0)
                    q = [P(cx, cy, ra + (Jr[i] if s == 0 else 0), a0, za0), P(cx, cy, ra + (Jr[(i + 1) % n] if s == 0 else 0), a1, za1), P(cx, cy, rb, a1, zz(gb) + .012), P(cx, cy, rb, a0, zz(gb) + .012)]
                    v0, v1 = s * .3 + .03, s * .3 + .33
                    k.raw(q, RM, [(u0, v0), (u0 + du, v0), (u0 + du, v1), (u0, v1)], c)
                if holes and inh(am, f0 + .02, holes, j): continue
                lo0 = P(cx, cy, r(f0) + lip + Jr[i], a0, zz(f0) + J[i]); lo1 = P(cx, cy, r(f0) + lip + Jr[(i + 1) % n], a1, zz(f0) + J[(i + 1) % n])
                k.raw([lo1, lo0, P(cx, cy, r(f0) - .06, a0, zz(f0) + .02), P(cx, cy, r(f0) - .06, a1, zz(f0) + .02)], RM, [(.1, .1), (.3, .1), (.3, .2), (.1, .2)], tuple(.5 * v for v in c))
                for m in range(3):      # the ragged ends
                    w0, w1 = m / 3, (m + 1) / 3; p0, p1 = lo0.lerp(lo1, w0), lo0.lerp(lo1, w1); tip = p0.lerp(p1, R_.uniform(.3, .7)) + V((math.sin(math.radians(am)), -math.cos(math.radians(am)), 0)) * R_.uniform(.0, .07) - Z * R_.uniform(.07, .24)
                    k.raw([p0, tip, p1], RM, [(u0 + w0 * du, .25), (u0 + (w0 + w1) / 2 * du, .05), (u0 + w1 * du, .25)], tuple(v * R_.uniform(.86, 1.08) for v in c))
                if blades:
                    for m in range(2):      # loose straws lying on top, lighter and darker
                        a = R_.uniform(a0, a1); g = R_.uniform(f0 + (f1 - f0) * .25, f1 - .01); g0 = max(f0, g - R_.uniform(.5, .85) * (f1 - f0))
                        if holes and inh(a, g, holes): continue
                        l = lambda q: lip * max(0, 1 - (q - f0) / (f1 - f0))
                        w = .045 / max(.5, r(g0)) * 57.3; tone_ = (1.22, 1.16, 1.02) if m == 0 else (.74, .7, .66)
                        k.raw([P(cx, cy, r(g0) + l(g0) + .025, a - w / 2, zz(g0)), P(cx, cy, r(g0) + l(g0) + .025, a + w / 2, zz(g0)), P(cx, cy, r(g) + l(g) + .02, a, zz(g))], RM, [(.2, .2), (.25, .2), (.22, .6)], tuple(min(1, v * q) for v, q in zip(c, tone_)))
        if inner:      # the straw seen from below, the poles
            m = 20; F = (0.0, .2, .45, .72, .985); dark = tuple(.45 * v for v in base)
            for i in range(m):
                a0, a1 = 360 * i / m, 360 * (i + 1) / m
                for f0, f1 in zip(F, F[1:]):
                    if holes and inh((a0 + a1) / 2, (f0 + f1) / 2, holes): continue
                    q = [P(cx, cy, r(f0) - .1, a0, zz(f0) - .03), P(cx, cy, r(f1) - .1, a0, zz(f1) - .05), P(cx, cy, r(f1) - .1, a1, zz(f1) - .05), P(cx, cy, r(f0) - .1, a1, zz(f0) - .03)]
                    k.raw(q, RM, [(.1, .1), (.1, .6), (.4, .6), (.4, .1)], dark)
            if b.inside or holes:
                for i in range(14):
                    a = 360 * i / 14 + 6
                    for f0, f1 in zip(F, F[1:]): k.tube(P(cx, cy, r(f0) - .09, a, zz(f0) - .02), P(cx, cy, r(f1) - .09, a, zz(f1) - .02), .045, .04, 4, BEAM, (1, .92, .8), cap=False)
                for f in (.06, .2, .36, .52, .68):
                    for i in range(18): k.tube(P(cx, cy, r(f) - .07, 20 * i, zz(f)), P(cx, cy, r(f) - .07, 20 * i + 20, zz(f)), .03, .03, 3, BEAM, (1.2, 1.05, .85), cap=False)
                for h in holes:      # where the straw is gone the net of poles is grey in the sun
                    for a in range(int(h[0]) + 3, int(h[1]), 9): k.tube(P(cx, cy, r(h[2]) - .03, a, zz(h[2])), P(cx, cy, r(h[3]) - .03, a, zz(h[3])), .045, .04, 4, BEAM, (1.9, 1.6, 1.2), cap=False)
                    for j in range(5):
                        f = h[2] + (h[3] - h[2]) * (j + .5) / 5
                        for a in range(int(h[0]), int(h[1]), 12): k.tube(P(cx, cy, r(f) - .005, a, zz(f)), P(cx, cy, r(f) - .005, min(h[1], a + 12), zz(f)), .028, .028, 3, BEAM, (2.1, 1.75, 1.3), cap=False)
        if wall and b.inside:      # nothing of the sky between the wall's head and the straw
            R, z1 = wall; f = 0.0
            while f < .9 and r(f) - .1 > R - .05: f += .01
            for i in range(28):
                a0, a1 = 360 * i / 28, 360 * (i + 1) / 28; k.quad(P(cx, cy, R - .03, a1, z1 - .08), P(cx, cy, R - .03, a0, z1 - .08), P(cx, cy, R - .12, a0, zz(f) - .02), P(cx, cy, R - .12, a1, zz(f) - .02), RM, tuple(.38 * v for v in base))
        if knot:
            ck = tuple(v * 1.04 for v in base)
            k.tube((cx, cy, za - .35), (cx, cy, za + .08), .34, .15, 10, RM, ck, cap=False)
            for i in range(18):
                a = 20 * i + R_.uniform(-8, 8); e = R_.uniform(.1, .34)
                k.tube(P(cx, cy, .06, a, za), P(cx, cy, e, a, za + R_.uniform(.42, .72)), .045, .012, 3, RM, tuple(v * R_.uniform(.85, 1.12) for v in base))
            for q in (za + .04, za + .16):
                for i in range(10): k.tube(P(cx, cy, .17, 36 * i, q), P(cx, cy, .17, 36 * i + 36, q), .035, .035, 4, BEAM, (1.1, .9, .7), cap=False)
    if hull:
        for i in range(8): b.H.quad(tuple(P(cx, cy, Re, 45 * i, ze)), tuple(P(cx, cy, Re, 45 * i + 45, ze)), tuple(P(cx, cy, .2, 45 * i + 45, za)), tuple(P(cx, cy, .2, 45 * i, za)))

# ------------------------------------------------------------------ pots, bundles, granary, walls of a yard
def pot(k, x, y, z, s=1.0, col="terra", kind=0, deco=True):
    """a fired jar: 0 round with a narrow neck, 1 wide bowl, 2 tall"""
    if k.far:
        if s > .8: k.box((x, y, z + .3 * s), (.45 * s, .45 * s, .6 * s), SWATCH, (1, 1, 1), sw=col, skip="z")
        return
    prof = (((0, .02), (.14, 0), (.27, .14), (.31, .32), (.27, .48), (.14, .56), (.11, .62), (.17, .69), (.12, .7), (.09, .62), (0, .6)),
            ((0, .02), (.17, 0), (.29, .1), (.33, .24), (.31, .3), (.34, .34), (.28, .35), (.25, .28), (0, .22)),
            ((0, .02), (.13, 0), (.22, .2), (.26, .48), (.2, .68), (.13, .76), (.18, .86), (.13, .87), (.1, .78), (0, .74)))[kind]
    lathe(k, x, y, z, [(r * s, h * s) for r, h in prof], 12, sw=col)
    if deco and kind != 1:
        h0, r0 = (.34, .318) if kind == 0 else (.5, .265)
        for i in range(12):
            a, c = i * 30, i * 30 + 30; m = a + 15
            k.sw([P(x, y, r0 * s + .003, a, z + (h0 - .06) * s), P(x, y, r0 * s + .003, c, z + (h0 - .06) * s), P(x, y, r0 * s + .006, m, z + (h0 + .02) * s)], "linen" if col != "clay" else "tan")
def jar_h(b, x, y, z=0.0, s=1.0, col="terra", kind=0):
    pot(b.k, x, y, z, s, col, kind); r = .28 * s; b.H.box(x - r, y - r, z, x + r, y + r, z + max(1.0, .7 * s))
def bundle(k, x, y, z, turn, L=1.6, r=.24, col="d9bb7a", seed=2):
    """reeds tied in two places, lying"""
    R_ = random.Random(seed); a = math.radians(turn); U = V((math.cos(a), math.sin(a), 0)); N = V((-math.sin(a), math.cos(a), 0)); c = V((x, y, z + r))
    if k.far: k.tube(c - U * L / 2, c + U * L / 2, r, r, 5, 23, TW(col)); return
    k.tube(c - U * L * .46, c + U * L * .46, r * .78, r * .78, 9, 23, tuple(.8 * v for v in TW(col)))
    for i in range(46):
        th, q = R_.uniform(0, 6.283), r * math.sqrt(R_.random()) if i > 30 else r * R_.uniform(.8, 1.05); o = N * (q * math.cos(th)) + Z * (q * math.sin(th))
        k.tube(c + o - U * L / 2 * R_.uniform(.92, 1.14), c + o * R_.uniform(.9, 1.15) + U * L / 2 * R_.uniform(.92, 1.14), .022, .014, 3, 23, tuple(v * R_.uniform(.8, 1.1) for v in TW(col)))
    for e in (-.22, .24):
        m = c + U * (L * e)
        for i in range(10):
            a0, a1 = i * .628, i * .628 + .628
            k.tube(m + (N * math.cos(a0) + Z * math.sin(a0)) * r * 1.07, m + (N * math.cos(a1) + Z * math.sin(a1)) * r * 1.07, .025, .025, 4, BEAM, (1.3, 1.1, .8), cap=False)
def sticks(k, x, y, turn, n=9, L=1.3, seed=5, z=0.0):
    """firewood thrown together"""
    if k.far: return
    R_ = random.Random(seed); a = math.radians(turn); U = V((math.cos(a), math.sin(a), 0)); N = V((-math.sin(a), math.cos(a), 0))
    for i in range(n):
        c = V((x, y, z + .06 + .09 * (i // 4))) + N * ((i % 4 - 1.5) * .15 + R_.uniform(-.05, .05)); d = U + N * R_.uniform(-.25, .25)
        k.tube(c - d * L / 2 * R_.uniform(.7, 1.1), c + d * L / 2 * R_.uniform(.7, 1.1) + Z * R_.uniform(-.02, .08), .055, .045, 6, BEAM, tuple((.8 + .4 * R_.random()) * v for v in (1.1, .95, .8)))
def tool(k, x, y, z, dx, dy, kind=0, h=1.5):
    """a tool leaning: foot at x, y; the top comes to x+dx, y+dy (against a wall).  0 hoe, 1 spade, 2 fork, 3 broom"""
    if k.far: return
    a, c = V((x, y, z + .05)), V((x + dx, y + dy, z + h)); U = V((-dy, dx, 0)); U = U.normalized() if U.length > 1e-4 else V((1, 0, 0))
    k.tube(a, c, .028, .025, 5, BEAM, (1.25, 1.05, .82))
    d = (c - a).normalized()
    if kind == 1:
        q = [a + U * .12 + d * .26, a - U * .12 + d * .26, a - U * .1 + d * .02, a - d * .06, a + U * .1 + d * .02]
        for f in (q, q[::-1]): k.sw(f, "grey")
    elif kind == 2:
        k.tube(a + d * .22 - U * .13, a + d * .22 + U * .13, .022, .022, 4, IRON, (.7, .7, .75))
        for e in (-.12, 0, .12): k.tube(a + d * .22 + U * e, a - d * .08 + U * e, .016, .006, 4, IRON, (.7, .7, .75))
    elif kind == 3:
        for i in range(16): e = (i / 15 - .5) * .34; k.tube(a + d * .34, a - d * .03 + U * e, .014, .008, 3, 23, TW("d9bb7a"))
    else:
        q = [a + d * .06, a + U * .3 - d * .04, a + U * .26 - d * .14, a - d * .03]
        for f in (q, q[::-1]): k.sw(f, "dgrey")
def granary(b, x, y, r=.95, body=1.6, legs=.55, col="d0aa6a", cap="dfbc7a", seed=7, z=0.0, hull=True):
    """a fat basket of grain on stones, under its own hat of straw"""
    k = b.k; R_ = random.Random(seed); z0 = z + legs
    for i in range(5 if not k.far else 3):
        a = 72 * i + 20; p = P(x, y, r * .68, a, 0)
        if k.far: k.box((p.x, p.y, z + legs / 2), (.3, .3, legs), 15, (1, 1, 1), skip="z"); continue
        lathe(k, p.x, p.y, z, [(.19, 0), (.13, legs * .55), (.12, legs * .7), (.24, legs * .78), (.23, legs * .92), (0, legs)], 8, 15, (1, .97, .92))
    for i in range(14 if not k.far else 7):
        n = 14 if not k.far else 7; k.tube(P(x, y, r * .86, 360 * i / n, z0 + .04), P(x, y, r * .86, 360 * i / n + 360 / n, z0 + .04), .07, .07, 5, BEAM, cap=False)
    k.mscale = dict(getattr(k, "mscale", {}), **{}); k.mscale[18] = .36
    m = 20 if not k.far else 7; prof = ((r * .72, 0), (r * .92, body * .18), (r * 1.02, body * .48), (r * .97, body * .72), (r * .78, body * .96), (r * .62, body)) if not k.far else ((r * .72, 0), (r * 1.02, body * .5), (r * .62, body))
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for i in range(m):
            a0, a1 = 360 * i / m, 360 * (i + 1) / m
            k.raw([P(x, y, r0, a0, z0 + h0), P(x, y, r0, a1, z0 + h0), P(x, y, r1, a1, z0 + h1), P(x, y, r1, a0, z0 + h1)], 18, [((i % 4) / 4 + .005, h0 / 1.45 % .5), ((i % 4) / 4 + .245, h0 / 1.45 % .5), ((i % 4) / 4 + .245, h0 / 1.45 % .5 + (h1 - h0) / 1.45), ((i % 4) / 4 + .005, h0 / 1.45 % .5 + (h1 - h0) / 1.45)], TWm(col))
    if not k.far:
        for h, rr in ((body * .16, r * .93), (body * .7, r * .99), (body * .97, r * .76)):
            for i in range(20): k.tube(P(x, y, rr, 18 * i, z0 + h), P(x, y, rr, 18 * i + 18, z0 + h), .028, .028, 4, BEAM, (1.5, 1.25, .85), cap=False)
    cone(b, x, y, z0 + body - .08, r * 1.12, z0 + body + r * .95, tiers=2, n=24 if not k.far else 10, col=cap, seed=seed, hull=False, inner=True, blades=False, bulge=.2)
    if hull: b.H.box(x - r, y - r, z, x + r, y + r, z0 + body)
def TWm(h): return light.tint(h, "d0aa6a")
def mud_wall(b, p, q, h=1.35, th=.34, tint=(1, 1, 1), cap=.12, seed=3, end=True):
    """a low wall of a yard, round on top, a little uneven"""
    k = b.k; R_ = random.Random(seed + int(p[0] * 13 + p[1] * 7)); p3, q3 = V((p[0], p[1], 0)), V((q[0], q[1], 0)); d = q3 - p3; L = d.length; U = d / L; N = V((U.y, -U.x, 0))
    n = max(1, round(L / .9)) if not k.far else 1; hs = [h + R_.uniform(-.05, .05) for _ in range(n + 1)]; w = th / 2
    prof = lambda H: [(w * 1.1, -.4), (w, H), (-w, H), (-w * 1.1, -.4)] if k.far else [(w * 1.18, -.4), (w * 1.05, .35), (w, H - .1), (w * .62, H), (0, H + cap * .4), (-w * .62, H), (-w, H - .1), (-w * 1.05, .35), (-w * 1.18, -.4)]
    for i in range(n):
        a, c = p3 + U * (L * i / n), p3 + U * (L * (i + 1) / n); A, C = prof(hs[i]), prof(hs[i + 1]); f = R_.uniform(.94, 1.06); t = tuple(v * f for v in tint)
        for j in range(len(A) - 1):
            k.quad(a + N * A[j][0] + Z * A[j][1], c + N * C[j][0] + Z * C[j][1], c + N * C[j + 1][0] + Z * C[j + 1][1], a + N * A[j + 1][0] + Z * A[j + 1][1], PLASTER, t)
    for e, H, s in (() if k.far else ((p3, hs[0], -1), (q3, hs[n], 1))):
        pts = [e + N * x + Z * z for x, z in prof(H)]; k.raw(pts if s < 0 else pts[::-1], PLASTER, [(.2, .2)] * len(pts), tint)
    b.H.quad(tuple(p3 + N * w - Z * .5), tuple(q3 + N * w - Z * .5), tuple(q3 + N * w + Z * max(1.15, h)), tuple(p3 + N * w + Z * max(1.15, h)))
    b.H.quad(tuple(q3 - N * w - Z * .5), tuple(p3 - N * w - Z * .5), tuple(p3 - N * w + Z * max(1.15, h)), tuple(q3 - N * w + Z * max(1.15, h)))
    for e in (p3, q3): b.H.quad(tuple(e + N * w), tuple(e - N * w), tuple(e - N * w + Z * max(1.15, h)), tuple(e + N * w + Z * max(1.15, h)))
def pillar(b, x, y, h=1.8, r=.3, tint=(1, 1, 1), n=10, taper=.82, hull=True, cell=PLASTER):
    """a post of clay with a rounded head"""
    k = b.k; m = n if not k.far else 6
    lathe(k, x, y, -.3, [(r * 1.12, 0), (r, .6), (r * taper, h - .02), (r * taper * .9, h + .16), (r * taper * .62, h + .3), (r * taper * .28, h + .39), (0, h + .41)] if not k.far else [(r, 0), (r * taper, h), (0, h + .41)], m, cell, tint)
    if hull: b.H.box(x - r, y - r, -.3, x + r, y + r, h)

# ------------------------------------------------------------------ the things of a room (all against the walls)
def mat_bed(k, H, x, y, z, turn=0, col="red", L=1.85, W=.8):
    """a low bench of clay, a mat of reeds on it, a folded cloth and a head rest"""
    a = math.radians(turn); U = V((math.cos(a), math.sin(a), 0)); N = V((-math.sin(a), math.cos(a), 0)); M = Matrix((U, N, Z)).transposed(); c = V((x, y, z))
    k.box(c + Z * .1, (L, W, .2), PLASTER, (.9, .82, .72), M, "z")
    k.box(c + Z * .23, (L * .96, W * .92, .06), 18, (1, 1, 1), M, "z")
    k.box(c + Z * .3 + U * (L * .1), (L * .5, W * .96, .09), SWATCH, (1, 1, 1), M, "z", sw=col)
    for e in (-.14, .0, .14): k.box(c + Z * .348 + U * (L * (.1 + e)), (.05, W * .97, .012), SWATCH, (1, 1, 1), M, "z", sw="amber")
    k.tube(c + U * (-L * .38) - N * .22 + Z * .34, c + U * (-L * .38) + N * .22 + Z * .34, .09, .09, 8, SWATCH, sw="linen")
    hx, hy = abs(U.x) * L / 2 + abs(N.x) * W / 2, abs(U.y) * L / 2 + abs(N.y) * W / 2; H.box(x - hx, y - hy, z, x + hx, y + hy, z + 1.15)
def stool(k, H, x, y, z, s=1.0):
    lathe(k, x, y, z, [(.2 * s, 0), (.11 * s, .1), (.09 * s, .2), (.2 * s, .28), (.23 * s, .34), (0, .33)], 10, BEAM, (1.15, .95, .78)); H.box(x - .2, y - .2, z, x + .2, y + .2, z + 1.15)
def jars(k, H, x, y, z, s=1.0, col="terra", kind=0):
    pot(k, x, y, z, s, col, kind); r = .29 * s; H.box(x - r, y - r, z, x + r, y + r, z + 1.15)
def basket_(k, H, x, y, z, r=.27, h=.34, full="amber", solid=True):
    n = 12
    for i in range(n):
        a0, a1 = 360 * i / n, 360 * (i + 1) / n
        k.raw([P(x, y, r * .75, a0, z), P(x, y, r * .75, a1, z), P(x, y, r, a1, z + h), P(x, y, r, a0, z + h)], 18, [(0, 0), (.12, 0), (.12, .18), (0, .18)], (1, 1, 1))
        k.tube(P(x, y, r, a0, z + h), P(x, y, r, a1, z + h), .025, .025, 4, BEAM, (1.5, 1.2, .8), cap=False)
    k.sw([P(x, y, r * .95, 45 * i, z + h - .06) for i in range(8)], full)
    for i in range(7): lathe(k, x + r * .5 * math.cos(i * 1.7), y + r * .5 * math.sin(i * 2.3), z + h - .07, [(0, 0), (.07, .03), (.06, .09), (0, .12)], 6, sw=full)
    if solid: H.box(x - r, y - r, z, x + r, y + r, z + 1.15)
def fire_pot(k, H, x, y, z, hull=True):
    """three stones, embers, a black pot, a long spoon"""
    lathe(k, x, y, z, [(.48, 0), (.42, .03), (0, .045)], 12, sw="grey")
    for a in (0, 120, 240):
        p = P(x, y, .3, a + 30, z); lathe(k, p.x, p.y, z, [(.14, 0), (.15, .1), (.09, .19), (0, .2)], 7, 15)
    for i in range(6): k.tube(P(x, y, .52, 60 * i + 10, z + .05), P(x, y, .08, 60 * i + 10, z + .08), .035, .03, 5, BEAM, (.7, .55, .45))
    for i in range(9):
        p = P(x, y, .13 + .05 * (i % 3), 40 * i, z + .03); q = [p + V((-.05, 0, 0)), p + V((.05, 0, 0)), p + V((0, 0, .16 + .08 * (i % 2)))]
        k.sw(q, ("amber", "yellow", "red")[i % 3]); k.sw(q[::-1], ("amber", "yellow", "red")[i % 3])
    lathe(k, x, y, z + .18, [(0, 0), (.17, .02), (.25, .13), (.23, .24), (.2, .27), (.22, .3), (.18, .3), (0, .25)], 12, sw="black")
    k.tube((x + .06, y, z + .45), (x + .55, y - .2, z + .72), .022, .018, 5, BEAM, (1.3, 1.05, .8))
    if hull: H.box(x - .4, y - .4, z, x + .4, y + .4, z + 1.15)
def rolled(k, H, x, y, z, h=1.6):
    """a mat rolled up, standing in a corner"""
    k.tube((x, y, z), (x, y, z + h), .15, .14, 10, 18, (1, 1, 1))
    for q in (.35, h - .35): k.tube((x, y, z + q), (x, y, z + q + .05), .162, .162, 10, SWATCH, sw="red")
    H.box(x - .16, y - .16, z, x + .16, y + .16, z + 1.15)
def gourds(k, x, y, z, turn=0):
    a = math.radians(turn); U = V((math.cos(a), math.sin(a), 0)); c = V((x, y, z))
    k.tube(c - U * .5, c + U * .5, .03, .03, 5, BEAM)
    for i, e in enumerate((-.34, 0, .32)):
        p = c + U * e; k.tube(p, p - Z * (.18 + .06 * i), .007, .007, 3, SWATCH, sw="dbrown", cap=False)
        lathe(k, p.x, p.y, p.z - (.18 + .06 * i) - .3, [(0, 0), (.1, .04), (.12, .12), (.07, .2), (.04, .24), (.05, .3), (0, .31)], 9, sw=("tan", "clay", "amber")[i])
def shield(k, p, n, r=.36, cols=("red", "linen", "black")):
    """a round hanging on a wall: centre p, outward n"""
    p, n = V(p), V(n).normalized(); U = Z.cross(n).normalized(); W = n.cross(U)
    for i, (rr, c) in enumerate(zip((r, r * .66, r * .3), cols)):
        k.sw([p + n * (.02 + .006 * i) + (U * math.cos(j * .5236) + W * math.sin(j * .5236)) * rr for j in range(12)], c)

# ------------------------------------------------------------------ painted walls
def clear(F, u0, u1, z0, z1, m=.1):
    return 0 <= u0 and u1 <= F.L and not any(h[0] - m < u1 and h[2] + m > u0 and h[1] - m < z1 and h[3] + m > z0 for h in F.holes + getattr(F, "lost", []))
def fill(k, F, pts, col, o):      # pts counterclockwise in (u, z)
    k.sw([F.P(u, z, o) for u, z in pts], col)
def stripe(k, F, z0, z1, col, o=.012, u0=0.0, u1=None):
    """a band along the face, cut at the openings"""
    u1 = F.L if u1 is None else u1; runs = [(u0, u1)]
    for h in F.holes + getattr(F, "lost", []):
        if h[1] - .08 < z1 and h[3] + .1 > z0: runs = [r for a, c in runs for r in ((a, min(c, h[0] - .1)), (max(a, h[2] + .1), c)) if r[1] - r[0] > .02]
    for a, c in runs: fill(k, F, [(a, z0), (c, z0), (c, z1), (a, z1)], col, o)
def teeth(k, F, z0, z1, pitch, up="black", down="red", line="white", o=.014, u0=0.0, u1=None):
    """a row of triangles, tips up and tips down by turns, a white zigzag between them"""
    u1 = F.L if u1 is None else u1; n = max(1, round((u1 - u0) / pitch)); p = (u1 - u0) / n; w = min(.075, (z1 - z0) * .2)
    for i in range(n):
        a = u0 + i * p; c = a + p; m = a + p / 2
        if clear(F, a, c, z0, z1, .06):
            fill(k, F, [(a, z0), (c, z0), (m, z1)], up, o)
            fill(k, F, [(a, z0), (m, z1), (a, z1)], down, o); fill(k, F, [(c, z0), (c, z1), (m, z1)], down, o)
            fill(k, F, [(a, z0), (a + w, z0), (m + w / 2, z1), (m - w / 2, z1)], line, o + .004)
            fill(k, F, [(c - w, z0), (c, z0), (m + w / 2, z1), (m - w / 2, z1)], line, o + .0045)
def diamonds(k, F, z0, z1, pitch, ground="red", mid="white", eye="black", o=.014, u0=0.0, u1=None, heart=None):
    u1 = F.L if u1 is None else u1; n = max(1, round((u1 - u0) / pitch)); p = (u1 - u0) / n; zm = (z0 + z1) / 2; hz = (z1 - z0) / 2
    for i in range(n):
        a = u0 + i * p; m = a + p / 2
        if not clear(F, a, a + p, z0, z1, .06): continue
        stripe(k, F, z0, z1, ground, o - .004, a, a + p)
        for j, (s, col) in enumerate(((1.0, mid), (.66, eye), (.3, heart or mid))):
            fill(k, F, [(m, zm - hz * s), (m + p / 2 * s, zm), (m, zm + hz * s), (m - p / 2 * s, zm)], col, o + .004 * j)
def panels(k, F, u0, u1, z0, z1, seed=1):
    """the tall fields beside a door: great triangles and diamonds in frames"""
    R_ = random.Random(seed); n = max(1, round((u1 - u0) / .72)); p = (u1 - u0) / n
    for i in range(n):
        a, c = u0 + i * p, u0 + (i + 1) * p
        if not clear(F, a, c, z0, z1, .02): continue
        a, c = a + .04, c - .04; m = (a + c) / 2; zm = (z0 + z1) / 2
        fill(k, F, [(a, z0), (c, z0), (c, z1), (a, z1)], "black", .011); a, c, q0, q1 = a + .045, c - .045, z0 + .045, z1 - .045
        fill(k, F, [(a, q0), (c, q0), (c, q1), (a, q1)], "white", .013)
        s = (seed + i) % 3
        if s == 0:
            fill(k, F, [(m, q0 + .06), (c - .03, zm), (m, q1 - .06), (a + .03, zm)], "red", .017); fill(k, F, [(m, q0 + .34), (m + (c - a) * .24, zm), (m, q1 - .34), (m - (c - a) * .24, zm)], "amber", .021)
            for x0_, z0_, sx, sz in ((a, q0, 1, 1), (c, q0, -1, 1), (a, q1, 1, -1), (c, q1, -1, -1)):
                pts = [(x0_, z0_), (x0_ + sx * (c - a) * .4, z0_), (x0_, z0_ + sz * (q1 - q0) * .28)]
                fill(k, F, pts if sx * sz > 0 else pts[::-1], "black", .019)
        elif s == 1:
            h = (q1 - q0) / 3
            for j in range(3):
                z = q0 + h * j
                fill(k, F, [(a, z), (c, z), (m, z + h)], ("red", "black", "red")[j], .017); fill(k, F, [(a, z), (m, z + h), (a, z + h)], "amber", .017)
        else:
            w = c - a; h = (q1 - q0) / 2
            for j in range(2):
                z = q0 + h * j
                fill(k, F, [(a, z), (m, z), (a, z + h)], "red", .017); fill(k, F, [(m, z), (c, z), (c, z + h)], "black", .017); fill(k, F, [(a, z + h), (m, z + .06), (c, z + h)], "red", .019)

# ------------------------------------------------------------------ doors of the country: no iron, boards, reeds or carving
def doors(b, style, lintel=True):
    """every "door" opening of b is made so from now on.  style: "planks" | "reed" | "carved" """
    def op(F, u, z, w, h, cell, name="door", **kw):
        k = b.k; u0, u1 = u - w / 2, u + w / 2
        if k.far: k.quad(*F.q(u0, z, u1, z + h, -.1), 23 if style == "reed" else PLANK, (1, .95, .9)); return
        walk = getattr(k, "inside", 0); F.reveal(u0, z, u1, z + h, walk or .22, cell, back=not walk)
        old = k.part; k.part = name; R_ = random.Random(int(u * 100) + 5)
        def slab(a, c, q0, q1, o, cel, t, d=.055):
            s0 = .05 + .8 * R_.random(); uv = [(.05, s0), (.05, s0 + .035), (.95, s0 + .035), (.95, s0)]      # the grain runs up the board
            k.raw([F.P(a, q0, o), F.P(c, q0, o), F.P(c, q1, o), F.P(a, q1, o)], cel, uv, t); k.raw([F.P(c, q0, o - d), F.P(a, q0, o - d), F.P(a, q1, o - d), F.P(c, q1, o - d)], cel, uv, tuple(.8 * v for v in t))
            for p, q in (((a, q0), (c, q0)), ((c, q0), (c, q1)), ((c, q1), (a, q1)), ((a, q1), (a, q0))): k.sw([F.P(*p, o - d), F.P(*q, o - d), F.P(*q, o), F.P(*p, o)], "dbrown")
        if style == "reed":
            n = 20
            for i in range(n):
                a = u0 + i * w / n; t = TW(("d2b276", "c09c5e", "dcc08a")[R_.randrange(3)]); slab(a + .004, a + w / n - .004, z + .01, z + h - .02 - R_.uniform(0, .04), -.155, 23, t, .05)
            for q in (.3, 1.15, 2.0): F.box(u, z + q, -.18, w - .04, .07, .05, BEAM, (1.25, 1.0, .75), ""); F.box(u, z + q, -.235, w - .04, .05, .03, BEAM, (1, .8, .6), "")
        else:
            n = 5
            for i in range(n):
                t = R_.uniform(.95, 1.3); slab(u0 + i * w / n + .011, u0 + (i + 1) * w / n - .011, z + .01, z + h - .02 - R_.uniform(0, .03), -.155, BEAM, (t * 1.08, t, t * .9))
                F.box(u0 + i * w / n, z + h / 2, -.19, .03, h - .03, .012, SWATCH, (1, 1, 1), "", "dbrown") if i else None
            for q in (.45, 1.85): F.box(u, z + q, -.14, w - .1, .11, .03, BEAM, (.95, .78, .62), "")
            if style == "carved":
                F.box(u, z + 1.16, -.14, .09, h - .2, .03, BEAM, (.95, .8, .65), "")
                for side in (-1, 1):
                    c = u + side * w * .25
                    for q in (.75, 1.45, 2.08):
                        for s_, col, o in ((1.0, "tan", -.146), (.62, "dbrown", -.14), (.28, "amber", -.134)):
                            k.sw([F.P(c, z + q - .26 * s_, o), F.P(c + .22 * s_, z + q, o), F.P(c, z + q + .26 * s_, o), F.P(c - .22 * s_, z + q, o)], col)
            F.box(u1 - .22, z + 1.12, -.12, .07, .3, .05, BEAM, (.75, .6, .45), "")
        k.origins[name] = tuple(F.P(u0, z, -.185)); k.part = old
        for e in (u0 - .07, u1 + .07): F.box(e, z + h / 2, -.08, .14, h, .16, BEAM, (1.1, .93, .75))
        if lintel: F.box(u, z + h + .08, -.08, w + .42, .16, .19, BEAM, (1.05, .9, .72))
        p = k.M @ F.P(u, z, 0); o = k.M.to_3x3() @ F.N; b.js["doors"].append({"n": name[5:], "p": [round(c, 2) for c in p], "w": w, "h": h, "out": [round(o.x, 3), round(o.y, 3)]})
        if name == "door": b.js["door"] = [round(p.x, 3), round(p.y, 3), w, h]
    b.op_door = op
