"""python town.py WORK [VIEW ..] [--glb] [--far] [--wide 1456] [--smooth 1.0]      puts the pieces of WORK/layout.json on the land of ground.py / cut.py -> WORK/out/town.glb and pictures WORK/out/view_<name>.png.   VIEW .. = only these views; --glb = only the model; --far = the light forms of the pieces
layout.json  {"pieces": [{"piece": "h01", "x": 3.2, "y": 14.0, "z": 2.0, "turn": 7, "size": [1.02, 1, .96]} ..]}      piece = a GLB in WORK/out (homes.py made it) or a path beside layout.json; plan metres: x right, y into the picture;
             z in the heights of land(), left out = on the ground there; turn = degrees counterclockwise seen from above, 0 = front to -y; size = factors for breadth, depth, height or one number, left out = 1.  More keys may stand there ("name": "h14 in the drawing"); check.py names them
view_town    the drawing's own camera out of place.plan.json, in exactly the size of the drawing's crop: ready for  place.py gate / colour  (view_town_big.jpg = the same, large, to look at)
views.json   optional  {"street": {"eye": [x, y(, z)], "target": [x, y(, z)], "fov": 55, "size": [1200, 800], "sun": [-60, 35]} .., "town": {"sun": [-35, 50]}, "all": {"haze": .0003}}      without z: 1.7 m over the ground
             light and look of a view as in shot.py: sun sun_e amb expo haze sky sea lines corner; "all" holds for every view.  Without place.plan.json "town" may have an eye of its own; without both the whole town is shown from the front"""
import sys, os, json, math, time, io; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, HERE + "/lib") if p not in sys.path]; import numpy as np
from PIL import Image
LAND = ["near", "flags", "stones", "water"] + [a + "_" + b for a in ("far", "rock") for b in ("rock", "turf", "snow", "scree", "sand")]          # what ground.py writes
def load(work):
    """layout.json with every z filled in -> (pieces, land function or None, height of the sea or None)"""
    work = os.path.abspath(work); os.environ["KIT_SET"] = work; L = json.load(open(os.path.join(work, "layout.json"), encoding="utf8"))["pieces"]; form = None; d = [p for p in (work, work + "/spec15") if os.path.exists(p + "/form.py")]
    if d: sys.path.insert(0, d[0]); import form
    h = (lambda x, y: float(np.asarray(form.land(np.array([float(x)]), np.array([float(y)]))).ravel()[0])) if form else (lambda x, y: 0.0)
    for q in L:
        q["z"] = float(q["z"]) if q.get("z") is not None else h(q["x"], q["y"]); s = q.get("size", 1); q["size"] = [float(s)] * 3 if np.isscalar(s) else [float(v) for v in s]; q.setdefault("turn", 0); p = q["piece"]; q["file"] = p if os.path.isabs(p) else os.path.join(work, p) if p.endswith(".glb") else os.path.join(work, "out", p + ".glb")
    return L, h, getattr(form, "SEA", None)
def land_files(work): return [f for f in (os.path.join(work, "out", n + ".glb") for n in LAND) if os.path.exists(f)]
def cameras(work, L, h, P=None):
    """{name: (camera in glb axes, size, options)}"""
    r = lambda n: json.load(open(os.path.join(work, n), encoding="utf8")) if os.path.exists(os.path.join(work, n)) else {}; V, Q, S = r("views.json"), r("place.plan.json"), r("place.json"); base = V.pop("all", {}); out = {}; key = lambda v: {k: tuple(x) if isinstance(x, list) else x for k, x in {**base, **v}.items() if k not in ("eye", "target", "fov", "size")}
    pt = lambda p: (float(p[0]), float(p[2]) if len(p) > 2 else h(p[0], p[1]) + 1.7, -float(p[1])); V.setdefault("town", {})
    for n, v in V.items():
        if "eye" in v: out[n] = ((*pt(v["eye"]), *pt(v["target"]), v.get("fov", 50)), tuple(v.get("size", (1200, 800))), key(v))
        elif n == "town" and Q: z = float(S.get("zero", 0)); c = Q["camera"]; g = lambda p: (p[0], p[2] + z, -p[1]); out[n] = ((*g(c["eye"]), *g(c["target"]), c["fov_upright"]), tuple(Q["size"]), key(v))
        else: import render; a = np.array([(q["x"] + i, q["z"] + k, -q["y"] + j) for q in L for i in (-6, 6) for j in (-6, 6) for k in (0, 9)]); out[n] = (render.frame(a, 0, 32, 30, 3, 2), tuple(v.get("size", (1200, 800))), key(v))
    return out
