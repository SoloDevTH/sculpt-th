"""Walls with openings, windows, doors, timber frames, roofs, chimneys and the things on a house.  Uses kit.K."""
import math
from mathutils import Vector as V, Matrix
from kit import *

class Face:
    """one side of a house: from p0 to p1 (x,y) seen from outside left to right"""
    def __init__(s, k, p0, p1):
        s.k = k; s.p0 = V((p0[0], p0[1], 0)); d = V((p1[0] - p0[0], p1[1] - p0[1], 0)); s.L = d.length; s.U = d / s.L; s.N = s.U.cross(Z).normalized()
        s.holes = []
        if not hasattr(k, "faces"): k.faces = []; k.filled = []
        k.faces.append(s)
    def P(s, u, z, o=0.0): return s.p0 + s.U * u + Z * z + s.N * o
    def q(s, u0, z0, u1, z1, o=0.0): return [s.P(u0, z0, o), s.P(u1, z0, o), s.P(u1, z1, o), s.P(u0, z1, o)]
    def box(s, u, z, o, w, h, d, cell, tint=(1, 1, 1), skip="Y", sw=None):
        """a box on the wall: middle at u, z; from o out by d"""
        M = Matrix((s.U, -s.N, Z)).transposed()
        s.k.box(s.P(u, z, o + d / 2), (w, d, h), cell, tint, M, skip, sw=sw)
    def beam(s, u0, z0, u1, z1, w=0.22, d=0.09, o=0.0, tint=None):
        s.k.beam(s.P(u0, z0, o), s.P(u1, z1, o), w, d, s.N, tint=tint)
    def panel(s, z0, z1, cell, u0=0.0, u1=None, tint=(1, 1, 1), holes=None, o=0.0):
        """the wall itself, without the openings"""
        if holes is None: s.paneled = (z0, z1, cell)
        u1 = s.L if u1 is None else u1; H = s.holes if holes is None else holes
        us = sorted({u0, u1} | {min(u1, max(u0, v)) for h in H for v in (h[0], h[2])}); zs = sorted({z0, z1} | {min(z1, max(z0, v)) for h in H for v in (h[1], h[3])})
        for j in range(len(zs) - 1):
            zc = (zs[j] + zs[j + 1]) / 2; run = None
            for i in range(len(us) - 1):
                uc = (us[i] + us[i + 1]) / 2
                inside = any(h[0] < uc < h[2] and h[1] < zc < h[3] for h in H)
                if not inside and run is None: run = us[i]
                if run is not None and (inside or i == len(us) - 2):
                    end = us[i] if inside else us[i + 1]
                    if end - run > 1e-4: s.k.poly(s.p0 + s.N * o, s.U, Z, [(run, zs[j]), (end, zs[j]), (end, zs[j + 1]), (run, zs[j + 1])], cell, tint)
                    run = None
    def tri(s, pts, cell, tint=(1, 1, 1), o=0.0): s.k.poly(s.p0 + s.N * o, s.U, Z, pts, cell, tint)
    def reveal(s, u0, z0, u1, z1, depth, cell, tint=(0.8, 0.8, 0.8), back=True):
        k = s.k
        for a, b in (((u0, z1), (u0, z0)), ((u1, z0), (u1, z1)), ((u0, z0), (u1, z0)), ((u1, z1), (u0, z1))):
            k.quad(s.P(*b, -depth), s.P(*a, -depth), s.P(*a), s.P(*b), cell, tint)      # faces the opening: seen through before, the house was hollow to the eye
        if back: k.sw(s.q(u0 - 0.03, z0 - 0.03, u1 + 0.03, z1 + 0.03, -depth - 0.012), "void")      # and dark behind it (not across a way through)
        k.filled.append((s.p0.copy(), s.U.copy(), (round(u0, 3), round(z0, 3))))
    def hole(s, u, z, w, h): s.holes.append((u - w / 2, z, u + w / 2, z + h)); return s.holes[-1]

    # ---------- openings (call hole() for each before panel(); these fill them)
    def window(s, u, z, w, h, lead=False, shut=None, wall=PLASTER, frame=(1, 1, 1), boarded=False, sill=True, flower=False, lintel=True, hang=False):
        k = s.k; u0, u1, z1 = u - w / 2, u + w / 2, z + h
        if k.far:
            k.quad(*s.q(u0, z, u1, z1, -0.05), LEAD)
            return
        T = getattr(k, "inside", 0)
        s.reveal(u0, z, u1, z1, T or 0.18, wall, back=not T)
        if T: s.lattice(u, z, w, h)
        elif boarded:
            k.sw(s.q(u0, z, u1, z1, -0.17), "void")
            for i, t in enumerate((0.2, 0.52, 0.8)):
                a = k.rnd(-0.16, 0.16); s.beam(u0 - 0.12, z + h * t - a, u1 + 0.12, z + h * t + a, 0.2, 0.05, -0.02 + i * 0.012)
                if T: k.sw([s.P(u1, z + h * t + a - 0.1, -0.165), s.P(u0, z + h * t - a - 0.1, -0.165), s.P(u0, z + h * t - a + 0.1, -0.165), s.P(u1, z + h * t + a + 0.1, -0.165)], "dbrown")
        else:
            k.quad(*s.q(u0, z, u1, z1, -0.14), LEAD if lead else LEAD, (1, 1, 1) if lead else (1.25, 1.25, 1.25))
            s.box(u, z + h / 2, -0.14, 0.07, h, 0.06, BEAM, (1.1, 1.1, 1.1))
            s.box(u, z + h * 0.62, -0.14, w, 0.06, 0.06, BEAM, (1.1, 1.1, 1.1))
        f = 0.12
        for c, zz, ww, hh in ((u0 - f / 2 + 0.01, z + h / 2, f, h), (u1 + f / 2 - 0.01, z + h / 2, f, h)): s.box(c, zz, -0.06, ww, hh, 0.14, BEAM, frame)
        if lintel: s.box(u, z1 + 0.08, -0.04, w + 0.36, 0.17, 0.17, BEAM, frame)
        if sill: s.box(u, z - 0.07, -0.04, w + 0.34, 0.13, 0.24, BEAM, frame)
        if getattr(k, "shutters", False) and not boarded: s.shutters(u, z, w, h, shut or (0.9, 0.82, 0.75), broken=hang)
        elif shut:
            for side in (-1, 1):
                sw_ = w * 0.5; cu = (u0 - f - sw_ / 2) if side < 0 else (u1 + f + sw_ / 2)
                tilt = 0.0; dz = 0.0
                if hang and side > 0: tilt = -0.28; dz = -0.22
                M = Matrix((s.U, -s.N, Z)).transposed() @ Matrix.Rotation(tilt, 3, "Y")
                c = s.P(cu, z + h / 2 + dz, 0.05)
                k.box(c, (sw_, 0.07, h), PLANK, shut, M, "Y")
                for zz in (-h * 0.3, h * 0.3): k.box(c + M @ V((0, -0.05, zz)), (sw_ * 0.92, 0.03, 0.09), BEAM, (0.8, 0.8, 0.8), M, "Y")
        if flower: s.flowerbox(u, z - 0.14, w + 0.2)
    def shutters(s, u, z, w, h, tint, broken=False, rz=0.0):
        """two leaves hinged at the sides of the opening, opening outwards by 165 degrees.  Inside a walk-in house they are
        nodes of their own, shut at rotation 0; elsewhere they are drawn folded back, exactly where they are when turned open"""
        k = s.k; moving = getattr(k, "inside", 0); lw = w / 2 + 0.02; O = 0.125
        if moving:
            n = len(k.windows) + 1; k.windows.append({"n": n, "p": s.P(u, z + h / 2), "w": w, "h": h, "out": s.N.copy()})
        if broken:      # the right leaf has lost a hinge and hangs: it moves no more
            M = Matrix((s.U, -s.N, Z)).transposed() @ Matrix.Rotation(-0.28, 3, "Y")
            k.box(s.P(u + w / 2 + 0.12 + lw / 2, z + h / 2 - 0.22, 0.14), (lw, 0.05, h), PLANK, tint, M, "")
        for side, tag in ((-1, "l"),) if broken else ((-1, "l"), (1, "r")):
            hinge = s.P(u + side * (w / 2 + 0.02), z, O)
            a = 0.0 if moving else math.radians(165)
            X = s.U * (-side * math.cos(a)) + s.N * math.sin(a)      # from the hinge to the free edge
            Y = X.cross(Z) * -side                                   # the face that is outwards when shut
            old = k.part
            if moving: k.part = "window_%d_%s" % (n, tag); k.origins[k.part] = tuple(hinge)
            M = Matrix((X, Y, Z)).transposed()
            if M.determinant() < 0: M = Matrix((X, -Y, Z)).transposed()
            if rz:      # under a round head: the leaf follows the arch
                top = lambda x: h - rz + rz * math.sqrt(max(0.0, 1 - ((lw - x) / lw) ** 2))
                pts = [(0.004, 0.005), (lw - 0.004, 0.005)] + [(lw * t - 0.004 * (t > 0.99), top(lw * t)) for t in (1.0, 0.75, 0.5, 0.25, 0.08)] + [(0.004, h - rz)]
                k.extrude(hinge, X, Z, Y, pts, 0.05, PLANK, tint)
            else: k.box(hinge + X * (lw / 2) + Z * (h / 2), (lw - 0.008, 0.05, h - 0.01), PLANK, tint, M, "")
            for zz in (h * 0.16, h * 0.62):      # battens: behind when shut, seen when folded back
                k.box(hinge + X * (lw / 2) + Z * zz - Y * 0.037, (lw * 0.9, 0.025, 0.09), BEAM, (0.8, 0.8, 0.8), M, "")
            k.part = old
    def lattice(s, u, z, w, h):
        """no pane: a lead lattice one looks through, seen from both sides"""
        k = s.k; u0, u1, z1 = u - w / 2, u + w / 2, z + h
        def bar(a, b, o=-0.15, t=0.016):
            d = V((-(b[1] - a[1]), b[0] - a[0])).normalized() * t
            q = [s.P(a[0] - d.x, a[1] - d.y, o), s.P(b[0] - d.x, b[1] - d.y, o), s.P(b[0] + d.x, b[1] + d.y, o), s.P(a[0] + d.x, a[1] + d.y, o)]
            k.sw(q, "dgrey"); k.sw(q[::-1], "dgrey")
        for sg in (1, -1):      # u * sg + z = c, cut to the opening
            c = -h; n = 0.34
            while c < w + h:
                a, b = max(0.0, c), min(w, c + h)
                if b - a > 0.05: bar((u0 + a if sg > 0 else u1 - a, z + a - c), (u0 + b if sg > 0 else u1 - b, z + b - c))
                c += n
        for q in (((u, z), (u, z1)), ((u0, z + h * 0.62), (u1, z + h * 0.62))): bar(q[0], q[1], -0.14, 0.035)
    def flowerbox(s, u, z, w):
        k = s.k
        if k.far: return
        s.box(u, z - 0.14, 0.14, w, 0.24, 0.24, PLANK, (1.35, 0.85, 0.7))
        n = int(w / 0.22)
        for i in range(n):
            uu = u - w / 2 + (i + 0.5) * w / n
            k.leafs(s.P(uu, z + 0.06, 0.26), s.N, 0.17, 1)
            for _ in range(2):
                p = s.P(uu + k.rnd(-0.1, 0.1), z + k.rnd(0.02, 0.22), 0.4 + k.rnd(-0.03, 0.03)); r = 0.045; c = k.R.choice(["white", "white", "red", "orange", "pink"])
                k.sw([p - s.U * r, p - Z * r, p + s.U * r, p + Z * r], c)
    def door(s, u, z, w=1.42, h=2.38, arch=True, stone=True, wall=PLASTER):
        """the opening (cut as a rectangle), its frame, and the leaf as a part of its own"""
        k = s.k; u0, u1 = u - w / 2, u + w / 2; spring = z + h - (0.45 if arch else 0)
        curve = [(u1, spring)]
        if arch:
            for i in range(1, 8): a = math.pi * i / 8; curve.append((u + math.cos(a) * w / 2, spring + math.sin(a) * 0.45))
        curve.append((u0, spring if arch else z + h))
        if k.far: k.quad(*s.q(u0, z, u1, z + h, -0.1), PLANK); return
        T = getattr(k, "inside", 0) if (w, z) == (1.42, 0.18) else 0      # the one door a walker goes through
        big = getattr(k, "bigdoor", None)      # a great door of two leaves a walker goes through (the castle)
        s.reveal(u0, z, u1, z + h, big[1] if big else T or 0.22, wall, back=not (T or big))
        if arch:      # the wall fills the corners of the hole above the curve
            top = z + h
            for i in range(len(curve) - 1):
                (a, za), (b, zb) = curve[i], curve[i + 1]
                k.poly(s.p0, s.U, Z, [(b, zb), (a, za), (a, top + 0.001), (b, top + 0.001)], wall)
        if big: s.leaves(big[0], u, z, w, h, spring if arch else z + h, arch)
        else:
            old = k.part; k.part = getattr(k, "doorpart", "door")
            leaf = [(u0, z), (u1, z)] + curve
            k.poly(s.p0 - s.N * 0.15, s.U, Z, leaf, PLANK, (1, 1, 1)) if False else None
            n = 6
            for i in range(n):
                a, b = u0 + i * w / n, u0 + (i + 1) * w / n
                def top_at(x):
                    if not arch: return z + h
                    return spring + 0.45 * math.sqrt(max(0, 1 - ((x - u) / (w / 2)) ** 2))
                t = k.rnd(0.85, 1.12); o = -0.15
                ov = k.R.random() * 0.5
                k.raw([s.P(a, z, o), s.P(b - 0.015, z, o), s.P(b - 0.015, max(spring, top_at(b - 0.015)), o), s.P(a, max(spring, top_at(a)), o)], BEAM, [(ov, 0), (ov, 0.1), (ov + 0.9, 0.1), (ov + 0.9, 0)], (t * 1.15, t * 1.15, t * 1.15))
            if T:
                def top(x): return spring + 0.45 * math.sqrt(max(0, 1 - ((x - u) / (w / 2)) ** 2)) if arch else z + h
                n = 7
                for i in range(n):      # boards, butted: nothing shows between them, from either side
                    a, b = u0 + i * w / n, u0 + (i + 1) * w / n; o = 0.13 * (i % 5); c = 0.78 + 0.09 * ((i * 5) % 3)
                    j = (i * 3) % 8; uv = [(o, j / 8 + 0.022), (o, j / 8 + 0.105), (o + 0.4, j / 8 + 0.105), (o + 0.4, j / 8 + 0.022)]
                    k.raw([s.P(b, z, -0.215), s.P(a, z, -0.215), s.P(a, top(a), -0.215), s.P(b, top(b), -0.215)], BEAM, [uv[0], uv[1], uv[2], uv[3]], (c * 1.1, c, c * 0.9))
                    k.raw([s.P(a, z, -0.153), s.P(b, z, -0.153), s.P(b, top(b), -0.153), s.P(a, top(a), -0.153)], PLANK, uv, (c, c * 0.95, c * 0.88))
                    if i: k.sw([s.P(a + 0.006, z, -0.216), s.P(a - 0.006, z, -0.216), s.P(a - 0.006, top(a) - 0.02, -0.216), s.P(a + 0.006, top(a) - 0.02, -0.216)], "dbrown")
                ring_ = [(u0, z), (u1, z)] + curve      # the edge all round
                for (a, za), (b, zb) in zip(ring_, ring_[1:] + ring_[:1]):
                    k.sw([s.P(a, za, -0.215), s.P(b, zb, -0.215), s.P(b, zb, -0.153), s.P(a, za, -0.153)], "dbrown")
                for zz in (z + 0.4, spring - 0.3): s.box(u, zz, -0.25, w - 0.12, 0.16, 0.036, PLANK, (1.0, 0.85, 0.66), "")
                k.beam(s.P(u0 + 0.12, z + 0.5, -0.232), s.P(u1 - 0.12, spring - 0.4, -0.232), 0.13, 0.03, -s.N, PLANK, (0.95, 0.8, 0.62))
                for zz in (z + 0.4, spring - 0.3):
                    for x in (u0 + 0.14, u0 + 0.4, u0 + 0.66, u1 - 0.18): s.box(x, zz, -0.262, 0.035, 0.035, 0.012, IRON, (0.7, 0.7, 0.75), "")
                    s.box(u0 + 0.35, zz, -0.256, 0.62, 0.05, 0.008, IRON, (0.45, 0.45, 0.5), "")
                s.box(u1 - 0.2, z + 1.15, -0.255, 0.22, 0.05, 0.03, IRON, (0.5, 0.5, 0.55), "")      # the latch
                k.origins[k.part] = tuple(s.P(u0, z, -0.185))
            else: k.sw(s.q(u0, z, u1, z + h, -0.19), "void")
            for zz in (z + 0.45, spring - 0.25):
                s.box(u0 + 0.5, zz, -0.15, 0.95, 0.09, 0.03, IRON, (0.55, 0.55, 0.6))
                s.box(u0 + 0.98, zz, -0.15, 0.09, 0.19, 0.035, IRON, (0.55, 0.55, 0.6))
                for x in (0.12, 0.4, 0.68): s.box(u0 + x, zz, -0.115, 0.05, 0.05, 0.02, IRON, (1.5, 1.5, 1.5))
            ring = s.P(u1 - 0.3, z + 1.1, -0.1)
            for i in range(8):
                a, b = 6.283 * i / 8, 6.283 * (i + 1) / 8
                k.tube(ring + s.U * math.cos(a) * 0.11 + Z * math.sin(a) * 0.11, ring + s.U * math.cos(b) * 0.11 + Z * math.sin(b) * 0.11, 0.022, 0.022, 4, IRON, (0.4, 0.4, 0.45), cap=False)
            k.part = old
        if stone:      # quoins at the jambs and the ring of the arch
            y = z; i = 0
            while y < spring - 0.05:
                hh = min(k.rnd(0.34, 0.46), spring - y); ww = 0.42 if i % 2 else 0.28
                for side, e in ((-1, u0), (1, u1)): s.box(e + side * ww / 2, y + hh / 2, -0.05, ww - 0.02, hh - 0.035, 0.14, DRESSED, k.tint(0.1))
                y += hh; i += 1
            if arch:
                m = 9
                for i in range(m):
                    a, b = math.pi * i / m + 0.015, math.pi * (i + 1) / m - 0.015
                    P = lambda t, r: (math.cos(t) * (w / 2 + r), spring + math.sin(t) * (0.45 + r) - spring)
                    pts = [P(a, 0.0), P(a, 0.34), P(b, 0.34), P(b, 0.0)]
                    k.extrude(s.P(u, spring, 0.02), s.U, Z, s.N, pts[::-1] if False else pts, 0.14, DRESSED, k.tint(0.1))
            else: s.box(u, z + h + 0.14, -0.05, w + 0.7, 0.28, 0.16, DRESSED, k.tint(0.08))
        else:
            for e in (u0 - 0.09, u1 + 0.09): s.box(e, z + h / 2, -0.06, 0.18, h, 0.16, BEAM, (0.95, 0.95, 0.95))
            s.box(u, z + h + 0.11, -0.04, w + 0.6, 0.22, 0.2, BEAM)
    def leaves(s, name, u, z, w, h, spring, arch):
        """two leaves, hinged at the jambs: nodes name and name_r.  Takes the same random numbers as the one leaf, so that nothing else outside moves"""
        k = s.k; u0, u1 = u - w / 2, u + w / 2; old = k.part
        tints = []
        for i in range(6): tints.append((k.rnd(0.85, 1.12), k.R.random() * 0.5))
        top = lambda x: spring + 0.45 * math.sqrt(max(0, 1 - ((x - u) / (w / 2)) ** 2)) if arch else z + h
        for side, a0, a1, node in ((-1, u0, u - 0.006, name), (1, u + 0.006, u1, name + "_r")):
            k.part = node; k.origins[node] = tuple(s.P(u0 if side < 0 else u1, z, -0.19)); n = 5
            for i in range(n):
                a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; t, ov = tints[(i + (0 if side < 0 else 3)) % 6]; t *= 1.15
                uv = [(ov, 0.0), (ov, 0.1), (ov + 0.9, 0.1), (ov + 0.9, 0.0)]
                k.raw([s.P(a, z, -0.15), s.P(b - 0.015, z, -0.15), s.P(b - 0.015, top(b - 0.015), -0.15), s.P(a, top(a), -0.15)], BEAM, uv, (t, t, t))
                k.raw([s.P(b, z, -0.27), s.P(a, z, -0.27), s.P(a, top(a), -0.27), s.P(b, top(b), -0.27)], BEAM, uv, (t * 0.8, t * 0.76, t * 0.72))
                k.sw([s.P(b - 0.016, z, -0.152), s.P(b, z, -0.152), s.P(b, top(b), -0.152), s.P(b - 0.016, top(b - 0.016), -0.152)], "dbrown")
            edge = [(a0, z), (a1, z)] + [(a1 + (a0 - a1) * i / 8, top(a1 + (a0 - a1) * i / 8)) for i in range(9)]
            for (p, zp), (q, zq) in zip(edge, edge[1:] + edge[:1]): k.sw([s.P(p, zp, -0.15), s.P(q, zq, -0.15), s.P(q, zq, -0.27), s.P(p, zp, -0.27)], "dbrown")
            mid, ww = (a0 + a1) / 2, a1 - a0
            for zz in (z + 0.6, z + (spring - z) * 0.55, spring - 0.3):
                for o, d in ((-0.15, 0.035), (-0.305, 0.035)):
                    s.box(mid, zz, o, ww - 0.12, 0.16, d, IRON, (0.55, 0.55, 0.6), "")
                    for m in range(6): s.box(a0 + 0.2 + m * (ww - 0.4) / 5, zz, o + (d if o > -0.2 else -0.03), 0.09, 0.09, 0.03, IRON, (1.4, 1.4, 1.4), "")
            for o in (-0.08, -0.34):
                ring = s.P(u + side * 0.3, z + 1.25, o)
                for i in range(10):
                    a, b = 6.283 * i / 10, 6.283 * (i + 1) / 10
                    k.tube(ring + s.U * math.cos(a) * 0.17 + Z * math.sin(a) * 0.17, ring + s.U * math.cos(b) * 0.17 + Z * math.sin(b) * 0.17, 0.032, 0.032, 5, IRON, (0.4, 0.4, 0.45), cap=False)
        k.part = old

    def arched(s, u, z, w=1.15, h=1.6, wall=CREAM, lights=2, shut=None, frame=(1.05, 0.86, 0.68)):
        """a window with a round head in carved stone, two narrow lights and a small round one above (call hole(u, z, w, h) first)"""
        k = s.k; u0, u1 = u - w / 2, u + w / 2; r = w / 2; rz = min(r, h * 0.4); sp = z + h - rz
        if k.far: k.quad(*s.q(u0, z, u1, z + h, -0.05), LEAD); return
        T = getattr(k, "inside", 0)
        s.reveal(u0, z, u1, z + h, T or 0.2, wall, back=not T)
        if T:
            s.lattice(u, z, w, h)
            for i in range(8):      # the wall over the head, seen from within
                a, b = math.pi * i / 8, math.pi * (i + 1) / 8
                (p, zp), (q, zq) = [(u + math.cos(t) * r, sp + math.sin(t) * rz) for t in (a, b)]
                k.poly(s.p0 - s.N * T, s.U, Z, [(q, zq), (p, zp), (p, z + h + 0.001), (q, z + h + 0.001)][::-1], PLASTER, (0.97, 0.93, 0.85))
        else: k.quad(*s.q(u0, z, u1, z + h, -0.16), LEAD, (0.85, 0.85, 0.9))
        if getattr(k, "shutters", False): s.shutters(u, z, w, h, shut or (0.9, 0.82, 0.75), rz=rz)
        big = getattr(k, 'big', False); na, ns = (4, 3) if big else (8, 7)
        if big: lights = 1
        arc = [(u + math.cos(math.pi * i / na) * r, sp + math.sin(math.pi * i / na) * rz) for i in range(na + 1)]
        for (a, za), (b, zb) in zip(arc, arc[1:]): k.poly(s.p0, s.U, Z, [(b, zb), (a, za), (a, z + h + 0.001), (b, z + h + 0.001)], wall)
        for i in range(ns):      # the stone ring over the head
            a, b = math.pi * i / ns + 0.01, math.pi * (i + 1) / ns - 0.01
            P = lambda t, e: (math.cos(t) * (r + e), math.sin(t) * (rz + e))
            k.extrude(s.P(u, sp, 0.02), s.U, Z, s.N, [P(a, -0.02), P(a, 0.2), P(b, 0.2), P(b, -0.02)], 0.13, DRESSED, (frame[0] * k.rnd(0.9, 1.1), frame[1], frame[2]))
        for e, side in ((u0, -1), (u1, 1)): s.box(e + side * 0.07, z + (sp - z) / 2, -0.04, 0.17, sp - z, 0.13, DRESSED, frame)
        s.box(u, z - 0.09, -0.04, w + 0.46, 0.17, 0.26, DRESSED, frame)
        if lights == 2:
            s.box(u, z + (sp - z) / 2, -0.12, 0.1, sp - z, 0.08, DRESSED, frame)
            for c in (u - r / 2, u + r / 2):
                for i in range(5):
                    a, b = math.pi * i / 5, math.pi * (i + 1) / 5
                    k.beam(s.P(c + math.cos(a) * r / 2, sp - 0.14 + math.sin(a) * 0.2, -0.13), s.P(c + math.cos(b) * r / 2, sp - 0.14 + math.sin(b) * 0.2, -0.13), 0.07, 0.07, s.N, DRESSED, frame)
            for i in range(0 if big else 8):
                a, b = 6.283 * i / 8, 6.283 * (i + 1) / 8
                k.beam(s.P(u + math.cos(a) * 0.13, sp + rz * 0.55 + math.sin(a) * 0.13, -0.13), s.P(u + math.cos(b) * 0.13, sp + rz * 0.55 + math.sin(b) * 0.13, -0.13), 0.06, 0.06, s.N, DRESSED, frame)
        if shut and not getattr(k, "shutters", False):
            M = Matrix((s.U, -s.N, Z)).transposed()
            for side in (-1, 1): k.box(s.P(u + side * (r + 0.14 + w * 0.24), z + (sp - z) / 2, 0.05), (w * 0.48, 0.07, sp - z), PLANK, shut, M, "Y")

    def steps(s, u, z, w=2.1):
        if z < 0.05: return
        s.box(u, z / 2, 0.0, w, z, 0.55, DRESSED, s.k.tint(0.08), "Yz")
        s.box(u, z / 4, 0.0, w + 0.45, z / 2, 0.88, DRESSED, s.k.tint(0.08), "Yz")

    # ---------- what is on a wall
    def stones(s, z0, z1, share=0.1, cell=RUBBLE):
        """single stones that stand out of the wall"""
        k = s.k
        if k.far: return
        n = int(s.L * (z1 - z0) * share * 2.2)
        for _ in range(n):
            w, h = k.rnd(0.28, 0.6), k.rnd(0.18, 0.3); u = k.rnd(w / 2, s.L - w / 2); z = k.rnd(z0 + h / 2, z1 - h / 2)
            if any(a - w / 2 - 0.2 < u < c + w / 2 + 0.2 and b - h / 2 - 0.2 < z < d + h / 2 + 0.2 for a, b, c, d in s.holes): continue
            f = k.rnd(0.82, 1.18)
            s.k.box(s.P(u, z, 0.0), (w, 0.09, h), DRESSED, (f, f * 0.98, f * 0.94), Matrix((s.U, -s.N, Z)).transposed(), "Y")
    def quoins(s, z0, z1, ends=(0, 1)):
        k = s.k
        if k.far: return
        for e in ends:
            z = z0; i = 0
            while z < z1 - 0.1:
                h = min(k.rnd(0.34, 0.46), z1 - z); w = 0.62 if i % 2 else 0.36
                u = w / 2 - 0.05 if e == 0 else s.L - w / 2 + 0.05
                s.box(u, z + h / 2, -0.02, w, h - 0.04, 0.08, DRESSED, k.tint(0.12), "Y"); z += h; i += 1
    def patch(s, u, z, ru, rz, cell=BRICK, loose=5):
        """the plaster is gone here: the brick shows, with a ragged edge"""
        k = s.k
        if k.far: return
        n = 20; pts = []; f0, f1, f2 = k.rnd(0, 6.28), k.rnd(0, 6.28), k.rnd(0, 6.28); lean = k.rnd(-.35, .35)
        for i in range(n):      # a soft lobed outline, no star
            a = 6.283 * i / n; r = .86 + .17 * math.sin(2 * a + f0) + .11 * math.sin(3 * a + f1) + .05 * math.sin(7 * a + f2) + k.rnd(-.035, .035); x_, z_ = math.cos(a) * ru * r, math.sin(a) * rz * r; pts.append((u + x_ + lean * z_, z + z_))
        for _ in range(1):      # one crack running out of it
            a = k.rnd(0, 6.28); p = (u + math.cos(a) * ru * 0.8, z + math.sin(a) * rz * 0.8)
            for _ in range(4):
                a += k.rnd(-0.6, 0.6); q = (p[0] + math.cos(a) * 0.22, p[1] + math.sin(a) * 0.22)
                d = V((-(q[1] - p[1]), q[0] - p[0])).normalized() * 0.011
                k.sw([s.P(p[0] - d.x, p[1] - d.y, 0.014), s.P(q[0], q[1], 0.014), s.P(p[0] + d.x, p[1] + d.y, 0.014)], "dusk"); p = q
        k.poly(s.p0 + s.N * 0.012, s.U, Z, pts, cell); tn = tuple(v * .93 for v in getattr(k, "plaster_tint", (.78, .76, .72)))
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]; ex = lambda p, f: (u + (p[0] - u) * f, z + (p[1] - z) * f); c, d = ex(a, 1.05), ex(b, 1.05)
            k.raw([s.P(a[0], a[1], 0.0), s.P(c[0], c[1], 0.034), s.P(d[0], d[1], 0.034), s.P(b[0], b[1], 0.0)], PLASTER, [(0.2, 0.2), (0.3, 0.2), (0.3, 0.3), (0.2, 0.3)], tuple(v * (1.05 if (a[1] + b[1]) / 2 < z else .7) for v in tn))
        for _ in range(loose):
            s.box(u + k.rnd(-ru, ru) * 0.7, z + k.rnd(-rz, rz) * 0.7, 0.0, 0.26, 0.09, 0.06, BRICK, k.tint(0.2))
    def ivy(s, u, z, h, w=0.5, dense=1.0):
        k = s.k
        u_ = u; y = z
        while y < z + h:
            u_ += k.rnd(-0.18, 0.18); y += 0.22
            for _ in range(max(1, int(dense * 2))):
                k.leafs(s.P(u_ + k.rnd(-w, w) * (1 - (y - z) / h * 0.6), y, 0.14), s.N, 0.22, 1, (0.95, 1, 0.9))
    def lantern(s, u, z):
        k = s.k
        if k.far: return
        s.beam(u, z + 0.42, u, z + 0.1, 0.1, 0.05, 0.0, (0.4, 0.4, 0.4))
        k.box(s.P(u, z + 0.42, 0.22), (0.05, 0.42, 0.05), IRON, (0.5, 0.5, 0.55), Matrix((s.U, -s.N, Z)).transposed())
        s.box(u, z + 0.12, 0.3, 0.24, 0.34, 0.24, SWATCH, (1, 1, 1), "", "lit")
        for du in (-0.13, 0.13):
            for o in (0.29, 0.53): s.box(u + du, z + 0.12, o, 0.035, 0.38, 0.035, IRON, (0.4, 0.4, 0.45), "")
        s.box(u, z + 0.33, 0.26, 0.34, 0.08, 0.34, IRON, (0.45, 0.45, 0.5), "")
        s.box(u, z - 0.08, 0.3, 0.22, 0.06, 0.24, IRON, (0.45, 0.45, 0.5), "")
    def drainpipe(s, u, z1, z0=0.15):
        k = s.k
        if k.far: return
        c = (0.95, 0.98, 1.05)
        k.tube(s.P(u, z0 + 0.25, 0.16), s.P(u, z1 - 0.35, 0.16), 0.085, 0.085, 6, IRON, c)
        k.tube(s.P(u, z1 - 0.35, 0.16), s.P(u, z1, 0.48), 0.085, 0.085, 6, IRON, c)
        k.tube(s.P(u, z0 + 0.25, 0.16), s.P(u, z0, 0.42), 0.085, 0.085, 6, IRON, c)
        y = z0 + 0.8
        while y < z1 - 0.5: k.tube(s.P(u, y, 0.16), s.P(u, y + 0.1, 0.16), 0.115, 0.115, 6, IRON, (0.7, 0.72, 0.8)); y += 1.5
    def brackets(s, us, z, out, drop=0.55, w=0.2):
        """curved wooden corbels under what stands out above"""
        k = s.k
        if k.far: return
        for u in us:
            prof = [(0, 0), (0, -drop), (0.12, -drop), (0.16, -drop * 0.62), (out * 0.55, -drop * 0.36), (out * 0.88, -drop * 0.24), (out, -0.02), (out, 0)]
            k.extrude(s.P(u, z), s.N, Z, s.U, prof, w, BEAM, k.tint(0.1))

