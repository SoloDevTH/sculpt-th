"""What stands and hangs in rooms: Hull (what stops a walker), floors, stairs, rails, tables, benches, barrels, beds, shelves, cloths, hearths, lamps.  Called as f(k, H, x, y, z, ..) through b.do(f, ..)."""
import sys, os, math, json, random
from mathutils import Vector as V, Matrix
from kit import *
from parts import *

T = 0.28                                  # thickness of the outer walls
WALL = (0.97, 0.93, 0.85)

class Hull:
    """what stops a walker: flat faces only, no picture"""
    stair_rail = 0.95      # beside a flight; more (1.15) shuts the timber house's stairs to the walker at 0.8 of its size
    def __init__(s): s.k = K(); s.k.mscale = {ASH: 500.0}
    def wall(s, p0, p1, z0, z1, holes=()):
        F = Face(s.k, p0, p1); F.holes = list(holes); F.panel(z0, z1, ASH, holes=F.holes)
    def quad(s, a, b, c, d): s.k.raw([a, b, c, d], ASH, [(0, 0)] * 4)
    def box(s, x0, y0, z0, x1, y1, z1, bottom=False):
        s.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
        if bottom: s.quad((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0))
        for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            s.quad((*p, z0), (*q, z0), (*q, z1), (*p, z1))
    def export(s, path):
        PP, NN = [], []
        for F in s.k.parts.values():
            for pts, st, c, _ in F:
                P = [(p[0], p[1], max(getattr(s.k, "lowest", p[2]), p[2])) for p in pts]; T, n = tri(P)
                for t in T:
                    for i in t: PP.append((P[i][0], P[i][2], -P[i][1])); NN.append((n[0], n[2], -n[1]))
        write_glb(path, [("hull", V((0, 0, 0)), PP, NN, None, None)], {}, None); n = len(PP) // 3; print("[kit] %s %d triangles" % (os.path.basename(path), n), flush=True); return n

# ---------------------------------------------------------------- pieces of a room
def block(k, x0, y0, z0, x1, y1, z1, cell, tint=(1, 1, 1), skip="", sw=None):
    k.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), cell, tint, None, skip, sw=sw)

def around(x0, x1, y0, y1, hole):
    """the rectangle without the stair opening"""
    if not hole: return [(x0, x1, y0, y1)]
    a, b, c, d = hole
    return [r for r in ((x0, x1, y0, c), (x0, x1, d, y1), (x0, a, c, d), (b, x1, c, d)) if r[1] - r[0] > 0.02 and r[3] - r[2] > 0.02]

def planks(k, x0, x1, y0, y1, z):
    """boards from front to back, joints staggered, each its own tone, a nail at each end"""
    R = random.Random(int(abs(x0 * 97 + y0 * 31 + z * 13)) + 5)
    n = max(1, round((x1 - x0) / 0.24)); w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * w, x0 + (i + 1) * w; y = y0
        while y < y1 - 0.01:
            e = min(y1, y + R.uniform(1.3, 3.2))
            if y1 - e < 0.4: e = y1
            t = R.uniform(0.74, 1.04); j = R.randrange(8); v0, v1 = j / 8 + 0.022, j / 8 + 0.105; L = min(0.96, (e - y) / 3.4); o = R.uniform(0.02, 0.98 - L)
            k.raw([V((a, y, z)), V((b, y, z)), V((b, e, z)), V((a, e, z))], PLANK, [(o, v0), (o, v1), (o + L, v1), (o + L, v0)], (t, t * 0.9, t * 0.76))
            k.sw([V((a, y, z + 0.001)), V((a + 0.008, y, z + 0.001)), V((a + 0.008, e, z + 0.001)), V((a, e, z + 0.001))], "black")
            k.sw([V((a, y, z + 0.0015)), V((b, y, z + 0.0015)), V((b, y + 0.008, z + 0.0015)), V((a, y + 0.008, z + 0.0015))], "black")
            for yy in (y + 0.07, e - 0.07):
                for xx in (a + 0.05, b - 0.05): k.sw([V((xx - 0.012, yy, z + 0.002)), V((xx, yy - 0.012, z + 0.002)), V((xx + 0.012, yy, z + 0.002)), V((xx, yy + 0.012, z + 0.002))], "dgrey")
            y = e

def floor(k, H, z, x0, x1, y0, y1, hole=None, th=0.16, ceil=True, beams=True):
    for a, b, c, d in around(x0, x1, y0, y1, hole):
        H.quad((a, c, z), (b, c, z), (b, d, z), (a, d, z))
        planks(k, a, b, c, d, z)
        if ceil:
            bot = [(a, c, z - th), (a, d, z - th), (b, d, z - th), (b, c, z - th)]
            k.quad(*bot, PLANK, (0.66, 0.6, 0.52)); H.quad(*bot)
    if hole:
        a, b, c, d = hole
        for p, q in (((a, c), (b, c)), ((b, c), (b, d)), ((b, d), (a, d)), ((a, d), (a, c))):      # the edges of the opening, seen from within it
            k.quad((*q, z - th), (*p, z - th), (*p, z), (*q, z), BEAM)
    if ceil and beams:
        y = y0 + 0.9
        while y < y1 - 0.4:
            runs = [(x0, x1)]
            if hole and hole[2] - 0.12 < y < hole[3] + 0.12: runs = [(x0, hole[0]), (hole[1], x1)]
            for a, b in runs:
                if b - a > 0.1: block(k, a, y - 0.09, z - th - 0.18, b, y + 0.09, z - th, BEAM, skip="z")
            y += 1.7

