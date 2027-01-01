"""Seamless painted grounds, as drawings show them: rock_soft (tall calm faces with few long cracks: cliffs), rock_plates (broken slabs, inked cracks), turf, dirt, scree, snow, flag (worn paving).
make(folder, rock="9a9284", ..) paints them with the middle colours one wants to SEE in the light (light.py).   python lib/tex.py FOLDER"""
import sys, os, math, numpy as np; from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import light
O = "."
def hs(i, j, s):
    if np.size(i) > 100000 and np.shape(i) == np.shape(j): a, b = int(i.max()) + 1, int(j.max()) + 1; return hs(np.arange(a, dtype=float)[None, :], np.arange(b, dtype=float)[:, None], s).ravel().take((j * a + i).astype(np.int64)) if a * b < 100000 else _hs(i, j, s)
    return _hs(i, j, s)
def _hs(i, j, s): v = np.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453; return v - np.floor(v)
def grid(n): v = (np.arange(n) + .5) / n; return np.meshgrid(v, v)
_TB = {}
def tab(fx, fy, s):          # the random numbers of a small lattice, looked up instead of reckoned for every pixel
    k = (fx, fy, s)
    if k not in _TB: _TB[k] = hs(np.arange(fx, dtype=float)[None, :], np.arange(fy, dtype=float)[:, None], s).astype(np.float32).ravel()
    return _TB[k]
def nz(X, Y, f, s, fy=None):          # seamless value noise 0..1, f waves over the tile
    fy = fy or f; x, y = (X * f).astype(np.float32), (Y * fy).astype(np.float32); i, j = np.floor(x), np.floor(y); a, b = x - i, y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); i, j = i.astype(np.int32) % f, j.astype(np.int32) % fy; i1, j1 = (i + 1) % f, (j + 1) % fy * f; j = j * f; t = tab(f, fy, s); p, q = t.take(j + i), t.take(j1 + i); return (p + (t.take(j + i1) - p) * a) * (1 - b) + (q + (t.take(j1 + i1) - q) * a) * b
