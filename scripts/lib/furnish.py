"""The castle's rooms filled: walls dressed everywhere, floors in two patterns, furniture by each room's use, more lamps.
Called by castle_in.py after the rooms are built: furnish.all(k, H, globals())"""
import math, random
from mathutils import Vector as V
from kit import *
from inside import block, table, bench, jug, pots, barrel, sack, loaf, cheese, candle, rug, bed, chest, turned
import inside

def lathe(*a, **kw): return inside.lathe(*a, **kw)
STONE = (0.95, 0.88, 0.8)
G = {}      # the helpers of castle_in

def plate(k, x, y, z, r, name, n=8, t=1.0):
    k.sw([V((x + r * math.cos(6.2832 * i / n), y + r * math.sin(6.2832 * i / n), z)) for i in range(n)], name, (t, t, t))

def flat(k, x0, x1, y0, y1, z, name, t=1.0):
    k.sw([V((x0, y0, z)), V((x1, y0, z)), V((x1, y1, z)), V((x0, y1, z))], name, (t, t, t))

# ---------------------------------------------------------------- floors in two patterns
def inlay(k, rect, z, step, dark, line, skip=()):
    """a border all round and squares set on their points"""
    x0, x1, y0, y1 = rect
    for m, w, name in ((0.5, 0.45, dark), (1.15, 0.14, line)):
        flat(k, x0 + m, x1 - m, y0 + m, y0 + m + w, z + 0.004, name, 0.8); flat(k, x0 + m, x1 - m, y1 - m - w, y1 - m, z + 0.004, name, 0.8)
        flat(k, x0 + m, x0 + m + w, y0 + m + w, y1 - m - w, z + 0.004, name, 0.8); flat(k, x1 - m - w, x1 - m, y0 + m + w, y1 - m - w, z + 0.004, name, 0.8)
    x = x0 + 2.4 + step / 2; i = 0
    while x < x1 - 2.4:
        y = y0 + 2.4 + step / 2; j = 0
        while y < y1 - 2.4:
            if not any(a < x < b and c < y < d for a, b, c, d in skip):
                for r, name, lift in ((step * 0.34, line, 0.005), (step * 0.29, dark, 0.006), (step * 0.09, line, 0.007)):
                    k.sw([V((x - r, y, z + lift)), V((x, y - r, z + lift)), V((x + r, y, z + lift)), V((x, y + r, z + lift))], name, (0.8, 0.8, 0.8))
            y += step; j += 1
        x += step; i += 1

# ---------------------------------------------------------------- walls
def tapestry2(k, W, u, z, w, h, design, field, edge):
    """seven pictures: lion's head, tree, stag hunt, chequer, ship, hills and sun, tower"""
    k.tube(W.P(u - w / 2 - 0.18, z + h, 0.17), W.P(u + w / 2 + 0.18, z + h, 0.17), 0.045, 0.045, 6, BEAM)
    def poly(pts, name, o=0.11, t=0.82): k.sw([W.P(u + a * w, z + b * h, o) for a, b in pts], name, (t, t, t))
    def box(a0, b0, a1, b1, name, o=0.1, t=0.82): poly([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], name, o, t)
    def disc(a, b, r, name, o=0.12, n=9): k.sw([W.P(u + a * w + r * w * math.cos(6.2832 * i / n), z + b * h + r * w * math.sin(6.2832 * i / n), o) for i in range(n)], name, (0.82,) * 3)
    box(-0.5, 0.0, 0.5, 1.0, edge, 0.085); box(-0.46, 0.035, 0.46, 0.965, "dbrown", 0.09); box(-0.41, 0.07, 0.41, 0.93, field, 0.095)
    for i in range(int(w / 0.16)): box(-0.5 + i * 0.16 / w, -0.045, -0.5 + (i + 0.5) * 0.16 / w, 0.0, edge, 0.088, 0.75)
    d = design % 7
    if d == 0:
        for i in range(12):
            a, b, c = 6.283 * i / 12, 6.283 * (i + 0.5) / 12, 6.283 * (i + 1) / 12
            poly([(0.2 * math.cos(a), 0.55 + 0.2 * math.cos(0) * math.sin(a) * w / h), (0.33 * math.cos(b), 0.55 + 0.33 * math.sin(b) * w / h), (0.2 * math.cos(c), 0.55 + 0.2 * math.sin(c) * w / h)], "gold")
        disc(0, 0.55, 0.2, "amber", 0.115); poly([(-0.07, 0.52), (0, 0.46), (0.07, 0.52)], "dbrown", 0.125)
        for s in (-0.07, 0.07): disc(s, 0.58, 0.025, "dbrown", 0.125, 6)
    elif d == 1:
        box(-0.04, 0.14, 0.04, 0.55, "brown"); box(-0.3, 0.1, 0.3, 0.15, "dgreen")
        for a, b, r in ((0, 0.72, 0.22), (-0.2, 0.6, 0.16), (0.2, 0.6, 0.16), (0, 0.56, 0.13)): disc(a, b, r, "green" if a else "dgreen", 0.11 + abs(a) * 0.02)
        for i in range(9): disc(-0.24 + 0.06 * i, 0.58 + 0.13 * ((i * 5) % 3) / 2, 0.028, "gold", 0.13, 6)
    elif d == 2:
        box(-0.41, 0.07, 0.41, 0.28, "olive")
        poly([(-0.22, 0.45), (0.14, 0.45), (0.2, 0.56), (-0.2, 0.55)], "tan")
        for a in (-0.19, -0.09, 0.07, 0.13): box(a, 0.24, a + 0.035, 0.46, "brown", 0.112)
        poly([(0.13, 0.54), (0.21, 0.56), (0.28, 0.72), (0.2, 0.73)], "tan"); poly([(0.22, 0.7), (0.34, 0.74), (0.24, 0.78)], "brown", 0.118)
        for a, b in ((0.22, 0.78), (0.28, 0.77)): poly([(a, b), (a + 0.02, b), (a + 0.07, b + 0.13), (a + 0.05, b + 0.13)], "cream", 0.12)
        for a in (-0.32, 0.33): poly([(a - 0.09, 0.28), (a + 0.09, 0.28), (a, 0.62)], "dgreen", 0.102)
    elif d == 3:
        for i in range(5):
            for j in range(7):
                if (i + j) % 2: box(-0.35 + i * 0.14, 0.13 + j * 0.106, -0.21 + i * 0.14, 0.236 + j * 0.106, edge, 0.1, 0.7)
        disc(0, 0.5, 0.2, "linen", 0.11, 4); disc(0, 0.5, 0.12, field, 0.115, 4)
    elif d == 4:
        box(-0.41, 0.07, 0.41, 0.33, "blue")
        for i in range(6): poly([(-0.38 + i * 0.13, 0.2 + 0.05 * (i % 2)), (-0.3 + i * 0.13, 0.25 + 0.05 * (i % 2)), (-0.22 + i * 0.13, 0.2 + 0.05 * (i % 2))], "linen", 0.105)
        poly([(-0.28, 0.4), (-0.17, 0.3), (0.2, 0.3), (0.31, 0.42)], "brown", 0.115); box(-0.012, 0.4, 0.012, 0.85, "brown", 0.112)
        poly([(0.03, 0.44), (0.27, 0.46), (0.03, 0.82)], "linen", 0.11); poly([(-0.03, 0.46), (-0.22, 0.46), (-0.03, 0.74)], "cream", 0.11); poly([(0.012, 0.85), (0.14, 0.88), (0.012, 0.91)], "red", 0.115)
    elif d == 5:
        disc(0.16, 0.74, 0.13, "gold", 0.1, 12)
        poly([(-0.41, 0.07), (-0.41, 0.42), (-0.16, 0.66), (0.12, 0.07)], "purple", 0.105); poly([(-0.2, 0.07), (0.16, 0.54), (0.41, 0.3), (0.41, 0.07)], "teal", 0.11)
        box(-0.41, 0.07, 0.41, 0.2, "green", 0.115)
        for i in range(7): poly([(-0.34 + i * 0.11, 0.2), (-0.29 + i * 0.11, 0.2), (-0.315 + i * 0.11, 0.3)], "dgreen", 0.12)
    else:
        box(-0.18, 0.14, 0.18, 0.7, "sack"); box(-0.23, 0.7, 0.23, 0.76, "cream", 0.105)
        for i in range(4): box(-0.23 + i * 0.13, 0.76, -0.17 + i * 0.13, 0.83, "cream", 0.105)
        box(-0.06, 0.14, 0.06, 0.32, "dbrown", 0.11)
        for a in (-0.1, 0.1): box(a - 0.025, 0.46, a + 0.025, 0.58, "night", 0.11)
        box(-0.41, 0.07, 0.41, 0.14, "olive", 0.108)

