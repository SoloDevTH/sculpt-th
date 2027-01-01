"""What stands in streets, yards and gardens, each a piece of its own: function(form, name).   from yardpieces import *; KINDS = all of them, for homekit.main({**KINDS, ..}).   z 0 = the ground, front to -y."""
import sys, math, random
from dz import *
import light
from inside import barrel
ST = (1.03, 1.0, .94)
def relief(k, x0, x1, y, z0, z1, n, seed, out=-1):
    """stones standing a little out of a face at y"""
    R = random.Random(seed)
    if k.far: return
    for _ in range(n):
        w, h = R.uniform(.3, .75), R.uniform(.16, .34)
        x, z = R.uniform(x0 + w / 2, x1 - w / 2), R.uniform(z0, z1 - h)
        d = R.uniform(.03, .09)
        block(k, x - w / 2, min(y, y + out * d), z, x + w / 2, max(y, y + out * d), z + h, DRESSED, (R.uniform(.86, 1.12),) * 3, skip="Y" if out < 0 else "y")
def stall(form, key, cloth="d8caa4", seed=5):
    """counter, four posts, a sloping cloth, goods in boxes"""
    b = B(key, 6, form, seed=seed); k = b.k
    W, D = 2.6, 1.6; R = random.Random(seed)
    for x in (-W / 2, W / 2):
        for y, h in ((-D / 2, 2.0), (D / 2, 2.55)):
            block(k, x - .06, y - .06, -.3, x + .06, y + .06, h, BEAM, (.95, .9, .8), skip="z")
    block(k, -W / 2 + .05, -D / 2, .1, W / 2 - .05, -D / 2 + .7, .9, PLANK, (.95, .82, .66), skip="")
    block(k, -W / 2, -D / 2 - .05, .9, W / 2, -D / 2 + .78, .97, PLANK, (1.05, .92, .72), skip="")
    tc = light.tint(cloth)
    A = [V((-W / 2 - .22, -D / 2 - .35, 1.98)), V((W / 2 + .22, -D / 2 - .35, 1.98)), V((W / 2 + .22, D / 2 + .15, 2.62)), V((-W / 2 - .22, D / 2 + .15, 2.62))]
    n = 5 if not b.far else 1
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n; dip = .06 if i % 2 else 0
        p = [A[0].lerp(A[1], u0), A[0].lerp(A[1], u1), A[3].lerp(A[2], u1), A[3].lerp(A[2], u0)]
        t = tuple(c * (1.0 - .09 * (i % 2)) for c in tc)
        k.quad(*p, PLASTER, t); k.quad(*[q + V((0, 0, -.03)) for q in p[::-1]], PLASTER, tuple(c * .7 for c in t))
        if not b.far:      # the hanging edge in scallops
            q = [p[0], p[1], (p[0] + p[1]) / 2 + V((0, 0, -.2))]
            k.poly(p[0], (p[1] - p[0]).normalized(), Z, [(0, 0), ((p[1] - p[0]).length / 2, -.2), ((p[1] - p[0]).length, 0)], PLASTER, t); k.poly(p[1], (p[0] - p[1]).normalized(), Z, [(0, 0), ((p[1] - p[0]).length / 2, -.2), ((p[1] - p[0]).length, 0)], PLASTER, tuple(c * .7 for c in t))
    if not b.far:
        for i in range(4):
            x = -W / 2 + .35 + i * .63
            block(k, x - .26, -D / 2 + .05, .97, x + .26, -D / 2 + .65, 1.1, PLANK, (.8, .66, .5), skip="z")
            col = ("red", "orange", "green", "bread", "cream", "purple")[(i * 3 + seed) % 6]
            for _ in range(11):
                cx, cy = x + R.uniform(-.19, .19), -D / 2 + .35 + R.uniform(-.23, .23); r = R.uniform(.05, .085)
                lathe(k, cx, cy, 1.1, [(r, 0), (r * .8, r * .9), (0, r * 1.3)], 6, sw=col)
        for x in (-W / 2 - .3, W / 2 + .28):
            lathe(k, x, -.1, 0, [(.2, 0), (.26, .2), (.24, .44), (.21, .55)], 10, PLANK, (.85, .68, .5))
            k.sw([(x + .2 * math.cos(6.283 * i / 8), -.1 + .2 * math.sin(6.283 * i / 8), .548) for i in range(8)], "tan", (.9, .85, .7))
    b.H.box(-W / 2 - .1, -D / 2 - .1, -.3, W / 2 + .1, -D / 2 + .8, 1.3)
    for x in (-W / 2, W / 2): b.H.box(x - .08, D / 2 - .08, -.3, x + .08, D / 2 + .08, 2.5)
    b.save(W + .9, D + .5, 2.65, {"role": "stall", "floor": 0.0, "in": False})