fb = lambda X, Y, f, s, n=4: sum(nz(X, Y, f * 2 ** k, s + k) * .5 ** k for k in range(n)) / sum(.5 ** k for k in range(n))
def cells(X, Y, fx, fy, s, jit=.86, sk=0, box=False):
    """seamless broken cells: number of the cell (2), place in it, distance to the crack.  box: every cell a leaning slab with straight joints, sk = how far the rows run to the side"""
    x, y = (X * fx + sk * Y * fy).astype(np.float32), (Y * fy).astype(np.float32); bi, bj = np.floor(x), np.floor(y); d1 = np.full(X.shape, 9.0, np.float32); d2 = d1.copy(); I = np.zeros(X.shape, np.int32); u = np.zeros(X.shape, np.float32); v = u.copy(); t0, t1, t2 = tab(fx, fy, s), tab(fx, fy, s + 1), tab(fx, fy, s + 2); w = int(sk * fy)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            i, j = bi + a, bj + b; J = j.astype(np.int32); mj = J % fy; mi = (i.astype(np.int32) - (J // fy) * w) % fx; k = mj * fx + mi; dx, dy = x - i - .5 - jit * (t0.take(k) - .5), y - j - .5 - jit * (t1.take(k) - .5)
            if box: t = (t2.take(k) - .5) * .9; dx, dy = dx + t * dy, dy - t * .5 * dx; p, q = np.abs(dx), np.abs(dy); d = np.maximum(p, q) * .82 + (p + q) * .14
            else: d = np.maximum(np.abs(dx), np.abs(dy)) * .35 + np.sqrt(dx * dx + dy * dy) * .65
            m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1); I = np.where(m, k, I); u = np.where(m, dx, u); v = np.where(m, dy, v)
    return (I % fx).astype(float), (I // fx).astype(float), u, v, d2 - d1
def slab(X, Y, fx, fy, s, sk, jit=.9): return cells(X, Y, fx, fy, s, jit, sk, True)
hexa = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def ramp(t, cols): t = np.clip(t, 0, 1) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2); f = (t - i)[..., None]; c = np.array([hexa(h) for h in cols]); return c[i] * (1 - f) + c[i + 1] * f
WANT = {}          # name -> (hex of its middle colour as SEEN, contrast, 1 = lies up like ground)
def save(a, n):
    if n in WANT:
        h, k, up = WANT[n]; w = hexa(h.lstrip("#")); L = a.mean(-1, keepdims=True); a = w * (1 + (L / L.mean() - 1) * k) if n == "turf.png" and w[0] > w[1] else (a - a.mean((0, 1))) * k + w          # dry grass: lighter and darker in ONE hue, else it goes orange
        a = light.paint(a.clip(0, 255), up)
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(os.path.join(O, n))
def rock_plates(n=1536):          # one tile = 12 m
    X, Y = grid(n); wx = np.mod(X + .007 * (fb(X, Y, 8, 3) - .5) * 2, 1); wy = np.mod(Y + .007 * (fb(X, Y, 9, 9) - .5) * 2, 1); tone = np.full(X.shape, .53)
    for (fx, fy, s, sk, a, t, px_, dk) in ((4, 2, 11, 1, .13, .22, 5.0, .42), (9, 4, 23, 1, .13, .20, 3.0, .30), (20, 9, 37, 0, .08, .12, 1.8, .16), (44, 26, 51, 0, .05, .06, 1.2, .07)):
        I, J, u, v, c = slab(wx, wy, fx, fy, s, sk); gate = hs(I, J, s + 8); tone += (hs(I, J, s + 5) - .5) * a * 1.7 + (u * (hs(I, J, s + 6) - .45) * 1.2 - v * .9) * t; w = px_ * fx / n * (.35 + 1.3 * gate); k = np.clip(1.15 - c / w, 0, 1); tone -= dk * k; tone += .13 * (dk / .4) * np.clip(1 - np.abs(c - w * 2.1) / (w * .8), 0, 1) * (v < .1)
    tone += (fb(X, Y, 60, 71, 3) - .5) * .20 + (fb(X, Y, 3, 81) - .5) * .20; st = nz(X, Y, 60, 91, 4) * .6 + nz(X, Y, 130, 95, 6) * .4; tone -= np.clip(st - .62, 0, 1) * .30
    tone = .47 + (tone - .47) * 1.0; c = ramp(tone, ["141618", "2a2d30", "44484b", "5d6163", "777a78", "93948d", "aeada2"]); lich = np.clip((fb(X, Y, 8, 101) - .62) * 9, 0, 1) * np.clip((fb(X, Y, 80, 111, 2) - .48) * 6, 0, 1); c = c * (1 - .30 * lich[..., None]) + hexa("83846b") * .30 * lich[..., None]; warm = np.clip((fb(X, Y, 5, 121) - .52) * 5, 0, 1)[..., None] * .5; c = c * (1 - warm) + c * np.array([1.10, 1.0, .86]) * warm; save(c, "rock.png")
def rock_soft(n=1536, cols=("2b2c2b", "45453f", "5c5a50", "716d60", "868172", "9d9785"), name="rock.png", cr=.20):          # one tile = 34 m: large calm faces as painted: tall soft patches with a clean edge, brush strokes along the fall of the stone, few long cracks
    X, Y = grid(n); wx = np.mod(X + .020 * (fb(X, Y, 5, 3) - .5) * 2, 1); wy = np.mod(Y + .012 * (fb(X, Y, 6, 9) - .5) * 2, 1); q = lambda v, k: np.floor(v * k) / k * .55 + v * .45
    big = nz(wx, wy, 7, 201, 2) * .6 + nz(wx, wy, 13, 202, 4) * .4; mid = nz(wx, wy, 22, 203, 9) * .6 + nz(wx, wy, 44, 204, 18) * .4; fine_ = nz(wx, wy, 120, 205, 44)
    tone = .50 + (q(big, 7) - .5) * .62 + (q(mid, 6) - .5) * .26 + (fine_ - .5) * .08
    for fx, fy, s, px_, dk in ((5, 1, 211, 4.2, cr), (12, 2, 213, 2.4, cr * .7)):          # long cracks from top to bottom, broken off here and there
        I, J, u, v, c = slab(wx, wy, fx, fy, s, 0, .8); gate = np.clip((nz(X, Y, 9, s + 3, 4) - .42) * 5, 0, 1); k = np.clip(1.15 - c / (px_ * fx / n), 0, 1) * gate * (np.abs(u) > np.abs(v) * .8); tone -= dk * k; tone += (hs(I, J, s + 5) - .5) * .10
    for fx, fy, s, a_ in ((8, 6, 217, .11), (17, 12, 219, .07)): I, J, u, v, c = slab(wx, wy, fx, fy, s, 0, .9); tone += (hs(I, J, s + 5) - .5) * a_ + (u * .6 - v) * a_ * .7          # broad worn faces
    c = ramp(tone, cols); cool = np.clip((fb(X, Y, 4, 221) - .52) * 5, 0, 1)[..., None] * .5; c = c * (1 - cool) + c * np.array([.93, .99, 1.06]) * cool; lich = np.clip((fb(X, Y, 9, 231) - .58) * 8, 0, 1) * np.clip((fb(X, Y, 70, 232, 2) - .47) * 7, 0, 1); c = c * (1 - .28 * lich[..., None]) + hexa("6d6c4c") * .28 * lich[..., None]; save(c, name)
def dirt(n=1024):          # one tile = 4 m: trodden earth with small stones; its mean is what counts (a detail over the painted land)
    X, Y = grid(n); im = ramp(.35 + .5 * (fb(X, Y, 10, 3) - .5) + .5 * (fb(X, Y, 60, 5, 3) - .5), ["4b4032", "6d5f4b", "85755d", "9c8b70"])
    for fx, s, cov in ((70, 9, .35), (36, 10, .22), (17, 12, .12)):
        I, J, u, v, c = cells(X, Y, fx, fx, s, .7); has = hs(I, J, s + 3) < cov; ins = (c > .22 + .2 * hs(I, J, s + 4)) & has; rim = has & ~ins & (c > .12); t = .5 + (hs(I, J, s + 5) - .5) * .5 - v * .5 - u * .2; im = np.where(rim[..., None], im * .7, im); im = np.where(ins[..., None], ramp(t, ["4d4a44", "6f6b62", "8f897c", "aaa492"]), im)
    save(im, "dirt.png")
def turf(n=1024):          # one tile = 8 m
    X, Y = grid(n); t = fb(X, Y, 4, 5) * .45 + fb(X, Y, 14, 6) * .35 + .12; c = ramp(t + .1, ["3a3d20", "4d5129", "616434", "767640", "8b854c", "9c9159"]); r = np.random.default_rng(3); im = c.copy()
    for i in range(30000):
        x, y = r.integers(0, n, 2); l = r.integers(5, 15); s = r.uniform(-.5, .5); k = r.uniform(.72, 1.34); tip = np.array([1.05, 1.03, .85]) if r.random() < .5 else np.array([.96, 1.03, .86]); ys = (y - np.arange(l)) % n; xs = ((x + s * np.arange(l)).astype(int)) % n; f = np.linspace(.6, 1.12, l)[:, None]; im[ys, xs] = c[y, x] * k * f * tip
        if l > 9: im[ys[:l // 2], (xs[:l // 2] + 1) % n] = c[y, x] * k * f[:l // 2] * .9
    for i in range(420): x, y = r.integers(2, n - 3, 2); q = r.random(); im[y:y + 2, x:x + 3] = [206, 202, 186] if q < .7 else [186, 160, 82]
    save(im, "turf.png")
def scree(n=1024):          # one tile = 6 m
    X, Y = grid(n); im = ramp(fb(X, Y, 20, 3) * .5, ["1b1c1d", "33342f", "4c4b44"]); wx, wy = np.mod(X + .01 * fb(X, Y, 9, 4), 1), np.mod(Y + .01 * fb(X, Y, 9, 5), 1)
    for fx, s, cov, a in ((58, 8, .9, .0), (30, 9, .72, .05), (15, 10, .45, .1), (8, 12, .22, .12)):
        I, J, u, v, c = cells(wx, wy, fx, fx, s, .7); has = hs(I, J, s + 3) < cov; ins = (c > .10 + .12 * hs(I, J, s + 4)) & has; t = .42 + a + (hs(I, J, s + 5) - .5) * .42 - v * .55 - u * .22 + (fb(X, Y, 60, 14, 2) - .5) * .2; rim = has & (c <= .22) & (c > .04); im = np.where(rim[..., None], im * .45, im); im = np.where(ins[..., None], ramp(t, ["25282b", "3f4447", "5b6062", "777a78", "94948c", "a8a79c"]), im)
    save(im, "scree.png")
def flag(n=768):          # one tile = 3 m: the face of worn paving stone
    X, Y = grid(n); t = .52 + .42 * (fb(X, Y, 5, 3) - .5) + .22 * (fb(X, Y, 26, 5, 3) - .5) + .22 * (nz(X, Y, 110, 7) - .5); pit = np.clip((nz(X, Y, 60, 9) - .74) * 6, 0, 1); t -= pit * .22; I, J, u, v, c = cells(X, Y, 4, 4, 21); t -= .16 * np.clip(1 - c / .02, 0, 1) * (hs(I, J, 5) > .5); im = ramp(t, ["4a4a46", "66655f", "807e76", "989589", "aeaa9b"]); m = np.clip((fb(X, Y, 7, 31) - .6) * 7, 0, 1)[..., None] * .35; save(im * (1 - m) + hexa("74754f") * m, "flag.png")
def snow(n=512): X, Y = grid(n); t = .55 + .8 * (fb(X, Y, 4, 3) - .5) + .3 * (fb(X, Y, 40, 5, 2) - .5); save(ramp(t, ["8d9aa8", "aebac6", "cdd6dd", "e4e9ec", "f2f4f3"]), "snow.png")
def make(folder, rock="9a9284", turf="96a052", scree="a89c80", snow="e2e8ec", flag="c4b594", dirt="b39a72", rock_look="soft", rock_contrast=.5):
    """paints what is missing or was made for other colours"""
    global O; import json; O = folder; os.makedirs(O, exist_ok=True); W = {"rock.png": (rock, rock_contrast, 0), "turf.png": (turf, .8, 1), "scree.png": (scree, 1.0, 1), "snow.png": (snow, .8, 1), "flag.png": (flag, 1.0, 1), "dirt.png": (dirt, .7, 1)}; p = os.path.join(O, "tex.json"); old = json.load(open(p)) if os.path.exists(p) else {}; WANT.update(W); G = globals()
    for n, w in W.items():
        key = [*w, rock_look, light.EXPO] if n == "rock.png" else [*w, light.EXPO]
        if old.get(n) == key and os.path.exists(os.path.join(O, n)): continue
        (G["rock_" + rock_look] if n == "rock.png" else G[n[:-4]])(); old[n] = key
    json.dump(old, open(p, "w"))
if __name__ == "__main__": sys.exit(print(__doc__) or 2) if len(sys.argv) < 2 else make(sys.argv[1])
