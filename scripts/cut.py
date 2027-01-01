"""python cut.py WORK [list | trim | I,J ..] [--jobs 2]      the steep land of WORK/form.py as real rock: a solid cut by families of leaning joints (masses, slabs, blocks), its skin found on a grid with sharp edges kept.  Without a word: all squares, then the needles off.
form.py gives  land(x, y) heights (arrays), DOMAIN (x0, x1, y0, y1): the land to be cut, in squares of 40 m.   May give (all with sensible values if left out):
  (cut.py, ground.py and place.py read the same form.py; WIN, FAR and DOMAIN of all of them: x0, x1, y0, y1)
  SOLIDS bodies of rock (landkit: cliff, row, slab, block)      WATERS [[(x, y, z, half width) ..] ..] brooks      SEA height of the sea      ZMIN rock is cut down to here
  NOROCK [outlines] no rock (the town), ROCKIN [outlines] rock again      WET [(x, y, rx, ry)] rock forced round falls      FANS cones of scree, landkit.cones      fine(x0, y0) -> grid in metres for a square (.55 near the eye, .8, 1.2 far)
  LEV [((size x, y, z), how far the masses stand out, their tilt) ..] the joints from great to small      JOINTS (distance, stand out, depth, bevel) slanting cracks through the masses, or None      TONES tone from piece to piece, a level each
  TURF (limit of slope that carries grass below / above 95 m; higher = less grass)      NOTURF [(x, y, r)]      SNOW dict(from_z, amount, spots) or None      SCREE False: none      AO (shade in clefts, light on open faces)
writes WORK/out/rock/r_<i>_<j>.npz: P triangles, S tone a corner, K kind of a triangle (0 rock, 1 turf, 2 snow, 3 scree); ground.py WORK rock makes them GLB.  A square of .55 m takes 10 to 40 s."""
import sys, os, math, numpy as np; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, HERE + "/lib") if p not in sys.path]; import landkit, contract; from landkit import *
CH = 40; form = None; O_ = lambda n, d: getattr(form, n, d)
def setup(work):
    """reads WORK/form.py; everything is written to WORK/out"""
    global form, land, WORK, G, OUT, X0, X1, Y0, Y1, LEV, SNOW, TURF, FANS, SOL, BAND, WATERS, SEA
    WORK = os.path.abspath(work); os.environ["KIT_SET"] = WORK; f = [WORK, WORK + "/spec15"]; f = [d for d in f if os.path.exists(d + "/form.py")]
    if not f: sys.exit(print("no form.py in " + WORK) or 2)
    F = read_form(f[0]); form = F; hasattr(F, "land") or contract.wrong("form.py: land(x, y) -> heights is missing"); land = F.land; X, Y = np.meshgrid(np.arange(3.0), np.arange(3.0))
    try: k = np.shape(land(X, Y))
    except Exception as e: contract.wrong("form.py: land(x, y) breaks on arrays: %s: %s" % (type(e).__name__, e))
    if k != (3, 3): contract.wrong("form.py: land(x, y) must give an array as large as x (np.zeros_like(x) + ..), it gave %s" % (k,))
    if not hasattr(F, "DOMAIN"): contract.wrong("form.py: DOMAIN = (x0, x1, y0, y1), the land that may be cut, is missing")
    box("DOMAIN", F.DOMAIN); G = WORK + "/out/"; OUT = G + "rock"; os.makedirs(G, exist_ok=True); X0, X1, Y0, Y1 = F.DOMAIN; SEA = O_("SEA", None); WATERS = [[tuple(b) for b in w] for w in O_("WATERS", [])]
    LEV = O_("LEV", [((21, 15, 44), .34, .30), ((5.5, 5, 15), .16, .20)]); SNOW = O_("SNOW", None); TURF = O_("TURF", (.45, .60)); FANS = O_("FANS", []); SOL = list(O_("SOLIDS", [])); BAND = O_("BAND", 9.0); return form
