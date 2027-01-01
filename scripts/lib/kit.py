"""The lowest layer: K = one model of flat faces, each with its place in the one picture of materials and a tint; K.export() writes the GLB.  x right, y back (front to -y = +z of the glb), z up, metres.
Cells of the picture: ASH RUBBLE BRICK PLASTER BEAM PLANK RED BROWN SLATE LEAD IRON LEAF SWATCH DRESSED ..; k.sw(points, "red") = a plain colour of the swatch cell.  far=True leaves out the small things."""
import cfg, json, math, os, random, struct
from mathutils import Vector as V, Matrix
CW = 408 / 2048
HERE = os.path.dirname(os.path.abspath(__file__))
ASH, RUBBLE, BRICK, PLASTER, OLDPLASTER, BEAM, PLANK, RED, BROWN, SLATE, MOSSY, LEAD, IRON, LEAF, SWATCH, DRESSED, CREAM, MIXROOF, REDSTONE, MARBLE, BLUE, YELLOW, COBBLE, THATCH, DARK = range(25)
METRES = {ASH: (2.4, 2.4), RUBBLE: (2.2, 2.2), BRICK: (1.6, 1.6), PLASTER: (4, 4), OLDPLASTER: (4, 4), BEAM: (2.4, 2.4), PLANK: (1.8, 1.8), RED: (2.0, 2.0), BROWN: (2.0, 2.0), SLATE: (2.0, 2.0), MOSSY: (2.0, 2.0), LEAD: (1.2, 1.2), IRON: (1, 1), LEAF: (1, 1), DRESSED: (1.6, 1.6), CREAM: (2.4, 2.4), MIXROOF: (2.0, 2.0), REDSTONE: (3.6, 3.6), MARBLE: (3.0, 3.0), BLUE: (2.4, 2.4), YELLOW: (4, 4), COBBLE: (2.0, 2.0), THATCH: (2, 2), DARK: (5, 5)}
# swatches, row by row as in textures.py
SW = {n: i for i, n in enumerate("red orange amber yellow white linen blue navy purple pink green dgreen tan brown dbrown black bread crust cream terra grey dgrey gold lit night dusk dred teal sack paper olive void wine scarlet brass dbrass turq lturq fern lgreen silver lsilver rust copper soot bone clay glow".split())}
NODES = ("wheel", "pole", "oar", "rudder", "door", "window_", "gate_", "sign", "emblem", "bar_", "cloth", "yard", "plate", "bell", "bucket", "portcullis")
Z = V((0, 0, 1))
def lin(c): return tuple(max(0.0, x) ** 2.2 for x in c)

class Placed(dict):      # points written down by the parts: they stand where the frame in force puts them
    def __init__(d, k): d.k = k
    def __setitem__(d, n, p): dict.__setitem__(d, n, tuple(d.k.M @ V(p)))
class Wins(list):
    def __init__(d, k): d.k = k
    def append(d, w):
        w = dict(w); w["p"] = d.k.M @ V(w["p"]); w["out"] = d.k.M.to_3x3() @ V(w["out"]); list.append(d, w)

