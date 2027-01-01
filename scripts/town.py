"""python town.py WORK [VIEW ..] [--glb] [--far] [--wide 1456] [--smooth 1.0]      puts the pieces of WORK/layout.json on the land of ground.py / cut.py -> WORK/out/town.glb and pictures WORK/out/view_<name>.png.   VIEW .. = only these views, town.glb stays as it is (OLD is said when something is newer); --glb = only the model; --far = the light forms of the pieces
layout.json  {"pieces": [{"piece": "h01", "x": 3.2, "y": 14.0, "z": 2.0, "turn": 7, "size": [1.02, 1, .96]} ..]}      piece = a GLB in WORK/out (homes.py made it) or a path beside layout.json; plan metres: x right, y into the picture;
             z in the heights of land(), left out = on the ground there; turn = degrees counterclockwise seen from above, 0 = front to -y; size = factors for breadth, depth, height or one number, left out = 1.  More keys may stand there ("name": "h14 in the drawing"); check.py names them
view_town    the drawing's own camera out of place.plan.json, in exactly the size of the drawing's crop: ready for  place.py gate / colour  (view_town_big.jpg = the same, large, to look at).  With "screen" in BACKDROP (form.py) the land behind the town folds down and the far ranges stand where the drawing has them
views.json   optional  {"street": {"eye": [x, y(, z)], "target": [x, y(, z)], "fov": 55, "size": [1200, 800], "sun": [-60, 35]} .., "town": {"sun": [-35, 50]}, "all": {"haze": .0003}}      without z: 1.7 m over the ground
             light and look of a view as in shot.py: sun sun_e amb expo haze sky sea lines corner; "all" holds for every view.  Without place.plan.json "town" may have an eye of its own; without both the whole town is shown from the front.  Water: WATER of form.py, or "sea": ["#deep", "#foam", "#shallow"] of the view
             INSIDE a house  {"room": {"inside": "a1", "eye": [1.2, -2.2, 2.2], "target": [-1.5, 1.5, .9], "fov": 75}}      a1 = "name" or "piece" in layout.json, shown with its rooms (its _in.glb); eye and target in ITS OWN metres (x right, y back, z over its floor, 0,0 its middle).  A room has no sun:
             shadows false, sun_e .35, amb 2.4 unless you say otherwise (darker hall: "amb": 1.4, "sun_e": .15); "hide": ["roof", "smoke"] = pieces of these names left out (holds for every view), so a hall may be opened"""
import sys, os, json, math, time, io; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, HERE + "/lib") if p not in sys.path]; import numpy as np
from PIL import Image
LAND = ["near", "flags", "stones", "water", "grass", "backdrop", "apron"] + [a + "_" + b for a in ("far", "rock") for b in ("rock", "turf", "snow", "scree", "sand")]          # what ground.py writes
def load(work):
    """layout.json with every z filled in -> (pieces, land function or None, height of the sea or None)"""
    work = os.path.abspath(work); os.environ["KIT_SET"] = work; L = json.load(open(os.path.join(work, "layout.json"), encoding="utf8")); L = L.get("pieces") if isinstance(L, dict) else None; assert isinstance(L, list) and all(isinstance(q, dict) and {"piece", "x", "y"} <= set(q) for q in L), "layout.json must be {\"pieces\": [{\"piece\": \"h1\", \"x\": 3.2, \"y\": 14.0} ..]}: every piece with piece, x and y"; form = None; d = [p for p in (work, work + "/spec15") if os.path.exists(p + "/form.py")]
    if d: import cut; form = cut.read_form(d[0])
    h = (lambda x, y: float(np.asarray(form.land(np.array([float(x)]), np.array([float(y)]))).ravel()[0])) if form else (lambda x, y: 0.0)
    for q in L:
        q["z"] = float(q["z"]) if q.get("z") is not None else h(q["x"], q["y"]); s = q.get("size", 1); q["size"] = [float(s)] * 3 if np.isscalar(s) else [float(v) for v in s]; q.setdefault("turn", 0); p = q["piece"]; q["file"] = p if os.path.isabs(p) else os.path.join(work, p) if p.endswith(".glb") else os.path.join(work, "out", p + ".glb")
    return L, h, getattr(form, "SEA", None)
