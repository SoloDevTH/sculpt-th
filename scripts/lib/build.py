"""The builder: B(kind, 6, form) = one piece; walls with rooms behind them, openings, floors, stairs, slates and pans laid one by one, gables, dormers.  Plan axes: x right, y back, z up, front to -y.  form: in (one can walk in; also writes hull and json), near, far"""
import sys, os, math, json, random
from contextlib import contextmanager
from mathutils import Vector as V, Matrix
from kit import *
from parts import *
import inside, furnish
from inside import Hull, block, lathe, turned
from cfg import OUT, ATLAS
T = 0.30
WORN = None      # the name of a decayed piece while one is built
def run_of(z0, z1, run=0.27): return (math.ceil((z1 - z0) / 0.272) - 1) * run
class B:
    """one piece: k = what is seen, H = what stops a walker, js = what a program is told: doors, rooms, stairs, lamps, smoke"""
    band = None; tone = (1, 1, 1); jut = 0
    def __init__(b, kind, group, form="in", seed=None):
        kind = WORN or kind; b.kind = kind; b.yards = []; b.group = group; b.form = form; b.far = form == "far"; b.inside = form == "in"
        k = b.k = K(seed=seed or sum(map(ord, kind)), far=b.far); k.group = group; k.inside = T if b.inside else 0; k.shutters = False; k.worn = bool(WORN); k.poor = k.worn
        b.H = Hull(); b.js = {"in": True, "rooms": [], "stairs": [], "doors": [], "lamps": [], "smoke": [], "horses": [], "people": [], "gates": [], "tie": []}; b.inners = []; b.incell = PLASTER; b.intint = (0.97, 0.94, 0.88); b.R = random.Random(7); b.gs = []; b.keep = []; b.turn = 0; b.own = set()
    @contextmanager
    def at(b, x=0, y=0, z=0, turn=0, mirror=False):
        M = Matrix.Translation(V((x, y, z))) @ Matrix.Rotation(math.radians(turn), 4, "Z")
        if mirror: M = M @ Matrix.Diagonal(V((-1, 1, 1, 1)))
        old = b.k.M, b.k.flip; ot = b.turn; b.turn = ot + turn
        b.k.R.seed(int(1e4 + x * 971 + y * 313 + z * 37 + turn * 7 + mirror)); b.k.M = old[0] @ M; b.k.flip = old[1] != mirror; b.H.k.M = b.k.M; b.H.k.flip = b.k.flip
        yield b
        b.k.M, b.k.flip = old; b.H.k.M, b.H.k.flip = old; b.turn = ot; b.k.R.seed(int(2e4 + x * 971 + y * 313 + z * 37 + turn * 7 + mirror))
    def w(b, x, y, z=0.0): return [round(c, 2) for c in b.k.M @ V((x, y, z))]
    def tell(b, what, x, y, z=0.0, **kw):
        if "turn" in kw: kw["turn"] = (kw["turn"] + b.turn) % 360
        b.js[what].append({"p": b.w(x, y, z), **kw} if kw else b.w(x, y, z))
    def room(b, kind, z, h, x0, x1, y0, y1): b.js["rooms"].append({"k": kind, "z": round(z + b.k.M[2][3], 2), "h": round(h, 2), "o": [b.w(*p)[:2] for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]})
    def light(b, name, x, y, z): b.k.empties[name] = (x, y, z)
    # ------------------------------------------------ walls
    def wall(b, p0, p1, z0, z1, cell, ops=(), trim=(T, T), tint=(1, 1, 1), low=None, inner=True, incell=None, zin=None, hull=True, frame=None, fz=None):
        """one storey of one side, seen from outside left to right.  ops: (kind, u, z, w, h, {..}); low: how far the face goes under z0"""
        k = b.k; k.R.seed(int(3e4 + p0[0] * 613 + p0[1] * 271 + p1[0] * 59 + z0 * 11)); F = Face(k, p0, p1); z00 = z0 if low is None else low; ways = []
        for o in ops: F.hole(*o[1:5]); (ways.append(F.holes[-1]) if o[0] in ("door", "way", "tdoor") else None)
        F.panel(z00, z1, cell, tint=tint, holes=F.holes); F.paneled = (z0, z1, cell)
        for o in ops: getattr(b, "op_" + o[0])(F, *o[1:5], cell=cell, **(o[5] if len(o) > 5 else {}))
        if not b.inside: k.sw(F.q(0, z00, F.L, z1, -.36), "dbrown", (.6, .55, .5))      # no light through the joints of the hollow forms
        if hull:
            hz = -1.6 if z00 < 0 or z0 <= 0 else z0
            b.H.wall(p0, p1, hz, z1, ways)
        G = None
        if inner:
            a = F.p0 + F.U * (F.L - trim[1]) - F.N * T; c = F.p0 + F.U * trim[0] - F.N * T; G = Face(k, (a.x, a.y), (c.x, c.y)); L = F.L - trim[1]; zi = zin if zin is not None else (0.18 if z0 <= 0 else z0)
            G.holes = [(L - h[2], h[1], L - h[0], h[3]) for h in F.holes if (h not in b.shut)]
            b.gs.append(G)
            if b.inside: G.panel(zi, z1, incell or b.incell, tint=b.intint, holes=G.holes); b.inners.append((G, list(G.holes), zi, z1))
            if hull:
                b.H.wall((a.x, a.y), (c.x, c.y), hz, z1, [(L - h[2], h[1], L - h[0], h[3]) for h in ways])
                for h in ways:      # jambs, sill and head of the way through
                    q = lambda u, z, o: tuple(F.P(u, z, o)); H = b.H
                    H.quad(q(h[0], h[1], -T), q(h[0], h[1], 0), q(h[0], h[3], 0), q(h[0], h[3], -T)); H.quad(q(h[2], h[1], 0), q(h[2], h[1], -T), q(h[2], h[3], -T), q(h[2], h[3], 0))
                    H.quad(q(h[0], h[1], 0), q(h[2], h[1], 0), q(h[2], h[1], -T), q(h[0], h[1], -T)); H.quad(q(h[0], h[3], -T), q(h[2], h[3], -T), q(h[2], h[3], 0), q(h[0], h[3], 0))
        F.G = G; return F
    shut = ()
    def op_win(b, F, u, z, w, h, cell, shutter=None, **kw):
        k = b.k
        if k.worn and random.Random(int(u * 131 + z * 17 + F.p0.x * 41 + F.p0.y * 23)).random() < .45: s_, k.inside = k.inside, (T if b.inside else 0); k.shutters = False; F.window(u, z, w, h, wall=cell, boarded=not b.inside, lead=kw.get("lead", False)); (b.inside) and [F.beam(u - w / 2 - .12, z + h * t - a, u + w / 2 + .12, z + h * t + a, .2, .05, .01 + i * .012) for i, (t, a) in enumerate(((.2, .08), (.52, -.12), (.8, .05)))]; k.inside = s_; return
        k.shutters = bool(shutter); F.window(u, z, w, h, wall=cell, shut=shutter, **kw); k.shutters = False
    def op_door(b, F, u, z, w, h, cell, name="door", arch=False, stone=True, steps=True):
        k = b.k; k.doorpart = name; F.door(u, z, w, h, arch=arch, stone=stone, wall=cell); n = name[5:]
        p = b.k.M @ F.P(u, z, 0); o = (b.k.M.to_3x3() @ F.N); b.js["doors"].append({"n": n, "p": [round(c, 2) for c in p], "w": w, "h": h, "out": [round(o.x, 3), round(o.y, 3)]})
        if name == "door": b.js["door"] = [round(p.x, 3), round(p.y, 3), w, h]
        if steps and not k.far: F.steps(u, z)
    def op_way(b, F, u, z, w, h, cell, frame=True):
        if b.far: return
        F.reveal(u - w / 2, z, u + w / 2, z + h, T, PLANK, back=not b.inside)
        if frame and b.inside:
            for o, d in ((0.0, 0.05), (-T - 0.05, 0.05)):
                for e in (-w / 2 - 0.07, w / 2 + 0.07): F.box(u + e, z + h / 2, o, 0.14, h, d, BEAM, skip="")
                F.box(u, z + h + 0.08, o, w + 0.36, 0.16, d, BEAM, skip="")
    def op_none(b, F, u, z, w, h, cell): b.k.filled.append((F.p0.copy(), F.U.copy(), (round(u - w / 2, 3), round(z, 3))))
    # ------------------------------------------------ floors, stairs, partitions (only in the form with rooms, their hull always)
    def rooms(b): return b.inside
    def floor(b, z, x0, x1, y0, y1, hole=None, ceil=True, stone=None, out=False):
        kk = b.k if b.inside or out else _Mute(b.k)
        if stone is not None:
            for a, c, d, e in inside.around(x0, x1, y0, y1, hole):
                b.H.quad((a, d, z), (c, d, z), (c, e, z), (a, e, z)); kk.quad((a, d, z), (c, d, z), (c, e, z), (a, e, z), stone, (0.86, 0.84, 0.8))
        else: inside.floor(kk, b.H, z, x0, x1, y0, y1, hole, ceil=ceil, beams=ceil)
    def lid(b, z, x0, x1, y0, y1, hull=False):      # the ceiling of the uppermost rooms
        q = [(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)]
        if b.inside:
            b.k.quad(*q, PLANK, (0.66, 0.6, 0.52)); y = y0 + 0.8
            while y < y1 - 0.4: block(b.k, x0, y - 0.09, z - 0.18, x1, y + 0.09, z, BEAM, skip="Z"); y += 1.6
        b.H.quad(*q)
    def do(b, fn, *a, **kw):
        """a thing of the rooms: fn(k, H, ...) or fn(k, ...)"""
        import inspect
        kk = b.k if b.inside else _Mute(b.k); n = list(inspect.signature(fn).parameters)
        return fn(kk, b.H, *a, **kw) if len(n) > 1 and n[1] in ("H", "H_") else fn(kk, *a, **kw)
    def stairs(b, x, y, z0, z1, turn=0, w=1.1, sides=(-1, 1), run=0.27, flight=True):
        """the foot at x, y; climbs towards -y (turn 0).  Returns nothing; the opening of the floor above is the caller's"""
        n = math.ceil((z1 - z0) / 0.272)
        with b.at(x, y, 0, turn):
            b.do(inside.stair, -w / 2, w / 2, 0, z0, z1, n, run, sides); top = -(n - 1) * run
            b.js["stairs"].append({"from": round(z0 + b.k.M[2][3], 2), "to": round(z1 + b.k.M[2][3], 2), "p": b.w(0, 0.3)[:2], "top": b.w(0, top - 0.3)[:2]})
        return (n - 1) * run
    # ------------------------------------------------ out
    def dress(b, fn):
        """hang things on the walls built so far, in the frame in force, then forget these walls"""
        for G, hs, zi, z1 in b.inners: fn(b, G, hs, zi)
        b.inners = []; b.keep = []
    def overgrown(b):
        """grass and bushes in the yard, webs in the rooms, most lamps out"""
        k = b.k; k.M = Matrix.Identity(4); k.flip = False; b.H.k.M = k.M; b.H.k.flip = False
        for n in [n for n in k.empties if n.startswith("light_") and n not in ("light_hearth", "light_lamp_door", "light_lamp_0")]: dict.pop(k.empties, n)
        b.js["lamps"] = b.js["lamps"][:1]; b.js["smoke"] = b.js["smoke"][:1]; b.js["horses"] = b.js["horses"][:1]; b.js["people"] = b.js["people"][:1]; b.js["worn"] = True
        if k.far: return
        inn = lambda p, q: sum(((q[i][1] > p[1]) != (q[(i + 1) % len(q)][1] > p[1])) and p[0] < (q[(i + 1) % len(q)][0] - q[i][0]) * (p[1] - q[i][1]) / (q[(i + 1) % len(q)][1] - q[i][1]) + q[i][0] for i in range(len(q))) % 2
        for q in b.yards:
            x0, x1, y0, y1 = min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)
            for _ in range(int((x1 - x0) * (y1 - y0) * .8)):
                p = (k.rnd(x0, x1), k.rnd(y0, y1))
                if not inn(p, q) or math.sin(p[0] * .8) + math.sin(p[1] * .9 + 1) + k.rnd(-.8, .8) < .1: continue
                if k.R.random() < .5: k.leafs((p[0], p[1], .14), (0, 0, 1), k.rnd(.16, .34), 2, (1, 1, .75))
                else:
                    for _i in range(8): t = V((k.rnd(-.16, .16), k.rnd(-.16, .16), k.rnd(.25, .6))); o = V((p[0] + k.rnd(-.22, .22), p[1] + k.rnd(-.22, .22), 0)); s = V((.02, .012, 0)); Q = [o - s, o + s, o + t]; k.raw(Q, THATCH, [(.1, .1), (.13, .1), (.12, .5)], (.8, .95, .5)); k.raw(Q[::-1], THATCH, [(.12, .5), (.13, .1), (.1, .1)], (.8, .95, .5))
    def save(b, w, d, h, extra=None):
        if b.k.worn: b.overgrown()
        if b.inside:
            e = b.k.empties; hang = {n: p for n, p in e.items() if n not in b.own and "lamp" in n}; keep = dict(e); dict.clear(e); dict.update(e, hang); inside.lamps(b.k); dict.clear(e); dict.update(e, keep)
        p = os.path.join(OUT, b.kind + {"in": "_in", "near": "", "far": "_far"}[b.form] + ".glb"); n = b.k.export(p)
        if not b.far:
            for F in getattr(b.k, "faces", []):
                for q in F.holes:
                    at = (round(q[0], 3), round(q[1], 3))
                    if not any(a == at and (pp - F.p0).length < 0.01 and (U - F.U).length < 0.01 for pp, U, a in b.k.filled) and not any(F is q_ for q_ in b.gs): print("[kit] OPEN HOLE", b.kind, tuple(F.p0), at)
        if b.inside:
            m = b.H.export(os.path.join(OUT, b.kind + "_hull.glb")); js = b.js; js["windows"] = [{"n": q["n"], "p": [round(c, 3) for c in q["p"]], "w": round(q["w"], 2), "h": round(q["h"], 2), "out": [round(q["out"].x, 2), round(q["out"].y, 2)]} for q in b.k.windows]
            js["house_door"] = js.get("door")
            if js["gates"]: g_ = js["gates"][0]; js["door"] = [g_["p"][0], g_["p"][1], g_["w"], g_["h"]]      # one comes in by the gate of the yard, from the road (-y)
            js.update({"w": w, "d": d, "h": h, "axes": "x right, y back: front to -y (glb z = -y); doors p = [x, y, z], sill 0.18", "atlas": ATLAS, "triangles_in": n, "triangles_hull": m}); js.update(extra or {})
            json.dump(js, open(os.path.join(OUT, b.kind + ".json"), "w"), indent=1)
        return n