class K:
    def __init__(s, seed=1, far=False):
        s.R = random.Random(seed); s.far = far; s.parts = {}; s.part = "body"; s.M = Matrix.Identity(4); s.flip = False; s.group = 1; s.worn = False; s.below = True; s.solid = False
        s.origins = Placed(s); s.empties = Placed(s); s.windows = Wins(s)
    def rnd(s, a, b): return s.R.uniform(a, b)
    def tint(s, amp=0.08):
        f = 1 + s.rnd(-amp, amp); return (f, f, f)
    # one face: points, uv inside the cell (0..1), tint as the eye sees it
    def raw(s, pts, cell, uv, tint=(1, 1, 1), leaf=False, part=None, nrm=None):
        """one flat face, points counterclockwise as seen from OUTSIDE (any number of corners); uv 0..1 inside the cell, a pair a corner; nrm = a normal a corner for smooth bodies (lib/loft.py)"""
        if s.worn:
            if cell == PLASTER and s.group != 5: cell = OLDPLASTER
            tint = tuple(t * f for t, f in zip(tint, (.9, .89, .86)))
        if getattr(s, "blue", False) and cell in (RED, BROWN, MOSSY, MIXROOF):      # the same house under blue slate
            cell = SLATE; tint = (tint[0] * 0.72, tint[1] * 0.95, tint[2] * 1.5)
        cx, cy = cell % 5, cell // 5; e = 1.0 / 408
        st = [((cx + min(1 - e, max(e, u))) * CW, 1 - (cy + 1 - min(1 - e, max(e, v))) * CW) for u, v in uv]
        P = [s.M @ V(p) for p in pts]
        if nrm: R3 = s.M.to_3x3(); nrm = [tuple((R3 @ V(q)).normalized()) for q in nrm]
        if s.flip: P.reverse(); st.reverse(); nrm and nrm.reverse()
        s.parts.setdefault((part or s.part, leaf), []).append((P, st, lin(tint), nrm))
    def sw(s, pts, name, tint=(1, 1, 1), part=None):
        i = SW[name]; u = (i % 8 + 0.5) / 8; v = 1 - (i // 8 + 0.5) / 8
        s.raw(pts, SWATCH, [(u, v)] * len(pts), tint, part=part)
    # a polygon given in a flat frame (origin o, unit axes U V), cut along the tiles of its picture
    def poly(s, o, U, Vv, pts, cell, tint=(1, 1, 1), lift=0.0, uo=0.0, vo=0.0, part=None):
        o = V(o); U = V(U); Vv = V(Vv); N = U.cross(Vv).normalized(); tw, th = (v * getattr(s, "mscale", {}).get(cell, 1.0) for v in METRES[cell])
        def clip(P, a, val, keep_hi):
            out = []
            for i in range(len(P)):
                p, q = P[i], P[(i + 1) % len(P)]; ip = (p[a] >= val) if keep_hi else (p[a] <= val); iq = (q[a] >= val) if keep_hi else (q[a] <= val)
                if ip: out.append(p)
                if ip != iq: t = (val - p[a]) / (q[a] - p[a]); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            return out
        us = [p[0] for p in pts]; vs = [p[1] for p in pts]
        for i in range(math.floor((min(us) - uo) / tw), math.ceil((max(us) - uo) / tw)):
            A = clip(clip(pts, 0, uo + i * tw, True), 0, uo + (i + 1) * tw, False)
            if len(A) < 3: continue
            for j in range(math.floor((min(vs) - vo) / th), math.ceil((max(vs) - vo) / th)):
                B = clip(clip(A, 1, vo + j * th, True), 1, vo + (j + 1) * th, False)
                if len(B) < 3: continue
                Bc = [B[0]]
                for p in B[1:]:
                    if abs(p[0] - Bc[-1][0]) + abs(p[1] - Bc[-1][1]) > 1e-4: Bc.append(p)
                if len(Bc) > 2 and abs(Bc[0][0] - Bc[-1][0]) + abs(Bc[0][1] - Bc[-1][1]) < 1e-4: Bc.pop()
                if len(Bc) < 3: continue
                area = sum(Bc[k][0] * Bc[(k + 1) % len(Bc)][1] - Bc[(k + 1) % len(Bc)][0] * Bc[k][1] for k in range(len(Bc)))
                if abs(area) < 1e-5: continue
                s.raw([o + U * u + Vv * v + N * lift for u, v in Bc], cell, [((u - uo) / tw - i, (v - vo) / th - j) for u, v in Bc], tint, part=part)
    def quad(s, a, b, c, d, cell, tint=(1, 1, 1), part=None):
        """a b c d counterclockwise seen from outside; cut to tiles along a->b and a->d"""
        a, b, c, d = V(a), V(b), V(c), V(d); tw, th = (v * getattr(s, "mscale", {}).get(cell, 1.0) for v in METRES[cell]); l = (b - a).length; h = (d - a).length
        n = max(1, math.ceil(l / tw - 1e-6)); m = max(1, math.ceil(h / th - 1e-6))
        def P(u, v): return a.lerp(b, u).lerp(d.lerp(c, u), v)
        for i in range(n):
            for j in range(m):
                u0, u1 = i / n, (i + 1) / n; v0, v1 = j / m, (j + 1) / m
                su = min(1, l / n / tw); sv = min(1, h / m / th); ou = s.R.random() * (1 - su); ov = s.R.random() * (1 - sv)
                s.raw([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], cell, [(ou, ov), (ou + su, ov), (ou + su, ov + sv), (ou, ov + sv)], tint, part=part)
    def box(s, c, size, cell, tint=(1, 1, 1), rot=None, skip="", part=None, sw=None):
        """c = middle, size = (x,y,z); skip: any of 'x X y Y z Z' (small = the low side).  sw: a swatch name in place of the picture"""
        c = V(c); hx, hy, hz = [v / 2 for v in size]; M = rot or Matrix.Identity(3)
        P = lambda i, j, k: c + M @ V((i * hx, j * hy, k * hz))
        F = {"y": [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], "Y": [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)],
             "x": [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)], "X": [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)],
             "Z": [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], "z": [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]}
        for k, f in F.items():
            if k in skip: continue
            q = [P(*v) for v in f]
            if sw: s.sw(q, sw, tint, part); continue
            if (q[1] - q[0]).length < (q[3] - q[0]).length: q = q[1:] + q[:1]      # grain along the long side
            s.quad(*q, cell, tint, part)
    def beam(s, a, b, w, d, n, cell=BEAM, tint=None, part=None):
        """a timber from a to b lying on a wall whose outward side is n: w wide in the wall, d thick (from the line outward).  The face to the wall is left out: k.solid = True before a beam that stands FREE"""
        a, b, n = V(a), V(b), V(n).normalized(); X = (b - a); L = X.length; X.normalize(); Y = -n; Zz = X.cross(Y).normalized()
        M = Matrix((X, Y, Zz)).transposed(); t = tint or s.tint(0.1)
        s.box((a + b) / 2 + n * (d / 2), (L, d, w), cell, t, M, skip=("xX" if s.far else "") if getattr(s, "solid", False) else "Y" + ("xXzZ" if s.far else ""), part=part)
    def extrude(s, o, U, Vv, W, pts, depth, cell, tint=(1, 1, 1), part=None):
        """profile pts (counterclockwise in U,V) from o, pushed along W by +-depth/2"""
        o, U, Vv, W = V(o), V(U), V(Vv), V(W); flip = U.cross(Vv).dot(W) < 0
        P = lambda p, t: o + U * p[0] + Vv * p[1] + W * t
        front = [P(p, depth / 2) for p in pts]; back = [P(p, -depth / 2) for p in pts]
        if flip: front.reverse(); back.reverse()
        for F in (front, back[::-1]):
            for i in range(1, len(F) - 1): s.raw([F[0], F[i], F[i + 1]], cell, [(0.1, 0.1), (0.5, 0.15), (0.45, 0.4)], tint, part=part)
        for i in range(len(front)):
            j = (i + 1) % len(front); s.quad(back[i], back[j], front[j], front[i], cell, tint, part)
    def tube(s, a, b, r0, r1, n, cell, tint=(1, 1, 1), cap=True, sw=None, part=None):
        a, b = V(a), V(b); X = (b - a).normalized(); Y = X.orthogonal().normalized(); Zz = X.cross(Y)
        ring = lambda c, r: [c + Y * (r * math.cos(6.2832 * i / n)) + Zz * (r * math.sin(6.2832 * i / n)) for i in range(n)]
        A, B = ring(a, r0), ring(b, r1)
        for i in range(n):
            j = (i + 1) % n; q = [A[i], A[j], B[j], B[i]]
            if sw: s.sw(q, sw, tint, part)
            else: s.quad(*q, cell, tint, part)
        if cap:
            for i in range(1, n - 1):
                for F in ([B[0], B[i], B[i + 1]], [A[0], A[i + 1], A[i]]):
                    if sw: s.sw(F, sw, tint, part)
                    else: s.raw(F, cell, [(0.1, 0.1), (0.4, 0.1), (0.3, 0.4)], tint, part=part)
    def leafs(s, p, n, r, count=1, tint=(1, 1, 1)):
        """bunches of leaves at p, facing about n"""
        n = V(n).normalized(); p = V(p)
        if s.far: r *= 1.3; count = max(1, count // 3)
        for _ in range(count):
            c = p + V((s.rnd(-r, r), s.rnd(-r, r), s.rnd(-r, r))) * 0.6
            m = (n + V((s.rnd(-.7, .7), s.rnd(-.7, .7), s.rnd(-.4, .9)))).normalized(); X = m.orthogonal().normalized(); Y = m.cross(X)
            a = s.rnd(0, 6.28); X, Y = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a); q = r * s.rnd(0.75, 1.2)
            f = s.rnd(0.8, 1.15)
            st = [(0.03, 0.03), (0.97, 0.03), (0.97, 0.97), (0.03, 0.97)]
            s.raw([c - X * q - Y * q, c + X * q - Y * q, c + X * q + Y * q, c - X * q + Y * q], LEAF, st, (f * tint[0], f * tint[1], f * tint[2]), leaf=True)
    # ------------------------------------------------------------ export
    def export(s, path):
        """one mesh, one material; doors, gates, shutters, signs are nodes of their own; the picture is only named (r<n>_atlas.png beside the file)"""
        objs = {}
        for (part, leaf), F in s.parts.items():
            part = part if part.startswith(NODES) else "body"; L = objs.setdefault(part, []); L += F
            if leaf: L += [(pts[::-1], st[::-1], c, None) for pts, st, c, _ in F]
        nodes = []; du = getattr(s, "dust", None); foot = getattr(s, "foot", .78)          # k.lowest = z: the body is cut off there (else nothing is).  k.foot = 1: no darker foot (the lowest 1.6 m)
        for part, F in objs.items():
            at = V(s.origins.get(part, (0, 0, 0))); PP, NN, UU, CC = [], [], [], []; low_ = min((p[2] for q in F for p in q[0]), default=0); lo = getattr(s, "lowest", low_) if part == "body" else low_
            if low_ < lo - .3 and not s.far: print("[kit] %s: CUT OFF at z %.1f by k.lowest, it reaches down to %.1f" % (os.path.basename(path), lo, low_))
            for pts, st, c, nr in F:
                P = [(p[0] - at[0], p[1] - at[1], max(lo, p[2]) - at[2]) for p in pts]; T, n = tri(P)
                for t in T:
                    for i in t: PP.append((P[i][0], P[i][2], -P[i][1])); m = nr[i] if nr else n; NN.append((m[0], m[2], -m[1])); UU.append((st[i][0], 1 - st[i][1])); f = foot + (1 - foot) * min(1.0, max(0.0, pts[i][2]) / 1.6); q = [f, f, f] if du is None or n[2] > 0.6 or part.startswith("yard") else [f * (1 + (d - 1) * max(0.0, 1 - max(0.0, pts[i][2]) / du[3])) for d in du[:3]]; CC.append((min(1.0, c[0] * q[0]), min(1.0, c[1] * q[1]), min(1.0, c[2] * q[2]), 1.0))
            nodes.append((part, at, PP, NN, UU, CC))
        write_glb(path, nodes, s.empties, cfg.ATLAS); n = sum(len(q[2]) for q in nodes) // 3; print("[kit] %s %d triangles" % (os.path.basename(path), n), flush=True); return n
