"""Whole houses from one dict each: rooms, stairs, real openings, stone laid block by block or half timber, tiled or thatched roofs, dormers, chimneys.   from homekit import *; house(form, name, **what)
    house("near", "h01", W=5.8, D=6.8, hs=(3.0, 2.8), walls="st", ridge="x", rh=3.0, roof="a", seed=11, jut=.45,
          ops=[[[Dr(1.7), Wn(4.2, 1.15)], [Wn(3.0, 1.2)], [], [Wn(3.2, 1.2)]],  [[Wn(1.7, 3.9), Wn(4.3, 3.9, sh=OAK)], [], [Wn(3.0, 3.9)], []]],  rooms=[("kitchen",), ("bed",)], stack=[(-1.7, .9)], dorm=[(1.3, 1)], more=f)
W breadth, D depth, hs height of each storey, walls one letter a storey: s stone, t half timber, p plaster; gable s / t / p (as the top storey); ridge "x" along the street, "y" gable to the street; rh height of the roof; roof a key of ROOF or "thatch"
ops = a storey each: [front, right, back, left] lists of Wn(u, z, w, h, sh) and Dr(u, name): u = metres from the left corner as seen from outside, z = sill over the ground.  Every house needs a Dr on the ground floor
rooms = a storey each, one or two of: kitchen bed hall shop store smithy inn library guard (dz.furn); jut = the upper storeys stand out in front; side=True narrow houses (W < 5.4): stairs along the left wall; stack [(x, y)] chimneys; dorm [(x, 1)] dormers
awn [(wall, u0, u1, z, (colour, colour))] awnings; more(b, out, H, zs) what makes the house its own: b the builder, out the outer walls (Face), H height of the eaves
palette(stone=[hex ..], mortar=, plaster=, plinth=, trim=, wood=(r, g, b), roofs={"a": hex ..}) before the first house: the colours as the drawing shows them on its lit side.  front looks to -y, z 0 = the ground."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dz import *
import dz, light
from tiledparts import timbers, blocks, stack_stone, gdormer
from thatchparts import thatch_roof
from props import outer_stair, logs, basket
from yardkit import signboard, poly2
from build import run_of
T_ = light.tint; TONES = {}; ROOF = {}; OAK = (.62, .50, .40)
def palette(stone=("b9ab8f", "b0a184", "c3b497", "a89a7e", "bdae90", "ab9c82"), mortar="94866c", plaster="ecdcb8", plinth="9c8f76", trim="cfc0a0", wood=None, roofs=None, thatch=(.86, .74, .68)):
    global STONES, WOOD
    STONES = [T_(h) for h in stone]; TONES.update(mortar=mortar, plaster=plaster, plinth=plinth, trim=trim, thatch=thatch, stone=stone); ROOF.clear(); ROOF.update({k: T_(h, up=1) for k, h in (roofs or {"a": "ab5f49", "b": "a05642", "c": "924d3d"}).items()})
    if wood: WOOD = wood
palette()
def Wn(u, z, w=.8, h=1.1, sh=None): return ("win", u, z, w, h, {"lead": True, "shutter": sh} if sh else {"lead": True})
def Dr(u, name=None): return ("door", u, F0, 1.42, 2.38, dict({"stone": False}, **({"name": name} if name else {})))
C = {}      # the house being built
_shell, _core, _furn, _Gable, _gable = dz.shell, dz.core, dz.furn, dz.Gable, dz.gable_tint
def my_shell(b, W, D, zs, ops, tint, cell=PLASTER, base=True, low=-.6):
    if not C: return _shell(b, W, D, zs, ops, tint, cell, base, low)
    return _shell(b, W, D, zs, ops, [T_(TONES["mortar" if C["walls"][i] == "s" else "plaster"]) for i in range(len(zs) - 1)], cell, False, low)
def side_core(b, W, D, zs, roof=False, w=1.2):
    """narrow houses: the flights run front to back along the left wall, foot near the back"""
    X0, X1, Y0, Y1 = -W / 2 + T, W / 2 - T, -D / 2 + T, D / 2 - T; n = len(zs) - 1; do = b.do; yf = Y1 - 1.4
    b.floor(F0, X0, X1, Y0 + b.jut, Y1, ceil=False, stone=FLOORTILE)
    for i in range(1, n + 1):
        if i == n: b.lid(zs[n] - .02, X0, X1, Y0, Y1); break
        z0 = F0 if i == 1 else zs[i - 1]; z1 = zs[i]; r = run_of(z0, z1)
        b.floor(z1, X0, X1, Y0, Y1, (X0, X0 + 1.15, yf - r - .02, yf)); b.stairs(X0 + .56, yf, z0, z1, 0, w=1.1, sides=(1,))
        do(ins.rail, (X0 + 1.18, yf - r + .35), (X0 + 1.18, yf + .02), z1)
        if i == n - 1: do(ins.rail, (X0 + .04, yf + .04), (X0 + 1.18, yf + .04), z1)
    b.top = (X1 + .6, X1 + .6, Y1 + .6)
    return X0 + 1.25, X1, Y0, Y1, Y1
def my_core(b, W, D, zs, roof=False, w=1.2): return (side_core if C.get("side") else _core)(b, W, D, zs, roof, w)
def my_furn(b, kind, x0, x1, y0, y1, z, side=1, seed=1):
    if C.get("side"): side = 1
    if kind != "inn": return _furn(b, kind, x0, x1, y0, y1, z, side, seed)
    do = b.do; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; xs = x1 if side > 0 else x0; do(furnish.long_table, xm - .3, ym, z, min(2.4, x1 - x0 - 1.6), "x", seed)
    for i in range(3): do(ins.barrel, xs - side * .45, y0 + .5 + i * .75, z, .32, .95)
    b.n_ = getattr(b, "n_", 0) + 1; b.light("light_lamp_%d" % b.n_, xm, ym, z + 2.2)
class MyGable(_Gable):
    def lay(g, cell, kind="slate", **kw):
        if not C: return super().lay(cell, kind, **kw)
        if C["roof"] == "thatch": thatch_roof(*g._a[:7], .34, .3, .28, TONES["thatch"], seed=kw.get("seed", 1), sag=.16, pale=(.2, (.62, .7, .46))); return
        kw["tint"] = ROOF[C["roof"]]; kw["rcell"] = PLASTER; return super().lay(PLASTER, C.get("tiles", kind), **kw)
    def __init__(g, *a, **kw): g._a = a; super().__init__(*a, **kw)
def gable(b, p, q, H, rh, t, win=None):
    if not C: return _gable(b, p, q, H, rh, t, win)
    k = b.k; F = Face(k, p, q); L = F.L; k.faces.remove(F); st = C["gable"]; tint = T_(TONES["mortar" if st == "s" else "plaster"]); top = lambda u: H + rh * (1 - abs(2 * u / L - 1)) + .04
    F.tri([(0, H), (L, H), (L, top(L)), (L / 2, top(L / 2)), (0, top(0))], PLASTER, tint)
    if k.far: return
    ww, wh = .7, .85; wz = H + .45
    if st == "s":
        z = H
        while z < H + rh - .5:
            m = (z + .3 - H) / rh * L / 2
            if L - 2 * m > .5: blocks(F, z, z + .3, STONES, (.28, .3), (.35, .7), u0=m, u1=L - m, holes=[(L / 2 - ww / 2 - .1, wz - .1, L / 2 + ww / 2 + .1, wz + wh + .1)], seed=int(z * 10))
            z += .3
    elif st == "t":
        F.box(L / 2, H + .08, 0, L, .2, .1, BEAM, WOOD, "Y"); F.box(L / 2, H + rh / 2 + .5, 0, .18, rh - 1.2, .09, BEAM, WOOD, "Y") if rh > 2 else None
        for e in (-1, 1):
            F.beam(L / 2 + e * .5, H + .15, L / 2 + e * .5, top(L / 2 + e * .5) - .12, .16, .09, 0, WOOD)
            F.beam(L / 2 + e * (L / 2 - .55), H + .2, L / 2 + e * .95, top(L / 2 + e * .95) - .15, .16, .09, 0, WOOD)
        F.box(L / 2, wz + wh + .2, 0, min(L * .55, 2.4), .16, .1, BEAM, WOOD, "Y")
    k.sw(F.q(L / 2 - ww / 2, wz, L / 2 + ww / 2, wz + wh, .02), "void")
    for e in (-1, 0, 1): F.box(L / 2 + e * ww / 2, wz + wh / 2, .0, .09, wh + .1, .07, BEAM, WOOD, "Y")
    for zz in (wz - .03, wz + wh / 2, wz + wh): F.box(L / 2, zz, 0, ww + .18, .09, .09, BEAM, WOOD, "Y")
dz.shell, dz.core, dz.furn, dz.Gable, dz.gable_tint = my_shell, my_core, my_furn, MyGable, gable
def stonework(b, F, z0, z1, seed):
    """stone by stone between the openings, bigger ones at the corners"""
    hs = [(h[0] - .13, h[1] - (.12 if h[1] > .5 else .5), h[2] + .13, h[3] + .2) for h in F.holes]; blocks(F, z0, z1, STONES, (.27, .36), (.35, .8), seed=seed, holes=hs, o=.012, gap=.022)
    for e in (.0, 1.0):
        z = z0; i = 0
        while z < z1 - .2: w = .55 if i % 2 else .34; F.box(w / 2 - .02 if e == 0 else F.L - w / 2 + .02, z + .17, 0, w, .31, .045, PLASTER, T_(TONES["trim"]), "Y"); z += .34; i += 1
def timberwork(b, F, z0, z1, seed):
    """posts, rails and braces round the openings"""
    L = F.L; hs = F.holes; free = lambda u, m=.16: not any(h[0] - m < u < h[2] + m for h in hs); n = max(2, round(L / 1.25)); posts = [u for u in [L * j / n for j in range(1, n)] if free(u)] + [h[0] - .14 for h in hs] + [h[2] + .14 for h in hs]; zr = (hs[0][1] - .1) if hs else z0 + 1.0
    braces = [q for a, c in ((.2, 1.15), (L - .2, L - 1.15)) if free(c, .3) and free(a, .3) and free((a + c) / 2, .25) for q in [(a, z0 + .25, c, z1 - .25, .1 if a < c else -.1)]]; timbers(F, z0, z1, posts=posts, rails=[(.08, L - .08, zr)], braces=braces)
def finial(k, x, y, z, sw="brass"): k.far or lathe(k, x, y, z, [(.0, 0), (.09, .02), (.05, .14), (.13, .26), (.08, .36), (.025, .42), (.02, .75), (.0, .78)], 8, sw=sw)
def sign(b, F, u, z, figure):
    """a hanging board; figure = [[(x, y) ..] ..] outlines within -1..1, painted in brass"""
    signboard(b, F, u, z, .95, .75, .8, lambda P, s: [poly2(b.k, P, [(-1, 1), (-1, -.3), (0, -1), (1, -.3), (1, 1)], "dbrown", s, .041)] + [poly2(b.k, P, g, "brass", s, .05) for g in figure])
CUP = [[(-.55, .6), (.55, .6), (.35, .05), (-.35, .05)], [(-.09, .05), (.09, .05), (.09, -.45), (-.09, -.45)], [(-.4, -.45), (.4, -.45), (.4, -.65), (-.4, -.65)]]
KEY = [[(-.08, -.75), (.08, -.75), (.08, .1), (-.08, .1)], [(-.3, .1), (.3, .1), (.3, .65), (-.3, .65)], [(.08, -.7), (.38, -.7), (.38, -.5), (.08, -.5)]]
def shut_door(F, u, z, w=1.1, h=2.1):
    """a door that is only seen (lofts, back walls)"""
    t = T_(TONES["trim"]); F.box(u, z + h / 2, .0, w, h, .06, PLANK, (.6, .45, .34), "Y"); F.box(u, z + h + .1, 0, w + .4, .22, .14, PLASTER, t, "Y"); [F.box(u + e * (w / 2 + .09), z + h / 2, 0, .18, h, .12, PLASTER, t, "Y") for e in (-1, 1)]; [F.box(u, z + zz, .07, w - .12, .07, .02, IRON, (.6, .6, .65), "Y") for zz in (.45, 1.6)]
def extra(b, out, H):
    k = b.k; W, D, hs, rh = C["W"], C["D"], C["hs"], C["rh"]; x, y = W / 2, D / 2; zs = [0.0]
    for h in hs: zs.append(zs[-1] + h)
    if not k.far:
        for F in out:
            i, s = F.storey, F.side; z0, z1 = zs[i], zs[i + 1]; w_ = C["walls"][i]
            for h in F.holes:
                if h[1] < .5 and w_ == "s": F.box((h[0] + h[2]) / 2, h[3] + .14, 0, h[2] - h[0] + .5, .28, .09, PLASTER, T_(TONES["trim"]), "Y")
            if w_ in "st": (stonework if w_ == "s" else timberwork)(b, F, z0 - (.45 if i == 0 else 0), z1 - (.02 if i + 1 < len(hs) else .1), C["seed"] + i * 7 + s)
            if i and C["walls"][i - 1] == "s": F.box(F.L / 2, z0, 0, F.L + .12, .16, .09, BEAM if w_ == "t" else PLASTER, WOOD if w_ == "t" else T_(TONES["trim"]), "Y")
            if i == 0:      # the foot of bigger stones, broken at the door
                u = 0
                for a, c in sorted((h[0] - .05, h[2] + .05) for h in F.holes if h[1] < .5) + [(F.L, F.L)]:
                    while u < a - .1: w = min(.7 + .25 * ((int(u * 7) + s) % 3), a - u); F.box(u + w / 2, .14, 0, w - .03, .4, .07, PLASTER, T_(TONES["plinth"]), "Y"); u += w
                    u = c
    ridge = H + .05 + rh
    if C["roof"] != "thatch" and C.get("finial", True): [finial(k, *p, ridge + .06) for p in ([(-x - .3, 0), (x + .3, 0)] if C["ridge"] == "x" else [(0, -y - .35), (0, y + .35)])]
    for cx, cy in C.get("stack", []): half = (y - abs(cy)) / y if C["ridge"] == "x" else (x - abs(cx)) / x; stack_stone(b, cx, cy, H + rh * half - .35, ridge + .7, .7, .6, pal=STONES, pots=2, seed=C["seed"]); b.tell("smoke", cx, cy, ridge + 1.3)
    for off in C.get("dorm", []) if C["roof"] != "thatch" else []:      # small gabled dormers on the slope to the street (ridge x) or to the sides (ridge y)
        span, turn = (y, 0) if C["ridge"] == "x" else (x, 90 if off[1] > 0 else -90); sl = rh / span; yf = -span + .42; zf = H + .05 + .42 * sl - .02
        with b.at(0, 0, 0, turn): gdormer(b, off[0], yf, zf, 1.15, zf + .95, zf + 1.6, H + .05 - .5 * sl, -span - .5, sl, tint=ROOF[C["roof"]], seed=5)
    C.get("more", lambda *a: None)(b, out, H, zs)
def house(form, name, **c):
    """form in / near / far -> OUT/name_in.glb + _hull.glb + name.json, name.glb, name_far.glb"""
    C.clear(); C.update(dict(seed=1, ridge="x", rh=3.0, roof="a", rooms=[("kitchen",)] + [("bed",)] * 3), **c); C.setdefault("gable", c["walls"][-1])
    try: tiled(form, name, C["W"], C["D"], C["hs"], "cream", C["ops"], C["rooms"][:len(C["hs"])], C["seed"], "gable" if C["ridge"] == "x" else "front", C["rh"], PLASTER, awnings=C.get("awn", ()), patches=0, ivy=C.get("ivy", 0), yc=C.get("yc"), jut=C.get("jut", 0), extra=extra)
    finally: C.clear()
def main(KINDS):
    """at the end of homes.py: main({"h01": dict(..), "well": function(form, name) ..})   ->   python homes.py KIND .. | all [in near far]; one failing kind does not stop the others, exit 1 at the end"""
    forms = [v for v in sys.argv[1:] if v in ("in", "near", "far")]; names = [v for v in sys.argv[1:] if v not in forms]; names = list(KINDS) if names == ["all"] else names; no = [v for v in names if v not in KINDS]; bad = []
    if no or not names: sys.exit(print(("no such kind: %s\n" % " ".join(no) if no else "") + "kinds: " + " ".join(KINDS) + "   (or: all)") or 2)
    for n in names:
        q = KINDS[n]
        try: [q(f, n) if callable(q) else house(f, n, **q) for f in (forms or ("in", "near", "far"))]
        except (Exception, SystemExit) as e:
            import traceback; t = [v for v in traceback.extract_tb(e.__traceback__) if os.path.dirname(os.path.abspath(v.filename)) != os.path.dirname(os.path.abspath(__file__))] or traceback.extract_tb(e.__traceback__); bad.append(n); print("FAILED %s: %s: %s   (%s, line %d: %s)" % (n, type(e).__name__, e, os.path.basename(t[-1].filename), t[-1].lineno, (t[-1].line or "")[:140]), flush=True)
    len(names) > 1 and bad and print("%d of %d kinds failed: %s" % (len(bad), len(names), " ".join(bad))); bad and sys.exit(1)
