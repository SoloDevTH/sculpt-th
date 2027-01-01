"""python pair.py OUT.jpg REF[@x0,y0,x1,y1] OURS[@..] [REF OURS ..] [--w 1200]     drawing left, ours right, equally high, a row a pair; small enough to be read cheaply (tokens = width x height / 750)"""
import sys; from PIL import Image
def get(s): f, _, r = s.partition("@"); im = Image.open(f).convert("RGB"); return im.crop([int(v) for v in r.split(",")]) if r else im
if __name__ == "__main__":
    import contract
    if len(sys.argv) < 4: sys.exit(print(__doc__) or 2)
    a = sys.argv[1:]; W = 1200
    if "--w" in a: i = a.index("--w"); W = int(a[i + 1]); del a[i:i + 2]
    rows = []; contract.gone(a[0])
    for i in range(1, len(a) - 1, 2):
        p, q = get(a[i]), get(a[i + 1]); h = min((W - 6) / (p.width / p.height + q.width / q.height), 760); r = Image.new("RGB", (W, round(h)), (20, 20, 20)); x = 0
        for im in (p, q): im = im.resize((max(1, round(im.width / im.height * h)), round(h)), Image.LANCZOS); r.paste(im, (x, 0)); x += im.width + 6
        rows.append(r)
    o = Image.new("RGB", (W, sum(r.height + 6 for r in rows))); y = 0
    for r in rows: o.paste(r, (0, y)); y += r.height + 6
    o.save(a[0], quality=84); print(a[0], o.size, "about %d tokens" % (o.width * o.height / 750))