def tri(P):
    """a face cut into triangles (ears for the hollow ones) and its normal"""
    n = len(P); nx = ny = nz = 0.0
    for i in range(n): a, b = P[i], P[(i + 1) % n]; nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0; N = (nx / l, ny / l, nz / l)
    if n == 3: return [(0, 1, 2)], N
    ax = max(range(3), key=lambda i: abs(N[i])); u, v = [(1, 2), (2, 0), (0, 1)][ax]; sg = 1 if N[ax] > 0 else -1; Q = [(p[u] * sg, p[v]) for p in P]
    ar = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if all(ar(Q[i - 1], Q[i], Q[(i + 1) % n]) > -1e-9 for i in range(n)): return [(0, i, i + 1) for i in range(1, n - 1)], N
    I = list(range(n)); T = []; guard = 0
    while len(I) > 3 and guard < 400:
        guard += 1; done = False
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]
            if ar(Q[a], Q[b], Q[c]) <= 1e-12: continue
            if any(ar(Q[a], Q[b], Q[q]) > 0 and ar(Q[b], Q[c], Q[q]) > 0 and ar(Q[c], Q[a], Q[q]) > 0 for q in I if q not in (a, b, c)): continue
            T.append((a, b, c)); I.pop(k); done = True; break
        if not done: break
    T += [(I[0], I[i], I[i + 1]) for i in range(1, len(I) - 1)]; return T, N
