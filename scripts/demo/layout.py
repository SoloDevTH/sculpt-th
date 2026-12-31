"""python layout.py [DRAWN]      writes layout.json of the demo town.
Without a word: OUR town, the houses from place.plan.json (what  place.py fit  read off the drawing).   With DRAWN (selftest does it): the town the "drawing" shows, its sizes a little different, in the folder DRAWN, and the readings a person would make in it: place.json, gate.json, parts.json."""
import sys, os, json, math, random
HOUSES = {"a1": ("h1", -19.8, 8.6, 2), "a2": ("h2", -12.4, 8.4, -2), "a3": ("h3", -5.7, 8.9, 3), "a4": ("h3", 5.8, 8.7, -3), "a5": ("h1", 12.0, 8.5, 1), "a6": ("h2", 19.4, 8.6, -1), "b1": ("h2", -8.0, 22.0, 3), "b2": ("h1", 8.6, 22.2, -3)}          # kind, middle of the front, turn
SIZE = {"h1": (5.8, 6.8), "h2": (6.6, 7.2), "h3": (4.8, 5.6)}; LOW, HIGH = 2.0, 3.8; here = os.path.dirname(os.path.abspath(__file__)); lev = lambda y: HIGH if y > 17 else LOW
def put(k, x, y, t=0, z=None, s=1): return {"piece": k, "x": round(x, 3), "y": round(y, 3), "z": z, "turn": t, "size": s}
def home(n, k, x, y, t, sx=1.0, sy=1.0, sz=1.0): a = math.radians(t); d = SIZE[k][1] * sy / 2; return {**put(k, x - math.sin(a) * d, y + math.cos(a) * d, t, lev(y), [round(sx, 3), sy, sz]), "name": n}
def common():
    """walls, quay, terrace, goods, plants"""
    L = [put("tower_corner", -28, 1.25, 0, LOW), put("tower_corner", 28, 1.25, 90, LOW), put("gate", 0, 1.25, 0, LOW)]; f = 16 / 16.5
    for s in (-1, 1): L += [put("wall6" if i else "wall6b", s * (25.2 - 3 * f - 6 * f * i), 0, 0, LOW, [f, 1, 1]) for i in (0, 1)] + [put("wall_stairhead", s * (9.2 + 2.25 * f), 0, 0, LOW, [f, 1, 1])] + [put("wall6b" if i == 2 else "wall6", s * 29.25, 4.05 + 3 + 6 * i, 90 * s, LOW) for i in range(5)]
    L += [put("wallstair", -(9.2 + 2.25 * f) - 3.6, 1.2, 0, LOW)] + [put("quay6", -9 + 6 * i, -8, 0, LOW) for i in range(4)] + [put("stairs", 0, 12.6, 0, LOW)] + [put("terrace3", s * (3.75 + 3 * i), 16.95, 0, LOW) for s in (-1, 1) for i in range(8)]
    L += [put("rowboat", 5, -10.6, 8, -.3), put("stall", -6.0, -4.4, 0, LOW), put("stall_b", 7.4, -4.2, 0, LOW), put("barrels", -10, -3.0, 20, LOW), put("barrels", 10.4, -6, 80, LOW), put("lamp_post", 3.2, 7.6, 0, LOW), put("lamp_post", -3.4, 20.4, 0, HIGH), put("garden_bed", -20.6, 23.2, 0, HIGH), put("garden_bed", 19.5, 23.5, 90, HIGH), put("shed", 16.2, 27.5, 0, HIGH), put("sign_post", 3.6, -2.8, 0, LOW)]
    R = random.Random(3); trees = [(-22, 27.5), (-15.6, 27), (22.6, 28.3), (0, 29), (-46, 28), (-39, 27), (-36, 4), (-66, 26), (-72, 6), (40, 12), (47, 19), (56, 27), (38, 27), (66, 14), (60, 4)]; L += [put(("tree_a", "tree_b", "tree_c", "tree_tall")[R.randrange(4)], x, y, R.randrange(360), None, round(R.uniform(.85, 1.15), 2)) for x, y in trees]
    L += [put("bush", x, y, R.randrange(360), None, round(R.uniform(.9, 1.5), 2)) for x, y in [(-24, 21.5), (-14.6, 30), (3.6, 28), (13.8, 30.5), (24, 21), (-33, 13), (34, 16), (43, 27), (-52, 28.5), (36, 5), (-37, 26), (-24, 15.8), (24.4, 15.7)]]
    for a, b in zip([(-65, 5), (-40, 4), (-41, 23), (-63, 25)], [(-40, 4), (-41, 23), (-63, 25), (-65, 5)]): n = round(math.dist(a, b) / 3); L += [put("fence", a[0] + (b[0] - a[0]) * (i + .5) / n, a[1] + (b[1] - a[1]) * (i + .5) / n, round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 1), None, [math.dist(a, b) / n / 3.0, 1, 1]) for i in range(n) if not (a == (-65, 5) and i == n // 2)]
    return L
def camera(eye, to, fov, W, H):
    """plan metres -> pixels"""
    f = [b - a for a, b in zip(eye, to)]; l = math.hypot(*f); f = [v / l for v in f]; r = [f[1], -f[0], 0]; l = math.hypot(*r); r = [v / l for v in r]; up = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]; F = H / 2 / math.tan(math.radians(fov / 2)); dot = lambda a, b: sum(p * q for p, q in zip(a, b))
    def px(x, y, z): q = [x - eye[0], y - eye[1], z - eye[2]]; w = dot(q, f); return [round((W / 2 + F * dot(q, r) / w) * 2) / 2, round((H / 2 - F * dot(q, up) / w) * 2) / 2]          # read to half a pixel
    return px
