"""python ways.py SPEC.json        can one WALK there, on the plan, before anything is built?  After place.py fit; wants form.py like place.py boxes.  Seconds, no engine.
SPEC (the one of place.py) may also hold:  "start": [x, y] (else the middle of the first gate), "gates": [names of "lines" one walks through], "water": {"river": [half width, depth]} for names of lines, "bridges": {"b1": breadth} for names of lines or [[x, y], [x, y]] in "ways_m",
 "stairs": {"s1": breadth} likewise, "ways_m": {"b1": [[x, y], [x, y]]} lines in metres of the plan, "doors": {"h01": "front" | "back" | "left" | "right"} (as seen from before the front), "must": {"well": [x, y]} other places that have to be reached
-> every door, gate and place nobody can reach, ground cut off from the rest, SPEC.ways.jpg (grey = houses and walls, blue = water, green = reached, RED = cut off, white ring = not reached).  A step over .3 m on .5 m of ground stops one, unless a stair lies there.
Houses stand as "feet" or "ridges" in the plan, their depth in "bodies".  A SPEC without houses, or with neither "bodies" nor "walls", proves NOTHING: said so, exit 1."""
import sys, json, os, math, numpy as np, contract
from PIL import Image, ImageDraw
def main(path):
    contract.gone(path.rsplit(".", 1)[0] + ".ways.jpg")
    S = json.load(open(path, encoding="utf8")); Q = json.load(open(path.rsplit(".", 1)[0] + ".plan.json", encoding="utf8")); h = os.path.dirname(os.path.abspath(path)); sys.path[:0] = [h, h + "/spec15", os.path.dirname(os.path.abspath(__file__))]; import form
    L = {**Q["lines"], **S.get("ways_m", {})}; L = {k: [p[:2] for p in v if p] for k, v in L.items()}; F = Q["feet"]; import place; place.proves(Q, S, "ways.py"); BO = place.houses(Q, S); W = S.get("walls", {}); lost = [k for D in ("walls", "water", "bridges", "stairs") for k in S.get(D, {}) if k not in L]; lost and contract.wrong("named in the SPEC but no line of the plan: " + ", ".join(lost)); st = .5; nogo = S.get("gates", [k for k in W if "gate" in k.lower()])
    P = np.array([p for v in L.values() for p in v] + [f[c][:2] for f in F.values() for c in "ab"], float); lo, hi = np.floor(P.min(0)) - 12, np.ceil(P.max(0)) + 12; nx, ny = ((hi - lo) / st).astype(int) + 1; X, Y = np.meshgrid(lo[0] + np.arange(nx) * st, lo[1] + np.arange(ny) * st); H = np.asarray(form.land(X, Y), float)
    def mask(draw): i = Image.new("L", (nx, ny)); draw(ImageDraw.Draw(i)); return np.asarray(i) > 0
    q = lambda p: ((p[0] - lo[0]) / st, (p[1] - lo[1]) / st)
    def band(N, w): return mask(lambda d: [d.polygon([q(v) for v in strip(a, b, w)], fill=1) for a, b in zip(N[:-1], N[1:])] + [d.ellipse([q(p)[0] - w / st / 2, q(p)[1] - w / st / 2, q(p)[0] + w / st / 2, q(p)[1] + w / st / 2], fill=1) for p in N])
    def strip(a, b, w): a, b = np.array(a, float), np.array(b, float); d = (b - a) / max(np.hypot(*(b - a)), 1e-6); n = np.array([-d[1], d[0]]) * w / 2; return [a + n, b + n, b - n, a - n]
    def rect(a, b, dp): a, b = np.array(a[:2], float), np.array(b[:2], float); d = (b - a) / max(np.hypot(*(b - a)), .01); n = np.array([-d[1], d[0]]); return a, b, b + n * dp, a + n * dp, d, n
    houses, doors = {}, {}
    for k, v in F.items():
        dp = BO[k][0]; a, b, c, e, d, n = rect(v["a"], v["b"], dp); houses[k] = [a, b, c, e]; m, w = (a + b) / 2, np.hypot(*(b - a)) / 2; doors[k] = {"front": m - n * 1.1, "back": m + n * (dp + 1.1), "left": m + n * dp / 2 - d * (w + 1.1), "right": m + n * dp / 2 + d * (w + 1.1)}[S.get("doors", {}).get(k, "front")]
    solid = mask(lambda d: [d.polygon([q(p) for p in P_], fill=1) for P_ in houses.values()])
    for k, (hh, th) in W.items():
        if k in nogo: continue
        for a, b in zip(L[k][:-1], L[k][1:]): r = rect(a, b, th); solid |= mask(lambda d: d.polygon([q(p) for p in r[:4]], fill=1))
    gates = {k: (np.array(L[k][0], float) + np.array(L[k][-1], float)) / 2 for k in nogo if k in L and k not in S.get("water", {})}
    wet = np.zeros_like(solid)
    for k, (hw, _) in S.get("water", {}).items(): wet |= band(L[k], 2 * hw)
    wet |= H < S.get("sea", -1e9) + .1 if S.get("sea") is not None else False
    deck = np.zeros_like(solid)
    for D in ("bridges", "stairs"):
        for k, w in S.get(D, {}).items(): deck |= band(L[k], w)
    free = (~solid & ~wet) | deck; e = max(1, round(.35 / st)); o = ~free | False
    for ax in (0, 1):
        for s in (-e, e): o = o | np.roll(~free, s, ax)
    walk = free & (~o | deck); ok = {(dy, dx): None for dy, dx in ((0, 1), (1, 0))}
    for dy, dx in ok: J = np.abs(np.roll(H, (-dy, -dx), (0, 1)) - H) <= .3; D2 = deck & np.roll(deck, (-dy, -dx), (0, 1)); ok[dy, dx] = (J | D2 | deck | np.roll(deck, (-dy, -dx), (0, 1))) & walk & np.roll(walk, (-dy, -dx), (0, 1))
    ok[0, 1][:, -1] = False; ok[1, 0][-1] = False; par = np.arange(nx * ny)          # regions by handing on the smallest number until nothing changes
    lab = np.where(walk, par.reshape(ny, nx), -1)
    while True:
        old = lab.copy()
        for (dy, dx), M in ok.items():
            a = lab[:ny - dy, :nx - dx]; b = lab[dy:, dx:]; m = M[:ny - dy, :nx - dx]; t = np.where(m, np.minimum(a, b), a); u = np.where(m, np.minimum(a, b), b); lab[:ny - dy, :nx - dx] = t; lab[dy:, dx:] = np.where(m, np.minimum(u, lab[dy:, dx:]), lab[dy:, dx:])
        f = lab >= 0; lab[f] = lab.ravel()[lab[f]]
        if (old == lab).all(): break
    def at(p, r=2):
        i, j = [int(round(v)) for v in q(p)]; w = lab[max(j - r, 0):j + r + 1, max(i - r, 0):i + r + 1]; w = w[w >= 0]; return set(w.tolist())
    s = S.get("start") or (next(iter(gates.values())) if gates else None)
    if s is None: sys.exit(print("no \"start\" and no gate") or 2)
    base = at(s, 3); big = max(base, key=lambda n: (lab == n).sum()) if base else -1; bad = []
    for kind, T in (("door", doors), ("gate", gates), ("place", S.get("must", {}))): bad += [(kind, k, p) for k, p in T.items() if big not in at(p)]
    ids, c = np.unique(lab[lab >= 0], return_counts=True); inside = lab == big; cut = (lab >= 0) & ~inside; im = np.full((ny, nx, 3), (205, 198, 175), np.uint8); im[inside] = (150, 190, 120); im[cut] = (225, 110, 90); im[wet] = (90, 140, 190); im[deck] = (240, 215, 120); im[solid & ~deck] = (95, 90, 85); i = Image.fromarray(im[::-1]).resize((nx * 3, ny * 3), Image.NEAREST); d = ImageDraw.Draw(i)
    for _, k, p in bad: x, y = q(p); x, y = x * 3, (ny - 1 - y) * 3; d.ellipse([x - 9, y - 9, x + 9, y + 9], outline="white", width=3); d.text((x + 10, y - 6), k, fill="white")
    out = path.rsplit(".", 1)[0] + ".ways.jpg"; i.save(out, quality=88)
    for kind, k, p in bad: print("NOT REACHED: %s %s at %.1f, %.1f" % (kind, k, *p))
    for n, a in sorted(zip(ids, c), key=lambda t: -t[1])[:6]:
        if n != big and a * st * st > 12: y, x = np.argwhere(lab == n).mean(0); print("cut off: %.0f m2 round %.0f, %.0f" % (a * st * st, lo[0] + x * st, lo[1] + y * st))
    print("WAYS: %s%d of %d places not reached   %s   (plan and height of the land only: goods, inner stairs and real hulls are not proven)" % ("" if bad else "PASS, ", len(bad), len(doors) + len(gates) + len(S.get("must", {})), out)); sys.exit(bool(bad))
if __name__ == "__main__":
    import contract
    if len(sys.argv) != 2: sys.exit(print(__doc__) or 2)
    main(sys.argv[1])