class _Mute:
    """a k that draws nothing: the closed form asks the same of the furniture, only the hull keeps it"""
    def __init__(s, k): s.__dict__["_k"] = k
    def raw(s, *a, **kw): pass
    sw = quad = box = beam = tube = extrude = leafs = poly = raw
    def __getattr__(s, n): return getattr(s._k, n)
    def __setattr__(s, n, v): pass
# ---------------------------------------------------------------- roofs
def slope(k, eL, eR, rL, rR, cell, kind="slate", tw=0.36, ch=0.42, skip=None, under=(0.5, 0.0, 1.0), tint=(1, 1, 1), seed=1, worn=0.0, sag=0.0, rows=5, per=8, edge=True):
    """one slope laid tile by tile: eave eL eR (seen from outside, left to right), ridge ends rL rR.  skip(p): True where another roof covers it (p in the frame of the slope's caller)"""
    R = random.Random(seed); eL, eR, rL, rR = map(V, (eL, eR, rL, rR)); U = (eR - eL).normalized(); up = rL - eL; up -= U * up.dot(U); S = up.length; W = up / S; N = U.cross(W).normalized()
    two = lambda p: ((p - eL).dot(U), (p - eL).dot(W)); a, b, c, d = two(eL), two(eR), two(rR), two(rL)
    P = lambda u, v, l=0.0: eL + U * u + W * v + N * l
    lo = lambda v: a[0] + (d[0] - a[0]) * v / S; hi = lambda v: b[0] + (c[0] - b[0]) * v / S
    if k.far:
        if skip is None: k.poly(eL + N * 0.05, U, W, [a, b, c, d], cell, tuple(0.92 * t for t in tint))
        else:
            n, m = max(2, round((b[0] - a[0]) / 1.4)), max(2, round(S / 1.4))
            for j in range(m):
                v0, v1 = S * j / m, S * (j + 1) / m
                for i in range(n):
                    q = [(lo(v0) + (hi(v0) - lo(v0)) * i / n, v0), (lo(v0) + (hi(v0) - lo(v0)) * (i + 1) / n, v0), (lo(v1) + (hi(v1) - lo(v1)) * (i + 1) / n, v1), (lo(v1) + (hi(v1) - lo(v1)) * i / n, v1)]
                    if all(skip(P(*p)) for p in q): continue
                    k.poly(eL + N * 0.05, U, W, q, cell, tuple(0.92 * t for t in tint))
        return P, S
    if under:      # the boards seen from below at the eaves; under = (how far up, from, to as shares of the length)
        v1, f0, f1 = under[0], under[1], under[2]; L = b[0] - a[0]
        if f1 > f0:
            v1 = min(v1, S); lw = lambda v, f: lo(v) + (hi(v) - lo(v)) * f; k.quad(P(lw(0, f1), 0, -0.07), P(lw(0, f0), 0, -0.07), P(lw(v1, f0), v1, -0.07), P(lw(v1, f1), v1, -0.07), PLANK, (0.62, 0.58, 0.54))
    if edge:      # board under the lowest course and along both ends
        for i in range(max(1, round((b[0] - a[0]) / 2.4))):
            n = max(1, round((b[0] - a[0]) / 2.4)); q0, q1 = a[0] + (b[0] - a[0]) * i / n, a[0] + (b[0] - a[0]) * (i + 1) / n
            if skip and skip(P((q0 + q1) / 2, 0.05)): continue
            k.quad(P(q0, 0, -0.07), P(q1, 0, -0.07), P(q1, 0, 0.02), P(q0, 0, 0.02), BEAM, (0.8, 0.78, 0.75))
    nc = max(1, round(S / ch)); ch = S / nc; hs = []
    if getattr(k, "worn", False):
        A_ = (b[0] - a[0]) * S
        for q in range(0 if A_ < 9 else (1 if A_ < 30 else (2 if A_ < 60 else 4))): hs.append((a[0] + (b[0] - a[0]) * R.uniform(.12, .88), S * R.uniform(.12, .8), R.uniform(.55, 1.35), R.uniform(.5, 1.1), R.random() * 6))
    gone = lambda u, v: any(((u - x) / rx) ** 2 + ((v - y) / ry) ** 2 < 1 + .35 * math.sin(3 * math.atan2(v - y, u - x) + p) + .2 * math.sin(7 * math.atan2(v - y, u - x)) for x, y, rx, ry, p in hs)
    for x, y, rx, ry, p in hs:      # the boards under the lost slates, rafters, a black hole in the middle
        cl = lambda u, v: P(min(max(u, lo(max(0, min(S, v))) + .05), hi(max(0, min(S, v))) - .05), max(.05, min(S - .05, v)), 0)
        if skip and skip(cl(x, y)): continue
        n_ = max(2, round(2.6 * rx / .3))
        for i in range(n_): u0 = x - rx * 1.3 + i * 2.6 * rx / n_; w_ = 2.6 * rx / n_ - .02; (R.random() < .82) and k.raw([cl(u0, y - ry * 1.3) + N * .018, cl(u0 + w_, y - ry * 1.3) + N * .018, cl(u0 + w_, y + ry * 1.3) + N * .018, cl(u0, y + ry * 1.3) + N * .018], PLANK, [(.05 + (i % 5) * .1, .015), (.05 + (i % 5) * .1, .11), (.5 + (i % 5) * .1, .11), (.5 + (i % 5) * .1, .015)], (.8 * R.uniform(.7, 1.05),) * 3)
        q = [cl(x + rx * .55 * math.cos(i * .785) * R.uniform(.7, 1.2), y + ry * .55 * math.sin(i * .785) * R.uniform(.7, 1.2)) + N * .03 for i in range(8)]; k.sw(q, "void"); s_, k.solid = k.solid, True
        for i in range(-1, 2): k.beam(cl(x + i * rx * .5, y - ry * .8) + N * .05, cl(x + i * rx * .5 + R.uniform(-.1, .1), y + ry * R.uniform(.1, .8)) + N * .03, .1, .08, N, BEAM, (.8, .76, .72))
        k.solid = s_
    for j in range(nc):
        v0, v1 = j * ch, (j + 1) * ch; x = lo(v0) - R.random() * tw * 0.9 if kind != "pan" else lo(v0) + 0.0
        while x < hi(v0) - 0.02:
            w = tw * (R.uniform(0.8, 1.22) if kind == "slate" else 1.0); x0, x1 = max(x, lo(v0)), min(x + w, hi(v0)); x += w
            if x1 - x0 < 0.05: continue
            t0, t1 = max(x0, lo(v1)), min(x1, hi(v1))
            if t1 - t0 < 0.01 and (x1 < lo(v1) or x0 > hi(v1)): t0 = t1 = min(max(x0, lo(v1)), hi(v1))
            t1 = max(t0, t1); mid = P((x0 + x1) / 2, (v0 + v1) / 2)
            if skip and skip(mid): continue
            if hs and gone((x0 + x1) / 2, (v0 + v1) / 2): continue
            if hs and R.random() < .035: continue
            if worn and R.random() < worn: continue
            cc = cell if not hs or cell not in (SLATE, BROWN, RED) else ({SLATE: SLATE, BROWN: BROWN, RED: MOSSY}[cell] if math.sin(mid.x * .9 + 2 * math.sin(mid.z)) + math.sin(mid.y * 1.1) + R.uniform(-.6, .6) > .2 else cell)
            if cell in (MOSSY, MIXROOF) and math.sin(mid.x * 1.1 + 2 * math.sin(mid.z * .9)) + math.sin(mid.y * 1.3 + mid.z) + R.uniform(-.8, .8) < .55: cc = SLATE if cell == MOSSY else BROWN      # moss grows in patches
            f = R.uniform(0.9, 1.1); t = tuple(min(1.6, q * f) for q in tint); i0, j0 = R.randrange(per), R.randrange(rows); e = 0.012
            uv = lambda u, v: ((i0 + e + u * (1 - 2 * e)) / per, 1 - (j0 + 1 - e - v * (1 - 2 * e)) / rows)
            if kind == "slate":
                d0 = R.uniform(-0.05, 0.03); l0 = 0.058 + R.uniform(0, 0.022); l1 = 0.012; b0, b1 = d0 + R.uniform(-0.012, 0.012), d0
                A, Bq, C, D = P(x0 + 0.008, v0 + b0, l0), P(x1 - 0.008, v0 + b1, l0 + R.uniform(-0.008, 0.008)), P(t1, v1 + 0.02, l1), P(t0, v1 + 0.02, l1)
                k.raw([A, Bq, C, D], cc, [uv(0, 0), uv(1, 0), uv(1, 1), uv(0, 1)], t)
                k.raw([A - N * 0.045, Bq - N * 0.045, Bq, A], cc, [uv(0, 0), uv(1, 0), uv(1, .1), uv(0, .1)], tuple(0.55 * q for q in t))
            else:      # round pans: a back of three planes, its mouth shows dark
                r = 0.095 * tw / 0.3; g = (x1 - x0) / w; pr = [(0.03, 0.0), (0.3, r), (0.7, r), (0.97, 0.0)]; dn = R.uniform(-0.03, 0.02)
                Q = lambda s, v, l: P(x0 + (x1 - x0) * s, v, l); T_ = lambda s, v, l: P(t0 + (t1 - t0) * s, v, l)
                Lo = [Q(s, v0 + dn, h + 0.05) for s, h in pr]; Hi = [T_(s, v1 + 0.03, h * 0.86 + 0.012) for s, h in pr]
                for m in range(3): sh = (0.92, 1.06, 0.8)[m]; k.raw([Lo[m], Lo[m + 1], Hi[m + 1], Hi[m]], cell, [uv(pr[m][0], 0), uv(pr[m + 1][0], 0), uv(pr[m + 1][0], 1), uv(pr[m][0], 1)], tuple(sh * q for q in t))
                k.raw([Lo[0], Lo[1], Lo[2], Lo[3]][::-1] if False else [Lo[0], Lo[3], Lo[2], Lo[1]], cell, [uv(0, 0), uv(1, 0), uv(.7, .1), uv(.3, .1)], tuple(0.42 * q for q in t))
    t_ = (0.55, 0.5, 0.5) if kind == "pan" else (0.34, 0.33, 0.33)      # what lies under the tiles: no light through the joints
    k.poly(eL + N * 0.008, U, W, [a, b, c, d], cell, t_) if skip is None else _under(k, P, lo, hi, S, skip, cell, t_)
    if skip is None or not under: k.quad(P(*b, -0.075), P(*a, -0.075), P(*d, -0.075), P(*c, -0.075), PLANK, (0.6, 0.56, 0.52)) if skip is None else None
    return P, S
