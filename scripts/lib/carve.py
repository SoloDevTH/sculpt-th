"""Carving: a drawing becomes a surface with real depth.  A canvas is drawn at high resolution (0 = deepest cut, 128 = the face of the stone, 255 = highest), softened, and laid on a wall as a fine net."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector as V
from kit import *
class Canvas:
    def __init__(c, w, h, px=420, base=128): c.w, c.h, c.px = w, h, px; c.im = Image.new("L", (int(w * px), int(h * px)), base); c.d = ImageDraw.Draw(c.im); c.col = Image.new("L", c.im.size, 0); c.dc = ImageDraw.Draw(c.col)
    def P(c, pts): return [(x * c.px, (c.h - z) * c.px) for x, z in pts]
    def poly(c, pts, v, col=None): c.d.polygon(c.P(pts), fill=v); (col is not None) and c.dc.polygon(c.P(pts), fill=col)
    def line(c, pts, w, v, closed=False, col=None):
        q = c.P(list(pts) + ([pts[0], pts[1]] if closed else [])); c.d.line(q, fill=v, width=max(1, int(w * c.px)), joint="curve"); r = w * c.px / 2; [c.d.ellipse((x - r, y - r, x + r, y + r), fill=v) for x, y in q]
        if col is not None: c.dc.line(q, fill=col, width=max(1, int(w * c.px)), joint="curve"); [c.dc.ellipse((x - r, y - r, x + r, y + r), fill=col) for x, y in q]
    def disc(c, x, z, r, v, rz=None, col=None): b = [((x - r) * c.px, (c.h - z - (rz or r)) * c.px), ((x + r) * c.px, (c.h - z + (rz or r)) * c.px)]; c.d.ellipse(b, fill=v); (col is not None) and c.dc.ellipse(b, fill=col)
    def rect(c, x0, z0, x1, z1, v, col=None): c.poly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], v, col)
def curve(pts, n=6, closed=True):
    """a smooth line through the points"""
    m = len(pts); out = []
    for i in range(m if closed else m - 1):
        p0, p1, p2, p3 = [pts[(i + j) % m] if closed else pts[min(m - 1, max(0, i + j))] for j in (-1, 0, 1, 2)]
        for q in range(n): t = q / n; out.append(tuple(.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    return out + ([] if closed else [pts[-1]])
def at(pts, x, z, s, rot=0.0, flip=1): c, n = math.cos(rot), math.sin(rot); return [(x + s * (a * flip * c - b * n), z + s * (a * flip * n + b * c)) for a, b in pts]
def lay(k, F, u0, z0, cv, depth, step=.017, cell=MARBLE, tint=(1, 1, 1), lift=None, soft=1.6, edge=.05, cols=None, wrap=None, clean=None):
    """the canvas on the face F with its lower left corner at u0, z0; depth = metres from 0 to 255.  The face of the stone lies at 'lift' and runs down to the wall at the rim"""
    if k.far: return
    W, H = cv.w, cv.h; nx, ny = max(2, round(W / step)), max(2, round(H / step)); im = cv.im.filter(ImageFilter.GaussianBlur(soft)); A = np.asarray(im.resize((nx + 1, ny + 1), Image.BOX), float)[::-1] / 255; big = np.asarray(im.filter(ImageFilter.GaussianBlur(9)).resize((nx + 1, ny + 1), Image.BOX), float)[::-1] / 255; C = np.asarray(cv.col.resize((nx, ny), Image.NEAREST))[::-1]
    lift = depth * .55 if lift is None else lift; h = (A - .502) * depth + lift; X = np.linspace(0, W, nx + 1); Y = np.linspace(0, H, ny + 1); e = np.minimum(np.minimum(X[None, :], W - X[None, :]) / edge, np.minimum(Y[:, None], H - Y[:, None]) / edge); h = h * np.clip(e, 0, 1); h = np.maximum(h, .002)
    occ = np.clip(1 - 2.3 * np.clip(big - A, 0, 1) + .5 * np.clip(A - big, 0, .3), .32, 1.14); flat_ = np.abs(h - lift) < 2e-4; P = (lambda i, j: F.P(u0 + X[i], z0 + Y[j], h[j, i])) if wrap is None else (lambda i, j: F.P(u0 + X[i], z0 + Y[j], h[j, i] + wrap(u0 + X[i], z0 + Y[j]))); U0, DU = (.09, 3.7) if clean is None else clean; uv = lambda i, j: (U0 + X[i] / DU, .09 + Y[j] / 3.7)
    for j in range(ny):
        i = 0
        while i < nx:
            n = i + 1
            if flat_[j, i] and flat_[j + 1, i] and flat_[j, i + 1] and flat_[j + 1, i + 1] and C[j, i] == 0:
                while n < nx and n - i < 24 and flat_[j, n + 1] and flat_[j + 1, n + 1] and C[j, n] == 0 and occ[j, n] > .97 and occ[j, i] > .97: n += 1
            f = float(occ[j:j + 2, i:n + 1].mean()); q = [P(i, j), P(n, j), P(n, j + 1), P(i, j + 1)]; c = int(C[j, i]); t = tuple(f * v for v in tint)
            if c and cols: k.sw(q, cols[c][0], tuple(f * v for v in cols[c][1]))
            else: a, b = uv(i, j), uv(i, j + 1); w = min(.95, a[0] + (X[n] - X[i]) / DU); v1 = a[1] + (Y[j + 1] - Y[j]) / 3.7; k.raw(q, cell, [a, (w, a[1]), (w, min(.98, v1)), (a[0], min(.98, v1))], t)
            i = n
# ---------------------------------------------------------------- the figures, in units about 0,0