def shield(k, W, u, z, a, b, r=0.55):
    for i in (-1, 1):      # two spears crossed behind
        k.tube(W.P(u - i * 0.8, z - 0.8, 0.07), W.P(u + i * 0.8, z + 0.8, 0.07), 0.028, 0.028, 4, BEAM)
        lathe(k, *W.P(u + i * 0.8, z + 0.8, 0.07), [(0.025, 0.0), (0.06, 0.07), (0.0, 0.26)], 4, IRON)
    for rr, name, o in ((r, "dgrey", 0.11), (r * 0.84, a, 0.13), (r * 0.26, b, 0.15)):
        k.sw([W.P(u + math.cos(6.283 * i / 12) * rr, z + math.sin(6.283 * i / 12) * rr, o) for i in range(12)], name)
    for i in range(4):
        t = 1.57 * i + 0.785; k.sw([W.P(u + math.cos(t - 0.12) * r * 0.8, z + math.sin(t - 0.12) * r * 0.8, 0.14), W.P(u + math.cos(t + 0.12) * r * 0.8, z + math.sin(t + 0.12) * r * 0.8, 0.14), W.P(u, z, 0.14)], b)

FIELDS = (("dred", "amber"), ("navy", "gold"), ("dgreen", "amber"), ("purple", "cream"), ("teal", "amber"), ("brown", "gold"), ("dred", "cream"))

def panelling(k, W, z, runs, h=1.55):
    for a, b in runs:
        k.quad(W.P(a, z + 0.02, 0.014), W.P(b, z + 0.02, 0.014), W.P(b, z + h, 0.014), W.P(a, z + h, 0.014), PLANK, (0.62, 0.46, 0.33))
        W.box((a + b) / 2, z + h + 0.07, 0.0, b - a, 0.14, 0.1, BEAM, skip="Y"); W.box((a + b) / 2, z + 0.11, 0.0, b - a, 0.22, 0.05, BEAM, skip="Y")
        u = a + 0.07
        while u < b - 0.05:
            W.box(u, z + h / 2 + 0.1, 0.0, 0.1, h - 0.24, 0.04, BEAM, skip="Yz")
            if u + 1.3 < b:      # a raised field between two uprights
                W.box(u + 0.65, z + h / 2 + 0.1, 0.012, 0.9, h - 0.55, 0.018, PLANK, (0.72, 0.54, 0.4), skip="Y")
            u += 1.3

def frieze(k, W, z, a, b, c1, c2):
    k.sw([W.P(a, z, 0.015), W.P(b, z, 0.015), W.P(b, z + 0.55, 0.015), W.P(a, z + 0.55, 0.015)], c1, (0.8, 0.8, 0.8))
    for zz in (z - 0.04, z + 0.55): W.box((a + b) / 2, zz + 0.02, 0.0, b - a, 0.07, 0.05, BEAM, skip="Y")
    u = a + 0.4
    while u < b - 0.3:
        k.sw([W.P(u - 0.2, z + 0.275, 0.02), W.P(u, z + 0.08, 0.02), W.P(u + 0.2, z + 0.275, 0.02), W.P(u, z + 0.47, 0.02)], c2, (0.85, 0.85, 0.85))
        k.sw([W.P(u - 0.07, z + 0.275, 0.024), W.P(u, z + 0.2, 0.024), W.P(u + 0.07, z + 0.275, 0.024), W.P(u, z + 0.35, 0.024)], c1)
        u += 0.62

def dress_wall(k, side, rect, z, top, busy=(), doors=(), mode="hang", seed=0, size=(2.4, 3.2), at=2.0, wain=True):
    """busy: stretches (world coordinates along the wall) where no picture may hang; doors: also no panelling"""
    W = G["face"](k, side, rect)
    cv = lambda c: G["uof"](side, rect, c)
    iv = lambda l: sorted((min(cv(a), cv(b)), max(cv(a), cv(b))) for a, b in l)
    def cut(runs, holes):
        for a, b in holes: runs = [r for p, q in runs for r in ((p, min(q, a)), (max(p, b), q)) if r[1] - r[0] > 0.3]
        return runs
    runs = cut([(0.02, W.L - 0.02)], iv(doors))
    if wain: panelling(k, W, z, runs)
    if top - z > 5.6:
        for a, b in cut(list(runs), [(p, q) for p, q in iv(doors)]):
            frieze(k, W, top - 1.5, a, b, *(("dred", "gold") if seed % 2 == 0 else ("navy", "amber")))
    n = max(1, round(W.L / 6.4)); step = W.L / n
    for i in range(n + 1):      # pilasters with brackets under the beams
        u = min(W.L - 0.25, max(0.25, i * step))
        if any(a - 0.3 < u < b + 0.3 for a, b in iv(doors)) or any(a - 0.2 < u < b + 0.2 for a, b in iv(busy)): continue
        W.box(u, (z + top) / 2 - 0.3, 0.0, 0.42, top - z - 0.6, 0.16, DRESSED, STONE, skip="Yz")
        W.box(u, z + 0.25, 0.0, 0.6, 0.5, 0.24, DRESSED, STONE, skip="Yz"); W.box(u, top - 0.75, 0.0, 0.62, 0.3, 0.3, DRESSED, STONE, skip="Y")
        W.box(u, top - 0.45, 0.0, 0.3, 0.32, 0.55, BEAM, skip="Y")
    for i in range(n):
        u = (i + 0.5) * step; w, h = size; w = min(w, step - 1.2)
        if w < 0.8 or any(a - w / 2 - 0.1 < u < b + w / 2 + 0.1 for a, b in iv(busy) + iv(doors)): continue
        m = seed * 3 + i; field, edge = FIELDS[m % len(FIELDS)]
        if mode == "arms" and i % 2 == 0: shield(k, W, u, z + at + 1.0, field, edge)
        else: tapestry2(k, W, u, z + at, w, h, m, field, edge)

# ---------------------------------------------------------------- things
def chair(k, H, x, y, z, face, col="dred"):
    """a high-backed chair looking to face = (dx, dy)"""
    fx, fy = face
    block(k, x - 0.32, y - 0.32, z + 0.46, x + 0.32, y + 0.32, z + 0.56, PLANK, (0.7, 0.48, 0.32)); block(k, x - 0.26, y - 0.26, z + 0.56, x + 0.26, y + 0.26, z + 0.62, SWATCH, sw=col, skip="z")
    for dx in (-0.27, 0.27):
        for dy in (-0.27, 0.27): block(k, x + dx - 0.04, y + dy - 0.04, z, x + dx + 0.04, y + dy + 0.04, z + 0.46, BEAM, skip="zZ")
    bx, by = x - fx * 0.3, y - fy * 0.3; hw = (0.3 if fy else 0.05, 0.3 if fx else 0.05)
    block(k, bx - hw[0], by - hw[1], z + 0.56, bx + hw[0], by + hw[1], z + 1.5, PLANK, (0.62, 0.42, 0.3))
    H.box(x - 0.34, y - 0.34, z, x + 0.34, y + 0.34, z + 0.62)

def tableware(k, x0, x1, y0, y1, z, seed):
    R = random.Random(seed); along = x1 - x0 > y1 - y0; L = (x1 - x0) if along else (y1 - y0); n = int(L / 0.7)
    for i in range(n):
        t = (i + 0.5) / n
        for s in (-0.3, 0.3):
            x, y = (x0 + L * t, (y0 + y1) / 2 + s * (y1 - y0) * 0.9) if along else ((x0 + x1) / 2 + s * (x1 - x0) * 0.9, y0 + L * t)
            plate(k, x, y, z + 0.012, 0.15, "cream" if (i + seed) % 3 else "grey"); plate(k, x, y, z + 0.016, 0.085, ("brown", "tan", "dred", "green")[R.randrange(4)])
            lathe(k, x + 0.2, y + 0.1, z, [(0.04, 0.0), (0.028, 0.07), (0.06, 0.16), (0.0, 0.14)], 5, sw="grey" if i % 2 else "gold")
        cx, cy = (x0 + L * t, (y0 + y1) / 2) if along else ((x0 + x1) / 2, y0 + L * t)
        r = (i + seed) % 5
        if r == 0: lathe(k, cx, cy, z, [(0.2, 0.0), (0.24, 0.04), (0.1, 0.05), (0.16, 0.1), (0.14, 0.2), (0.0, 0.24)], 8, sw="brown")
        elif r == 1: loaf(k, (cx, cy, z), i)
        elif r == 2: jug(k, cx, cy, z, ("terra", "cream", "brown")[i % 3])
        elif r == 3: candle(k, cx, cy, z)
        else:
            for j in range(6): lathe(k, cx + R.uniform(-0.14, 0.14), cy + R.uniform(-0.14, 0.14), z, [(0.04, 0.0), (0.065, 0.06), (0.0, 0.12)], 5, sw=("red", "amber", "green", "purple")[R.randrange(4)])