def sea_of():          # colours of all water out of form.WATER, for Scene.shot
    import light; W = light.waters(getattr(sys.modules.get("form"), "WATER", None)); return {"sea": (W["deep"], W["foam"], *([W["shallow"]] if "shallow" in W else []))} if W else {}
def land_files(work): return [f for f in (os.path.join(work, "out", n + ".glb") for n in LAND) if os.path.exists(f)]
def cameras(work, L, h, P=None):
    """{name: (camera in glb axes, size, options)}"""
    r = lambda n: json.load(open(os.path.join(work, n), encoding="utf8")) if os.path.exists(os.path.join(work, n)) else {}; V, Q, S = r("views.json"), r("place.plan.json"), r("place.json"); base = V.pop("all", {}); out = {}; key = lambda v: {k: tuple(x) if isinstance(x, list) else x for k, x in {**sea_of(), **({"shadows": False, "sun_e": .35, "amb": 2.4} if "inside" in v else {}), **base, **v}.items() if k not in ("eye", "target", "fov", "size", "inside", "hide")}
    pt = lambda p: (float(p[0]), float(p[2]) if len(p) > 2 else h(p[0], p[1]) + 1.7, -float(p[1])); V.setdefault("town", {})
    for n, v in V.items():
        q = room_of(L, v["inside"]) if "inside" in v else None
        if q:          # eye and target of a room stand in the metres of its house
            if "eye" not in v or "target" not in v: import contract; contract.wrong("views.json: %s: an inside view wants eye and target in the metres of the house, [x, y, z]" % n)
            import glbio; M = glbio.placed(q["x"], q["y"], q["z"], q["turn"], q["size"]); g = lambda p: tuple(float(c) for c in (M @ np.array([p[0], p[2] if len(p) > 2 else 1.8, -p[1], 1.0]))[:3]); out[n] = ((*g(v["eye"]), *g(v["target"]), v.get("fov", 72)), tuple(v.get("size", (1200, 800))), key(v))
        elif "eye" in v: out[n] = ((*pt(v["eye"]), *pt(v["target"]), v.get("fov", 50)), tuple(v.get("size", (1200, 800))), key(v))
        elif n == "town" and Q: z = float(S.get("zero", 0)); c = Q["camera"]; g = lambda p: (p[0], p[2] + z, -p[1]); out[n] = ((*g(c["eye"]), *g(c["target"]), c["fov_upright"]), tuple(Q["size"]), key(v))
        else: import render; a = np.array([(q["x"] + i, q["z"] + k, -q["y"] + j) for q in L for i in (-6, 6) for j in (-6, 6) for k in (0, 9)]); out[n] = (render.frame(a, 0, 32, 30, 3, 2), tuple(v.get("size", (1200, 800))), key(v))
    return out
def room_of(L, name):
    """the piece of layout.json with this name (or piece name)"""
    q = next((q for k in ("name", "piece") for q in L if q.get(k) == name), None)
    if q is None: import contract; contract.wrong("views.json: inside: no piece \"%s\" in layout.json" % name)
    if not os.path.exists(q["file"][:-4] + "_in.glb"): import contract; contract.wrong("views.json: %s has no rooms: %s_in.glb is not built (homes.py KIND in)" % (name, q["file"][:-4]))
    return q
