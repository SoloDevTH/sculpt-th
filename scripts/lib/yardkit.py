"""What stands in and round a yard: walls of single stones, gates, stables, wells, troughs, hay, wagons, lamps, signs."""
from build import *
WOOD = (1.0, 0.97, 0.93)
def mul(t, f): return tuple(f * v for v in t)
def sh(k, a=0.1): return (k.rnd(1 - a, 1 + a),) * 3
def rock(k, c, size, M=None, cell=REDSTONE, tint=(1, 1, 1), jit=0.12, skip="z", cut=0.0):
    """one stone: a box with its corners pushed about, every face one drawn stone"""
    c = V(c); M = M or Matrix.Identity(3); h = [v / 2 for v in size]; m = min(size); P = {}
    for i in (-1, 1):
        for j in (-1, 1):
            for l in (-1, 1): f = 1 - (cut if l > 0 else 0); P[i, j, l] = c + M @ V((i * h[0] * f + k.rnd(-jit, jit) * m * 0.5, j * h[1] * f + k.rnd(-jit, jit) * m * 0.5, l * h[2] + k.rnd(-jit, jit) * m * 0.4))
    Fc = {"y": [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], "Y": [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], "x": [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)], "X": [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], "Z": [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], "z": [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]}
    for n, f in Fc.items():
        if n in skip: continue
        a, b_ = k.R.random() * 0.25, k.R.random() * 0.25; q = [(a, b_), (a + 0.72, b_), (a + 0.72, b_ + 0.72), (a, b_ + 0.72)] if n in "Zz" else [(0.02, 0.02), (0.98, 0.02), (0.98, 0.98), (0.02, 0.98)]
        k.raw([P[v] for v in f], cell, q, tint)
def stone_wall(b, p, q, h=1.35, th=0.5, rows=3, L=(0.42, 0.85), cap=(0.55, 0.95), cell=REDSTONE, core=RUBBLE, tint=(1, 1, 1), ends=(True, True), capcell=None, hull=True, moss=0.0, low=0.5):
    """a yard wall of field stones from p to q, standing on uneven ground (goes 0.5 m under it)"""
    k = b.k; p, q = V((*p, 0)), V((*q, 0)); d = q - p; Ln = d.length; ang = math.degrees(math.atan2(d.y, d.x))
    with b.at(p.x, p.y, 0, ang):
        if hull: b.H.box(0, -th / 2, -1.6, Ln, th / 2, h)
        if k.far: k.box((Ln / 2, 0, h / 2 - 0.25), (Ln, th, h + 0.5), core, tint, skip="z"); return
        k.box((Ln / 2, 0, (h - 0.12 - low) / 2), (Ln - 0.06, th * 0.72, h - 0.12 + low), core, tuple(0.5 * t for t in tint), skip="zZ")
        hc = 0.2; hs = [(h - hc + low * 0.5) / rows] * rows; z = -low * 0.5
        for r, rh in enumerate(hs):
            for s in (-1, 1):
                x = 0.0
                while x < Ln - 0.01:
                    w = k.rnd(*L)
                    if Ln - x - w < L[0] * 0.7: w = Ln - x
                    f = k.rnd(0.74, 1.04); t = tuple(f * v for v in tint)
                    if moss and k.R.random() < moss: t = (t[0] * 0.86, t[1] * 0.98, t[2] * 0.72)
                    rock(k, (x + w / 2, s * th * 0.27, z + rh / 2), (w - 0.04, th * 0.5 + k.rnd(-0.03, 0.07), rh - 0.035), None, cell, t, 0.2, "zZ" + ("y" if s > 0 else "Y") + ("" if x < 0.01 or x + w > Ln - 0.01 else "xX")); x += w
            z += rh
        x = -0.03
        while x < Ln + 0.02:
            w = k.rnd(*cap)
            if Ln + 0.03 - x - w < cap[0] * 0.7: w = Ln + 0.03 - x
            f = k.rnd(0.9, 1.14); rock(k, (x + w / 2, 0, h - hc / 2 + k.rnd(-0.03, 0.05)), (w - 0.045, th + k.rnd(0.06, 0.18), hc + k.rnd(0, 0.09)), None, capcell or cell, tuple(f * v for v in tint), 0.24, "z", 0.06); x += w