def post(form, key, sign=False, seed=9):
    """a lamp post; with sign=True a board on an arm too"""
    b = B(key, 6, form, seed=seed); k = b.k
    k.tube((0, 0, -.3), (0, 0, 2.9), .1, .085, 8 if not b.far else 4, BEAM, (.9, .85, .75))
    lathe(k, 0, 0, -.05, [(.3, 0), (.24, .18), (.12, .22)], 8 if not b.far else 4, DRESSED, ST)
    k.tube((0, 0, 2.75), (.55, 0, 2.75), .03, .03, 5, IRON)
    block(k, .42, -.11, 2.28, .66, .13, 2.64, SWATCH, (1, 1, 1), sw="lit"); block(k, .38, -.15, 2.64, .7, .17, 2.73, IRON); block(k, .4, -.13, 2.22, .68, .15, 2.28, IRON)
    if sign:
        k.tube((0, 0, 2.35), (-1.0, 0, 2.35), .03, .03, 5, IRON)
        k.part = "sign"; k.origins["sign"] = (-.55, 0.0, 2.32)
        for x in (-.85, -.25): k.tube((x, 0, 2.32), (x, 0, 2.12), .01, .01, 4, IRON)
        block(k, -1.0, -.035, 1.5, -.1, .035, 2.14, PLANK, (1.0, .84, .62))
        for x0_, w_ in ((-.86, .62), (-.74, .38)):
            pass
        for s in (-1, 1):      # a loaf and a cup painted on the board
            y = s * .045
            k.sw([(-.55 + .2 * math.cos(6.283 * i / 10), y, 1.84 + .12 * math.sin(6.283 * i / 10)) for i in range(10)][::-s], "bread", (.95, .9, .8))
        k.part = "body"
    b.H.box(-.13, -.13, -.3, .13, .13, 2.9)
    b.save(1.8 if sign else 1.0, .5, 2.95, {"role": "sign" if sign else "lamp", "floor": 0.0, "in": False, "lamp": [.54, 0.0, 2.45]})
def doorlamp(form, key):
    """a lantern on a bracket beside a door: its back to the wall at y 0"""
    b = B(key, 6, form, seed=4); k = b.k
    block(k, -.05, -.02, 1.95, .05, .04, 2.4, IRON)
    k.tube((0, 0, 2.34), (0, -.3, 2.34), .022, .022, 4, IRON)
    block(k, -.11, -.41, 1.9, .11, -.19, 2.2, SWATCH, (1, 1, 1), sw="lit")
    block(k, -.14, -.44, 2.2, .14, -.16, 2.28, IRON); block(k, -.13, -.43, 1.86, .13, -.17, 1.9, IRON)
    b.H.box(-.08, -.3, 2.3, .08, -.1, 2.4)
    b.save(.3, .45, 2.4, {"role": "doorlamp", "floor": 0.0, "in": False, "lamp": [0.0, -.34, 2.05]})
