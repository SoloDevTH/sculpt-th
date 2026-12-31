"""python leak.py A.glb ..      share of the picture where one sees the BACK of a face from outside (windows without a pane, walls wound the wrong way).  .2 % and more is a fault, its place is printed.   leaks(glb) -> share, place"""
import os, sys, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib")); import render, glbio
def leaks(p, n=360):
    S = render.Scene(); S.add(p); (_, _, U, _, K, L), P, I, *_ = S.world(); P = (P[:, :, [0, 2, 1]] * (1, -1, 1))[~L[I]]; c = (P.reshape(-1, 3).min(0) + P.reshape(-1, 3).max(0)) / 2; R = np.linalg.norm(np.ptp(P.reshape(-1, 3), 0)) / 2; bad = seen = 0; worst = (0, None); nf = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])          # leaves are cut out, both sides
    for yaw in range(0, 360, 45):
        for el in (8, 35):
            t, e = math.radians(yaw), math.radians(el); d = np.array([math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e)]); r = np.cross([0, 0, 1], d); r /= np.linalg.norm(r); u = np.cross(d, r); Q = P - c
            X = np.stack([(Q @ r / R + 1) * n / 2, (1 - Q @ u / R) * n / 2, Q @ d], 2); z, ids = render.splat(X, n, n); h = ids >= 0; b = np.zeros_like(h); b[h] = nf[ids[h]] @ d < 0; m = b[1:-1, 1:-1] & b[:-2, 1:-1] & b[2:, 1:-1] & b[1:-1, :-2] & b[1:-1, 2:]; bad += m.sum(); seen += h.sum()
            if m.sum() > worst[0]: y, x = np.argwhere(m)[m.sum() // 2] + 1; q = P[ids[y, x]].mean(0); worst = (m.sum(), q)
    return bad / max(seen, 1) * 100, worst[1]
if __name__ == "__main__":
    for p in sys.argv[1:]: s, q = leaks(p); print("%-24s %.2f %% back faces%s" % (os.path.basename(p), s, "  LEAK at x %.1f y %.1f z %.1f" % tuple(q) if s >= .2 else ""))
