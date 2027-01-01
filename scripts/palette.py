"""python palette.py REF.png OURS.png NAME:x,y,w,h:x,y,w,h ..      colours as numbers: the same material in the drawing and in OUR PICTURE (not in the model)
Prints both middle colours and the factor for the model's colour (multiply its sRGB value or GAIN; one or two turns settle it).  exit 1 when a colour is not right."""
import sys, numpy as np
from PIL import Image
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); hexa = lambda c: "#" + "".join("%02x" % int(round(v * 255)) for v in c)
def mid(im, b): x, y, w, h = [int(v) for v in b.split(",")]; return np.median(im[y:y + h, x:x + w].reshape(-1, 3), 0) / 255
if __name__ == "__main__":
    import contract
    if len(sys.argv) < 4: sys.exit(print(__doc__) or 2)
    bad = 0
    A, B = [np.asarray(Image.open(p).convert("RGB")).astype(float) for p in sys.argv[1:3]]
    for q in sys.argv[3:]:
        n, a, b = q.split(":"); r, o = mid(A, a), mid(B, b); k = (lin(r) / np.maximum(lin(o), 1e-4)) ** (1 / 2.4); L = lambda c: 100 * float(lin(c) @ [.2126, .7152, .0722]) ** (1 / 2.4); sat = lambda c: (c.max() - c.min()) / max(c.max(), .01)
        say = [w for w, t in (("too light", L(o) > L(r) + 5), ("too dark", L(o) < L(r) - 5), ("too strong", sat(o) > sat(r) + .08), ("too grey", sat(o) < sat(r) - .08)) if t]
        print("%-12s drawing %s  ours %s  x (%.2f, %.2f, %.2f)  %s" % (n, hexa(r), hexa(o), *k, ", ".join(say) or "right")); bad += bool(say)
    sys.exit(bool(bad))