def long_table(k, H, x, y, z, L, along="y", seed=1, seats=True):
    w = 1.3
    hx, hy = (w / 2, L / 2) if along == "y" else (L / 2, w / 2)
    block(k, x - hx, y - hy, z + 0.74, x + hx, y + hy, z + 0.84, PLANK, (1.05, 0.85, 0.66))
    for a in (-1, 1):
        for b in (-1, 0, 1):
            px, py = (x + a * (hx - 0.12), y + b * (hy - 0.25)) if along == "y" else (x + b * (hx - 0.25), y + a * (hy - 0.12))
            block(k, px - 0.07, py - 0.07, z, px + 0.07, py + 0.07, z + 0.74, BEAM, skip="zZ")
    H.box(x - hx, y - hy, z, x + hx, y + hy, z + 0.84)
    if seats:
        for a in (-1, 1):
            if along == "y": block(k, x + a * 1.0 - 0.2, y - hy + 0.1, z + 0.42, x + a * 1.0 + 0.2, y + hy - 0.1, z + 0.5, PLANK, (0.9, 0.72, 0.55)); H.box(x + a * 1.0 - 0.2, y - hy + 0.1, z, x + a * 1.0 + 0.2, y + hy - 0.1, z + 0.5)
            else: block(k, x - hx + 0.1, y + a * 1.0 - 0.2, z + 0.42, x + hx - 0.1, y + a * 1.0 + 0.2, z + 0.5, PLANK, (0.9, 0.72, 0.55)); H.box(x - hx + 0.1, y + a * 1.0 - 0.2, z, x + hx - 0.1, y + a * 1.0 + 0.2, z + 0.5)
            for b in (-1, 1):
                px, py = (x + a * 1.0, y + b * (hy - 0.5)) if along == "y" else (x + b * (hx - 0.5), y + a * 1.0)
                block(k, px - 0.12, py - 0.05, z, px + 0.12, py + 0.05, z + 0.42, BEAM, skip="zZ")
    tableware(k, x - hx, x + hx, y - hy, y + hy, z + 0.84, seed)

def straw(k, x, y, z, r, seed):
    R = random.Random(seed)
    for i in range(int(r * r * 38)):
        a = R.uniform(0, 6.283); d = r * R.random() ** 0.5; px, py = x + math.cos(a) * d, y + math.sin(a) * d; t = R.uniform(0, 3.14); L = R.uniform(0.15, 0.4)
        dx, dy = math.cos(t) * L, math.sin(t) * L; k.sw([V((px - dx, py - dy, z + 0.01 + 0.002 * (i % 5))), V((px + dx, py + dy, z + 0.012 + 0.002 * (i % 5))), V((px - dy * 0.08, py + dx * 0.08, z + 0.014 + 0.002 * (i % 5)))], "amber" if i % 3 else "tan", (0.75, 0.72, 0.6))

def brazier(k, H, x, y, z): G["brazier"](k, H, x, y, z)

def cauldron(k, H, x, y, z):
    for i in range(3):
        a = 2.094 * i; k.tube((x + math.cos(a) * 0.8, y + math.sin(a) * 0.8, z), (x, y, z + 1.6), 0.035, 0.035, 5, IRON, (0.35, 0.35, 0.4))
    k.tube((x, y, z + 1.6), (x, y, z + 1.05), 0.012, 0.012, 3, IRON, cap=False)
    lathe(k, x, y, z + 0.4, [(0.2, 0.0), (0.46, 0.18), (0.5, 0.4), (0.4, 0.58), (0.45, 0.64), (0.36, 0.62), (0.0, 0.56)], 12, IRON, (0.3, 0.3, 0.34))
    for i in range(5): k.sw([V((x - 0.3 + i * 0.13, y - 0.1, z + 0.02)), V((x - 0.18 + i * 0.13, y, z + 0.02)), V((x - 0.24 + i * 0.13, y - 0.05, z + 0.3 + 0.1 * (i % 2)))], "orange" if i % 2 else "lit")
    H.box(x - 0.6, y - 0.6, z, x + 0.6, y + 0.6, z + 1.2)

def spit(k, H, x, y, z):
    for dx in (-1.1, 1.1): k.tube((x + dx, y, z), (x + dx, y, z + 1.1), 0.05, 0.05, 6, IRON)
    k.tube((x - 1.3, y, z + 1.1), (x + 1.3, y, z + 1.1), 0.025, 0.025, 5, IRON)
    for i, r in enumerate((0.16, 0.28, 0.3, 0.2)): lathe(k, x - 0.45 + i * 0.3, y, z + 1.1 - r, [(0.05, 0.0), (r, r * 0.5), (r, r * 1.5), (0.05, r * 2)], 8, sw="brown")
    flat(k, x - 0.9, x + 0.9, y - 0.35, y + 0.35, z + 0.02, "black")
    for i in range(9): k.sw([V((x - 0.8 + i * 0.2, y, z + 0.03)), V((x - 0.62 + i * 0.2, y, z + 0.03)), V((x - 0.71 + i * 0.2, y, z + 0.3 + 0.12 * (i % 3)))], "orange" if i % 2 else "lit")
    H.box(x - 1.3, y - 0.4, z, x + 1.3, y + 0.4, z + 1.3)

def pan(k, W, u, z, r):
    for rr, name, o in ((r, "tan", 0.1), (r * 0.78, "amber", 0.12)):
        k.sw([W.P(u + math.cos(6.283 * i / 10) * rr, z + math.sin(6.283 * i / 10) * rr, o) for i in range(10)], name)
    k.tube(W.P(u, z - r, 0.09), W.P(u, z - r - r * 1.4, 0.09), 0.025, 0.02, 4, SWATCH, sw="brown")

def shelfrow(k, H, W, u0, u1, z, seed, levels=4):
    R = random.Random(seed)
    for u in (u0, (u0 + u1) / 2, u1): W.box(u, z + levels * 0.28 + 0.1, 0.0, 0.08, levels * 0.56 + 0.2, 0.42, BEAM, skip="Y")
    for i in range(levels):
        zz = z + 0.3 + i * 0.56; W.box((u0 + u1) / 2, zz, 0.0, u1 - u0, 0.05, 0.42, PLANK, skip="Y")
        u = u0 + 0.22
        while u < u1 - 0.2:
            p = W.P(u, zz + 0.025, 0.22); r = R.randrange(4)
            if r == 0: lathe(k, p.x, p.y, p.z, [(0.1, 0.0), (0.15, 0.14), (0.08, 0.28), (0.1, 0.32), (0.0, 0.31)], 6, sw=("brown", "tan", "cream", "terra")[R.randrange(4)])
            elif r == 1: lathe(k, p.x, p.y, p.z, [(0.11, 0.0), (0.17, 0.1), (0.0, 0.09)], 6, sw="terra")
            elif r == 2: lathe(k, p.x, p.y, p.z, [(0.15, 0.0), (0.15, 0.13), (0.0, 0.16)], 8, sw="amber")
            else: W.box(u, zz + 0.15, 0.08, 0.24, 0.26, 0.24, SWATCH, sw=("sack", "paper", "olive")[R.randrange(3)], skip="Y")
            u += 0.38
    a, b = W.P(u0, z, 0.0), W.P(u1, z, 0.45); H.box(min(a.x, b.x), min(a.y, b.y), z, max(a.x, b.x), max(a.y, b.y), z + levels * 0.56)

