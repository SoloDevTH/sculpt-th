"""Numbers and bodies of the land; form.py begins with  from landkit import *.   Plan metres: x to the right, y into the picture, z up over the sea (or over any level 0 you like).
NUMBERS   ss(a, b, v) soft step 0..1 - vn(x, y, L, seed) noise -1..1 of wave length L - fb several of them - line([(x, value) ..]) -> function(x) - seg(x, y, [(x, y, value) ..]) -> distance to a polyline, value there, way along
          inside / edge(x, y, outline) (edge: metres inside +, outside -) - escarp(x, y, line, back, run) 0 before a cliff .. 1 on its plateau
HEIGHTS   ribs, terraces, cones, blob, rolling: ridges of mountains, shelves, fans of scree, outcrops, soft hills - smax, smin soft join
BODIES    append to SOLIDS, cut.py joins them to the heights:   slab(..) a rounded leaning stone or pillar - block(..) a cut block with flat faces, planes taken off - row(..) pillars side by side along a line -
          cliff(line, foot, top, ..) a whole cliff of upright masses, bays, lower broken blocks and fallen stones along the line of its foot: the best start for any drawn cliff
A cliff = land() that jumps from foot to top some metres BEHIND the line (escarp, back 6 to 8) + cliff() bodies that make the drawn face before it: dark clefts stay between the bodies."""
import math, numpy as np
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(v, float) - a) / (b - a), 0, 1))
line = lambda pts: (lambda P: (lambda x: np.interp(x, P[0], P[1])))(np.array(sorted(pts), float).T)
smax = lambda a, b, k: np.logaddexp(a / k, b / k) * k
smin = lambda a, b, k: -np.logaddexp(-a / k, -b / k) * k
def hsh(i, j, s): v = np.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453; return v - np.floor(v)
def vn(x, y, L, s):
    """noise -1..1, wave length L metres, seed s"""
    x, y = np.asarray(x, float) / L + s * 3.17, np.asarray(y, float) / L - s * 1.71; i, j = np.floor(x), np.floor(y); a, b = x - i, y - j; a = a * a * a * (a * (a * 6 - 15) + 10); b = b * b * b * (b * (b * 6 - 15) + 10)
    if np.size(i) > 4000:          # many places on few lattice points: the lattice once, then looked up
        i0, j0 = float(i.min()), float(j.min()); w, h = int(i.max() - i0) + 2, int(j.max() - j0) + 2
        if w * h * 2 < np.size(i): t = hsh(i0 + np.arange(w)[None, :], j0 + np.arange(h)[:, None], s).ravel(); k = ((j - j0) * w + (i - i0)).astype(np.int64); p = t.take(k); q = t.take(k + w); return 2 * ((p + (t.take(k + 1) - p) * a) * (1 - b) + (q + (t.take(k + w + 1) - q) * a) * b) - 1
    return 2 * ((hsh(i, j, s) * (1 - a) + hsh(i + 1, j, s) * a) * (1 - b) + (hsh(i, j + 1, s) * (1 - a) + hsh(i + 1, j + 1, s) * a) * b) - 1
fb = lambda x, y, L, s, n=3: sum(vn(x, y, L / 2 ** k, s + k) * .5 ** k for k in range(n))
def seg(x, y, pts):
    """distance to the polyline pts = [(x, y(, value)) ..], the value there, the way along (corner number + part)"""
    d = np.full(np.shape(x), 1e9); z = np.zeros(np.shape(x)); t = z.copy()
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy + 1e-9; f = np.clip(((x - a[0]) * vx + (y - a[1]) * vy) / L2, 0, 1); q = np.hypot(x - a[0] - f * vx, y - a[1] - f * vy); m = q < d
        d = np.where(m, q, d); z = np.where(m, a[2] + f * (b[2] - a[2]), z) if len(a) > 2 else z; t = np.where(m, k + f, t)
    return d, z, t
def inside(x, y, p):
    """True inside the outline p"""
    r = np.zeros(np.shape(x), bool); n = len(p)
    for i in range(n):
        (x0, y0), (x1, y1) = p[i][:2], p[(i + 1) % n][:2]
        if y0 != y1: r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r
def edge(x, y, p):
    """metres to the rim of the outline p: + inside, - outside"""
    d = seg(x, y, [(q[0], q[1], 0) for q in p] + [(p[0][0], p[0][1], 0)])[0]; return np.where(inside(x, y, p), d, -d)
def side(x, y, pts):
    """signed distance to an open polyline: + on its LEFT seen along the way of the points"""
    d = np.full(np.shape(x), 1e9); s = np.ones(np.shape(x))
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy + 1e-9; f = ((x - a[0]) * vx + (y - a[1]) * vy) / L2; g = np.clip(f, 0, 1); f = np.where((k == 0) & (f < 0) | (k == len(pts) - 2) & (f > 1), f, g); q = np.hypot(x - a[0] - f * vx, y - a[1] - f * vy); m = q < d - 1e-9; d = np.where(m, q, d); s = np.where(m, np.where(vx * (y - a[1]) - vy * (x - a[0]) >= 0, 1, -1), s)
    return d * s
