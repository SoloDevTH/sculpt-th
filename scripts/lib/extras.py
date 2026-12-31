"""Parts beside the plain house: chimney stack, wattle fence, columns and arcades, vines, awnings, lamps, clay walls, jars, a market stall, a dome."""
import sys, os
from yardkit import *
import inside as ins
def stack(b, x, y, z0, z1, w=1.0, d=0.85, cell=ASH, stones=True):
    k = b.k; k.box((x, y, (z0 + z1) / 2), (w, d, z1 - z0), cell, (1.02, 1.0, 0.98), skip="z")
    if not k.far and stones:
        for dx, dy, ww, dd in ((-w / 2, -d / 2, 1, 1), (w / 2, -d / 2, 1, 1), (-w / 2, d / 2, 1, 1), (w / 2, d / 2, 1, 1)):
            z = z0 + 0.6
            while z < z1 - 0.3: rock(k, (x + dx * 0.86, y + dy * 0.86, z), (0.3 + 0.1 * (int(z * 3) % 2), 0.28, 0.27), None, tint=sh(k), jit=0.06, skip="z"); z += 0.31
    k.box((x, y, z1 + 0.02), (w + 0.22, d + 0.22, 0.16), DRESSED, (1.1, 1.1, 1.1), skip=""); k.box((x, y, z1 + 0.19), (w + 0.06, d + 0.06, 0.2), DRESSED, (0.98, 0.98, 0.98), skip="z")
    k.sw([V((x - w * .34, y - d * .32, z1 + 0.3)), V((x + w * .34, y - d * .32, z1 + 0.3)), V((x + w * .34, y + d * .32, z1 + 0.3)), V((x - w * .34, y + d * .32, z1 + 0.3))], "void"); b.tell("smoke", x, y, z1 + 0.4)
def fence(b, p, q, h=1.15):
    k = b.k; p, q = V((*p, 0)), V((*q, 0)); L = (q - p).length; n = max(1, round(L / 2.1)); U = (q - p) / L; N_ = (U.y, -U.x, 0)
    for i in range(n + 1): c = p.lerp(q, i / n); post(k, c.x, c.y, h + 0.1, 0.15)
    for z in (0.5, 0.95): bar(k, p + Z * z, q + Z * z, 0.12, 0.07, N_)
    b.H.quad(tuple(p), tuple(q), tuple(q + Z * h), tuple(p + Z * h)); b.H.quad(tuple(q), tuple(p), tuple(p + Z * h), tuple(q + Z * h))
def _dress(b, G, hs, z):
    """skirting and things on the free stretches of one inner wall"""
    k = b.k; inside.skirting(k, G, z, hs); T_ = (inside.tapestry, inside.wall_shelf, inside.hooks, inside.picture, inside.herbs); busy = [(h[0] - 0.3, h[2] + 0.3) for h in hs if h[1] < z + 2.3 and h[3] > z + 0.9]; u = 0.9; n = int(abs(G.p0.x * 3 + G.p0.y * 5 + z)) % 5
    while u < G.L - 0.8:
        p = G.P(u, 0, 0.15)
        if not any(a < u + 0.62 and c > u - 0.62 for a, c in busy) and not any(x0 < p.x < x1 and y0 < p.y < y1 and (zz is None or abs(zz - z) < 0.5) for x0, x1, y0, y1, zz in b.keep): T_[n % 5](k, G, u, z + 1.05); n += 1; u += 2.2
        else: u += 0.3
g, H1 = 3.35, 6.8; WHITE = (1, 1, 1); PIL = (1.1, 1.08, 1.05)
def column(k, x, y, z0, z1, r=0.2):
    if k.far: k.box((x, y, (z0 + z1) / 2), (0.4, 0.4, z1 - z0), PLASTER, skip="zZ"); return
    k.box((x, y, z0 + 0.09), (r * 2.6, r * 2.6, 0.18), DRESSED, PIL); h = z1 - z0
    lathe(k, x, y, z0, [(r * f, t) for f, t in ((1.28, 0.18), (1.32, 0.24), (1.02, 0.3), (1.0, h * 0.4), (0.9, h - 0.36), (0.98, h - 0.33), (0.98, h - 0.29), (0.9, h - 0.26), (1.2, h - 0.16))], 12, MARBLE, (1.04, 1.03, 1.0)); k.box((x, y, z1 - 0.08), (r * 2.7, r * 2.7, 0.16), DRESSED, PIL, skip="")