def _under(k, P, lo, hi, S, skip, cell, t_=(0.55, 0.5, 0.5)):
    n = max(2, round((hi(0) - lo(0)) / 1.0)); m = max(2, round(S / 1.0))
    for j in range(m):
        for i in range(n):
            f = lambda i, v: lo(v) + (hi(v) - lo(v)) * i / n; v0, v1 = S * j / m, S * (j + 1) / m; q = [P(f(i, v0), v0, 0.012), P(f(i + 1, v0), v0, 0.012), P(f(i + 1, v1), v1, 0.012), P(f(i, v1), v1, 0.012)]
            if all(skip(p) for p in q): continue
            if not any(skip(q[0].lerp(q[1], a / 4).lerp(q[3].lerp(q[2], a / 4), c / 4)) for a in range(5) for c in range(5)): k.quad(*q, cell, t_); continue
            G = lambda a, c: q[0].lerp(q[1], a / 5).lerp(q[3].lerp(q[2], a / 5), c / 5)      # a hole in the roof: small pieces round it
            for a in range(5):
                for c in range(5): skip(G(a + .5, c + .5)) or k.quad(G(a, c), G(a + 1, c), G(a + 1, c + 1), G(a, c + 1), cell, t_)
def ridge_stones(k, a, b, cell, r=0.17, step=0.42, tint=(1, 1, 1), n=6, seed=3):
    a, b = V(a), V(b); d = b - a; L = d.length; d /= L; R = random.Random(seed)
    if k.far: k.tube(a, b, r, r, 4, cell, tint, cap=False); return
    m = max(1, round(L / step)); s = L / m
    for i in range(m): f = R.uniform(0.85, 1.12); k.tube(a + d * (i * s), a + d * ((i + 1) * s + 0.05), r * 1.08, r * 0.92, n, cell, tuple(f * t for t in tint), cap=True)