def picture(src):          # pictures inside the model: small unless they have holes
    im = Image.open(src); f = io.BytesIO()
    if im.mode == "RGBA" and np.asarray(im)[..., 3].min() < 255: im.save(f, "PNG", optimize=False, compress_level=6)
    else: im.convert("RGB").save(f, "JPEG", quality=90)
    return f.getvalue()
def model(work, L, out, far=False):
    """one GLB: every piece once as a mesh, a node for each place, the land beside them, all pictures inside"""
    import glbio; mats, num, meshes, nodes, seen, pics = [], {}, [], [], {}, {}
    def mesh(name, f):
        g = {}
        for p in glbio.read(f): g.setdefault((p.mat["key"], p.mat["name"] == "water"), []).append(p)
        pr = []
        for k, ps in g.items():
            if k not in num:
                m = ps[0].mat; i = m["image"]
                if i is not None and i not in pics: pics[i] = picture(i if isinstance(i, str) else io.BytesIO(i))
                num[k] = len(mats); mats.append(dict(name=m["name"] or os.path.splitext(os.path.basename(i))[0] if isinstance(i, str) else m["name"], image=pics.get(i), factor=m["factor"], mask=m["mask"], double=k[1]))
            pr.append(tuple(np.concatenate([getattr(p, a) for p in ps]) for a in "PNUC") + (num[k],))
        meshes.append((name, pr)); return len(meshes) - 1
    for f in land_files(work): n = os.path.basename(f)[:-4]; nodes.append((n, mesh(n, f), None))
    for i, q in enumerate(L):
        f = q["file"]; far and os.path.exists(f[:-4] + "_far.glb") and (f := f[:-4] + "_far.glb")
        if f not in seen: seen[f] = mesh(os.path.basename(f)[:-4], f)
        nodes.append(("%s_%d" % (q.get("name", os.path.basename(q["piece"]).replace(".glb", "")), i), seen[f], glbio.placed(q["x"], q["y"], q["z"], q["turn"], q["size"])))
    return glbio.write(out, meshes, nodes, mats)
if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda n, d: float(a[a.index("--" + n) + 1]) if "--" + n in a else d; pos = [v for i, v in enumerate(a) if not v.startswith("--") and (i == 0 or a[i - 1] not in ("--wide", "--smooth"))]
    if not pos: sys.exit(__doc__)
    t = time.time(); work = os.path.abspath(pos[0]); L, h, sea = load(work); O = os.path.join(work, "out"); miss = sorted({q["piece"] for q in L if not os.path.exists(q["file"])}); far = "--far" in a
    if miss: print("NOT BUILT, left out: " + " ".join(miss)); L = [q for q in L if os.path.exists(q["file"])]
    if not land_files(work): print("no land in out/: python cut.py WORK, python ground.py WORK")
    if len(pos) < 2: model(work, L, os.path.join(O, "town.glb"), far)
    if "--glb" not in a:
        import glbio, render; S = render.Scene(); [S.add(f, skip=("sea",)) for f in land_files(work)]; [S.add(f[:-4] + "_far.glb" if far and os.path.exists(f[:-4] + "_far.glb") else f, glbio.placed(q["x"], q["y"], q["z"], q["turn"], q["size"])) for q in L for f in (q["file"],)]; C = cameras(work, L, h); bad = [v for v in pos[1:] if v not in C]
        if bad: sys.exit("no such view: %s   (there are %s)" % (" ".join(bad), " ".join(C)))
        print("%d triangles, %.0f s" % (len(S.world()[1]), time.time() - t), flush=True)
        for n in pos[1:] or C:
            cam, (w, k), o = C[n]; big = max(1.0, opt("wide", 1456) / max(w, k)); W, H = round(w * big), round(k * big); im = S.shot(cam, W, H, **{"water": sea, "ss": opt("smooth", 1.0), **o}); q = os.path.join(O, "view_%s" % n)
            im.resize((w, k), Image.LANCZOS).save(q + ".png"); big > 1 and im.save(q + "_big.jpg", quality=90); print("%s.png  %d x %d%s   %.0f s" % (q, w, k, "  (%s_big.jpg %d x %d)" % (os.path.basename(q), W, H) if big > 1 else "", time.time() - t), flush=True)
