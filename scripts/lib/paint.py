"""The painters of the 25 cells of the picture of materials: courses, rubble, bricks, plaster, plates (slate), pans (tiles), wood, straw, leaves, iron, glass, swatch.  408 px a cell, every cell tiles both ways; pixel by pixel: clean steps of colour, a light upper left edge, a dark lower right one."""
import cfg
import numpy as np, sys, os
from PIL import Image
N = 408; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
yy, xx = np.mgrid[0:N, 0:N]
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def noise(n, seed, m=None):
    m = m or n; g = np.random.default_rng(seed).random((m, n))
    def ax(k): t = np.arange(N) * k / N; i = t.astype(int); f = t - i; return i, f * f * (3 - 2 * f)
    i, fx = ax(n); j, fy = ax(m); fx = fx[None, :]; fy = fy[:, None]
    a, b, c, d = g[np.ix_(j % m, i % n)], g[np.ix_(j % m, (i + 1) % n)], g[np.ix_((j + 1) % m, i % n)], g[np.ix_((j + 1) % m, (i + 1) % n)]
    return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy
def fbm(seed, b=6): return (noise(b, seed) + 0.55 * noise(b * 2, seed + 1) + 0.3 * noise(b * 5, seed + 2)) / 1.85
def st(v, k=6): return np.floor(np.clip(v, 0, 0.999) * k) / (k - 1)
def ramp(col, l):
    """a tone of light l (1 = as given): dark goes to the cool side, light to the warm"""
    l = np.asarray(l)[..., None]; c = np.asarray(col, float)
    w = np.array([1.05, 1.0, 0.9]); d = np.array([0.93, 0.98, 1.08])
    return c * l * np.where(l > 1, 1 + (w - 1) * np.clip(l - 1, 0, 1) * 1.6, 1 + (d - 1) * np.clip(1 - l, 0, 1) * 1.2)
def flat(col, seed, amp=0.14, b=6, k=7): return ramp(rgb(col), 1 + amp * (st(fbm(seed, b), k) - 0.52))
def lay(idx, u, v, pal, joint, jw, seed, tone=0.16, hi=0.2, lo=0.26, d=None, chips=0.5, rnd=0.16):
    """stones by number: u v 0..1 over each stone, d = distance to its edge in px"""
    r = np.random.default_rng(seed); n = idx.max() + 1; pal = np.array([rgb(c) for c in pal])
    base = pal[r.integers(len(pal), size=n)] * (1 + rnd * (r.random(n) - 0.5))[:, None]
    ph = r.random((n, 2)); sl = r.random(n) * 0.5 + 0.75
    body = 1 + tone * (0.55 - (0.42 * u + 0.58 * v)) * 2 * sl[idx]                              # lighter above left
    f = fbm(seed + 5, 9); body += 0.13 * (st(f, 6) - 0.5)
    rim = np.clip(1 - (d - jw) / 5.0, 0, 1); up = ((u < 0.5) & (u < v * 1.2)) | (v < 0.3)
    l = body + np.where((d < jw + 4) & (v < 0.5) & (d >= jw), hi, 0) - np.where((d < jw + 5) & (v > 0.62), lo, 0) + np.where((d < jw + 3) & (u < 0.3), hi * 0.5, 0) - np.where((d < jw + 4) & (u > 0.8), lo * 0.6, 0)
    l = np.round(l * 14) / 14
    out = ramp(np.ones(3), l) * base[idx]
    if chips:      # small drawn marks: a chip, a crack
        for _ in range(int(60 * chips)):
            x, y = r.integers(N, size=2); a = r.random() * 6.28; L = int(r.integers(6, 22))
            for i in range(L):
                a += (r.random() - 0.5) * 0.9; x = (x + np.cos(a)) % N; y = (y + np.sin(a)) % N; X, Y = int(x), int(y)
                out[Y, X] *= 0.66; out[(Y + 1) % N, X] *= 1.1
    J = ramp(rgb(joint), 1 + 0.2 * (st(noise(34, seed + 8), 4) - 0.5)); m = d < jw; out[m] = J[m]
    return out