def boxes(px, D, W, H):
    """a box round every thing, as one reads it off a picture; D = {house: (kind, x, y, turn, three sizes)}"""
    round_ = lambda P: (lambda q: [max(0, round(min(v[0] for v in q))), max(0, round(min(v[1] for v in q))), min(W, round(max(v[0] for v in q))), min(H, round(max(v[1] for v in q)))])([px(*p) for p in P]); B = {}
    for n, (k, x, y, t, sx, sy, sz) in D.items(): a = math.radians(t); w, d = SIZE[k][0] * sx / 2, SIZE[k][1] * sy; c, s = math.cos(a), math.sin(a); z = lev(y); B[n] = round_([(x + c * u - s * v, y + s * u + c * v, Z) for u in (-w, w) for v in (0, d) for Z in (z, z + (9 if k != "h3" else 6) * sz)])
    for n, x0, x1, y0, y1, h in (("gate", -9.2, 9.2, -1.6, 4, 9), ("corner left", -30.8, -25.2, -1.6, 4, 9), ("corner right", 25.2, 30.8, -1.6, 4, 9), ("quay", -12, 12, -8, -2, 0), ("boat", 3, 7, -11.4, -9.8, -1.2), ("wall end right", 28, 30.5, 28, 34, 7), ("field", -65, -40, 4, 25, 1)): B[n] = round_([(X, Y, LOW + Z) for X in (x0, x1) for Y in (y0, y1) for Z in (0, h)])
    return B
def ours(work):
    P = json.load(open(os.path.join(work, "place.plan.json"))); Q = P["feet"]; D = {n: (k, (Q[n]["a"][0] + Q[n]["b"][0]) / 2, (Q[n]["a"][1] + Q[n]["b"][1]) / 2, Q[n]["turn"], Q[n]["w"] / SIZE[k][0], 1.0, 1.0) for n, (k, *_) in HOUSES.items()}
    json.dump({"pieces": [home(n, *v) for n, v in D.items()] + common()}, open(os.path.join(work, "layout.json"), "w"), indent=0); c = P["camera"]; up = lambda p: [p[0], p[1], p[2] + LOW]; B = boxes(camera(up(c["eye"]), up(c["target"]), c["fov_upright"], *P["size"]), D, *P["size"])
    for f in ("gate.json", "parts.json"):          # the boxes of OUR picture (a person reads them off out/view_town.png)
        G = json.load(open(os.path.join(work, f)))
        if "things" in G and f == "gate.json": G["things"] = {n: [v[0], B[n]] for n, v in G["things"].items()}
        else: [t.update(ours=B[t["id"].replace("house ", "")], state="same") for t in G["things"] if not t["id"].startswith("backdrop")]
        json.dump(G, open(os.path.join(work, f), "w"), indent=0)