def roof_plane(k, eL, eR, rL, rR, cell, holes=(), ch=0.4, eave=True, moss=0.0, under=True):
    """one slope: eave from eL to eR (seen from outside, left to right), ridge ends rL above eL and rR above eR"""
    eL, eR, rL, rR = map(V, (eL, eR, rL, rR)); U = (eR - eL).normalized(); up = (rL - eL); up -= U * up.dot(U); S = up.length; Vv = up / S; N = U.cross(Vv).normalized()
    two = lambda p: ((p - eL).dot(U), (p - eL).dot(Vv))
    quad = [two(eL), two(eR), two(rR), two(rL)]
    def xs(v):
        t = v / S
        return (quad[0][0] + (quad[3][0] - quad[0][0]) * t, quad[1][0] + (quad[2][0] - quad[1][0]) * t)
    P = lambda u, v, l: eL + U * u + Vv * v + N * l
    if under and holes and getattr(k, "inside", 0):      # seen from within: boards everywhere but at the holes
        nu, nv = max(1, round((quad[1][0] - quad[0][0]) / 0.6)), max(1, round(S / 0.6))
        for i in range(nu):
            for j in range(nv):
                u0, u1 = quad[0][0] + (quad[1][0] - quad[0][0]) * i / nu, quad[0][0] + (quad[1][0] - quad[0][0]) * (i + 1) / nu
                v0, v1 = S * j / nv, S * (j + 1) / nv; c = ((u0 + u1) / 2, (v0 + v1) / 2)
                if any(min(p[0] for p in h) + 0.2 < c[0] < max(p[0] for p in h) - 0.2 and min(p[1] for p in h) + 0.2 < c[1] < max(p[1] for p in h) - 0.2 for h in holes): continue
                k.quad(P(u1, v0, -0.12), P(u0, v0, -0.12), P(u0, v1, -0.12), P(u1, v1, -0.12), PLANK, (0.55, 0.55, 0.55))
    if under:      # the boards under the roof
        for a, b in ((0, 1),):
            k.quad(P(*quad[1], -0.12), P(*quad[0], -0.12), P(*quad[3], -0.12), P(*quad[2], -0.12), PLANK, (0.55, 0.55, 0.55)) if not holes else None
    def holed(u, v):
        for h in holes:
            inside = False; n = len(h)
            for i in range(n):
                (a, b), (c, d) = h[i], h[(i + 1) % n]
                if (b > v) != (d > v) and u < (c - a) * (v - b) / (d - b) + a: inside = not inside
            if inside: return True
        return False
    if k.far:
        k.raw([P(*q, 0.04) for q in quad], cell, [(0.02, 0.02), (0.98, 0.02), (0.98, 0.98), (0.02, 0.98)], (0.9, 0.9, 0.9)); return
    big = getattr(k, 'big', False)      # a landmark: taller bands, each with all the tile rows of the texture, no rounded ends
    if big: ch = max(ch, 3.0); eave = False
    nc = max(1, math.ceil(S / ch - 0.05)); ch = S / nc
    for j in range(nc):
        v0, v1 = j * ch, (j + 1) * ch; (a0, b0), (a1, b1) = xs(v0), xs(v1); left, right = min(a0, a1), max(b0, b1)
        cuts = [left]; near = any(min(p[1] for p in h) - ch < v1 and max(p[1] for p in h) + ch > v0 for h in holes)
        step = 0.25 if near else 2.0; x = math.floor(left / step + 1) * step
        while x < right - 1e-4: cuts.append(x); x += step
        cuts.append(right)
        for i in range(len(cuts) - 1):
            x0, x1 = cuts[i], cuts[i + 1]
            if near and holed((x0 + x1) / 2, (v0 + v1) / 2): continue
            c0, c1 = max(x0, a0), min(x1, b0); d0, d1 = max(x0, a1), min(x1, b1)
            if c1 - c0 < 0.01 and d1 - d0 < 0.01: continue
            c1 = max(c1, c0); d1 = max(d1, d0)
            tile = math.floor((x0 + x1) / 2 / 2.0); cu = lambda x: (x - tile * 2.0) / 2.0
            row = j % 5; fv0, fv1 = (0.004, 0.996) if big else (row * 0.2 + 0.004, row * 0.2 + 0.196)
            lift = 0.075 + (k.rnd(0, 0.035) if near else 0)
            tint = k.tint(0.07)
            if moss and k.R.random() < moss: tint = (0.62, 0.78, 0.45)
            k.raw([P(c0, v0, lift), P(c1, v0, lift), P(d1, v1, 0.012), P(d0, v1, 0.012)], cell, [(cu(c0), fv0), (cu(c1), fv0), (cu(d1), fv1), (cu(d0), fv1)], tint)
            k.raw([P(c0, v0, 0.0), P(c1, v0, 0.0), P(c1, v0, lift), P(c0, v0, lift)], cell, [(cu(c0), 0.0), (cu(c1), 0.0), (cu(c1), 0.03), (cu(c0), 0.03)], (0.5, 0.5, 0.5))
            if j == 0 and eave:      # round ends of the lowest tiles
                x = math.ceil(c0 / 0.25) * 0.25
                while x + 0.25 <= c1 + 1e-4:
                    pts = [P(x + 0.01, 0, lift), P(x + 0.05, -0.085, lift + 0.012), P(x + 0.125, -0.12, lift + 0.016), P(x + 0.2, -0.085, lift + 0.012), P(x + 0.24, 0, lift)]
                    k.raw(pts, cell, [(cu(x), 0.1), (cu(x + 0.05), 0.05), (cu(x + 0.125), 0.03), (cu(x + 0.2), 0.05), (cu(x + 0.24), 0.1)], tint)
                    x += 0.25
    return P

