"""set T1, thatched family: thatch roof, half-timbering, wattle and the things of a farm yard.  x right, y back, z up, metres."""
import sys, math, random; from dz import *
def tone_(R, c, a, b):
    """one tone for red, green and blue (a tone for each was seen as coloured beads along the straw, 29 Dec 2026); three numbers are still drawn, so that every shape stays where it was"""
    k = [R.uniform(a, b) for _ in c][0]; return tuple(min(1, k * v) for v in c)
import yardkit as yk

UVT = [(0.1, 0.1), (0.14, 0.1), (0.12, 0.3)]

def tb(k, a, c, r=.04, sw="brown", n=4, r1=None): k.tube(a, c, r, r if r1 is None else r1, n, SWATCH, sw=sw)
def pole(k, a, c, r=.05, t=(.8, .7, .6), n=4, cell=BEAM): k.tube(a, c, r, r * .85, n, cell, t)
def noise(u, v, s): return math.sin(u * 2.3 + s) * math.sin(v * 7.1 + u * .7 + s) * .6 + math.sin(u * 6.1 + v * 3.0 + s * 2.0) * .4

# ------------------------------------------------------------------ thatch
class Slope:
    """one thatched slope in the local frame: eave at y = ye (height ze), ridge at y = yr (height zr); u = x from u0 to u1"""
    pale = (0, (1, 1, 1))      # (share of the bundles in the paler stuff, its colour)
    def __init__(s, u0, u1, ye, ze, yr, zr, th=.3, seed=1, bumps=(), sag=.06, droop=.14):
        s.u0, s.u1, s.ye, s.ze, s.yr, s.zr, s.th, s.seed, s.bumps, s.sag, s.droop = u0, u1, ye, ze, yr, zr, th, seed, bumps, sag, droop
        d = V((0, yr - ye, zr - ze)); s.S = d.length; s.d = d / s.S; n = V((0, -s.d.z, s.d.y)); s.n = n if n.z > 0 else -n
    def bump(s, u, v):
        """an eyebrow: (middle, half width, height): the eave is lifted over a little window"""
        z = 0.0
        for c, w, a in s.bumps:
            q = abs(u - c) / w
            if q < 1: z += a * (math.cos(q * math.pi / 2) ** 1.4) * max(0.0, 1 - v / .72) ** 1.15
        return z
    def base(s, u, v):
        L = s.u1 - s.u0; end = max(0.0, 1 - min(u - s.u0, s.u1 - u) / .7)
        z = s.ze + (s.zr - s.ze) * v + s.bump(u, v) - s.sag * math.sin(math.pi * min(1, max(0, (u - s.u0) / L))) * v - s.droop * end * end
        return V((u, s.ye + (s.yr - s.ye) * v, z))
    def P(s, u, v, l): return s.base(u, v) + s.n * (l + (.045 * noise(u, v, s.seed) if l > .05 else 0))
    def top(s, u, v, o=0.0): return s.P(u, v, s.th + o)

def cols(u0, u1, step):
    a = [u0]; x = math.floor(u0 / step + 1.001) * step
    while x < u1 - .06: a.append(x); x += step
    a.append(u1); return a

def straw(k, pts, us, vs, tint, cell=THATCH):
    o = math.floor(min(us) / 2.0 + 1e-6) * 2.0; k.raw(pts, cell, [((u - o) / 2.0, (v / 2.0) % 1 * .9 + .03) for u, v in zip(us, vs)], tint)

def tooth(k, a, b, c, t, both=False):
    k.raw([a, c, b], THATCH, UVT, t)
    if both: k.raw([a, b, c], THATCH, UVT, t)