def ruined(fn):
    """a wall that has fallen for a stretch when the piece is a decayed one"""
    def g(b, p, q, h=None, *a, **kw):
        import inspect
        h = h if h is not None else inspect.signature(fn).parameters["h"].default; k = b.k; L = math.hypot(q[0] - p[0], q[1] - p[1])
        k.R.seed(int(5e4 + p[0] * 613 + p[1] * 271 + q[0] * 59 + q[1] * 17))
        if not k.worn or L < 4.5 or k.R.random() < .3: return fn(b, p, q, h, *a, **kw)
        c, w = k.rnd(.3, .7), min(.3, 1.5 / L); f = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); fn(b, p, f(c - w), h, *a, **kw); fn(b, f(c + w), q, h, *a, **kw); fn(b, f(c - w), f(c + w), max(.35, h * .3), *a, **kw)
        for e, s in ((c - w, 1), (c + w, -1)): x, y = f(e + s * .35 / L); [rock(k, (x + k.rnd(-.12, .12), y + k.rnd(-.1, .1), h * t), (.55, .5, .3), Matrix.Rotation(k.rnd(-.5, .5), 3, "Z"), REDSTONE, sh(k), .3, "z") for t in (.42, .62)]
        for _ in range(16 if not k.far else 0): t = k.rnd(c - w, c + w); x, y = f(t); d = k.rnd(-1.5, 1.5); n = ((p[1] - q[1]) / L, (q[0] - p[0]) / L); r = k.rnd(.18, .5); rock(k, (x + n[0] * d, y + n[1] * d, r * .25), (r * 1.3, r, r * .8), Matrix.Rotation(k.rnd(0, 3), 3, "Z"), REDSTONE, sh(k), .3, "z")
    return g
def post(k, x, y, z1, w=0.2, z0=-0.5, tint=WOOD): k.box((x, y, (z0 + z1) / 2), (w, w, z1 - z0), BEAM, mul(tint, k.rnd(0.92, 1.08)), skip="z")
def brace(k, a, c, n, w=0.12, tint=WOOD): s, k.solid = k.solid, True; k.beam(a, c, w, w, n, BEAM, tint); k.solid = s
def bar(k, a, c, w=0.12, d=0.12, n=(0, 0, 1), cell=BEAM, tint=WOOD):
    s, k.solid = k.solid, True; k.beam(V(a), V(c), w, d, n, cell, mul(tint, k.rnd(0.92, 1.08))); k.solid = s
def boards(b, p, q, z0, z1, n=None, th=0.05, gap=0.012, tint=(1.05, 1.0, 0.95), top=None, both=True, hull=True, slack=0.03):
    """upright boards from p to q; top(u) may cut them"""
    k = b.k; p, q = V((*p, 0)), V((*q, 0)); d = q - p; L = d.length; U = d / L; N_ = V((U.y, -U.x, 0)); n = n or max(1, round(L / 0.2)); w = L / n
    if hull: b.H.quad(tuple(p + Z * z0), tuple(q + Z * z0), tuple(q + Z * z1), tuple(p + Z * z1)); b.H.quad(tuple(q + Z * z0), tuple(p + Z * z0), tuple(p + Z * z1), tuple(q + Z * z1))
    if k.far: n = 1; w = L
    for i in range(n):
        a, e = i * w + gap / 2, (i + 1) * w - gap / 2; z2 = lambda u: (top(u) if top else z1) - (k.rnd(0, slack) if not k.far else 0); f = k.rnd(0.84, 1.12); t = tuple(f * v for v in tint); j = k.R.randrange(8); o = k.R.random() * 0.4; uv = [(o, j / 8 + 0.014), (o, j / 8 + 0.111), (o + 0.5, j / 8 + 0.111), (o + 0.5, j / 8 + 0.014)]
        za, ze = z2(a), z2(e)
        for s in ((1, -1) if both else (1,)):
            Q = [p + U * a + Z * z0, p + U * e + Z * z0, p + U * e + Z * ze, p + U * a + Z * za]; Q = [v + N_ * s * th / 2 for v in Q]; k.raw(Q if s > 0 else Q[::-1], PLANK, uv if s > 0 else uv[::-1], t if s > 0 else tuple(0.8 * v for v in t))
        if not k.far: k.raw([p + U * a + N_ * th / 2 + Z * za, p + U * e + N_ * th / 2 + Z * ze, p + U * e - N_ * th / 2 + Z * ze, p + U * a - N_ * th / 2 + Z * za], PLANK, uv, tuple(1.1 * v for v in t))
