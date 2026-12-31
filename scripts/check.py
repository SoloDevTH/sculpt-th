"""python check.py WORK [--from x,y] [--cell .25]      is the town of WORK/layout.json sound?  PASS, or what must be mended.   Some seconds; no pictures.
files     every piece of layout.json is built (GLB, and hull + json where people meet it)          triangles   of all pieces and of the land
houses    none stands in another or in a wall, the ground under it is level (.35 m), 1.4 m free before each door
ways      on foot, steps of at most .27 m, over the land and the hulls (streets, stairs, floors), from the first gate or --from x,y: every door can be reached
ring      walls, towers and gates (json "role") join: an open end is right only at a cliff, in the water, or where layout.json says  "open_ends": true  beside "pieces"
Pieces without a hull or json (trees, goods of your own) are only counted.  "loose": true in a piece of layout.json: may stand in others (fences, bushes, ivy)."""
import sys, os, json, math, time; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, HERE + "/lib") if p not in sys.path]; import numpy as np, town, glbio
RING = ("wall", "tower", "gate", "water gate")
def outline(q, grow=0.0):
    s, j = q["size"], q["js"]; a, d = j["w"] / 2 * s[0] + grow, j["d"] / 2 * s[1] + grow; t = math.radians(q["turn"]); c, n = math.cos(t), math.sin(t); return np.array([(q["x"] + c * u - n * v, q["y"] + n * u + c * v) for u, v in ((-a, -d), (a, -d), (a, d), (-a, d))])
def overlap(A, B):
    """metres two outlines lie in one another, 0 = apart"""
    o = 1e9
    for P in (A, B):
        for i in range(4): e = P[(i + 1) % 4] - P[i]; n = np.array([-e[1], e[0]]) / (np.hypot(*e) + 1e-9); a, b = A @ n, B @ n; o = min(o, min(a.max(), b.max()) - max(a.min(), b.min()))
    return max(o, 0)
def place(q, p): s = q["size"]; t = math.radians(q["turn"]); c, n = math.cos(t), math.sin(t); u, v = p[0] * s[0], p[1] * s[1]; return np.array([q["x"] + c * u - n * v, q["y"] + n * u + c * v, q["z"] + (p[2] if len(p) > 2 else 0) * s[2]])
def points(T, st):
    """points on triangles, no farther apart than st"""
    out = []; L = np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 0], axis=1)); L = np.maximum(L, np.linalg.norm(T[:, 2] - T[:, 1], axis=1)); n = np.clip(np.ceil(L / st), 1, 400).astype(int)
    for m in np.unique(n): a, b = [v.ravel() for v in np.meshgrid(np.arange(m + 1), np.arange(m + 1))]; k = a + b <= m; w = np.stack([1 - (a[k] + b[k]) / m, a[k] / m, b[k] / m], 1); out.append(np.einsum("kj,ijd->ikd", w, T[n == m]).reshape(-1, 3))
    return np.concatenate(out) if out else np.zeros((0, 3))
