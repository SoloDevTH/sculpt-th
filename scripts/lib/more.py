"""More parts, not loaded by dz: turf roofs, bowed roofs with upturned corners, round felt tent, braziers, flames, banners, flags, bales and goods, gate leaves, portcullis.   from more import *"""
from extras import *
from extras import _dress
def noise2(x, y): return math.sin(x * 1.7 + 1.3 * math.sin(y * 1.1)) * 0.5 + math.sin(y * 2.3 + x * 0.7 + 2.0) * 0.5
def turf_slope(k, eL, eR, rL, rR, skip=None, th=0.34, step=0.55, seed=1, ends=(True, True)):
    """a slope of grown turf: thick, uneven, with a ragged edge at eave and verge, a board and roots under it"""
    R = random.Random(seed); eL, eR, rL, rR = map(V, (eL, eR, rL, rR)); U = (eR - eL).normalized(); up = rL - eL; up -= U * up.dot(U); S = up.length; W = up / S; N_ = U.cross(W).normalized(); L = (eR - eL).length; d0 = (rL - eL).dot(U); d1 = (rR - eL).dot(U)
    if k.far:
        n, m = max(2, round(L / 1.6)), 3
    else: n, m = max(2, round(L / step)), max(2, round(S / step))
    lo = lambda v: d0 * v / S; hi = lambda v: L + (d1 - L) * v / S
    def P(i, j, o=0.0):
        v = S * j / m; a, c = lo(v), hi(v); u = a + (c - a) * i / n; q = eL + U * u + W * v; e = min(i, n - i) / 1.0; f = min(j, 1.5) / 1.5
        h = th * (0.62 + 0.38 * min(1, f + .15)) * (0.75 + 0.25 * min(1, e)) + 0.055 * noise2(q.x * 1.3, q.y * 1.3 + q.z) * (0 if k.far else 1); return q + N_ * (h + o)
    lost = [(R.uniform(.15, .85) * n, R.uniform(.2, .8) * m, R.uniform(1.0, 2.2), R.uniform(.9, 1.7)) for _ in range(0 if not k.worn or k.far or n * m < 40 else 2)]
    for i in range(n):
        for j in range(m):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            if skip and all(skip(p) for p in q): continue
            if any(((i + .5 - x) / rx) ** 2 + ((j + .5 - y) / ry) ** 2 < 1 for x, y, rx, ry in lost): b0 = [eL + U * (lo(S * jj / m) + (hi(S * jj / m) - lo(S * jj / m)) * ii / n) + W * (S * jj / m) + N_ * .03 for ii, jj in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; k.quad(*b0, PLANK, (.7 * R.uniform(.7, 1.1),) * 3); continue
            a, c = (i * step) % 2.0 / 2.0, (j * step) % 2.0 / 2.0; w = step / 2.0; a = min(a, 1 - w); c = min(c, 1 - w); f = 0.95 + 0.05 * noise2(i * .5 + seed, j * .45); k.raw(q, MOSSY, [(a, c), (a + w, c), (a + w, c + w), (a, c + w)], (f, f, f * .96))
    base = lambda i, j: eL + U * (lo(S * j / m) + (hi(S * j / m) - lo(S * j / m)) * i / n) + W * (S * j / m)
    for i in range(n):      # the edge over the eave: earth and roots, then the board that holds it
        if skip and skip(P(i, 0)) and skip(P(i + 1, 0)): continue
        k.raw([base(i, 0), base(i + 1, 0), P(i + 1, 0), P(i, 0)], MOSSY, [(.1, .1), (.35, .1), (.35, .25), (.1, .25)], (.62, .6, .5))
    for on, i in ((ends[0], 0), (ends[1], n)):
        if on:
            for j in range(m): q = [base(i, j), base(i, j + 1), P(i, j + 1), P(i, j)]; k.raw(q if i else [q[1], q[0], q[3], q[2]], MOSSY, [(.1, .1), (.35, .1), (.35, .25), (.1, .25)], (.68, .66, .54))
    k.quad(base(n, 0), base(0, 0), base(0, m), base(n, m), PLANK, (.6, .56, .52)) if not skip else _low(k, base, n, m, skip)
    if k.far: return
    bar(k, eL - W * .02 - N_ * .02, eR - W * .02 - N_ * .02, .2, .09, tuple(-W)) if not skip else None
    for i in range(int(L * 3.4)):      # tufts hanging over the edge
        u = R.uniform(0, L); q = eL + U * u + N_ * R.uniform(.05, th * .7); 
        if skip and skip(q + N_ * .1): continue
        tuft2(k, q - W * .02, -W + N_ * .35, U, R.uniform(.1, .2), R)
    for i in range(int(L * S * .85)):
        u, v = R.uniform(.03, .97), R.uniform(.05, .98); a, c = lo(S * v), hi(S * v); q = eL + U * (a + (c - a) * u) + W * (S * v) + N_ * (th * .97)
        if skip and skip(q): continue
        tuft2(k, q, V((0, 0, 1)), U, R.uniform(.1, .2), R)
    for s, x in ((0, 0.0), (1, L)):
        if not ends[s]: continue
        for i in range(int(S * 3)): v = R.random(); q = eL + U * (lo(S * v) if s == 0 else hi(S * v)) + W * (S * v) + N_ * th * .6; tuft2(k, q, (U if s else -U) + N_ * .4, W, R.uniform(.1, .18), R)
def _low(k, base, n, m, skip):
    for i in range(n):
        for j in range(m):
            q = [base(i + 1, j), base(i, j), base(i, j + 1), base(i + 1, j + 1)]
            if not any(skip(p) for p in q): k.quad(*q, PLANK, (.6, .56, .52))
def tuft2(k, p, d, side, r, R):
    """a few blades that lean, light on their backs"""
    d = V(d).normalized(); p = V(p); r *= .8
    for _ in range(3):
        o = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.1, .5))) * .9; t = (d * .55 + o).normalized() * r * R.uniform(.7, 1.15); s = t.cross(Z).normalized() * r * .13 if t.cross(Z).length > .01 else V((r * .13, 0, 0)); q0 = p + V((R.uniform(-1, 1), R.uniform(-1, 1), 0)) * r * .3; q = [q0 - s, q0 + s, q0 + t]
        if (q[1] - q[0]).cross(q[2] - q[0]).z < 0: q = [q[1], q[0], q[2]]
        b_ = R.choice([.95, 1.05, 1.2, 1.3]); a = R.random() * .7; k.raw(q, MOSSY, [(a, .1), (a + .1, .1), (a + .05, .2)], (b_, b_, b_ * .85))