class Gable:
    """a roof with its ridge along x over x0..x1, y0..y1; H = height of the walls, rh = rise.  z(p) gives the height of the slates over a point"""
    def __init__(g, b, x0, x1, y0, y1, H, rh, ov=0.55, og=0.45, **kw):
        g.b = b; H = H + 0.05; g.x0, g.x1, g.y0, g.y1, g.H, g.rh, g.ov, g.og = x0, x1, y0, y1, H, rh, ov, og; g.kw = kw; g.ym = (y0 + y1) / 2; g.sl = rh / ((y1 - y0) / 2); g.ze = H - ov * g.sl; g.M = b.k.M.copy(); g.Mi = g.M.inverted()
    def top(g, p):      # p in the piece's own frame
        q = g.Mi @ V(p)
        if not (g.x0 - g.og <= q.x <= g.x1 + g.og): return -9.0
        return g.H + g.rh - abs(q.y - g.ym) * g.sl if abs(q.y - g.ym) <= (g.y1 - g.y0) / 2 + g.ov else -9.0
    def lay(g, cell, kind="slate", others=(), front=(0.0, 1.0), back=(0.0, 1.0), barge=(True, True), tint=(1, 1, 1), ridge=None, seed=1, worn=0.0, rcell=None):
        k = g.b.k; x0, x1 = g.x0 - g.og, g.x1 + g.og; zr = g.H + g.rh
        skip = (lambda p: any(o.top(k.M @ p) > (k.M @ p).z + 0.10 for o in others)) if others else None
        kw = dict(g.kw); kw.update(kind=kind, skip=skip, tint=tint, worn=worn)
        F = slope(k, (x0, g.y0 - g.ov, g.ze), (x1, g.y0 - g.ov, g.ze), (x0, g.ym, zr), (x1, g.ym, zr), cell, under=(g.ov * 1.25, *front), seed=seed, **kw)
        Bk = slope(k, (x1, g.y1 + g.ov, g.ze), (x0, g.y1 + g.ov, g.ze), (x1, g.ym, zr), (x0, g.ym, zr), cell, under=(g.ov * 1.25, *back), seed=seed + 1, **kw)
        ra, rb = ridge or (x0, x1); ridge_stones(k, (ra, g.ym, zr + 0.05), (rb, g.ym, zr + 0.05), rcell if rcell is not None else cell, tint=tuple(0.9 * t for t in tint), r=0.15 if kind == "slate" else 0.17)
        if not k.far:
            for on, x, n in ((barge[0], x0, -1), (barge[1], x1, 1)):
                if not on: continue
                for ye in (g.y0 - g.ov, g.y1 + g.ov):
                    k.beam((x + n * 0.0, ye, g.ze - 0.12), (x + n * 0.0, g.ym, zr - 0.10), 0.27, 0.09, (n, 0, 0), BEAM, (0.95, 0.92, 0.9))
                    # the slates' ends and the boards under the overhang
                    q = [(x, ye, g.ze - 0.07), (x - n * g.og, ye, g.ze - 0.07), (x - n * g.og, g.ym, zr - 0.07), (x, g.ym, zr - 0.07)]
                    k.quad(*(q if (n > 0) == (ye < g.ym) else q[::-1]), PLANK, (0.6, 0.56, 0.52))
        return F, Bk
