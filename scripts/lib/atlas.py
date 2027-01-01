"""The set's one picture of materials, 5 x 5 cells, painted by numbers (15 s):   python lib/atlas.py town      (in the folder with set.json) -> OUT/<prefix>_atlas.png
castle (grey field stone, slate, oak) | trade (white lime wash, red pans) | clay (ochre clay, brick) | east (grey brick, red wood, grey tiles) | alpine (white stone, turf, spruce) | town (plaster to be tinted, red / ochre / blue pans, grey stone: the most useful one)
Colours of the cells are the DRAWING's colours; light.py turns them into the paint that shows so.  Own materials: from atlas import *; c, _ = a6(); c[7] = pans(["b04a34", ..], 4, 8, 607); paint_set(c)"""
import sys; from paint import *
G = lambda c, g: c if g == 1 else np.dstack([c[:, :, :3] * np.array(g if isinstance(g, tuple) else (g, g, g)), *( [c[:, :, 3]] if c.shape[2] == 4 else [])])
EARTH = {6: ("cbb288", "b89e74", "dac49c"), 1: ("a08a6a", "8b7657", "b7a382"), 2: ("d2b98a", "bfa574", "e2cda2"), 3: ("cf9f6c", "bb8957", "e0b585"), 4: ("d0ad72", "b8935c", "e2c48e"), 5: ("b5a182", "9d8869", "c8b798")}
def earth(c, seed):      # trodden earth: soft patches, ruts and hoof marks, a few stones
    r = np.random.default_rng(seed); f = fbm(seed + 5, 3); m = st(f, 9)[..., None]; lo, hi = rgb(c[1]), rgb(c[2]); out = rgb(c[0]) * (1 - np.abs(m - 0.5)) + np.where(m > 0.5, hi, lo) * np.abs(m - 0.5); out *= (1 + 0.05 * (st(noise(46, seed + 6), 4) - 0.5) + 0.05 * (st(fbm(seed + 9, 8), 5) - 0.5))[..., None]
    for _ in range(46):
        x, y = r.integers(N, size=2); a, b = r.uniform(3, 9), r.uniform(1.5, 3.5); d = (((xx - x + N / 2) % N - N / 2) / a) ** 2 + (((yy - y + N / 2) % N - N / 2) / b) ** 2; out[d < 1] *= 0.84; out[(d >= 1) & (d < 1.7) & (yy > y)] *= 1.07
    for _ in range(26):
        x, y = r.integers(N, size=2); a = r.uniform(1.6, 3.6); d = (((xx - x + N / 2) % N - N / 2) / a) ** 2 + (((yy - y + N / 2) % N - N / 2) / a / 0.7) ** 2; out[d < 1] = rgb("9a958a") * (0.9 + 0.25 * r.random()); out[(d >= 1) & (d < 2.2) & (yy > y)] *= 0.72
    return out