def rubble(pal, joint, cols, rows, seed, jw=3.2, jit=0.33, p=3.2, rough=5, **kw):
    """field stones: cells round scattered middles, squarish"""
    r = np.random.default_rng(seed); cw, ch = N / cols, N / rows; C = []; k = 0
    for j in range(rows):
        for i in range(cols): C.append(((i + 0.5 + 0.5 * (j % 2) + (r.random() - 0.5) * jit * 2) * cw % N, (j + 0.5 + (r.random() - 0.5) * jit * 1.5) * ch % N, cw * (0.86 + 0.34 * r.random()), ch * (0.86 + 0.34 * r.random())))
    X = xx + (noise(24, seed + 1) - 0.5) * rough; Y = yy + (noise(24, seed + 2) - 0.5) * rough
    best = np.full((N, N), 1e9); sec = best.copy(); idx = np.zeros((N, N), int); U = np.zeros((N, N)); W = U.copy()
    for n, (cx, cy, sx, sy) in enumerate(C):
        dx = ((X - cx + N / 2) % N - N / 2) / sx; dy = ((Y - cy + N / 2) % N - N / 2) / sy
        d = (np.abs(dx) ** p + np.abs(dy) ** p) ** (1 / p); m = d < best
        sec = np.where(m, best, np.minimum(sec, d)); idx[m] = n; U[m] = dx[m]; W[m] = dy[m]; best = np.where(m, d, best)
    dist = (sec - best) * min(cw, ch) * 0.62
    return lay(idx, np.clip(U + 0.5, 0, 1), np.clip(W + 0.5, 0, 1), pal, joint, jw, seed, d=dist, **kw)
def courses(pal, joint, hs, wmin, wmax, seed, jw=2.6, rough=2.5, **kw):
    r = np.random.default_rng(seed); s = N / sum(hs); hs = [h * s for h in hs]
    X = (xx + (noise(30, seed + 1) - 0.5) * rough) % N; Y = (yy + (noise(30, seed + 2) - 0.5) * rough) % N
    idx = np.zeros((N, N), int); U = np.zeros((N, N)); W = U.copy(); D = U.copy(); y = 0; n = 0
    for h in hs:
        x0 = r.random() * N; x = 0
        while x < N - 0.5:
            w = r.uniform(wmin, wmax)
            if N - x - w < wmin: w = N - x
            dx = (X - x0 - x) % N; dy = Y - y; m = (dx < w) & (dy >= 0) & (dy < h)
            idx[m] = n; U[m] = (dx / w)[m]; W[m] = (dy / h)[m]; D[m] = np.minimum(np.minimum(dx, w - dx), np.minimum(dy, h - dy))[m]; x += w; n += 1
        y += h
    c = (np.minimum(U, 1 - U) * 30 + np.minimum(W, 1 - W) * 20); D = np.where(c < 5, np.minimum(D, c * 0.7), D)
    return lay(idx, U, W, pal, joint, jw, seed, d=D * 1.0 + 0.0, **kw)
def bricks(pal, joint, rows, per, seed, jw=2.2, **kw):
    r = np.random.default_rng(seed); h = N / rows; w = N / per; j = (yy / h).astype(int) % rows; X = (xx + (j % 2) * w / 2) % N; i = (X / w).astype(int) % per
    U = X / w - (X / w).astype(int); W = yy / h - (yy / h).astype(int); D = np.minimum(np.minimum(U, 1 - U) * w, np.minimum(W, 1 - W) * h)
    return lay(j * per + i, U, W, pal, joint, jw, seed, d=D, **kw)
def plates(pal, rows, per, seed, joint="26262b", tone=0.2, jw=1.6, moss=0, mosscol=("5f6b34", "76803c", "495428"), wear=1.0):
    """a store of roof slates or shingles, rows x per: roof.py takes one for each slate"""
    r = np.random.default_rng(seed); h, w = N / rows, N / per; j = (yy / h).astype(int) % rows; i = (xx / w).astype(int) % per
    U = xx / w - i; W = yy / h - j; idx = j * per + i; n = rows * per; pal_ = np.array([rgb(c) for c in pal]); b = pal_[r.integers(len(pal_), size=n)] * (1 + 0.2 * (r.random(n) - 0.5))[:, None]
    l = 1 + tone * (0.15 - 0.3 * U) + 0.10 * (st(fbm(seed + 3, 10), 6) - 0.5) * wear - 0.22 * (W < 0.16) + 0.10 * (W > 0.7)
    l += np.where(W > 0.9, 0.22, 0) + np.where(U < 0.07, 0.16, 0) - np.where(U > 0.93, 0.22, 0)
    g = noise(60, seed + 9, 12); l += 0.07 * (g > 0.72) - 0.08 * (g < 0.2)
    out = ramp(np.ones(3), np.round(l * 14) / 14) * b[idx]; m = (np.minimum(U, 1 - U) * w < jw); out[m] = rgb(joint)
    if moss: q = (fbm(seed + 30, 7) > 1 - moss); mc = np.array([rgb(c) for c in mosscol])[(st(fbm(seed + 32, 26), 3) * 2).astype(int)]; out[q] = mc[q]
    return out