def winch(k, at, axle, side):
    """the gate's winch: a wheel at 'at' turning about 'axle' (the wall's normal), a node of its own; its stand
    reaches 0.55 towards 'side', the face of the passage it is fixed to"""
    if k.far: return
    at = V(at); A = V(axle).normalized(); S = V(side).normalized(); Q = A.cross(Z).normalized()
    k.origins["winch"] = tuple(at)
    old = k.part; k.part = "winch"
    P = lambda t, r: at + Q * (math.cos(t) * r) + Z * (math.sin(t) * r)
    for i in range(16):
        a, b = 6.2832 * i / 16, 6.2832 * (i + 1) / 16
        k.tube(P(a, 0.48), P(b, 0.48), 0.05, 0.05, 6, BEAM, (1.15, 1.0, 0.85), cap=False)
        k.tube(P(a, 0.53) - A * 0.001, P(b, 0.53) - A * 0.001, 0.018, 0.018, 4, IRON, (0.6, 0.6, 0.65), cap=False)
    for i in range(8):
        a = 6.2832 * i / 8
        k.tube(P(a, 0.05), P(a, 0.66), 0.032, 0.032, 6, BEAM, (1.1, 0.95, 0.8))      # spokes running out into handles
    k.tube(at - A * 0.09, at + A * 0.09, 0.11, 0.11, 10, IRON, (0.55, 0.55, 0.6))
    k.part = old
    k.tube(at, at + A * 0.62, 0.05, 0.05, 6, IRON, (0.5, 0.5, 0.55))      # axle, drum and the rope on it
    k.tube(at + A * 0.2, at + A * 0.52, 0.19, 0.19, 10, BEAM, (0.9, 0.8, 0.7))
    k.tube(at + A * 0.27, at + A * 0.45, 0.22, 0.22, 10, PLANK, sw="sack", cap=False)
    M = Matrix((Q, A, Z)).transposed()
    if M.determinant() < 0: M = Matrix((-Q, A, Z)).transposed()
    c = at + A * 0.64
    k.box(V((c.x, c.y, at.z / 2 + 0.06)), (0.2, 0.14, at.z + 0.12), BEAM, (1, 1, 1), M, "")      # post
    k.box(V((c.x, c.y, 0.06)) - A * 0.2, (0.5, 0.75, 0.12), BEAM, (0.85, 0.85, 0.85), M, "")      # foot
    k.beam(V((c.x, c.y, at.z)), V((c.x, c.y, at.z)) + S * 0.62, 0.14, 0.14, A, BEAM)