def common(oak, s):
    return {5: wood(oak, s + 5, 0), 6: wood(oak, s + 6, 8), 12: iron(), 11: glass(), 24: earth(EARTH[s // 100], s + 24)}
def a1():      # castle: grey field stone, slate, oak, cream clay between the timbers
    stone = ["8a887f", "7c7a73", "969386", "6f6e6a", "848074", "8f8a7b", "77766f"]; J = "4b4740"
    c = common(["82664a", "775c43", "8d7053", "6e553e"], 100)
    r = rubble(stone, J, 5, 7, 101, jw=3.4)
    c.update({0: courses(stone, J, [6, 5, 6, 5, 5], 60, 125, 111), 1: r, 2: bricks(["7d5a49", "8a6552", "6e4f42"], "5a5047", 14, 6, 102), 3: plaster("d9c8a4", 103, 3, 0.13), 4: plaster("cfbd98", 104, 7, 0.24, 0.27, r, 1),
        7: plates(["645847", "6f614d", "5b4f40", "776852", "695d4d"], 5, 8, 107), 8: plates(["605747", "6a5f4e", "575042", "726753", "655c4d"], 5, 8, 108, moss=0.18), 9: plates(["4e4f51", "565759", "48494b", "5d5e5f", "4d4e4f", "545558"], 5, 8, 109, joint="1f2023", tone=0.14),
        10: plates(["4e4f51", "565759", "48494b"], 5, 8, 110, joint="1f2023", moss=0.42, mosscol=("565f38", "646d40", "474f2e")), 13: leaves(["3f5a2e", "4f6d36", "648043", "758f4c", "34492a"], 113), 14: swatch(), 15: courses(["8f8c82", "9a968a", "858177"], J, [1, 1], 150, 230, 115, jw=2, chips=0.8), 16: courses(stone, J, [1] * 6, 50, 110, 116),
        17: plates(["605747", "6a5f4e", "575042"], 5, 8, 117, moss=0.4, mosscol=("565f38", "646d40", "474f2e")), 18: courses(["8f8c82", "99958a"], J, [1], 400, 408, 118, jw=1, chips=1), 19: plaster("9b978b", 119, 4, 0.15), 20: leaves(["3b4f2a", "4a6231", "5b7539"], 120, n=150, L=(20, 32), wide=0.62), 21: flat("7f231f", 121, 0.18, 7),
        22: rubble(stone, "3d3a35", 3, 4, 122, jw=1.0, rough=8), 23: straw(["a08a54", "ae975f", "907a49", "b9a26c", "82703f"], 123, n=2000)}); return c, {}
def a2():      # trade: white lime wash over pale stone, red pan tiles, turquoise, brass
    stone = ["d8cba8", "cbbd99", "e2d6b6", "bfb08c", "d2c49f"]; J = "9a8a68"
    c = common(["86684a", "7a5d42", "927253", "6f553d"], 200); lime = courses(["d2c09a", "c4b08a", "dccba6", "b9a47e"], "a08d69", [1] * 9, 48, 92, 201, jw=2)
    pale = courses(["d9cba8", "cfbf9a", "e2d6b6", "d3c5a2"], "b3a381", [1] * 11, 46, 84, 231, jw=1.6, tone=0.08, hi=0.1, lo=0.14)
    c.update({0: courses(stone, J, [1] * 6, 60, 120, 211, jw=2), 1: rubble(stone, J, 5, 7, 212, jw=2.6), 2: lime, 3: plaster("f0e6cd", 203, 3, 0.10), 4: plaster("eee2c6", 204, 4, 0.14, 0.36, pale, 1),
        7: pans(["ab7050", "b57b5a", "a06547", "bf8967", "a97254", "986046"], 4, 8, 207), 8: plates(["7a6048", "86694e"], 5, 8, 208), 9: pans(["b06038", "bd7046", "a25632"], 4, 8, 209), 10: pans(["b06038", "bd7046", "a25632"], 4, 8, 210, moss=0.2),
        13: leaves(["3f6432", "527a3a", "6a9246", "83a653", "35522b"], 213, n=170, L=(18, 30), wide=0.7), 14: swatch({27: "2d8f96", 26: "9a2f2a"}), 15: courses(["e2d7bb", "d8ccad", "e9dfc6"], J, [1, 1], 150, 230, 215, jw=1.6, tone=0.09, chips=0.6), 16: courses(stone, J, [1] * 8, 46, 90, 216, jw=1.8),
        17: plates(["7a6048", "86694e"], 5, 8, 217), 18: courses(["e2d7bb"], J, [1], 400, 408, 218, jw=1), 19: plaster("e8dfca", 219, 4, 0.10), 20: leaves(["4b7038", "5f8842", "7aa050"], 220, n=60, L=(20, 32), wide=0.75, berries="6a3f73"), 21: flat("2a8f95", 221, 0.14, 7),
        22: rubble(["cdbf9c", "c0b18d", "d8cbaa", "b3a37e"], "7d6d4e", 3, 4, 222, jw=1.0, rough=8), 23: straw(["c0a262", "d3b878", "a88b50", "dfc88c"], 223)}); return c, {}
def a3():      # clay: ochre clay, red dust below, basalt, brick
    mud = "c8926a"; br = bricks(["b06a45", "a45f3d", "bd7850", "985638"], "8a5a40", 14, 6, 302)
    c = common(["8f6a48", "81603f", "9c7550", "765538"], 300)
    c.update({0: courses(["c79a70", "bb8d64", "d2a67c"], "8a6040", [1] * 6, 70, 130, 311, jw=2), 1: rubble(["b58760", "a87b56", "c4966e"], "7d563a", 5, 7, 301), 2: br, 3: plaster(mud, 303, 5, 0.16), 4: plaster("bf8c64", 304, 9, 0.22, 0.24, br, 1),
        7: plates(["b0855a", "a27a52"], 5, 8, 307), 8: plates(["8a6a48", "775a3e"], 5, 8, 308), 9: courses(["8c9398", "9aa1a5"], "4c5054", [1], 400, 408, 309, jw=1, chips=1), 10: plaster("a4643f", 310, 6, 0.2), 13: leaves(["5f6a35", "737f40", "8a944d", "4d572d"], 313), 14: swatch({26: "a8472f", 27: "3a7f95", 43: "bd734e", 33: "a8472f", 19: "a9603e", 26: "9c4530"}),
        15: courses(["d0a47b", "c4976d", "daaf86"], "8a6040", [1, 1], 150, 230, 315, jw=1.6), 16: plaster("dcb487", 316, 5, 0.14), 17: plates(["8a6a48"], 5, 8, 317), 18: courses(["d3ad84"], "8a6040", [1], 400, 408, 318, jw=1), 19: plaster("d9b88c", 319, 6, 0.2), 20: leaves(["6a7038", "80874a"], 320, n=60),
        21: flat("b4552f", 321, 0.16, 7), 22: rubble(["57534f", "4b4845", "625d58", "6b6560"], "2f2c2a", 3, 4, 322, jw=1.0, rough=8), 23: straw(["a5834f", "b2905b", "94733f", "bd9c68", "836637"], 323, n=2000)}); return c, {}
def turf(seed, pal=("6d7f3a", "5f7031", "84933f", "98a24e", "525f2b"), n=2600):
    r = np.random.default_rng(seed); f = st(fbm(seed, 4), 7)[..., None]; out = rgb(pal[1]) * (1 - f) + rgb(pal[2]) * f; P = [rgb(c) for c in pal]
    for i in range(n):
        x, y = r.integers(N, size=2); c = P[int(r.integers(len(P)))] * (0.82 + 0.36 * r.random()); l = int(r.integers(5, 15)); s = int(r.integers(-1, 2)); Y = (y + np.arange(l)) % N; X = (x + np.arange(l) * s // 4) % N; out[Y, X] = c; out[Y[-2:], X[-2:]] = c * 0.6
    for i in range(70):
        x, y = r.integers(3, N - 3, size=2); out[y - 1:y + 2, x - 1:x + 2] = rgb(("e8e4d4", "e0c24a", "d8d8e4")[i % 3])
    return out
def greytiles(seed):      # the hollows between the round tiles: long, with faint laps
    out = plates(["4f555b", "565c62", "495057", "5b6167"], 1, 8, seed, joint="33373c", tone=0.08); r = np.random.default_rng(seed)
    for i in range(8):
        o = r.integers(0, 40)
        for j in range(10): y = int(o + j * N / 10) % N; x0, x1 = i * N // 8 + 2, (i + 1) * N // 8 - 2; out[y:y + 2, x0:x1] *= .78; out[y + 2:y + 4, x0:x1] *= 1.12
    return out
def a4():      # east: grey brick, white wash, grey tiles, vermilion wood
    brick = bricks(["84878a", "75787c", "91938f", "6c6f73"], "55575a", 16, 6, 402)
    c = common(["7d5c3e", "705136", "8a694a", "664a32"], 400)
    c.update({0: courses(["9a9c9b", "8b8e8f", "a7a8a5"], "5c5e60", [1] * 6, 60, 120, 411, jw=2), 1: rubble(["8f9190", "7f8283", "9d9e9a"], "4e5052", 5, 7, 401), 2: brick, 3: plaster("e2d9c4", 403, 4, 0.16), 4: plaster("d9ceb4", 404, 7, 0.24, 0.24, brick, 1), 
        7: greytiles(407), 8: plates(["7a6048", "86694e"], 5, 8, 408), 9: plates(["454a50", "4e5359", "3e4349"], 4, 8, 409, joint="24272b", tone=0.1), 10: turf(410), 13: leaves(["5f7f34", "769840", "8fae52", "4c6a2c"], 413), 14: swatch({34: "d8a53a", 32: "9c2a1c", 33: "d8402a", 19: "8a5038", 27: "3f6f8c"}),
        15: courses(["a4a6a4", "989b9a", "b0b1ae"], "5c5e60", [1, 1], 150, 230, 415, jw=1.8), 16: courses(["9a9c9b", "8b8e8f", "a7a8a5"], "5c5e60", [1] * 8, 46, 90, 416), 17: plates(["7a6048"], 5, 8, 417), 18: courses(["a4a6a4"], "5c5e60", [1], 400, 408, 418, jw=1), 19: plaster("d8cdb2", 419, 2, 0.1),
        20: wood(["9c3626", "93301f", "a43c2a", "8a2c20"], 405, 0, 0.6), 21: flat("b23a28", 421, 0.12, 7), 22: rubble(["8f9190", "7f8283", "9d9e9a"], "4e5052", 3, 4, 422, jw=1.0, rough=8), 23: straw(["c2a468", "d2b67c", "ae9056", "dcc592"], 423, n=2000)}); return c, {}
def a5():      # alpine: white stone, turf, spruce wood, moss green paint
    stone = ["d4d3ca", "c6c5bb", "dfded6", "b9b8ae", "cdccc0"]; J = "8e8c80"
    c = common(["80603f", "735536", "8d6b49", "694d31"], 500)
    c.update({0: courses(stone, J, [6, 5, 6, 5], 60, 125, 511, jw=2.4), 1: rubble(stone, J, 5, 7, 501, jw=2.6), 2: bricks(["b8b6aa", "c6c4b8"], J, 14, 6, 502), 3: plaster("e6e1d2", 503, 3, 0.12), 4: plaster("dcd6c5", 504, 5, 0.18, 0.28, rubble(stone, J, 5, 7, 501, jw=2.6), 1), 7: plates(["6f6a5e", "7c776a", "625d52"], 5, 8, 507), 8: plates(["6d5c48", "7b6952", "5f4f3d"], 5, 8, 508, moss=0.28), 9: plates(["6a7072", "767c7d", "5e6466"], 5, 8, 509),
        10: turf(510), 13: leaves(["4f6f32", "668840", "80a052", "3f5a28"], 513), 14: swatch({27: "4d7a4a", 38: "4a7a42", 39: "8fae62"}), 15: courses(["dcdbd2", "cfcec4", "e6e5de"], J, [1, 1], 150, 230, 515, jw=1.6), 16: courses(stone, J, [1] * 7, 50, 100, 516), 17: plates(["6d5c48"], 5, 8, 517, moss=0.3), 18: courses(["d9d8cf"], J, [1], 400, 408, 518, jw=1, chips=1), 19: plaster("d9d7cc", 519, 4, 0.12),
        20: leaves(["58763a", "6f8f48"], 520, n=70), 21: flat("41703c", 521, 0.14, 7), 22: rubble(["c4c2b4", "b5b3a5", "d1cfc2", "a9a799"], "6f6d62", 3, 4, 522, jw=1.0, rough=8), 23: straw(["a8925e", "b8a26c", "97814e"], 523, n=2000)}); return c, {}
def black(seed, cracked=False):
    """fused black stone: great blocks hardly set off, blue sheen and rust in places, runs of damp"""
    out = courses(["34353d", "2d2e36", "3b3c45", "30313a", "383842"], "23232a", [5, 4, 5, 4, 5, 4], 78, 170, seed, jw=1.1, tone=.11, hi=.09, lo=.16, chips=.25); r = np.random.default_rng(seed + 9)
    a, b_ = fbm(seed + 21, 3), fbm(seed + 33, 4); out[a > .66] = out[a > .66] * [.92, 1.0, 1.2]; out[b_ > .71] = out[b_ > .71] * [1.24, 1.04, .9]; c = fbm(seed + 41, 7); out[c > .7] *= 1.2; out[c < .3] *= .84
    for i in range(16):      # runs of damp
        x, y, l, w = r.integers(N), r.integers(N), r.integers(40, 170), r.integers(2, 6)
        for j in range(l): out[(y + j) % N, (x + np.arange(max(1, int(w * (1 - j / l) + .5)))) % N] *= .8
    for i in range(9 if cracked else 2):
        x, y = r.integers(N, size=2).astype(float); d = r.uniform(.6, 2.4)
        for j in range(int(r.integers(30, 120))): x += math.cos(d); y += math.sin(d); d += r.uniform(-.55, .55) * (r.random() < .5); out[int(y) % N, int(x) % N] = rgb("121217"); out[int(y) % N, int(x + 1) % N] = rgb("121217"); out[int(y + 1) % N, int(x + 1) % N] *= 1.35
    return out
import math
def a6():      # town: lime plaster to be tinted, red and ochre pans, blue glazed pans, black fused stone, red temple stone, grey bridge stone
    grey = ["9c968a", "8d877b", "a9a395", "837d72", "958e80"]; J = "5b564d"; br = bricks(["a8684a", "b57555", "985a3f"], "7d6a56", 14, 6, 602)
    c = common(["84664a", "775a40", "8f7052", "6c513a"], 600)
    c.update({0: courses(grey, J, [6, 5, 6, 5, 6], 60, 130, 611, jw=2.6, chips=.8), 1: rubble(grey, J, 5, 7, 601, jw=3.0), 2: br, 3: plaster("efe9dd", 603, 4, .13), 4: plaster("ebe4d6", 604, 6, .2, .44, bricks(["c08a68", "cc9674", "b07a5a"], "a08a72", 16, 6, 612), 1),
        7: pans(["b04a34", "bd5640", "a13f2c", "c8644a", "aa4630", "983a28"], 4, 8, 607), 8: pans(["a47a4c", "b28858", "946c42", "be9664", "9d7346", "87603a"], 4, 8, 608), 9: pans(["3f5f92", "4a6ca2", "36537f", "5678ac", "42628e"], 4, 8, 609), 10: pans(["b04a34", "a13f2c", "aa4630"], 4, 8, 610, moss=.34),
        13: leaves(["41672f", "55803a", "6d9a48", "86ac56", "355428"], 613, n=170, L=(18, 30), wide=.62), 14: swatch({27: "2f8790", 26: "9c2f28"}), 15: courses(["d9cdb0", "cbbf9f", "e4d9bf"], "8e8468", [1, 1], 150, 230, 615, jw=1.8, tone=.1, chips=.7), 16: courses(["c98e6a", "c08460", "d29a76", "b87b58", "cb9270"], "8d6048", [1] * 6, 62, 72, 616, jw=1.8, tone=.12),
        17: black(617), 18: courses(["dcd3bd"], "8e8468", [1], 400, 408, 618, jw=1), 19: courses(["ddd6c8", "d2cabb", "e6e0d4", "d8d0c1"], "a59c8c", [1] * 6, 90, 170, 619, jw=1.5, tone=.08, hi=.1, lo=.14), 20: leaves(["4b7038", "5f8842", "7aa050"], 620, n=60, L=(20, 32), wide=.75, berries="b23a72"),
        21: black(621, True), 22: rubble(["a29b8c", "938c7e", "b0a999", "878072"], "615b50", 4, 5, 622, jw=2.4, rough=6), 23: straw(["c0a262", "d3b878", "a88b50", "dfc88c"], 623), 24: earth(("cbb288", "b89e74", "dac49c"), 624)}); return c, {}
GAIN = {1: {0: .72, 1: .72, 15: .72, 16: .72, 18: .72, 22: .74, 24: .72}, 2: {24: .7, 18: .74, 3: .75, 4: .75, 19: .74}, 3: {3: .66, 4: .66, 10: .66, 16: .7, 24: .68, 19: .66, 15: .64, 18: .62, 0: .66}, 4: {24: .7}, 5: {10: 0.76, 24: .72, 18: .72, 1: .74, 0: .74, 19: .73, 15: .76}}; ALL = {1: 0.80, 2: 0.78, 3: 0.80, 4: 0.8, 5: 0.8}
for n_ in range(1, 6): GAIN[n_].setdefault(5, .95); GAIN[n_].setdefault(6, .97)
GAIN[4][5] = .95; GAIN[4][20] = .84
GAIN[6] = {3: .72, 4: .72, 7: (.66, .70, .72), 8: (.62, .62, .66), 9: (.66, .66, .60), 10: (.64, .70, .7), 17: (.90, .89, .81), 21: (.90, .89, .81), 18: .7, 15: .68, 19: .74, 16: (.60, .64, .68), 24: .66, 22: .60, 0: .66, 1: .66, 5: .86, 6: .88}; ALL[6] = .8
ROOFS = (7, 8, 9, 10); PLASTERS = (3, 4)      # seen from above; tinted by the house
def paint_set(cells, gain={}):
    """cells: {number: picture with the DRAWING's colours}; turned here into the paint that the light shows so (light.py); gain {number: factor}: only for wishes"""
    from light import paint, hexa, NEUTRAL
    L = []
    for i in range(25):
        c = np.array(cells.get(i, flat("808080", 3)), float); q = c[:, :, :3]
        if i in PLASTERS: c[:, :, :3] = paint(hexa(NEUTRAL), 0) * (1 + (q / q.mean((0, 1)) - 1) * .8); L.append(c); continue      # plaster is neutral: the house's own colour comes by light.tint("hex")
        c[:, :, :3] = paint(q, i in ROOFS) * np.array(gain.get(i, 1.35 if i in (7, 9, 10) else 1.3 if i in (13, 20) else 1.0)); L.append(c)      # laid tiles shade each other: a third lighter
    im = write(0, L); import cfg; print(os.path.join(cfg.OUT, cfg.ATLAS)); return im
SETS = {"castle": a1, "trade": a2, "clay": a3, "east": a4, "alpine": a5, "town": a6}
if __name__ == "__main__":
    n = sys.argv[1] if len(sys.argv) > 1 else ""
    if n not in SETS: sys.exit(print(__doc__) or 2)
    paint_set(SETS[n]()[0])
