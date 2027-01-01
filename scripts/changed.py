"""python changed.py BEFORE.png AFTER.png [--mine x0,y0,x1,y1 ..] [--boxes GATE.json] [--out changed.jpg]        did ONLY that change?  Same camera and sun wanted.
--mine: where the correction was meant to work (pixels of AFTER, may be several).  --boxes: names the things of a gate file whose "ours" boxes were touched.
A pixel counts from 24 of 255 after a 3 x 3 blur.  -> share changed inside and outside, the largest patches outside with their place, picture only when something outside changed (red on grey)."""
import sys, json, numpy as np, contract
from PIL import Image, ImageFilter
def main(a):
    mine, box, out, F = [], None, "changed.jpg", []; i = 0
    while i < len(a):
        if a[i] == "--mine":
            while i + 1 < len(a) and a[i + 1][:1].isdigit() and "," in a[i + 1]: mine.append([int(v) for v in a[i + 1].split(",")]); i += 1
        elif a[i] == "--boxes": box = json.load(open(a[i + 1], encoding="utf8")); i += 1
        elif a[i] == "--out": out = a[i + 1]; i += 1
        else: F.append(a[i])
        i += 1
    if len(F) != 2: sys.exit(print(__doc__) or 2)
    contract.gone(out); A, B = [Image.open(f).convert("RGB") for f in F]
    if A.size != B.size: sys.exit(print("not the same size: %s %s" % (A.size, B.size)) or 2)
    g = lambda im: np.asarray(im.filter(ImageFilter.BoxBlur(1)), float); D = np.abs(g(A) - g(B)).max(2) > 24; h, w = D.shape; M = np.zeros_like(D); p = round(.02 * w)          # shade moves with the form: 2 % round it is allowed
    for x0, y0, x1, y1 in mine: M[max(y0 - p, 0):y1 + p, max(x0 - p, 0):x1 + p] = True
    O = D & ~M; s = 16; H, W_ = -(-h // s), -(-w // s); T = np.zeros((H, W_)); np.add.at(T, tuple(np.array(np.nonzero(O)) // s), 1); live = T > s * s * .12; lab = np.where(live, np.arange(H * W_).reshape(H, W_), -1)
    while True:
        o = lab.copy()
        for ax in (0, 1):
            for r in (1, -1): n = np.roll(lab, r, ax); (n[0] if r == 1 else n[-1])[:] = -1 if ax == 0 else (n[0] if r == 1 else n[-1])[:]; n = np.where(n < 0, 10 ** 9, n); e = [slice(None)] * 2; e[ax] = 0 if r == 1 else -1; n[tuple(e)] = 10 ** 9; lab = np.where(live, np.minimum(lab, n), -1)
        if (o == lab).all(): break
    P = sorted(((T[lab == n].sum(), np.argwhere(lab == n)) for n in np.unique(lab[lab >= 0])), key=lambda t: -t[0]); P = [q for q in P if q[0] > .0005 * h * w]
    print("changed: %.1f %% of the picture%s" % (100 * D.mean(), ", outside the wanted places %.2f %%" % (100 * O.sum() / max((~M).sum(), 1)) if mine else ""))
    for a_, c in P[:8]: (y0, x0), (y1, x1) = c.min(0) * s, (c.max(0) + 1) * s; print("  patch %d,%d,%d,%d  %.2f %%" % (x0, y0, x1, y1, 100 * a_ / h / w))
    if box:
        c = box.get("ours_crop") or [0, 0, w, h]; k = [(n, O[round(c[1] + b[1]):round(c[1] + b[3]), round(c[0] + b[0]):round(c[0] + b[2])]) for G in ("things", "colour") for n, (_, b) in box.get(G, {}).items()]; t = ["%s %d %%" % (n, 100 * o_.mean()) for n, o_ in k if o_.size and o_.mean() > .05]; print("  touched: " + (", ".join(t) or "none of the named things"))
    if P: I = np.asarray(B.convert("L"), float)[..., None] * np.ones(3) * .6 + 60; I[O] = (230, 40, 40); Image.fromarray(I.clip(0, 255).astype("uint8")).resize((min(w, 1000), round(h * min(w, 1000) / w))).save(out, quality=85); print("  look at", out)
    print("ONLY WHAT WAS WANTED" if mine and not P else "%d patches%s" % (len(P), " OUTSIDE" if mine else "")); sys.exit(bool(mine and P))
if __name__ == "__main__":
    import contract
    main(sys.argv[1:])