def rafters(k, P, poly, broken=True):
    """what shows in a hole of a roof: dark inside, rafters, battens, one or two broken"""
    if k.far: return
    us = [p[0] for p in poly]; vs = [p[1] for p in poly]; u0, u1, v0, v1 = min(us) - 0.3, max(us) + 0.3, min(vs) - 0.3, max(vs) + 0.3
    k.sw([P(u0, v0, -0.75), P(u1, v0, -0.75), P(u1, v1, -0.2), P(u0, v1, -0.2)], "void")
    n = (P(0, 0, 1) - P(0, 0, 0))
    x = u0 + 0.35
    while x < u1:
        if broken and k.R.random() < 0.3:
            m = k.rnd(v0 + 0.3, v1 - 0.3); k.beam(P(x, v0, -0.16), P(x + 0.1, m, -0.3), 0.14, 0.14, n); k.beam(P(x - 0.25, m + 0.35, -0.5), P(x, v1, -0.14), 0.14, 0.14, n)
        else: k.beam(P(x, v0, -0.15), P(x, v1, -0.15), 0.14, 0.14, n)
        x += 0.62
    y = v0 + 0.3
    while y < v1:
        a = u0; b = u1
        if k.R.random() < 0.55: a = k.rnd(u0, (u0 + u1) / 2)
        if k.R.random() < 0.55: b = k.rnd((u0 + u1) / 2, u1)
        k.beam(P(a, y, -0.04), P(b, y + k.rnd(-0.25, 0.25), -0.04), 0.07, 0.05, n, PLANK)
        y += 0.42
    for _ in range(5):
        a = V((0, 0, 0)); x, y = k.rnd(u0 + 0.3, u1 - 0.3), k.rnd(v0 + 0.2, v1 - 0.4)
        k.beam(P(x, y, -0.3), P(x + k.rnd(-0.8, 0.8), y + k.rnd(-0.5, 0.5), 0.25), 0.07, 0.04, n, PLANK)