def oven(k, H, x, y, z):
    lathe(k, x, y, z + 0.8, [(1.25, 0.0), (1.2, 0.45), (0.95, 0.85), (0.55, 1.1), (0.0, 1.2)], 12, BRICK, (0.95, 0.85, 0.75))
    block(k, x - 1.3, y - 1.3, z, x + 1.3, y + 1.3, z + 0.8, DRESSED, STONE, skip="z")
    flat(k, x - 1.262, x - 1.255, y - 0.4, y + 0.4, z + 0.85, "black")
    k.sw([V((x - 1.27, y + 0.45, z + 0.82)), V((x - 1.27, y - 0.45, z + 0.82)), V((x - 1.2, y - 0.3, z + 1.35)), V((x - 1.2, y + 0.3, z + 1.35))], "black")
    for i in range(4): k.sw([V((x - 1.28, y + 0.3 - i * 0.18, z + 0.84)), V((x - 1.28, y + 0.14 - i * 0.18, z + 0.84)), V((x - 1.27, y + 0.22 - i * 0.18, z + 1.05 + 0.08 * (i % 2)))], "orange")
    lathe(k, x, y, z + 2.0, [(0.3, 0.0), (0.25, 2.0), (0.32, 2.05)], 8, BRICK, (0.85, 0.75, 0.68))
    for i in range(5): loaf(k, (x - 2.0, y - 0.8 + i * 0.4, z + 0.86), i)
    block(k, x - 2.3, y - 1.1, z + 0.75, x - 1.7, y + 1.1, z + 0.85, PLANK);
    for yy in (y - 1.0, y + 1.0): block(k, x - 2.25, yy - 0.06, z, x - 1.75, yy + 0.06, z + 0.75, BEAM, skip="zZ")
    H.box(x - 2.3, y - 1.3, z, x + 1.3, y + 1.3, z + 2.0)

def well(k, H, x, y, z):
    lathe(k, x, y, z, [(1.0, 0.0), (1.0, 0.8), (1.1, 0.82), (1.1, 0.96), (0.78, 0.96), (0.78, 0.5)], 14, DRESSED, STONE)
    plate(k, x, y, z + 0.52, 0.78, "night", 14)
    for dx in (-0.98, 0.98): k.tube((x + dx, y, z + 0.9), (x + dx, y, z + 2.4), 0.07, 0.07, 6, BEAM)
    k.tube((x - 1.1, y, z + 2.4), (x + 1.1, y, z + 2.4), 0.08, 0.08, 8, BEAM); k.tube((x, y, z + 2.35), (x, y, z + 1.45), 0.012, 0.012, 3, SWATCH, sw="sack", cap=False)
    lathe(k, x, y, z + 1.1, [(0.18, 0.0), (0.24, 0.36), (0.0, 0.34)], 8, PLANK, (0.8, 0.65, 0.5))
    H.box(x - 1.15, y - 1.15, z, x + 1.15, y + 1.15, z + 1.0)

def armour(k, H, x, y, z, face, col="dred"):
    fx, fy = face; side = (abs(fy), abs(fx))
    block(k, x - 0.32, y - 0.32, z, x + 0.32, y + 0.32, z + 0.08, BEAM, skip="z")
    for s in (-0.13, 0.13): lathe(k, x + side[0] * s, y + side[1] * s, z + 0.08, [(0.09, 0.0), (0.07, 0.4), (0.09, 0.45), (0.11, 0.85)], 6, IRON, (0.8, 0.8, 0.86))
    lathe(k, x, y, z + 0.93, [(0.2, 0.0), (0.18, 0.2), (0.3, 0.55), (0.27, 0.68), (0.08, 0.72)], 8, IRON, (0.9, 0.9, 0.96))
    for s in (-0.34, 0.34): lathe(k, x + side[0] * s, y + side[1] * s, z + 0.95, [(0.05, 0.0), (0.06, 0.55), (0.12, 0.62), (0.0, 0.72)], 6, IRON, (0.8, 0.8, 0.86))
    lathe(k, x, y, z + 1.65, [(0.1, 0.0), (0.16, 0.08), (0.15, 0.22), (0.05, 0.33), (0.0, 0.34)], 8, IRON, (1.0, 1.0, 1.06))
    flat(k, x - 0.02, x + 0.02, y - 0.02, y + 0.02, z + 2.0, col)
    for i in range(4): k.sw([V((x, y, z + 1.95)), V((x - fx * (0.1 + 0.07 * i), y - fy * (0.1 + 0.07 * i), z + 2.12 - 0.05 * i)), V((x - fx * 0.05 * i, y - fy * 0.05 * i, z + 2.2 - 0.04 * i))], col)
    a = (x + fx * 0.34, y + fy * 0.34)
    for r, name, o in ((0.34, "dgrey", 0.0), (0.28, col, 0.012)):
        pts = [V((a[0] + side[0] * r * math.cos(t) + fx * o, a[1] + side[1] * r * math.cos(t) + fy * o, z + 1.15 + r * math.sin(t))) for t in (6.283 * i / 8 for i in range(8))]
        k.sw(pts, name); k.sw(pts[::-1], name)
    H.box(x - 0.4, y - 0.4, z, x + 0.4, y + 0.4, z + 2.1)

def dice(k, H, x, y, z):
    table(k, H, x, y, z, 1.4, 1.4)
    R = random.Random(int(x * 3))
    for i in range(5):
        px, py = x + R.uniform(-0.3, 0.3), y + R.uniform(-0.3, 0.3); block(k, px - 0.04, py - 0.04, z + 0.8, px + 0.04, py + 0.04, z + 0.88, SWATCH, sw="white", skip="z"); plate(k, px, py, z + 0.882, 0.012, "black", 4)
    for i in range(22): plate(k, x + R.uniform(-0.55, 0.55), y + R.uniform(-0.55, 0.55), z + 0.803 + 0.001 * (i % 4), 0.045, "gold", 6)
    for dx, dy in ((-1.15, 0), (1.15, 0), (0, -1.15), (0, 1.15)): chair(k, H, x + dx, y + dy, z, (-dx / 1.15, -dy / 1.15), "brown")

def ladder(k, x, y, z, top, fx, fy):
    """leaning from (x, y) against a case that stands towards (fx, fy)"""
    side = (abs(fy) * 0.28, abs(fx) * 0.28)
    for s in (-1, 1): k.tube((x + s * side[0], y + s * side[1], z), (x + fx * 1.3 + s * side[0], y + fy * 1.3 + s * side[1], top), 0.04, 0.04, 5, BEAM)
    n = int((top - z) / 0.36)
    for i in range(1, n):
        t = i / n; c = (x + fx * 1.3 * t, y + fy * 1.3 * t, z + (top - z) * t)
        k.tube((c[0] - side[0], c[1] - side[1], c[2]), (c[0] + side[0], c[1] + side[1], c[2]), 0.025, 0.025, 4, BEAM, cap=False)

def bookwall(k, W, u0, u1, z0, z1, seed):
    R = random.Random(seed); cols = ("dred", "navy", "dgreen", "brown", "tan", "purple", "teal")
    n = max(1, round((u1 - u0) / 1.6)); step = (u1 - u0) / n
    for i in range(n + 1): W.box(u0 + i * step, (z0 + z1) / 2, 0.0, 0.1, z1 - z0, 0.46, BEAM, skip="Y")
    zz = z0
    while zz < z1 - 0.5:
        W.box((u0 + u1) / 2, zz + 0.03, 0.0, u1 - u0, 0.06, 0.44, PLANK, skip="Y")
        u = u0 + 0.1
        while u < u1 - 0.12:
            w = R.uniform(0.09, 0.17); h = R.uniform(0.3, 0.5); c = cols[R.randrange(7)]
            if R.random() > 0.06:
                k.sw([W.P(u, zz + 0.06, 0.34), W.P(u + w - 0.012, zz + 0.06, 0.34), W.P(u + w - 0.012, zz + 0.06 + h, 0.34), W.P(u, zz + 0.06 + h, 0.34)], c, (0.85, 0.85, 0.85))
                k.sw([W.P(u, zz + 0.06 + h * 0.78, 0.345), W.P(u + w - 0.012, zz + 0.06 + h * 0.78, 0.345), W.P(u + w - 0.012, zz + 0.09 + h * 0.78, 0.345), W.P(u, zz + 0.09 + h * 0.78, 0.345)], "gold")
            u += w
        zz += 0.6
    W.box((u0 + u1) / 2, z1 + 0.08, 0.0, u1 - u0 + 0.2, 0.16, 0.54, BEAM, skip="Y")