def slope_lay(k, S, tint=(1, 1, 1), bands=0, step=.21, seed=3, under=(.42, .34, .24), teeth=True, ends=(True, True)):
    R = random.Random(seed + S.seed); u0, u1 = S.u0, S.u1; cu = cols(u0, u1, step); nb = bands or max(3, round(S.S / .72))
    if k.far:
        for a, b in zip(cols(u0, u1, 2.0), cols(u0, u1, 2.0)[1:]):
            straw(k, [S.base(a, 0) + S.n * S.th, S.base(b, 0) + S.n * S.th, S.base(b, 1) + S.n * S.th, S.base(a, 1) + S.n * S.th], [a, b, b, a], [0, 0, 1.9, 1.9], tint)
            k.raw([S.base(a, 0), S.base(a, 1), S.base(b, 1), S.base(b, 0)], THATCH, [(0, 0), (0, 1), (1, 1), (1, 0)], under)
        for u, s in ((u0, -1), (u1, 1)):
            q = [S.base(u, 0), S.base(u, 0) + S.n * S.th, S.base(u, 1) + S.n * S.th, S.base(u, 1)]
            k.raw(q if s < 0 else q[::-1], THATCH, [(0, 0), (.1, 0), (.1, 1), (0, 1)], tuple(.7 * v for v in tint))
        return
    jit = [[R.uniform(-.13, .05) if j else R.uniform(-.1, .06) for _ in cu] for j in range(nb)]
    for j in range(nb):
        v1 = (j + 1) / nb; shade = R.uniform(.93, 1.05)
        V0 = [max(-.02, j / nb + jit[j][i] / S.S) for i in range(len(cu))]; L0 = S.th + .085 if j else S.th * .95; L1 = S.th - .02
        for i in range(len(cu) - 1):
            a, b = cu[i], cu[i + 1]; va, vb = V0[i], V0[i + 1]; f = shade * R.uniform(.9, 1.08); t = tuple(min(1, f * v) for v in tint)
            pa, pb, pc, pd = S.P(a, va, L0), S.P(b, vb, L0), S.P(b, v1, L1), S.P(a, v1, L1); cell = THATCH
            if R.random() < S.pale[0]: cell = PLASTER; t = tuple(min(1, f * v * x) for v, x in zip(tint, S.pale[1]))
            straw(k, [pa, pb, pc, pd], [a, b, b, a], [va * S.S, vb * S.S, v1 * S.S, v1 * S.S], t, cell)
            qa, qb = S.P(a, va + (.0 if j else .0), S.th - .06 if j else 0), S.P(b, vb, S.th - .06 if j else 0)      # the cut ends of this layer
            straw(k, [qa, qb, pb, pa], [a, b, b, a], [va * S.S, va * S.S, va * S.S + .3, va * S.S + .3], tuple(v * (.74 if j else .7) for v in t), cell)
            if not teeth: continue
            n = max(2, round((b - a) / .1))
            for m in range(n):
                p, q = a + (b - a) * m / n, a + (b - a) * (m + 1) / n; vp = va + (vb - va) * m / n; vq = va + (vb - va) * (m + 1) / n; ln = R.uniform(.05, .2)
                A, B = S.P(p, vp, L0), S.P(q, vq, L0); mid = (p + q) / 2 + R.uniform(-.04, .04)
                if j: tooth(k, A, B, S.P(mid, (vp + vq) / 2 - ln / S.S, S.th + .02), tone_(R, t, .7, 1.0))
                else:
                    E0, E1 = S.P(p, vp, 0), S.P(q, vq, 0); C = (E0 + E1) / 2 + V((R.uniform(-.04, .04), R.uniform(-.05, .03), -ln - .03))
                    tooth(k, E0, E1, C, tone_(R, t, .55, .85), True)
    if teeth:      # loose straws lying over the layers, light and dark: the grain of the thatch
        for i in range(int((u1 - u0) * S.S * 4.5)):
            a = R.uniform(u0 + .1, u1 - .1); v = R.uniform(.06, .95); ln = R.uniform(.18, .42) / S.S; w = R.uniform(.012, .022); f = R.choice((1.18, 1.1, .74, .8))
            tooth(k, S.P(a - w, v, S.th + .093), S.P(a + w, v, S.th + .093), S.P(a + R.uniform(-.07, .07), v - ln, S.th + .1), tuple(min(1, x * f) for x in tint))
    for a, b in zip(cols(u0, u1, .9), cols(u0, u1, .9)[1:]):      # under side
        for j in range(4):
            v, w = j / 4, (j + 1) / 4
            k.raw([S.base(a, v), S.base(a, w), S.base(b, w), S.base(b, v)], THATCH, [(.1, .1), (.1, .4), (.4, .4), (.4, .1)], under)
    m = max(5, nb * 2)
    for u, s, on in ((u0, -1, ends[0]), (u1, 1, ends[1])):      # the thick verge
        if not on: continue
        for j in range(m):
            v, w = j / m, (j + 1) / m; t = tone_(R, tint, .6, .8)
            q = [S.base(u, v), S.P(u, v, S.th + .03), S.P(u, w, S.th + .03), S.base(u, w)]
            straw(k, q if s < 0 else q[::-1], [0, .3, .3, 0] if s < 0 else [0, .3, .3, 0], [v * S.S] * 2 + [w * S.S] * 2 if False else ([v * S.S, v * S.S, w * S.S, w * S.S] if s < 0 else [w * S.S, w * S.S, v * S.S, v * S.S]), t)
            for h in range(3):
                va = v + (w - v) * h / 3; vb = va + (w - v) / 3; c = S.P(u + s * R.uniform(.02, .11), va - R.uniform(.04, .2) / S.S, R.uniform(0, S.th * .8))
                tooth(k, S.P(u, va, S.th * .8), S.P(u, vb, S.th * .5), c, t, True)