def stair(k, H, x0, x1, yb, z0, z1, n, run=0.27, sides=(1,)):
    """climbs towards -y from yb; n risers, the last one is the floor above.  sides: -1 rail at x0, 1 rail at x1"""
    rise = (z1 - z0) / n
    for i in range(1, n):
        zt = z0 + i * rise; a, b = yb - i * run, yb - (i - 1) * run
        block(k, x0, a - 0.03, zt - 0.07, x1, b, zt, PLANK, (1.0, 0.9, 0.76))
        block(k, x0 + 0.04, b - 0.05, zt - rise - 0.02, x1 - 0.04, b - 0.01, zt - 0.06, PLANK, (0.6, 0.54, 0.46))
        H.quad((x0, a, zt), (x1, a, zt), (x1, b, zt), (x0, b, zt)); H.quad((x0, b, zt - rise), (x0, b, zt), (x1, b, zt), (x1, b, zt - rise)) if False else H.quad((x1, b, zt - rise), (x0, b, zt - rise), (x0, b, zt), (x1, b, zt))
    top = yb - (n - 1) * run
    block(k, x0, top - 0.05, z1 - rise - 0.02, x1, top - 0.01, z1 - 0.01, PLANK, (0.6, 0.54, 0.46))
    H.quad((x1, top, z1 - rise), (x0, top, z1 - rise), (x0, top, z1), (x1, top, z1))
    for x in (x0 + 0.05, x1 - 0.05):      # the two strings
        k.beam((x, yb + 0.02, z0 + 0.03), (x, top, z1 - 0.12), 0.24, 0.08, (1, 0, 0), BEAM) if False else k.beam((x, yb + 0.02, z0), (x, top, z1 - 0.2), 0.09, 0.22, (1, 0, 0), BEAM)
    for s in sides:
        x = x0 if s < 0 else x1
        k.tube((x, yb, z0 + 1.0), (x, top, z1 + 0.95), 0.045, 0.045, 5, BEAM)
        for i in range(1, n, 2):
            y = yb - (i - 0.5) * run; zt = z0 + i * rise; turned(k, x, y, zt, 0.92, 0.038, n=8)
        H.quad((x, yb, z0), (x, top, z1), (x, top, z1 + H.stair_rail), (x, yb, z0 + H.stair_rail)); H.quad((x, top, z1), (x, yb, z0), (x, yb, z0 + H.stair_rail), (x, top, z1 + H.stair_rail))

def rail(k, H, p, q, z):
    p, q = V((p[0], p[1], z)), V((q[0], q[1], z)); L = (q - p).length; n = max(1, round(L / 0.45))
    for i in range(n + 1):
        c = p.lerp(q, i / n)
        if i in (0, n): turned(k, c.x, c.y, c.z, 1.04, 0.07); lathe(k, c.x, c.y, c.z + 1.04, [(0.04, 0.0), (0.075, 0.05), (0.05, 0.1), (0.0, 0.12)], 10, BEAM)
        else: turned(k, c.x, c.y, c.z, 0.98, 0.042, n=8)
    k.tube(p + Z * 1.02, q + Z * 1.02, 0.055, 0.055, 10, BEAM)
    for a, b in ((p, q), (q, p)): H.quad(a, b, b + Z * 1.15, a + Z * 1.15)      # 1.15 in the hull: a house at 0.8 still holds the walker

def partition(k, H, y, x0, x1, z0, z1, d0, d1):
    """a wall across the house with a doorway d0..d1"""
    top = z0 + 2.3
    for a, b, c, e in ((x0, d0, z0, z1), (d1, x1, z0, z1), (d0, d1, top, z1)):
        block(k, a, y - 0.07, c, b, y + 0.07, e, PLASTER, WALL); H.box(a, y - 0.07, c, b, y + 0.07, e, bottom=c > z0)
    for u in (d0 - 0.09, d1 + 0.09): block(k, u - 0.09, y - 0.1, z0, u + 0.09, y + 0.1, top, BEAM, skip="z")
    block(k, d0 - 0.18, y - 0.1, top, d1 + 0.18, y + 0.1, top + 0.18, BEAM)

# ---- turned and thrown things: rings of profile (radius, height) spun round a middle
def lathe(k, x, y, z, prof, n=18, cell=PLANK, tint=(1, 1, 1), sw=None, turn=0.0):
    ring = lambda r, h: [V((x + r * math.cos(turn + 6.2832 * i / n), y + r * math.sin(turn + 6.2832 * i / n), z + h)) for i in range(n)]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        A, B = ring(r0, h0), ring(r1, h1)
        for i in range(n):
            j = (i + 1) % n; q = [A[i], A[j], B[j], B[i]]
            if sw: k.sw(q, sw, tint)
            else: k.quad(*q, cell, tint)

def turned(k, x, y, z, h, r=0.06, cell=BEAM, tint=(1, 1, 1), n=10):
    """a turned post or leg: square blocks at the ends, swellings between"""
    for a, b in ((0.0, 0.14), (0.86, 1.0)): k.box((x, y, z + h * (a + b) / 2), (r * 1.7, r * 1.7, h * (b - a)), cell, tint)
    lathe(k, x, y, z, [(r * f, h * t) for f, t in ((0.8, 0.14), (0.55, 0.2), (1.0, 0.28), (0.72, 0.4), (0.62, 0.62), (0.95, 0.74), (0.55, 0.8), (0.8, 0.86))], n, cell, tint)

def table(k, H, x, y, z, w=1.8, d=0.9):
    n = 4
    for i in range(n):      # the top: boards, their ends a little uneven
        a, b = y - d / 2 + d * i / n, y - d / 2 + d * (i + 1) / n; e = 0.012 * ((i * 7) % 3)
        block(k, x - w / 2 - e, a + 0.004, z + 0.72, x + w / 2 + e, b - 0.004, z + 0.8, PLANK, (1.18 - 0.07 * (i % 2), 0.98, 0.8))
    for i in (-1, 1):
        for j in (-1, 1): turned(k, x + i * (w / 2 - 0.13), y + j * (d / 2 - 0.13), z, 0.72, 0.065)
        block(k, x + i * (w / 2 - 0.13) - 0.035, y - d / 2 + 0.16, z + 0.16, x + i * (w / 2 - 0.13) + 0.035, y + d / 2 - 0.16, z + 0.23, BEAM)
    block(k, x - w / 2 + 0.13, y - 0.03, z + 0.165, x + w / 2 - 0.13, y + 0.03, z + 0.225, BEAM)
    for j in (-1, 1): block(k, x - w / 2 + 0.14, y + j * (d / 2 - 0.13) - 0.02, z + 0.62, x + w / 2 - 0.14, y + j * (d / 2 - 0.13) + 0.02, z + 0.72, BEAM)
    H.box(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + 0.8)