def smooth(p0, p1, bow, n=5):
    """points of a gently bowed timber"""
    p0, p1 = V(p0), V(p1); d = p1 - p0; o = V((-d.y, d.x)).normalized()
    return [p0.lerp(p1, i / n) + o * (bow * math.sin(math.pi * i / n)) for i in range(n + 1)]
def bowed(F, u0, z0, u1, z1, bow=0.18, w=0.17, d=0.075, tint=None):
    k = F.k; P = smooth((u0, z0), (u1, z1), bow, 1 if k.far else 5); t = tint or k.tint(0.08)
    for a, b in zip(P, P[1:]): F.beam(a.x, a.y, b.x, b.y, w, d, tint=t)
def frame(F, z0, z1, posts, braces=(), rails=(), sill=0.24, w=0.2):
    """the timbers of one storey: braces (u0, z share, u1, z share, bow)"""
    k = F.k; F.beam(-0.02, z0 + sill / 2, F.L + 0.02, z0 + sill / 2, sill, 0.12); F.beam(-0.02, z1 - 0.24, F.L + 0.02, z1 - 0.24, 0.22, 0.12)
    if k.far:
        for u in (0.1, F.L - 0.1): F.beam(u, z0, u, z1, w, 0.09)
        return
    for u in [0.1, F.L - 0.1] + list(posts): F.beam(u, z0 + sill, u, z1 - 0.32, w, 0.1 + k.rnd(0, 0.012))
    h = z1 - z0 - sill - 0.34; Zz = lambda s: z0 + sill + s * h
    for q in braces: bowed(F, q[0], Zz(q[1]), q[2], Zz(q[3]), q[4] if len(q) > 4 else 0.16)
    for u0, u1, s in rails: F.beam(u0, Zz(s), u1, Zz(s), 0.15, 0.085)