def thatch_roof(b, x0, x1, y0, y1, H, rh, ov=.45, og=.45, th=.3, tint=(1, 1, 1), seed=1, front=(), back=(), sag=.06, ridge=True, pale=(0, (1, 1, 1))):
    """the whole roof, ridge along x over the walls x0..x1, y0..y1.  Returns (front slope, back slope, z of the ridge's crown)"""
    k = b.k; ym = (y0 + y1) / 2; sl = rh / ((y1 - y0) / 2); ze = H - ov * sl; zr = H + rh
    F = Slope(x0 - og, x1 + og, y0 - ov, ze, ym, zr, th, seed, front, sag); B2 = Slope(x0 - og, x1 + og, y1 + ov, ze, ym, zr, th, seed + 4, back, sag)
    F.pale = B2.pale = pale; slope_lay(k, F, tint, seed=seed); mirror_lay(k, B2, ym, tint, seed + 9)
    crown = zr + th * F.n.z + .12
    if ridge:      # the rounded ridge over the meeting of the two slopes
        cu = cols(F.u0, F.u1, .45); R = random.Random(seed + 31)
        for a, c in zip(cu, cu[1:]):
            def pts(u):
                m = F.base(u, 1.0); h = m.z - zr
                return [F.P(u, .93, th + .02), V((u, ym, crown + h + .03 * noise(u, 1, seed))), V((u, 2 * ym - F.P(u, .93, th + .02).y, F.P(u, .93, th + .02).z))]
            p, q = pts(a), pts(c); t = tone_(R, tint, .9, 1.06)
            straw(k, [p[0], q[0], q[1], p[1]], [a, c, c, a], [0, 0, .4, .4], t); straw(k, [p[1], q[1], q[2], p[2]], [a, c, c, a], [.4, .4, .8, .8], t)
        for u, s in ((F.u0, -1), (F.u1, 1)):
            p = [F.base(u, .93), F.P(u, .93, th + .02), V((u, ym, crown + F.base(u, 1).z - zr)), V((u, 2 * ym - F.P(u, .93, th + .02).y, F.P(u, .93, th + .02).z)), V((u, 2 * ym - F.base(u, .93).y, F.base(u, .93).z)), F.base(u, 1.0)]
            for i in range(1, len(p) - 1):
                q = [p[0], p[i], p[i + 1]]
                k.raw(q if s < 0 else q[::-1], THATCH, [(.1, .1), (.3, .1), (.2, .4)], tuple(.7 * v for v in tint))
    return F, B2, crown