def bench(k, x, y, z, w=1.6):
    for j, t in ((-1, 1.12), (1, 1.02)): block(k, x - w / 2, y + j * 0.09 - 0.087, z + 0.42, x + w / 2, y + j * 0.09 + 0.087, z + 0.49, PLANK, (t, 0.95 * t, 0.8 * t))
    for i in (-1, 1):
        for j in (-1, 1): turned(k, x + i * (w / 2 - 0.14), y + j * 0.12, z, 0.42, 0.045)
    block(k, x - w / 2 + 0.14, y - 0.025, z + 0.12, x + w / 2 - 0.14, y + 0.025, z + 0.17, BEAM)

GLAZE = {"terra": "cream", "cream": "terra", "brown": "tan", "teal": "linen"}
def jug(k, x, y, z, col="terra", s=1.0):
    lathe(k, x, y, z, [(r * s, h * s) for r, h in ((0.0, 0.002), (0.066, 0.0), (0.07, 0.02), (0.105, 0.07), (0.115, 0.12))], 18, sw=col)
    lathe(k, x, y, z, [(0.115 * s, 0.12 * s), (0.11 * s, 0.155 * s)], 18, sw=GLAZE.get(col, "cream"))
    lathe(k, x, y, z, [(r * s, h * s) for r, h in ((0.11, 0.155), (0.08, 0.205), (0.047, 0.235), (0.046, 0.27), (0.064, 0.295), (0.05, 0.297), (0.035, 0.27))], 18, sw=col)
    lathe(k, x, y, z, [(0.035 * s, 0.27 * s), (0.0, 0.265 * s)], 18, sw="dbrown")
    pts = [(0.048, 0.27), (0.1, 0.275), (0.138, 0.235), (0.14, 0.17), (0.108, 0.13)]
    for (r0, h0), (r1, h1) in zip(pts, pts[1:]): k.tube((x + r0 * s, y, z + h0 * s), (x + r1 * s, y, z + h1 * s), 0.016 * s, 0.016 * s, 6, PLANK, sw=col, cap=False)

def barrel(k, x, y, z=0.0, r=0.4, h=1.0):
    if getattr(k, "worn", False) and k.R.random() < .6: return
    n = 20
    for i in range(n):      # staves, each its own shade
        a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n; t = 0.9 + 0.1 * ((i * 7) % 4)
        for (h0, r0), (h1, r1) in zip(((0, .84), (.18, .95), (.4, 1.0), (.6, 1.0), (.82, .95)), ((.18, .95), (.4, 1.0), (.6, 1.0), (.82, .95), (1.0, .84))):
            q = [V((x + r * rr * math.cos(c), y + r * rr * math.sin(c), z + h * hh)) for c, rr, hh in ((a, r0, h0), (b, r0, h0), (b, r1, h1), (a, r1, h1))]
            k.raw(q, PLANK, [((i % 4) * 0.2 + 0.02, h0 * 0.5), ((i % 4) * 0.2 + 0.18, h0 * 0.5), ((i % 4) * 0.2 + 0.18, h1 * 0.5), ((i % 4) * 0.2 + 0.02, h1 * 0.5)], (t * 1.05, t, t * 0.92))
    for t, rr in ((0.07, .885), (0.27, .975), (0.73, .975), (0.93, .885)): lathe(k, x, y, z + h * t - 0.03, [(r * rr, 0.0), (r * (rr + 0.028), 0.008), (r * (rr + 0.028), 0.052), (r * rr, 0.06)], n, IRON, (0.6, 0.6, 0.65))
    lathe(k, x, y, z + h, [(r * 0.84, 0.0), (r * 0.79, 0.012), (r * 0.76, -0.035), (0.0, -0.035)], n, PLANK, (1.0, 0.85, 0.66))
    lathe(k, x + r * 0.35, y, z + h - 0.03, [(0.04, 0.0), (0.03, 0.03), (0.0, 0.035)], 8, BEAM)

def sack(k, x, y, z, r=0.3):
    if getattr(k, "worn", False): return
    lean = 0.12 * math.sin(x * 7 + y * 3)
    prof = ((0.0, 0.005), (0.82, 0.0), (1.02, 0.22), (1.06, 0.55), (0.95, 0.98), (0.72, 1.32), (0.4, 1.55), (0.22, 1.66))
    lathe(k, x, y, z, [(r * a, r * b) for a, b in prof[:4]], 18, sw="sack", turn=x)
    lathe(k, x + lean * r * 0.3, y, z, [(r * a, r * b) for a, b in prof[3:]], 18, sw="sack", turn=x)
    xx = x + lean * r * 0.3
    lathe(k, xx, y, z, [(r * 0.22, r * 1.66), (r * 0.25, r * 1.7), (r * 0.25, r * 1.76), (r * 0.21, r * 1.8)], 12, sw="dbrown")
    lathe(k, xx, y, z, [(r * 0.21, r * 1.8), (r * 0.42, r * 2.06), (r * 0.3, r * 2.0), (0.0, r * 1.92)], 12, sw="tan")
    for a in (0.6, 2.7, 4.4):      # creases
        d = V((math.cos(a + x), math.sin(a + x), 0)); e = V((-d.y, d.x, 0)) * 0.012
        p, q = V((x, y, z + r * 0.5)) + d * r * 1.065, V((x, y, z + r * 1.3)) + d * r * 0.76
        k.sw([p - e, p + e, q + e * 0.3, q - e * 0.3], "tan")