def yardwall(form, key, seed=7):
    """three metres of low dry stone, coping stones on edge"""
    b = B(key, 6, form, seed=seed); k = b.k; R = random.Random(seed)
    block(k, -1.5, -.22, -.3, 1.5, .22, .72, RUBBLE, (1.1, 1.07, .99), skip="z")
    n = 9 if not b.far else 3
    for i in range(n):
        x0 = -1.5 + 3.0 * i / n; x1 = x0 + 3.0 / n - (.03 if not b.far else 0); h = R.uniform(.13, .24)
        t = R.uniform(.95, 1.16); block(k, x0, -.25, .72, x1, .25, .72 + h, DRESSED, (t, t, t * .95), skip="z")
    relief(k, -1.45, 1.45, -.22, .04, .68, 10, seed, -1); relief(k, -1.45, 1.45, .22, .04, .68, 10, seed + 1, 1)
    b.H.box(-1.5, -.25, -.3, 1.5, .25, .95)
    b.save(3.0, .5, .96, {"role": "yardwall", "floor": 0.0, "in": False})
def fence(form, key, seed=8):
    """posts and two split rails"""
    b = B(key, 6, form, seed=seed); k = b.k; R = random.Random(seed)
    for x in (-1.5, -.5, .5, 1.5):
        k.tube((x, 0, -.3), (x + R.uniform(-.03, .03), R.uniform(-.03, .03), R.uniform(.92, 1.08)), .07, .055, 5 if not b.far else 3, BEAM, (.95, .86, .72))
    for z in (.45, .8):
        for x in (-1.5, -.5, .5):
            k.tube((x, -.05, z + R.uniform(-.05, .05)), (x + 1.0, -.05, z + R.uniform(-.05, .05)), .035, .035, 4, PLANK, (1.0, .88, .7), cap=False)
    b.H.box(-1.55, -.1, -.3, 1.55, .08, .95)
    b.save(3.1, .2, 1.05, {"role": "fence", "floor": 0.0, "in": False})
def bed(form, key, seed=9):
    """a vegetable bed: dark earth in a board edge, rows of greens"""
    b = B(key, 6, form, seed=seed); k = b.k; R = random.Random(seed)
    block(k, -1.5, -1.05, -.2, 1.5, 1.05, .07, BROWN, (.5, .4, .31), skip="z")
    if not b.far:
        for x0, y0, x1, y1 in ((-1.58, -1.12, 1.58, -1.02), (-1.58, 1.02, 1.58, 1.12), (-1.58, -1.02, -1.48, 1.02), (1.48, -1.02, 1.58, 1.02)):
            block(k, x0, y0, -.1, x1, y1, .16, PLANK, (.9, .76, .6), skip="z")
    for r in range(4):
        y = -.75 + r * .5; kind = ("fern", "dgreen", "olive", "green")[(r + seed) % 4]
        for i in range(8 if not b.far else 3):
            x = -1.25 + i * (2.5 / (7 if not b.far else 2)) + R.uniform(-.05, .05); h = R.uniform(.12, .26) if r % 2 else R.uniform(.1, .18)
            for d in range(4 if not b.far else 2):
                a = 1.571 * d + R.uniform(-.4, .4); dx, dy = math.cos(a) * .15, math.sin(a) * .15
                pts = [(x - dy * .5, y + dx * .5, .07), (x + dy * .5, y - dx * .5, .07), (x + dx, y + dy, .07 + h)]
                k.sw(pts, kind, (1.0, 1.05, .85)); k.sw(pts[::-1], kind, (.8, .85, .65))
    b.H.box(-1.5, -1.05, -.2, 1.5, 1.05, .07)
    b.save(3.2, 2.25, .35, {"role": "bed", "floor": 0.0, "in": False})