def mirror_lay(k, S, ym, tint, seed):
    """lay a front slope and turn it over the ridge line y = ym (the faces are turned back outwards)"""
    M, fl = k.M.copy(), k.flip
    mir = Matrix.Translation(V((0, 2 * ym, 0))) @ Matrix.Diagonal(V((1, -1, 1, 1)))
    T = Slope(S.u0, S.u1, 2 * ym - S.ye, S.ze, ym, S.zr, S.th, S.seed, S.bumps, S.sag, S.droop); T.pale = S.pale
    k.M = M @ mir; k.flip = not fl; slope_lay(k, T, tint, seed=seed); k.M, k.flip = M, fl

def patch(k, S, u, v, ru, rv, cell=THATCH, tint=(1, 1, 1), lift=.1, seed=1, sw=None, n=11):
    """a ragged patch lying on a slope (moss, a mend, a dark hole); ru metres along, rv metres up"""
    if k.far: return
    R = random.Random(seed); P = [(u + math.cos(6.2832 * i / n) * ru * R.uniform(.7, 1.15), v + math.sin(6.2832 * i / n) * rv / S.S * R.uniform(.7, 1.15)) for i in range(n)]
    P = [(min(S.u1 - .02, max(S.u0 + .02, a)), min(.97, max(.01, c))) for a, c in P]
    def lerp(p, f): return (u + (p[0] - u) * f, v + (p[1] - v) * f)
    for f0, f1 in ((0, .5), (.5, 1)):
        for i in range(n):
            j = (i + 1) % n; q = [lerp(P[i], f0), lerp(P[i], f1), lerp(P[j], f1), lerp(P[j], f0)]
            if f0 == 0: q = q[:3]
            if S.ye > S.yr: q = q[::-1]      # the back slope is seen from the other side
            pts = [S.top(a, c, lift + R.uniform(0, .006)) for a, c in q]
            if sw: k.sw(pts, sw, tint)
            else: straw(k, pts, [a - u + .9 for a, _ in q], [c * S.S for _, c in q], tint)

def tufts_on(k, S, u, v, ru, rv, n, tint, seed=1, lift=.1):
    if k.far: return
    R = random.Random(seed)
    for _ in range(n):
        a, c = u + R.uniform(-ru, ru), v + R.uniform(-rv, rv) / S.S; a = min(S.u1 - .1, max(S.u0 + .1, a)); c = min(.95, max(.05, c)); w = R.uniform(.04, .09); ln = R.uniform(.12, .3)
        tooth(k, S.top(a - w, c, lift), S.top(a + w, c, lift), S.top(a + R.uniform(-.1, .1), c - ln / S.S, lift + R.uniform(.03, .1)), tone_(R, tint, .75, 1.05), True)

def laths(k, S, u, v, ru, rv, seed=1):
    """a hole in an old roof: dark, the laths bare across it"""
    if k.far: return
    patch(k, S, u, v, ru * 1.1, rv * 1.1, sw="dbrown", lift=.1, seed=seed, tint=(.55, .5, .45))
    R = random.Random(seed)
    for i in range(3):
        c = v + (i - 1) * rv * .55 / S.S; pole(k, S.top(u - ru, c + R.uniform(-.02, .02), .15), S.top(u + ru, c + R.uniform(-.02, .02), .15), .035, (1, .92, .8))
    for i in range(4):
        a = u + (i - 1.5) * ru * .5; pole(k, S.top(a, v - rv / S.S, .18), S.top(a + R.uniform(-.08, .08), v + rv / S.S, .18), .035, (.9, .8, .7))
    tufts_on(k, S, u, v + rv * .9 / S.S, ru, .08, 12, (.9, .85, .75), seed, .14)