def gate(b, x, y, w=3.4, turn=0, h=3.3, kind="lintel", leaf=1.75, open_=70, pillar=None, hang=None, tint=WOOD, arch=0.35):
    """a yard gate: two posts (or stone pillars), a beam over it, two leaves as nodes gate_l gate_r with their hinge at the origin (drawn shut at rotation 0)"""
    k = b.k
    with b.at(x, y, 0, turn):
        for s in (-1, 1):
            if pillar: pillar(s * (w / 2 + 0.36))
            else:
                post(k, s * (w / 2 + 0.17), 0, h, 0.34, tint=tint); b.H.box(s * (w / 2 + 0.17) - 0.17, -0.17, -1.6, s * (w / 2 + 0.17) + 0.17, 0.17, h)
                if not k.far:
                    for z in (0.5, 1.5): k.box((s * (w / 2 + 0.17), 0, z), (0.38, 0.38, 0.07), IRON, (0.8, 0.8, 0.85))
                    rock(k, (s * (w / 2 + 0.17), 0, 0.05), (0.62, 0.62, 0.3), None, tint=sh(k))
        if kind == "lintel":
            k.box((0, 0, h - 0.02), (w + 1.35, 0.4, 0.34), BEAM, tuple(1.05 * t for t in tint))
            if not k.far:
                for s in (-1, 1): brace(k, (s * w / 2, 0.08, h - 1.0), (s * (w / 2 - 0.75), 0.08, h - 0.16), (0, 1, 0), 0.16, tint)
                k.box((0, 0, h + 0.19), (w + 1.5, 0.56, 0.08), PLANK, (0.95, 0.92, 0.88))
                for s in (-1, 1): k.box((s * (w / 2 + 0.17), 0, h - 0.02), (0.4, 0.46, 0.09), IRON, (0.8, 0.8, 0.85), skip="")
        for s, tag in ((-1, "l"), (1, "r")):
            old = k.part; nm = "GH"[len(b.js["gates"])]; k.part = "door_%s%s" % (nm, "_r" if (tag == "r") != k.flip else ""); hx = s * (w / 2); 
            k.origins[k.part] = (hx, 0, 0.0)
            if k.worn and s > 0:      # this leaf is off its hinges and lies in the grass
                k.part = old; [k.box((hx - .9 + i * .24, .9 + k.rnd(-.2, .2), .05 + .03 * (i % 2)), (.2, 1.9, .05), PLANK, sh(k, .15), Matrix.Rotation(k.rnd(-.25, .25), 3, "Z"), "z") for i in range(6)]; dict.pop(k.origins, "door_%s%s" % (nm, "_r" if (tag == "r") != k.flip else ""), 0); continue
            lw = w / 2 - 0.02; n = 6 if not k.far else 1; top = lambda t: leaf - arch + arch * math.sqrt(max(0, 1 - (1 - t) ** 2)) if arch else leaf      # t: 0 at the hinge, 1 in the middle
            for i in range(n):
                a, c = lw * i / n, lw * (i + 1) / n; f = k.rnd(0.86, 1.12); j = k.R.randrange(8); uv = [(0.1, j / 8 + 0.014), (0.1, j / 8 + 0.111), (0.6, j / 8 + 0.111), (0.6, j / 8 + 0.014)]
                q = [(hx - s * (a + 0.006), 0.10), (hx - s * (c - 0.006), 0.10), (hx - s * (c - 0.006), top(c / lw)), (hx - s * (a + 0.006), top(a / lw))]
                for o, d in ((-0.035, 1), (0.035, -1)):
                    Q = [V((u, o, z)) for u, z in q]; k.raw(Q if (d > 0) == (s < 0) else Q[::-1], PLANK, uv if (d > 0) == (s < 0) else uv[::-1], (1.15 * f, 1.08 * f, 1.0 * f))
                Q = [V((q[3][0], -0.035, q[3][1])), V((q[2][0], -0.035, q[2][1])), V((q[2][0], 0.035, q[2][1])), V((q[3][0], 0.035, q[3][1]))]; k.raw(Q if s < 0 else Q[::-1], PLANK, uv, (1.2, 1.15, 1.05))
            if not k.far:
                for o in (-0.065, 0.065):
                    for z in (0.32, leaf - arch - 0.18): bar(k, (hx - s * 0.03, o, z), (hx - s * (lw - 0.03), o, z), 0.17, 0.05, (0, -1 if o < 0 else 1, 0), BEAM, tint)
                    bar(k, (hx - s * 0.1, o, 0.42), (hx - s * (lw - 0.1), o, leaf - arch - 0.28), 0.14, 0.045, (0, -1 if o < 0 else 1, 0), BEAM, tint)
                for z in (0.32, leaf - arch - 0.18):
                    k.box((hx - s * 0.42, -0.125, z), (0.84, 0.02, 0.07), IRON, (0.75, 0.75, 0.8), skip="")
                    for u in (0.12, 0.42, 0.72): k.box((hx - s * u, -0.14, z), (0.045, 0.02, 0.045), IRON, (1.7, 1.7, 1.75), skip="")
                k.box((hx - s * lw, 0, (0.1 + leaf) / 2), (0.1, 0.1, leaf - 0.1), BEAM, tint, skip="") if s < 0 else None
            k.part = old
        nm = "GH"[len(b.js["gates"])]; o_ = [round(c, 3) for c in (b.k.M.to_3x3() @ V((0, -1, 0)))[:2]]
        b.js["gates"].append({"p": b.w(0, 0), "w": w, "h": leaf, "out": o_, "leaves": ["door_" + nm, "door_%s_r" % nm]}); b.js["doors"].append({"n": nm, "p": b.w(0, 0), "w": round(w, 2), "h": round(leaf, 2), "out": o_})