def ways(L, land, sea, doors, start, st, step=.27):
    """who can be reached: floors are the tops of solid cells with 1.6 m of air over them; one goes from cell to cell where the floors differ by no more than a step"""
    P = np.array([p[:2] for q in L for p in outline(q)] + [d["p"][:2] for d in doors] + [start[:2]]); lo = np.floor(P.min(0) - 6); hi = np.ceil(P.max(0) + 6); nx, ny = np.ceil((hi - lo) / st).astype(int); X, Y = np.meshgrid(lo[0] + (np.arange(nx) + .5) * st, lo[1] + (np.arange(ny) + .5) * st, indexing="ij"); G = np.asarray(land(X, Y), float); dz = .09; T = []
    for q in L:
        f = q["file"][:-4] + "_hull.glb"
        if os.path.exists(f): M = glbio.placed(q["x"], q["y"], q["z"], q["turn"], q["size"]); [T.append((p.P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]).reshape(-1, 3, 3)[:, :, [0, 2, 1]] * (1, -1, 1)) for p in glbio.read(f)]
    C = points(np.concatenate(T), st * .5) if T else np.zeros((0, 3)); top = max(C[:, 2].max() if len(C) else 0, max(d["p"][2] for d in doors)) + 3; z0 = G.min() - 1 if sea is None else max(G.min() - 1, sea - .5); nz = int((top - z0) / dz) + 25; i = np.floor((C - (*lo, z0)) / (st, st, dz)).astype(int); k = ((i >= 0) & (i < (nx, ny, nz))).all(1); i = i[k]; full = np.zeros((nx, ny, nz), bool); full[tuple(i.T)] = True; g = np.clip(np.floor((G - z0) / dz).astype(int), -1, nz - 1)
    for z in range(nz): full[:, :, z] |= z == g          # only the skin of the land: under it nobody goes
    wide = full.copy(); wide[1:] |= full[:-1]; wide[:-1] |= full[1:]; wide[:, 1:] |= full[:, :-1]; wide[:, :-1] |= full[:, 1:]; c = np.cumsum(wide, 2, dtype=np.int16); a0, a1 = int(round(.40 / dz)), int(round(1.6 / dz)); air = np.zeros_like(full); air[:, :, :nz - a1] = c[:, :, a1:] == c[:, :, a0:nz - a1 + a0]; F = full & air; F[:, :, :-1] &= ~full[:, :, 1:]          # shoulders pass a cell to each side
    F &= (np.arange(nz)[None, None] >= g[..., None] - 1)
    if sea is not None: F &= (z0 + np.arange(nz) * dz > sea - .3)[None, None]
    N = np.argwhere(F); num = np.full(F.shape, -1, np.int32); num[tuple(N.T)] = np.arange(len(N)); E = []; h = int(step / dz + .01) + 1
    for ax in (0, 1):
        for d in range(-h, h + 1):
            B = N.copy(); B[:, ax] += 1; B[:, 2] += d; k = (B < F.shape).all(1) & (B[:, 2] >= 0); b = np.full(len(N), -1); b[k] = num[tuple(B[k].T)]; k = b >= 0; E.append(np.stack([np.flatnonzero(k), b[k]], 1))
    E = np.concatenate(E); lab = np.arange(len(N))
    while True:
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); new = lab.copy(); np.minimum.at(new, E[:, 0], m); np.minimum.at(new, E[:, 1], m); np.minimum.at(new, lab[E[:, 0]], m); np.minimum.at(new, lab[E[:, 1]], m); new = new[new]
        if (new == lab).all(): break
        lab = new
    W = np.c_[lo + (N[:, :2] + .5) * st, z0 + (N[:, 2] + 1) * dz]
    def at(p, r=.8, up=.45): d = np.hypot(W[:, 0] - p[0], W[:, 1] - p[1]) + 9 * (np.abs(W[:, 2] - p[2]) > up); return set(lab[d < r])
    big = np.bincount(lab, minlength=len(N)); s = at(start, 2.0, 1.2); home = max(s, key=lambda v: big[v]) if s else int(big.argmax()); return [home in at(d["p"] + np.array([*(d["out"] * .9), -d["sill"]])) for d in doors], bool(s), float(big[home]) * st * st
