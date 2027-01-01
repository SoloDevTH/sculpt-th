"""python specks.py PICTURE[@x0,y0,x1,y1] [NAME:x0,y0,x1,y1 ..] | specks.py --gate GATE.json | specks.py --clip FILM.mp4
picture: lone pixels = brighter or darker by more than 40 of 255 than the middle one of their 8 neighbours AND than each of the 4 next to them; in thousandths of the area, white and black apart.
--gate : the same for every "colour" box of a gate file, drawing against ours.  --clip: frames that differ from the one before AND the one after while those two are alike (a black box, a popping piece); ffmpeg wanted.  A wanted flash is named too."""
import sys, json, subprocess, shutil, numpy as np
from PIL import Image
def pic(s): f, _, r = s.partition("@"); im = Image.open(f).convert("RGB"); return im.crop([int(v) for v in r.split(",")]) if r else im
def lone(im, T=40):
    L = np.asarray(im.convert("L"), float)
    if min(L.shape) < 5: return 0., 0.
    n = np.stack([L[1 + dy:L.shape[0] - 1 + dy, 1 + dx:L.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]); c = L[1:-1, 1:-1]; m = np.median(n, 0); f = n[[1, 3, 4, 6]]; w = (c - m > T) & (c > f.max(0) + T / 2); b = (m - c > T) & (c < f.min(0) - T / 2); return 1000 * w.mean(), 1000 * b.mean()
def clip(f):
    if not shutil.which("ffmpeg"): sys.exit(print("ffmpeg is wanted") or 2)
    W, H = 160, 90; r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=%d:%d" % (W, H), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout; A = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3).astype(np.int16); bad = []
    for i in range(1, len(A) - 1):
        a, b, c = np.abs(A[i] - A[i - 1]).max(2), np.abs(A[i] - A[i + 1]).max(2), np.abs(A[i + 1] - A[i - 1]).max(2); s = (np.minimum(a, b) > 26) & (c < 13); s.mean() > .01 and bad.append((i, 100 * s.mean()))
    for i, s in bad[:30]: print("frame %d: %.1f %% of the picture for one frame only" % (i, s))
    print("%d frames, %d for one moment only" % (len(A), len(bad))); sys.exit(bool(bad))
if __name__ == "__main__":
    import contract
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): sys.exit(print(__doc__) or 2)
    if a[0] == "--clip": clip(a[1])
    if a[0] == "--gate":
        S = json.load(open(a[1], encoding="utf8")); g = lambda k: pic(S[k] + ("@" + ",".join(map(str, S[k + "_crop"])) if S.get(k + "_crop") else "")); A, B = g("drawing"), g("ours"); bad = 0
        for n, (p, q) in S["colour"].items(): d, o = lone(A.crop(p)), lone(B.crop(q)); x = sum(o) > 8 and sum(o) > 2 * sum(d); bad += x; print("%-20s drawing white %4.1f black %4.1f   ours white %4.1f black %4.1f%s" % (n, *d, *o, "  <- SPECKS" if x else ""))
        print("%d of %d surfaces with specks (over 8 thousandths and twice the drawing's)" % (bad, len(S["colour"]))); sys.exit(bool(bad))
    im = pic(a[0]); print("whole picture: white %.1f black %.1f thousandths" % lone(im))
    for s in a[1:]: n, _, b = s.partition(":"); print("%-20s white %.1f black %.1f" % (n, *lone(im.crop([int(v) for v in b.split(",")]))))