def pans(pal, rows, per, seed, moss=0.0):
    """round tiles lying in the hollows and on the backs: the round comes from the form, here is tone, edge and stain"""
    return plates(pal, rows, per, seed, joint="4a2a20", tone=0.1, jw=0.8, moss=moss)
def wood(pal, seed, boards=0, grain=1.0, joint=0.36):
    r = np.random.default_rng(seed); nb = boards or 1; bw = N / nb; b = (yy / bw).astype(int) % nb; out = np.zeros((N, N, 3)); pal = [rgb(c) for c in pal]
    warp = 16 * fbm(seed, 3) + 5 * noise(12, seed + 1, 5)
    sh = r.random(nb) * N; cols = np.array([pal[int(r.integers(len(pal)))] * (1 + 0.16 * (r.random() - 0.5)) for _ in range(nb)])
    Y = yy + warp + sh[b]; g = noise(3, seed + 3, 68); g = np.take_along_axis(g, (Y.astype(int) % N), 0)
    g2 = noise(7, seed + 4, 34); g2 = np.take_along_axis(g2, (Y.astype(int) % N), 0)
    l = 1 + grain * (0.20 * (st(g2, 5) - 0.5) - 0.24 * (g < 0.2) - 0.1 * (g < 0.32) + 0.14 * (g > 0.82))
    for _ in range(5 + nb):      # knots
        x, y = r.integers(N, size=2); d = ((xx - x + N / 2) % N - N / 2) ** 2 / 130 + ((yy - y + N / 2) % N - N / 2) ** 2 / 18; l = np.where(d < 1, 0.62, np.where(d < 2.2, l * 0.88, l))
    if boards:
        f = (yy % bw); l = np.where(f < 2.2, joint, np.where(f < 4.4, l * 1.2, np.where(f > bw - 3, l * 0.78, l)))
    return ramp(np.ones(3), np.round(l * 16) / 16) * cols[b]
def plaster(col, seed, cracks=3, stain=0.12, spots=0, under=None, base=0.0):
    r = np.random.default_rng(seed); l = 1 + 0.10 * (st(fbm(seed, 4), 7) - 0.5) + 0.05 * (st(noise(40, seed + 3), 4) - 0.5); s = fbm(seed + 7, 3)
    l -= stain * st(np.clip((s - 0.52) * 3.2, 0, 1), 5); out = ramp(rgb(col), l)
    if under is not None:      # plaster fallen off: what is behind shows
        q = fbm(seed + 40, 4) * 0.96 + 0.035 * noise(34, seed + 41); hole = q > 1 - spots; ed = (q > 1 - spots - 0.022) & ~hole; out[hole] = under[hole] * 0.92; out[ed] *= 1.16
        dn = np.roll(hole, 4, 0) & ~np.roll(hole, 0, 0); up = hole & ~np.roll(hole, 5, 0); out[up] *= 0.62
    for _ in range(cracks):
        x, y = r.random(2) * N; a = r.random() * 6.28
        for i in range(int(r.integers(40, 120))):
            a += (r.random() - 0.5) * 0.8; x = (x + np.cos(a)) % N; y = (y + np.sin(a)) % N; out[int(y), int(x)] *= 0.6; out[(int(y) + 1) % N, int(x)] *= 1.08
    return out
