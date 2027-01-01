"""place.py fit SPEC.json | boxes SPEC.json | check SPEC.json | at PLAN.json x,y[,z] .. | gate PAIR.json | colour PAIR.json      places and sizes of a whole town (or land) off the drawing's pixels, and the test whether ours stands where the drawing has it.  No Blender, no engine, no queue, seconds.
fit  SPEC: {"picture": "path (absolute, or from the folder of SPEC)", "crop": [x0, y0, x1, y1] or absent,            all pixels below are those of the crop, y down
      "known": [[x0, y0, x1, y1, metres(, z)] ..]   lengths on the ground: house fronts 5-7 m, gate ways 3-4 m, near AND far, along AND across; 8 or more; a land without houses may do with "up" (men, doors, trees of known height, near and far) and "horizon"
      "up": [[x, y_foot, y_top, metres(, z)] ..]     heights: man 1.75, door 2.0-2.4, eaves of one storey 3; 3 or more
      "square": [[ax, ay, bx, by, cx, cy(, z)] ..]   right angles at b: corners of houses, of a straight wall; 3 or more
      "horizon": row        where the drawing shows it (or where level edges that run away meet)
      "origin": [x, y], "axis": [x0, y0, x1, y1]     metres 0,0 and the way of +x (left to right); y then goes into the picture
      z everywhere = metres over the level 0 of the fit (terraces).  Men and doors contradict each other in many drawings: the DOORS hold the scale
      "feet": {"h01": [lx, ly, rx, ry(, z)] ..}      the two front feet of EVERY building, left and right as seen from before the side that is SEEN; where the door is on the far side say so in your list of houses
      "ridges": {"h02": [x0, y0, x1, y1, z] ..}      instead of feet, for houses under big roofs or seen at an angle: the two ENDS OF THE ROOF RIDGE and its height z over the ground of the plan (a sixth number: height of that ground).  Place, turn and length come from it, the depth from "bodies" (else 7); it goes into the plan like "feet", the front is the long side one sees
      "lines": {"wall": [[x, y(, z)] ..], "quay": ..}}  walls, streets, shores, fields; points
      "lines_m": {"wall": [[x, y(, z)] ..] ..}       the same in METRES of the plan, for feet that are hidden
     -> SPEC.plan.json (camera, feet, lines in metres), SPEC.over.jpg (the drawing with a 10 m net and the feet: LOOK at it once), a table
at PLAN: SPEC.plan.json and pixels of the crop -> metres of the plan, for whatever you place yourself; z = height over level 0 of the fit where the pixel lies (a ridge, a wall walk), left out = 0.  px,py@2000 = a far peak there: x and height at 2000 m for BACKDROP.   In a script of your own:  from place import metres; g = metres("place.plan.json"); x, y = g(px, py, z)
boxes SPEC: after fit: the land and plain houses through the drawing's own camera, beside the drawing -> SPEC.boxes.jpg (both), SPEC.ruler.jpg (both with the pixels of the crop: read the gate's boxes here) and SPEC.ours.png (ours alone, same size as the crop: for the gate).  Half a minute.
      wants  form.py (or spec15/form.py) beside SPEC (land(x, y) -> heights over the sea, arrays); in SPEC "zero": metres over the sea of level 0 of the fit, "sea": level or absent, "bodies": {"h01" or "*": [depth, eaves, ridge(, "x" | "y")]}, "walls": {"wall": [height, thickness]} for names of "lines"; a wall's thickness goes to the left of its direction; round things = a ring of short walls
check SPEC: a SPEC without houses, or with neither "bodies" nor "walls", proves NOTHING: said so, exit 1.   houses in one another or in a wall, land not level under a house, the middle in lat/lon ("place": [lat, lon, turn] = the middle of the measured ground, "at": [x, y] = where in it the plan's 0,0 lies)
gate PAIR: {"drawing": "path", "drawing_crop": [..], "ours": "path", "ours_crop": [..], "things": {"heart": [[x0, y0, x1, y1] in the drawing, [x0, y0, x1, y1] in ours] ..}, "count": {"houses seen": [drawing, ours]}}      a land without houses: "land": true, count what it has (crowns, stacks, pools) or nothing
     10 to 16 things spread over the whole picture: heart, each gate, corners of the wall, 4 houses near and far, one skyline point, water's edge.  Boxes round the WHOLE thing.  Read ours in OUR picture, never from the plan.
     -> PASS or what is wrong: camera, plan or size.  Limits: mean 3 % of the breadth, worst 8 %, sizes .87-1.15, counts within a tenth.
colour PAIR: the same file with "colour": {"roofs front": [[box in the drawing], [box in ours]] ..}: 12 to 20 boxes of ONE surface each, not on its rim; "shade": [names of the boxes that lie in shade, 3 or more]; "not_sculpted": [names left out: sky, the engine's water]
     -> SCULPTED: materials and grain after the light that all boxes share is taken out (lit and shaded sides apart), the tone each surface should have in ITS OWN picture's light, and the old mark with the light in it.  Says nothing about plan or form."""
import sys, json, math, itertools, numpy as np, contract
from PIL import Image, ImageDraw, ImageFilter
def pic(p, c):          # a path that is not absolute counts from the folder of the SPEC
    import os; im = Image.open(p if os.path.exists(p) else os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), p)).convert("RGB"); return im.crop(c) if c else im