def lantern(b, x, y, z, s=1.0, name=None, glow="glow", metal=(0.75, 0.72, 0.7), cell=IRON, chain=0.25):
    """a lantern hanging with its middle at x, y, z"""
    k = b.k; r = 0.13 * s; hh = 0.34 * s
    if name: b.own.add(name); b.light(name, x, y, z); b.tell("lamps", x, y, z)
    n = 6
    ring = lambda rr, zz: [V((x + rr * math.cos(6.2832 * (i + .5) / n), y + rr * math.sin(6.2832 * (i + .5) / n), z + zz)) for i in range(n)]
    A, C = ring(r * 0.8, -hh / 2), ring(r * 1.05, hh / 2)
    for i in range(n): k.sw([A[i], A[(i + 1) % n], C[(i + 1) % n], C[i]], glow, (1.5, 1.35, 1.05))
    k.tube((x, y, z + hh / 2), (x, y, z + hh / 2 + 0.16 * s), r * 1.55, r * 0.25, 6, cell, metal); k.tube((x, y, z - hh / 2 - 0.05 * s), (x, y, z - hh / 2), r * 0.95, r * 1.05, 6, cell, metal)
    if k.far: return
    for i in range(n): k.tube(A[i], C[i], 0.014 * s, 0.014 * s, 4, cell, metal, cap=False)
    k.tube(V((x, y, z + hh / 2 + 0.1 * s)), V((x, y, z + hh / 2 + 0.16 * s + chain)), 0.012, 0.012, 4, cell, metal, cap=False)
def lamp_arm(b, F, u, z, out=0.7, name=None, **kw):
    """an iron arm on a wall with a lantern"""
    k = b.k; a = F.P(u, z, 0); e = F.P(u, z, out); m = {"cell": kw.get("cell", IRON), "tint": kw.get("metal", (0.75, 0.72, 0.7))}
    k.tube(a, e, 0.025, 0.02, 5, m["cell"], m["tint"])
    if not k.far: k.tube(F.P(u, z - 0.42, 0), F.P(u, z - 0.03, out * 0.7), 0.018, 0.018, 4, m["cell"], m["tint"]); F.box(u, z - 0.2, 0, 0.12, 0.6, 0.03, IRON, m["tint"])
    lantern(b, e.x, e.y, z - 0.42, 1.0, name, **kw)
def hay(k, x, y, z=0, sx=1.0, sy=0.62, sz=0.5, turn=0.0):
    M = Matrix.Rotation(turn, 3, "Z"); k.box((x, y, z + sz / 2), (sx, sy, sz), THATCH, mul((1.1, 1.02, 0.9), k.rnd(0.95, 1.12)), M, "z")
    if k.far: return
    for e in (-sx * 0.27, sx * 0.27): k.box(V((x, y, z + sz / 2)) + M @ V((e, 0, 0)), (0.045, sy + 0.025, sz + 0.02), BEAM, (0.8, 0.75, 0.7), M, "z")
    for _ in range(9): tuft(k, V((x, y, z)) + M @ V((k.rnd(-sx, sx) * 0.55, k.rnd(-1, 1) * sy * 0.6, k.R.choice([0.0, 0.0, sz]))), 0.13)
def tuft(k, p, r=0.16, cell=THATCH, tint=(1.05, 0.98, 0.85)):
    a = k.rnd(0, 3.14); d = V((math.cos(a), math.sin(a), 0)) * r; q = [p - d, p + d * 0.6 + Z * 0.01, p + d + Z * r * 0.55, p - d * 0.5 + Z * r * 0.4]
    k.raw(q, cell, [(0.1, 0.1), (0.4, 0.1), (0.45, 0.3), (0.12, 0.3)], tint); k.raw(q[::-1], cell, [(0.12, 0.3), (0.45, 0.3), (0.4, 0.1), (0.1, 0.1)], tint)
def heap(k, x, y, z=0, r=0.8, h=0.45, cell=THATCH, tint=(1.05, 0.98, 0.86), n=10):
    A = [V((x + r * k.rnd(0.85, 1.12) * math.cos(6.2832 * i / n), y + r * k.rnd(0.8, 1.1) * math.sin(6.2832 * i / n), z + 0.01)) for i in range(n)]; C = [V((x, y, z)).lerp(a, 0.55) + Z * h * k.rnd(0.6, 0.85) for a in A]; top = V((x, y, z + h))
    for i in range(n):
        j = (i + 1) % n; k.raw([A[i], A[j], C[j], C[i]], cell, [(i / n, 0.0), ((i + 1) / n, 0.0), ((i + 1) / n, 0.35), (i / n, 0.35)], tuple(0.85 * t for t in tint)); k.raw([C[i], C[j], top], cell, [(i / n, 0.35), ((i + 1) / n, 0.35), ((i + .5) / n, 0.7)], tint)
    if not k.far:
        for _ in range(16): a = k.rnd(0, 6.28); q = r * k.rnd(0.6, 1.25); tuft(k, V((x + q * math.cos(a), y + q * math.sin(a), z + max(0.0, h * (1 - q / r) * 0.8))), 0.2, cell, tint)