def pegs(b, F, Bk, x0, x1, n, seed=1, h=.62, rail=True, t=(.95, .8, .66)):
    """the crossed pegs along the ridge and the two poles that they hold down"""
    k = b.k
    if k.far: return
    R = random.Random(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1) + R.uniform(-.06, .06)
        for S, s in ((F, -1), (Bk, 1)):
            a = S.top(x + s * .17, .74, .12); e = a + (V((x, F.yr, F.base(x, 1).z + F.th * F.n.z + .2)) - a) * (1 + h * R.uniform(.45, .65)); pole(k, a, e, .06, t, 4)
    if rail:
        for v in (.8, .93):
            for a, c in zip(cols(x0 - .2, x1 + .2, 1.1), cols(x0 - .2, x1 + .2, 1.1)[1:]):
                p, q = F.top(a, v, .12), F.top(c, v, .12); pole(k, p, q, .045, t, 4)
                if v < .9: pole(k, V((p.x, 2 * F.yr - p.y, p.z)), V((q.x, 2 * F.yr - q.y, q.z)), .045, t, 4)

def thatch_lean(b, x0, x1, yf, zf, yb, zb, tint=(1, 1, 1), th=.18, seed=5, pale=(.35, (.68, .64, .5))):
    """a little thatched lean-to roof falling towards -y"""
    S = Slope(x0, x1, yf, zf, yb, zb, th, seed, (), .02, .05); S.pale = pale; slope_lay(b.k, S, tint, step=.3, seed=seed); return S

# ------------------------------------------------------------------ walls
def clip_runs(a, c, cuts):
    out = []; x = a
    for p, q in sorted(cuts):
        if q <= x or p >= c: continue
        if p > x: out.append((x, p))
        x = max(x, q)
    if x < c: out.append((x, c))
    return [(p, q) for p, q in out if q - p > .08]

def studs(F, us, z0, z1, w=.19, d=.085, m=.09, tint=None):
    """upright timbers, broken where an opening is"""
    k = F.k
    for u in us:
        for a, c in clip_runs(z0, z1, [(h[1] - .06, h[3] + .06) for h in F.holes if h[0] - m < u < h[2] + m]):
            F.beam(u, a, u, c, w, d + k.rnd(0, .012), tint=tint)

def rails(F, zs, u0=None, u1=None, w=.17, d=.075, tint=None):
    k = F.k; u0 = -.02 if u0 is None else u0; u1 = F.L + .02 if u1 is None else u1
    for z in zs:
        for a, c in clip_runs(u0, u1, [(h[0] - .04, h[2] + .04) for h in F.holes if h[1] - .05 < z < h[3] + .05]):
            F.beam(a, z, c, z, w, d + k.rnd(0, .008), tint=tint)

def braces(F, L, w=.16, bow=.1, tint=None):
    """L: (u0, z0, u1, z1)"""
    if F.k.far: return
    for i, q in enumerate(L): bowed(F, q[0], q[1], q[2], q[3], bow * (1 if i % 2 else -1), w, .08, tint)

def wattle(k, p0, p1, z0, z1, out, gap=.3, row=.125, amp=.05, seed=1, top_stakes=.22, tint=(1, .95, .86), back=False, ragged=0.0):
    """woven rods between stakes from p0 to p1 (x, y); out = the side one sees it from, (x, y)"""
    R = random.Random(seed); a = V((p0[0], p0[1], 0)); d = V((p1[0] - p0[0], p1[1] - p0[1], 0)); L = d.length; U = d / L; N = V((out[0], out[1], 0)).normalized()
    ns = max(2, round(L / gap)); s = L / ns
    if k.far:
        q = [a + Z * z0 + N * .03, a + U * L + Z * z0 + N * .03, a + U * L + Z * z1 + N * .03, a + Z * z1 + N * .03]
        if U.cross(Z).dot(N) < 0: q = [q[1], q[0], q[3], q[2]]
        k.quad(*q, BEAM, tint); return
    flip = U.cross(Z).dot(N) < 0
    for i in range(ns + 1):
        u = i * s; pole(k, a + U * u + Z * z0 + N * .03, a + U * u + Z * (z1 + R.uniform(.02, top_stakes)) + N * .03 + U * R.uniform(-.03, .03), .032, (.8, .68, .56), 4)
    nr = max(1, round((z1 - z0) / row)); r = (z1 - z0) / nr
    for j in range(nr):
        z = z0 + r * (j + .5); t = tone_(R, [v * (1.08 if j % 2 else .84) for v in tint], .92, 1.08); ov = R.random() * .5
        for i in range(ns):
            if ragged and j == nr - 1 and R.random() < ragged: continue
            oa = .03 + amp * (1 if (i + j) % 2 else -1); ob = .03 - amp * (1 if (i + j) % 2 else -1)
            pa = a + U * (i * s) + N * (oa + .02) + Z * z; pb = a + U * ((i + 1) * s) + N * (ob + .02) + Z * z; h = Z * (r * .43)
            q = [pa - h, pb - h, pb + h, pa + h]; up = [pa + h, pb + h, pb + h - N * .045, pa + h - N * .045]
            if flip: q = [q[1], q[0], q[3], q[2]]; up = [up[1], up[0], up[3], up[2]]
            k.raw(q, BEAM, [(ov, .05), (ov + .14, .05), (ov + .14, .1), (ov, .1)], t)
            k.raw(up, BEAM, [(ov, .11), (ov + .14, .11), (ov + .14, .13), (ov, .13)], tuple(v * .72 for v in t))
            if back: k.raw([q[1], q[0], q[3], q[2]], BEAM, [(ov, .05), (ov + .14, .05), (ov + .14, .1), (ov, .1)], tuple(v * .7 for v in t))