def desk(k, H, x, y, z, face):
    fx = face
    block(k, x - 0.5, y - 0.65, z + 0.82, x + 0.5, y + 0.65, z + 0.9, PLANK, (0.9, 0.7, 0.52))
    k.quad((x - 0.4, y - 0.55, z + 0.91), (x + 0.4, y - 0.55, z + 0.91 + 0.0), (x + 0.4, y + 0.55, z + 0.91), (x - 0.4, y + 0.55, z + 0.91), PLANK, (0.7, 0.52, 0.38))
    for s in (-0.55, 0.55): block(k, x - 0.4, y + s - 0.05, z, x + 0.4, y + s + 0.05, z + 0.82, BEAM, skip="zZ")
    for dy in (-0.24, 0.02): flat(k, x - 0.24, x + 0.24, y + dy, y + dy + 0.24, z + 0.93, "paper")
    for i in range(5): flat(k, x - 0.18, x + 0.18, y - 0.2 + i * 0.09, y - 0.185 + i * 0.09, z + 0.933, "dbrown")
    candle(k, x + 0.3, y + 0.45, z + 0.9); lathe(k, x - 0.3, y + 0.4, z + 0.9, [(0.07, 0.0), (0.08, 0.1), (0.03, 0.14), (0.0, 0.13)], 6, sw="night")
    chair(k, H, x - fx * 0.95, y, z, (fx, 0), "dgreen"); H.box(x - 0.5, y - 0.65, z, x + 0.5, y + 0.65, z + 0.9)

def globe(k, H, x, y, z):
    block(k, x - 0.35, y - 0.35, z, x + 0.35, y + 0.35, z + 0.1, BEAM, skip="z"); lathe(k, x, y, z + 0.1, [(0.1, 0.0), (0.06, 0.6), (0.14, 0.75)], 8, BEAM)
    r = 0.55; c = z + 1.45
    for j in range(8):
        a0, a1 = -1.5708 + j * 0.3927, -1.5708 + (j + 1) * 0.3927
        for i in range(12):
            b0, b1 = i * 0.5236, (i + 1) * 0.5236
            q = [V((x + r * math.cos(a) * math.cos(b), y + r * math.cos(a) * math.sin(b), c + r * math.sin(a))) for a, b in ((a0, b0), (a0, b1), (a1, b1), (a1, b0))]
            k.sw(q, "tan" if (i * 7 + j * 3) % 5 < 2 else "blue", (0.9, 0.9, 0.9))
    for i in range(20):
        a, b = 6.283 * i / 20, 6.283 * (i + 1) / 20
        k.tube((x + 0.62 * math.cos(a), y, c + 0.62 * math.sin(a)), (x + 0.62 * math.cos(b), y, c + 0.62 * math.sin(b)), 0.022, 0.022, 4, SWATCH, sw="gold", cap=False)
    H.box(x - 0.6, y - 0.6, z, x + 0.6, y + 0.6, z + 2.0)

def maptable(k, H, x, y, z):
    table(k, H, x, y, z, 2.6, 1.7)
    flat(k, x - 1.1, x + 1.1, y - 0.7, y + 0.7, z + 0.805, "paper")
    R = random.Random(4); pts = [(x - 0.8 + 0.16 * i, y + 0.35 * math.sin(i * 0.9) + R.uniform(-0.1, 0.1)) for i in range(11)]
    for (a, b), (c, d) in zip(pts, pts[1:]): k.sw([V((a, b, z + 0.808)), V((c, d, z + 0.808)), V((c, d + 0.03, z + 0.808)), V((a, b + 0.03, z + 0.808))], "blue")
    for i in range(14):
        px, py = x + R.uniform(-0.95, 0.95), y + R.uniform(-0.55, 0.55); k.sw([V((px - 0.07, py, z + 0.81)), V((px + 0.07, py, z + 0.81)), V((px, py + 0.09, z + 0.81))], "olive" if i % 3 else "dred")

def screen(k, H, x0, y0, x1, y1, z, col="paper", n=4, h=2.1):
    """a folding screen from (x0, y0) to (x1, y1)"""
    d = V((x1 - x0, y1 - y0, 0)); nn = V((-d.y, d.x, 0)).normalized()
    for i in range(n):
        a = V((x0, y0, z + 0.12)) + d * (i / n) + nn * (0.14 * (i % 2)); b = V((x0, y0, z + 0.12)) + d * ((i + 1) / n) + nn * (0.14 * ((i + 1) % 2))
        q = [a, b, b + Z * h, a + Z * h]
        k.sw(q, col, (0.85, 0.85, 0.85)); k.sw([p - nn * 0.01 for p in q[::-1]], col, (0.75, 0.75, 0.75))
        for p, r in ((q[0], q[3]), (q[1], q[2]), (q[0], q[1]), (q[3], q[2])): k.tube(p, r, 0.035, 0.035, 4, BEAM)
        m = (a + b) / 2 + Z * h * 0.55
        k.sw([m - d.normalized() * 0.3, m - Z * 0.45, m + d.normalized() * 0.3, m + Z * 0.45], "dred" if i % 2 else "dgreen");
    H.box(min(x0, x1) - 0.12, min(y0, y1) - 0.12, z, max(x0, x1) + 0.12, max(y0, y1) + 0.12, z + h)

def curtain(k, x0, x1, y, z, top, col):
    """hangs across at y from x0 to x1, in folds, seen from both sides"""
    k.tube((x0 - 0.15, y, top), (x1 + 0.15, y, top), 0.05, 0.05, 6, BEAM)
    n = max(2, int((x1 - x0) / 0.22))
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; ya, yb = y + 0.12 * (i % 2), y + 0.12 * ((i + 1) % 2)
        q = [V((a, ya, z + 0.05)), V((b, yb, z + 0.05)), V((b, yb, top - 0.03)), V((a, ya, top - 0.03))]
        t = 0.9 if i % 2 else 0.68
        k.sw(q, col, (t, t, t)); k.sw([p + V((0, 0.012, 0)) for p in q[::-1]], col, (t * 0.85,) * 3)
    for p in (x0, x1): k.tube((p, y, z), (p, y, top), 0.06, 0.06, 6, BEAM)

def window_dress(k, H, W, u, z, sill, col):
    """curtains drawn back at both sides and a seat with a cushion under the window"""
    k.tube(W.P(u - 1.5, sill + 3.55, 0.22), W.P(u + 1.5, sill + 3.55, 0.22), 0.04, 0.04, 6, SWATCH, sw="gold")
    for s in (-1, 1):
        for i in range(4):
            a, b = u + s * (0.82 + i * 0.13), u + s * (0.82 + (i + 1) * 0.13); o = 0.18 + 0.08 * (i % 2); o2 = 0.18 + 0.08 * ((i + 1) % 2); t = 0.9 if i % 2 else 0.7
            lo, hi = sorted((a, b)); ol, oh = (o, o2) if a < b else (o2, o)
            k.sw([W.P(lo, z + 0.05, ol), W.P(hi, z + 0.05, oh), W.P(hi, sill + 3.5, oh), W.P(lo, sill + 3.5, ol)], col, (t, t, t))
    W.box(u, z + 0.25, 0.0, 1.7, 0.5, 0.6, PLANK, (0.7, 0.52, 0.38), skip="Y"); W.box(u, z + 0.56, 0.02, 1.5, 0.12, 0.52, SWATCH, sw=col, skip="Y")

def tub(k, H, x, y, z):
    lathe(k, x, y, z + 0.1, [(0.85, 0.0), (1.05, 0.75), (1.1, 0.8), (0.95, 0.8), (0.9, 0.62)], 14, PLANK, (0.85, 0.65, 0.48))
    plate(k, x, y, z + 0.72, 0.92, "teal", 14)
    for hh in (0.25, 0.65):
        for i in range(14):
            a, b = 6.283 * i / 14, 6.283 * (i + 1) / 14; r = 0.87 + 0.27 * hh
            k.tube((x + r * math.cos(a), y + r * math.sin(a), z + hh), (x + r * math.cos(b), y + r * math.sin(b), z + hh), 0.022, 0.022, 4, IRON, cap=False)
    jug(k, x - 1.5, y, z, "cream", 1.4); block(k, x - 1.75, y + 0.5, z, x - 1.3, y + 0.95, z + 0.5, BEAM, skip="z")
    for i, c in enumerate(("linen", "cream", "linen")): block(k, x - 1.72, y + 0.53, z + 0.5 + i * 0.07, x - 1.33, y + 0.92, z + 0.57 + i * 0.07, SWATCH, sw=c, skip="z")
    H.box(x - 1.8, y - 1.15, z, x + 1.15, y + 1.15, z + 0.9)