def trough(b, x, y, turn=0, L=2.2, w=0.75, h=0.62, water=True, wood=False, hayin=False):
    k = b.k
    with b.at(x, y, 0, turn):
        c, t = (PLANK, (1.0, 0.95, 0.88)) if wood else (REDSTONE, (1, 1, 1)); b.H.box(-L / 2, -w / 2, -0.5, L / 2, w / 2, h)
        for s in (-1, 1): k.box((0, s * (w / 2 - 0.07), h / 2 - 0.1), (L, 0.14, h + 0.2), c, mul(t, k.rnd(0.94, 1.08)), skip="z"); k.box((s * (L / 2 - 0.08), 0, h / 2 - 0.1), (0.16, w - 0.28, h + 0.2), c, t, skip="z")
        q = [(-L / 2 + .1, -w / 2 + .1, h - 0.12), (L / 2 - .1, -w / 2 + .1, h - 0.12), (L / 2 - .1, w / 2 - .1, h - 0.12), (-L / 2 + .1, w / 2 - .1, h - 0.12)]
        if hayin: k.quad(*q, THATCH, (0.95, 0.9, 0.8)); [tuft(k, V((k.rnd(-L, L) * 0.42, k.rnd(-w, w) * 0.3, h - 0.1)), 0.22) for _ in range(0 if k.far else 12)]
        else:
            k.sw([V(p) for p in q], "teal" if not k.worn else "soot", (0.62, 0.72, 0.9) if not k.worn else (1.3, 1.2, .9))
            if not k.far:      # light on the water
                for i in range(3): u = -L * 0.3 + i * L * 0.27; k.sw([V((u, -0.1, h - .115)), V((u + 0.36, -0.13, h - .115)), V((u + 0.42, -0.09, h - .115)), V((u + 0.05, -0.06, h - .115))], "silver", (0.9, 0.95, 1.0))
def rail(b, x, y, turn=0, L=2.6, h=1.12, tint=WOOD, rings=True, roundbar=False):
    """a hitching rail"""
    k = b.k
    with b.at(x, y, 0, turn):
        for s in (-1, 1):
            post(k, s * (L / 2 - 0.12), 0, h + 0.12, 0.17, tint=tint)
        k.tube((-L / 2 - 0.12, 0, h - 0.06), (L / 2 + 0.12, 0, h - 0.06), 0.09, 0.08, 7, BEAM, tuple(1.1 * t for t in tint))
        b.H.box(-L / 2, -0.09, -0.2, L / 2, 0.09, h)
        if rings and not k.far:
            for u in (-L * 0.22, L * 0.2): k.tube((u, -0.12, h - 0.16), (u, 0.12, h - 0.02), 0.03, 0.03, 5, SWATCH, sw="sack", cap=False); k.tube((u, -0.1, h - 0.16), (u + 0.05, -0.12, h - 0.62), 0.018, 0.012, 4, SWATCH, sw="sack")
        b.tell("tie", 0, 0, 0, turn=0)
def wheel(k, c, axis, r=0.55, spokes=10, th=0.09, tint=(1.05, 1.0, 0.95)):
    c = V(c); A = V(axis).normalized(); X = A.orthogonal().normalized(); Y = A.cross(X); n = 16 if not k.far else 8; P = lambda t, rr: c + X * (rr * math.cos(t)) + Y * (rr * math.sin(t))
    for i in range(n):
        a, e = 6.2832 * i / n, 6.2832 * (i + 1) / n; o = A * th / 2
        for s in (-1, 1):
            q = [P(a, r * 0.84) + o * s, P(a, r) + o * s, P(e, r) + o * s, P(e, r * 0.84) + o * s]; k.raw(q if s < 0 else q[::-1], BEAM, [(0.1, 0.1), (0.1, 0.2), (0.4, 0.2), (0.4, 0.1)], tint)
        k.raw([P(a, r) - o, P(e, r) - o, P(e, r) + o, P(a, r) + o][::-1], IRON, [(0, 0), (1, 0), (1, .2), (0, .2)], (0.8, 0.8, 0.85)); k.raw([P(a, r * .84) - o, P(e, r * .84) - o, P(e, r * .84) + o, P(a, r * .84) + o], BEAM, [(0, 0), (1, 0), (1, .2), (0, .2)], tuple(0.7 * t for t in tint))
    for i in range(spokes if not k.far else 4): a = 6.2832 * i / spokes; k.tube(P(a, 0.05), P(a, r * 0.86), 0.034, 0.026, 5, BEAM, tint, cap=False)
    k.tube(c - A * th, c + A * th, 0.105, 0.09, 8, BEAM, tuple(0.85 * t for t in tint)); k.tube(c + A * th * 0.9, c + A * th * 1.2, 0.05, 0.05, 6, IRON)