class Turf(Gable):
    def lay(g, others=(), seed=1, ends=(True, True), beams=True, th=.34, back=True):
        k = g.b.k; x0, x1 = g.x0 - g.og, g.x1 + g.og; zr = g.H + g.rh; skip = (lambda p: any(o.top(k.M @ p) > (k.M @ p).z + 0.0 for o in others)) if others else None
        turf_slope(k, (x0, g.y0 - g.ov, g.ze), (x1, g.y0 - g.ov, g.ze), (x0, g.ym, zr), (x1, g.ym, zr), skip, th, seed=seed, ends=ends); turf_slope(k, (x1, g.y1 + g.ov, g.ze), (x0, g.y1 + g.ov, g.ze), (x1, g.ym, zr), (x0, g.ym, zr), skip, th, seed=seed + 1, ends=(ends[1], ends[0]))
        a, c = V((x0 + .1, g.ym, zr + th * .55)), V((x1 - .1, g.ym, zr + th * .55)); m = max(1, round((c - a).length / 1.1))
        for i in range(m): p, q = a.lerp(c, i / m), a.lerp(c, (i + 1) / m); (skip and skip(p) and skip(q)) or k.tube(p, q, .3, .3, 8 if not k.far else 5, MOSSY, (1.02,) * 3, cap=True)
        if k.far: return
        for on, x, n in ((ends[0], x0, -1), (ends[1], x1, 1)):
            if not on: continue
            for ye in (g.y0 - g.ov, g.y1 + g.ov): k.beam((x, ye, g.ze - .1), (x, g.ym, zr - .1), .26, .12, (n, 0, 0), BEAM, WOOD)
            k.box((x + n * .02, g.ym, zr - .12), (.2, .24, .42), BEAM, WOOD, skip="")
            if beams:
                for y, z in ((g.y0, g.H - .12), (g.y1, g.H - .12), (g.ym, zr - .3), ((g.y0 + g.ym) / 2, g.H + g.rh / 2 - .22), ((g.y1 + g.ym) / 2, g.H + g.rh / 2 - .22)): k.box((x - n * g.og / 2, y, z), (g.og + .1, .18, .2), BEAM, WOOD, skip="")
def gable5(b, p0, p1, H, rh):
    """a gable of timbers fanned like rays, white between"""
    k = b.k; F = Face(k, p0, p1); L = F.L; top = lambda u: H + rh * (1 - abs(2 * u / L - 1)); F.tri([(0, H), (L, H), (L / 2, H + rh)], PLASTER); F.beam(0, H + .1, L, H + .1, .26, .13)
    for q in (0, 1): u = (lambda x: x) if q == 0 else (lambda x: L - x); F.beam(u(.25), H - .02, u(L / 2), H + rh - .34, .22, .12)
    if k.far: return
    F.beam(L / 2, H + .2, L / 2, H + rh - .3, .2, .11)
    for t in (.27, .73): F.beam(L / 2, H + .22, L * t, top(L * t) - .3, .16, .1)
    for t in (.12, .88): F.beam(L / 2, H + .2, L * t, top(L * t) - .16, .14, .095) if False else None
    for q in (0, 1): u = (lambda x: x) if q == 0 else (lambda x: L - x); F.beam(u(L * .30), H + .2, u(L * .30), top(L * .30) - .3, .15, .1)
