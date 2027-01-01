"""detail.py list | sheet | gate PARTS.json [VIEW ..]        is EVERY thing the drawing shows written down, built, and like it?  numpy not needed, Pillow only.
PARTS: {"views": {"street": {"drawing": "path[@x0,y0,x1,y1]", "size": [w, h] (the enlarged size the boxes are read in), "ours": "path[@..]" (when there is a picture)}},
        "things": [{"id": "crown sign", "view": "street", "box": [x0, y0, x1, y1] in the enlarged drawing, "is": "shape in words with counts, parts from top to bottom, colours in hex, what it hangs on or stands in",
                    "ours": [x0, y0, x1, y1] in our picture (its own pixels) or absent, "state": "to build" | "same" | "differs: what" | "left out: why (who decided)"} ..]}
list : what has no words, no count, and which parts of the drawing nobody has described (a net of 10 x 8 fields; sky and open sea get a thing of their own, "backdrop")
sheet: every thing cut out large, drawing left, ours right, name and state -> PARTS.<view>.jpg: LOOK at it and write the states anew
gate : PASS only when nothing is undescribed, missing or different"""
import sys, json, re, os, contract
from PIL import Image, ImageDraw
def pic(s): f, _, r = s.partition("@"); im = Image.open(f).convert("RGB"); return im.crop([int(v) for v in r.split(",")]) if r else im
def bare(P, v):
    w, h = P["views"][v]["size"]; B = [t["box"] for t in P["things"] if t["view"] == v and (t["id"].startswith("backdrop") or (t["box"][2] - t["box"][0]) * (t["box"][3] - t["box"][1]) < .3 * w * h)]; o = []          # one great box over everything describes nothing
    for j in range(8):
        for i in range(10):
            x, y = (i + .5) * w / 10, (j + .5) * h / 8
            if not any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in B): o.append((round(x), round(y)))
    return o
def faults(P, V, end):
    o = []
    for t in P["things"]:
        if t["view"] not in V: continue
        n = "%s / %s" % (t["view"], t["id"]); b = t["box"]; s = t.get("state", "to build"); small = len(t.get("is", "").split()) < 8
        if small: o.append(n + ": fewer than 8 words, nobody can build it from that")
        elif not re.search(r"\d|\b(one|two|three|four|five|six|seven|eight|nine|ten)\b", t["is"]): o.append(n + ": no number in it (counts, share of the height, hex)")
        if end and s.startswith("left out") and len(s) < 14: o.append(n + ": left out without a reason")
        elif end and not s.startswith(("same", "left out")): o.append(n + ": " + s)
        elif end and s.startswith("same") and not t.get("ours"): o.append(n + ": called the same, but no box in our picture proves it")
    for v in V:
        q = bare(P, v); q and o.append("%s: %d of 80 fields nobody described, round %s" % (v, len(q), " ".join("%d,%d" % p for p in q[:12])))
    return o
def sheet(P, v, out):
    contract.gone(out); V = P["views"][v]; A = pic(V["drawing"]).resize(V["size"], Image.LANCZOS); B = pic(V["ours"]) if V.get("ours") and os.path.exists(V["ours"].partition("@")[0]) else None; T = [t for t in P["things"] if t["view"] == v and not t["id"].startswith("backdrop")]; c, w, h = 3, 400, 236; O = Image.new("RGB", (c * w, -(-len(T) // c) * h), (24, 24, 24)); d = ImageDraw.Draw(O)
    for n, t in enumerate(T):
        x, y = n % c * w, n // c * h
        for i, (im, b) in enumerate(((A, t["box"]), (B, t.get("ours")))):
            if im is None or not b: d.text((x + 6 + i * 198, y + 100), "NOT THERE" if i else "?", fill=(255, 90, 90)); continue
            p = im.crop([int(q) for q in b]); k = min(194 / p.width, 204 / p.height); p = p.resize((max(1, round(p.width * k)), max(1, round(p.height * k))), Image.LANCZOS); O.paste(p, (x + 2 + i * 198, y + 18))
        s = t.get("state", "to build"); d.text((x + 3, y + 3), "%s: %s" % (t["id"], s[:44]), fill=(120, 255, 120) if s.startswith("same") else (255, 210, 90))
    O.save(out, quality=88); print("look at", out, O.size, "about %d tokens" % (O.width * O.height / 750))
if __name__ == "__main__":
    import contract
    sys.stdout.reconfigure(encoding="utf8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("list", "sheet", "gate"): sys.exit(print(__doc__) or 2)
    f = sys.argv[2]; P = json.load(open(f, encoding="utf8")); V = sys.argv[3:] or list(P["views"])
    if sys.argv[1] == "sheet": [sheet(P, v, "%s.%s.jpg" % (f[:-5], v)) for v in V]; sys.exit()
    o = faults(P, V, sys.argv[1] == "gate"); n = [t for t in P["things"] if t["view"] in V]; print("%d things in %d views" % (len(n), len(V))); print("PASS" if not o else "NOT YET\n- " + "\n- ".join(o)); sys.exit(bool(o))