def arcade(b, p0, p1, z0, z1, n, e0=0.45, e1=0.45, para=0.0, r=0.2, cell=PLASTER, foot=0.0, ring=True, spring=None, tint=None):
    """an arcade of n round arches from p0 to p1 (seen from outside), 0.4 thick, on columns; para: a parapet between them; tint: its colour, else that of the house (plaster)"""
    tint = tint or (getattr(b, "tone", (1, 1, 1)) if cell == PLASTER else (1, 1, 1)); sh_ = lambda q: tuple(q * v for v in tint)
    k = b.k; F = Face(k, p0, p1); L = F.L; th = 0.4; w = (L - e0 - e1) / n; col = 0.42; R = (w - col) / 2; sp = spring or (z1 - 0.32 - R); m = 9 if not k.far else 4
    G = Face(k, tuple((F.p0 + F.U * L - F.N * th))[:2], tuple((F.p0 - F.N * th))[:2])      # its back
    us = [e0 + w * i for i in range(n + 1)]; cs = [(us[i] + us[i + 1]) / 2 for i in range(n)]; ends = [(0, e0 + col / 2), (L - e1 - col / 2, L)]
    for a, c in ends: F.tri([(a, z0 - (0.6 if z0 <= 0 else 0)), (c, z0 - (0.6 if z0 <= 0 else 0)), (c, z1), (a, z1)], cell, tint); G.tri([(L - c, z0), (L - a, z0), (L - a, z1), (L - c, z1)], cell, tint)
    for u, s in ((ends[0][1], 1), (ends[1][0], -1)):
        q = [F.P(u, z0, 0), F.P(u, z0, -th), F.P(u, sp, -th), F.P(u, sp, 0)]; k.quad(*(q if s > 0 else q[::-1]), cell, sh_(.95))
    zb = z0 - (0.6 if z0 <= 0 else 0)      # its two ends and its top are closed
    k.quad(F.P(0, zb, -th), F.P(0, zb, 0), F.P(0, z1, 0), F.P(0, z1, -th), cell, sh_(.95)); k.quad(F.P(L, zb, 0), F.P(L, zb, -th), F.P(L, z1, -th), F.P(L, z1, 0), cell, sh_(.95)); k.quad(F.P(0, z1, 0), F.P(L, z1, 0), F.P(L, z1, -th), F.P(0, z1, -th), cell, tint)
    for i in range(1, n):      # the pier over each column
        u = us[i]; a, c = u - col / 2, u + col / 2; F.tri([(a, sp), (c, sp), (c, z1), (a, z1)], cell, tint); G.tri([(L - c, sp), (L - a, sp), (L - a, z1), (L - c, z1)], cell, tint); q = [F.P(a, sp, -th), F.P(c, sp, -th), F.P(c, sp, 0), F.P(a, sp, 0)]; k.quad(*q, cell, tint)
        c_ = F.P(u, 0, -th / 2); column(k, c_.x, c_.y, z0 + para + (0.0 if para else foot), sp, r); b.H.box(c_.x - 0.17, c_.y - 0.17, z0 - (1.6 if z0 <= 0 else 0), c_.x + 0.17, c_.y + 0.17, z1)
    for u in cs:
        A = [(u + R * math.cos(math.pi * i / m), sp + R * math.sin(math.pi * i / m)) for i in range(m + 1)]
        for (a, za), (c, zc) in zip(A, A[1:]):
            F.tri([(c, zc), (a, za), (a, z1), (c, z1)], cell, tint); G.tri([(L - a, za), (L - c, zc), (L - c, z1), (L - a, z1)], cell, tint); q = [F.P(a, za, -th), F.P(a, za, 0), F.P(c, zc, 0), F.P(c, zc, -th)]; k.quad(*q, cell, sh_(.85))
        if ring and not k.far:
            for i in range(9):
                a, c = math.pi * i / 9 + 0.012, math.pi * (i + 1) / 9 - 0.012; P = lambda t, e: (math.cos(t) * (R + e), math.sin(t) * (R + e)); k.extrude(F.P(u, sp, 0.015), F.U, Z, F.N, [P(a, -0.015), P(a, 0.17), P(c, 0.17), P(c, -0.015)], 0.07, DRESSED, mul(PIL, k.rnd(0.94, 1.08)))
        if para:
            a, c = u - w / 2 + 0.12, u + w / 2 - 0.12; o = -th / 2; F.box(u, z0 + para / 2, o - 0.12, c - a, para, 0.24, cell, WHITE, "z"); F.box(u, z0 + para, o - 0.18, c - a, 0.1, 0.36, DRESSED, PIL, ""); f = F.P(u, 0, -th / 2)
    if para:
        for F_, G_ in ((F, G),): b.H.wall(p0, p1, z0 - 0.3, z0 + 1.15, ()); q0, q1 = F.p0 - F.N * th, F.p0 + F.U * L - F.N * th; b.H.wall((q1.x, q1.y), (q0.x, q0.y), z0 - 0.3, z0 + 1.15, ()); 
    b.H.wall(p0, p1, sp + R * 0.55, z1, ()); q0, q1 = F.p0 - F.N * th, F.p0 + F.U * L - F.N * th; b.H.wall((q1.x, q1.y), (q0.x, q0.y), sp + R * 0.55, z1, ())
    for a, c in ends: q0, q1 = F.P(a, 0), F.P(c, 0, -th); b.H.box(min(q0.x, q1.x), min(q0.y, q1.y), z0 - (1.6 if z0 <= 0 else 0), max(q0.x, q1.x), max(q0.y, q1.y), z1)
    k.faces.remove(G); return F