def wardrobe(k, H, x, y, z, w=2.2):
    block(k, x - w / 2, y - 0.4, z, x + w / 2, y + 0.4, z + 2.5, PLANK, (0.66, 0.46, 0.32), skip="z"); block(k, x - w / 2 - 0.08, y - 0.48, z + 2.5, x + w / 2 + 0.08, y + 0.48, z + 2.66, BEAM)
    for yy in (y - 0.42, y + 0.42):
        for dx in (-w / 4, w / 4):
            block(k, x + dx - w / 4 + 0.1, yy - 0.015, z + 0.2, x + dx + w / 4 - 0.1, yy + 0.015, z + 2.35, PLANK, (0.55, 0.38, 0.27))
            block(k, x + dx * 0.15 - 0.03, yy - 0.04, z + 1.25, x + dx * 0.15 + 0.03, yy + 0.04, z + 1.35, SWATCH, sw="gold")
    H.box(x - w / 2, y - 0.45, z, x + w / 2, y + 0.45, z + 2.6)

def mirror(k, H, x, y, z):
    table(k, H, x, y, z, 1.4, 0.7)
    for s in (-0.35, 0.35): k.tube((x + s, y + 0.2, z + 0.8), (x + s, y + 0.2, z + 1.7), 0.03, 0.03, 5, BEAM)
    for f, yy in ((1, y + 0.18), (-1, y + 0.22)):
        for r, name, o in ((0.36, "gold", 0.0), (0.3, "grey", 0.006)):
            pts = [V((x + r * 0.8 * math.cos(6.283 * i / 12), yy - f * o, z + 1.35 + r * math.sin(6.283 * i / 12))) for i in range(12)]
            k.sw(pts if f > 0 else pts[::-1], name)
    for i, c in enumerate(("teal", "amber", "dred", "cream")): lathe(k, x - 0.45 + i * 0.28, y - 0.1, z + 0.8, [(0.05, 0.0), (0.08, 0.07), (0.02, 0.14), (0.03, 0.18), (0.0, 0.17)], 6, sw=c)
    chair(k, H, x, y - 0.85, z, (0, 1), "purple")

def side_table(k, H, x, y, z):
    table(k, H, x, y, z, 1.1, 1.1); jug(k, x - 0.2, y, z + 0.8, "cream"); candle(k, x + 0.25, y + 0.1, z + 0.8)
    lathe(k, x + 0.1, y - 0.25, z + 0.8, [(0.1, 0.0), (0.2, 0.08), (0.0, 0.07)], 8, sw="gold")
    for i in range(5): lathe(k, x + 0.04 + 0.05 * (i % 3), y - 0.3 + 0.04 * i, z + 0.86, [(0.04, 0.0), (0.055, 0.05), (0.0, 0.1)], 5, sw="red" if i % 2 else "purple")

def lamps(k, H, prefix, start, spots, z, top):
    for i, (x, y) in enumerate(spots):
        G["chandelier"](k, x, y, z + 4.9, top, 0.8)
        k.empties["light_lamp_%s%d" % (prefix, start + i)] = (x, y, z + 4.5)

def rack(k, H, x, y, z, L=3.0, col="dred"):
    """a standing rack along y: spears in a row, shields hung at both sides, swords leaning"""
    for e in (-L / 2, L / 2):
        block(k, x - 0.45, y + e - 0.07, z, x + 0.45, y + e + 0.07, z + 0.14, BEAM, skip="z"); block(k, x - 0.07, y + e - 0.07, z + 0.14, x + 0.07, y + e + 0.07, z + 1.6, BEAM, skip="z")
    for h_ in (0.45, 1.5): block(k, x - 0.1, y - L / 2, z + h_, x + 0.1, y + L / 2, z + h_ + 0.1, PLANK, (0.8, 0.6, 0.45))
    n = int(L / 0.28)
    for i in range(n):
        yy = y - L / 2 + 0.22 + i * (L - 0.44) / max(1, n - 1)
        k.tube((x + 0.14, yy, z + 0.02), (x + 0.12, yy, z + 2.3), 0.022, 0.022, 4, BEAM)
        lathe(k, x + 0.12, yy, z + 2.3, [(0.02, 0.0), (0.055, 0.07), (0.0, 0.3)], 4, IRON)
        if i % 2 == 0:
            k.tube((x - 0.3, yy, z + 0.04), (x - 0.13, yy, z + 0.95), 0.028, 0.014, 4, IRON, (1.1, 1.1, 1.15))
            k.tube((x - 0.17, yy - 0.12, z + 0.76), (x - 0.17, yy + 0.12, z + 0.76), 0.022, 0.022, 4, SWATCH, sw="gold")
    for i, yy in enumerate((y - L / 3, y, y + L / 3)):
        for r, name, o in ((0.34, "dgrey", 0.16), (0.28, col, 0.175), (0.09, "gold", 0.19)):
            k.sw([V((x + o, yy + r * math.cos(6.283 * j / 10), z + 0.75 + r * math.sin(6.283 * j / 10))) for j in range(10)], name)
    H.box(x - 0.45, y - L / 2 - 0.1, z, x + 0.45, y + L / 2 + 0.1, z + 1.7)

# ---------------------------------------------------------------- room by room
def throne_hall(k, H):
    z = 0.98; r = (-46.8, 30.0, 20.4, 55.2); dx = -2.8
    inlay(k, (r[0], dx - 2.6, r[2], r[3]), z, 3.4, "dred", "cream"); inlay(k, (dx + 2.6, r[1], r[2], r[3]), z, 3.4, "dred", "cream")
    dress_wall(k, "F", r, z, 8.4, busy=[(-9.8, 4.2), (-39.4, -36.6), (-29.4, -26.6), (12.6, 15.4), (21.6, 24.4)], doors=[(-10.0, 4.4)], seed=1, at=2.2)
    dress_wall(k, "B", r, z, 8.4, busy=[(-12.0, 6.4)], mode="arms", seed=2, at=2.2)
    dress_wall(k, "L", r, z, 8.4, busy=[(23.6, 29.4), (31.2, 45.0), (46.2, 51.8)], doors=[(31.2, 34.6)], seed=3, at=2.2)
    dress_wall(k, "R", r, z, 12.4, busy=[(24.8, 45.2)], doors=[(25.0, 45.0)], mode="arms", seed=4, at=2.2)
    for i, x in enumerate((dx - 19.0, dx + 19.0)):
        for j, y in enumerate((30.0, 42.0)):
            long_table(k, H, x, y, z, 7.6, "y", seed=i * 2 + j)
            straw(k, x, y - 3.0, z, 1.6, i * 7 + j)
    for x in (dx - 13.0, dx + 13.0):
        for y in (32.5, 42.5): brazier(k, H, x, y, z)
    for x, y in ((dx - 7.0, 35.0), (dx + 7.0, 35.0), (-40.0, 24.0), (26.0, 24.0)): straw(k, x, y, z, 1.4, int(x + y))
    for s in (-1, 1):      # the side seats of the high place
        for i in range(3): chair(k, H, dx + s * (5.0 + i * 1.1), 53.6, z, (0, -1), "navy")
        long_table(k, H, dx + s * 6.1, 51.9, z, 3.2, "x", seed=9 + s, seats=False)
        armour(k, H, dx + s * 3.9, 49.6, z, (0, -1))
    for x in (-42.0, -32.0, 20.0, 27.0): armour(k, H, x, 54.2, z, (0, -1), "navy")

def porch(k, H):
    z = 0.98; r = (-10.4, 4.8, 8.89, 19.6)
    dress_wall(k, "L", r, z, 10.6, busy=[(10.8, 15.8)], seed=5); dress_wall(k, "R", r, z, 10.6, busy=[(10.8, 15.8)], seed=6)
    inlay(k, (r[0], r[1], r[2], r[3]), z, 2.6, "dgrey", "cream")
    for x in (-8.8, 3.2): armour(k, H, x, 18.4, z, (0, -1))