def main(work, start=None, cell=.25):
    t0 = time.time(); L, h, sea = town.load(work); bad, note = [], []; n = 0; count = {}
    for q in L:
        p = q["file"][:-4]; q["name"] = q.get("name") or "%s at %.0f,%.0f" % (os.path.basename(q["piece"]), q["x"], q["y"]); q["js"] = {}
        if not os.path.exists(q["file"]): bad.append("files: %s is not built" % q["piece"]); continue
        if q["file"] not in count: j, B = glbio.chunks(q["file"]); count[q["file"]] = sum(j["accessors"][r["indices"] if "indices" in r else r["attributes"]["POSITION"]]["count"] // 3 for m in j["meshes"] for r in m["primitives"])
        n += count[q["file"]]
        if os.path.exists(p + ".json"): q["js"] = json.load(open(p + ".json", encoding="utf8")); os.path.exists(p + "_hull.glb") or bad.append("files: %s has no hull" % q["piece"])
    lt = 0
    for f in town.land_files(work): j, B = glbio.chunks(f); lt += sum(j["accessors"][r["indices"]]["count"] // 3 for m in j["meshes"] for r in m["primitives"])
    town.land_files(work) or bad.append("files: no land in out/ (cut.py, ground.py)"); S = [q for q in L if q["js"].get("w")]; ring = [q for q in S if q["js"].get("role") in RING]; homes = [q for q in S if q["js"].get("in", True) and q["js"].get("doors") and q not in ring]; form = sys.modules.get("form"); land = form.land if form else lambda x, y: np.zeros(np.shape(x)); doors = []
    for i, q in enumerate(homes):
        A = outline(q)
        for r in homes[i + 1:]: o = overlap(A, outline(r)); o > .25 and bad.append("houses: %s stands %.1f m in %s" % (q["name"], o, r["name"]))
        for r in ring: o = overlap(A, outline(r)); o > .25 and bad.append("houses: %s stands %.1f m in %s" % (q["name"], o, r["name"]))
        P = A.mean(0) + (A - A.mean(0)) * .94; g = np.asarray(land(P[:, 0], P[:, 1])) - q["z"]; (np.abs(g) > .35).any() and bad.append("houses: %s: the ground at its corners lies %s m off its floor" % (q["name"], " ".join("%+.1f" % v for v in g)))
    for q in S:
        for d in q["js"].get("doors", []):
            p = place(q, d["p"]); t = math.radians(q["turn"]); u = np.array(d["out"]); u = np.array([math.cos(t) * u[0] - math.sin(t) * u[1], math.sin(t) * u[0] + math.cos(t) * u[1]]); e = dict(who=q["name"] + (" door " + d["n"] if d["n"] else ""), p=p, out=u, sill=d["p"][2] * q["size"][2]); doors.append(e); B = np.array([p[:2] + u * a + np.array([-u[1], u[0]]) * b for a, b in ((.15, -.5), (1.4, -.5), (1.4, .5), (.15, .5))]); c = [r["name"] for r in S if r is not q and not r.get("loose") and overlap(B, outline(r)) > .12 and r["z"] - 1 < p[2] < r["z"] + r["js"].get("h", 3) and r["js"].get("role") not in ("stair",) and r["js"].get("h", 1) > .3]; c and bad.append("doors: %s is blocked by %s" % (e["who"], ", ".join(c))); g = np.asarray(land(B[:, 0], B[:, 1])) - p[2] + e["sill"]; (np.abs(g) > .5).any() and not any(r["js"].get("role") == "stair" and overlap(B, outline(r)) > 0 for r in S) and bad.append("doors: the ground before %s lies %+.1f m off its sill" % (e["who"], g[np.abs(g).argmax()]))
    if doors:
        G = [q for q in ring if "gate" in q["js"]["role"]]; b = np.array(start) if start else place(G[0], (0, -3.2, 0))[:2] if G else doors[0]["p"][:2] + doors[0]["out"] * 1.5; s = np.array([*b, h(*b) if start or not G else G[0]["z"]]); W = [q for q in S if not q.get("loose")]; ok, found, area = ways(W, land, sea, doors, s, cell); found or bad.append("ways: nobody can stand at the start %.1f, %.1f" % tuple(b)); [bad.append("ways: %s cannot be reached on foot" % d["who"]) for d, k in zip(doors, ok) if not k]; note.append("%d of %d doors reached, %.0f m2 of ways" % (sum(ok), len(doors), area))
    if ring and not json.load(open(os.path.join(work, "layout.json"), encoding="utf8")).get("open_ends"):
        for q in ring:
            if q["js"]["role"] != "wall": continue
            for s in (-1, 1):
                e = place(q, (s * q["js"]["w"] / 2, 0, 0)); t = math.radians(q["turn"]); u = s * np.array([math.cos(t), math.sin(t)]); f = np.array([[e[0] - .05, e[1] - .05], [e[0] + .05, e[1] - .05], [e[0] + .05, e[1] + .05], [e[0] - .05, e[1] + .05]]) + u * .3; near = any(r is not q and overlap(f, outline(r, .3)) > 0 for r in ring); a = [float(np.ravel(land(np.array([e[0] + u[0] * k]), np.array([e[1] + u[1] * k])))[0]) for k in (2., 4., 8., 12.)]
                if not near and max(a) < e[2] + 4 and not (sea is not None and min(a) < sea - .8): bad.append("ring: %s is open at %.1f, %.1f" % (q["name"], e[0], e[1]))
    print("%d pieces (%d houses, %d of the ring), %d triangles + %d of the land; %s   %.0f s" % (len(L), len(homes), len(ring), n, lt, "; ".join(note), time.time() - t0)); print("PASS" if not bad else "MUST BE MENDED: %d\n- " % len(bad) + "\n- ".join(bad)); return bad
if __name__ == "__main__":
    a = sys.argv[1:]; g = lambda n: a[a.index(n) + 1] if n in a else None
    if not a: sys.exit(__doc__)
    sys.exit(bool(main(a[0], [float(v) for v in g("--from").split(",")] if g("--from") else None, float(g("--cell") or .25))))