def gable_wall(b, p0, p1, H, rh, cell, window=None, inner=False, timber=True, opts=None):
    """the triangle over a wall: p0 p1 left to right from outside"""
    k = b.k; F = Face(k, p0, p1); L = F.L; top = lambda u: H + rh * (1 - abs(2 * u / L - 1)); hs = []
    if window: w, h, z = window; hs = [F.hole(L / 2, z, w, h)]
    cuts = sorted({0, L, L / 2} | {h[0] for h in hs} | {h[2] for h in hs})
    for a, c in zip(cuts, cuts[1:]):
        o = next((q for q in hs if q[0] <= a + 1e-6 and c - 1e-6 <= q[2]), None)
        if o: F.tri([(a, H), (c, H), (c, o[1]), (a, o[1])], cell); F.tri([(a, o[3]), (c, o[3]), (c, top(c)), (a, top(a))], cell)
        else: F.tri([(a, H), (c, H)] + ([(c, top(c))] if top(c) - H > 1e-3 else []) + ([(a, top(a))] if top(a) - H > 1e-3 else []), cell)
    if window:
        s, k.inside = k.inside, 0; F.window(L / 2, z, w, h, wall=cell, lead=True, **(opts or {})); k.inside = s
    if timber:
        F.beam(0, H + 0.12, L, H + 0.12, 0.26, 0.13)
        for q in (0, 1):
            u = (lambda x: x) if q == 0 else (lambda x: L - x)
            F.beam(u(0.42), H + 0.14, u(L / 2), H + rh - 0.36, 0.22, 0.12)
            if k.far: continue
            bowed(F, u(L * 0.06), H + 0.24, u(L * 0.27), top(L * 0.27) - 0.3, 0.12 * (1 if q else -1), 0.16)
            F.beam(u(L * 0.31), H + 0.2, u(L * 0.31), top(L * 0.31) - 0.2, 0.18, 0.1)
            bowed(F, u(L * 0.33), H + rh * 0.6, u(L * 0.45), H + rh * 0.85, 0.05 * (1 if q else -1), 0.14)
            bowed(F, u(L * 0.33), H + 0.3, u(L * 0.485), H + rh * 0.5, 0.16 * (1 if q else -1), 0.15)
        if not k.far:
            F.beam(L * 0.29, H + rh * 0.56, L * 0.71, H + rh * 0.56, 0.18, 0.115); F.beam(L / 2, H + rh * 0.56, L / 2, H + rh - 0.2, 0.18, 0.1)
            if not window: F.beam(L / 2, H + 0.2, L / 2, H + rh * 0.56, 0.18, 0.1)
    return F