def loaf(k, p, turn=0.0):
    p = V(p); z = p.z - 0.07
    lathe(k, p.x, p.y, z, [(0.0, 0.004), (0.13, 0.0), (0.165, 0.035), (0.15, 0.085), (0.095, 0.125), (0.0, 0.14)], 16, sw="bread", turn=turn)
    for o in (-0.055, 0.0, 0.055):      # the baker's cuts
        M = Matrix.Rotation(turn, 3, "Z")
        k.box(p + M @ V((o, 0, 0.066 - abs(o) * 0.25)), (0.016, 0.16, 0.012), SWATCH, (1, 1, 1), M, "z", sw="crust")

def cheese(k, x, y, z, r=0.15):
    lathe(k, x, y, z, [(0.0, 0.002), (r * 0.92, 0.0), (r, 0.025), (r, 0.085), (r * 0.92, 0.11), (0.0, 0.11)], 18, sw="gold")
    lathe(k, x, y, z, [(r * 1.004, 0.045), (r * 1.004, 0.065)], 18, sw="amber")
    k.sw([V((x, y, z + 0.112)), V((x + r * 0.9, y - r * 0.2, z + 0.112)), V((x + r * 0.9, y + r * 0.25, z + 0.112))], "cream")

def roll(k, x, y, z, r, L, col, axis=(0, 1, 0), tail=False):
    """a bolt of cloth lying: rolled, its end showing the turns"""
    a = V(axis).normalized(); p, q = V((x, y, z + r)) - a * L / 2, V((x, y, z + r)) + a * L / 2
    k.tube(p, q, r, r, 14, PLANK, sw=col, cap=False)
    X = a.orthogonal().normalized(); Y = a.cross(X)
    for end, out in ((p, -1), (q, 1)):
        for f, c, o in ((1.0, col, 0.0), (0.72, "linen", 0.002), (0.55, col, 0.004), (0.3, "linen", 0.006), (0.14, "dbrown", 0.008)):
            ring = [end + a * out * o + X * (math.cos(6.2832 * i / 14) * r * f) + Y * (math.sin(6.2832 * i / 14) * r * f) for i in range(14)]
            k.sw(ring if out > 0 else ring[::-1], c)

def candle(k, x, y, z):
    k.tube((x, y, z), (x, y, z + 0.03), 0.09, 0.09, 7, IRON)
    k.tube((x, y, z + 0.03), (x, y, z + 0.2), 0.025, 0.025, 5, PLANK, sw="cream")
    k.sw([V((x - 0.025, y, z + 0.21)), V((x, y, z + 0.29)), V((x + 0.025, y, z + 0.21))], "lit"); k.sw([V((x + 0.025, y, z + 0.21)), V((x, y, z + 0.29)), V((x - 0.025, y, z + 0.21))], "lit")

def bed(k, H, x, y, z, col, along="y", head=1):
    col = recolour(k, col)
    w, l = 1.15, 2.05
    a, b = (w, l) if along == "y" else (l, w)
    x0, x1, y0, y1 = x - a / 2, x + a / 2, y - b / 2, y + b / 2
    block(k, x0, y0, z + 0.2, x1, y1, z + 0.4, PLANK, (0.95, 0.8, 0.65))
    for px in (x0 + 0.05, x1 - 0.05):
        for py in (y0 + 0.05, y1 - 0.05): block(k, px - 0.06, py - 0.06, z, px + 0.06, py + 0.06, z + 0.62, BEAM, skip="z")
    block(k, x0 + 0.08, y0 + 0.08, z + 0.4, x1 - 0.08, y1 - 0.08, z + 0.55, SWATCH, skip="z", sw="linen")
    ay = along == "y"; end = (y1 if head > 0 else y0) if ay else (x1 if head > 0 else x0)
    if ay: block(k, x0, end - 0.04, z + 0.4, x1, end + 0.04, z + 1.05, PLANK)
    else: block(k, end - 0.04, y0, z + 0.4, end + 0.04, y1, z + 1.05, PLANK)
    P = lambda across, down, up: V((x + across, end - head * down, z + up)) if ay else V((end - head * down, y + across, z + up))
    def lay(sect, d0, d1, name, t=1.0):      # a cloth whose cross-section (across, up) runs along the bed
        for (a0, b0), (a1, b1) in zip(sect, sect[1:]):
            q = [P(a0, d0, b0), P(a1, d0, b1), P(a1, d1, b1), P(a0, d1, b0)]
            k.sw(q, name, (t, t, t)); k.sw(q[::-1], name, (t, t, t))
        for d in (d0, d1):
            q = [P(a, d, b) for a, b in sect]; k.sw(q, name, (t * 0.85,) * 3); k.sw(q[::-1], name, (t * 0.85,) * 3)
    hw = w / 2
    cover = [(-hw - 0.012, 0.27), (-hw - 0.006, 0.55), (-hw + 0.08, 0.612), (-0.2, 0.628), (0.14, 0.608), (hw - 0.08, 0.615), (hw + 0.006, 0.55), (hw + 0.012, 0.3)]
    lay(cover, 0.6, l - 0.03, col)
    lay([(a * 1.012, b + 0.014) for a, b in cover], 0.6, 0.76, "linen")      # the sheet turned back
    lay([(a * 1.008, b + 0.008) for a, b in cover], l - 0.42, l - 0.36, "cream", 0.85)
    rings = [[P(a * f, d, 0.55 + b * t) for a, b in ((-0.36, 0.0), (-0.34, 0.07), (-0.19, 0.125), (0.0, 0.105), (0.19, 0.125), (0.34, 0.07), (0.36, 0.0))] for d, f, t in ((0.11, 0.86, 0.25), (0.15, 0.97, 0.8), (0.27, 1.0, 1.0), (0.41, 0.97, 0.8), (0.45, 0.86, 0.25))]
    mid = P(0, 0.28, 0.56)
    def face(q):      # one side only, turned to look outward
        n = (q[1] - q[0]).cross(q[2] - q[0])
        k.sw(q if n.dot(sum(q, V((0, 0, 0))) / len(q) - mid) > 0 else q[::-1], "white", (0.92, 0.92, 0.92))
    for A, B in zip(rings, rings[1:]):
        for m in range(len(A) - 1): face([A[m], A[m + 1], B[m + 1], B[m]])
    face(rings[0]); face(rings[-1])
    H.box(x0, y0, z, x1, y1, z + 0.62)