# ------------------------------------------------------------------ the yard
def hull_run(b, p, q, h, th=.25):
    a, c = V((p[0], p[1], 0)), V((q[0], q[1], 0)); d = (c - a).normalized(); n = V((-d.y, d.x, 0)) * th / 2
    b.H.quad(tuple(a + n), tuple(c + n), tuple(c + n + Z * h), tuple(a + n + Z * h)); b.H.quad(tuple(c - n), tuple(a - n), tuple(a - n + Z * h), tuple(c - n + Z * h))

def brush_fence(b, p, q, h=1.0, seed=2, hull=True):
    """an old hedge of woven brushwood, broken at the top, sticks standing out"""
    k = b.k; R = random.Random(seed); a, c = V((p[0], p[1], 0)), V((q[0], q[1], 0)); d = c - a; L = d.length; U = d / L; N = V((U.y, -U.x, 0))
    wattle(k, p, q, .12, h * .62, (N.x, N.y), .5, .12, .06, seed, h * .6, (.9, .8, .68), True, .35)
    if not k.far:
        for i in range(int(L * 14)):
            u = R.uniform(0, L); z = R.uniform(.15, h * .85); e = a + U * u + Z * z + N * R.uniform(-.1, .12)
            v = U * R.uniform(-.85, .85) + Z * R.uniform(-.15, .65) + N * R.uniform(-.2, .2)
            tb(k, e, e + v, .03, ("dbrown", "brown", "dbrown")[i % 3], 3, .008)
    if hull: hull_run(b, p, q, 1.15)

def rail_fence(b, p, q, h=1.05, gap=1.5, seed=3, hull=True, t=(.86, .76, .64)):
    k = b.k; R = random.Random(seed); a, c = V((p[0], p[1], 0)), V((q[0], q[1], 0)); d = c - a; L = d.length; U = d / L; n = max(1, round(L / gap))
    P = [a + U * (L * i / n) for i in range(n + 1)]
    for i, x in enumerate(P): pole(k, x, x + Z * (h + R.uniform(.02, .16)) + V((R.uniform(-.04, .04), R.uniform(-.04, .04), 0)), .085, t, 5)
    for x, y in zip(P, P[1:]):
        for z in (h * .48, h * .9): pole(k, x + Z * (z + R.uniform(-.07, .07)), y + Z * (z + R.uniform(-.07, .07)), .055, t, 4)
    if hull: hull_run(b, p, q, 1.15)

def pale_fence(b, p, q, h=.95, seed=4, hull=True):
    k = b.k; R = random.Random(seed); a, c = V((p[0], p[1], 0)), V((q[0], q[1], 0)); d = c - a; L = d.length; U = d / L; N = V((U.y, -U.x, 0)); n = max(2, round(L / .3))
    for i in range(n + 1):
        x = a + U * (L * i / n); pole(k, x, x + Z * (h * R.uniform(.88, 1.1)) + U * R.uniform(-.05, .05), .05, (.82, .72, .6), 4, PLANK)
    for z in (h * .35, h * .72): pole(k, a + Z * z + N * .06, c + Z * z + N * .06, .04, (.8, .7, .58), 4)
    if hull: hull_run(b, p, q, 1.15)