def cart(b, x, y, turn=0, load=("barrel", "sack"), s=1.0):
    """a two-wheeled cart resting on its shafts"""
    k = b.k; load = () if k.worn else load
    with b.at(x, y, 0, turn):
        L, W, z = 1.9, 1.05, 0.72; b.H.box(-L / 2, -W / 2 - 0.15, 0.0, L / 2, W / 2 + 0.15, 1.15)
        for i in range(5): k.box((0, -W / 2 + (i + .5) * W / 5, z), (L, W / 5 - 0.012, 0.06), PLANK, sh(k, 0.12))
        for s_ in (-1, 1):
            for j in range(2): k.box((0, s_ * W / 2, z + 0.16 + j * 0.2), (L, 0.05, 0.17), PLANK, sh(k, 0.12))
            for u in (-L / 2 + 0.08, 0, L / 2 - 0.08): k.box((u, s_ * (W / 2 + 0.05), z + 0.2), (0.08, 0.06, 0.62), BEAM, WOOD)
            k.beam((L / 2 - 0.1, s_ * (W / 2 - 0.05), z - 0.05), (L / 2 + 1.55, s_ * (W / 2 - 0.12), 0.1), 0.09, 0.09, (0, 0, 1), BEAM, WOOD) if not k.far else None
            wheel(k, (-0.12, s_ * (W / 2 + 0.17), 0.58), (0, s_, 0), 0.58)
        for u in (-L / 2, L / 2):
            for j in range(2): k.box((u, 0, z + 0.16 + j * 0.2), (0.05, W, 0.17), PLANK, sh(k, 0.12))
        k.tube((-0.12, -W / 2 - 0.2, 0.58), (-0.12, W / 2 + 0.2, 0.58), 0.05, 0.05, 6, BEAM)
        if k.far: return
        if "barrel" in load: inside.barrel(k, -0.5, 0.1, z + 0.03, 0.3, 0.75); 
        if "sack" in load: inside.sack(k, 0.15, -0.18, z + 0.03, 0.26); inside.sack(k, 0.55, 0.2, z + 0.03, 0.27)
        if "hay" in load: hay(k, 0, 0, z + 0.03, 1.6, 0.9, 0.55)
def crate(k, x, y, z=0.0, a=0.62, turn=0.0, h=None):
    if getattr(k, "worn", False) and (z > .3 or k.R.random() < .6): return
    h = h or a; M = Matrix.Rotation(turn, 3, "Z"); c = V((x, y, z)); t = sh(k, 0.1); P = lambda u, v, w: c + M @ V((u, v, w)); k.box((x, y, z + h / 2), (a - 0.05, a - 0.05, h - 0.02), PLANK, t, M, "z")
    if k.far: return
    for u in (-1, 1):
        for v in (-1, 1): k.box(P(u * (a / 2 - 0.035), v * (a / 2 - 0.035), h / 2), (0.075, 0.075, h), BEAM, t, M, "z")
        for w in (0.04, h - 0.04):
            k.box(P(0, u * (a / 2 - 0.02), w), (a, 0.05, 0.085), BEAM, t, M, ""); k.box(P(u * (a / 2 - 0.02), 0, w), (0.05, a, 0.085), BEAM, t, M, "")
        s, k.solid = k.solid, True; k.beam(P(-a / 2 + 0.08, u * (a / 2 - 0.01), 0.08), P(a / 2 - 0.08, u * (a / 2 - 0.01), h - 0.08), 0.07, 0.03, M @ V((0, u, 0)), BEAM, t); k.solid = s