def ridge(k, a, b, cell, tint=(0.9, 0.9, 0.9)):
    """the capping tiles along the top"""
    a, b = V(a), V(b); d = b - a; L = d.length; d /= L
    if k.far: return
    n = max(1, int(L / 0.42)); s = L / n
    for i in range(n):
        k.tube(a + d * (i * s), a + d * ((i + 1) * s + 0.05), 0.17, 0.13, 6, cell, k.tint(0.12), cap=True)

def chimney(k, x, y, z0, z1, cell=BRICK, w=0.95, d=0.8):
    c = V((x, y, (z0 + z1) / 2)); k.box(c, (w, d, z1 - z0), cell, (1, 1, 1), skip="z")
    if k.far: return
    k.box((x, y, z1 + 0.11), (w + 0.26, d + 0.26, 0.22), DRESSED, (1, 1, 1))
    k.box((x, y, z1 - 0.3), (w + 0.1, d + 0.1, 0.1), cell, (0.8, 0.8, 0.8))
    for dx in (-w * 0.2, w * 0.22):
        h = k.rnd(0.45, 0.65)
        k.tube((x + dx, y, z1 + 0.2), (x + dx, y, z1 + 0.2 + h), 0.16, 0.13, 8, BRICK, (1.1, 0.9, 0.85), cap=False)
        k.tube((x + dx, y, z1 + 0.14 + h), (x + dx, y, z1 + 0.24 + h), 0.17, 0.17, 8, BRICK, (0.9, 0.75, 0.7), cap=False)
        k.sw([V((x + dx + 0.12 * math.cos(i), y + 0.12 * math.sin(i), z1 + 0.18 + h)) for i in (0, 1.57, 3.14, 4.71)], "void")