def escarp(x, y, pts, back=6.0, run=3.5): return ss(back, back + run, side(np.asarray(x, float), np.asarray(y, float), pts))          # 0 at the foot line and before it .. 1 on the plateau; the hill lies LEFT of the way of pts
def blob(x, y, cx, cy, rx, ry, a, z):
    """a long low outcrop: middle, half axes, turn in radians, height"""
    u, v = (x - cx) * math.cos(a) + (y - cy) * math.sin(a), -(x - cx) * math.sin(a) + (y - cy) * math.cos(a); d = np.hypot(u / rx, v / ry) + .30 * vn(x, y, max(ry * 1.3, 5), cx) + .16 * vn(x, y, max(ry * .5, 2.4), cy); return z * (1 - ss(.35, .95, d)) * (.8 + .35 * vn(x, y, 6, cx + cy))
def cones(x, y, F):
    """fans of scree: F = [(x, y, z of the top, fall a metre, way it runs down in degrees, 270 = to -y) ..]"""
    h = np.full(np.shape(x), -99.0)
    for i, f in enumerate(F): a, b, z, k = f[:4]; w = math.radians(f[4] if len(f) > 4 else 270); ux, uy = math.cos(w), math.sin(w); u = (x - a) * ux + (y - b) * uy; v = -(x - a) * uy + (y - b) * ux; d = np.hypot(v * 1.25 + 2.5 * vn(x, y, 15, 60 + i), u + 2 * vn(x, y, 12, 80 + i)); h = np.maximum(h, np.where(u > -10, z - d * k + .8 * vn(x, y, 7, 90 + i), -99))
    return h
def ribs(x, y, R, s=11):
    """ridges: R = [([(x, y, height of the crest) ..], how steep the sides fall) ..], softly joined and bent by noise"""
    wx = x + 7 * fb(x, y, 46, s) + 2.2 * vn(x, y, 11, s + 10); wy = y + 6 * fb(x, y, 52, s + 2) + 2.0 * vn(x, y, 12, s + 12); h = np.full(np.shape(x), -50.0)
    for i, (p, k) in enumerate(R): d, z, t = seg(wx, wy, p); h = np.logaddexp(h / 3.0, (z - d * k * (1 + .22 * vn(x, y, 30, 40 + i)) + 1.5) / 3.0) * 3.0
    return h
def rolling(x, y, h=6.0, L=90.0, s=1):
    """soft hills 0..h metres of wave length L (steppe, downs, dunes): broad backs, narrow hollows; times ss(..) so that the town stays level"""
    a = .5 + .5 * vn(x + .25 * L * vn(x, y, L * .8, s + 5), y, L, s); return h * (.8 * a * (2 - a) + .2 * (.5 + .5 * vn(x, y, L / 3, s + 2)))
def terraces(x, y, h, P=23, k=.8, lo=None):
    """shelves and steep faces in turn, P metres a step, k = how strongly, from the height lo upwards"""
    P = P + P * .2 * vn(x, y, 90, 31); w = .33 * vn(x, y, 60, 33); q = h / P + w; fl = np.floor(q); f = q - fl; tr = (fl + np.where(f < .30, f * .42, .126 + (f - .30) / .70 * .874) - w) * P; return h + (tr - h) * k * (1 if lo is None else ss(lo, lo + 12, h))
# ---------------------------------------------------------------- bodies of rock
SOLIDS = []          # (x, y, z of the foot, x, y, z of the head, radius at the foot, at the head, long / broad, turn in radians(, crown)) leaning rounded bodies; a Block has flat faces
LEDGE = []          # (x, y, z, reach): heads of broken masses that carry grass
FALLEN = []          # (x, y, size) of the stones cliff() laid at its foot
class Block(tuple): pass          # the ten numbers of a body and, as .cut, planes (nu, nv, nw, d): it is rock where nu u + nv v + nw (z - head) <= d; u along its front, v into the hill, metres
def slab(x, y, r, broad, turn, foot, head, lx=0.0, ly=0.0, crown=.5):
    """a leaning stone with rounded edges and a worn top: half depth r, `broad` times as long, turned by degrees; lx, ly = how far its head stands off its foot"""
    SOLIDS.append((x, y, foot, x + lx, y + ly, head, r * 1.10, r * .90, broad, math.radians(turn), crown))