def woodpile(b, x, y, turn=0, n=6, L=1.1, rows=4, r=.12, seed=5, hull=True):
    """cut logs stacked, their pale ends to the front (-y of the turned frame)"""
    k = b.k; R = random.Random(seed)
    with b.at(x, y, 0, turn):
        for row in range(rows):
            for i in range(n - row):
                u = (i - (n - row - 1) / 2) * r * 2.05 + R.uniform(-.015, .015); z = r + row * r * 1.72; rr = r * R.uniform(.86, 1.08); ya = -L / 2 + R.uniform(-.08, .08)
                if k.far and row: continue
                k.tube((u, ya, z), (u, L / 2, z), rr, rr, 7, BEAM, (.95, .84, .7), cap=False)
                pts = [(u + rr * .96 * math.cos(a * 6.2832 / 7), ya, z + rr * .96 * math.sin(a * 6.2832 / 7)) for a in range(7)]
                k.sw(pts, "tan", (R.uniform(.9, 1.05),) * 3); k.sw([(u + (p[0] - u) * .45, ya - .004, z + (p[2] - z) * .45) for p in pts], "clay", (R.uniform(.85, 1),) * 3)
        if hull: b.H.box(-n * r, -L / 2, 0, n * r, L / 2, max(1.0, rows * r * 1.8))

def tool(k, foot, head, kind="spade"):
    """a spade or a fork leaning on a wall: the iron end down"""
    a, c = V(foot), V(head); d = (c - a).normalized(); s = d.cross(V((0, 1, 0))).normalized()
    if s.length < .1: s = V((1, 0, 0))
    pole(k, a + d * .3, c, .028, (1, .86, .66), 5); pole(k, c - s * .1, c + s * .1, .022, (1, .86, .66), 4)
    if kind == "spade":
        q = [a + s * .13 + d * .34, a - s * .13 + d * .34, a - s * .11, a + s * .11]; k.sw(q, "silver"); k.sw(q[::-1], "grey")
    else:
        pole(k, a + d * .3 - s * .14, a + d * .3 + s * .14, .02, (.55, .55, .6), 4)
        for e in (-.13, 0, .13): pole(k, a + d * .3 + s * e, a + s * e * 1.05, .014, (.55, .55, .6), 4)

def bucket(k, x, y, r=.22, h=.36, z=0.0):
    lathe(k, x, y, z, [(0, 0), (r * .85, 0), (r, h), (r * 1.08, h * 1.02), (r * .86, h * 1.02), (r * .82, h * .75), (0, h * .75)], 10, PLANK, (.95, .84, .7))
    for zz in (h * .18, h * .8): lathe(k, x, y, z + zz, [(r * (.86 + .15 * zz / h) + .008, 0), (r * (.86 + .15 * zz / h) + .008, .04)], 10, IRON, (.6, .6, .65))

def sticks(k, x, y, n=16, r=.55, seed=6):
    if k.far: return
    R = random.Random(seed)
    for i in range(n):
        a = V((x + R.uniform(-r, r), y + R.uniform(-r, r) * .6, .03 + i * .008)); t = R.uniform(-.5, .5); v = V((math.cos(t), math.sin(t), 0)) * R.uniform(.3, .75)
        pole(k, a, a + v, .028, (.82, .7, .58), 3)