class Cam:
    def __init__(s, F, pitch, H, W_, H_): s.F, s.p, s.H = F, pitch, H; s.c = (W_ / 2, H_ / 2); s.f = np.array([0, math.cos(pitch), -math.sin(pitch)]); s.r = np.array([1., 0, 0]); s.u = np.cross(s.r, s.f)
    def g(s, x, y, z=0.):          # pixel -> metres on the level z; None over the horizon
        d = s.f * s.F + s.r * (x - s.c[0]) - s.u * (y - s.c[1])
        if d[2] > -1e-6 * s.F: return None
        t = (z - s.H) / d[2]; return np.array([d[0] * t, d[1] * t]) if t > 0 else None
    def px(s, x, y, z=0.): q = np.array([x, y, z - s.H]); w = max(q @ s.f, 1e-6); return s.c[0] + s.F * (q @ s.r) / w, s.c[1] - s.F * (q @ s.u) / w
def faults(c, S):
    o = []
    for k in S.get("known", []):
        a, b = c.g(k[0], k[1], *k[5:6]), c.g(k[2], k[3], *k[5:6]); o.append(3. if a is None or b is None else math.log(max(np.hypot(*(a - b)), .01) / k[4]))
    for x, y0, y1, m, *z in S.get("up", []):
        z = z[0] if z else 0.; a = c.g(x, y0, z); o.append(3. if a is None else math.log(max(y0 - c.px(a[0], a[1], z + m)[1], .1) / max(y0 - y1, .1)))
    for q in S.get("square", []):
        a, b, d = [c.g(q[i], q[i + 1], *q[6:7]) for i in (0, 2, 4)]
        if a is None or b is None or d is None: o.append(2.)
        else: v, w = a - b, d - b; o.append(1.5 * float(v @ w) / max(np.hypot(*v) * np.hypot(*w), 1e-6))
    if "horizon" in S: o.append(4 * (c.px(0, 1e7)[1] - S["horizon"]) / (2 * c.c[1]))
    return np.array(o)
def metres(plan):
    """the plan's camera -> function g(px, py, z=0): pixel of the drawing's crop -> (x, y) metres where it meets the level z; None over the horizon"""
    if isinstance(plan, str):
        import os; plan = plan if plan.endswith(".plan.json") else plan.rsplit(".", 1)[0] + ".plan.json"; plan = json.load(open(plan, encoding="utf8"))
    assert isinstance(plan, dict) and "camera" in plan, "no camera in it: give the SPEC.plan.json that  place.py fit SPEC.json  has written"
    C, (W, H) = plan["camera"], plan["size"]; e, t = np.array(C["eye"], float), np.array(C["target"], float); f = (t - e) / np.linalg.norm(t - e); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); F = H / 2 / math.tan(math.radians(C["fov_upright"]) / 2)
    def g(px, py, z=0.):
        d = f * F + r * (px - W / 2) - u * (py - H / 2); k = (z - e[2]) / d[2] if abs(d[2]) > 1e-9 else -1; return (float(e[0] + d[0] * k), float(e[1] + d[1] * k)) if k > 0 else None
    g.F, g.W, g.H, g.eye, g.way = F, W, H, e, f[:2] / np.linalg.norm(f[:2]); return g
def at(path, points):
    import re; g = metres(path); bad = 0
    for p in points:
        m = re.fullmatch(r"(-?[\d.]+),(-?[\d.]+)(?:,(-?[\d.]+)|@([\d.]+))?", p); m or contract.wrong("not a point: %s   (x,y or x,y,z or x,y@metres, without blanks)" % p); x, y = float(m[1]), float(m[2])
        if m[4]: k = (float(m[4]) - g.eye[:2] @ g.way) / g.F; print("%-16s a peak %.0f m into the picture: x %.0f, 1 pixel = %.3f m (its height = pixels over the foot of the range x %.3f)" % (p, float(m[4]), (x - g.W / 2) * k + g.eye[:2] @ np.array([g.way[1], -g.way[0]]), k, k)); continue
        q = g(x, y, float(m[3] or 0)); bad += q is None; print("%-16s %s" % (p, "x %.2f  y %.2f   on the level %g" % (*q, float(m[3] or 0)) if q else "over the horizon: no ground there (a far peak: %s,%s@2000)" % (m[1], m[2])))
    sys.exit(bool(bad))
def houses(Q, S):
    """{name: (depth, eaves, ridge, "x" | "y")} for every house of the plan, from "bodies" (else 7, 3, 6); a house read by its ridge has the ridge's own height, along its front"""
    BO = S.get("bodies", {}); o = {}
    for k, v in Q["feet"].items(): dp, *more = BO.get(k, BO.get("*", [7, 3, 6])); ev, rg = (more + [3, 6][len(more):])[:2]; way = (more[2:] or ["x"])[0]; o[k] = (dp, min(ev, v["ridge"] - .3), v["ridge"], "x") if "ridge" in v else (dp, ev, rg, way)
    return o
def proves(Q, S, what):
    """nothing given = nothing proven: say it and end"""
    no = []
    if not Q["feet"]: no.append("no house (\"feet\" or \"ridges\")")
    if not S.get("bodies") and not S.get("walls"): no.append("neither \"bodies\" (depth, eaves, ridge) nor \"walls\" (height, thickness)")
    if no: print("NOTHING PROVEN by %s: the SPEC holds %s.  Give them and run it again; this is no PASS" % (what, " and ".join(no))); sys.exit(1)
    for k, t in (("bodies", "every house taken as 7 m deep"), ("walls", "no wall looked at")):
        if not S.get(k): print("NOT PROVEN: no \"%s\" in the SPEC, %s" % (k, t))