def block(xf, yf, zf, xh, yh, zh, w, d, turn, cuts=(), taper=.90):
    """a cut block: middle of the foot, middle of the head, breadth w, depth d, turned by degrees; cuts = planes (a, b, c, e): off with everything where a u + b v + c (z - head) > e"""
    q = Block((xf, yf, zf, xh, yh, zh, d / 2, d / 2 * taper, w / d, math.radians(turn))); q.cut = [(a / n, b / n, c / n, e / n) for a, b, c, e in cuts for n in (math.sqrt(a * a + b * b + c * c),)]; SOLIDS.append(q); return q
def _walk(pts):          # a polyline by the metre: length, function(way) -> (x, y, degrees of its direction)
    L = np.array([p[:2] for p in pts], float); d = np.hypot(*np.diff(L, axis=0).T); T = np.r_[0, np.cumsum(d)]
    def at(v): k = int(np.clip(np.searchsorted(T, v, "right") - 1, 0, len(d) - 1)); q = L[k] + (L[k + 1] - L[k]) * (v - T[k]) / d[k]; return float(q[0]), float(q[1]), math.degrees(math.atan2(*(L[k + 1] - L[k])[::-1]))
    return float(T[-1]), at
_val = lambda f, x, y: float(np.asarray(f(np.array([x]), np.array([y])) if callable(f) else f, float).ravel()[0])
def row(pts, foot, head, rs=(2.5, 3.9), step=1.8, low=.4, lean=.06, seed=1):
    """rounded pillars side by side along pts (the hill lies LEFT of its way), heads at `head`, some broken lower ones before them; foot and head: number or function(x, y)"""
    R = np.random.default_rng(seed); n, at = _walk(pts); v = R.uniform(0, 1.5)
    while v < n:
        x, y, t = at(v); a = math.radians(t); nx, ny = -math.sin(a), math.cos(a); r = R.uniform(*rs); f, h = _val(foot, x, y), _val(head, x + nx * 5, y + ny * 5) + (R.uniform(-.4, .1) if R.random() < .8 else R.uniform(-4, -1.6)); o = r * .5 + R.uniform(-.9, 1.2); k = (h - f) * lean
        slab(x + nx * o, y + ny * o, r, R.uniform(1.25, 1.7), t + R.uniform(-20, 20), f - 3, h, nx * k, ny * k, R.uniform(.10, .22))
        if R.random() < low: g = R.uniform(1.0, 1.9); slab(x + math.cos(a) * r * .9 - nx * .4, y + math.sin(a) * r * .9 - ny * .4, g, R.uniform(1, 1.3), t, f - 2, f + (h - f) * R.uniform(.22, .62), nx * .4, ny * .4, R.uniform(.4, .9))
        v += r * step * R.uniform(.92, 1.12)