def shed(form, key, seed=10, thatched=True):
    """an open lean-to with split wood under it"""
    b = B(key, 6, form, seed=seed); k = b.k; R = random.Random(seed)
    W2, D2 = 1.7, 1.15
    for x in (-W2, W2):
        for y, h in ((-D2, 1.85), (D2, 2.35)):
            block(k, x - .08, y - .08, -.3, x + .08, y + .08, h, BEAM, (.95, .88, .76), skip="z")
    for i in range(10 if not b.far else 1):
        x0 = -W2 + (2 * W2) * i / (10 if not b.far else 1); x1 = x0 + 2 * W2 / (10 if not b.far else 1) - (.02 if not b.far else 0); t = R.uniform(.85, 1.05)
        block(k, x0, D2 - .06, -.1, x1, D2 + .04, 2.25, PLANK, (t * .95, t * .8, t * .62), skip="z")
    cell, tint = (THATCH, (1.0, .93, .76)) if thatched else (PLANK, (.8, .72, .6))
    A = [V((-W2 - .28, -D2 - .42, 1.82)), V((W2 + .28, -D2 - .42, 1.82)), V((W2 + .28, D2 + .25, 2.52)), V((-W2 - .28, D2 + .25, 2.52))]
    up = V((0, 0, .17 if thatched else .06))
    k.quad(*[q + up for q in A], cell, tint); k.quad(*A[::-1], cell, tuple(c * .55 for c in tint))
    for i in range(4):
        p, q = A[i], A[(i + 1) % 4]; k.quad(p, q, q + up, p + up, cell, tuple(c * .8 for c in tint))
    for j in range(4):
        for i in range(8 - j % 2):
            x = -1.35 + i * .24 + (j % 2) * .12; z = .12 + j * .2
            if b.far and (i % 3 or j % 2): continue
            k.tube((x, -.05, z), (x + R.uniform(-.02, .02), D2 - .12, z), .11, .11, 6, BEAM, (R.uniform(1.0, 1.25), R.uniform(.85, 1.0), .7))
    if not b.far: barrel(b.k, W2 - .45, -.35, 0.0, .3, .8)
    b.H.box(-W2 - .1, -.1, -.3, W2 + .1, D2 + .08, 2.3)
    for x in (-W2, W2): b.H.box(x - .1, -D2 - .1, -.3, x + .1, -D2 + .1, 1.9)
    b.save(2 * W2 + .6, 2 * D2 + .7, 2.7, {"role": "shed", "floor": 0.0, "in": False})
def barrels(form, key, seed=11):
    """two barrels, a crate and split logs: what stands against a house wall"""
    b = B(key, 6, form, seed=seed); k = b.k; R = random.Random(seed)
    if b.far:
        for x, y, r, h in ((-.62, 0, .29, .82), (-.04, .06, .24, .66)): lathe(k, x, y, 0, [(r, 0), (r * 1.1, h / 2), (r, h), (0, h)], 6, PLANK, (.85, .68, .5))
    else: barrel(b.k, -.62, 0.0, 0.0, .29, .82); barrel(b.k, -.04, .06, 0.0, .24, .66)
    block(k, .32, -.26, 0, .86, .26, .48, PLANK, (1.05, .88, .66), skip="z")
    for j in range(3):
        for i in range(3 - j % 2):
            y = -.2 + i * .19 + (j % 2) * .09; z = .09 + j * .165
            k.tube((.98, y, z), (1.55, y + R.uniform(-.02, .02), z), .09, .09, 5 if not b.far else 3, BEAM, (R.uniform(1.0, 1.25), .9, .7))
    b.H.box(-.95, -.3, -.3, 1.58, .32, .7)
    b.save(2.55, .65, .85, {"role": "goods", "floor": 0.0, "in": False})
def axes(n, a):
    n = V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X)
    return X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a)
def leaf(k, p, n, s, col, tint=(1, 1, 1), a=0.0, w=.55):
    """one leaf or petal, seen from both sides, the lower one darker"""
    X, Y = axes(n, a); q = [p - X * s, p - Y * s * w, p + X * s, p + Y * s * w]; k.sw(q, col, tint); k.far or k.sw(q[::-1], col, tuple(v * .75 for v in tint))