def drawn(folder):
    os.makedirs(folder, exist_ok=True); R = random.Random(8); u = lambda d: R.uniform(1 - d, 1 + d); D = {n: (k, x + R.uniform(-.25, .25), y + R.uniform(-.25, .25), t + R.randrange(-1, 2), u(.05), u(.05), u(.05)) for n, (k, x, y, t) in HOUSES.items()}
    json.dump({"pieces": [home(n, *v) for n, v in D.items()] + common()}, open(os.path.join(folder, "layout.json"), "w")); W, H = 968, 680; eye, to, fov = (-46.0, -92.0, 74.0), (-3.5, 9.0, 5.0), 26.0; json.dump({"town": {"eye": eye, "target": to, "fov": fov, "size": [W, H]}}, open(os.path.join(folder, "views.json"), "w"))
    px = camera(eye, to, fov, W, H)
    feet, known, square, box = {}, [], [], boxes(px, D, W, H)
    for n, (k, x, y, t, sx, sy, sz) in D.items():
        a = math.radians(t); w, d = SIZE[k][0] * sx / 2, SIZE[k][1] * sy; c, s = math.cos(a), math.sin(a); z = lev(y); A, B, E = (x - c * w, y - s * w), (x + c * w, y + s * w), (x - c * w - s * d, y - s * w + c * d); feet[n] = px(*A, z) + px(*B, z) + [round(z - LOW, 1)]; known.append(px(*A, z) + px(*B, z) + [round(2 * w, 1), round(z - LOW, 1)]); square.append(px(*E, z) + px(*A, z) + px(*B, z) + [round(z - LOW, 1)])
    up_ = [px(x, y, z)[:1] + [px(x, y, z)[1], px(x, y, z + h)[1], h, round(z - LOW, 1)] for x, y, z, h in ((-25.2, -1.6, LOW, 8.6), (25.2, -1.6, LOW, 8.6), (-2, -.6, LOW, 4.1), (9.2, -1.6, LOW, 8.6))]; work = here; P = "drawing.png"
    json.dump({"picture": P, "known": known + [px(-25.2, -1.2, LOW) + px(-9.2, -1.2, LOW) + [16.0, 0], px(9.2, -1.2, LOW) + px(25.2, -1.2, LOW) + [16.0, 0], px(29.2, 5, LOW) + px(29.2, 29, LOW) + [24.0, 0]], "up": up_, "square": square, "origin": px(0, 0, LOW), "axis": px(-25, 0, LOW) + px(25, 0, LOW), "feet": feet, "bodies": {"*": [7, 5.9, 8.9]}, "lines_m": {"front wall": [[-28, 0], [28, 0]], "left wall": [[-29.25, 34], [-29.25, 0]], "right wall": [[29.25, 0], [29.25, 34]]}, "walls": {"front wall": [6, 1.2], "left wall": [6, 1.2], "right wall": [6, 1.2]}, "zero": LOW, "sea": 0.0}, open(os.path.join(work, "place.json"), "w"), indent=0)
    m = lambda x, y, z, s=5: (lambda p: [int(p[0] - s), int(p[1] - s), int(p[0] + s), int(p[1] + s)])(px(x, y, z)); C = {"sea": [586, 586, 610, 610], "meadow": [916, 311, 932, 327], "field": [12, 424, 28, 440], "town wall": m(-20, -1.2, 4.4, 4), "gate": m(-6.4, -1.6, 6, 4), "tower": m(27, -1.6, 7, 4), "quay": m(0, -5.5, LOW, 5), "roof a1": m(-20, 9.6, 9.0, 3), "roof a5": m(11.2, 9.6, 9.0, 3), "roof b1": m(-8, 23.2, 11.6, 3), "wall a2": m(-12.6, 8.2, 5.0, 3), "wall a6": m(19.2, 8.4, 5.0, 3), "street": m(-14, 5, LOW, 3), "cliff": m(-6, 38, 14, 7), "cliff right": m(34, 38, 16, 7), "plateau": [212, 13, 226, 27]}
    json.dump({"drawing": P, "ours": os.path.join("out", "view_town.png"), "things": {n: [b, b] for n, b in box.items()}, "count": {"houses seen": [8, 8]}, "colour": {n: [b, b] for n, b in C.items()}, "shade": ["wall a2", "wall a6", "street"]}, open(os.path.join(work, "gate.json"), "w"), indent=0); parts(work, W, H, box)
def parts(work, W, H, box):
    """parts.json: what detail.py checks, every thing of the drawing in words (here the readings are reckoned, a person writes them down while looking)"""
    say = {"h1": "house of two storeys, stone below and half timber above, red tiled roof along the street b0604a, 1 dormer, 1 chimney, 3 windows and 1 door in front", "h2": "broad stone house of two storeys, red tiled roof 9c5240 with 2 dormers and 2 chimneys at its ends, 4 windows, 1 door on the right", "h3": "low cottage of one storey, half timber, thatched roof half of its height, 1 door left and 1 window right, stone chimney"}
    b = box; T = [{"id": "house " + n, "view": "town", "box": b[n], "is": say[HOUSES[n][0]], "state": "to build"} for n in HOUSES]
    T += [{"id": "gate", "view": "town", "box": b["gate"], "is": "two square towers with 3 by 2 merlons, between them a round arch 4 m wide with 2 wooden leaves, 2 torches, stone b9a788", "state": "to build"}, {"id": "quay", "view": "town", "box": b["quay"], "is": "stone quay of 4 slabs a3967f, 2 m over the water, 4 bollards, stalls and barrels on it", "state": "to build"},
          {"id": "backdrop land and sea", "view": "town", "box": [0, 0, W, H], "is": "green meadow 98a656, dark sea in the lower third, grey cliff 979081 of upright masses across the upper part", "ours": [0, 0, W, H], "state": "same"}]
    json.dump({"views": {"town": {"drawing": "drawing.png", "size": [W, H], "ours": "out/view_town.png"}}, "things": T}, open(os.path.join(work, "parts.json"), "w"), indent=0)
drawn(sys.argv[1]) if len(sys.argv) > 1 else ours(here)