def dormer(b, x, zf, w=1.85, h=1.35, cell=SLATE, wcell=PLASTER, depth=2.5, roof=None, sl=1.0, y=None):
    """a small window house on a slope that faces -y; its front stands at y; zf = foot of the front"""
    k = b.k; F = Face(k, (x - w / 2, y), (x + w / 2, y)); s, k.inside = k.inside, 0
    F.hole(w / 2, zf + 0.28, w * 0.5, h * 0.62); F.panel(zf - 0.4, zf + h, wcell); F.window(w / 2, zf + 0.28, w * 0.5, h * 0.62, wall=wcell, lead=True); k.inside = s
    for sx in (-1, 1):      # cheeks
        q = [(x + sx * w / 2, y, zf - 0.4), (x + sx * w / 2, y + depth, zf - 0.4 + depth * sl), (x + sx * w / 2, y + depth, zf + h + 0.02), (x + sx * w / 2, y, zf + h)]
        k.quad(*(q if sx > 0 else q[::-1]), wcell, (0.9, 0.9, 0.9))
    if not k.far:
        for u in (0.09, w - 0.09): F.beam(u, zf - 0.3, u, zf + h, 0.17, 0.08)
        F.beam(0, zf + h - 0.05, w, zf + h - 0.05, 0.16, 0.1); F.beam(0, zf + 0.12, w, zf + 0.12, 0.16, 0.1)
    # a single slope leaning back into the big roof (flatter than it)
    a = (0.36); zt = zf + h + 0.03; o = 0.32; D = depth
    slope(k, (x - w / 2 - 0.22, y - o, zt - o * a), (x + w / 2 + 0.22, y - o, zt - o * a), (x - w / 2 - 0.22, y + D, zt + D * a), (x + w / 2 + 0.22, y + D, zt + D * a), cell, tw=0.3, ch=0.36, under=(o * 1.1, 0, 1), seed=int(x * 7) % 90 + 3)
    if not k.far:
        for sx in (-1, 1): k.beam((x + sx * (w / 2 + 0.22), y - o, zt - o * a - 0.03), (x + sx * (w / 2 + 0.22), y + D * .62, zt + D * .62 * a - 0.03), 0.15, 0.05, (sx, 0, 0), BEAM)