def chest(k, H, x, y, z, w=1.0, d=0.55):
    block(k, x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + 0.5, PLANK, (0.85, 0.65, 0.5), skip="z")
    block(k, x - w / 2 - 0.02, y - d / 2 - 0.02, z + 0.5, x + w / 2 + 0.02, y + d / 2 + 0.02, z + 0.62, PLANK, (0.7, 0.55, 0.42))
    for e in (-0.3, 0.3): block(k, x + e - 0.04, y - d / 2 - 0.035, z, x + e + 0.04, y + d / 2 + 0.035, z + 0.635, IRON, (0.5, 0.5, 0.55), skip="z")
    H.box(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + 0.62)

def shelves(k, H, x0, x1, y, z, goods, face=-1):
    """against a wall at y, open towards face (-1: -y)"""
    d = 0.4; a, b = sorted((y, y + face * d))
    for x in (x0, x1 - 0.06): block(k, x, a, z, x + 0.06, b, z + 1.9, BEAM, skip="z")
    for i, zz in enumerate((0.35, 0.95, 1.55)):
        block(k, x0 + 0.06, a, z + zz, x1 - 0.06, b, z + zz + 0.05, PLANK)
        x = x0 + 0.24; n = 0
        while x < x1 - 0.2:
            goods(k, x, (a + b) / 2, z + zz + 0.05, i * 7 + n); x += 0.34; n += 1
    H.box(x0, a, z, x1, b, z + 1.9)

def cloth_bolts(k, x, y, z, n):
    if getattr(k, "poor", False) and n % 3: return
    col = recolour(k, ("teal", "amber", "dred", "linen", "blue", "purple", "olive")[n % 7]); col2 = recolour(k, ("linen", "dred", "teal", "amber", "purple", "olive", "blue")[n % 7])
    kind = n % 3
    if kind == 0:      # rolls, two and one on top
        for dx, c in ((-0.078, col), (0.078, col2)): roll(k, x + dx, y, z, 0.075, 0.34, c)
        roll(k, x, y, z + 0.128, 0.072, 0.32, col)
    elif kind == 1:      # a folded stack with rounded front edges
        for j, c in enumerate((col, col2, col)):
            zz = z + j * 0.075; t = 0.035
            prof = [(-0.17 + t, 0.0), (0.15, 0.0), (0.15, 0.07), (-0.17 + t, 0.07), (-0.17, 0.05), (-0.17, 0.02)]
            pts = [V((x, y + a, zz + b)) for a, b in prof]
            L, R = [p - V((0.14 - j * 0.006, 0, 0)) for p in pts], [p + V((0.14 - j * 0.006, 0, 0)) for p in pts]
            k.sw(L[::-1], c); k.sw(R, c)
            for i in range(len(pts)):
                m = (i + 1) % len(pts); k.sw([L[i], L[m], R[m], R[i]], c)
            k.sw([V((x - 0.141, y - 0.171, zz + 0.033)), V((x + 0.141, y - 0.171, zz + 0.033)), V((x + 0.141, y - 0.171, zz + 0.039)), V((x - 0.141, y - 0.171, zz + 0.039))], "dbrown")
    else:      # one roll upright-crosswise and a length of it hanging from the shelf
        roll(k, x, y - 0.02, z, 0.095, 0.28, col, axis=(1, 0, 0))
        for i in range(4):
            a, b = x - 0.13 + i * 0.065, x - 0.065 + i * 0.065; o = 0.012 * (i % 2); d = 0.24 + 0.03 * ((n + i) % 3)
            q = [V((a, y - 0.2 - o, z - d)), V((b, y - 0.2 - (0.012 - o), z - d)), V((b, y - 0.205, z + 0.02)), V((a, y - 0.205, z + 0.02))]
            k.sw(q, col); k.sw(q[::-1], col)

def pots(k, x, y, z, n):
    kind = n % 5
    if kind == 3: cheese(k, x, y, z, 0.13)
    elif kind == 4:      # bowls, one in another
        for j in range(3): lathe(k, x, y, z + j * 0.035, [(0.0, 0.002), (0.055, 0.0), (0.12, 0.06), (0.108, 0.062), (0.05, 0.015), (0.0, 0.015)], 16, sw=("cream", "terra", "linen")[j])
    else:
        col = ("terra", "cream", "brown", "teal")[n % 4]; jug(k, x, y, z, col, 0.8 + (n % 3) * 0.16)