FLAT = math.log(.5 / math.tan(math.radians(6)))          # no lens under 12 degrees upright: drawings almost without perspective otherwise run to an eye a kilometre high
def cost(p, S, sz):
    if not (1 < p[2] < 2000 and .03 < p[1] < 1.5) or p[0] > FLAT: return 1e9
    e = np.abs(faults(Cam(sz[1] * math.exp(p[0]), p[1], p[2], *sz), S)); return float(np.where(e < .25, e * e, .5 * e - .0625).mean())      # one bad reading does not pull the camera
def fit(path):
    contract.gone(*[path.rsplit(".", 1)[0] + e for e in (".plan.json", ".over.jpg")])
    S = json.load(open(path, encoding="utf8")); im = pic(S["picture"], S.get("crop")); sz = im.size; n = [len(S.get(k, [])) for k in ("known", "up", "square")]; assert n[0] + n[1] >= 5 and sum(n) + 2 * ("horizon" in S) >= 7, "too few measures: known %d up %d square %d" % tuple(n)
    G = sorted((cost((lf, pt, h), S, sz), lf, pt, h) for lf in np.linspace(-.3, 2.6, 13) for pt in np.radians(range(6, 70, 5)) for h in np.geomspace(4, 600, 22))[:12]; R = []
    for c0, *p in G:
        st = np.array([.12, .05, .12]); p = np.array(p)
        for _ in range(260):
            for i, d in itertools.product(range(3), (1, -1)):
                q = p.copy(); q[i] = q[i] * math.exp(d * st[2]) if i == 2 else q[i] + d * st[i]; c = cost(q, S, sz)
                if c < c0: p, c0 = q, c; break
            else: st *= .7
            if st.max() < 1e-5: break
        R.append((c0, *p))
    R.sort(); _, lf, pt, h = R[0]; c = Cam(sz[1] * math.exp(lf), pt, h, *sz); o0 = c.g(*S["origin"]) if "origin" in S else np.zeros(2); ax = S.get("axis"); d = c.g(*ax[2:]) - c.g(*ax[:2]) if ax else np.array([1., 0]); a = math.atan2(d[1], d[0]); M = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    w = lambda x, y, z=0.: (lambda q: None if q is None else [round(float(v), 2) for v in M @ (q - o0)] + [z])(c.g(x, y, z)); e = faults(c, S); names = ["%s %d" % (k, i) for k in ("known", "up", "square") for i in range(len(S.get(k, [])))] + ["horizon"]
    print("camera: height %.1f m, pitch %.1f, angle of view (upright) %.1f, horizon at pixel row %.0f" % (h, math.degrees(pt), 2 * math.degrees(math.atan(sz[1] / 2 / c.F)), c.px(0, 1e7)[1] if pt < 1.4 else -1)); print("mean fault of the measures %.0f %%" % (100 * np.abs(e).mean()), "| worst:", ", ".join("%s %+.0f %%" % (names[i], 100 * e[i]) for i in np.argsort(-np.abs(e))[:4]))
    like = [r for r in R if r[0] < R[0][0] * 1.3 + 2e-4]; sp = [np.hypot(*(np.subtract(*[Cam(sz[1] * math.exp(r[1]), r[2], r[3], *sz).g(*q) if Cam(sz[1] * math.exp(r[1]), r[2], r[3], *sz).g(*q) is not None else np.zeros(2) for q in ((sz[0] * .1, sz[1] * .8), (sz[0] * .9, sz[1] * .5))]))) for r in like]
    if R[0][1] > FLAT - .01: print("almost no perspective in the drawing: the lens stands at its limit of 12 degrees; that is right for such a drawing")
    if max(sp) > 1.12 * min(sp): print("NOT HELD: other cameras fit as well and make the town %.0f %% larger or smaller; give more measures far off, across and upright" % (100 * (max(sp) / min(sp) - 1)))
    F = {}
    for k, v in S.get("feet", {}).items():
        p, q = w(v[0], v[1], *v[4:5]), w(v[2], v[3], *v[4:5])
        if p and q: F[k] = dict(a=p, b=q, w=round(math.dist(p[:2], q[:2]), 1), turn=round(math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))))
        else: print("over the horizon:", k)
    BO, view = S.get("bodies", {}), M @ np.array([0., 1.])
    for k, v in S.get("ridges", {}).items():
        assert len(v) in (5, 6), "ridges: %s wants [x0, y0, x1, y1, height of the ridge(, height of the ground)]" % k; g0 = float(v[5]) if len(v) > 5 else 0.; p, q = w(v[0], v[1], g0 + v[4]), w(v[2], v[3], g0 + v[4])
        if not (p and q): print("over the horizon:", k); continue
        p, q = np.array(p[:2]), np.array(q[:2]); d = (q - p) / max(np.linalg.norm(q - p), .01); n = np.array([-d[1], d[0]])
        if n @ view < 0: p, q, d, n = q, p, -d, -n          # left and right as seen from before the long side one sees
        h_ = BO.get(k, BO.get("*", [7]))[0] / 2; a_, b_ = p - n * h_, q - n * h_; F[k] = dict(a=[*[round(float(c), 2) for c in a_], g0], b=[*[round(float(c), 2) for c in b_], g0], w=round(float(np.linalg.norm(q - p)), 1), turn=round(math.degrees(math.atan2(d[1], d[0]))), ridge=float(v[4]), mid=[round(float(c), 2) for c in (p + q) / 2])
    LN = {k: [w(*p) for p in v] for k, v in S.get("lines", {}).items()}; LN.update({k: [[*p[:2], p[2] if len(p) > 2 else 0.] for p in v] for k, v in S.get("lines_m", {}).items()}); W = sorted(v["w"] for v in F.values())
    for k, v in F.items(): print("%-10s front %5.1f m  turn %4d  at %7.1f %7.1f" % (k, v["w"], v["turn"], v["a"][0], v["a"][1]), "  <- look again" if W and not .55 < v["w"] / W[len(W) // 2] < 1.9 else "")
    P = np.array([p[:2] for v in F.values() for p in (v["a"], v["b"])] + [p[:2] for v in LN.values() for p in v if p] or [[0, 0]]); size = np.ptp(P, 0)
    print("whole: %.0f x %.0f m, %d buildings, middle front %.1f m = 1/%.0f of the breadth" % (*size, len(F), W[len(W) // 2] if W else 0, size[0] / W[len(W) // 2] if W else 0))
    Mi = M.T; back = lambda x, y, z=0.: c.px(*(Mi @ np.array([x, y]) + o0), z); eye = M @ (np.zeros(2) - o0); aim = M @ (np.array([0, 100.]) - o0); base = path.rsplit(".", 1)[0]
    json.dump(dict(size=sz, camera=dict(eye=[round(float(eye[0]), 2), round(float(eye[1]), 2), round(h, 2)], target=[round(float(aim[0]), 2), round(float(aim[1]), 2), round(h - 100 * math.tan(pt), 2)], fov_upright=round(2 * math.degrees(math.atan(sz[1] / 2 / c.F)), 3)), feet=F, lines=LN), open(base + ".plan.json", "w", encoding="utf8"), indent=0)
    k = max(1, round(1400 / sz[0])); im = im.resize((sz[0] * k, sz[1] * k), Image.LANCZOS); D = ImageDraw.Draw(im); lo, hi = np.floor(P.min(0) / 10) * 10, np.ceil(P.max(0) / 10) * 10
    def line(p, q, col, wd=1):
        for t in np.linspace(0, 1, 13)[:-1]:
            m = [np.array(p) + (np.array(q) - p) * s for s in (t, t + 1 / 12)]
            if all(((Mi @ v[:2] + o0) @ c.f[:2]) > 1 for v in m): D.line([tuple(k * u for u in back(*v[:2])) for v in m], fill=col, width=wd)
    for x in np.arange(lo[0], hi[0] + 1, 10): line((x, lo[1]), (x, hi[1]), (255, 0, 255) if x == 0 else (0, 255, 255), 1)
    for y in np.arange(lo[1], hi[1] + 1, 10): line((lo[0], y), (hi[0], y), (255, 0, 255) if y == 0 else (0, 255, 255), 1)
    for n_, v in S.get("feet", {}).items(): D.line([k * v[0], k * v[1], k * v[2], k * v[3]], fill=(255, 40, 40), width=3); D.text((k * (v[0] + v[2]) / 2, k * (v[1] + v[3]) / 2), n_, fill=(255, 255, 0))
    for n_, v in S.get("ridges", {}).items(): D.line([k * v[0], k * v[1], k * v[2], k * v[3]], fill=(255, 40, 255), width=3); D.text((k * (v[0] + v[2]) / 2, k * (v[1] + v[3]) / 2), n_, fill=(255, 255, 0))
    im.thumbnail((1400, 1400)); im.save(base + ".over.jpg", quality=88); print("->", base + ".plan.json", base + ".over.jpg", "(10 m net)")
def boxes(path):
    contract.gone(*[path.rsplit(".", 1)[0] + e for e in (".boxes.jpg", ".ruler.jpg", ".ours.png")])
    import os; S = json.load(open(path, encoding="utf8")); base = path.rsplit(".", 1)[0]; Q = json.load(open(base + ".plan.json", encoding="utf8")); d_ = os.path.dirname(os.path.abspath(path)); sys.path[:0] = [d_ if os.path.exists(d_ + "/form.py") else d_ + "/spec15", os.path.dirname(os.path.abspath(__file__))]; import form
    W_, H_ = Q["size"]; k = max(1, round(760 / W_)); W, H = W_ * k, H_ * k; Z0 = S.get("zero", 0.); C = Q["camera"]; e = np.array(C["eye"], float) + [0, 0, Z0]; t = np.array(C["target"], float) + [0, 0, Z0]; f = (t - e) / np.linalg.norm(t - e); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); F = H / 2 / math.tan(math.radians(C["fov_upright"]) / 2)
    X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); D = f + (X[..., None] - W / 2) / F * r - (Y[..., None] - H / 2) / F * u; P = np.array([p[:2] for v in Q["feet"].values() for p in (v["a"], v["b"])] + [p[:2] for v in Q["lines"].values() for p in v if p]); mid, far = P.mean(0), 2.6 * np.linalg.norm(P.mean(0) - e[:2]) + 500
    st = max(.8, far / 1100); lo = np.minimum(e[:2], mid) - far; n = int(2 * far / st) + 2; lo = mid - far; gx, gy = np.meshgrid(lo[0] + np.arange(n) * st, lo[1] + np.arange(n) * st); G = np.asarray(form.land(gx, gy), float); sea = S.get("sea"); G0 = np.maximum(G, sea) if sea is not None else G
    def h(x, y): a = np.clip((x - lo[0]) / st, 0, n - 1.01); b = np.clip((y - lo[1]) / st, 0, n - 1.01); i, j = a.astype(int), b.astype(int); a, b = a - i, b - j; return (G0[j, i] * (1 - a) + G0[j, i + 1] * a) * (1 - b) + (G0[j + 1, i] * (1 - a) + G0[j + 1, i + 1] * a) * b
    DD = D.reshape(-1, 3); top = G0.max(); T = np.maximum(2., np.where(DD[:, 2] < 0, (e[2] - top - .5) / np.maximum(-DD[:, 2], 1e-9), 2.)).clip(2., far); last = T.copy(); done = np.zeros(W * H, bool); A_ = np.arange(W * H)          # over the highest land nothing is met
    GM = G0.copy(); c_ = int(10 / st) + 1          # the highest land within 10 m: above it one may go 8 m at once
    while c_ > 0:
        q_ = max(1, (c_ + 1) // 2); c_ -= q_
        for ax in (0, 1): B_ = GM.copy(); a_ = [slice(None)] * 2; b_ = a_[:]; a_[ax], b_[ax] = slice(q_, None), slice(None, -q_); B_[tuple(a_)] = np.maximum(B_[tuple(a_)], GM[tuple(b_)]); B_[tuple(b_)] = np.maximum(B_[tuple(b_)], GM[tuple(a_)]); GM = B_
    hm = lambda x, y: GM[np.clip((y - lo[1]) / st, 0, n - 1).astype(int), np.clip((x - lo[0]) / st, 0, n - 1).astype(int)]
    for _ in range(600):
        d_, t_ = DD[A_], T[A_]; z = e[2] + d_[:, 2] * t_; hit = z < h(e[0] + d_[:, 0] * t_, e[1] + d_[:, 1] * t_); done[A_[hit]] = True; go = ~hit & (t_ < far) & ~((d_[:, 2] >= 0) & (z > top)); A_, t_, z, d_ = A_[go], t_[go], z[go], d_[go]; last[A_] = t_; T[A_] = t_ + np.maximum(np.where(z + 8 * d_[:, 2] > hm(e[0] + d_[:, 0] * t_, e[1] + d_[:, 1] * t_) + .3, 8., .4), .005 * t_ + .3 * np.minimum(np.maximum(z - top, 0), 300))
        if not len(A_): break
    T, last, done = T.reshape(H, W), last.reshape(H, W), done.reshape(H, W)
    a, b = last.copy(), T.copy()
    for _ in range(9): m = (a + b) / 2; q = e[2] + D[..., 2] * m < h(e[0] + D[..., 0] * m, e[1] + D[..., 1] * m); b = np.where(q, m, b); a = np.where(q, a, m)
    x, y = e[0] + D[..., 0] * b, e[1] + D[..., 1] * b; gyy, gxx = np.gradient(G, st); sl = lambda A: A[np.clip(((y - lo[1]) / st).astype(int), 0, n - 1), np.clip(((x - lo[0]) / st).astype(int), 0, n - 1)]; sx, sy = sl(gxx), sl(gyy); N = np.stack([-sx, -sy, np.ones_like(sx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); li = np.clip(N @ np.array([-.5, -.45, .74]), .15, 1)[..., None]; steep = np.hypot(sx, sy)[..., None]
    I = np.where(steep > .8, [150, 146, 138], np.where(steep > .4, [140, 140, 100], [124, 146, 84])) * (.45 + .6 * li); I = np.where((sl(G) < sea)[..., None], [58, 96, 120], I) if sea is not None else I; I = np.where(done[..., None], I, [190, 208, 220]).astype(float); Zb = np.where(done, b, 1e9)
    def tri(A, col):
        A = np.array(A, float) - e; w = A @ f
        if (w < .5).any(): return
        q = np.stack([W / 2 + F * (A @ r) / w, H / 2 - F * (A @ u) / w], 1); x0, y0 = np.maximum(np.floor(q.min(0)), 0).astype(int); x1, y1 = np.minimum(np.ceil(q.max(0)), (W - 1, H - 1)).astype(int); d = float((q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0]))
        if x1 < x0 or y1 < y0 or abs(d) < 1e-6: return
        xx, yy = X[y0:y1 + 1, x0:x1 + 1], Y[y0:y1 + 1, x0:x1 + 1]; l1 = ((xx - q[0, 0]) * (q[2, 1] - q[0, 1]) - (yy - q[0, 1]) * (q[2, 0] - q[0, 0])) / d; l2 = ((yy - q[0, 1]) * (q[1, 0] - q[0, 0]) - (xx - q[0, 0]) * (q[1, 1] - q[0, 1])) / d; l0 = 1 - l1 - l2; z = 1 / np.maximum(l0 / w[0] + l1 / w[1] + l2 / w[2], 1e-9); m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0) & (z < Zb[y0:y1 + 1, x0:x1 + 1] + .15); nn = np.cross(A[1] - A[0], A[2] - A[0]); nn /= np.linalg.norm(nn) + 1e-9; nn = nn if nn @ A[0] < 0 else -nn; I[y0:y1 + 1, x0:x1 + 1][m] = np.array(col) * (.5 + .55 * max(0, nn @ np.array([-.5, -.45, .74]))); Zb[y0:y1 + 1, x0:x1 + 1][m] = z[m]
    quad = lambda a_, b_, c_, d_, col: (tri((a_, b_, c_), col), tri((a_, c_, d_), col))
    def body(p, d, wd, dp, z, ev, rg, way, wall, roof):          # p left front foot, d unit along the front
        n_ = np.array([-d[1], d[0]]); c = [np.append(p + d * i + n_ * j, z) for i, j in ((0, 0), (wd, 0), (wd, dp), (0, dp))]; up = lambda q, v: q + [0, 0, v]
        for i in range(4): a_, b_ = c[i], c[(i + 1) % 4]; quad(up(a_, -2), up(b_, -2), up(b_, ev), up(a_, ev), wall)
        c = [up(q, ev) for q in c]
        if rg <= ev + .05: return quad(*c, roof)
        g = ((c[0] + c[3]) / 2, (c[1] + c[2]) / 2) if way == "x" else ((c[0] + c[1]) / 2, (c[3] + c[2]) / 2); g = [up(q, rg - ev) for q in g]
        if way == "x": quad(c[0], c[1], g[1], g[0], roof); quad(c[2], c[3], g[0], g[1], roof); tri((c[0], c[3], g[0]), wall); tri((c[1], c[2], g[1]), wall)
        else: quad(c[1], c[2], g[1], g[0], roof); quad(c[3], c[0], g[0], g[1], roof); tri((c[0], c[1], g[0]), wall); tri((c[2], c[3], g[1]), wall)
    BO = houses(Q, S); bad = []
    for n_, v in Q["feet"].items():
        dp, ev, rg, *way = BO[n_]; p, q = np.array(v["a"][:2]), np.array(v["b"][:2]); L = np.linalg.norm(q - p); z = Z0 + v["a"][2]; g_ = float(form.land(np.array([(p[0] + q[0]) / 2]), np.array([(p[1] + q[1]) / 2]))[0]); abs(g_ - z) > .6 and bad.append("%s %+.1f" % (n_, g_ - z)); body(p, (q - p) / max(L, .1), L, dp, z, ev, rg, (way or ["x"])[0], (206, 190, 160), (170, 72, 52))
    for n_, (hh, th) in S.get("walls", {}).items():
        for p, q in zip(Q["lines"][n_], Q["lines"][n_][1:]):
            if p and q: a_, b_ = np.array(p[:2]), np.array(q[:2]); L = np.linalg.norm(b_ - a_); L > .1 and body(a_, (b_ - a_) / L, L, th, Z0 + (p[2] + q[2]) / 2, hh, hh, "x", (186, 172, 140), (198, 186, 156))
    im = Image.fromarray(np.clip(I, 0, 255).astype(np.uint8)); im.resize((W_, H_), Image.LANCZOS).save(base + ".ours.png"); O = pic(S["picture"], S.get("crop")).resize((W, H), Image.LANCZOS); B = Image.new("RGB", (2 * W + 8, H)); B.paste(O, (0, 0)); B.paste(im, (W + 8, 0)); B.thumbnail((1500, 1500)); B.save(base + ".boxes.jpg", quality=88)
    k2 = max(1, round(1400 / W_)); RL = Image.new("RGB", (W_ * k2, 2 * H_ * k2 + 8))
    for i, src in enumerate((pic(S["picture"], S.get("crop")), im)):
        q = src.resize((W_ * k2, H_ * k2), Image.LANCZOS); D2 = ImageDraw.Draw(q); g = 20 if W_ < 700 else 50
        for v in range(0, W_, g): D2.line([v * k2, 0, v * k2, H_ * k2], fill=(255, 255, 0) if v % (5 * g) == 0 else (0, 0, 0), width=1); D2.text((v * k2 + 2, 1), str(v), fill=(255, 255, 0))
        for v in range(0, H_, g): D2.line([0, v * k2, W_ * k2, v * k2], fill=(255, 255, 0) if v % (5 * g) == 0 else (0, 0, 0), width=1); D2.text((2, v * k2 + 1), str(v), fill=(255, 255, 0))
        RL.paste(q, (0, i * (H_ * k2 + 8)))
    RL.save(base + ".ruler.jpg", quality=85)
    if bad: print("land and foot differ (land minus foot, m):", ", ".join(bad[:20]), "..." if len(bad) > 20 else "")
    print("->", base + ".boxes.jpg", base + ".ours.png")
def check(path):
    import os; S = json.load(open(path, encoding="utf8")); Q = json.load(open(path.rsplit(".", 1)[0] + ".plan.json", encoding="utf8")); d_ = os.path.dirname(os.path.abspath(path)); sys.path[:0] = [d_ if os.path.exists(d_ + "/form.py") else d_ + "/spec15", os.path.dirname(os.path.abspath(__file__))]; import form; Z0 = S.get("zero", 0.); R, bad = {}, 0
    def rect(a, b, dp): a, b = np.array(a[:2], float), np.array(b[:2], float); d = (b - a) / max(np.linalg.norm(b - a), .01); n = np.array([-d[1], d[0]]); return np.array([a, b, b + n * dp, a + n * dp])
    proves(Q, S, "check"); BO = houses(Q, S)
    for k, v in Q["feet"].items(): R[k] = rect(v["a"], v["b"], BO[k][0])
    for k, (h_, th) in S.get("walls", {}).items():
        L = [p for p in Q["lines"].get(k, []) if p]
        for i in range(len(L) - 1): R["%s/%d" % (k, i)] = rect(L[i], L[i + 1], th)
    def deep(A, B):
        m = 1e9
        for P in (A, B):
            for i in range(len(P)): e = P[(i + 1) % len(P)] - P[i]; n = np.array([-e[1], e[0]]) / max(np.linalg.norm(e), 1e-6); a, b = A @ n, B @ n; m = min(m, min(a.max(), b.max()) - max(a.min(), b.min()))
        return m
    N = list(R); F = set(Q["feet"])
    for i, a in enumerate(N):
        for b in N[i + 1:]:
            if (a in F or b in F) and (d := deep(R[a], R[b])) > .25: bad += 1; print("in one another: %s %s %.1f m" % (a, b, d))
    for k in F:
        P = R[k]; c = P.mean(0); P = c + (P - c) * .94; g = np.asarray(form.land(P[:, 0], P[:, 1])) - Z0 - Q["feet"][k]["a"][2]
        if np.abs(g).max() > .4: bad += 1; print("land not level: %s, corners (front left, right, back right, left) %s" % (k, np.round(g, 1)))
    if "place" in S: la, lo, tu = S["place"]; x, y = S.get("at", (0, 0)); t = math.radians(tu); print("the plan's 0,0 = %.5f, %.5f, turn %g" % (la + (x * math.sin(t) + y * math.cos(t)) / 22238.4, lo + (x * math.cos(t) - y * math.sin(t)) / (22238.4 * math.cos(math.radians(la))), tu))
    print("CHECK: %d faults in %d houses and %d pieces of wall" % (bad, len(F), len(N) - len(F))); sys.exit(bool(bad))
def stat(im, b):          # one box: mean, lit fifth, dark fifth; contrast finer than 3 px, between 3 and 20 px
    c = im.crop([int(v) for v in b]); a = np.asarray(c, float); L = a @ np.array([.299, .587, .114]); g = c.convert("L"); f = lambda r: np.asarray(g.filter(ImageFilter.GaussianBlur(r)), float); p = lambda m: a[m].mean(0)
    return dict(c=np.array([p(L > -1), p(L >= np.percentile(L, 80)), p(L <= np.percentile(L, 20))]), fine=(L - f(3)).std(), mid=(f(3) - f(20)).std(), dk=(L < 60).mean() * 100, wh=(L > 200).mean() * 100, m=L.mean())
def line(s): return "%s lit %s dark %s fine%5.1f mid%5.1f <60 %2d%% >200 %4.1f%%" % (*("#%02x%02x%02x" % tuple(int(q) for q in v) for v in s["c"]), s["fine"], s["mid"], s["dk"], s["wh"])
LIN = lambda c: (np.clip(c, 1, 255) / 255) ** 2.2
SRGB = lambda c: 255 * np.clip(c, 0, 1) ** (1 / 2.2)
def light_of(D, O):       # the light all boxes of one side share: brightness free, warmth at most 12 % a channel, so a wrong material is never excused as light
    r = np.log(np.array([LIN(d["c"][0]) / LIN(o["c"][0]) for d, o in zip(D, O)])); k = np.median(r.mean(1)); return np.exp(k + np.clip(np.median(r - r.mean(1)[:, None], 0), -.12, .12))
def colour(path):
    S = json.load(open(path, encoding="utf8")); A, B = pic(S["drawing"], S.get("drawing_crop")), pic(S["ours"], S.get("ours_crop")); k = A.width / B.width; B = B.resize((A.width, round(B.height * k)), Image.LANCZOS); C = S["colour"]; no = set(S.get("not_sculpted", [])); sh = set(S.get("shade", [])); assert not (no | sh) - set(C), "names in shade / not_sculpted that are no boxes: %s" % ((no | sh) - set(C))
    out = ["%s (%s)" % (n, w) for n, q in C.items() for w, b, im, f in (("drawing", q[0], A, 1), ("ours", q[1], B, k)) if not (0 <= b[0] * f and 0 <= b[1] * f and b[2] * f <= im.width + 1 and b[3] * f <= im.height + 1 and (b[2] - b[0]) * f >= 3 and (b[3] - b[1]) * f >= 3)]
    if out: contract.wrong("boxes outside the picture or under 3 pixels, nothing measured: " + ", ".join(out))
    D, O = {n: stat(A, a) for n, (a, b) in C.items()}, {n: stat(B, [round(v * k) for v in b]) for n, (a, b) in C.items()}; use = [n for n in C if n not in no]; side = {s: [n for n in use if (n in sh) == s] for s in (False, True)}
    if len(side[False]) < 5: sys.exit(print("at least 5 boxes on lit surfaces are wanted") or 2)
    G = {False: light_of(*[[X[n] for n in side[False]] for X in (D, O)])}; G[True] = light_of(*[[X[n] for n in side[True]] for X in (D, O)]) if len(side[True]) >= 3 else G[False]
    raw, own = [], []; low = lambda e: max(0, 100 - 1.5 * max(0, e - 5))
    for n in use:
        d, o, g = D[n], O[n], G[n in sh]; e = float(np.sqrt(((d["c"] - o["c"]) ** 2).mean(1)).mean()); m = .6 * low(e) + 40 * min(d["mid"], o["mid"]) / max(d["mid"], o["mid"], 1e-6)
        w = SRGB(LIN(o["c"][0]) * g); q = float(np.sqrt(((d["c"][0] - w) ** 2).mean())); r = (o["fine"] / o["m"]) / max(d["fine"] / d["m"], .02); t = max(0, 1 - max(0, abs(math.log(max(r, 1e-6))) - math.log(1.8))); M = .7 * low(q) + 30 * t; raw.append(m); own.append(M)
        want = "#%02x%02x%02x" % tuple(int(v) for v in SRGB(np.clip(LIN(d["c"][0]) / g, 0, 1))); print("%-20s sculpted %3d  (with light %3d)  ours is %s, should be %s in ITS OWN light%s%s\n%29s drawing %s\n%29s ours    %s" % (n, M, m, "#%02x%02x%02x" % tuple(int(v) for v in o["c"][0]), want, "" if q <= 10 else "  <- MATERIAL off by %d" % q, "" if t == 1 else "  <- GRAIN x%.1f" % r, "", line(d), "", line(o)))
    for s, t in ((False, "lit"), (True, "shaded")):
        if side[s]: print("light of the %s side, drawing / ours: x%.2f %.2f %.2f, taken out%s" % (t, *G[s], "" if not s or len(side[True]) >= 3 else " (the lit side's: 3 shaded boxes are wanted for its own)"))
    print("SCULPTED %.0f of %d boxes, lowest %.0f (materials and grain, the picture's light taken out)   with light %.0f" % (np.mean(own), len(own), min(own), np.mean(raw)))
def gate(path):
    S = json.load(open(path, encoding="utf8")); A, B = pic(S["drawing"], S.get("drawing_crop")).size, pic(S["ours"], S.get("ours_crop")).size; T = S["things"]; assert len(T) >= 8, "at least 8 things, spread over the picture"
    c = lambda b, s: np.array([(b[0] + b[2]) / 2 / s[0], (b[1] + b[3]) / 2 / s[0]]); z = lambda b, s: math.sqrt(max((b[2] - b[0]) * (b[3] - b[1]), 1)) / s[0]; N = list(T); P, Q = np.array([c(T[n][0], A) for n in N]), np.array([c(T[n][1], B) for n in N]); R = np.array([z(T[n][1], B) / z(T[n][0], A) for n in N]); e = np.hypot(*(Q - P).T)
    mp, mq = P.mean(0), Q.mean(0); k = float(((P - mp) * (Q - mq)).sum() / ((P - mp) ** 2).sum()); e2 = np.hypot(*((Q - mq) / k - (P - mp)).T); far = np.ptp(P, 0)
    for i in np.argsort(-e): print("%-22s off %4.1f %% of the breadth (%+.1f right, %+.1f down)   size x%.2f" % (N[i], 100 * e[i], 100 * (Q[i] - P[i])[0], 100 * (Q[i] - P[i])[1], R[i]))
    bad = []
    if min(far[0], far[1] * A[0] / A[1]) < .4: bad.append("the things stand too close together to prove anything: spread them")
    if e.mean() > .03 or e.max() > .08: bad.append("PLACES: mean %.1f %% (at most 3), worst %.1f %% (at most 8)" % (100 * e.mean(), 100 * e.max()) + (": the CAMERA is off (picture shifted %+.1f right, %+.1f down, scale x%.2f; without that mean %.1f %%)" % (*(100 * (mq - mp)), k, 100 * e2.mean()) + (" AND THE PLAN" if e2.mean() > .03 else "") if e2.mean() < .6 * e.mean() else ": the PLAN is off"))
    r = float(np.median(R))
    if not .87 < r < 1.15: bad.append("SIZE: things are x%.2f of the drawing's" % r)
    if (np.abs(np.log(R / r)) > math.log(1.35)).sum() > len(N) // 5: bad.append("PROPORTION: " + ", ".join("%s x%.2f" % (N[i], R[i]) for i in np.argsort(-np.abs(np.log(R / r)))[:4]))
    for n, (a, b) in S.get("count", {}).items():
        if not .9 <= b / max(a, 1) <= 1.1: bad.append("COUNT: %s %d, drawn %d" % (n, b, a))
    if not S.get("count") and not S.get("land"): bad.append("no count of the houses seen given (a land without houses: \"land\": true)")
    print("mean %.1f %%, worst %.1f %%, size x%.2f" % (100 * e.mean(), 100 * e.max(), r)); print("PASS: places and sizes" if not bad else "NOT YET\n- " + "\n- ".join(bad)); print("NOT PROVEN by this: colours (colour), things nobody gave a box (detail.py gate), what is hidden in the picture, ways (ways.py, check.py)"); sys.exit(bool(bad))
if __name__ == "__main__":
    import contract
    sys.stdout.reconfigure(encoding="utf8")
    if len(sys.argv) > 3 and sys.argv[1] == "at": at(sys.argv[2], sys.argv[3:])
    if len(sys.argv) != 3 or sys.argv[1] not in ("fit", "boxes", "check", "gate", "colour"): sys.exit(print(__doc__) or 2)
    {"fit": fit, "boxes": boxes, "check": check, "gate": gate, "colour": colour}[sys.argv[1]](sys.argv[2])
