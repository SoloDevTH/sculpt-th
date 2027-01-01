"""Far mountains: smooth ridged relief with its light and its snow painted in, seen in exactly the hexes given.  ground.py WORK backdrop makes them out of BACKDROP in form.py, town.py shows them.
    BACKDROP = [{"dist": 2000, "foot": 0, "peaks": [(x, height, breadth) ..], "tones": ("#lit", "#shade", "#snow" or None), "snow": .6} ..]      metres; dist from the plan's 0,0 into the picture, x across to the right, height over the foot, breadth at the foot
    may be added:  "screen": [y of the foot, y of the highest peak]  as shares of the drawing's height: this range is drawn THERE in view_town although the fitted camera sees no sky (a second, flatter camera, see Fold); "turn": degrees counterclockwise,
                   180 = a range behind the one who looks; "seed": 1; "from": metres into the picture where the second camera begins (left out: behind the last house or wall)
Give every shoulder of a drawn mountain as a peak of its own; the drawing's peak -> x and height: python place.py at PLAN.json px,py@dist.   In all other views and in town.glb the ranges stand at `dist` on the horizon; where one has "screen", those without it are left out of view_town (a wide range for the eyes on the ground)."""
import math, os, json, numpy as np
from PIL import Image
from landkit import vn, fb, ss
import light
def relief(X, Y, peaks, seed=1):
    """heights over the foot of a range (negative beyond its foot); Y = metres behind the line of the peaks -> H, tongues -1..1 that run down from each peak (for the snow)"""
    H = np.full(X.shape, -1e9); A, B = np.zeros(X.shape), np.ones(X.shape); top = max(p[1] for p in peaks)
    for i, (x, h, b) in enumerate(peaks):
        c = np.flatnonzero(np.abs(X[0] - x) < b * .85); w = slice(c[0], c[-1] + 1) if len(c) else slice(0, 0)
        if not len(c): continue
        s = seed * 13 + i * 5; x_, y_ = X[:, w], Y[:, w]; hb = b / 2; u, v = (x_ - x) / hb, y_ / (hb * .9); u = u + .16 * fb(x_, y_, b / 3.2, s); v = v + .16 * fb(x_, y_, b / 3.2, s + 7); r = np.hypot(u, v); t = np.arctan2(v, u); f = np.where(r < 1, np.abs(1 - r) ** 1.22, (1 - r) * .55)
        k = 5 + (i * 3 + seed) % 3; bow = 1.3 * vn(r * 3, t * 0, 1, s + 3); rib = 1 - np.abs(np.sin(k / 2 * t + bow + s)) ** .8; rib2 = 1 - np.abs(np.sin(k * 1.5 * t - 1.7 * bow + 2 * s)) ** .8; mid = np.clip(r * (1.15 - r) * 3.2, 0, 1)          # spurs run down from the peak
        rough = sum((1 - 2 * np.abs(vn(x_, y_, b / d, s + d))) * a for d, a in ((6, .5), (13, .26), (29, .10))); z = h * (f + mid * (.25 * (rib - .42) + .15 * (rib2 - .42)) + .085 * rough * np.clip(1.25 - r, 0, 1) * (.35 + mid)); m = z > H[:, w]
        d_ = np.where(m, z - H[:, w], H[:, w] - z); H[:, w] = np.maximum(H[:, w], z) + top * .02 * np.exp(-np.clip(d_ / (top * .02), 0, 30)) * .5; A[:, w] = np.where(m, t + 9 * i, A[:, w]); B[:, w] = np.where(m, r, B[:, w])
    H = np.maximum(H, -.6 * top)          # gaps between mountains no peak reaches
    return H, .55 * vn(A * 7, B * 3.2, 1, seed + 41) + .40 * vn(A * 17, B * 5.5, 1, seed + 42)