def rug(k, x0, y0, x1, y1, z, col, edge):
    if getattr(k, "poor", False): return
    col, edge = recolour(k, col), recolour(k, edge)
    def flat(a, b, c, d, lift, name, t=1.0): k.sw([V((a, c, z + lift)), V((b, c, z + lift)), V((b, d, z + lift)), V((a, d, z + lift))], name, (t, t, t))
    def diamond(cx, cy, rx, ry, lift, name): k.sw([V((cx - rx, cy, z + lift)), V((cx, cy - ry, z + lift)), V((cx + rx, cy, z + lift)), V((cx, cy + ry, z + lift))], name)
    flat(x0, x1, y0, y1, 0.012, col, 0.62)
    for i, (m, name) in enumerate(((0.07, edge), (0.11, "dbrown"), (0.2, col), (0.25, "sack"), (0.28, col))): flat(x0 + m, x1 - m, y0 + m, y1 - m, 0.014 + i * 0.002, name, 0.78)
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; along = w >= d
    for i in (-1, 0, 1):
        px, py = (cx + i * w * 0.24, cy) if along else (cx, cy + i * d * 0.24); r = min(w, d) * (0.2 if i == 0 else 0.13)
        for f, name in ((1.0, "sack"), (0.8, "dbrown"), (0.62, edge), (0.36, col), (0.16, "linen")): diamond(px, py, r * f, r * f, 0.028 + (1 - f) * 0.008, name)
    u = 0.04
    for a in range(int((w if along else d) / 0.07)):      # the fringes at the two short ends
        for end, out in ((0, -1), (1, 1)):
            if along:
                yy = y0 + 0.02 + a * 0.07; xx = x1 if end else x0
                if yy < y1 - 0.03: k.sw([V((xx, yy, z + 0.012)), V((xx + out * 0.11, yy + 0.008, z + 0.008)), V((xx + out * 0.11, yy + 0.03, z + 0.008)), V((xx, yy + 0.038, z + 0.012))][::out], "linen", (0.8, 0.8, 0.8))
            else:
                xx = x0 + 0.02 + a * 0.07; yy = y1 if end else y0
                if xx < x1 - 0.03: k.sw([V((xx, yy, z + 0.012)), V((xx + 0.038, yy, z + 0.012)), V((xx + 0.03, yy + out * 0.11, z + 0.008)), V((xx + 0.008, yy + out * 0.11, z + 0.008))][::out], "linen", (0.8, 0.8, 0.8))

def recolour(k, c):
    """the cloth of the house: faded in a worn one, blues and whites under the blue roof"""
    if getattr(k, "poor", False): return {"dred": "brown", "blue": "dgrey", "teal": "olive", "amber": "sack", "purple": "dbrown", "linen": "sack", "olive": "brown"}.get(c, c)
    if getattr(k, "blue", False): return {"dred": "navy", "amber": "blue", "olive": "teal", "purple": "blue"}.get(c, c)
    return c

def web(k, at, a, b):
    """a cobweb in a corner: threads from 'at' along a and b"""
    at, a, b = V(at), V(a), V(b)
    def thread(p, q):
        d = (q - p).orthogonal().normalized() * 0.006
        for t in ([p - d, q - d, q + d, p + d], [p + d, q + d, q - d, p - d]): k.sw(t, "grey")
    ends = [a.lerp(b, i / 4) for i in range(5)]
    for e in ends: thread(at, at + e)
    for f in (0.3, 0.55, 0.8):
        for p, q in zip(ends, ends[1:]): thread(at + p * f, at + q * f * 0.94)

def decay(k, box, floors):
    """webs in the upper corners, loose and broken boards"""
    R = random.Random(27); X0, X1, Y0, Y1 = box
    for i, z in enumerate(floors[1:]):      # under the ceiling of each storey
        zc = z - 0.2
        for x, sx in ((X0 + 0.02, 1), (X1 - 0.02, -1)):
            for y, sy in ((Y0 + 0.02, 1), (Y1 - 0.02, -1)):
                if R.random() < 0.55: web(k, (x, y, zc), (sx * R.uniform(0.5, 0.9), 0, 0), (0, 0, -R.uniform(0.5, 0.9)))
                if R.random() < 0.4: web(k, (x, y, zc), (0, sy * R.uniform(0.5, 0.9), 0), (0, 0, -R.uniform(0.4, 0.8)))
    for z in floors:
        for _ in range(7):      # a board sprung from the floor, or lying about
            x, y, a = R.uniform(-2.4, 2.4), R.uniform(Y0 + 0.8, Y1 - 0.8), R.uniform(0, 3.14)
            M = Matrix.Rotation(a, 3, "Z")
            k.box((x, y, z + 0.025), (R.uniform(0.7, 1.3), 0.16, 0.04), PLANK, (0.55, 0.5, 0.45), M, "z")
            k.sw([V((x, y, z + 0.006)) + M @ V((u, w, 0)) for u, w in ((-0.4, 0.2), (0.35, 0.18), (0.45, 0.34), (-0.3, 0.38))], "void")

def partition_y(k, H, x, y0, y1, z0, z1, d0, d1):
    """a wall from front to back with a doorway d0..d1"""
    top = z0 + 2.4
    for a, b, c, e in ((y0, d0, z0, z1), (d1, y1, z0, z1), (d0, d1, top, z1)):
        block(k, x - 0.08, a, c, x + 0.08, b, e, PLASTER, WALL); H.box(x - 0.08, a, c, x + 0.08, b, e, bottom=c > z0)
    for u in (d0 - 0.09, d1 + 0.09): block(k, x - 0.11, u - 0.09, z0, x + 0.11, u + 0.09, top, BEAM, skip="z")
    block(k, x - 0.11, d0 - 0.18, top, x + 0.11, d1 + 0.18, top + 0.18, BEAM)

def lamps(k):
    for n, (x, y, z) in list(k.empties.items()):
        if "lamp" in n:      # a hanging lamp where a light is named
            k.tube((x, y, z + 0.16), (x, y, z + 0.34), 0.012, 0.012, 3, IRON, cap=False)
            block(k, x - 0.09, y - 0.09, z - 0.1, x + 0.09, y + 0.09, z + 0.12, SWATCH, sw="lit"); block(k, x - 0.13, y - 0.13, z + 0.12, x + 0.13, y + 0.13, z + 0.17, IRON, (0.4, 0.4, 0.45))
            for dx in (-0.1, 0.1):
                for dy in (-0.1, 0.1): block(k, x + dx - 0.015, y + dy - 0.015, z - 0.12, x + dx + 0.015, y + dy + 0.015, z + 0.12, IRON, (0.4, 0.4, 0.45), skip="zZ")