def well(b, x, y, turn=0, r=0.85, h=0.85, n=13, kind="roof", cell=REDSTONE, tint=(1, 1, 1), roofcell=BROWN, wood=WOOD, apron=True, skin="slate"):
    """a draw well: ring of dressed stones, posts, windlass, bucket on its rope; kind roof / frame"""
    k = b.k
    with b.at(x, y, 0, turn):
        b.H.box(-r * 0.92, -r * 0.92, -0.5, r * 0.92, r * 0.92, h)
        rows = 3; m = n if not k.far else 7
        for c in range(rows):
            for i in range(m):
                a = 6.2832 * (i + 0.5 * (c % 2)) / m; M = Matrix.Rotation(a + math.pi / 2, 3, "Z"); f = k.rnd(0.86, 1.12); hh = (h - 0.14) / rows
                rock(k, (r * math.cos(a) * 0.94, r * math.sin(a) * 0.94, c * hh + hh / 2 - 0.03), (6.2832 * r / m * 1.02, 0.3, hh * 1.0), M, cell, tuple(f * t for t in tint), 0.1, "zxX")
        for i in range(m): a = 6.2832 * (i + .25) / m; f = k.rnd(1.0, 1.18); rock(k, (r * math.cos(a) * 0.95, r * math.sin(a) * 0.95, h - 0.07), (6.2832 * r / m * 1.02, 0.42, 0.17), Matrix.Rotation(a + math.pi / 2, 3, "Z"), cell, tuple(f * t for t in tint), 0.07, "z")
        disc = [V((r * 0.86 * math.cos(6.2832 * i / 14), r * 0.86 * math.sin(6.2832 * i / 14), h * 0.62)) for i in range(14)]; k.sw(disc, "teal", (0.62, 0.8, 1.05))
        if not k.far: k.sw([V((-0.3, -0.25, h * .625)), V((0.15, -0.33, h * .625)), V((0.22, -0.26, h * .625)), V((-0.2, -0.18, h * .625))], "silver")
        if apron and not k.far:
            for i in range(26): a = k.rnd(0, 6.28); q = r * k.rnd(1.35, 2.0); w = k.rnd(0.35, 0.62); rock(k, (q * math.cos(a), q * math.sin(a), -0.05), (w, w * k.rnd(0.7, 1.0), 0.16), Matrix.Rotation(k.rnd(0, 3), 3, "Z"), cell, mul(tint, k.rnd(0.85, 1.05)), 0.2, "z")
        if kind == "bare":
            if not k.far: lathe(k, r * .95, -.5, h + .02, [(0, 0), (.13, 0), (.17, .27), (.145, .27), (.12, .05), (0, .05)], 12, PLANK, (1.1, 1, .9))
            return
        px = r * 0.98; H = 2.35 if kind == "roof" else 2.15
        for s in (-1, 1): post(k, s * px, 0, H, 0.17, 0.0, tint=wood)
        k.box((0, 0, H - 0.02), (2 * px + (0.5 if kind != "roof" else 0.3), 0.19, 0.18), BEAM, wood)
        wz = 1.62 if kind == "roof" else H - 0.42
        if kind == "roof" or kind == "windlass":
            k.tube((-px, 0, wz), (px + 0.25, 0, wz), 0.085, 0.085, 8, BEAM, tuple(1.1 * t for t in wood))
            if not k.far:
                for u in range(5): k.tube((-0.16 + u * 0.06, 0, wz), (-0.11 + u * 0.06, 0, wz), 0.11, 0.11, 9, SWATCH, sw="sack")
                k.tube((px + 0.25, 0, wz), (px + 0.25, -0.26, wz - 0.14), 0.025, 0.025, 5, IRON); k.tube((px + 0.25, -0.26, wz - 0.14), (px + 0.5, -0.26, wz - 0.14), 0.03, 0.03, 5, BEAM)
        else: k.tube((0, -0.05, wz + 0.02), (0, 0.05, wz + 0.02), 0.17, 0.17, 10, BEAM, wood)
        if not k.far:
            old = k.part; k.part = "bucket"; zb = h + 0.12; k.origins["bucket"] = (0, -0.09, wz)
            k.tube((0, -0.09, wz), (0, -0.09, zb + 0.44), 0.016, 0.016, 4, SWATCH, sw="sack", cap=False); lathe(k, 0, -0.09, zb, [(0.0, 0.0), (0.13, 0.0), (0.17, 0.27), (0.145, 0.27), (0.12, 0.05), (0.0, 0.05)], 12, PLANK, (1.1, 1.0, 0.9))
            for zz in (0.05, 0.2): lathe(k, 0, -0.09, zb + zz, [(0.142 + zz * 0.13, 0.0), (0.147 + zz * 0.13, 0.03)], 12, IRON)
            for s in (-1, 1): k.tube((s * 0.165, -0.09, zb + 0.25), (0, -0.09, zb + 0.46), 0.01, 0.01, 4, IRON, cap=False)
            k.part = old
        if kind == "roof":
            W, Rr = px + 0.42, 0.95; zr = H + 0.78; ze = H - 0.02
            if not k.far:
                for s in (-1, 1):
                    brace(k, (s * px, 0, H - 0.6), (s * px, -0.62, H + 0.12), (1, 0, 0), 0.09, wood); brace(k, (s * px, 0, H - 0.6), (s * px, 0.62, H + 0.12), (1, 0, 0), 0.09, wood)
                    tri = [V((s * (W - 0.18), -Rr + 0.12, ze + 0.05)), V((s * (W - 0.18), Rr - 0.12, ze + 0.05)), V((s * (W - 0.18), 0, zr - 0.06))]; k.raw(tri if s > 0 else tri[::-1], PLANK, [(0.1, 0.1), (0.9, 0.1), (0.5, 0.6)], (0.95, 0.9, 0.85)); k.raw(tri[::-1] if s > 0 else tri, PLANK, [(0.5, 0.6), (0.9, 0.1), (0.1, 0.1)], (0.6, 0.56, 0.52))
            slope(k, (-W, -Rr, ze), (W, -Rr, ze), (-W, 0, zr), (W, 0, zr), roofcell, kind=skin, tw=0.3, ch=0.34, under=(1.1, 0, 1), seed=5); slope(k, (W, Rr, ze), (-W, Rr, ze), (W, 0, zr), (-W, 0, zr), roofcell, kind=skin, tw=0.3, ch=0.34, under=(1.1, 0, 1), seed=6)
            ridge_stones(k, (-W, 0, zr + 0.03), (W, 0, zr + 0.03), roofcell if skin == "pan" else BEAM, r=0.1, step=0.5)
