"""Walls of single dressed stones in any colour.   from ashlar import *: the cells WALL WALL2 CUT (dressed edges) QUAY PAVE stand for a picture cell in every call of the builder (k.quad, k.poly, k.box, F.box ..) and are laid block by block;  tones(wall="b9a98a", ..) before building sets the colours.
Also round-headed openings (op "rwin", surround), broad steps (flight), rings and discs, scaled domes."""
import sys, math, random, numpy as np
from dz import *
import inside as ins, light, kit
from inside import block, lathe
from mathutils import Vector as V, Matrix
from paint import BASE
WALL, WALL2, CUT, QUAY, PAVE = 101, 102, 103, 104, 105
DEF, TI = {}, {}
def tones(wall="b9a98a", wall2=None, cut="c9b996", quay="a5967c", pave="c0b08e", course=.46, length=1.0, joint=.80, spread=.055):
    """the stone's colours as the drawing shows them on the lit side; course and length of a block in metres, joint = how much darker the joints, spread = from block to block"""
    #        hex, up, course, length, joint, spread
    DEF.update({WALL: (wall, 0, course, length, joint, spread), WALL2: (wall2 or wall, 0, course, length, joint, spread), CUT: (cut, 0, 0, 0, 1, .03), QUAY: (quay, 0, .60, 1.35, .70, .07), PAVE: (pave, 1, .95, 1.25, .80, .06)}); TI.update({c: light.tint(d[0], up=d[1]) for c, d in DEF.items()})
    for c in DEF: kit.METRES[c] = (4, 4)
tones()
def mul(t, f): return tuple(v * g for v, g in zip(t, f)) if isinstance(f, (tuple, list)) else tuple(v * f for v in t)
SPOTS = [(0.275, 0.044), (0.804, 0.309), (0.627, 0.397), (0.127, 0.706), (0.216, 0.515), (0.833, 0.441), (0.686, 0.309), (0.407, 0.794), (0.348, 0.5), (0.451, 0.294), (0.48, 0.382), (0.642, 0.441), (0.863, 0.206), (0.127, 0.515), (0.422, 0.221), (0.804, 0.353)]      # calm places of the plaster cell, .10 x .05 of it: a block takes one
_poly, _quad, _raw = K.poly, K.quad, K.raw
_C = {}
def col(h, up=0):
    """tint for the white swatch (sw='white') that shows this colour"""
    if (h, up) not in _C: _C[h, up] = tuple(float(v) for v in np.clip(light.paint(light.hexa(h), up) / light.paint(light.hexa(BASE[4]), 0), 0, 1))
    return _C[h, up]
def raw(s, pts, cell, uv, tint=(1, 1, 1), leaf=False, part=None):
    if cell in DEF: tint = mul(tint, TI[cell]); cell = PLASTER
    return _raw(s, pts, cell, uv, tint, leaf, part)
def _clip(P, a, val, hi):
    out = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; ip = p[a] >= val if hi else p[a] <= val; iq = q[a] >= val if hi else q[a] <= val
        if ip: out.append(p)
        if ip != iq: t = (val - p[a]) / (q[a] - p[a]); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out
def poly(s, o, U, Vv, pts, cell, tint=(1, 1, 1), lift=0., uo=0., vo=0., part=None):
    if cell not in DEF: return _poly(s, o, U, Vv, pts, cell, tint, lift, uo, vo, part)
    hx, up, h, l, jt, amp = DEF[cell]; t = mul(tint, TI[cell]); us = [p[0] for p in pts]; vs = [p[1] for p in pts]
    small = max(us) - min(us) < .5 or max(vs) - min(vs) < .5
    if s.far or not h or small: return _poly(s, o, U, Vv, pts, PLASTER, mul(t, .97 if h else 1), lift, uo, vo, part)
    o, U, Vv = V(o), V(U), V(Vv); N = U.cross(Vv).normalized(); low = getattr(s, "blocks_from", -.95)
    _raw(s, [o + U * p + Vv * q + N * lift for p, q in pts], PLASTER, [(SPOTS[0][0] + .03, SPOTS[0][1] + .02)] * len(pts), mul(t, jt), part=part); g = .022
    for j in range(math.floor((min(vs) - vo) / h), math.ceil((max(vs) - vo) / h)):
        if Vv.z > .5 and (o + Vv * (vo + (j + 1) * h)).z < low: continue
        A = _clip(_clip(pts, 1, vo + j * h + g, True), 1, vo + (j + 1) * h - g, False)
        if len(A) < 3: continue
        R = random.Random(j * 7919 + int(o.x * 31) * 3 + int(o.y * 17)); a = min(p[0] for p in A); b = max(p[0] for p in A); u = uo + math.floor((a - uo) / l) * l + (l / 2 if j % 2 else 0) - l
        while u < b:
            w = l; B = _clip(_clip(A, 0, u + g, True), 0, u + w - g, False); f = 1 + R.uniform(-amp, amp); r0, r1 = R.choice(SPOTS)
            if len(B) > 2 and max(p[0] for p in B) - min(p[0] for p in B) > .06 and max(p[1] for p in B) - min(p[1] for p in B) > .05: _raw(s, [o + U * p + Vv * q + N * (lift + .014) for p, q in B], PLASTER, [(r0 + (p - u) / l * .1, r1 + (q - vo - j * h) / h * .05) for p, q in B], mul(t, f), part=part)
            u += w