def straw(pal, seed, L=(26, 70), n=2600, down=True):
    r = np.random.default_rng(seed); out = flat(pal[0], seed, 0.2, 7); pal = [rgb(c) for c in pal]
    for i in range(n):
        x, y = r.integers(N, size=2); c = pal[int(r.integers(len(pal)))] * (0.8 + 0.4 * r.random()); s = r.choice([-1, 0, 0, 1]); l = int(r.integers(*L))
        Y = (y + np.arange(l)) % N; X = (x + (np.arange(l) * s) // 14) % N; out[Y, X] = c
        if i % 3 == 0: out[Y, (X + 1) % N] = c * 0.62
    return out
def leaves(pal, seed, n=190, L=(15, 25), wide=0.5, vein=1.3, R=0.43, berries=None):
    r = np.random.default_rng(seed); out = np.zeros((N, N, 3)); a = np.zeros((N, N)); pal = [rgb(c) for c in pal]; out[:] = pal[0] * 0.8
    P = sorted([(r.random(), r.random() * 6.283, r.random()) for _ in range(n)], key=lambda q: q[2])
    for q, t0, o in P:
        rr = np.sqrt(q) * N * R; cx, cy = N / 2 + rr * np.cos(t0), N / 2 + rr * np.sin(t0); t = t0 + (r.random() - 0.5) * 2.2; l = r.uniform(*L); c = pal[int(r.integers(len(pal)))] * (0.72 + 0.5 * o) * (1.1 - 0.25 * cy / N)
        u = (xx - cx) * np.cos(t) + (yy - cy) * np.sin(t); v = -(xx - cx) * np.sin(t) + (yy - cy) * np.cos(t); d = (u / l) ** 2 + (v / (l * wide * (1 - 0.35 * np.clip(u / l, -1, 1)))) ** 2; m = d < 1
        out[m] = c; out[m & (v > 0)] = c * 0.84; out[m & (d > 0.78)] = c * 0.55; out[m & (np.abs(v) < 1.0) & (u < l * 0.7)] = c * vein; a[m] = 255
    if berries:
        for _ in range(26):
            x, y = r.integers(60, N - 60, size=2); d = (xx - x) ** 2 + (yy - y) ** 2; m = d < 42; out[m] = rgb(berries); out[m & (d > 26)] *= 0.6; a[m] = 255
    return np.dstack([out, a])
def glass(col="2c3a48", lead="1b1a1c", glow=None, step=51):
    out = flat(col, 50, 0.3, 4); s = ((xx + yy) % N) ; out[(s > 90) & (s < 170)] *= 1.35; out[(s > 185) & (s < 205)] *= 1.3
    if glow: g = st(fbm(61, 4), 6)[:, :, None]; out = out * 0.35 + rgb(glow) * (0.55 + 0.4 * g)
    c = ((xx + yy) // step + ((xx - yy) % N) // step * 7) % 5; out *= (0.86 + 0.08 * c)[:, :, None]
    for k in ((xx + yy) % step, (xx - yy) % step): out[k < 4] = rgb(lead); out[(k >= 4) & (k < 6)] *= 1.5
    return out
def iron(col="43454c"): return flat(col, 60, 0.35, 12) * (1 + 0.25 * (noise(50, 63) > 0.86))[:, :, None]
BASE = ["6e342e", "b4603a", "b8863c", "c9a64a", "f4efe2", "c9c2b2", "4f79a8", "2f4f7a", "7a4a8c", "d77a8e", "5d8a3c", "2f5a32", "c89a5a", "8a5a34", "5a3a24", "2a211c",
        "d8a15a", "b5732f", "eac690", "a8432f", "8a8f98", "55585f", "b8944a", "f0dc9a", "1c1a1c", "3b3033", "9a2f2a", "3f7f86", "cbb48a", "e6d8b8", "6b6b4a", "101010",
        "8a1f1c", "c23a2a", "e8b84a", "a07828", "1f8f92", "5cc0bc", "3f6f3a", "7fa05a", "b9bcc2", "dfe3e8", "7a3b22", "a5622f", "3a2417", "d9ccb0", "93856c", "ffd98a"]
def swatch(ch={}):
    cols = list(BASE); out = np.zeros((N, N, 3)); q = N // 8
    for i, c in enumerate(cols): c = ch.get(i, c); y, x = divmod(i, 8); out[y * q:y * q + q, x * q:x * q + q] = rgb(c)
    return out
def write(n, cells):
    A = np.zeros((2048, 2048, 4), np.uint8); A[:, :, 3] = 255
    for i, c in enumerate(cells):
        if c is None: c = flat("808080", 3)
        y, x = divmod(i, 5); c = np.clip(c, 0, 255).astype(np.uint8); A[y * N:(y + 1) * N, x * N:(x + 1) * N, :c.shape[2]] = c
    os.makedirs(cfg.OUT, exist_ok=True); im = Image.fromarray(A, "RGBA"); im.save(os.path.join(cfg.OUT, cfg.ATLAS), optimize=True)
    return im