def flower(k, p, n, r, a=0.0):
    """five round petals and a yellow eye"""
    X, Y = axes(n, a); n = V(n).normalized(); P = lambda t, q: p + (X * math.cos(t) + Y * math.sin(t)) * q + n * (q * .25)
    for i in range(5):
        t = a + 1.2566 * i; f = 1.04 - .05 * (i % 3); k.sw([p, P(t - .52, r * .8), P(t, r), P(t + .52, r * .8)], "white", (f, f, f * .98))
    e = p + n * r * .16; k.sw([e + X * r * .26, e + Y * r * .26, e - X * r * .26, e - Y * r * .26], "yellow")
def blob(k, c, r, nu, nv, col, tint, seed, low=-1.0, half=False):
    """a lumpy ball: the dark inside of a bush or a crown, lighter to the sky.  half = only the side to -y, flat at the back"""
    R = random.Random(seed); c = V(c); G = []
    for j in range(nv + 1):
        f = -math.pi / 2 + math.pi * j / nv; row = []
        for i in range(nu + (1 if half else 0)):
            t = (math.pi + math.pi * i / nu) if half else 6.283185 * i / nu; q = R.uniform(.86, 1.12) if 0 < j < nv else 1
            row.append(c + V((math.cos(t) * math.cos(f) * r[0] * q, math.sin(t) * math.cos(f) * r[1] * q, max(low, math.sin(f)) * r[2] * q)))
        G.append(row)
    for j in range(nv):
        sh = .78 + .34 * (j + .5) / nv
        for i in range(nu):
            i2 = i + 1 if half else (i + 1) % nu; q = [G[j][i], G[j][i2], G[j + 1][i2], G[j + 1][i]]
            if j == 0: q = [G[0][0], G[1][i2], G[1][i]]
            if j == nv - 1: q = [G[j][i], G[j][i2], G[nv][0]]
            s = sh * R.uniform(.93, 1.07); k.sw(q, col, tuple(v * s for v in tint))
def around(R, up=-.25, front=False):
    while True:
        d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        if d.z > up: return V((d.x, -abs(d.y), d.z)) if front else d
def over(k, R, c, r, n, s, cols, flowers=0, fr=.08, front=False, up=-.25, tint=(1, 1, 1)):
    """leaves and flowers on a blob"""
    c = V(c)
    for i in range(n + flowers):
        d = around(R, up, front); p = c + V((d.x * r[0], d.y * r[1], d.z * r[2])); m = V((d.x / r[0], d.y / r[1], d.z / r[2])).normalized()
        m2 = m + V((R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(-.2, .6)))
        if i < n:
            q = p + m * R.uniform(-.7, .15) * s
            if front: m2.y = min(m2.y, -.35); m2.normalize(); q.y = min(q.y, -s * 1.25 * math.sqrt(max(0, 1 - m2.y ** 2)) - .005)          # nothing goes into the wall
            f = (.86 + .22 * (d.z + 1) / 2) * R.uniform(.9, 1.1); leaf(k, q, m2, s * R.uniform(.75, 1.25), R.choice(cols), tuple(v * f for v in tint), R.uniform(0, 6.28))
        else:
            q = p - m * .02; m2 = m + V((0, -.5 if front else 0, .25)); q.y = min(q.y, -fr * 1.2 * math.sqrt(max(0, 1 - m2.normalized().y ** 2)) - .01) if front else q.y
            flower(k, q, m2, fr * R.uniform(.85, 1.2), R.uniform(0, 6.28))