def barrel(k, x, y, z=0.0, r=0.4, h=1.0):
    if k.far: return
    pts = [(0, r * 0.84), (0.28, r), (0.72, r), (1.0, r * 0.84)]
    for (a, ra), (b, rb) in zip(pts, pts[1:]): k.tube((x, y, z + a * h), (x, y, z + b * h), ra, rb, 10, PLANK, (1.05, 1.0, 0.95), cap=False)
    for t, rr in ((0.1, r * 0.91), (0.3, r * 1.02), (0.7, r * 1.02), (0.9, r * 0.91)): k.tube((x, y, z + t * h - 0.035), (x, y, z + t * h + 0.035), rr, rr, 10, IRON, (0.6, 0.6, 0.65), cap=False)
    k.sw([V((x + r * 0.82 * math.cos(6.283 * i / 10), y + r * 0.82 * math.sin(6.283 * i / 10), z + h - 0.03)) for i in range(10)], "brown")

def crate(k, x, y, z=0.0, a=0.7, turn=0.0):
    if k.far: return
    M = Matrix.Rotation(turn, 3, "Z"); k.box((x, y, z + a / 2), (a, a, a), PLANK, k.tint(0.1), M, "z")
    for dz in (0.08, a - 0.08): k.box((x, y, z + dz), (a + 0.05, a + 0.05, 0.09), BEAM, (0.9, 0.9, 0.9), M, "zZ")