def cabbage(k, x, y, s=1.0, seed=1):
    if k.far: return
    R = random.Random(seed)
    lathe(k, x, y, 0, [(.0, .0), (.1 * s, .03), (.14 * s, .13 * s), (.09 * s, .22 * s), (0, .25 * s)], 8, SWATCH, sw="lgreen")
    for i in range(7):
        a = i * .9 + R.uniform(-.2, .2); c, sn = math.cos(a), math.sin(a)
        p = [V((x + c * .07 * s, y + sn * .07 * s, .03)), V((x + c * .24 * s - sn * .13 * s, y + sn * .24 * s + c * .13 * s, .14 * s)), V((x + c * .34 * s, y + sn * .34 * s, .17 * s + R.uniform(-.03, .04))), V((x + c * .24 * s + sn * .13 * s, y + sn * .24 * s - c * .13 * s, .14 * s))]
        col = ("fern", "lgreen", "green")[i % 3]; k.sw(p, col); k.sw(p[::-1], col, (.8, .8, .8))

def bed_earth(b, x0, x1, y0, y1):
    """a bed of dug earth in furrows"""
    k = b.k; n = max(1, round((x1 - x0) / .4)); w = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * w
        k.quad((a, y0, .02), (a + w / 2, y0, .09), (a + w / 2, y1, .09), (a, y1, .02), DARK, (.78, .7, .62)); k.quad((a + w / 2, y0, .09), (a + w, y0, .02), (a + w, y1, .02), (a + w / 2, y1, .09), DARK, (.95, .86, .76))

def trellis(b, x0, x1, y, n=4, h=1.25, seed=8):
    k = b.k; R = random.Random(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1)
        for s in (-1, 1): pole(k, (x + s * .28, y + s * .08, 0), (x - s * .14, y - s * .04, h + R.uniform(-.08, .1)), .025, (1, .85, .66), 4)
        for j in range(9):
            p = (x + R.uniform(-.18, .18), y + R.uniform(-.1, .1), R.uniform(.12, h * .7)); k.leafs(p, (0, -1, .6), .11, 1, (1.0, 1.1, .8))
            if j % 3 == 0 and not k.far: ins_fruit(k, p)
    pole(k, (x0 - .2, y, h * .78), (x1 + .2, y, h * .8), .025, (1, .85, .66), 4)

def ins_fruit(k, p):
    x, y, z = p; r = .045
    for i in range(4):
        a, c = i * 1.5708, (i + 1) * 1.5708; k.sw([(x + r * math.cos(a), y - .08 + r * math.sin(a), z), (x + r * math.cos(c), y - .08 + r * math.sin(c), z), (x, y - .08, z + r)], "orange")

def sprouts(k, x0, x1, y0, y1, step=.42, seed=9):
    if k.far: return
    R = random.Random(seed); x = x0
    while x <= x1:
        y = y0
        while y <= y1:
            for i in range(5):
                a = i * 1.26 + R.uniform(-.3, .3); h = R.uniform(.12, .24); s = .035
                p = [V((x, y, .06)), V((x + math.cos(a) * .09 - math.sin(a) * s, y + math.sin(a) * .09 + math.cos(a) * s, .06 + h * .7)), V((x + math.cos(a) * .15, y + math.sin(a) * .15, .06 + h)), V((x + math.cos(a) * .09 + math.sin(a) * s, y + math.sin(a) * .09 - math.cos(a) * s, .06 + h * .7))]
                col = ("fern", "lgreen")[i % 2]; k.sw(p, col); k.sw(p[::-1], col)
            y += step
        x += step

def grass(k, x, y, s=1.0, n=7, flowers=False, seed=0):
    if k.far: return
    R = random.Random(int(x * 97 + y * 31) + seed)
    for i in range(n):
        a = R.uniform(0, 6.28); b_ = V((x + R.uniform(-.2, .2) * s, y + R.uniform(-.2, .2) * s, 0)); d = V((math.cos(a), math.sin(a), 0)); t = b_ + d * R.uniform(.05, .2) * s + Z * R.uniform(.14, .34) * s; side = V((-d.y, d.x, 0)) * .03 * s
        col = ("fern", "olive", "lgreen")[i % 3]; k.sw([b_ - side, b_ + side, t], col); k.sw([b_ + side, b_ - side, t], col)
        if flowers and i % 3 == 0: k.sw([t + V((-.03, 0, 0)), t + V((0, -.03, .01)), t + V((.03, 0, 0)), t + V((0, .03, .01))], "yellow" if i % 2 else "white")