def horseshoe(k, F, u, z, r=0.2, o=0.04, th=0.035, cell=IRON, sw=None, tint=(1.3, 1.3, 1.35)):
    P = [(-0.72, -1.0), (-0.95, -0.3), (-0.85, 0.35), (-0.45, 0.85), (0, 1.0), (0.45, 0.85), (0.85, 0.35), (0.95, -0.3), (0.72, -1.0)]
    for (a, c), (d, e) in zip(P, P[1:]): k.tube(F.P(u + a * r, z + c * r, o), F.P(u + d * r, z + e * r, o), th, th, 5, cell if sw is None else SWATCH, tint, sw=sw)
def signboard(b, F, u, z, out=1.0, w=0.95, h=0.8, draw=None, frame_=BEAM, iron_=(0.75, 0.75, 0.8), field=(0.95, 0.9, 0.82), cell=PLANK, arm=BEAM):
    """a sign on an arm, no letters: node 'sign' (hangs from its origin, may swing); draw(P, side) puts the picture on both faces"""
    k = b.k; k.beam(F.P(u, z, 0), F.P(u, z, out + 0.12), 0.1, 0.1, Z, arm, WOOD) if arm == BEAM else k.tube(F.P(u, z, 0), F.P(u, z, out + 0.12), 0.03, 0.025, 6, arm, iron_)
    if not k.far: brace(k, F.P(u, z - 0.55, 0.02), F.P(u, z - 0.04, 0.55), F.U, 0.07) if arm == BEAM else k.tube(F.P(u, z - 0.5, 0), F.P(u, z - 0.02, 0.5), 0.02, 0.02, 5, arm, iron_)
    if k.worn: return
    old = k.part; k.part = "sign"; k.origins["sign"] = tuple(F.P(u, z - 0.08, out / 2 + 0.05)); m = out / 2 + 0.08; M = Matrix((F.N, F.U, Z)).transposed(); zc = z - 0.24 - h / 2
    for e in (-0.32, 0.32): k.tube(F.P(u, z - 0.05, m + e), F.P(u, z - 0.26, m + e), 0.014, 0.014, 4, IRON, iron_, cap=False)
    k.box(F.P(u, zc, m), (w, 0.07, h), cell, field, M, "")
    if not k.far:
        for e in (-1, 1): k.box(F.P(u, zc + e * h / 2, m), (w + 0.1, 0.1, 0.075), frame_, WOOD, M, ""); k.box(F.P(u, zc, m + e * w / 2), (0.075, 0.1, h + 0.07), frame_, WOOD, M, "")
        if draw:
            for s in (-1, 1): draw(lambda a, c, o=0.042: F.P(u, zc + c * h / 2, m - s * a * w / 2) + F.U * (s * o), s)
    k.part = old
def poly2(k, P, pts, name, s, o=0.042, t=1.0):      # a flat figure on a sign (points as seen from its own side)
    q = [P(a, c, o) for a, c in pts]; n = (q[1] - q[0]).cross(q[2] - q[0]); 
    k.sw(q, name, (t, t, t)); k.sw(q[::-1], name, (t, t, t))
stone_wall = ruined(stone_wall)
def ground(b, pts, cell=DARK, z=0.02, tint=(1, 1, 1), step=2.0, name="yard"):
    """the trodden earth of the yard: a node of its own ('yard'), so that the land can be painted instead"""
    k = b.k; b.yards.append([tuple(k.M @ V((x, y, 0)))[:2] for x, y in pts]); old = k.part; k.part = name; k.poly((0, 0, z), (1, 0, 0), (0, 1, 0), pts, cell, tint); k.part = old