def basket(k, x, y, fruit, z=0.0):
    if k.far: return
    k.tube((x, y, z), (x, y, z + 0.36), 0.25, 0.34, 9, PLANK, (1.6, 1.25, 0.75), cap=False)
    k.tube((x, y, z + 0.33), (x, y, z + 0.4), 0.36, 0.36, 9, PLANK, (1.2, 0.95, 0.6), cap=False)
    for i in range(14):
        a = k.rnd(0, 6.28); r = k.rnd(0, 0.26); p = V((x + r * math.cos(a), y + r * math.sin(a), z + 0.4 + k.rnd(0, 0.09) - r * 0.15)); s = 0.09
        k.box(p, (s, s, s), SWATCH, (1, 1, 1), Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(0.6, 3, "X"), "z", sw=fruit)

def loaf(k, p, turn=0.0):
    M = Matrix.Rotation(turn, 3, "Z")
    k.box(p, (0.42, 0.2, 0.13), SWATCH, (1, 1, 1), M, "z", sw="bread"); k.box(V(p) + V((0, 0, 0.08)), (0.32, 0.13, 0.05), SWATCH, (1.1, 1.1, 1.1), M, "z", sw="bread")

def pennants(k, a, b, n, col="gold"):
    if k.far: return
    a, b = V(a), V(b); prev = a
    for i in range(1, n + 2):
        t = i / (n + 1); p = a.lerp(b, t) - Z * (math.sin(math.pi * t) * 0.45)
        k.tube(prev, p, 0.02, 0.02, 3, PLANK, (0.6, 0.6, 0.6), cap=False)
        if i <= n:
            d = (p - prev).normalized(); q = [p - d * 0.22, p + d * 0.22, p - Z * 0.55]
            k.sw(q, col); k.sw(q[::-1], col, (0.85, 0.85, 0.85))
        prev = p