def scene(work, L, far=False, view=None, camera=None, size=None, seen=()):
    """everything as a render.Scene; view = its entry of views.json (inside, hide); camera = that of place.plan.json, heights over the sea, seen = points of the plan the town reaches to: folded behind the town where BACKDROP has "screen" """
    import glbio, render; S = render.Scene(); v = view or {}; hide = set(v.get("hide", [])); one = room_of(L, v["inside"]) if "inside" in v else None; p = os.path.join(work, "out", "backdrop.json"); told = json.load(open(p, encoding="utf8")) if os.path.exists(p) else []; fold = None
    if camera and any(q["screen"] for q in told):
        import backdrop; e, t = np.array(camera["eye"], float), np.array(camera["target"], float); u = (t - e)[:2] / np.linalg.norm((t - e)[:2]); own = next((q["from"] for q in told if q["screen"] and "from" in q), None); land = getattr(sys.modules.get("form"), "land", None)
        s0 = own - e[:2] @ u if own is not None else 3 + max([(np.array([q["x"], q["y"]]) - e[:2]) @ u for q in L if not q.get("loose") and os.path.exists(q["file"][:-4] + ".json")] + [(np.array(p[:2]) - e[:2]) @ u for p in seen] or [(t - e)[:2] @ u]); m = e[:2] + u * s0; lev = float(np.ravel(land(np.array([m[0]]), np.array([m[1]])))[0]) if land else 0.0; fold = backdrop.Fold(camera, size, told, s0, lev); fold.note and print("backdrop: " + fold.note)
        S.tip = fold.a; S.bend = lambda P: (lambda Q: np.stack([Q[:, 0], Q[:, 2], -Q[:, 1]], 1))(fold.bend(np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)))
    for f in land_files(work):
        if fold and os.path.basename(f) == "backdrop.glb":
            R = glbio.read(f)
            for q in told:
                A = [r for r in R if r.node == q["node"]]
                if not q["screen"]: continue          # a range without it stands in the other views only
                P = np.concatenate([r.P for r in A]); P = fold.stand(q, np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)); P = np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1).astype(np.float32); A = [glbio.Prim(P, *[np.concatenate([getattr(r, a) for r in A]) for a in "NUC"], A[0].mat)]; S.add(A)
        else: S.add(f, skip=("sea",))
    for q in L:
        f = q["file"]
        if hide & {q.get("name"), q["piece"]}: continue
        f = f[:-4] + "_in.glb" if q is one else f[:-4] + "_far.glb" if far and os.path.exists(f[:-4] + "_far.glb") else f; S.add(f, glbio.placed(q["x"], q["y"], q["z"], q["turn"], q["size"]))
    return S
def old(work, L):
    """what is newer than out/town.glb: [] = it is up to date; None = there is none"""
    t = os.path.join(work, "out", "town.glb")
    if not os.path.exists(t): return None
    F = [os.path.join(work, "layout.json")] + land_files(work) + sorted({q["file"] for q in L}); return [os.path.basename(f) for f in F if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(t) + 1]
def say_old(work, L):
    o = old(work, L)
    if o is None: print("NO town.glb yet: python town.py WORK --glb")
    elif o: print("OLD: out/town.glb is older than %s%s: python town.py WORK --glb" % (", ".join(o[:5]), " and %d more" % (len(o) - 5) if len(o) > 5 else ""))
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
        for p in glbio.read(f): g.setdefault((p.mat["key"], 1 if p.mat["name"] == "water" else 2 if p.mat["name"].startswith("backdrop") else 0), []).append(p)
        pr = []
        for k, ps in g.items():
            if k not in num:
                m = ps[0].mat; i = m["image"]
                if i is not None and i not in pics: pics[i] = picture(i if isinstance(i, str) else io.BytesIO(i))
                num[k] = len(mats); mats.append(dict(name=m["name"] or os.path.splitext(os.path.basename(i))[0] if isinstance(i, str) else m["name"], image=pics.get(i), factor=m["factor"], mask=m["mask"], double=k[1] == 1, extras=m.get("extras"), unlit=k[1] == 2))
            pr.append(tuple(np.concatenate([getattr(p, a) for p in ps]) for a in "PNUC") + (num[k],))
        meshes.append((name, pr)); return len(meshes) - 1
    for f in land_files(work): n = os.path.basename(f)[:-4]; nodes.append((n, mesh(n, f), None))
    for i, q in enumerate(L):
        f = q["file"]; far and os.path.exists(f[:-4] + "_far.glb") and (f := f[:-4] + "_far.glb")
        if f not in seen: seen[f] = mesh(os.path.basename(f)[:-4], f)
        nodes.append(("%s_%d" % (q.get("name", os.path.basename(q["piece"]).replace(".glb", "")), i), seen[f], glbio.placed(q["x"], q["y"], q["z"], q["turn"], q["size"])))
    return glbio.write(out, meshes, nodes, mats)