def vine(k, F, us, z, dens=0.6, cell2=True):
    """a vine led along a wall"""
    if k.far:
        for i in range(int((us[1] - us[0]) / 1.2)): k.leafs(F.P(us[0] + 0.6 + i * 1.2, z, 0.2), F.N, 0.5, 1, (0.95, 1, 0.8))
        return
    u = us[0]
    while u < us[1]:
        for _ in range(2 if k.R.random() < dens * 0.7 else 1):
            p = F.P(u + k.rnd(-.12, .12), z + k.rnd(-0.26, 0.2) + 0.08 * math.sin(u * 2.1), 0.12 + k.rnd(0, 0.16)); leaf2(k, p, F.N, k.rnd(0.2, 0.3), BLUE if k.R.random() < 0.35 else LEAF)
        if k.R.random() < 0.25:
            for j in range(3): leaf2(k, F.P(u, z - 0.3 - j * 0.16, 0.16), F.N, 0.15, LEAF)
        u += 0.17
    P = [F.P(us[0] + (us[1] - us[0]) * i / 14, z + 0.08 * math.sin(i * 1.7), 0.07) for i in range(15)]
    for a, c in zip(P, P[1:]): k.tube(a, c, 0.035, 0.035, 5, BEAM, cap=False)
def climber(k, F, u, z0, z1, lean=0.0):
    """the stem that carries it, up a column"""
    P = [F.P(u + 0.1 * math.sin(i * 1.3) + lean * i / 7, z0 + (z1 - z0) * i / 7, 0.09 + 0.05 * math.cos(i * 1.7)) for i in range(8)]
    for i, (a, c) in enumerate(zip(P, P[1:])): k.tube(a, c, 0.07 - i * 0.005, 0.065 - i * 0.005, 5, BEAM, (0.9, 0.85, 0.75), cap=False)
    if not k.far:
        for i in range(16): t = i / 15; leaf2(k, F.P(u + k.rnd(-.28, .28) + lean * t, z0 + 0.5 + (z1 - z0 - 0.4) * t, 0.16), F.N, k.rnd(0.14, 0.24), LEAF)
def leaf2(k, p, n, r, cell=LEAF, tint=(1, 1, 1)):
    n = (V(n).normalized() + V((k.rnd(-.6, .6), k.rnd(-.6, .6), k.rnd(-.2, .8)))).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X); a = k.rnd(0, 6.28); X, Y = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a); f = k.rnd(0.8, 1.15); p = V(p)
    k.raw([p - X * r - Y * r, p + X * r - Y * r, p + X * r + Y * r, p - X * r + Y * r], cell, [(0.03, 0.03), (0.97, 0.03), (0.97, 0.97), (0.03, 0.97)], tuple(f * t for t in tint), leaf=True)