def cliff(pts, foot, top, lean=3.0, breadth=(9, 14.5), depth=11.0, seed=8, lower=1.6, fallen=.35, out=0.0, skip=()):
    """a cliff of upright masses along pts = the line of its FOOT (the hill lies LEFT of its way): broad and narrow masses 5 to 14 m, each turned so that one broad face looks to the light and a narrow one stands in shade, buttresses of one to three and bays between them, heads at uneven heights,
    corners and slanting pieces cut off, lower broken blocks before the joints, fallen stones at the foot.   foot, top: number or function(x, y); lean = how many metres the rim stands behind the foot; lower = broken blocks a mass; skip = [(from, to) metres along the line] left free (falls, stairs)"""
    R = np.random.default_rng(seed); U = R.uniform; n, at = _walk(pts); v = 0.0; left = 0; go = 0.0
    while v < n:
        w = U(*breadth) if R.random() < .62 else U(breadth[0] * .5, breadth[0] * .82); x, y, t = at(min(v + w / 2, n)); a = math.radians(t); nx, ny = -math.sin(a), math.cos(a); tx, ty = math.cos(a), math.sin(a)
        if any(p < v + w and q > v for p, q in skip): v += w * .5; continue
        ang = (U(16, 40) if R.random() < .66 else U(-30, -4)); d = depth * U(.92, 1.15); inn = d / 2 + abs(math.sin(math.radians(ang))) * w * .18 - .5
        if left <= 0: go = U(1.4, 2.8) if go < 1 else U(-.4, .3); left = int(R.integers(1, 4))
        left -= 1; o = inn - go - out; f = _val(foot, x, y); h = _val(top, x + nx * (lean + 9), y + ny * (lean + 9)) + (U(-1.4, .25) if R.random() < .70 else -U(.08, .30) * min(20, _val(top, x + nx * (lean + 9), y + ny * (lean + 9)) - f)); H = h - f; sway = U(-1.4, 1.4) * min(1, H / 25); W_, D_ = w * .55, d / 2
        fx, fy, hx, hy = x + nx * o, y + ny * o, x + nx * (o + lean + go * .4) + tx * sway, y + ny * (o + lean + go * .4) + ty * sway
        cuts = [(U(-.10, .16), U(-.30, -.10), 1, 0), (-1, -U(.7, 1.6), U(-.05, .12), W_ * .92 + D_ * U(.55, .85))]          # the head falls a little to the front; the left corner off: a second narrow face in the shade
        if R.random() < .75: cuts.append((U(.5, 1.0), -1, U(.0, .15), W_ * .55 + D_ * U(.8, 1.0)))
        for _ in range(int(R.integers(1, 3))): s = R.choice((-1, 1)); zc = -H * U(.12, .5); cuts.append((s * U(.3, .9), -1, U(.35, .8), D_ * U(.90, 1.0) + W_ * U(.05, .3) - zc * U(.05, .15)))          # slanting breaks: the upper part stands back
        block(fx, fy, f - 4, hx, hy, h, w * 1.12, d, t + ang, cuts, U(.84, .96)); m = lower * U(.5, 1.4) * (1 if w > 7 else .5); m = int(m) + (R.random() < m % 1)
        for _ in range(m):
            ww = w * U(.36, .72); g = U(.14, .74); hh = H * g; uu = U(-.42, .42) * (w - ww * .5); c, s = math.cos(math.radians(t + ang)), math.sin(math.radians(t + ang)); q = d / 2 + U(.5, 2.0) - 2.2; low = lambda px, py: (px + c * uu + s * q, py + s * uu - c * q)
            block(*low(fx, fy), f - 4, *low(fx + (hx - fx) * g, fy + (hy - fy) * g), f + hh, ww, 4.4, t + ang + U(-14, 16), [(U(-.55, .55), U(-1.3, -.4), 1, -.2), (-1, -U(.8, 1.4), .05, ww * .42 + 1.5), (1, -U(.8, 1.4), .05, ww * .42 + 1.7)], U(.78, .95))
            if hh > 4 and R.random() < .5: LEDGE.append((*low(fx + (hx - fx) * g, fy + (hy - fy) * g), f + hh, ww * .7 + 1.5))
        if R.random() < fallen:
            s_ = U(1.4, 3.2) * min(1.3, .5 + H / 40); p = U(.8, 2.6); xx, yy = x - nx * p + tx * U(-3, 3), y - ny * p + ty * U(-3, 3); g = _val(foot, xx, yy); FALLEN.append((xx, yy, s_)); block(xx, yy, g - 1.5, xx + U(-.4, .4), yy + U(-.3, .3), g + s_ * .75, s_ * U(.9, 1.4), s_, U(-40, 40), [(U(-.8, .8), U(-.9, .2), 1, -.1), (-1, -U(.6, 1.6), .2, s_ * .55), (1, -U(.4, 1.2), .2, s_ * .6)], .8)
        v += w * U(.86, .99)
reach = lambda q: max(q[6], q[7]) * max(1, q[8]) + 3
def solid(p, S, k=.5):
    """metres inside (+) or outside (-) of the bodies S at the points p (n, 3); only good within some metres of their skin"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; o = np.full(len(p), -30.0)
    for q in S:
        R = reach(q); m = np.flatnonzero((x > min(q[0], q[3]) - R) & (x < max(q[0], q[3]) + R) & (y > min(q[1], q[4]) - R) & (y < max(q[1], q[4]) + R) & (z < q[5] + (5 if hasattr(q, "cut") else R)))
        if not len(m): continue
        c, s = math.cos(q[9]), math.sin(q[9])
        if hasattr(q, "cut"):
            t = np.clip((z[m] - q[2]) / (q[5] - q[2]), -.2, 1.15); w, d = q[6] * q[8], q[6]; g = 1 + (q[7] / q[6] - 1) * t; a, b = x[m] - q[0] - (q[3] - q[0]) * t, y[m] - q[1] - (q[4] - q[1]) * t; u, v = a * c + b * s, -a * s + b * c; r = np.maximum(np.abs(u) - w * g, np.abs(v) - d * g)
            for n1, n2, n3, e in q.cut: r = np.maximum(r, n1 * u + n2 * v + n3 * (z[m] - q[5]) - e)
            o[m] = np.maximum(o[m], -r)
        else:
            t = np.clip((z[m] - q[2]) / (q[5] - q[2]), 0, 1); r = q[6] + (q[7] - q[6]) * t; a, b = x[m] - q[0] - (q[3] - q[0]) * t, y[m] - q[1] - (q[4] - q[1]) * t; u, v = (a * c + b * s) / q[8], -a * s + b * c; w = q[10] if len(q) > 10 else .55; h = np.maximum(z[m] - (q[5] - w * q[7]), 0) / w; o[m] = smax(o[m], (r - (np.abs(u) ** 2.5 + np.abs(v) ** 2.5 + np.abs(h) ** 2.5) ** .4) * .92, k)
    return o
if __name__ == "__main__":
    import sys; print(__doc__); sys.exit(2)