WHITE4 = (1, 1, 1); RD = (1, 1, 1)
RC = 20      # the vermilion wood
def cslope(k, W, D, z0, z1, lo, hi, lift=.45, bow=.42, tw=.34, m=4, ribs=True, under=True, cell=RED, vmax=1.0, sheath=.13, seed=1):
    """one bowed slope: its eave along x (0..W) at y = 0, rising to y = D; lo(v) hi(v) bound it; the corners sweep up"""
    R = random.Random(seed); xm = W / 2
    def Zz(x, v): c = (1 - bow) * v + bow * v * v; e = max(0.0, (abs(x - xm) / xm - .55) / .45) if W > 0 else 0; return z0 + (z1 - z0) * c + lift * e * e * (1 - v) ** 2
    def P(x, v, o=0.0): e = 1e-3; s = (Zz(x, min(1, v + e)) - Zz(x, v)) / (e * D); n = V((0, -s, 1)).normalized(); return V((x, D * v, Zz(x, v))) + n * o
    def vend(x):      # how far up the column at x runs
        if lo(0) <= x <= hi(0) and lo(vmax) <= x <= hi(vmax): return vmax
        a, c = 0.0, vmax
        for _ in range(14): q = (a + c) / 2; (a, c) = (q, c) if lo(q) <= x <= hi(q) else (a, q)
        return a
    lost = []
    if k.worn and W * D > 6 and not k.far: lost = [(R.uniform(.12, .88) * W, R.uniform(.1, .75), R.uniform(.5, 1.5), R.uniform(.12, .3)) for _ in range(1 if W * D < 25 else 3)]
    n = max(2, round(W / (tw if not k.far else 3.4))); w = W / n; mm = m if not k.far else 2
    for i in range(n):
        x0, x1 = i * w, (i + 1) * w; xc = (x0 + x1) / 2; e0, e1, ec = vend(x0), vend(x1), vend(xc); f = R.uniform(.9, 1.1); i0 = R.randrange(8)
        for j in range(mm):
            a, c = j / mm, (j + 1) / mm; q = [P(x0, e0 * a), P(x1, e1 * a), P(x1, e1 * c), P(x0, e0 * c)]
            if max(e0, e1) * D * (c - a) < .02: continue
            uv = [(i0 / 8 + .01, a * .98 + .01), (i0 / 8 + .115, a * .98 + .01), (i0 / 8 + .115, c * .98 + .01), (i0 / 8 + .01, c * .98 + .01)]
            if k.far: uv = [(0.02, a * .9), (.98, a * .9), (.98, c * .9), (.02, c * .9)]
            if any(((xc - x_) / rx) ** 2 + ((ec * (a + c) / 2 - v_) / rv) ** 2 < 1 + R.uniform(-.25, .25) for x_, v_, rx, rv in lost): k.quad(*[v - Z * .03 for v in q], PLANK, (.72 * R.uniform(.75, 1.1),) * 3); continue
            k.raw(q, cell, uv, (.74 * f,) * 3 if not k.far else (.95,) * 3)
            if under and (a < .5 or vmax < 1) and not (k.far and j): u = [P(x1, e1 * a, -sheath), P(x0, e0 * a, -sheath), P(x0, e0 * c, -sheath), P(x1, e1 * c, -sheath)]; k.quad(*u, RC, (.62, .58, .55))
            if ribs and not k.far and ec * D > .15:
                r = .075; pr = [(-.085, 0.0), (-.05, r), (.05, r), (.085, 0.0)]; v0, v1 = ec * a - (.05 / D if j == 0 else 0), ec * c
                Lo = [P(xc + dx, max(0, v0), h + .012) - (V((0, .05, 0)) if j == 0 else V((0, 0, 0))) for dx, h in pr]; Hi = [P(xc + dx, v1, h + .012) for dx, h in pr]
                for s in range(3): sh_ = (.95, 1.3, .8)[s] * f; k.raw([Lo[s], Lo[s + 1], Hi[s + 1], Hi[s]], cell, [(i0 / 8 + .02, a), (i0 / 8 + .1, a), (i0 / 8 + .1, c), (i0 / 8 + .02, c)], (sh_,) * 3)
        if not k.far:
            c = P(xc, 0, .045) - V((0, .055, 0)); k.sw([c + V((.075 * math.cos(-t * 1.0472), 0, .075 * math.sin(-t * 1.0472))) for t in range(6)][::-1], "dgrey", (1.15,) * 3)      # the round end tile
        if under: k.raw([P(x0, 0, -sheath), P(x1, 0, -sheath), P(x1, 0, .01), P(x0, 0, .01)], RC if not k.far else cell, [(.1, .1), (.3, .1), (.3, .16), (.1, .16)], (.95, .9, .88))
    P.vend = vend; return P
def rafters_(k, W, P, step=.55, vto=.34, over=None):
    if k.far: return
    n = round(W / step)
    for i in range(1, n): x = W * i / n; s, k.solid = k.solid, True; vt = min(vto, P.vend(x) * .8); (vt > .06) and k.beam(P(x, .012, -.2), P(x, vt, -.2), .09, .1, (0, 0, -1), RC, mul(RD, .9)); k.solid = s