def brass_lamp(b, F, u, z, out=0.55, name=None):
    k = b.k; a, e = F.P(u, z, 0), F.P(u, z, out)
    k.tube(a, e, 0.025, 0.025, 6, SWATCH, sw="brass"); k.tube(F.P(u, z - 0.4, 0), F.P(u, z, out * 0.75), 0.018, 0.018, 5, SWATCH, sw="brass"); F.box(u, z - 0.2, 0, 0.12, 0.62, 0.03, SWATCH, (0.9,) * 3, "Y", "brass"); lantern(b, e.x, e.y, z - 0.42, 1.0, name, cell=SWATCH, metal=(1, 1, 1)) if False else lamp_b(b, e.x, e.y, z - 0.42, name)
def lamp_b(b, x, y, z, name=None, s=1.0):
    k = b.k; r, hh, n = 0.13 * s, 0.34 * s, 6
    if name: b.own.add(name); b.light(name, x, y, z); b.tell("lamps", x, y, z)
    P = lambda rr, zz, i: V((x + rr * math.cos(1.0472 * i + .52), y + rr * math.sin(1.0472 * i + .52), z + zz))
    for i in range(n):
        k.sw([P(r * .8, -hh / 2, i), P(r * .8, -hh / 2, i + 1), P(r * 1.05, hh / 2, i + 1), P(r * 1.05, hh / 2, i)], "glow", (1.5, 1.35, 1.05)); k.sw([P(r * 1.5, hh / 2, i), P(r * 1.5, hh / 2, i + 1), V((x, y, z + hh * 0.98))], "brass", (0.95 + 0.1 * (i % 2),) * 3); k.sw([P(r * .95, -hh / 2 - .05, i + 1), P(r * .95, -hh / 2 - .05, i), P(r * 1.0, -hh / 2, i), P(r * 1.0, -hh / 2, i + 1)][::-1], "brass", (0.8,) * 3)
        if not k.far: k.tube(P(r * .82, -hh / 2, i), P(r * 1.07, hh / 2, i), 0.014, 0.014, 4, SWATCH, sw="brass", cap=False)
    k.tube((x, y, z + hh * .9), (x, y, z + hh * .9 + 0.24), 0.012, 0.012, 4, SWATCH, sw="dbrass", cap=False)
def awn(b, F, u0, u1, z, out=1.2, drop=0.5, cols=("linen", "turq"), n=8):
    k = b.k; w = (u1 - u0) / n
    for i in range(n):
        if k.worn and k.R.random() < .4: continue
        c = cols[i % 2]; q = [F.P(u0 + i * w, z - drop, out), F.P(u0 + (i + 1) * w, z - drop, out), F.P(u0 + (i + 1) * w, z, 0.03), F.P(u0 + i * w, z, 0.03)]; k.sw(q, c); k.sw([v - Z * 0.02 for v in q[::-1]], c, (0.7,) * 3)
        t = [F.P(u0 + i * w, z - drop, out), F.P(u0 + i * w, z - drop - 0.2, out), F.P(u0 + (i + .5) * w, z - drop - 0.28, out), F.P(u0 + (i + 1) * w, z - drop - 0.2, out), F.P(u0 + (i + 1) * w, z - drop, out)]; k.sw(t, c, (0.92,) * 3); k.sw(t[::-1], c, (0.7,) * 3)
def pan_roof(k, **kw): return dict(kind="pan", tw=0.31, ch=0.5, rows=4, per=8, **kw)
CLAY = (1, 1, 1); g, H1 = 3.2, 6.1
def toron(k, F, z, us, out=0.42):
    if k.far: return
    for u in us: k.tube(F.P(u, z, -0.05), F.P(u, z + 0.01, out * k.rnd(0.85, 1.1)), 0.075, 0.07, 6, BEAM, mul((1.0, 0.95, 0.88), k.rnd(0.85, 1.1)))
