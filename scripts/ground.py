"""python ground.py WORK [paint | mesh | flags | rock | stones | water | grass | backdrop ..]      the ground of WORK/form.py: painted meadow, earth, streets, fields; paving of real stones; the cut rock as GLB; fallen stones; water; high grass; far mountains.   Without a word: all of them; one that fails says so, the others go on, exit 1 at the end.
Writes WORK/out/: near.glb (the painted square near.png), far_*.glb, rock_*.glb, flags.glb, stones.glb, water.glb, grass.glb, backdrop.glb, apron.glb; town.py puts them together.  Colours are the DRAWING's colours (what the eyedropper gives in the light); light.py turns them into paint.
form.py may hold  GROUND = dict(..), all optional:
  WIN (x0, x1, y0, y1) the painted square (else round the houses of layout.json), PPM 16 pixels a metre, FAR (x0, x1, y0, y1) the land round it: one order for WIN, FAR and DOMAIN
  grass (dark, light, dry, shade, heath) painted only;  or high grass that stands:  {"height": .6, "hexes": ["#.." ..], "density": 1.0 tufts a m2 (, "box": (x0, x1, y0, y1) else WIN, "wind": degrees it leans to, 0 = right)}: not in houses, water, streets, yards, fields, nor in the outlines NOGRASS = [[(x, y) ..] ..]
  earth (dark, light, wet), rock hex, rock_look "soft" | "plates", rock_contrast .5, bank, patches .13 trodden darker and lighter places
  yards [outlines] of earth, lanes [(line, breadth)], ways [(line, breadth)] paths over land, ruts [(line, half gauge)], gravel [(outlines, hex)], fields [outlines], field hex, wear (outline, hex, amount), scree (function(X, Y) -> 0..1, hex)
  pave dict(polys [outlines], lines [(line, half breadth)], size (.98, .74), tone (lo, hi), hex, avoid [(x, y, r)], ok function(x, y)), foot_shade (metres, strength) darker ground at walls (1.0, .30)
  lower function(X, Y) -> metres the soft ground lies lower (under quays, along gutters)      rock_tint [(x, y, reach, (r, g, b))] one place of the rock lighter or darker
  stones dict(box, n, most, big, fans [(x, y, rx, ry, k)] heaps of fallen stone, meadow (box, n, [lines kept clear]), banks [(water, from, to)], lips [(x, y, half width)], keep_off function(x, y))
and SEA = height of the sea, WATERS = [[(x, y, z, half width(, foam 0..1)) ..] ..] brooks and falls,
WATER = {"deep": "#..", "shallow": "#.."(, "foam": "#.."), 0: {"deep": .., "shallow": ..}} colours of all water as SEEN; a number = the river WATERS[0] has its own,
BACKDROP = [..] far mountains on the horizon, or where the drawing has them: head of lib/backdrop.py."""
import sys, os, glob, json, math, struct, numpy as np; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, HERE + "/lib") if p not in sys.path]; from landkit import *; import cut, contract; from PIL import Image, ImageDraw, ImageFilter
hexa = lambda h: np.array([int(h.strip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
def setup(work):
    """reads form.py and layout.json, fills in what GROUND leaves out"""
    global form, G, S, WIN, PPM, GAIN, WATERS, SEA, LOW, light, tex, glbio
    form = cut.setup(work); import light, tex, glbio; G = cut.G; S = dict(getattr(form, "GROUND", {})); SEA = cut.SEA; WATERS = cut.WATERS; LOW = getattr(form, "small_stone", lambda x, y, z: np.zeros(np.shape(x), bool)); H = []; g = S.get("grass"); S["cover"] = None
    if isinstance(g, dict):          # high grass: the meadow under it in the same colours
        miss = [k for k in ("height", "hexes") if not g.get(k)]; miss and contract.wrong("form.py: GROUND grass: %s missing" % ", ".join(miss)); h_ = sorted(g["hexes"], key=lambda c: hexa(c).sum()); S["cover"] = g; S["grass"] = tuple(g.get("paint") or [h_[round(v * (len(h_) - 1))] for v in (.3, .75, 1, 0, .5)])
    p = os.path.join(cut.WORK, "layout.json")
    if os.path.exists(p):
        for q in json.load(open(p, encoding="utf8"))["pieces"]:          # outlines of the houses
            j = os.path.join(G, q["piece"] + ".json"); j = json.load(open(j)) if os.path.exists(j) else {}
            if j.get("w") and j.get("in", True): s = q.get("size", 1); s = (s,) * 3 if np.isscalar(s) else s; t = math.radians(q.get("turn", 0)); c, n = math.cos(t), math.sin(t); H.append([(q["x"] + c * a - n * b, q["y"] + n * a + c * b) for a, b in ((-j["w"] / 2 * s[0], -j["d"] / 2 * s[1]), (j["w"] / 2 * s[0], -j["d"] / 2 * s[1]), (j["w"] / 2 * s[0], j["d"] / 2 * s[1]), (-j["w"] / 2 * s[0], j["d"] / 2 * s[1]))])
    S.setdefault("holes", H); D = form.DOMAIN
    if "WIN" not in S: a = np.array([v for h in H for v in h]) if H else np.array([(D[0], D[2]), (D[1], D[3])], float); WIN = tuple(float(v) for v in (*(a.min(0) - 25).round(), *(a.max(0) + 25).round()))
    else: WIN = window(S["WIN"], np.mean([v for h in H for v in h], 0) if H else ((D[0] + D[1]) / 2, (D[2] + D[3]) / 2))
    S["WIN"] = WIN; "FAR" in S and cut.box("GROUND FAR", S["FAR"]); S.setdefault("PPM", 16 if (WIN[2] - WIN[0]) * (WIN[3] - WIN[1]) < 30000 else 10); PPM = S["PPM"]; S.setdefault("FAR", (min(D[0], WIN[0]) - 220, max(D[1], WIN[2]) + 220, min(D[2], WIN[1]) - 220, max(D[3], WIN[3]) + 220))
    for k, v in dict(grass=("7f9049", "95a355", "a3a45b", "6c7f42", "8f964e"), earth=("b39a72", "bea67e", "9c855e"), bank="8f8672", patches=.13, foot_shade=(1.0, .30), rock="9a9284", field="c4a254", yards=[], lanes=[], ways=[], gravel_var=.10).items(): S.setdefault(k, v)
    if isinstance(S.get("stones"), dict) or "stones" not in S: S["stones"] = {**dict(box=(D[0], D[1], D[2], D[3]), n=4000, most=1100, big=2.2), **S.get("stones", {})}
    if SEA is not None: S["SEA"] = True
    m = lambda *h: "%02x%02x%02x" % tuple(int(v) for v in np.mean([hexa(c) for c in h], 0)); pv = S.get("pave") or {}; tex.make(G + "tex", rock=S["rock"], turf=S.get("turf", m(*S["grass"][:3])), scree=S["scree"][1] if S.get("scree") else S.get("sand", m(S["bank"], S["earth"][1])), flag=pv.get("hex", "c4b594"), dirt=S["earth"][0], rock_look=S.get("rock_look", "soft"), rock_contrast=S.get("rock_contrast", .5)); GAIN = {"rock": (1, 1, 1), "turf": (1, 1, 1), "stone": (1, 1, 1), **S.get("gain", {})}; return S
def window(q, heart):
    """WIN = (x0, x1, y0, y1) -> x0, y0, x1, y1 as used below; the order of older form.py files (x0, y0, x1, y1) is understood where only that one makes a square, or only that one holds the town's middle"""
    try: a, b, c, d = [float(v) for v in q]
    except (TypeError, ValueError): contract.wrong("form.py: GROUND WIN must be four numbers (x0, x1, y0, y1), it is %r" % (q,))
    new, old = a < b and c < d, a < c and b < d; holds = lambda x0, x1, y0, y1: x0 < heart[0] < x1 and y0 < heart[1] < y1
    if not (new or old): contract.wrong("form.py: GROUND WIN = (x0, x1, y0, y1) with x0 < x1 and y0 < y1; yours reads as x %g to %g, y %g to %g" % (a, b, c, d))
    if new and not (old and holds(a, c, b, d) and not holds(a, b, c, d)): old and print("WIN read as x %g to %g, y %g to %g (x0, x1, y0, y1)" % (a, b, c, d)); return a, c, b, d
    print("WIN stands in the OLD order (x0, y0, x1, y1): read as x %g to %g, y %g to %g; write WIN=(%g, %g, %g, %g)" % (a, c, b, d, a, c, b, d)); return a, b, c, d
m_turf = lambda: "%02x%02x%02x" % tuple(int(v) for v in np.mean([hexa(c) for c in S["grass"][:3]], 0))          # the middle colour of the meadow
PIC = {"apron": None, "grass": None, "near": "near.jpg", "flags": "tex/flag.png", "stones": "tex/scree.png", "rock": "tex/rock.png", "turf": "tex/turf.png", "snow": "tex/snow.png", "scree": "tex/scree.png", "sand": "tex/dirt.png", "water": None}
def glb(name, P, UV, C=None, N=None, pic=None):
    """triangles P (n, 3, 3) in plan metres -> OUT/name.glb with its picture named beside it"""
    if N is None: N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; N = np.repeat(N[:, None], 3, 1)
    sw = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).astype(np.float32); C = np.ones(P.shape) if C is None else np.broadcast_to(C, P.shape); k = max(1.0, float(np.percentile(C, 99.5))) if len(C) else 1.0; mat = name.split("_")[-1]; glbio.write(G + name + ".glb", [(name, [(sw(P), sw(N), UV.astype(np.float32), C / k, 0)])], [(name, 0, None)], [dict(name=mat, image=pic or PIC[mat], factor=(k, k, k, 1) if k > 1.001 and k < 1 else None)])
def outline_ok(p): return len(p) > 2
def field(): return cut.Field(cut.X0, cut.X1, cut.Y0, cut.Y1)
_N = []
def near():
    if not _N: X, Y = np.meshgrid(np.arange(WIN[0], WIN[2] + .1, .5), np.arange(WIN[1], WIN[3] + .1, .5)); _N.append(np.asarray(form.land(X, Y), float))
    return _N[0]
def bil(A, x0, y0, st, x, y): u, v = np.clip((x - x0) / st, 0, A.shape[1] - 1.001), np.clip((y - y0) / st, 0, A.shape[0] - 1.001); j, i = u.astype(int), v.astype(int); a, b = u - j, v - i; return (A[i, j] * (1 - a) + A[i, j + 1] * a) * (1 - b) + (A[i + 1, j] * (1 - a) + A[i + 1, j + 1] * a) * b
_NZ = []
def height(x, y): _NZ or _NZ.append(near()); x, y = np.asarray(x, float), np.asarray(y, float); k = (x > WIN[0]) & (x < WIN[2]) & (y > WIN[1]) & (y < WIN[3]); return np.where(k, bil(_NZ[0], WIN[0], WIN[1], .5, x, y), form.land(x, y) if not np.all(k) else 0)
def sunk(X, Y, Z, fd): r = fd.at(fd.R, X, Y); g = fd.at(fd.G, X, Y); inb = (X > cut.X0) & (X < cut.X1) & (Y < cut.Y1) & (Y > cut.Y0); return Z - np.where(inb, 5.0 * r * np.sqrt(1 + np.minimum(g, 3) ** 2), 0)
def grain(n, k): a = np.asarray(Image.open(G + "tex/" + n).convert("RGB"), np.float32); m = a.mean((0, 1)); a = a / m if m[0] <= m[1] * 1.08 else np.repeat(a.mean(-1, keepdims=True) / m.mean(), 3, 2); return 1 + (a - 1) * k
def paint():
    """near.jpg: the meadow, streets and fields of WIN as one picture"""
    GRASS, DIRT = grain("turf.png", .8), grain("dirt.png", .8)
    w, h = int((WIN[2] - WIN[0]) * PPM), int((WIN[3] - WIN[1]) * PPM); out = np.zeros((h, w, 3), np.uint8); px = lambda p: [((q[0] - WIN[0]) * PPM, (WIN[3] - q[1]) * PPM) for q in p]; NZ = near()
    def mask(polys=(), lines=(), blur=.5):
        m = Image.new("L", (w // 2, h // 2)); d = ImageDraw.Draw(m); s = lambda p: [(a / 2, b / 2) for a, b in px(p)]; [d.polygon(s(p), fill=255) for p in polys if len(p) > 2]
        for p, wd in lines: r = wd * PPM / 4; d.line(s(p), fill=255, width=max(2, int(r * 2)), joint="curve"); [d.ellipse([x - r, y - r, x + r, y + r], fill=255) for x, y in s(p)]
        return np.asarray(m.filter(ImageFilter.GaussianBlur(blur * PPM / 2)).resize((w, h), Image.BILINEAR), np.float32) / 255
    def up(f, ppm): n = max(1, int(PPM // ppm)); gx, gy = np.meshgrid(WIN[0] + (np.arange(w // n + 1) + .5) * n / PPM, WIN[3] - (np.arange(h // n + 1) + .5) * n / PPM); a = f(gx, gy).astype(np.float32); return np.asarray(Image.fromarray(a).resize(((w // n + 1) * n, (h // n + 1) * n), Image.BILINEAR), np.float32)[:h, :w]
    gc = [hexa(c) for c in S["grass"]]; ec = [hexa(c) for c in S["earth"]]; yard = mask(S.get("yards", []), blur=.9); yard = np.clip(mask(S["yards"], blur=1.5) * 2.3 - 1.05, 0, 1) if S.get("green_edge") else yard; lane = mask(lines=S.get("lanes", []), blur=.5); outw = mask(lines=S.get("ways", []), blur=.6); fld = mask(S.get("fields", []), blur=.25); grav = [(mask(p, blur=.8), hexa(c)) for p, c in S.get("gravel", [])]; pv = S.get("pave"); pave = mask(pv.get("polys", []), [(l, 2 * b) for l, b in pv.get("lines", [])], .5) if pv else None; wear = mask([S["wear"][0]], blur=1.5) if S.get("wear") else None
    zz = up(lambda x, y: bil(NZ, WIN[0], WIN[1], .5, x, y), 4); gy_, gx_ = np.gradient(NZ, .5); slope = up(lambda x, y: bil(np.hypot(gx_, gy_), WIN[0], WIN[1], .5, x, y), 4); RUT = S.get("ruts", []); dist = [up(lambda x, y: seg(x, y, [(q_[0], q_[1], 0) for q_ in p])[0], 5) for p, _ in RUT]; scr = up(S["scree"][0], 2) if S.get("scree") else None; mix = lambda a, c, k: a * (1 - k) + c * k
    FS = S.get("foot_shade"); foot = None          # (metres, strength): the ground is darker at the foot of every wall and house
    if FS:
        hp = S["holes"]; st_ = Image.fromarray(((slope > 1.15) * 255).astype(np.uint8)).resize((w // 4, h // 4), Image.BILINEAR); dr = ImageDraw.Draw(st_); [dr.polygon([((x - WIN[0]) * PPM / 4, (WIN[3] - y) * PPM / 4) for x, y in q_], fill=255) for q_ in hp]; foot = np.asarray(st_.filter(ImageFilter.GaussianBlur(FS[0] * PPM / 4 * .6)).resize((w, h), Image.BILINEAR), np.float32) / 255
    for y0 in range(0, h, 400):
        y1 = min(h, y0 + 400); X, Y = np.meshgrid(WIN[0] + (np.arange(w) + .5) / PPM, WIN[3] - (np.arange(y0, y1) + .5) / PPM); X, Y = X.astype(np.float32), Y.astype(np.float32); T = slice(y0, y1)
        def lo(f, L, s_): n = max(1, int(min(PPM, PPM * L / 9))); gx, gy = np.meshgrid(WIN[0] + (np.arange(w // n + 2)) * n / PPM, WIN[3] - (np.arange(y0 // n, y1 // n + 2)) * n / PPM); a = f(gx, gy, L, s_).astype(np.float32); return np.asarray(Image.fromarray(a).resize((a.shape[1] * n, a.shape[0] * n), Image.BILINEAR), np.float32)[y0 % n:y0 % n + y1 - y0, :w]
        once = {}          # the same noise is asked for by every outline: reckoned once a strip
        def vq(L, s_): return once[L, s_] if (L, s_) in once else once.setdefault((L, s_), lo(vn, L, s_))
        fq = lambda L, s_: lo(lambda x, y, l, q_: fb(x, y, l, q_, 2), L, s_); rag = lambda m, k=.55: np.clip((m[T] + (vq(1.7, 21) * .5 + vq(.5, 22) * .35) * .30 * k * 2 - .42) * 4.5, 0, 1)[..., None]; c1 = lambda a: np.clip(a, 0, 1)[..., None]
        im = mix(gc[0], gc[1], c1(.5 + .42 * fq(13, 1) + .18 * vq(1.4, 5))); im = mix(im, gc[2], c1(vq(17, 7) * 2.2 - .5) * .6); im = mix(im, gc[3], c1(vq(7, 8) * 2.4 - .9) * .55); im = mix(im, gc[4], c1(vq(11, 17) * 2.5 - 1.2) * .5); g = np.ones(X.shape, np.float32)[..., None]; z, s_ = zz[T], slope[T]
        k = c1((s_ - .62 + .25 * vq(1.2, 31)) * 5); im = mix(im, hexa(S.get("bank", "5e5a4e")) * (1 + .16 * vq(.5, 33))[..., None], k); g = g * (1 - k)
        if scr is not None: k = c1(scr[T] * (1 + .5 * vq(3, 42)) * 1.5); im = mix(im, hexa(S["scree"][1]) * (1 + .2 * vq(.6, 43))[..., None], k); g = g * (1 - k)
        if wear is not None: k = c1(wear[T] * (S["wear"][2] + .7 * vq(6, 44) + .3 * vq(1.5, 45))) * .85; im = mix(im, hexa(S["wear"][1]), k); g = g * (1 - .7 * k)
        ea = mix(ec[0], ec[1], c1(.5 + .4 * vq(2.6, 51) + .25 * vq(.7, 52))); ea = mix(ea, ec[2], c1(vq(4.5, 53) * 2.6 - 1.2) * .7)
        for m, k_ in ((yard, .85), (outw, .95), (lane, 1)): k = rag(m) * k_; im = mix(im, ea, k); g = g * (1 - k)
        for (v, wd), d_ in zip(RUT, dist): d = d_[T]; k = np.exp(-((d - wd) / .16) ** 2)[..., None] * .42 * c1(.7 + .6 * vq(2.2, 55)); im = mix(im, ec[2] * .85, k); k = (np.exp(-(d / .3) ** 2) * .35 * np.clip(vq(1.6, 56) + .4, 0, 1))[..., None]; im = mix(im, gc[0] * 1.1, k)
        for m, c in grav: k = rag(m, .4); im = mix(im, c * (1 + S.get('gravel_var', .22) * vq(.45, 61))[..., None], k); g = g * (1 - k)
        if pave is not None: k = rag(pave, .4) * .9; im = mix(im, ec[0] * .95, k); g = g * (1 - k)
        k = rag(fld, .2); im = mix(im, hexa(S.get("field", "a88b52")) * (1 + .04 * np.sign(np.sin(X * 4.4 + Y * 1.3 + vq(4, 71))) + .12 * vq(.5, 72))[..., None], k); g = g * (1 - .6 * k)
        if S.get("SEA"): sh = S.get("shore_y", 1e9); k = (np.clip((.55 + SEA - z + .5 * vq(1.5, 81)) * 3, 0, 1) * (Y < sh))[..., None]; im = mix(im, hexa(S.get("wet", "a08f72")), k); k = (np.clip((.22 + SEA - z) * 4, 0, 1) * (Y < sh))[..., None]; im = mix(im, hexa("77725f"), k); g = np.where((z[..., None] < .6 + SEA) & (Y < sh)[..., None], 0, g); k = c1((SEA - z - .5) * .5) * (Y < sh)[..., None]; im = mix(im, hexa("54665f"), k)
        if S.get("patches"): p_ = S["patches"]; im = im * (1 + p_ * (.55 * fq(9, 91) + .35 * vq(3.2, 92) + .25 * vq(1.1, 93)))[..., None]          # trodden darker and lighter places
        if foot is not None: f_ = np.clip(foot[T] * 1.9 * (1 + .25 * vq(1.3, 94)), 0, 1)[..., None]; im = im * (1 - FS[1] * f_)
        u_ = lambda a: a[(np.floor((WIN[3] - Y) * 128).astype(int)) % 1024, (np.floor((X - WIN[0]) * 128).astype(int)) % 1024]; im = im * (1 - g * .75 + g * .75 * u_(GRASS)) * (1 - (1 - g) * .5 + (1 - g) * .5 * u_(DIRT)); out[T] = light.paint(im.clip(0, 255), 1).clip(0, 255)
    Image.fromarray(out).save(G + "near.jpg", quality=91); print("near.jpg", out.shape[1], "x", out.shape[0])
def cells(polyf, x0, x1, y0, y1, size, seed):
    """irregular flags: shaken points -> each one's nearest region as a polygon (cut by the middle lines to its neighbours)"""
    r = np.random.default_rng(seed); nx, ny = int((x1 - x0) / size[0]), int((y1 - y0) / size[1]); gx, gy = np.meshgrid(np.arange(nx), np.arange(ny)); P = np.stack([x0 + (gx + .5 + (gy % 2) * .5 + r.uniform(-.36, .36, gx.shape)) * size[0], y0 + (gy + .5 + r.uniform(-.36, .36, gx.shape)) * size[1]], -1); keep = polyf(P[..., 0], P[..., 1]); R = []
    for i in range(1, ny - 1):
        for j in range(1, nx - 1):
            if not keep[i, j] : continue
            p = P[i, j]; q = [np.array(v) for v in ((p[0] - 2, p[1] - 2), (p[0] + 2, p[1] - 2), (p[0] + 2, p[1] + 2), (p[0] - 2, p[1] + 2))]
            for a in range(max(0, i - 2), min(ny, i + 3)):
                for b in range(max(0, j - 2), min(nx, j + 3)):
                    if a == i and b == j: continue
                    m = (P[a, b] + p) / 2; n = P[a, b] - p; o = []; s = [(v - m) @ n for v in q]
                    for u in range(len(q)):
                        v = (u + 1) % len(q)
                        if s[u] <= 0: o.append(q[u])
                        if (s[u] < 0) != (s[v] < 0): o.append(q[u] + (q[v] - q[u]) * s[u] / (s[u] - s[v]))
                    q = o
                    if len(q) < 3: break
                if len(q) < 3: break
            if len(q) >= 3: R.append((p, np.array(q)))
    return R
def flags():
    """paving of real stones on streets and squares"""
    pv = S.get("pave")
    if not pv: return
    r = np.random.default_rng(3); P, U, C = [], [], []; a = np.concatenate([np.array([q[:2] for q in p], float) for p in pv.get("polys", [])] + [np.array([q[:2] for q in l], float) for l, _ in pv.get("lines", [])]); x0, y0 = a.min(0) - 5; x1, y1 = a.max(0) + 5; lo, hi = pv.get("tone", (.82, 1.0)); gap = pv.get("cover", 9.0)
    def ok(x, y):
        m = np.zeros(np.shape(x), bool)
        for p in pv.get("polys", []): m |= inside(x, y, p)
        for l, w in pv.get("lines", []): m |= seg(x, y, [(p[0], p[1], 0) for p in l])[0] < w + .35 * vn(x, y, 3, 5)
        m &= vn(x, y, 5, 6) * .6 + vn(x, y, 1.3, 7) * .4 < gap
        for b in pv.get("avoid", []): m &= np.hypot(x - b[0], y - b[1]) > b[2]
        for f in S.get("holes", []): m &= ~inside(x, y, f) if len(f) > 2 else True
        for w in WATERS: d, _, t = seg(x, y, [(b[0], b[1], 0) for b in w]); m &= d > np.interp(t, range(len(w)), [b[3] for b in w]) + .9
        return m & pv["ok"](x, y) if "ok" in pv else m
    for p, a in cells(ok, x0, x1, y0, y1, pv.get("size", (.98, .74)), 11):
        if r.random() < pv.get("drop", 0): continue          # loose slabs: some are missing
        n = len(a); a = p + (a - p) * (1 - .016 / max(.10, np.linalg.norm(a - p, axis=1).mean())); a = p + (a - p) * (r.uniform(.94, 1.0, (n, 1)) if "loose" not in pv else r.uniform(*pv["loose"]) * r.uniform(.90, 1.0, (n, 1))); z = height(a[:, 0], a[:, 1]) + r.uniform(.015, .055) + .02 * ((a - p) @ r.uniform(-1, 1, 2)); zc = z.mean() + .012; b = p + (a - p) * .83; f = r.uniform(lo, hi); tone = np.array([1.02, 1.0, .95]) * f if r.random() < .75 else np.array([1.06, .99, .88]) * f; uo = r.uniform(0, 1, 2); uv = lambda v: uo + v / 3.0; zt = z + .022
        for i in range(n):
            k = (i + 1) % n; A, B = a[i], a[k]; At, Bt = b[i], b[k]
            for t, c in ((((*p, zc + .02), (*At, zt[i]), (*Bt, zt[k])), 1.0), (((*At, zt[i]), (*A, z[i] - .004), (*B, z[k] - .004)), .82), (((*At, zt[i]), (*B, z[k] - .004), (*Bt, zt[k])), .60)): P.append(t); U.append([uv(np.array(v[:2])) for v in t]); C.append([tone * c] * 3)
    P = np.array(P); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); bad = n[:, 2] < 0; P[bad] = P[bad][:, ::-1]; U = np.array(U); U[bad] = U[bad][:, ::-1]; glb("flags", P, U, np.array(C))
def tri(X, Y, Z): V = np.stack([X, Y, Z], -1); a = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:]], 2).reshape(-1, 3, 3); b = np.stack([V[:-1, :-1], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 3, 3); return np.concatenate([a, b])
def mesh():
    """near.glb (painted) and far_*.glb (tiled pictures); under the rock they lie lower"""
    fd = field(); X, Y = np.meshgrid(np.arange(WIN[0], WIN[2] + .1, .5), np.arange(WIN[1], WIN[3] + .1, .5)); Z = sunk(X, Y, near(), fd); Z = Z - S["lower"](X, Y) if "lower" in S else Z; P = tri(X, Y, Z); gy, gx = np.gradient(Z, .5); N = np.stack([-gx, -gy, np.ones_like(Z)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); nn = tri(N[..., 0], N[..., 1], N[..., 2]); ok = P[..., 2].max(1) > (SEA - 9 if S.get("SEA") else -1e9); P, nn = P[ok], nn[ok]; U = np.stack([(P[..., 0] - WIN[0]) / (WIN[2] - WIN[0]), 1 - (P[..., 1] - WIN[1]) / (WIN[3] - WIN[1])], -1); glb("near", P, U, None, nn)
    f = S["FAR"]; st = S.get("far_step", 2.5); X, Y = np.meshgrid(np.arange(f[0], f[1] + 1, st), np.arange(f[2], f[3] + 1, st)); Z = sunk(X, Y, form.land(X, Y), fd); P = tri(X, Y, Z); c = P.mean(1); out = ~((c[:, 0] > WIN[0]) & (c[:, 0] < WIN[2]) & (c[:, 1] > WIN[1]) & (c[:, 1] < WIN[3])) & (P[..., 2].max(1) > (SEA - 12 if S.get("SEA") else -1e9)); P, c = P[out], c[out]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); t = 1 + .16 * fb(P[..., 0], P[..., 1], 30, 1) + .08 * vn(P[..., 0], P[..., 1], 8, 2); m = vn(c[:, 0], c[:, 1], 26, 3) * .6 + vn(c[:, 0], c[:, 1], 8, 4) * .4; kind = np.where(n[:, 2] < .74 + .06 * m, 0, 1)
    if S.get("scree"): kind = np.where((kind == 1) & (S["scree"][0](c[:, 0], c[:, 1]) + .4 * m > .5), 3, kind)
    if S.get("SEA"): kind = np.where((c[:, 2] < .6 + SEA) & (c[:, 1] < S.get("shore_y", 1e9)), 4, kind)
    if cut.SNOW: fz = cut.SNOW["from_z"]; kind = np.where((n[:, 2] > .7) & (c[:, 2] > fz + 40) & (m + (c[:, 2] - fz - 100) / 170 > .28), 2, kind)
    split("far", P, t, kind, n)
TILE = {0: ("rock", 24.0), 1: ("turf", 8.0), 2: ("snow", 9.0), 3: ("scree", 6.0), 4: ("sand", 7.0)}          # kind -> picture, metres of one tile
def split(name, P, T_, K, n):
    """triangles by their kind into files with a tiled picture each"""
    for m, _ in TILE.values(): f = G + "%s_%s.glb" % (name, m); os.path.exists(f) and os.remove(f)          # a kind that is not cut any more must not stay from an older cut
    for k, (m, size) in TILE.items():
        size = size * (2.6 if name == "far" and k in (0, 3) else 1); q = K == k
        if not q.any(): continue
        p, a = P[q], np.abs(n[q]); ax = a.argmax(1); u = np.where((ax == 0)[:, None], p[..., 1] * np.sign(n[q][:, 0:1]), p[..., 0] * np.where(ax == 1, -np.sign(n[q][:, 1]), 1)[:, None]); v = np.where((ax == 2)[:, None], -p[..., 1], -p[..., 2]); col = np.repeat(T_[q][..., None], 3, 2)
        if k == 0:
            col = col * np.array(GAIN["rock"]);
            if S.get("lid"): w3 = ss(.50, .80, n[q][:, 2])[:, None, None]; col = col * (1 - w3 + w3 * np.array(S["lid"]))          # upturned rock faces (tops of pillars) in the ground's tone instead of sunny yellow
            for x_, y_, r_, t_ in S.get("rock_tint", []): w3 = np.exp(-(np.hypot(p[..., 0:1] - x_, p[..., 1:2] - y_) / r_) ** 4); col = col * (1 - w3 + w3 * np.array(t_))          # one place of the rock lighter or darker, by the measured boxes
            d = np.min([seg(p[..., 0], p[..., 1], [b[:3] for b in w])[0] for w in WATERS], 0) if WATERS else np.full(p.shape[:2], 99.0); col = col * (1 - .38 * np.exp(-(d / 6.0) ** 2) * (d < 30))[..., None]; col = col * np.where(p[..., 2:3] < SEA + 1.1 + .5 * vn(p[..., 0:1], p[..., 1:2], 3, 9), np.array([.50, .54, .50]), 1.0) if S.get("SEA") else col
        if k == 1 and name == "far" and S.get("far_tint"): y_a, y_b, rgb = S["far_tint"]; w2 = np.clip((p[..., 1:2] - y_a) / (y_b - y_a), 0, 1); col = col * (1 - w2 + w2 * np.array(rgb))          # the farther grass takes the drawing's blue-green
        if k == 1: col = col * (1 + .16 * vn(p[..., 0:1], p[..., 1:2], 7, 12)) * np.array(GAIN["turf"])
        c = p.mean(1); sz = np.where(LOW(c[:, 0], c[:, 1], c[:, 2]), size / 2, size)[:, None, None] if k == 0 else size; glb("%s_%s" % (name, m), p, np.stack([u, v], -1) / sz, col)
def rock():
    """the skin cut.py made, as GLB: rock_rock, rock_turf, .."""
    Ps, Ss, Ks = [], [], []
    for g in glob.glob(G + "rock/r_*.npz"): z = np.load(g); Ps.append(z["P"].astype(float)); Ss.append(z["S"].astype(float)); Ks.append(z["K"])
    if not Ps: print("no rock cut yet: python cut.py WORK"); return
    P, T_, K = np.concatenate(Ps), np.concatenate(Ss), np.concatenate(Ks); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > 1e-7; split("rock", P[ok], T_[ok], K[ok], n[ok] / L[ok][:, None])
def boulder(r, big):          # a ball cut by planes: flat faces, sharp worn edges, no two alike -> triangles about the origin, size 1
    t = (1 + 5 ** .5) / 2; V = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float); V /= np.linalg.norm(V[0]); F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; T = np.array([[V[i] for i in f] for f in F])
    for _ in range(2 if big else 1):
        a, b, c = T[:, 0], T[:, 1], T[:, 2]; ab, bc, ca = [(p + q) / np.linalg.norm(p + q, axis=1, keepdims=True) for p, q in ((a, b), (b, c), (c, a))]; T = np.concatenate([np.stack(q, 1) for q in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    n = r.normal(size=(9 if big else 7, 3)); n /= np.linalg.norm(n, axis=1, keepdims=True); d = r.uniform(.45, .86, len(n)); P = T.reshape(-1, 3)
    for ni, di in zip(n, d): k = P @ ni - di; P = P - np.maximum(k, 0)[:, None] * ni
    q, _ = np.linalg.qr(r.normal(size=(3, 3))); return (P @ q * np.array([1.0, r.uniform(.65, 1), r.uniform(.5, .85)])).reshape(-1, 3, 3)
def stones():
    """fallen and scattered stones: more under rock, in fans, along banks"""
    st = S["stones"]; r = np.random.default_rng(17); fd = field(); L_ = []; off = st.get("keep_off", lambda x, y: False); add = lambda x, y, s, sink=.35, w=False: L_.append((x, y, s, sink, w)) if len(L_) < st.get("most", 1900) and not off(x, y) else None
    b = st["box"]; n = st.get("n", 5000); x, y = r.uniform(b[0], b[1], n), r.uniform(b[2], b[3], n); R = fd.at(fd.R, x, y); near_ = sum(fd.at(fd.R, x + a, y + c) for a, c in ((0, 7), (5, 0), (-5, 0), (0, -7))) / 1.33; fan = np.zeros(n)
    for a, c, rx, ry, k in st.get("fans", []): fan += k * np.exp(-(((x - a) / rx) ** 2 + ((y - c) / ry) ** 2))
    p = np.clip(near_, 0, 1.4) * .16 + fan * .75 + (S["scree"][0](x, y) * .25 if S.get("scree") else 0)
    for i in np.flatnonzero((r.random(n) < p * .62) & (R < .5)): add(x[i], y[i], (.22 if fan[i] < .3 else .30) * (1 - r.random()) ** -.62)
    for wi, a, c in st.get("banks", []):          # water wi from point a to point c of its line: banks, and stones in it
        w = np.array(WATERS[wi]); L0 = np.r_[0, np.cumsum(np.hypot(*np.diff(w[:, :2], axis=0).T))]
        for d in np.arange(L0[a], L0[c], .55):
            x_, y_, hw = (np.interp(d, L0, w[:, k]) for k in (0, 1, 3)); x2, y2 = (np.interp(d + .5, L0, w[:, k]) for k in (0, 1)); t = np.array([x2 - x_, y2 - y_]) / (math.hypot(x2 - x_, y2 - y_) + 1e-9)
            for e in (-1, 1): o = e * (hw + r.uniform(-.9, 1.7)); r.random() < .85 and add(x_ - t[1] * o, y_ + t[0] * o, r.uniform(.25, .95) * (1.5 if r.random() < .12 else 1), .3)
            o = r.uniform(-.7, .7) * hw; r.random() < .16 and add(x_ - t[1] * o, y_ + t[0] * o, r.uniform(.35, .8), .1, True)
    for x_, y_, hw in st.get("lips", []):          # boulders break the lip of a step in the water
        for _ in range(6): add(x_ + r.uniform(-.95, .95) * hw, y_ + r.uniform(-1.2, 1.4), r.uniform(.35, .95), -.05, True)
    if st.get("shore"):
        q = np.array([v[:2] for v in st["shore"]["outline"]], float); bx = st["shore"]["box"]
        for i in range(st["shore"].get("n", 1500)): x_, y_ = r.uniform(bx[0], bx[1]), r.uniform(bx[2], bx[3]); -5.5 < float(edge(np.array(x_), np.array(y_), q)) < 1.2 and add(x_, y_, min(2.6, .32 * (1 - r.random()) ** -.7), .3)
    if st.get("meadow"):
        bx, n, clear = st["meadow"]
        for i in range(n): x_, y_ = r.uniform(bx[0], bx[1]), r.uniform(bx[2], bx[3]); fd.at(fd.R, np.array(x_), np.array(y_)) < .4 and all(float(seg(np.array(x_), np.array(y_), [(v[0], v[1], 0) for v in l])[0]) > 2.6 for l in clear) and add(x_, y_, .16 * (1 - r.random()) ** -.6)
    P, C, out = [], [], []; os.path.exists(G + "stones.glb") and os.remove(G + "stones.glb")
    for x_, y_, s, sink, w in L_:
        s = min(s, st.get("big", 2.8)); z = float(height(x_, y_)) + (.75 if w else 0)
        if S.get("SEA") and z < SEA - 2.2: continue
        T = boulder(r, s > .7) * s + np.array([x_, y_, (max(z, SEA - 1.2) if S.get("SEA") else z) + s * (.55 - sink)]); n_ = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L2 = np.linalg.norm(n_, axis=1); T, n_, L2 = T[L2 > 1e-9], n_[L2 > 1e-9], L2[L2 > 1e-9]; bad = (n_ * (T.mean(1) - T.mean((0, 1)))).sum(1) < 0; T[bad] = T[bad][:, ::-1]; c = np.ones(T.shape) * r.uniform(.78, 1.18); c *= np.array([.52, .55, .50]) if w else np.where((T[..., 2:3] < .5 + SEA) & (y_ < S.get("shore_y", 1e9)), np.array([.52, .55, .50]), np.array([1.0, 1.0, .97])) if S.get("SEA") else 1; P.append(T); C.append(c); out.append([round(float(v), 2) for v in (x_, y_, z, s)])
    if not P: json.dump([], open(G + "stones.json", "w")); print("no stones: of %d throws in box %s none fell under rock, in a fan or on a bank.  For stones in open grass: \"meadow\": ((x0, x1, y0, y1), how many, [lines kept clear])" % (n, tuple(b))); return
    P, C = np.concatenate(P), np.concatenate(C); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; a = np.abs(n).argmax(1); u = np.where((a == 0)[:, None], P[..., 1], P[..., 0]); v = np.where((a == 2)[:, None], P[..., 1], P[..., 2]); glb("stones", P, np.stack([u, -v], -1) / 9.0, C * np.array(GAIN["stone"])); json.dump(out, open(G + "stones.json", "w")); print(len(out), "stones")
def water():
    """water.glb: the sea (node "sea", down to its shore) and the brooks as ribbons (node "brook"); the vertex colour goes from deep to foam"""
    M, own = [], []; f = S["FAR"]; up = lambda P: np.repeat(np.repeat(np.array([[[0, 0, 1.0]]]), len(P), 0), 3, 1)
    if SEA is not None:
        X, Y = np.meshgrid(np.arange(f[0], f[1] + 4, 4.0), np.arange(f[2], f[3] + 4, 4.0)); D = SEA - form.land(X, Y); P = tri(X, Y, np.full(X.shape, SEA)); d = tri(D, D, D)[..., 0]; k = (d > -1.5).any(1); P, d = P[k], d[k]
        if len(P): M.append(("sea", P, P[..., :2] / 8, np.clip(1 - np.abs(d - .3) / .8, 0, 1))); own.append(light.waters(getattr(form, "WATER", None)))
    for i, w in enumerate(WATERS):
        b = np.array([(*q[:4], q[4] if len(q) > 4 else .3) for q in w], float); e = b[:, :2]; t = np.gradient(e, axis=0)
        for _ in range(3): t[1:-1] = (t[:-2] + t[1:-1] * 2 + t[2:]) / 4
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = np.stack([-t[:, 1], t[:, 0]], 1) * b[:, 3:4]; A, B = np.c_[e + n, b[:, 2]], np.c_[e - n, b[:, 2]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b[:, :3], axis=0), axis=1))]; P, U, C = [], [], []
        for j in range(len(b) - 1):
            for q, uv, c in (((A[j], B[j], B[j + 1]), ((0, L[j]), (1, L[j]), (1, L[j + 1])), (j, j, j + 1)), ((A[j], B[j + 1], A[j + 1]), ((0, L[j]), (1, L[j + 1]), (0, L[j + 1])), (j, j + 1, j + 1))): P.append(q); U.append(uv); C.append([b[v, 4] for v in c])
        P, U, C = np.array(P), np.array(U, float), np.array(C); bad = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] < 0; P[bad], U[bad], C[bad] = P[bad][:, ::-1], U[bad][:, ::-1], C[bad][:, ::-1]; M.append(("brook", P, U, C)); own.append(light.waters(getattr(form, "WATER", None), i))
    if not M: os.path.exists(G + "water.glb") and os.remove(G + "water.glb"); return
    sw = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1); W_ = [light.water_lin(o) for o in own]; glbio.write(G + "water.glb", [(n + "_%d" % i, [(sw(P), sw(up(P)), U, C[..., None] * (W_[i][1] - W_[i][0]) + W_[i][0], i)]) for i, (n, P, U, C) in enumerate(M)], [(n, i, None) for i, (n, *_) in enumerate(M)], [dict(name="water", image=None, double=True, extras=o) for o in own])
def grass():
    """grass.glb: high grass in tufts of leaning blades, dense and bare by turns; both sides, lit like the ground it stands on"""
    c = S["cover"]; os.path.exists(G + "grass.glb") and os.remove(G + "grass.glb")
    if not c: return
    r = np.random.default_rng(5); h0, den = float(c["height"]), float(c.get("density", 1.0)); x0, x1, y0, y1 = cut.box("GROUND grass box", c["box"]) if c.get("box") else (WIN[0], WIN[2], WIN[1], WIN[3]); most = 60000
    if (x1 - x0) * (y1 - y0) * den > 2.2 * most: den = 2.2 * most / ((x1 - x0) * (y1 - y0)); print("grass: thinned to %.2f tufts a m2, more than %d tufts make every picture slow" % (den, most))
    st = den ** -.5; x, y = [v.ravel() for v in np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st))]; x, y = x + r.uniform(-.5, .5, len(x)) * st, y + r.uniform(-.5, .5, len(x)) * st; p = np.clip(.42 + .85 * vn(x + 5 * vn(x, y, 17, 60), y * 2.1, 15, 61) + .5 * vn(x, y * 1.6, 4.5, 62), 0, 1); k = r.random(len(x)) < .10 + 1.1 * p; pv = S.get("pave") or {}
    for q in list(getattr(form, "NOGRASS", [])) + S["holes"] + list(S.get("yards", [])) + list(S.get("fields", [])) + list(pv.get("polys", [])): k &= ~inside(x, y, q) if len(q) > 2 else True
    for l, w in [(l, w / 2) for l, w in list(S.get("ways", [])) + list(S.get("lanes", []))] + list(pv.get("lines", [])): k &= seg(x, y, [(q[0], q[1], 0) for q in l])[0] > w + .25
    for w in WATERS: d, _, t = seg(x, y, [(b[0], b[1], 0) for b in w]); k &= d > np.interp(t, range(len(w)), [b[3] for b in w]) + .3
    x, y, p = x[k], y[k], p[k]; z = height(x, y); steep = np.hypot(height(x + .5, y) - height(x - .5, y), height(x, y + .5) - height(x, y - .5)); k = (steep < .9) & (z > (SEA + .4 if SEA is not None else -1e9)); x, y, z, p = x[k], y[k], z[k], p[k]
    if not len(x): print("grass: no place for it (NOGRASS, houses and streets take all of its box)"); return
    n, b = len(x), 5; X, Y, Z = [np.repeat(v[:, None], b, 1) for v in (x, y, z)]; u = lambda lo, hi: r.uniform(lo, hi, (n, b)); h = h0 * (.55 + .8 * p[:, None]) * u(.65, 1.2); a = np.radians(c.get("wind", 10)) + .8 * vn(x, y, 30, 63)[:, None] + u(-.5, .5); lean = h * u(.25, .75); X = X + u(-1, 1) * (.12 + .22 * h0); Y = Y + u(-1, 1) * (.12 + .22 * h0); t = u(-.9, .9); w = (.016 + .035 * h0) * u(.8, 1.4); foot = Z - .04
    T = np.stack([np.stack([X - np.cos(t) * w, Y - np.sin(t) * w, foot], -1), np.stack([X + np.cos(t) * w, Y + np.sin(t) * w, foot], -1), np.stack([X + np.cos(a) * lean, Y + np.sin(a) * lean, Z + h], -1)], 2).reshape(-1, 3, 3)
    H_ = np.array(sorted(c["hexes"], key=lambda v: hexa(v).sum())); i = np.clip((len(H_) * np.clip(.5 + .75 * vn(x, y, 9, 64)[:, None] + u(-.38, .38), 0, .999)).astype(int), 0, len(H_) - 1).ravel(); col = np.array([(light.paint(hexa(v), 1) / 255) ** 2.2 for v in H_])[i]; C = np.stack([col * .74, col * .74, np.minimum(col * 1.06, 1)], 1); N = np.broadcast_to(np.array([0, 0, 1.0]), (2 * len(T), 3, 3))
    glb("grass", np.concatenate([T, T[:, ::-1]]), np.zeros((2 * len(T), 3, 2)), np.concatenate([C, C[:, ::-1]]), N); print("grass: %d tufts" % n)
def backdrop():
    """backdrop.glb: the ranges of BACKDROP, their light and snow painted in; apron.glb: the plain between the land of FAR and their feet"""
    B = getattr(form, "BACKDROP", None); import backdrop as BD; [os.path.exists(f) and os.remove(f) for f in [G + "backdrop.glb", G + "backdrop.json", G + "apron.glb"] + glob.glob(G + "backdrop_*.jpg")]
    if not B: return
    R = BD.ranges(B, cut.WORK, G); sw = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).astype(np.float32); glbio.write(G + "backdrop.glb", [(n, [(sw(P), sw(N), U.astype(np.float32), np.ones(P.shape, np.float32), i)]) for i, (n, P, N, U, _) in enumerate(R)], [(n, i, None) for i, (n, *_) in enumerate(R)], [dict(name=n, image=f, unlit=True) for n, _, _, _, f in R])
    f = S["FAR"]; st = 10.0; c = np.array([(f[0] + f[1]) / 2, (f[2] + f[3]) / 2]); X, Y = [np.linspace(f[i], f[i + 1], int((f[i + 1] - f[i]) / st) + 2) for i in (0, 2)]; e = np.concatenate([np.stack(np.broadcast_arrays(*q), -1)[:-1] for q in ((X, f[2]), (f[1], Y), (X[::-1], f[3]), (f[0], Y[::-1]))]); e = np.concatenate([e, e[:1]]); far = 1.12 * max(q["dist"] for q in B); d = e - c; o = c + d / np.linalg.norm(d, axis=1, keepdims=True) * max(far, 1.5 * np.linalg.norm(d, axis=1).max()); foot = float(np.mean([q.get("foot", 0) for q in B]))
    t = np.array([0, .02, .05, .09, .15, .24, .38, .6, 1.0]); P = e + (o - e) * t[:, None, None]; Z = np.asarray(form.land(P[..., 0], P[..., 1]), float); w = ss(.0, .24, t)[:, None]; W_ = Z * (1 - w) + (foot + 2.5 * vn(P[..., 0], P[..., 1], 160, 77) * (t[:, None] < .9)) * w; W_[0] -= .05; Z = np.where(Z < SEA + .3, np.minimum(Z, SEA - 1.0), W_) if SEA is not None else W_
    T = tri(P[..., 0], P[..., 1], Z); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T[n[:, 2] < 0] = T[n[:, 2] < 0][:, ::-1]; T = T[T[..., 2].max(1) > (SEA - .5 if SEA is not None else -1e9)]
    if len(T): v = 1 + .12 * vn(T[..., 0], T[..., 1], 210, 78) + .07 * vn(T[..., 0], T[..., 1], 60, 79); glb("apron", T, T[..., :2] / 8.0, v[..., None] * (light.paint(hexa(S.get("turf") or m_turf()), 1) / 255) ** 2.2, np.broadcast_to(np.array([0, 0, 1.0]), T.shape))
ALL = ["paint", "mesh", "flags", "rock", "stones", "water", "grass", "backdrop"]
if __name__ == "__main__":
    import traceback, time
    if len(sys.argv) < 2: sys.exit(print(__doc__) or 2)
    want = sys.argv[2:] or ALL; bad = [a for a in want if a not in ALL]; bad and contract.wrong("not known: %s   (one of %s)" % (" ".join(bad), " ".join(ALL))); contract.tried(setup, sys.argv[1]); lost = []
    [contract.gone(*glob.glob(G + n)) for a, n in (("paint", "near.jpg"), ("mesh", "near.glb"), ("mesh", "far_*.glb"), ("flags", "flags.glb"), ("rock", "rock_*.glb"), ("stones", "stones.glb"), ("water", "water.glb")) if a in want]
    for a in want:
        try: globals()[a]()
        except Exception as e: q = traceback.extract_tb(e.__traceback__); q = [v for v in q if os.path.basename(v.filename) == "form.py"] or q; lost.append(a); print("%s FAILED: %s: %s   (%s line %d); the other parts go on" % (a, type(e).__name__, e, os.path.basename(q[-1].filename), q[-1].lineno), flush=True)
    if lost: print("NOT MADE: " + ", ".join(lost)); sys.exit(1)