def write_glb(path, nodes, empties, pic):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    import numpy as np
    buf = bytearray(); views, accs, meshes, nd = [], [], [], []
    def put(a, ct, ty, target, mm=False):
        while len(buf) % 4: buf.append(0)
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": a.nbytes, "target": target}); buf.extend(a.tobytes()); q = {"bufferView": len(views) - 1, "componentType": ct, "count": len(a), "type": ty}
        if mm: q["min"], q["max"] = [float(v) for v in a.min(0)], [float(v) for v in a.max(0)]
        accs.append(q); return len(accs) - 1
    for name, at, PP, NN, UU, CC in nodes:
        f = lambda q: np.array(q, np.float32); p = {"attributes": {"POSITION": put(f(PP), 5126, "VEC3", 34962, True), "NORMAL": put(f(NN), 5126, "VEC3", 34962)}, "indices": None}
        if pic: p["attributes"]["TEXCOORD_0"] = put(f(UU), 5126, "VEC2", 34962); p["attributes"]["COLOR_0"] = put(f(CC), 5126, "VEC4", 34962); p["material"] = 0
        p["indices"] = put(np.arange(len(PP), dtype=np.uint32), 5125, "SCALAR", 34963); meshes.append({"name": name, "primitives": [p]}); q = {"name": name, "mesh": len(meshes) - 1}
        if any(abs(v) > 1e-9 for v in at): q["translation"] = [at[0], at[2], -at[1]]
        nd.append(q)
    for name, at in empties.items(): nd.append({"name": name, "translation": [at[0], at[2], -at[1]]})
    while len(buf) % 4: buf.append(0)
    j = {"asset": {"version": "2.0", "generator": "sculpt-from-reference"}, "scene": 0, "scenes": [{"nodes": list(range(len(nd)))}], "nodes": nd, "meshes": meshes, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    if pic: j.update({"materials": [{"name": "town", "alphaMode": "MASK", "alphaCutoff": 0.5, "doubleSided": False, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 0.92}}], "textures": [{"source": 0, "sampler": 0}], "samplers": [{"magFilter": 9729, "minFilter": 9987}], "images": [{"uri": pic, "name": pic[:-4]}]})
    b = json.dumps(j, separators=(",", ":")).encode(); b += b" " * (-len(b) % 4)
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(b) + len(buf)) + struct.pack("<II", len(b), 0x4E4F534A) + b + struct.pack("<II", len(buf), 0x004E4942) + bytes(buf))
# ---- more cells: two of the black stone, one of the temple's red courses, floor tiles for the roofs
BLACK, BLACK2, TEMPLE, FLOORTILE = 17, 21, 19, 16
METRES[BLACK] = (8, 8); METRES[BLACK2] = (8, 8); METRES[TEMPLE] = (3, 3); METRES[FLOORTILE] = (2.4, 2.4); METRES[22] = (3.2, 3.2); METRES[0] = (3.2, 3.2)