def quad(s, a, b, c, d, cell, tint=(1, 1, 1), part=None):
    if cell not in DEF: return _quad(s, a, b, c, d, cell, tint, part)
    a, b, c, d = V(a), V(b), V(c), V(d); U = (b - a).normalized(); n = (b - a).cross(d - a)
    if DEF[cell][2] and not s.far and n.length > .6 and abs((c - a).dot(n.normalized())) < .01:
        n = n.normalized(); W = n.cross(U)
        if abs(U.z) > .7: U, W = W * -1, U      # courses lie level
        return poly(s, a, U, W, [((p - a).dot(U), (p - a).dot(W)) for p in (a, b, c, d)], cell, tint, part=part)
    w, h = (b - a).length, (d - a).length; x, y = s.R.choice(SPOTS)
    if max(w, h) < 3 or cell == CUT: return _raw(s, [a, b, c, d], PLASTER, [(x, y), (x + min(.1, w * .06), y), (x + min(.1, w * .06), y + min(.05, h * .06)), (x, y + min(.05, h * .06))], mul(tint, TI[cell]), part=part)
    return _quad(s, a, b, c, d, PLASTER, mul(tint, TI[cell]), part)
K.poly, K.quad, K.raw = poly, quad, raw
A0 = math.radians
def at(R, a, z=0.): return V((R * math.cos(A0(a)), R * math.sin(A0(a)), z))
def arc_pts(u, spring, R, n=8, rise=None): r = rise or R; return [(u + R * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
def surround(F, u, z, w, h, cell=CUT, wide=.24, deep=.12, stones=9, rise=None, jamb=True):
    """cut stones round a round-headed opening of width w and height h (arch included)"""
    k = F.k; R = w / 2; rise = rise or R; sp = z + h - rise
    if k.far: return
    P = lambda t, e: (u + math.cos(t) * (R + e), sp + math.sin(t) * (rise + e))
    for i in range(stones):
        a, c = math.pi * i / stones + .02, math.pi * (i + 1) / stones - .02; m = (a + c) / 2; e = wide * (1.18 if i == stones // 2 else 1); f = k.rnd(.93, 1.04); q = [P(a, -.02), P(a, e), P(m, e), P(c, e), P(c, -.02), P(m, -.02)]
        k.raw([F.P(*p, deep) for p in q], cell, [(.2 + (p[0] - u) / 8, .4 + (p[1] - sp) / 8) for p in q], (f,) * 3)
        for i0, i1 in ((1, 2), (2, 3), (4, 5), (5, 0)): k.quad(F.P(*q[i0], 0), F.P(*q[i1], 0), F.P(*q[i1], deep), F.P(*q[i0], deep), cell, (f * .86,) * 3)
    if jamb:
        n = max(2, round((sp - z) / .42))
        for s in (-1, 1):
            for i in range(n): hh = (sp - z) / n; ww = wide + (.1 if i % 2 else 0); f = k.rnd(.93, 1.04); F.box(u + s * (R + ww / 2 - .01), z + hh * (i + .5), 0, ww, hh - .02, deep, cell, (f,) * 3, "Y")
def op_rwin(b, F, u, z, w, h, cell, sill=True, wide=.24):
    """round-headed window: hole cut square, corners filled, soffit, lead glass (a lattice from inside), cut stones"""
    k = b.k; R = w / 2; sp = z + h - R; A = arc_pts(u, sp, R, 8 if not k.far else 4)
    if k.far: q = [(u - R, z), (u + R, z)] + A; k.sw([F.P(*p, .03) for p in q], "night", (.9, .85, .8)); return
    T_ = T if b.inside else .26; F.reveal(u - R, z, u + R, z + h, T_, CUT, (.72,) * 3, back=not b.inside)
    for (a, za), (c, zc) in zip(A, A[1:]):
        if a - c > 1e-4: 
            k.raw([F.P(c, zc), F.P(a, za), F.P(a, z + h + .001), F.P(c, z + h + .001)], CUT, [(.3, .3)] * 4)
            if b.inside: k.raw([F.P(a, za, -T_), F.P(c, zc, -T_), F.P(c, z + h + .001, -T_), F.P(a, z + h + .001, -T_)], PLASTER, [(.3, .3)] * 4, b.intint)
        k.quad(F.P(c, zc, 0), F.P(a, za, 0), F.P(a, za, -T_), F.P(c, zc, -T_), CUT, (.6,) * 3) if False else k.quad(F.P(a, za, -T_), F.P(c, zc, -T_), F.P(c, zc, 0), F.P(a, za, 0), CUT, (.62,) * 3)
    if b.inside: F.lattice(u, z, w, h - .08)
    else: k.quad(*F.q(u - R, z, u + R, z + h, -.24), LEAD, (.95, .95, .95)); F.box(u, z + h / 2, -.23, .06, h, .05, BEAM, (.8,) * 3)
    surround(F, u, z, w, h, wide=wide)
    if sill: F.box(u, z - .09, 0, w + 2 * wide + .2, .18, .2, CUT, (1.0,) * 3, "Y")
B.op_rwin = op_rwin
def scale(k, C, X, D, N, w, l, R, metal=("74481e", "e3b75c", "8f6026", "c08c3a", "cf9f4a", "fbe6a0"), under="c2903d"):
    """one rounded metal scale: C its middle, X across, D down the slope, N out; w wide, l from the middle to the lower rim"""
    f = R.uniform(.93, 1.05); n = 9; P = lambda t, r, o: C + X * (math.cos(t) * w / 2 * r) + D * (math.sin(t) * l * r) + N * o
    a0 = -.45; ts = [a0 + (math.pi - 2 * a0) * i / n for i in range(n + 1)]
    if k.far:
        ts = [a0 + (math.pi - 2 * a0) * i / 4 for i in range(5)]; k.sw([P(t, 1, .1) for t in ts][::-1], "white", mul(col(under, 1), f)); return
    out = [P(t, 1, .10) for t in ts]; rim = [P(t, .94, .16) for t in ts]; low = [P(t, .76, .105) for t in ts]; foot = [P(t, 1, -.05) for t in ts]
    G = [mul(col(h, u), f) for h, u in zip(metal, (0, 1, 1, 1, 1, 1))]
    for i in range(n):
        for a, c, t in ((foot, out, G[0]), (out, rim, G[1]), (rim, low, G[2] if i > 5 else G[5] if i in (1, 2) else G[4])): k.sw([a[i + 1], a[i], c[i], c[i + 1]], "white", t)
    k.sw(low[::-1], "white", G[3]); m = [P(t, .42, .118) for t in ts[::2]]; k.sw(m[::-1], "white", G[4])
def scaled_dome(k, prof, rows, seed=5, ground="7a5020", **kw):
    """a dome of rounded scales (kw: metal, under of scale()); prof = [(r, z)] from the eave up; rows = [number of scales]"""
    R = random.Random(seed); n = 24 if not k.far else 12; L = [0.]
    for a, c in zip(prof, prof[1:]): L.append(L[-1] + math.dist(a, c))
    def P(s):
        s = max(0, min(L[-1], s)); i = max(j for j in range(len(L) - 1) if L[j] <= s + 1e-9); t = (s - L[i]) / (L[i + 1] - L[i]); a, c = prof[i], prof[i + 1]; return a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, (c[0] - a[0]) / (L[i + 1] - L[i]), (c[1] - a[1]) / (L[i + 1] - L[i])
    for a, c in zip(prof, prof[1:]):
        for i in range(n): t, e = 360 * i / n, 360 * (i + 1) / n; k.sw([at(a[0], t, a[1]), at(a[0], e, a[1]), at(c[0], e, c[1]), at(c[0], t, c[1])], "white", col(ground, 1))
    pitch = (L[-1] - .35) / len(rows)
    for j, m in enumerate(rows):
        s = pitch * (j + .45); r, z, dr, dz = P(s); w = 2 * math.pi * r / m * 1.16; up = (dr, dz)
        for i in range(m):
            t = 360 * (i + (j % 2) / 2) / m; e = at(1, t); X = V((-e.y, e.x, 0)); D = V((-e.x * dr, -e.y * dr, -dz)); N = X.cross(D) * -1; N = N if N.z > 0 else N * -1; D2 = (D + N * .10).normalized(); N2 = (N - D * .10).normalized()
            scale(k, at(r, t, z) + N * .05, X, D2, N2, w, pitch * .98, R, **kw)
def ring_face(k, R0, z0, R1, z1, cell, tint=(1, 1, 1), n=24, a0=-97.5, gone=(), up=False):
    for i in range(n):
        if i in gone: continue
        a, c = a0 + 360 * i / n, a0 + 360 * (i + 1) / n; k.quad(at(R0, a, z0), at(R0, c, z0), at(R1, c, z1), at(R1, a, z1), cell, tint)
def disc(b, R, z, cell, tint=(1, 1, 1), hole=None, up=True, n=24, hull=True, draw=True):
    ring = [(R * math.cos(A0(-97.5 + 360 * i / n)), R * math.sin(A0(-97.5 + 360 * i / n))) for i in range(n)]
    c = _clip
    parts = [ring] if not hole else [c(ring, 0, hole[0], False), c(ring, 0, hole[1], True), c(c(c(ring, 0, hole[0], True), 0, hole[1], False), 1, hole[2], False), c(c(c(ring, 0, hole[0], True), 0, hole[1], False), 1, hole[3], True)]
    for q in parts:
        if len(q) < 3: continue
        p = [V((x, y, z)) for x, y in q]
        if hull: [b.H.k.raw(t, ASH, [(0, 0)] * 3) for t in [[p[0], p[i], p[i + 1]] for i in range(1, len(p) - 1)]]
        if draw: b.k.poly((0, 0, z), (1, 0, 0), (0, 1, 0), q, cell, tint) if up else b.k.poly((0, 0, z), (1, 0, 0), (0, -1, 0), [(x, -y) for x, y in q][::-1], cell, tint)
def between(k, o, U, low, up, cell, tint=(1, 1, 1)):
    """a face between two lines low and up = [(u, z) ..] from left to right as seen from its front, bent as one likes (k.poly fills only outlines without a hollow); o a point, U the way to the right"""
    f = lambda L, u: float(np.interp(u, [p[0] for p in L], [p[1] for p in L])); us = sorted({round(p[0], 4) for p in low + up})
    for a, c in zip(us, us[1:]): k.poly(o, U, Z, [q for i, q in enumerate([(a, f(low, a)), (c, f(low, c)), (c, f(up, c)), (a, f(up, a))]) if not (i == 2 and abs(f(up, c) - f(low, c)) < 1e-4 or i == 3 and abs(f(up, a) - f(low, a)) < 1e-4)], cell, tint)
def flight(b, w, run, z0, rise, n, side=.36, hull_rail=True, cell=CUT, down=2., rail=.55, both=(-1, 1)):
    """broad outer steps climbing to +y from y 0: n steps, w wide between the side walls; the side walls slope with them"""
    k = b.k; d = run / n; r = rise / n; h = w / 2
    for i in range(n if not k.far else 1):
        if k.far: q = [(-h, 0, z0), (h, 0, z0), (h, run, z0 + rise), (-h, run, z0 + rise)]; k.quad(*q, cell, (.93,) * 3); break
        y, z = i * d, z0 + (i + 1) * r; f = k.rnd(.96, 1.04); m = max(1, round(w / 1.6))
        k.quad((-h, y - .03, z - r), (h, y - .03, z - r), (h, y - .03, z), (-h, y - .03, z), cell, (.74 * f,) * 3)
        for j in range(m): a, c = -h + w * j / m, -h + w * (j + 1) / m; g = f * k.rnd(.95, 1.04); k.quad((a, y - .03, z), (c, y - .03, z), (c, y + d, z), (a, y + d, z), PAVE if False else cell, (g,) * 3)
    for i in range(n): y, z = i * d, z0 + (i + 1) * r; b.H.quad((-h, y, z), (h, y, z), (h, y + d, z), (-h, y + d, z)); b.H.quad((-h, y, z - r), (h, y, z - r), (h, y, z), (-h, y, z))
    k.quad((h, run, z0 - down), (-h, run, z0 - down), (-h, run, z0 + rise - .01), (h, run, z0 + rise - .01), cell, (.8,) * 3); k.quad((-h, -.03, z0 - down), (h, -.03, z0 - down), (h, -.03, z0), (-h, -.03, z0), cell, (.7,) * 3)          # its back in the terrace, its foot in the ground
    for s in both:
        x0, x1 = (h, h + side) if s > 0 else (-h - side, -h); S = [(-.25, z0 - down), (run + .05, z0 - down), (run + .05, z0 + rise + rail), (run - .1, z0 + rise + rail), (.1, z0 + rail + r), (-.25, z0 + rail + r)]
        for x, fl in ((x0, 1), (x1, 0)): lo_, up_ = S[:2], S[2:][::-1]; m_ = lambda L: [(-a, c) for a, c in L][::-1] if fl else L; between(k, (x, 0, 0), (0, -1, 0) if fl else (0, 1, 0), m_(lo_), m_(up_), WALL if cell == CUT else cell)
        T_ = [S[5], S[4], S[3], S[2]]
        for (a, za), (c, zc) in zip(T_, T_[1:]): k.quad((x0 - .05, a, za + .1), (x1 + .05, a, za + .1), (x1 + .05, c, zc + .1), (x0 - .05, c, zc + .1), CUT, (1.0,) * 3); [k.quad(*(q if t else q[::-1]), CUT, (.9,) * 3) for t, q in ((1, [(x1 + .05, a, za - .04), (x1 + .05, c, zc - .04), (x1 + .05, c, zc + .1), (x1 + .05, a, za + .1)]), (0, [(x0 - .05, a, za - .04), (x0 - .05, c, zc - .04), (x0 - .05, c, zc + .1), (x0 - .05, a, za + .1)]))]
        k.quad((x0 - .05, -.25, z0 - down), (x1 + .05, -.25, z0 - down), (x1 + .05, -.25, S[5][1] + .1), (x0 - .05, -.25, S[5][1] + .1), CUT, (.95,) * 3); k.quad((x1, run + .05, z0 - down), (x0, run + .05, z0 - down), (x0, run + .05, z0 + rise + rail + .1), (x1, run + .05, z0 + rise + rail + .1), CUT, (.95,) * 3)
        zr = max(1.17, rail + .1)
        for x, fl in ((x0, 1), (x1, 0)): q = [(x, -.25, z0 - 1), (x, run, z0 - 1), (x, run, z0 + rise + zr), (x, -.25, z0 + r + zr)]; b.H.quad(*(q if not fl else q[::-1]))
        b.H.quad((x0, -.25, z0 + r + zr), (x1, -.25, z0 + r + zr), (x1, run, z0 + rise + zr), (x0, run, z0 + rise + zr)); b.H.quad((x0, -.25, z0 - 1), (x1, -.25, z0 - 1), (x1, -.25, z0 + r + zr), (x0, -.25, z0 + r + zr)); b.H.quad((x1, run, z0 - 1), (x0, run, z0 - 1), (x0, run, z0 + rise + zr), (x1, run, z0 + rise + zr))
def lantern_at(b, F, u, z, name):
    k = b.k
    if k.far: return
    F.box(u, z + .55, 0, .06, .06, .5, IRON, (1.2,) * 3, ""); p = F.P(u, z, .42); lathe(k, p.x, p.y, p.z, [(.02, -.02), (.10, .02), (.15, .34), (.17, .36), (.05, .5), (.02, .56)], 6, IRON, (1.2, 1.1, .9)); lathe(k, p.x, p.y, p.z, [(.09, .04), (.155, .33)], 6, sw="glow", tint=(1, 1, .9)); b.light(name, p.x, p.y - .1, p.z + .2)