def ridge4(k, a, b_, h=.42, w=.24, horn=True, seed=1, orn=True):
    """a ridge of stacked tiles, its ends drawn up"""
    a, b_ = V(a), V(b_); L = (b_ - a).length; U = (b_ - a) / L; n = max(3, round(L / .6)) if not k.far else 2; sw_ = lambda t: .22 * (abs(2 * t - 1) ** 4) if horn else 0; S = V((-U.y, U.x, 0)).normalized() * w / 2
    P = lambda t, z, s=0: a.lerp(b_, t) + Z * (z + sw_(t)) + S * s
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; f = .92 + .12 * (i % 2)
        for s in (-1, 1): q = [P(t0, -.1, s), P(t1, -.1, s), P(t1, h, s * .8), P(t0, h, s * .8)]; k.raw(q if s < 0 else q[::-1], SLATE, [(.02, .02), (.98, .02), (.98, .4), (.02, .4)] if s < 0 else [(.02, .4), (.98, .4), (.98, .02), (.02, .02)], (1.1 * f,) * 3)
        if k.far: continue
        k.tube(P(t0, h + .02), P(t1, h + .02), .1, .1, 6, SLATE, (1.25 * f,) * 3, cap=i in (0, n - 1)); [k.tube(P(t0, h * .45, s * .95), P(t1, h * .45, s * .95), .03, .03, 4, SLATE, (1.3,) * 3, cap=False) for s in (-1, 1)]
    if orn and not k.far:
        for t, d in ((0, -1), (1, 1)):      # the fish-tail at each end
            c = P(t, h * .3); q = [(0, -.18), (.22, -.1), (.26, .2), (.12, .5), (.3, .78), (.02, .74), (-.2, .45), (-.26, .1)]; k.extrude(c - U * d * .02, U * d, Z, S.normalized(), q if True else q, .2, SLATE, (1.15,) * 3)
def hip_roll(k, P, xs, vs, r=.1):
    """the rounded roll over a hip, its foot turned up"""
    if k.far: return
    pts = [P(x, v, .1) for x, v in zip(xs, vs)]
    for i, (a, c) in enumerate(zip(pts, pts[1:])): k.tube(a, c, r * (1.15 if i == 0 else 1), r, 6 if not k.far else 4, SLATE, (1.2,) * 3)
    if not k.far: a, c = pts[0], pts[1]; d = (a - c).normalized(); k.tube(a, a + d * .22 + Z * .2, r, r * .45, 6, SLATE, (1.25,) * 3)
def hall_roof(b, x0, x1, y0, y1, ze, zr, hip=1.7, lift=.5, gz=.38, seed=1, cell=RED):
    """hip and gable: bowed slopes on four sides, a red gable over the short ones"""
    k = b.k; W, D = x1 - x0, y1 - y0; ym = (y0 + y1) / 2; vg = hip / (D / 2)
    lo = lambda v: min(v / vg, 1) * hip * .92; hi = lambda v: W - lo(v)
    for tx, ty, tr in ((x0, y0, 0), (x1, y1, 180)):
        with b.at(tx, ty, 0, tr):
            P = cslope(k, W, D / 2, ze, zr, lo, hi, lift, seed=seed + tr, cell=cell); rafters_(k, W, P)
            for s in (0, 1): V_ = [0, .25 * vg, .5 * vg, .75 * vg, vg]; hip_roll(k, P, [(lo(v) if s == 0 else hi(v)) for v in V_], V_); V2 = [vg, (1 + vg) / 2, .97]; hip_roll(k, P, [(lo(1) if s == 0 else hi(1))] * 3, V2, .09)
    # the short sides rise only to the gable's foot
    c = lambda v: .58 * v + .42 * v * v; zg = ze + (zr - ze) * c(vg)
    for tx, ty, tr in ((x0, y1, -90), (x1, y0, 90)):
        with b.at(tx, ty, 0, tr):
            l2 = lambda v: v * hip; h2 = lambda v: D - v * hip; P = cslope(k, D, hip * 1.0, ze, zg, l2, h2, lift, bow=.2, m=3, seed=seed + 5, cell=cell); rafters_(k, D, P, vto=.8)
            yy = hip * .92 + .45; A, B_, C_ = V((hip * .9, yy, zg - .1)), V((D - hip * .9, yy, zg - .1)), V((D / 2, yy, zr - .12))
            k.raw([A, B_, C_], RC, [(.05, .05), (.95, .05), (.5, .6)], RD)
            if not k.far:
                for a_, c_ in ((A, C_), (B_, C_)): s_, k.solid = k.solid, True; k.beam(a_ + V((0, -.42, .02)), c_ + V((0, -.42, .02)), .26, .08, (0, -1, 0), RC, (1.1, 1, 1)); k.solid = s_
                k.box((D / 2, yy - .05, zg + (zr - zg) * .32), (.12, .08, (zr - zg) * .75), BEAM, WOOD, skip="Y"); k.box((D / 2, yy - .05, zg + .22), (D - hip * 2.4, .08, .14), BEAM, WOOD, skip="Y")
    ridge4(k, (x0 + hip * .8, ym, zr - .02), (x1 - hip * .8, ym, zr - .02))