def soft(A, r):
    """A blurred over r cells: three running means each way"""
    k = min(max(1, int(round(float(r)))), min(A.shape) // 2)
    for ax in (0, 1, 0, 1, 0, 1): c = np.cumsum(np.concatenate([np.repeat(np.take(A, [0], ax), k + 1, ax), A, np.repeat(np.take(A, [-1], ax), k, ax)], ax), ax); n = c.shape[ax]; A = (np.take(c, range(2 * k + 1, n), ax) - np.take(c, range(0, n - 2 * k - 1), ax)) / (2 * k + 1)
    return A
def colours(H, tongue, X, Y, px, tones, snow, seed=1):
    """the painted picture of a range: faces to the light and away from it, snow in tongues from the peaks, a light foot; in the colours as SEEN"""
    top = H.max(); lit, dark = light.hexa(tones[0]), light.hexa(tones[1]); b = lambda r: soft(H, r / px); w = top / 80; G = b(w); gy, gx = np.gradient(G, px); n = np.sqrt(gx * gx + gy * gy + 1); d = (gx * .74 - gy * .42 + .52) / n          # light from the upper left, before the range
    near = vn(X, Y, top / 14, seed + 31) * .5 + vn(X, Y, top / 34, seed + 32) * .3; s = ss(.36, .52, d + .07 * near)[..., None]; q = np.clip(G / top, 0, 1); hollow = np.clip((b(w * 5) - G) / (top * .03), -1.5, 1.5); im = dark + (lit - dark) * s; im = im * (1 + .05 * near + .035 * vn(X, Y, top / 70, seed + 33))[..., None]
    if len(tones) > 2 and tones[2] and snow:
        white = light.hexa(tones[2]); m = (q - (1 - snow)) / .20 + 1.05 * (tongue + .22 * near) + .55 * hollow - .5 * np.clip(np.hypot(gx, gy) - 1.1, 0, 1.5); k = ss(-.10, .10, m)[..., None]; cold = white * .56 + dark * .44; im = im * (1 - k) + (cold + (white - cold) * s) * k
    f = (.55 * ss(.26, -.02, G / top + .05 * near))[..., None]; return np.clip(im * (1 - f) + (lit * .35 + dark * .35 + 255 * .30) * f, 0, 255)
def frame_of(work):
    """the way the drawing's camera looks on the plan (else straight into the picture) -> unit vectors along, to the right"""
    p = os.path.join(work, "place.plan.json"); v = np.array([0., 1.])
    if os.path.exists(p): c = json.load(open(p, encoding="utf8"))["camera"]; v = np.subtract(c["target"][:2], c["eye"][:2]).astype(float); v /= np.linalg.norm(v)
    return v, np.array([v[1], -v[0]])
def ranges(B, work, OUT):
    """[(node, P, N, UV, picture)] in plan metres; pictures and backdrop.json (what town.py must know) are written"""
    out, told = [], []; v0, r0 = frame_of(work)
    for i, q in enumerate(B):
        miss = [k for k in ("dist", "peaks", "tones") if not q.get(k)]; assert not miss, "BACKDROP %d: %s missing" % (i, ", ".join(miss)); peaks = [tuple(float(c) for c in p) for p in q["peaks"]]; assert all(len(p) == 3 and p[1] > 0 and p[2] > 0 for p in peaks), "BACKDROP %d: a peak is (x, height, breadth), height and breadth over 0" % i
        sc = q.get("screen"); assert not sc or len(sc) == 2 and sc[0] > sc[1], "BACKDROP %d: screen = [y of the foot, y of the highest peak], counted from the top of the picture: the foot is the greater number" % i
        foot, seed = float(q.get("foot", 0)), int(q.get("seed", i + 1)); t = math.radians(q.get("turn", 0)); v = np.array([math.cos(t) * v0[0] - math.sin(t) * v0[1], math.sin(t) * v0[0] + math.cos(t) * v0[1]]); r = np.array([v[1], -v[0]]); bm = max(p[2] for p in peaks)
        x0, x1 = min(p[0] - p[2] * .70 for p in peaks), max(p[0] + p[2] * .70 for p in peaks); y0, y1 = -bm * .62, bm * .22; px = max((x1 - x0) / 2200, (y1 - y0) / 800, .15); w, h = int((x1 - x0) / px), int((y1 - y0) / px); X, Y = np.meshgrid(x0 + (np.arange(w) + .5) * px, y1 - (np.arange(h) + .5) * px); sx, sy = X[::3, ::3], Y[::3, ::3]; H, A = [np.asarray(Image.fromarray(M.astype(np.float32)).resize((sx.shape[1] * 3, sx.shape[0] * 3), Image.BICUBIC), float)[:h, :w] for M in relief(sx, sy, peaks, seed)]; top = float(H.max())          # the form on a third of the net, the colours on all of it
        name = "backdrop_%d" % i; Image.fromarray(colours(H, A, X, Y, px, q["tones"], q.get("snow", .5 if len(q["tones"]) > 2 and q["tones"][2] else 0), seed).astype(np.uint8)).save(os.path.join(OUT, name + ".jpg"), quality=92)
        nx, ny = min(360, w), min(110, h); a, b = np.linspace(0, w - 1, nx + 1).round().astype(int), np.linspace(0, h - 1, ny + 1).round().astype(int); Z = H[np.ix_(b, a)]; Z = np.maximum(Z, -.35 * top); xx, yy = X[np.ix_(b, a)], Y[np.ix_(b, a)]; V = np.stack([r[0] * xx + v[0] * (yy + q["dist"]), r[1] * xx + v[1] * (yy + q["dist"]), foot + Z], -1); U = np.stack(np.meshgrid((a + .5) / w, (b + .5) / h), -1)
        gy, gx = np.gradient(Z); n = np.stack([-gx / (xx[0, 1] - xx[0, 0]), gy / (yy[0, 0] - yy[1, 0]), np.ones_like(Z)], -1); n = np.stack([r[0] * n[..., 0] + v[0] * n[..., 1], r[1] * n[..., 0] + v[1] * n[..., 1], n[..., 2]], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        T = lambda M: np.concatenate([np.stack([M[1:, :-1], M[1:, 1:], M[:-1, 1:]], 2).reshape(-1, 3, M.shape[-1]), np.stack([M[1:, :-1], M[:-1, 1:], M[:-1, :-1]], 2).reshape(-1, 3, M.shape[-1])]); P, N, UV = T(V), T(n), T(U); k = P[..., 2].max(1) > foot - .30 * top; out.append((name, P[k], N[k], UV[k], name + ".jpg")); told.append(dict(node=name, dist=q["dist"], foot=foot, screen=sc, turn=q.get("turn", 0), **({"from": q["from"]} if "from" in q else {})))
    json.dump(told, open(os.path.join(OUT, "backdrop.json"), "w")); return out
class Fold:
    """the drawing's second, flatter camera: behind the town the land is folded down along a line across the view until the foot of the range stands in the row where the drawing has it.  Only for the picture view_town; nothing else is changed"""
    def __init__(s, camera, size, told, start, level=0.0, arc=14.0):
        """camera = that of place.plan.json (heights over the sea), start = metres from the eye where the fold begins, level = height of the land there"""
        s.e = np.array(camera["eye"], float); t = np.array(camera["target"], float); s.f = (t - s.e) / np.linalg.norm(t - s.e); s.v = s.f[:2] / np.linalg.norm(s.f[:2]); r = np.array([s.v[1], -s.v[0], 0]); s.u = np.cross(r, s.f); s.H = size[1]; s.F = size[1] / 2 / math.tan(math.radians(camera["fov_upright"]) / 2); s.s0, s.z0, s.L = start, level, arc; s.told = [q for q in told if q["screen"]]; s.a = 0.0; s.note = ""; q = min(s.told, key=lambda q: q["dist"]); most = math.atan2(s.e[2] - level, start) - math.radians(.2); g = lambda a: s._set(a) or float(s.row(s.bend(s.on(q["dist"], q["foot"])))[0]) - q["screen"][0] * s.H
        if g(0.0) > 0: s._set(0.0)
        elif g(most) < 0: s._set(most); s.note = "seen from this camera the town itself reaches higher than the foot of the range (%.0f %% of the drawing): the range begins right behind the town.  Something of it hidden?  \"from\" nearer, or land lower behind the town" % (100 * q["screen"][0])
        else:
            lo, hi = 0.0, most
            for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if g(m) < 0 else (lo, m)
            s._set(hi)
    def _set(s, a): s.a = a; s.t = np.linspace(0, s.L, 200); p = a * ss(0, s.L, s.t); d = s.t[1]; s.c = np.r_[0, np.cumsum(np.cos(p))[:-1] * d]; s.d = np.r_[0, np.cumsum(np.sin(p))[:-1] * d]
    def on(s, dist, z): c = s.v * dist; return np.array([[c[0], c[1], z]])          # a point of the middle line, metres from the plan's 0,0
    def row(s, P): q = P - s.e; return s.H / 2 - s.F * (q @ s.u) / np.maximum(q @ s.f, 1e-6)
    def along(s, P): return (P[..., :2] - s.e[:2]) @ s.v - s.s0          # metres behind the fold
    def bend(s, P):
        P = np.array(P, float); a = s.along(P); k = a > 0
        if not k.any() or not s.a: return P
        a = a[k]; m = np.minimum(a, s.L); p = s.a * ss(0, s.L, a); more = a - m; c, d, z = np.interp(m, s.t, s.c) + more * math.cos(s.a), np.interp(m, s.t, s.d) + more * math.sin(s.a), P[k][:, 2] - s.z0; P[k] = np.c_[P[k][:, :2] + s.v * (c + z * np.sin(p) - a)[:, None], s.z0 - d + z * np.cos(p)]; return P
    def stand(s, q, P):
        """the corners P of range q, moved and stretched upwards until foot and peak stand in the drawing's rows"""
        P = np.array(P, float); foot, top = q["foot"], P.reshape(-1, 3)[P[..., 2].argmax()]; at = lambda p, z: float(s.row(s.bend(np.array([[p[0], p[1], z]])))[0]) / s.H; mid = s.on(q["dist"], 0)[0]
        def find(p, y, lo, hi):
            for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if at(p, m) > y else (lo, m)
            return hi
        z0 = find(mid, q["screen"][0], -3000.0, 6000.0); z1 = find(top, q["screen"][1], z0, z0 + 20000.0); P[..., 2] = z0 + (P[..., 2] - foot) * (z1 - z0) / max(top[2] - foot, 1e-6); return P