def kitchen(k, H):
    z = 0.98; r = (30.8, 52.4, 23.2, 46.8); top = 10.8; W = lambda s: G["face"](k, s, r)
    dress_wall(k, "F", r, z, top, busy=[(33.0, 47.0)], seed=7, mode="arms")
    dress_wall(k, "B", r, z, top, busy=[(31.2, 50.4)], seed=8, wain=False)
    dress_wall(k, "R", r, z, top, busy=[(23.4, 33.0), (33.0, 45.0)], doors=[(32.8, 44.4)], seed=9)
    inlay(k, r, z, 3.0, "brown", "tan")
    for x, n in ((34.0, 0), (47.6, 1)):
        G["great_hearth"](k, H, W("B"), G["uof"]("B", r, x), z, banner_=False)
        cauldron(k, H, x, 43.9, z) if n == 0 else spit(k, H, x, 43.9, z)
    cauldron(k, H, 41.0, 44.2, z)
    for x, y, L, s in ((34.2, 36.0, 5.0, 1), (46.6, 35.5, 5.0, 2)): long_table(k, H, x, y, z, L, "y", seed=s, seats=False)
    oven(k, H, 51.0, 26.6, z); well(k, H, 45.8, 26.2, z)
    for i in range(10): pan(k, W("F"), G["uof"]("F", r, 34.2 + i * 1.3), z + 3.3 + 0.2 * (i % 2), 0.28 + 0.07 * (i % 3))
    for x in (34.0, 47.6):
        for s in (-1, 1): pan(k, W("B"), G["uof"]("B", r, x + s * 3.2), z + 2.6, 0.3)
    shelfrow(k, H, W("R"), G["uof"]("R", r, 31.6), G["uof"]("R", r, 28.4), z, 3)
    for i in range(4): barrel(k, 31.6, 45.6 - i * 0.0 if False else 24.4 + i * 1.0, z) if False else None
    for x, y in ((36.0, 24.3), (37.0, 24.4), (48.6, 23.9), (50.0, 30.0), (50.0, 31.1)): barrel(k, x, y, z); H.box(x - 0.45, y - 0.45, z, x + 0.45, y + 0.45, z + 1.0)
    for i in range(12): straw(k, 33.0 + (i % 4) * 5.0, 27.0 + (i // 4) * 8.0, z, 0.7, i)
    lamps(k, H, "K", 3, [(34.0, 29.0), (46.0, 29.0), (34.0, 41.0), (46.0, 41.0), (40.0, 34.0)], z, top)

def library(k, H):
    z = 11.0; r = (31.3, 52.4, 23.2, 46.8); top = 22.0; W = lambda s: G["face"](k, s, r); U = lambda s, c: G["uof"](s, r, c)
    for s, a, b in (("F", 32.2, 49.8), ("B", 32.2, 46.6), ("L", 24.7, 45.3), ("R", 24.0, 31.6)):
        u0, u1 = sorted((U(s, a), U(s, b)))
        bookwall(k, W(s), u0, u1, z + 3.3, z + 8.8, len(s) * 7 + int(a))
        if s == "R": bookwall(k, W(s), u0, u1, z + 0.15, z + 3.2, 77)
        # the gallery before the upper cases
        Wf = W(s); Wf.box((u0 + u1) / 2, z + 4.15, 0.46, u1 - u0, 0.12, 0.6, PLANK, skip="")
        u = u0 + 0.1
        while u <= u1:
            Wf.box(u, z + 3.85, 0.0, 0.14, 0.5, 0.9, BEAM, skip="Y"); Wf.box(u, z + 4.7, 1.0, 0.07, 1.0, 0.07, BEAM, skip="")
            u += 0.55
        Wf.box((u0 + u1) / 2, z + 5.22, 0.97, u1 - u0, 0.09, 0.13, BEAM, skip="")
    for s in "FBLR": panelling(k, W(s), z, [(0.02, 0.7), (W(s).L - 0.7, W(s).L - 0.02)])
    ladder(k, 37.0, 25.3, z, z + 7.6, 0, -1); ladder(k, 33.4, 41.0, z, z + 7.6, -1, 0); ladder(k, 43.0, 44.7, z, z + 7.6, 0, 1)
    for y in (28.0, 33.0, 43.0): desk(k, H, 34.3, y, z, -1) if False else desk(k, H, 34.4, y, z, -1)
    maptable(k, H, 42.0, 28.0, z); globe(k, H, 47.0, 29.0, z); globe(k, H, 36.0, 44.0, z)
    for x, y in ((47.0, 41.0), (43.0, 43.0)): chair(k, H, x, y, z, (0, -1), "dred")
    side_table(k, H, 45.2, 42.2, z)
    rug(k, 33.0, 24.6, 47.0, 28.0 + 3.0, z + 0.004, "navy", "amber"); rug(k, 41.0, 39.5, 48.5, 45.0, z + 0.006, "dgreen", "amber")
    lamps(k, H, "L", 3, [(36.0, 28.0), (45.0, 41.0), (36.0, 41.0), (47.0, 26.5), (41.0, 35.5)], z, top)

def guard(k, H):
    z = 6.02; top = 15.64; in_ = (8.64, 58.56, -48.23, -5.7)
    west, east = (8.64, 33.7, -48.23, -5.7), (34.3, 58.56, -48.23, -5.7)
    door = [(-36.4, -31.6)]
    dress_wall(k, "F", west, z, top, busy=[(12.5, 15.5), (30.8, 33.7)], doors=[(31.2, 36.0)], mode="arms", seed=10)
    dress_wall(k, "L", west, z, top, busy=[(-42.4, -39.6), (-24.4, -21.6), (-16.4, -13.6)], mode="arms", seed=11)
    dress_wall(k, "B", west, z, top, mode="arms", seed=12)
    dress_wall(k, "R", west, z, top, doors=door, mode="arms", seed=13)
    dress_wall(k, "L", east, z, top, doors=door, mode="arms", seed=14)
    dress_wall(k, "F", east, z, top, doors=[(34.3, 36.0)], mode="arms", seed=15)
    dress_wall(k, "B", east, z, top, busy=[(38.5, 41.5), (48.5, 51.5)], mode="arms", seed=16)
    dress_wall(k, "R", east, z, top, busy=[(-43.5, -16.5)], mode="arms", seed=17)
    inlay(k, west, z, 3.6, "dgrey", "tan"); inlay(k, east, z, 3.6, "dgrey", "tan")
    for i, x in enumerate((38.0, 52.0)):
        for y in (-40.6, -14.0):
            for j in range(3):
                bed(k, H, x + j * 1.7 - 1.7, y, z, ("olive", "dred", "navy")[(i + j) % 3], head=-1 if y < -30 else 1); chest(k, H, x + j * 1.7 - 1.7, y + (1.5 if y < -30 else -1.5), z, 0.9, 0.5)
    for x, y in ((14.0, -40.0), (14.0, -14.0)): dice(k, H, x, y, z)
    for i in range(6): armour(k, H, 32.4, -28.0 + i * 3.4, z, (-1, 0), "dred" if i % 2 else "navy")
    for i in range(5): armour(k, H, 10.0, -36.0 + i * 3.0, z, (1, 0), "navy" if i % 2 else "dred")
    for x, y in ((12.0, -24.0), (12.0, -20.0)):      # straw men to strike at
        k.tube((x, y, z), (x, y, z + 1.5), 0.08, 0.08, 6, BEAM); lathe(k, x, y, z + 0.8, [(0.2, 0.0), (0.34, 0.35), (0.22, 0.8), (0.1, 0.9)], 8, sw="sack"); lathe(k, x, y, z + 1.7, [(0.1, 0.0), (0.2, 0.18), (0.0, 0.38)], 8, sw="sack")
        k.tube((x, y - 0.6, z + 1.45), (x, y + 0.6, z + 1.45), 0.05, 0.05, 5, BEAM); H.box(x - 0.4, y - 0.4, z, x + 0.4, y + 0.4, z + 2.0); straw(k, x, y, z, 1.2, int(y))
    for i, x in enumerate((38.0, 52.0)):      # two more rows of beds in the middle of the barracks
        for y in (-31.5, -23.0):
            for j in range(3):
                bed(k, H, x + j * 1.7 - 1.7, y, z, ("navy", "olive", "dred")[(i + j) % 3], head=-1 if y < -27 else 1); chest(k, H, x + j * 1.7 - 1.7, y + (1.5 if y < -27 else -1.5), z, 0.9, 0.5)
    for i, y in enumerate((-37.0, -27.5, -18.0)): rack(k, H, 25.0, y, z, 4.0, "dred" if i % 2 else "navy")
    for i, y in enumerate((-32.0, -22.0)): long_table(k, H, 29.6, y, z, 5.0, "y", seed=40 + i)
    for x, y in ((45.0, -36.0), (45.0, -27.0), (45.0, -18.0), (25.0, -10.0)): brazier(k, H, x, y, z)
    brazier(k, H, 12.0, -30.0, z); brazier(k, H, 46.0, -10.5, z)
    lamps(k, H, "G", 5, [(14.0, -40.0), (14.0, -14.0), (38.0, -38.0), (52.0, -16.0)], z, top)

def bed_floor(k, H, n, za, col, rc):
    top = 27.64 if n == 0 else za + 8.6
    hall, solar, chamber = (8.64, 33.7, -48.23, -5.7), (34.3, 58.56, -48.23, -28.3), (34.3, 58.56, -27.7, -5.7)
    other = "navy" if col == "dred" else "dred"
    wx = [(a - 1.9, a + 1.9) for a in (18.14, 28.45, 38.75, 49.06)]; wy = [(a - 1.9, a + 1.9) for a in (-40.7, -31.75, -22.8, -13.9)]
    # walls
    dress_wall(k, "F", hall, za, top, busy=wx + [(9.6, 14.4)], seed=18 + n)
    dress_wall(k, "B", hall, za, top, busy=wx, seed=20 + n)
    dress_wall(k, "L", hall, za, top, busy=wy, seed=22 + n)
    dress_wall(k, "R", hall, za, top, doors=[(-36.4, -31.6)], seed=24 + n)
    dress_wall(k, "L", solar, za, top, doors=[(-36.4, -31.6)], seed=26 + n)
    dress_wall(k, "F", solar, za, top, busy=wx + [(35.8, 40.2), (51.8, 56.2)], seed=28 + n)
    dress_wall(k, "R", solar, za, top, busy=wy + [(-40.0, -36.0)], seed=30 + n)
    dress_wall(k, "B", solar, za, top, doors=[(36.6, 41.4)], seed=32 + n)
    dress_wall(k, "F", chamber, za, top, doors=[(36.6, 41.4)], seed=34 + n)
    dress_wall(k, "B", chamber, za, top, busy=wx + [(44.5, 49.5)], seed=36 + n)
    dress_wall(k, "R", chamber, za, top, busy=wy + [(-19.5, -16.5)], seed=38 + n)
    dress_wall(k, "L", chamber, za, top, seed=40 + n)
    # windows with seats and curtains
    in_ = (8.64, 58.56, -48.23, -5.7)
    for s, cs in (("F", (18.14, 28.45, 38.75, 49.06)), ("B", (18.14, 28.45, 38.75, 49.06)), ("L", (-40.7, -31.75, -22.8, -13.9)), ("R", (-40.7, -31.75, -22.8, -13.9))):
        W = G["face"](k, s, in_)
        for c in cs:
            if s == "F" and abs(c - 38.75) < 0.1: continue
            window_dress(k, H, W, G["uof"](s, in_, c), za, za + 1.2, col if (c > 0) else other)
    for rr in (hall, solar, chamber): inlay(k, rr, za + 0.002, 3.2, "brown", "dbrown")
    # the bed chamber: the sleeping place behind curtains, a corner by the fire, a place to dress, the bath
    curtain(k, 39.5, 44.0, -14.0, za, za + 4.0, col); curtain(k, 50.0, 55.5, -14.0, za, za + 4.0, col)
    H.box(39.4, -14.1, za, 44.1, -13.8, za + 2.2); H.box(49.9, -14.1, za, 55.6, -13.8, za + 2.2)
    chair(k, H, 54.6, -20.4, za, (0, 1), col); chair(k, H, 54.6, -15.6, za, (0, -1), col); side_table(k, H, 55.0, -18.0, za) if False else side_table(k, H, 52.8, -18.0, za)
    rug(k, 50.0, -21.6, 57.0, -14.8, za + 0.004, rc, "amber")
    wardrobe(k, H, 35.6 + 0.6, -24.0, za); mirror(k, H, 41.0, -25.8, za); chest(k, H, 36.2, -20.5, za, 1.2, 0.6); chest(k, H, 36.2, -18.8, za, 1.0, 0.55)
    screen(k, H, 49.0, -27.0, 49.0, -22.5, za, "paper"); tub(k, H, 54.4, -24.6, za)
    rug(k, 36.6, -26.6, 45.0, -20.0, za + 0.006, col, "amber")
    for x in (35.4, 57.4): brazier(k, H, x, -7.2, za)
    # the solar: a fire, chairs about it, books and a writing desk
    W = G["face"](k, "R", in_); G["great_hearth"](k, H, W, G["uof"]("R", in_, -36.3), za, banner_=False) if False else None
    Wr = G["face"](k, "R", solar); u = G["uof"]("R", solar, -38.0)
    Wr.box(u, za + 1.5, 0.0, 3.2, 3.0, 0.7, DRESSED, STONE); Wr.box(u, za + 3.15, 0.0, 3.8, 0.3, 0.95, BEAM); Wr.box(u, za + 5.2, 0.0, 2.6, 3.8, 0.5, DRESSED, STONE)
    k.sw([Wr.P(u - 1.1, za + 0.1, 0.72), Wr.P(u + 1.1, za + 0.1, 0.72), Wr.P(u + 1.1, za + 2.3, 0.72), Wr.P(u - 1.1, za + 2.3, 0.72)], "void")
    for i in range(8): k.sw([Wr.P(u - 0.9 + i * 0.23, za + 0.2, 0.75), Wr.P(u - 0.64 + i * 0.23, za + 0.2, 0.75), Wr.P(u - 0.77 + i * 0.23, za + 0.7 + 0.35 * (i % 3), 0.75)], "orange" if i % 2 else "lit")
    H.box(57.5, -40.0, za, 58.6, -36.0, za + 3.0)
    for y, f in ((-40.6, 1), (-35.4, -1)): chair(k, H, 55.0, y, za, (0, f), col)
    rug(k, 52.5, -41.4, 57.0, -34.6, za + 0.004, other, "amber")
    shelfrow(k, H, G["face"](k, "B", solar), 15.0, 19.5, za, 11 + n)
    desk(k, H, 36.4, -43.0, za, -1); globe(k, H, 40.0, -45.6, za) if n else maptable(k, H, 41.0, -45.0, za)
    long_table(k, H, 43.0, -33.0, za, 3.0, "x", seed=5 + n, seats=False); chair(k, H, 40.9, -33.0, za, (1, 0), col); chair(k, H, 45.1, -33.0, za, (-1, 0), col)
    # the hall by the stair
    long_table(k, H, 27.0, -22.0, za, 7.0, "y", seed=12 + n)
    long_table(k, H, 27.0, -37.0, za, 6.0, "y", seed=14 + n)
    for y in (-33.0, -23.0, -13.0): armour(k, H, 32.3, y, za, (-1, 0), other) if y != -33.0 else None
    for y in (-30.0, -16.0): side_table(k, H, 23.0, y, za); chair(k, H, 24.3, y, za, (-1, 0), col)
    rug(k, 23.6, -42.0, 30.4, -32.0, za + 0.005, col, "amber")
    for y in (-44.0, -36.0, -16.0, -10.0): armour(k, H, 9.9, y, za, (1, 0), col)
    screen(k, H, 10.5, -30.0, 14.5, -30.0, za, "linen")
    for x, y in ((12.0, -38.0), (12.0, -12.0)): side_table(k, H, x, y, za); chair(k, H, x + 1.3, y, za, (-1, 0), other); chair(k, H, x, y + 1.3, za, (0, -1), other)
    rug(k, 9.6, -42.0, 15.4, -34.0, za + 0.004, col, "amber"); rug(k, 23.0, -28.0, 31.0, -16.0, za + 0.006, other, "amber")
    for x, y in ((31.6, -10.0), (31.6, -44.0), (24.0, -46.0)): brazier(k, H, x, y, za)
    wardrobe(k, H, 29.0, -7.0, za); shelfrow(k, H, G["face"](k, "B", hall), 4.0, 8.0, za, 13 + n)
    # lamps: B1..B6 are there already (three to a floor)
    lamps(k, H, "H", n * 8 + 1, [(13.0, -38.0), (13.0, -14.0), (27.0, -44.0), (27.0, -14.0)], za, top)
    lamps(k, H, "S", n * 8 + 11, [(38.0, -42.0), (54.0, -38.0), (40.0, -33.0)], za, top)
    lamps(k, H, "C", n * 8 + 1, [(39.0, -21.0), (54.0, -18.0), (47.0, -10.0), (54.0, -25.0)], za, top)

def all(k, H, g):
    G.update(g)
    throne_hall(k, H); porch(k, H); kitchen(k, H); library(k, H); guard(k, H)
    bed_floor(k, H, 0, 15.8, "dred", "navy"); bed_floor(k, H, 1, 27.8, "navy", "dred")