def redrail(k, H, p, q, z, h=.95):
    p, q = V((p[0], p[1], z)), V((q[0], q[1], z)); L = (q - p).length; n = max(1, round(L / 1.3)); N_ = V((-(q - p).y, (q - p).x, 0)).normalized()
    if H:
        for a, c in ((p, q), (q, p)): H.quad(tuple(a), tuple(c), tuple(c + Z * 1.2), tuple(a + Z * 1.2))
    if k.far: k.box((p + q) / 2 + Z * h * .5, (max(.08, abs((q - p).x)), max(.08, abs((q - p).y)), .5), RC, skip="zZ"); return
    for i in range(n + 1): c = p.lerp(q, i / n); k.box(c + Z * (h / 2 + .03), (.12, .12, h + .06), RC, RD, skip="z")
    for zz in (h, h * .62, .14): bar(k, p + Z * zz, q + Z * zz, .08, .08, tuple(N_), RC, RD)
    m = max(1, round(L / .2))
    for i in range(m): c = p.lerp(q, (i + .5) / m); bar(k, c + Z * .14, c + Z * h * .62, .035, .035, tuple(N_), RC, (.9, .85, .85))
def yurt(b, x, y, turn=0, r=2.55, name="door_Y", inside_=True):
    """a round tent of felt: lattice walls, a red door frame, bands of ornament; one can go in"""
    k = b.k; n = 16; h, zt = 1.75, 3.0; a0 = -math.pi / 2 - math.pi / n
    with b.at(x, y, 0, turn):
        Q = lambda i, rr: (rr * math.cos(a0 + 6.2832 * i / n), rr * math.sin(a0 + 6.2832 * i / n))
        for i in range(n):
            p, q = Q(i, r), Q(i + 1, r); f = k.rnd(.95, 1.04); L = V((q[0] - p[0], q[1] - p[1])).length
            if i == 0:      # the way in: a frame of red wood under a felt lintel
                F = Face(k, p, q); k.faces.remove(F); F.tri([(0, 1.62), (L, 1.62), (L, h), (0, h)], MARBLE)
                for u in (.06, L - .06): F.box(u, .85, -.05, .13, 1.72, .16, RC, RD, "")
                F.box(L / 2, 1.68, -.05, L + .2, .16, .2, RC, RD, ""); b.H.quad((*p, 1.62), (*q, 1.62), (*q, h), (*p, h))
                for s in (0, 1): k.box(F.P(.13 if s == 0 else L - .13, .84, .28), (.04, .6, 1.5), RC, (.9, .85, .8), Matrix((F.U, -F.N, Z)).transposed(), "") if not k.far else None
                continue
            k.quad((*p, -.3), (*q, -.3), (*q, h), (*p, h), MARBLE, mul((1.0, .97, .9), f)); b.H.quad((*p, -.5), (*q, -.5), (*q, h), (*p, h)); b.H.quad((*q, -.5), (*p, -.5), (*p, h), (*q, h))
            if k.far: continue
            k.quad((*q, 0), (*p, 0), (*p, h), (*q, h), MARBLE, (.75, .7, .62)); F = Face(k, p, q); k.faces.remove(F); F.box(L / 2, h - .1, 0, L, .22, .025, SWATCH, WHITE4, "Y", "scarlet"); [poly2(k, lambda a, c, o=0: F.P(L * (j + .5) / 3 + a * .11, h - .1 + c * .085, .03), [(-1, 0), (0, -1), (1, 0), (0, 1)], "bone", 1) for j in range(3)]; F.box(L / 2, .5, 0, L, .05, .03, SWATCH, WHITE4, "Y", "sack"); F.box(L / 2, 1.05, 0, L, .05, .03, SWATCH, WHITE4, "Y", "sack")
        rc = .55
        for i in range(n):
            p, q, u, v = Q(i, r + .12), Q(i + 1, r + .12), Q(i + 1, rc), Q(i, rc); f = k.rnd(.96, 1.05); m1, m2 = Q(i, r * .6), Q(i + 1, r * .6); zm = h + (zt - h) * .52
            k.quad((*p, h - .06), (*q, h - .06), (*m2, zm), (*m1, zm), MARBLE, mul((1.0, .97, .9), f)); k.quad((*m1, zm), (*m2, zm), (*u, zt), (*v, zt), MARBLE, mul((1.0, .97, .9), f * 1.03))
            if k.far: continue
            k.quad((*q, h - .1), (*p, h - .1), (*v, zt - .05), (*u, zt - .05), MARBLE, (.72, .67, .58)); k.tube((*p, h - .04), (*m1, zm + .02), .025, .025, 4, SWATCH, sw="sack", cap=False); k.tube((*m1, zm + .02), (*v, zt + .02), .025, .025, 4, SWATCH, sw="sack", cap=False)
        k.sw([V((*Q(i, rc * .8), zt + .03)) for i in range(n)], "void")
        for i in range(n): a, c = Q(i, rc), Q(i + 1, rc); k.tube((*a, zt + .03), (*c, zt + .03), .07, .07, 5, BEAM, WOOD, cap=False)
        if not k.far: [k.tube((*Q(i, rc), zt + .05), (*Q(i + n // 2, rc), zt + .05), .03, .03, 4, BEAM, WOOD, cap=False) for i in (0, 4)]
        b.H.quad((-r, -r, h + .9), (-r, r, h + .9), (r, r, h + .9), (r, -r, h + .9))
        if b.inside: ins.rug(k, -1.3, -1.1, 1.3, 1.3, .03, "dred", "gold"); ins.chest(k, b.H, 0, 2.0, .02, .9); ins.bed(k, b.H, -1.45, .75, .02, "dred", "y", 1); furnish_pot(k, .9, -.2, .03); ins.sack(k, 1.7, .9, 0, .28); ins.sack(k, 1.5, 1.4, 0, .26)
        b.tell("people", .2, -r - 1.2, 0, k="noble") if False else None
def furnish_pot(k, x, y, z): lathe(k, x, y, z, [(0, .16), (.2, .18), (.26, .32), (.22, .42), (.19, .42), (.2, .3), (0, .24)], 12, IRON); [k.tube((x + .2 * math.cos(a), y + .2 * math.sin(a), z), (x + .2 * math.cos(a), y + .2 * math.sin(a), z + .3), .02, .02, 4, IRON) for a in (0, 2.1, 4.2)]
def brazier(b, x, y, z=0, s=1.0, name="light_fire", fire=True):
    """a fire basket on three legs"""
    k = b.k; b.light(name, x, y, z + 1.35 * s); b.own.add(name); b.tell("smoke", x, y, z + 1.6 * s); b.H.box(x - .3 * s, y - .3 * s, z, x + .3 * s, y + .3 * s, z + 1.0 * s); n = 10 if not k.far else 5
    for i in range(3): a = i * 2.094 + .5; k.tube((x + .42 * s * math.cos(a), y + .42 * s * math.sin(a), z), (x + .2 * s * math.cos(a), y + .2 * s * math.sin(a), z + .75 * s), .03 * s, .03 * s, 5, IRON)
    for r, h in ((.2, .7), (.3, .88), (.36, 1.08)):
        for i in range(n): a, c = 6.2832 * i / n, 6.2832 * (i + 1) / n; k.tube((x + r * s * math.cos(a), y + r * s * math.sin(a), z + h * s), (x + r * s * math.cos(c), y + r * s * math.sin(c), z + h * s), .022 * s, .022 * s, 4, IRON, cap=False)
    for i in range(n): a = 6.2832 * i / n; k.tube((x + .2 * s * math.cos(a), y + .2 * s * math.sin(a), z + .7 * s), (x + .37 * s * math.cos(a), y + .37 * s * math.sin(a), z + 1.1 * s), .018 * s, .018 * s, 4, IRON, cap=False)
    for i in range(6): a = i * 1.9; k.tube((x + .2 * s * math.cos(a), y + .2 * s * math.sin(a), z + .85 * s), (x - .18 * s * math.cos(a + .5), y - .18 * s * math.sin(a + .5), z + 1.05 * s), .05 * s, .045 * s, 5, SWATCH, sw="soot")
    flame(k, x, y, z + .95 * s, s) if fire else None
def flame(k, x, y, z, s=1.0):
    for i in range(7):
        a = i * 2.4; r = .13 * s * (i > 0); h = (.7 if i == 0 else .5 - .035 * i) * s; w = (.2 if i == 0 else .12) * s; c = V((x + r * math.cos(a), y + r * math.sin(a), z)); lathe(k, c.x, c.y, z, [(0, 0), (w * .8, h * .12), (w, h * .3), (w * .6, h * .62), (0, h)], 7, sw="orange" if i % 2 else "copper", tint=(1.7, 1.35, .9))
    lathe(k, x, y, z + .05 * s, [(0, 0), (.13 * s, .1 * s), (.1 * s, .3 * s), (0, .55 * s)], 7, sw="glow", tint=(1.7, 1.5, 1.2))
def banner(b, F, u, z, w, h, field, draw=None, pole=True, node="cloth"):
    """a hanging banner, a node of its own: the owner's colour"""
    k = b.k; old = k.part; nm = node + ("" if node not in k.origins else "_%d" % sum(q.startswith(node) for q in k.origins)); k.origins[nm] = tuple(F.P(u, z, .08))
    if pole: k.tube(F.P(u - w / 2 - .08, z, .1), F.P(u + w / 2 + .08, z, .1), .025, .025, 5, BEAM)
    k.part = nm; n = 4 if not k.far else 1
    for i in range(n): a, c = i / n, (i + 1) / n; o = lambda t: .1 + .04 * math.sin(t * 7); bot = lambda x: z - h + (.0 if False else abs(x - .5) * -.0 + (.22 * (1 - abs(2 * x - 1)))); q = [F.P(u - w / 2 + w * a, bot(a), o(a)), F.P(u - w / 2 + w * c, bot(c), o(c)), F.P(u - w / 2 + w * c, z, o(c)), F.P(u - w / 2 + w * a, z, o(a))]; k.sw(q, field, (.9 + .12 * (i % 2),) * 3); k.sw(q[::-1], field, (.7,) * 3)
    if draw and not k.far: draw(k, lambda a, c, o=0: F.P(u + a * w * .36, z - h * .42 + c * w * .36, .15 + o))
    k.part = old
def flag(b, x, y, z, h, col, col2="brass", d=(1, 0, 0), L=1.5, w=.75, node="cloth"):
    """a pole with a flying flag (node), swallow-tailed"""
    k = b.k; k.tube((x, y, z), (x, y, z + h), .04, .03, 6, BEAM); lathe(k, x, y, z + h, [(.05, 0), (.06, .06), (0, .28)], 6, sw="lsilver"); old = k.part; nm = node + ("" if node not in k.origins else "_%d" % sum(q.startswith(node) for q in k.origins)); k.part = nm; k.origins[nm] = (x, y, z + h - .1); D = V(d); S_ = D.cross(Z).normalized(); n = 6 if not k.far else 2
    P = lambda t, e: V((x, y, z + h - .12 - e * w * (1 - .12 * t))) + D * (t * L) + S_ * (.14 * math.sin(t * 6.5) * t) - Z * (.12 * t * t)
    for i in range(n):
        a, c = i / n, (i + 1) / n
        for e0, e1, cc in ((0, .12, col2), (.12, .88, col), (.88, 1, col2)):
            if i == n - 1 and not k.far and e0 == .12: q = [P(a, e1), P(c * .96, .72), P(a + .3 * (c - a), .5), P(a, .5)]; qq = [P(a, .5), P(a + .3 * (c - a), .5), P(c * .96, .28), P(a, e0)]; [(k.sw(z_, cc), k.sw(z_[::-1], cc, (.75,) * 3)) for z_ in (q, qq)]; continue
            q = [P(a, e1), P(c, e1), P(c, e0), P(a, e0)]; k.sw(q, cc, (.92 + .1 * (i % 2),) * 3); k.sw(q[::-1], cc, (.75,) * 3)
    k.part = old
def bale(k, x, y, z, sx=.95, sy=.7, sz=.55, turn=0.0, sw="sack"):
    M = Matrix.Rotation(turn, 3, "Z"); f = k.rnd(.86, 1.06); P = lambda i, j, l, e=1: V((x, y, z + sz / 2)) + M @ V((i * sx / 2 * e, j * sy / 2 * e, l * sz / 2))
    if k.far: k.box((x, y, z + sz / 2), (sx, sy, sz), SWATCH, (f,) * 3, M, "z", sw=sw); return
    c = .82      # soft edges
    for ax in range(3):
        for s in (-1, 1):
            u, v = [i for i in range(3) if i != ax]; d = (sx, sy, sz); q = []
            for a, e in ((-c, -c), (c, -c), (c, c), (-c, c)): p = [0, 0, 0]; p[ax] = s * d[ax] / 2 * 1.03; p[u] = a * d[u] / 2; p[v] = e * d[v] / 2; q.append(V((x, y, z + sz / 2)) + M @ V(p))
            n = (q[1] - q[0]).cross(q[2] - q[0]); q = q if n.dot(q[0] - V((x, y, z + sz / 2))) > 0 else q[::-1]; k.sw(q, sw, (f * (1.05 if ax == 2 else .95),) * 3)
    for ax in range(3):      # the slopes between the faces
        u, v = [i for i in range(3) if i != ax]; d = (sx, sy, sz)
        for a in (-1, 1):
            for e in (-1, 1):
                q = []
                for (pu, pv, w) in ((1.03, c, -c), (1.03, c, c), (c, 1.03, c), (c, 1.03, -c)): p = [0, 0, 0]; p[u] = a * pu * d[u] / 2; p[v] = e * pv * d[v] / 2; p[ax] = w * d[ax] / 2; q.append(V((x, y, z + sz / 2)) + M @ V(p))
                n = (q[1] - q[0]).cross(q[2] - q[0]); q = q if n.dot(sum(q, V((0, 0, 0))) / 4 - V((x, y, z + sz / 2))) > 0 else q[::-1]; k.sw(q, sw, (f * .88,) * 3)
    for o in (-.27, .27): [k.box(V((x, y, z + sz / 2)) + M @ V((o * sx, 0, 0)), (.035, sy * 1.05, sz * 1.05), SWATCH, (.85,) * 3, M, "", sw="brown")]
    k.box((x, y, z + sz / 2), (sx * 1.05, .035, sz * 1.05), SWATCH, (.85,) * 3, M, "", sw="brown")
def goods(b, g):
    """a stack of goods 3.4 x 2.4 m"""
    k = b.k; b.H.box(-1.6, -1.0, 0, 1.6, 1.0, 1.1)
    L = {1: [("bale", -1.0, .35, 0), ("bale", 0, .4, 0), ("bale", -.5, .4, .55), ("barrel", 1.1, .5, 0), ("barrel", 1.2, -.3, 0), ("crate", .45, -.5, 0), ("crate", -.4, -.55, 0), ("crate", -1.2, -.6, 0), ("barrel", 1.15, .1, .92)], 2: [("sack", -1.1, .3, 0), ("sack", -.5, .5, 0), ("sack", -.8, -.2, 0), ("sack", -.75, .25, .5), ("crate", .5, .4, 0), ("crate", 1.25, .4, 0), ("crate", .85, .4, .7), ("barrel", .3, -.5, 0), ("barrel", 1.0, -.55, 0), ("fruit", -1.3, -.6, 0)],
         3: [("bale", -1.0, .4, 0), ("bale", -.05, .4, 0), ("bale", -.5, .4, .55), ("jar", 1.0, .6, 0), ("jar", 1.45, .2, 0), ("jar", .95, -.05, 0), ("jar", 1.4, -.5, 0), ("fruit", .3, -.6, 0), ("fruit", -.4, -.65, 0), ("crate", -1.2, -.5, 0)], 4: [("bale", -1.0, .4, 0), ("bale", 0, .4, 0), ("bale", 1.0, .4, 0), ("bale", -.5, .4, .55), ("bale", .5, .4, .55), ("crate", -1.1, -.55, 0), ("crate", -.3, -.6, 0), ("tea", .6, -.55, 0), ("tea", 1.2, -.5, 0), ("tea", .9, -.5, .36)],
         5: [("bale", -.9, .4, 0), ("bale", .1, .45, 0), ("bale", -.4, .4, .55), ("crate", 1.1, .4, 0), ("crate", 1.15, .4, .7), ("sack", -1.2, -.5, 0), ("sack", -.6, -.6, 0), ("barrel", .2, -.5, 0), ("fruit", .95, -.6, 0)]}[g]
    for t, x, y, z in L:
        a = k.rnd(-.18, .18)
        if t == "bale": bale(k, x, y, z, turn=a, sw={1: "linen", 4: "tan", 5: "sack"}.get(g, "sack"))
        elif t == "tea": bale(k, x, y, z, .55, .45, .36, a, "clay")
        elif k.far: k.box((x, y, z + .35), (.6, .6, .7), PLANK if t in ("crate", "barrel", "fruit") else SWATCH, skip="z", sw=None if t in ("crate", "barrel", "fruit") else ("sack" if t == "sack" else "terra"))
        elif t == "barrel": ins.barrel(k, x, y, z, .33, .9)
        elif t == "crate": crate(k, x, y, z, .7, a)
        elif t == "sack": ins.sack(k, x, y, z, .31)
        elif t == "jar": jar(k, x, y, z, .28)
        else: k.tube((x, y, z), (x, y, z + .42), .26, .34, 10, PLANK, (1.35, 1.15, .85), cap=False); [lathe(k, x + .2 * math.cos(i * 1.05) * (i > 0), y + .2 * math.sin(i * 1.05) * (i > 0), z + .36, [(0, 0), (.1, .06), (.1, .14), (0, .2)], 7, sw=("orange", "wine", "amber", "gold")[g % 4]) for i in range(7)]
    return dict(size=[3.4, 2.4])
def wheel_n(b, i, c, r, tint=(1.05, 1, .95), th=.1, spokes=12): k = b.k; old = k.part; k.part = "wheel_%d" % i; k.origins[k.part] = c; wheel(k, c, (0, 1 if c[1] > 0 else -1, 0), r, spokes, th, tint); k.part = old
def portcullis(b, w, spring, y, floor=0.0):
    k = b.k; R = w / 2; old = k.part; k.part = "portcullis"; k.origins["portcullis"] = (0, y, floor)
    n = max(5, round(w / .75)) if not k.far else 4; top = lambda x: spring + math.sqrt(max(0, R * R - x * x))
    for i in range(1, n): x = -R + w * i / n; k.box((x, y, (floor + top(x)) / 2 + .1), (.14, .14, top(x) - floor - .2), IRON, (1.25, 1.25, 1.35), skip=""); (not k.far) and k.beam((x, y, floor + .15), (x, y, floor - .12), .1, .1, (0, 1, 0), IRON, (1.3,) * 3)
    z = floor + .7
    while z < top(0) - .3: hx = R if z < spring else math.sqrt(max(0, R * R - (z - spring) ** 2)); k.box((0, y - .08, z), (2 * hx, .1, .16), IRON, (1.15, 1.15, 1.25), skip=""); z += .95 if not k.far else 2.4
    k.part = old
def leaves_(b, w, spring, y, floor=0.0, h=None):
    """two leaves of oak with iron bands, square headed, hinged at the sides; drawn shut; nodes of their own (gate_l, gate_r) to be turned; the hull leaves the way free"""
    k = b.k; R = w / 2; h = h or spring + R * .55
    for s, nm in ((-1, "gate_l"), (1, "gate_r")):
        old = k.part; k.part = nm; k.origins[nm] = (s * (R - .02), y, floor); n = 6 if not k.far else 1
        for i in range(n):
            a, c = s * (R - .05 - (R - .1) * i / n), s * (R - .05 - (R - .1) * (i + 1) / n + .015); t = lambda x: min(floor + h, spring + math.sqrt(max(0, R * R - x * x)) - .05); block(k, min(a, c), y - .09, floor + .06, max(a, c), y + .09, t(max(abs(a), abs(c))), PLANK, sh(k, .12), skip="")
        for zz in ([.8, 2.6, 4.4] if spring > 5 else [.6, 2.0, 3.2]): block(k, min(s * (R - .06), s * .08), y - .14, floor + zz, max(s * (R - .06), s * .08), y + .14, floor + zz + .22, IRON, (1.3, 1.25, 1.25), skip="") if floor + zz < spring + 1 else None
        k.part = old