def read_form(folder):
    """form.py of a work folder as a module; what is wrong in it is told in one line"""
    import importlib; folder in sys.path or sys.path.insert(0, folder)
    try: return importlib.import_module("form")
    except Exception as e:
        import traceback; t = [q for q in traceback.extract_tb(e.__traceback__) if os.path.dirname(os.path.abspath(q.filename)) == os.path.abspath(folder)]; n = t[-1].lineno if t else getattr(e, "lineno", None); contract.wrong("%s%s: %s: %s" % (os.path.basename(t[-1].filename) if t else "form.py", " line %s" % n if n else "", type(e).__name__, e))
def box(name, q):
    """four numbers x0, x1, y0, y1 in the right order, or one clear line and the end"""
    try: x0, x1, y0, y1 = [float(v) for v in q]
    except (TypeError, ValueError): contract.wrong("form.py: %s must be four numbers (x0, x1, y0, y1), it is %r" % (name, q))
    if not (x0 < x1 and y0 < y1): contract.wrong("form.py: %s = (x0, x1, y0, y1) with x0 < x1 and y0 < y1; yours reads as x %g to %g, y %g to %g" % (name, x0, x1, y0, y1))
    return x0, x1, y0, y1
def h3(i, s): v = np.sin(i[..., 0] * 127.1 + i[..., 1] * 311.7 + i[..., 2] * 74.7 + s * 53.3) * 43758.5453; return v - np.floor(v)
def cells(p, size, s):
    """nearest cell of a lattice shaken and leaning: its own random numbers, the place in it, distance to the border"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; lx, ly = .34 + .22 * vn(x, y, 90, 70 + s), -.18 + .2 * vn(x, y, 80, 75 + s); w = size[0] * .12
    q = np.stack([(x + lx * z + w * vn(x, z + y, size[0] * 1.3, 80 + s)) / size[0], (y + ly * z) / size[1], (z + .16 * x + w * vn(y + x, z, size[0], 85 + s)) / size[2]], 1); b = np.floor(q).astype(int); d1 = np.full(len(p), 9.0); d2 = d1.copy(); best = np.zeros((len(p), 3)); loc = best.copy()
    for a in range(-1, 2):
        for c in range(-1, 2):
            for e in range(-1, 2):
                i = b + (a, c, e); st = i + .5 + .82 * (np.stack([h3(i, s), h3(i, s + 1), h3(i, s + 2)], 1) - .5); v = q - st; d = np.abs(v).max(1) * .45 + np.sqrt((v * v).sum(1)) * .55; m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1); best[m] = i[m]; loc[m] = v[m]
    return best, loc, d2 - d1
class Field:
    def __init__(s, x0, x1, y0, y1):          # the smooth form on a grid of 1 m, with its slope and where it is rock
        s.x0, s.y0 = x0 - 6, y0 - 6; X, Y = np.meshgrid(np.arange(s.x0, x1 + 7.0), np.arange(s.y0, y1 + 7.0)); s.H = land(X, Y); s.B = np.full(X.shape, 99.0)
        for w in WATERS: s.B = np.minimum(s.B, np.maximum(seg(X, Y, [b[:3] for b in w])[0] - 3.0, 0))
        gy, gx = np.gradient(s.H); g = np.hypot(gx, gy); k = np.ones(5) / 5
        for ax in (0, 1): g = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 2, "edge"), k, "valid"), ax, g)
        s.G = g; s.R = ss(.62, .98, g + .22 * vn(X, Y, 9, 91) + .12 * vn(X, Y, 3.5, 92))
        if FANS: s.R = s.R * (1 - .92 * ss(-1.0, .6, cones(X, Y, FANS) - s.H + .6 * vn(X, Y, 4, 99)))
        for a_, b_, rx, ry in O_("WET", []): s.R = np.clip(s.R + np.exp(-(((X - a_) / rx) ** 2 + ((Y - b_) / ry) ** 2) ** 2) * ss(.12, .35, g + .2 * vn(X, Y, 5, 97)), 0, 1)
        no = np.zeros(X.shape, bool)
        for p in O_("NOROCK", []): no |= inside(X, Y, p)
        for p in O_("ROCKIN", []): no &= ~inside(X, Y, p)
        s.R = np.where(no, 0, s.R); s.FREE = np.where(no, 0.0, 1.0)
    def at(s, A, x, y):
        u, v = np.clip(x - s.x0, 0, A.shape[1] - 1.001), np.clip(y - s.y0, 0, A.shape[0] - 1.001); j, i = u.astype(int), v.astype(int); a, b = u - j, v - i; return (A[i, j] * (1 - a) + A[i, j + 1] * a) * (1 - b) + (A[i + 1, j] * (1 - a) + A[i + 1, j + 1] * a) * b
    def smooth(s, p):
        g = s.at(s.G, p[:, 0], p[:, 1]); d = (s.at(s.H, p[:, 0], p[:, 1]) - p[:, 2]) / np.sqrt(1 + g * g); r = s.at(s.R, p[:, 0], p[:, 1])
        if not SOL: return d, r
        q = solid(p, SOL); return np.maximum(d, q), np.maximum(r * (1 - ss(-6, -2.5, q) * (d < q)), ss(-2.2, -.4, q) * s.at(s.FREE, p[:, 0], p[:, 1]))
    def F(s, p, full=False):
        f, R = s.smooth(p); sm = f.copy(); big = ss(4, 26, s.at(s.H, p[:, 0], p[:, 1])); big = np.maximum(big, .35); tone = np.zeros(len(p)); crack = np.ones(len(p)); q = p
        for k, (size, off, tilt) in enumerate(LEV):
            c, l, b = cells(q, size, 7 * k + 3); o = (h3(c, 41 + k) * 2 - 1) * off; t = np.stack([h3(c, 44 + k), h3(c, 47 + k), h3(c, 50 + k)], 1) * 2 - 1; a = R * (big if k == 0 else np.minimum(1, big * 1.6)) * (ss(-1, 9, s.at(s.B, p[:, 0], p[:, 1])) if k < 2 else 1); f = f + a * (o + tilt * (t * l).sum(1))
            if k == 0 and O_("JOINTS", (11, .55, .62, .30)):          # few great slanting joints that split a buttress into 4 to 8 blocks: (distance, how far the blocks stand out, depth of the joint) metres
                sp_, st_, gr_, bv_ = (tuple(O_("JOINTS", (11, .55, .62, .30))) + (0.0,))[:4]; u = (p[:, 2] + (h3(c, 90) - .5) * 1.5 * p[:, 0] + (h3(c, 92) - .5) * 1.1 * p[:, 1] + .7 * vn(p[:, 0] + p[:, 1], p[:, 2], 6, 93)) / (sp_ * (.7 + .6 * h3(c, 94))) + 7 * h3(c, 91); n = np.floor(u); fr = u - n; bl = np.stack([c[:, 0] + 17 * n, c[:, 1] - 5 * n, c[:, 2] + n], 1); e_ = np.minimum(fr, 1 - fr) * sp_; f = f + a * ((h3(bl, 95) * 2 - 1) * st_ + (h3(bl, 96) - .5) * .16 * (fr - .5) * sp_ - gr_ * np.exp(-(e_ / .30) ** 2) + bv_ * (1 - 2 * ss(.66, 1.0, fr)))          # bv_: the block's upper edge falls back as a light bevel, the next block above juts out over it: a dark step
                if full: tone += (h3(bl, 97) - .5) * .10
            if full: tone += (h3(c, 60 + k) - .5) * (tuple(O_("TONES", (.10, .07, .05))) + (.05,) * 4)[k]; crack = np.minimum(crack, .0 + b / (.030, .055, .08, .1, .1)[k])
        f = np.minimum(f, sm + 2.0 + 1.0 * big) - 2.6 * (1 - R); return (f, tone, np.clip(crack, 0, 1), R) if full else f
def parts(fn, p, n=60000): r = [fn(p[i:i + n]) for i in range(0, len(p), n)]; return np.concatenate(r) if not isinstance(r[0], tuple) else tuple(np.concatenate(v) for v in zip(*r))
def chunk(i, j, ST=None):
    fo = OUT + "/r_%d_%d.npz" % (i, j); os.path.exists(fo) and os.remove(fo)          # a square without rock now must not keep the skin of an older form
    x0, y0 = X0 + i * CH, Y0 + j * CH; fd = Field(x0, x0 + CH, y0, y0 + CH); lo = fd.H[6:-6, 6:-6]; 
    near_ = [q for q in SOL if min(q[0], q[3]) - reach(q) < x0 + CH and max(q[0], q[3]) + reach(q) > x0 and min(q[1], q[4]) - reach(q) < y0 + CH and max(q[1], q[4]) + reach(q) > y0]
    if fd.R[5:-5, 5:-5].max() < .3 and not near_: return None
    fi = O_("fine", lambda x, y: .7); own = ST is None; ST = ST or fi(x0, y0); n = int(round(CH / ST)); ST = CH / n; ov = lambda dx, dy: 1 if own and abs(fi(x0 + dx, y0 + dy) - fi(x0, y0)) > .01 and fi(x0 + dx, y0 + dy) < fi(x0, y0) else 0          # beside a finer square the coarser one runs one cell on under it: no crack to see through
    ax = x0 + ST * np.arange(-1 - ov(-CH, 0), n + 2 + ov(CH, 0)); ay = y0 + ST * np.arange(-1 - ov(0, -CH), n + 2 + ov(0, CH)); zlo, zhi = max(O_("ZMIN", (SEA - 5.0 if SEA is not None else -1e9)), lo.min() - 5), max([lo.max() + 6] + [q[5] + q[7] + 4 for q in near_]); az = np.floor(zlo / ST) * ST + ST * np.arange(int((zhi - zlo) / ST) + 3)
    X, Y = np.meshgrid(ax, ay, indexing="ij"); h = fd.at(fd.H, X.ravel(), Y.ravel()).reshape(X.shape); g = fd.at(fd.G, X.ravel(), Y.ravel()).reshape(X.shape); r = fd.at(fd.R, X.ravel(), Y.ravel()).reshape(X.shape)
    f = (h[..., None] - az) / np.sqrt(1 + g * g)[..., None]
    if near_: ZZ = np.stack(np.broadcast_arrays(X[..., None], Y[..., None], az), -1).reshape(-1, 3); sd = np.concatenate([solid(ZZ[k:k + 400000], near_) for k in range(0, len(ZZ), 400000)]).reshape(f.shape); del ZZ; r = np.maximum(r[..., None], ss(-2.2, -.4, sd)); f = np.maximum(f, sd)
    else: r = np.broadcast_to(r[..., None], f.shape)
    band = np.abs(f) < BAND; band &= (r > .02); f = (f - 2.6 * (1 - r)).astype(np.float32); I = np.argwhere(band); p = np.stack([ax[I[:, 0]], ay[I[:, 1]], az[I[:, 2]]], 1); f[band] = parts(fd.F, p) if len(p) else 0
    pts, nor, cel = [], [], []; edges = []; dims = np.array(f.shape); O = np.array([ax[0], ay[0], az[0]])
    for a in range(3):
        s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[a] = slice(0, -1); s1[a] = slice(1, None); A, B = f[tuple(s0)], f[tuple(s1)]; e = np.argwhere((A > 0) != (B > 0)); fa, fb_ = A[tuple(e.T)], B[tuple(e.T)]; t = np.clip(fa / (fa - fb_), .02, .98); q = e.astype(float); q[:, a] += t; edges.append((e, fa > 0)); pts.append(O + q * ST)
    allp = np.concatenate(pts)
    if not len(allp): return 0
    allp = allp; ep = .06; G = np.stack([parts(fd.F, allp + np.eye(3)[k] * ep) - parts(fd.F, allp - np.eye(3)[k] * ep) for k in range(3)], 1); G /= np.linalg.norm(G, axis=1, keepdims=True) + 1e-9
    key = lambda c: (c[:, 0] * dims[1] + c[:, 1]) * dims[2] + c[:, 2]; K, PP, NN = [], [], []; o = 0
    for a in range(3):
        e = edges[a][0]; b, c = [k for k in range(3) if k != a]; P_, N_ = allp[o:o + len(e)], G[o:o + len(e)]; o += len(e)
        for db in (0, -1):
            for dc in (0, -1): q = e.copy(); q[:, b] += db; q[:, c] += dc; K.append(key(q) * ((q >= 0).all(1)) - (~(q >= 0).all(1)).astype(int)); PP.append(P_); NN.append(N_)
    K, PP, NN = np.concatenate(K), np.concatenate(PP), np.concatenate(NN); ok = K >= 0; K, PP, NN = K[ok], PP[ok], NN[ok]; uk, inv = np.unique(K, return_inverse=True); m = len(uk); cnt = np.bincount(inv, minlength=m)[:, None]; mean = np.stack([np.bincount(inv, PP[:, k], m) for k in range(3)], 1) / cnt
    d = ((PP - mean[inv]) * NN).sum(1); At = np.zeros((m, 3, 3)); b_ = np.zeros((m, 3))
    for r_ in range(3):
        b_[:, r_] = np.bincount(inv, NN[:, r_] * d, m)
        for c_ in range(3): At[:, r_, c_] = np.bincount(inv, NN[:, r_] * NN[:, c_], m)
    At += np.eye(3) * .12; V = mean + np.linalg.solve(At, b_[..., None])[..., 0]; ci = np.stack([uk // (dims[1] * dims[2]), uk // dims[2] % dims[1], uk % dims[2]], 1); V = np.clip(V, O + (ci - .15) * ST, O + (ci + 1.15) * ST)
    tri = []
    for a in range(3):
        e, up = edges[a]; b, c = [(1, 2), (2, 0), (0, 1)][a]; k_ = (e[:, b] > 0) & (e[:, c] > 0) & (e[:, b] < dims[b] - 1) & (e[:, c] < dims[c] - 1) & (e[:, 0] >= 1) & (e[:, 0] < dims[0] - (2 if a else 1)) & (e[:, 1] >= 1) & (e[:, 1] < dims[1] - (2 if a != 1 else 1)); e, up = e[k_], up[k_]; q = []
        for db, dc in ((-1, -1), (0, -1), (0, 0), (-1, 0)): w = e.copy(); w[:, b] += db; w[:, c] += dc; q.append(np.searchsorted(uk, key(w)))
        q = np.stack(q, 1); q = np.where(up[:, None], q, q[:, ::-1]); tri += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    T = np.concatenate(tri); P = V[T]; c = P.mean(1); n_ = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); L = np.linalg.norm(n_, axis=1); ok = L > 1e-6; T, P, c, n_ = T[ok], P[ok], c[ok], n_[ok] / L[ok][:, None]
    rr = parts(lambda q: fd.smooth(q)[1], c); ok = (rr > .10) & (c[:, 2] > O_("ZMIN", (SEA - 5.0 if SEA is not None else -1e9)) + 3); T, P, c, n_, rr = T[ok], P[ok], c[ok], n_[ok], rr[ok]
    lab = np.arange(len(V)); 
    for _ in range(400):          # loose crumbs in the air are left out
        m_ = lab[T].min(1); new = lab.copy(); [np.minimum.at(new, T[:, k], m_) for k in range(3)]; new = new[new]
        if (new == lab).all(): break
        lab = new
    root = lab[T[:, 0]]; n_in = np.bincount(root, minlength=len(V)); ok = n_in[root] > 260; T, P, c, n_, rr = T[ok], P[ok], c[ok], n_[ok], rr[ok]
    if not len(T): return 0
    ft, tone, crack, _ = parts(lambda q: fd.F(q, True), V); base_ = parts(lambda q: fd.smooth(q)[0], V)          # deep = how far the point lies in a hollow of the smooth form
    deep = np.clip(base_ / 3.2, -1, 1); shade = (1 + tone) * (.72 + .28 * crack) * (1 - .26 * np.maximum(deep, 0) + .10 * np.maximum(-deep, 0))
    # the shade that lies in clefts and under overhangs, from the rock itself: how free is the air 1.2, 3.5 and 8 m out from the stone?  Clefts go nearly black, tops to the light are lighter
    na = np.zeros((len(V), 3)); w_ = n_ * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)[:, None]; [np.add.at(na, T[:, k], w_) for k in range(3)]; na /= np.linalg.norm(na, axis=1, keepdims=True) + 1e-9
    free = sum(w * np.clip(-parts(lambda q: fd.smooth(q)[0], V + na * d - np.array([0, 0, .0])) / d, 0, 1) for d, w in ((1.2, .30), (3.5, .36), (8.0, .34))); AO_ = O_("AO", (.34, 1.04)); shade = shade * (AO_[0] + (AO_[1] - AO_[0]) * ss(.12, .86, free)) * (1 + .15 * np.clip(na[:, 2], 0, 1) - .10 * np.clip(-na[:, 2], 0, 1))
    x, y, z = c.T; patch = vn(x, y, 14, 93) * .6 + vn(x, y, 4, 94) * .4; kind = np.zeros(len(c), np.uint8); lim = np.where(z < 95, *TURF) + .12 * patch; lim = lim + sum(.25 * (np.hypot(x - q[0], y - q[1]) < q[2]) for q in O_("NOTURF", [])); kind[(n_[:, 2] > lim)] = 1; kind[(n_[:, 2] > .60) & (kind == 0) & (patch > .35) & bool(O_("SCREE", True))] = 3
    if SNOW: deepc = parts(lambda q: fd.smooth(q)[0], c); fz = SNOW["from_z"]; sn = vn(x, y, 17, 95) * .80 + vn(x, y, 5, 96) * .14 + np.clip(deepc / 3.0, -.4, .5) + np.clip((z - fz - 50) / 170, -.2, .3) + SNOW.get("amount", 0) + sum(1.1 * np.exp(-(((x - a_ - .5 * (z - h_)) / 4.2) ** 2 + ((z - h_) / 7.5) ** 2) ** 1.5) for a_, h_ in SNOW.get("spots", [])); kind[(n_[:, 2] > .52) & (sn > .50) & (z > fz)] = 2
    os.makedirs(OUT, exist_ok=True); np.savez_compressed(OUT + "/r_%d_%d.npz" % (i, j), P=P.astype(np.float32), S=shade[T].astype(np.float32), K=kind); return len(P)
def squares():
    """the squares of DOMAIN with steep land or bodies in them"""
    X, Y = np.meshgrid(np.arange(X0, X1, 2.0), np.arange(Y0, Y1, 2.0)); g = np.hypot(*np.gradient(land(X, Y), 2.0)); return [(i, j) for i in range(math.ceil((X1 - X0) / CH)) for j in range(math.ceil((Y1 - Y0) / CH)) if (g[j * CH // 2:(j + 1) * CH // 2, i * CH // 2:(i + 1) * CH // 2] > .8).mean() > .004 or any(X0 + i * CH - reach(q) < q[3] < X0 + i * CH + CH + reach(q) and Y0 + j * CH - reach(q) < q[4] < Y0 + j * CH + CH + reach(q) for q in SOL)]
def trim():
    """after the cutting: no needle of rock stands higher than .6 m over the highest land or body near it; clefts in the heads of a cliff are grown over; grass lies on the plateau, on slopes and on LEDGE, not on every small step of a face"""
    import glob; n = 0; r8 = [(8 * math.cos(a), 8 * math.sin(a)) for a in np.arange(8) * math.pi / 4]; led = list(O_("LEDGE", landkit.LEDGE)); hd = np.array([(q[3], q[4], q[5], reach(q)) for q in SOL]) if SOL else np.zeros((0, 4))
    for f in glob.glob(OUT + "/r_*.npz"):
        z = dict(np.load(f)); P = z["P"].reshape(-1, 3).astype(float); x, y = P[:, 0], P[:, 1]; near = np.max([land(x + a, y + b) for a in (-3, 0, 3) for b in (-3, 0, 3)], 0); top = np.max([land(x + a, y + b) for a, b in r8] + [near], 0)
        for a, b, h, R in hd[(np.abs(hd[:, 0] - x.mean()) < CH + hd[:, 3]) & (np.abs(hd[:, 1] - y.mean()) < CH + hd[:, 3])] if len(hd) else (): m = np.hypot(x - a, y - b) < R; near = np.where(m, np.maximum(near, h), near)
        m = np.maximum(near, top - .1) + .6; k = P[:, 2] > m; n += int(k.sum()); P[k, 2] = m[k]; z["P"] = T = P.reshape(-1, 3, 3).astype(np.float32); g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; c = T.mean(1); hi = top.reshape(-1, 3).max(1); K = z["K0"] if "K0" in z else z["K"].copy(); z["K0"] = K.copy()
        face = (land(c[:, 0], c[:, 1]) < hi - 5) & (c[:, 2] < hi - 2.4); ok = np.any([(np.hypot(c[:, 0] - q[0], c[:, 1] - q[1]) < q[3]) & (np.abs(c[:, 2] - q[2]) < 2.6) for q in led], 0) if led else np.zeros(len(c), bool); K = np.where((K == 1) & (face & ~ok | (g[:, 2] < .34)), 0, K); up = (hi - c[:, 2] < 2.2) & (g[:, 2] > .22) & (hi - land(c[:, 0], c[:, 1]) < 40) & (K == 0) & (land(c[:, 0], c[:, 1]) > hi - 5) & bool(O_("GROWN", True)); z["K"] = np.where(up, 1, K).astype(np.uint8); S = z["S"]; S[up] = np.maximum(S[up], .72); z["S"] = S; np.savez_compressed(f, **z)
    print("needles off:", n)
def _one(a):
    """one square in a process of its own -> i, j, triangles, seconds, what went wrong"""
    setup(a[0]); import time; t = time.time(); n = 0; e = ""
    try: n = chunk(a[1], a[2])
    except Exception as x: import traceback; e = "%s: %s (%s line %d)" % (type(x).__name__, x, *(lambda q: (os.path.basename(q.filename), q.lineno))(traceback.extract_tb(x.__traceback__)[-1]))
    return a[1], a[2], n or 0, time.time() - t, e
if __name__ == "__main__":
    import glob, time; from concurrent.futures import ProcessPoolExecutor
    a = sys.argv[1:]; jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 2; a = [v for i, v in enumerate(a) if v != "--jobs" and (not i or a[i - 1] != "--jobs")]
    if not a: sys.exit(print(__doc__) or 2)
    contract.tried(setup, a[0]); w = a[1:]; t0 = time.time()
    if w == ["list"]: print(*["%d,%d" % q for q in contract.tried(squares)])
    elif w == ["trim"]: trim()
    else:
        import re; bad = [v for v in w if not re.fullmatch(r"\d+,\d+", v)]; bad and contract.wrong("not a square: %s   (a square is I,J, all of them: python cut.py WORK list)" % " ".join(bad)); todo = [tuple(map(int, v.split(","))) for v in w] or contract.tried(squares); w or [os.remove(f) for f in glob.glob(OUT + "/r_*.npz")]; todo = [(WORK, i, j) for i, j in todo]; n = 0
        if jobs < 2 or len(todo) < 2: R = map(_one, todo)
        else: ex = ProcessPoolExecutor(min(jobs, len(todo))); R = ex.map(_one, todo)
        lost = []
        for i, j, m, t, e in R: n += m; e and lost.append((i, j)); print("  square %d,%d  %s  %.0f s" % (i, j, "FAILED " + e if e else "%d triangles" % m, t), flush=True)
        trim(); print("rock: %d squares, %d triangles, %.0f s   (now: python ground.py WORK rock)" % (len(todo), n, time.time() - t0)); lost and sys.exit(print("NOT CUT: %d squares" % len(lost)) or 1)