# ---- the walls are not bare: skirting all round, and things hung where the wall is free
def skirting(k, G, z, holes):
    runs = [(0.0, G.L)]
    for u0, z0, u1, z1 in holes:
        if z0 > z + 0.25 or z1 < z: continue
        runs = [r for a, b in runs for r in ((a, min(b, u0 - 0.04)), (max(a, u1 + 0.04), b)) if r[1] - r[0] > 0.05]
    for a, b in runs:
        G.box((a + b) / 2, z + 0.09, 0.0, b - a, 0.18, 0.035, PLANK, (0.72, 0.6, 0.48), skip="Y")
        G.box((a + b) / 2, z + 0.19, 0.0, b - a, 0.025, 0.05, BEAM, skip="Y")

def panel_(k, G, u, z, w, h, o, name, t=1.0):
    k.sw([G.P(u - w / 2, z - h / 2, o), G.P(u + w / 2, z - h / 2, o), G.P(u + w / 2, z + h / 2, o), G.P(u - w / 2, z + h / 2, o)], name, (t, t, t))

def tapestry(k, G, u, z):
    field = recolour(k, ["dred", "navy", "dgreen", "purple"][int(u * 7) % 4])
    k.tube(G.P(u - 0.55, z + 1.02, 0.07), G.P(u + 0.55, z + 1.02, 0.07), 0.022, 0.022, 8, BEAM)
    for e in (-0.56, 0.56): lathe(k, *G.P(u + e, z + 0.99, 0.07), [(0.0, 0.0), (0.035, 0.025), (0.0, 0.055)], 8, BEAM)
    for i, (w, h, name) in enumerate(((0.94, 1.12, "amber"), (0.86, 1.04, "dbrown"), (0.8, 0.98, field), (0.58, 0.76, "sack"), (0.52, 0.7, field))): panel_(k, G, u, z + 0.45, w, h, 0.045 + i * 0.002, name, 0.8)
    for r, name, o in ((0.24, "sack", 0.058), (0.18, "dbrown", 0.06), (0.14, "amber", 0.062), (0.07, field, 0.064)):
        k.sw([G.P(u - r, z + 0.45, o), G.P(u, z + 0.45 - r * 1.3, o), G.P(u + r, z + 0.45, o), G.P(u, z + 0.45 + r * 1.3, o)], name, (0.85, 0.85, 0.85))
    for i in range(12):
        x = u - 0.46 + i * 0.077
        k.sw([G.P(x, z - 0.2, 0.046), G.P(x + 0.045, z - 0.2, 0.046), G.P(x + 0.045, z - 0.11, 0.046), G.P(x, z - 0.11, 0.046)], "amber", (0.75, 0.75, 0.75))

def picture(k, G, u, z):
    for w, h, o, name in ((0.66, 0.52, 0.03, "dbrown"), (0.58, 0.44, 0.034, "gold"), (0.52, 0.38, 0.038, "dusk")): panel_(k, G, u, z + 0.5, w, h, o, name)
    panel_(k, G, u, z + 0.37, 0.52, 0.12, 0.042, "olive")
    k.sw([G.P(u - 0.22, z + 0.42, 0.044), G.P(u + 0.06, z + 0.42, 0.044), G.P(u - 0.08, z + 0.62, 0.044)], "dgreen")
    k.sw([G.P(u - 0.02, z + 0.42, 0.045), G.P(u + 0.24, z + 0.42, 0.045), G.P(u + 0.12, z + 0.56, 0.045)], "teal")

def wall_shelf(k, G, u, z):
    G.box(u, z + 0.5, 0.0, 1.05, 0.045, 0.24, PLANK, (1.0, 0.85, 0.68), skip="Y")
    for e in (-0.4, 0.4): k.beam(G.P(u + e, z + 0.22, 0.02), G.P(u + e, z + 0.47, 0.2), 0.05, 0.045, G.U, BEAM)
    for i in range(3):
        p = G.P(u - 0.33 + i * 0.33, z + 0.52, 0.125); pots(k, p.x, p.y, p.z, int(u * 5) + i)

def hooks(k, G, u, z):
    G.box(u, z + 0.82, 0.0, 0.9, 0.11, 0.035, PLANK, (0.8, 0.65, 0.5), skip="Y")
    for e in (-0.32, 0.0, 0.32): k.tube(G.P(u + e, z + 0.82, 0.03), G.P(u + e, z + 0.85, 0.12), 0.014, 0.014, 6, IRON)
    col = recolour(k, "olive" if int(u * 3) % 2 else "navy")
    prof = [(-0.05, 0.82), (0.05, 0.82), (0.17, 0.66), (0.21, 0.3), (0.27, -0.12), (0.12, -0.06), (0.02, -0.14), (-0.1, -0.05), (-0.26, -0.13), (-0.2, 0.34), (-0.16, 0.66)]
    for i in range(len(prof)):      # a cloak in folds
        (a, b), (c, d) = prof[i], prof[(i + 1) % len(prof)]
        k.sw([G.P(u - 0.32, z + 0.55, 0.11), G.P(u - 0.32 + a, z + b, 0.06 + 0.035 * (i % 2)), G.P(u - 0.32 + c, z + d, 0.06 + 0.035 * ((i + 1) % 2))], col, (0.95 - 0.16 * (i % 2),) * 3)
    lathe(k, *G.P(u + 0.32, z + 0.56, 0.1), [(0.0, 0.0), (0.09, 0.05), (0.075, 0.17), (0.025, 0.24), (0.0, 0.27)], 12, sw="tan")