if __name__ == "__main__":
    import contract
    a = sys.argv[1:]; opt = lambda n, d: float(a[a.index("--" + n) + 1]) if "--" + n in a else d; pos = [v for i, v in enumerate(a) if not v.startswith("--") and (i == 0 or a[i - 1] not in ("--wide", "--smooth"))]
    if not pos: sys.exit(print(__doc__) or 2)
    t = time.time(); work = os.path.abspath(pos[0]); L, h, sea = load(work); O = os.path.join(work, "out"); miss = sorted({q["piece"] for q in L if not os.path.exists(q["file"])}); far = "--far" in a
    if miss: print("NOT BUILT, left out: " + " ".join(miss)); L = [q for q in L if os.path.exists(q["file"])]
    if not land_files(work): print("no land in out/: python cut.py WORK, python ground.py WORK")
    contract.gone(*([os.path.join(O, "town.glb")] if len(pos) < 2 else []))
    if len(pos) < 2: model(work, L, os.path.join(O, "town.glb"), far)
    if "--glb" not in a:
        C = cameras(work, L, h); bad = [v for v in pos[1:] if v not in C]; p = os.path.join(work, "views.json"); V = json.load(open(p, encoding="utf8")) if os.path.exists(p) else {}; p = os.path.join(work, "place.plan.json"); Q = json.load(open(p, encoding="utf8")) if os.path.exists(p) else None; p = os.path.join(work, "place.json"); z = float(json.load(open(p, encoding="utf8")).get("zero", 0)) if os.path.exists(p) else 0.0; made = {}
        if bad: sys.exit(print("no such view: %s   (there are %s)" % (" ".join(bad), " ".join(C))) or 2)
        for n in pos[1:] or C:
            contract.gone(os.path.join(O, "view_%s.png" % n), os.path.join(O, "view_%s_big.jpg" % n)); cam, (w, k), o = C[n]; v = V.get(n, {}); v = {**({"hide": V["all"]["hide"]} if V.get("all", {}).get("hide") else {}), **v}; of = {**Q["camera"], "eye": [*Q["camera"]["eye"][:2], Q["camera"]["eye"][2] + z], "target": [*Q["camera"]["target"][:2], Q["camera"]["target"][2] + z]} if n == "town" and Q and "eye" not in v else None; same = json.dumps([v.get("inside"), v.get("hide"), bool(of)])
            if same not in made: made[same] = S = scene(work, L, far, v, of, Q["size"] if of else None, [f[c] for f in Q["feet"].values() for c in "ab"] + [p for v in Q["lines"].values() for p in v if p] if of else ()); print("%d triangles, %.0f s" % (len(S.world()[1]), time.time() - t), flush=True)
            S = made[same]; big = max(1.0, opt("wide", 1456) / max(w, k)); W, H = round(w * big), round(k * big); im = S.shot(cam, W, H, **{"water": sea, "ss": opt("smooth", 1.0), **o}); q = os.path.join(O, "view_%s" % n)
            im.resize((w, k), Image.LANCZOS).save(q + ".png"); big > 1 and im.save(q + "_big.jpg", quality=90); print("%s.png  %d x %d%s   %.0f s" % (q, w, k, "  (%s_big.jpg %d x %d)" % (os.path.basename(q), W, H) if big > 1 else "", time.time() - t), flush=True)
    say_old(work, L)
    print("NOT PROVEN by this: that the places are the drawing's (place.py gate), that every thing of it is there (detail.py gate), that one can walk (check.py), the light of your own engine"); sys.exit(bool(miss))