GREENS = ("green", "green", "fern", "lgreen")
def bush(form, key, seed=31):
    b = B(key, 6, form, seed=seed); k = b.k; R = random.Random(seed); far = b.far
    balls = [((0, 0, .5), (.62, .52, .55)), ((-.34, -.1, .36), (.42, .38, .4)), ((.36, .08, .4), (.44, .4, .44))]
    if far: balls = [((0, 0, .42), (.66, .52, .55))]
    for i, (c, r) in enumerate(balls):
        blob(k, c, tuple(v * (1.1 if far else .84) for v in r), 6, 4, "dgreen", (1.05, 1.05, 1.0), seed + i, low=-.95)
        over(k, R, c, r, (90 if i == 0 else 48) if not far else 10, .12 if not far else .18, GREENS)
    b.H.box(-.5, -.4, 0, .5, .4, .9)
    b.save(1.6, 1.15, 1.1, {"role": "flowers", "floor": 0.0, "in": False})
def tree(form, key, h=7.0, r=2.7, seed=12, tint=(1, 1, 1), tall=False):
    """a leaf tree h metres high with a crown of radius r: limbs, dark hearts of leaves, bunches of leaves over them, lighter to the sky; tall = a slender crown"""
    b = B(key, 6, form, seed=seed); k = b.k; R = random.Random(seed); far = b.far; t0 = h * (.30 if not tall else .2); q = r * (.55 if not tall else .5); top = h - q * .75; k.lowest = -.6
    k.tube((0, 0, -.5), (R.uniform(-.12, .12), R.uniform(-.12, .12), t0 + .3), .045 * h, .03 * h, 7 if not far else 4, BEAM, (.80, .74, .66)); N = 9 if not far else 4; L = [((0, 0, top), q)]
    for i in range(N): a = 6.2832 * (i * .382 + R.uniform(-.04, .04)); f = (i + .5) / N; z = t0 + q * .7 + (top - t0 - q * .9) * f; o = (r - q) * (1 - .62 * f ** 1.6) * R.uniform(.9, 1.08); L.append(((o * math.cos(a), o * math.sin(a), z), q * R.uniform(.82, 1.08) * (1 - .12 * f)))
    for i, (c, e) in enumerate(L):
        if i and not far: k.tube((0, 0, t0 * .85), (c[0] * .75, c[1] * .75, c[2] - e * .3), .016 * h, .007 * h, 5, BEAM, (.80, .74, .66))
        lo = .62 + .38 * (c[2] - t0) / (h - t0); blob(k, c, (e * .78, e * .78, e * .66), 7 if not far else 5, 5 if not far else 3, "fern", tuple(v * lo * .62 for v in tint), seed + i, low=-.8)
        for _ in range(round(120 * (e / 1.5) ** 2) if not far else 14):
            d = around(R, -.45); p = V(c) + V((d.x * e, d.y * e, d.z * e * .84)) * R.uniform(.84, 1.0); s = lo * (.80 + .30 * (d.z + .45) / 1.45) * R.uniform(.92, 1.08); k.leafs(p, d + V((0, 0, .35)), .34 * (h / 7) ** .5, 1, tuple(v * s for v in tint))
    b.H.box(-.3, -.3, -.4, .3, .3, 2.2); b.save(2 * r, 2 * r, h, {"role": "tree", "in": False})
KINDS = {"stall": stall, "stall_b": lambda f, n: stall(f, n, "b4503a", 7), "lamp_post": post, "sign_post": lambda f, n: post(f, n, True), "door_lamp": doorlamp, "yard_wall": yardwall, "fence": fence, "garden_bed": bed, "shed": shed, "barrels": barrels, "bush": bush,
         "tree_a": tree, "tree_b": lambda f, n: tree(f, n, 5.6, 2.2, 21, (1.05, 1.0, .85)), "tree_c": lambda f, n: tree(f, n, 8.4, 3.1, 33, (.92, .98, .9)), "tree_tall": lambda f, n: tree(f, n, 9.0, 1.7, 5, (.9, 1, .9), True)}
