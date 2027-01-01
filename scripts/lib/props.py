"""Things for yards, lanes and houses :  from dz import *; from props import *"""
import math, random
from dz import *
from extras import jar
from build import Gable, T
from extras import _dress
STONE_T = (1, 1, 1)
ROOF_T = (1, 1, 1)
def tb(k, a, c, r=.04, sw="brown", n=4, r1=None): k.tube(a, c, r, r if r1 is None else r1, n, SWATCH, sw=sw)
def net(k, P, nu, nv, sub=4, sw="tan", r=.017):      # a net over a surface P(u, v), u and v 0..1
    for i in range(nu + 1):
        for j in range(sub): tb(k, P(i / nu, j / sub), P(i / nu, (j + 1) / sub), r, sw, 3)
    for j in range(nv + 1):
        for i in range(sub): tb(k, P(i / sub, j / nv), P((i + 1) / sub, j / nv), r, sw, 3)
def fish(k, x, y, z):      # hung by the tail
    lathe(k, x, y, z - .55, [(0, 0), (.06, .1), (.09, .25), (.05, .42), (.015, .48), (.08, .55)], 7, SWATCH, sw="silver")
def creel(b, x, y, z=0.0, r=.38, h=.6):      # a fish pot
    k = b.k
    for zz, rr in ((.03, r), (h * .5, r * 1.04), (h, r * .82)):
        p = [(x + rr * math.cos(i * math.pi / 5), y + rr * math.sin(i * math.pi / 5), z + zz) for i in range(11)]
        [tb(k, p[i], p[i + 1], .025, "dbrown", 3) for i in range(10)]
    for i in range(12):
        a = i * math.pi / 6; tb(k, (x + r * math.cos(a), y + r * math.sin(a), z), (x + r * .82 * math.cos(a), y + r * .82 * math.sin(a), z + h), .013, "olive", 3)
        tb(k, (x + r * .82 * math.cos(a), y + r * .82 * math.sin(a), z + h), (x, y, z + h + .03), .01, "olive", 3)
    if z < .1: b.H.box(x - r, y - r, z, x + r, y + r, z + 1.0)
def logs(b, x, y, turn=0, n=4, L=1.2):      # stacked wood
    k = b.k
    with b.at(x, y, 0, turn):
        for row in range(3):
            for i in range(n - row):
                u = (i - (n - row - 1) / 2) * .24; z = .12 + row * .2
                k.tube((u, -L / 2, z), (u, L / 2, z), .12, .11, 7, BEAM, (.95, .85, .72))
        b.H.box(-n * .12, -L / 2, 0, n * .12, L / 2, 1.0)
def boat(b, x, y, turn, L=3.4):
    k = b.k
    with b.at(x, y, 0, turn):
        S = [(-L / 2, .34), (-L * .28, .62), (0, .7), (L * .28, .55), (L / 2, .04)]
        for (a, wa), (c, wc) in zip(S, S[1:]):
            for s in (-1, 1):
                for (z0, f0), (z1, f1), col in (((.05, .55), (.28, .9), "dred"), ((.28, .9), (.42, .97), "linen"), ((.42, .97), (.58, 1.0), "navy")):
                    q = [(a, s * wa * f0, z0), (c, s * wc * f0, z0), (c, s * wc * f1, z1), (a, s * wa * f1, z1)]; q = q if s < 0 else q[::-1]
                    inn = lambda p: (p[0], p[1] - s * min(.05, abs(p[1]) * .8), p[2])
                    for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])): k.sw(list(t), col); k.sw([inn(p) for p in t[::-1]], "brown")          # both skins split along the same line
                tb(k, (a, s * wa, .59), (c, s * wc, .59), .05, "tan")
            k.sw([(a, -wa * .55, .08), (c, -wc * .55, .08), (c, wc * .55, .08), (a, wa * .55, .08)], "dbrown")
        k.sw([(-L / 2, -.19, .05), (-L / 2, -.34, .58), (-L / 2, .34, .58), (-L / 2, .19, .05)][::-1], "brown"); k.sw([(-L / 2, -.19, .05), (-L / 2, -.34, .58), (-L / 2, .34, .58), (-L / 2, .19, .05)], "brown")
        for u, w in ((-.8, .58), (.4, .62)): k.box((u, 0, .42), (.26, w * 2, .06), PLANK, (1, .85, .65), skip="")
        tb(k, (-.9, -.5, .75), (1.1, .35, .55), .035, "tan"); b.H.box(-L / 2, -.7, 0, L / 2, .7, 1.0)
def flags(k, R, x0, x1, y0, y1, n, z=.02):      # flat stones in the grass
    for i in range(n):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); r = R.uniform(.2, .34)
        k.sw([(x + r * R.uniform(.7, 1.1) * math.cos(a * math.pi / 3), y + r * .75 * R.uniform(.7, 1.1) * math.sin(a * math.pi / 3), z + i % 3 * .004) for a in range(6)], ("grey", "tan", "grey")[i % 3])