def herbs(k, G, u, z):
    k.tube(G.P(u - 0.5, z + 0.95, 0.09), G.P(u + 0.5, z + 0.95, 0.09), 0.02, 0.02, 8, BEAM)
    for i in range(4):
        x = u - 0.38 + i * 0.25
        k.tube(G.P(x, z + 0.95, 0.09), G.P(x, z + 0.8, 0.1), 0.007, 0.007, 4, PLANK, sw="tan", cap=False)
        if i % 2:      # a string of onions
            for j in range(4): lathe(k, *G.P(x + 0.03 * (j % 2), z + 0.74 - j * 0.085, 0.1), [(0.0, -0.045), (0.042, -0.015), (0.038, 0.02), (0.008, 0.055)], 10, sw="amber" if j % 2 else "tan")
        else:
            for j in range(14):
                a = j * 2.4; p = G.P(x + 0.07 * math.sin(a) * (j / 14), z + 0.78 - j * 0.019, 0.11 + 0.02 * math.cos(a))
                k.leafs(p, G.N, 0.075, 1, (0.8, 0.85, 0.55))

def dress(k, inners, floors, keep=()):
    """inners: (inner face, its holes) after the drawing up; keep: rectangles (x0, x1, y0, y1) where nothing may hang"""
    things = (tapestry, wall_shelf, hooks, picture, herbs); n = 0
    for G, holes in inners:
        for i, z in enumerate(floors):
            top = floors[i + 1] - 0.16 if i + 1 < len(floors) else None
            if top is None: continue
            skirting(k, G, z, holes)
            busy = [(u0 - 0.3, u1 + 0.3) for u0, z0, u1, z1 in holes if z0 < z + 2.3 and z1 > z + 0.9]
            u = 0.85
            while u < G.L - 0.75:
                p = G.P(u, 0, 0.15)
                if not any(a < u + 0.62 and b > u - 0.62 for a, b in busy) and not any(x0 < p.x < x1 and y0 < p.y < y1 for x0, x1, y0, y1 in keep):
                    if not (getattr(k, "poor", False) and n % 3 == 0): things[n % len(things)](k, G, u, z + 1.05)
                    n += 1; u += 2.3
                else: u += 0.3

def hearth(k, H, cx, cy, z):
    """a fire against the chimney stack at cx, cy, open towards -y"""
    block(k, cx - 0.85, cy - 0.9, z, cx + 0.85, cy - 0.4, z + 0.12, DRESSED, skip="z")
    for e in (-1, 1): block(k, cx + e * 0.72 - 0.13, cy - 0.75, z, cx + e * 0.72 + 0.13, cy - 0.4, z + 1.35, DRESSED, skip="z")
    block(k, cx - 0.9, cy - 0.85, z + 1.35, cx + 0.9, cy - 0.4, z + 1.55, BEAM)
    block(k, cx - 0.75, cy - 0.65, z + 1.55, cx + 0.75, cy - 0.4, z + 2.6, BRICK, (0.9, 0.85, 0.8), skip="zY")
    k.sw([V((cx - 0.59, cy - 0.41, z + 0.12)), V((cx + 0.59, cy - 0.41, z + 0.12)), V((cx + 0.59, cy - 0.41, z + 1.35)), V((cx - 0.59, cy - 0.41, z + 1.35))], "void")
    for dx, h in ((-0.22, 0.4), (0.0, 0.62), (0.2, 0.36), (-0.05, 0.3)):
        k.sw([V((cx + dx - 0.13, cy - 0.56, z + 0.2)), V((cx + dx + 0.13, cy - 0.56, z + 0.2)), V((cx + dx, cy - 0.56, z + 0.2 + h))], "orange" if h > 0.35 else "lit")
    for dx in (-0.2, 0.18): k.tube((cx + dx - 0.25, cy - 0.66, z + 0.18), (cx + dx + 0.25, cy - 0.5, z + 0.18), 0.06, 0.06, 6, BEAM)
    k.tube((cx - 0.3, cy - 0.62, z + 0.5), (cx - 0.3, cy - 0.62, z + 0.75), 0.13, 0.15, 8, IRON, (0.4, 0.4, 0.45))
    for i, c in enumerate(("terra", "cream", "terra")): jug(k, cx - 0.55 + i * 0.5, cy - 0.66, z + 1.55, c)
    H.box(cx - 0.9, cy - 0.9, z, cx + 0.9, cy - 0.4, z + 1.55)

def save(k, H, kind, door, rooms, stairs, w, d, h):
    out = os.path.join(HERE, "out")
    k.export(os.path.join(out, kind + "_in.glb")); H.export(os.path.join(out, kind + "_hull.glb"))
    wins = [{"n": w_["n"], "p": [round(c, 3) for c in w_["p"]], "w": round(w_["w"], 2), "h": round(w_["h"], 2), "out": [round(w_["out"].x, 2), round(w_["out"].y, 2)]} for w_ in k.windows]
    rect = lambda a, b, c, e: [[round(a, 2), round(c, 2)], [round(b, 2), round(c, 2)], [round(b, 2), round(e, 2)], [round(a, 2), round(e, 2)]]
    json.dump({"in": True, "windows": wins, "w": w, "d": d, "h": round(h, 2), "door": door,
               "axes": "x right, y back: front to -y (glb z = -y); door = [x, y, width, height], sill at 0.18",
               "rooms": [{"k": n, "z": round(z, 2), "h": round(hh, 2), "o": rect(*r)} for n, z, hh, r in rooms],
               "stairs": [{"from": round(a, 2), "to": round(b, 2), "p": [round(x, 2), round(y0_, 2)], "top": [round(x, 2), round(y1_, 2)]} for a, b, x, y0_, y1_ in stairs]},
              open(os.path.join(out, kind + ".json"), "w"), indent=1)

# ---------------------------------------------------------------- the dressed-stone house: hall and kitchen, bedroom and library, store under the roof

# ---------------------------------------------------------------- the half-timbered house