def clay_wall(b, p, q, h=3.6, th=0.7, beams=True, lean=0.2, walk=True):
    """a stretch of the outer wall: leaning a little, a rounded coping, beam ends"""
    k = b.k; p, q = V((*p, 0)), V((*q, 0)); d = q - p; L = d.length
    with b.at(p.x, p.y, 0, math.degrees(math.atan2(d.y, d.x))):
        b.H.box(0, -th / 2 - .1, -1.6, L, th / 2 + .1, h); zs = [-0.6, 0.0, 0.55, 1.5, h] if not k.far else [-0.4, 1.2, h]; X = lambda z: th / 2 + lean * (1 - max(0, z) / h)
        for a, c in zip(zs, zs[1:]): k.quad((0, -X(a), a), (L, -X(a), a), (L, -X(c), c), (0, -X(c), c), PLASTER if a > -1 else OLDPLASTER); k.quad((L, X(a) - .1, a), (0, X(a) - .1, a), (0, X(c) - .1, c), (L, X(c) - .1, c), OLDPLASTER)
        for x, s in ((0, -1), (L, 1)): e = [(x, -X(0), -.6), (x, X(0) - .1, -.6), (x, X(h) - .1, h), (x, -X(h), h)]; k.quad(*(e if s > 0 else e[::-1]), PLASTER)
        n = max(1, round(L / 1.3)) if not k.far else 1
        for i in range(n):      # soft coping
            a, c = L * i / n, L * (i + 1) / n; f = k.rnd(0.94, 1.08); t = mul(CLAY, f); w = th / 2 + 0.07; H = h + k.rnd(-0.02, 0.03)
            pr = [(-w, h - 0.05), (-w, H + 0.1), (-w * 0.6, H + 0.2), (w * 0.6 - .05, H + 0.2), (w - .05, H + 0.1), (w - .05, h - 0.05)]
            for (y0, z0), (y1, z1) in zip(pr, pr[1:]): k.quad((a, y0, z0), (c, y0, z0), (c, y1, z1), (a, y1, z1), CREAM, t)
        F = Face(k, (0, -th / 2), (L, -th / 2)); k.faces.remove(F)
        if beams: toron(k, F, h - 0.75, [0.7 + i * (L - 1.4) / max(1, round((L - 1.4) / 1.25)) for i in range(max(1, round((L - 1.4) / 1.25)) + 1)])
clay_wall = ruined(clay_wall)
def jar(k, x, y, z, r=0.25, col="terra"): lathe(k, x, y, z, [(r * a, r * c) for a, c in ((0, .01), (.45, 0), (.8, .5), (1.0, 1.2), (.95, 1.8), (.6, 2.35), (.42, 2.5), (.42, 2.7), (.55, 2.85), (.4, 2.85), (.32, 2.6), (0, 2.5))], 14, sw=col)
def stall(b, x, y, turn, w=2.2):
    k = b.k
    with b.at(x, y, 0, turn):
        k.box((0, 0, .8), (w, .9, .07), PLANK, WOOD, skip=""); b.H.box(-w / 2, -.45, 0, w / 2, .45, .85)
        for a in (-1, 1): [k.box((a * (w / 2 - .1), e, .4), (.09, .09, .8), BEAM, skip="z") for e in (-.35, .35)]
        if k.far: return
        for i in range(4):
            u = -w / 2 + .32 + i * (w - .6) / 3; k.tube((u, -.1, .84), (u, -.1, .98), .16, .21, 9, PLANK, (1.3, 1.1, .8), cap=False); k.sw([V((u + .2 * math.cos(j * .7854), -.1 + .2 * math.sin(j * .7854), .96)) for j in range(8)], ("orange", "green", "dred", "gold")[i])
            for j in range(7): a = j * .9; r = .13 * (j > 0); lathe(k, u + r * math.cos(a), -.1 + r * math.sin(a), .95, [(0, 0), (.05, .03), (.05, .07), (0, .1)], 6, sw=("orange", "green", "dred", "amber")[i])
def dome_(b, x, y, z, r):
    """a low whitewashed dome with a knob, on a drum"""
    k = b.k; n = 18 if not k.far else 8; lathe(k, x, y, z, [(r * 1.08, -.3), (r * 1.08, .25), (r, .3)], n, CREAM); lathe(k, x, y, z + .3, [(r * math.cos(a), r * .85 * math.sin(a)) for a in [i * math.pi / 14 for i in range(8)]], n, CREAM, (1.05, 1.04, 1.02)); lathe(k, x, y, z + .3 + r * .84, [(.16, 0), (.12, .12), (.2, .28), (.1, .44), (0, .7)], 8, sw="clay") if not k.far else None