def stone_gable(k, p, q, H, rh):      # the triangle under a gable roof in field stone, p -> q as seen from outside
    F = Face(k, p, q); L = F.L; k.faces.remove(F); F.tri([(0, H), (L, H), (L / 2, H + rh)], RUBBLE, STONE_T)
def stone_out(b, F, z0, z1, ends=(0, 1)):
    if not b.k.far: F.quoins(z0, z1, ends)
def lintels(F, *ws):      # beams over and sills under windows (u, z, w, h)
    if F.k.far: return
    for u, z, w, h in ws: F.box(u, z + h + .09, 0, w + .34, .17, .1, BEAM, skip="Y"); F.box(u, z - .07, 0, w + .24, .12, .13, ASH, (1, .95, .85), "Y")
def drywall(b, p0, p1, h=.85, seed=1):
    k = b.k; R = random.Random(seed); dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy)
    with b.at(p0[0], p0[1], 0, math.degrees(math.atan2(dy, dx))):
        b.H.box(0, -.22, 0, L, .22, 1.15)
        if k.far: block(k, 0, -.2, -.3, L, .2, h, RUBBLE, (.95, .92, .85), skip="z"); return
        block(k, 0, -.18, -.3, L, .18, h - .14, RUBBLE, (.92, .9, .84), skip="z")
        u = 0
        while u < L - .1:
            w = min(R.uniform(.28, .5), L - u); k.box((u + w / 2, R.uniform(-.02, .02), h - .14 + R.uniform(.07, .11)), (w - .025, .44, R.uniform(.16, .24)), ASH, (1, .97, .9), skip="z"); u += w
def jar_(b, x, y, s=.28):
    jar(b.k, x, y, 0, s, "terra"); b.H.box(x - s, y - s, 0, x + s, y + s, 1.0)
def basket(b, x, y, fill="purple"):
    k = b.k; lathe(k, x, y, 0, [(0, 0), (.27, 0), (.36, .34), (.39, .38), (.32, .38), (.3, .3), (0, .3)], 10, SWATCH, sw="tan"); lathe(k, x, y, .28, [(.31, 0), (.2, .12), (0, .15)], 9, SWATCH, sw=fill); b.H.box(x - .38, y - .38, 0, x + .38, y + .38, 1.0)
def outer_stair(b, x, y, z1, turn=0, w=1.2, land=1.2, cell=PLASTER, tint=None, step=(1, .99, .96), wall=.2):
    """a stair along a house wall: foot at x, y; climbs along +y of the turned frame; the house stands at its right (+x); landing of length `land` at height z1, open to the right.  Drawn, hull and json"""
    k, H = b.k, b.H; t = tint or getattr(b, "tone", (1, 1, 1)); n = math.ceil(z1 / .265); rz = z1 / n; run = .27; yt = n * run; ye = yt + land; o = -w - wall
    with b.at(x, y, 0, turn):
        def both(q, c, col): k.quad(*q, c, col); H.quad(*q)
        for i in range(n):
            a, c, z = i * run, (i + 1) * run, (i + 1) * rz; both([(-w, a, z), (0, a, z), (0, c, z), (-w, c, z)], FLOORTILE, step); both([(-w, a, z - rz), (0, a, z - rz), (0, a, z), (-w, a, z)], cell, tuple(.9 * v for v in t))
        both([(-w, yt, z1), (0, yt, z1), (0, ye, z1), (-w, ye, z1)], FLOORTILE, step)
        prof = [(-.12, -.5), (ye, -.5), (ye, z1 + .35), (yt, z1 + .35), (-.12, .62)]
        for xx, s in ((o, -1), (-w, 1)): pts = [(s * p, z) for p, z in prof]; k.poly((xx, 0, 0), (0, s, 0), Z, pts if s > 0 else pts[::-1], cell, t)
        for (p0, z0), (p1, z_) in ((prof[4], prof[3]), (prof[3], prof[2])): k.quad((o, p0, z0), (-w, p0, z0), (-w, p1, z_), (o, p1, z_), cell, t)
        k.quad((o, -.12, -.5), (-w, -.12, -.5), (-w, -.12, .62), (o, -.12, .62), cell, t)
        for a, c, h0, h1 in ((-.1, yt - rz, 1.55, z1 + 1.5), (yt - rz, ye, z1 + 1.5, z1 + 1.5)):      # what holds the walker: level again BEFORE the landing
            H.quad((-w, a, -.6), (-w, c, -.6), (-w, c, h1), (-w, a, h0)); H.quad((-w, a, h0), (-w, c, h1), (-w, c, -.6), (-w, a, -.6))
        block(k, -w, ye - .2, -.5, 0, ye, z1 - .01, cell, t, skip="z"); block(k, -w, ye - .2, z1 - .01, 0, ye, z1 + .35, cell, t, skip="z"); H.box(o, ye - .2, -.6, 0, ye + .02, z1 + 1.2)
        b.js["stairs"].append({"from": 0, "to": round(z1, 2), "p": b.w(-w / 2, -.45)[:2], "top": b.w(-w / 2, yt + land / 2)[:2]})
