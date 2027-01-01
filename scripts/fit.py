"""python fit.py SPEC.json [--fov 34]      numbers in place of looks: the camera of a drawn picture, and which proportion of the model is wrong
SPEC.json: {"size": [w, h] of the picture the pixels were read in, "dims": {"W": 6.4, "D": 5.2, "E": 3.2}, "points": {"ridge_l": [x, y, z, px, py], ..}}
x right, y back, z up in metres (front to -y); a coordinate may be a number or a rule of the dims: "-W/2", "E+1.3".  px, py = where the drawing shows that point (pixels, y down).
Give 8 to 14 points on different heights, depths and sides: feet of the corners, eaves, ridge ends, door top, chimney top.  With "dims" at least TWO points must be true in plain metres (foot and top of the door 2.38, or of a man 1.75): they hold the scale;
then the dims are solved together with the camera and printed: take them for the model.  Pieces in L form: give each wing its own dims.
Prints the camera for shot.py and pieces.json (--cam, glb axes), the error of each point in metres (right, up), and how much wider / deeper / higher the model has to be.  Under 3 % of the height a point is right; drawings are not exact."""
import sys, json, math, numpy as np
def cam_axes(yaw, pitch):
    f = np.array([math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)]); r = np.array([math.cos(yaw), -math.sin(yaw), 0.0]); return r, np.cross(r, f), f
def project(p, X, fixed, scale):
    eye, yaw, pitch, lf = p[:3], p[3], p[4], (math.log(fixed) if fixed else p[5]); s = np.array([math.exp(p[-2]), math.exp(p[-1]), 1.0]) if scale else 1.0
    r, u, f = cam_axes(yaw, pitch); d = X * s - eye; z = np.maximum(d @ f, 0.05); F = math.exp(lf); return np.stack([p[-3 if scale else -1] * 0 + F * (d @ r) / z, -F * (d @ u) / z], 1), z
def solve(X, uv, c, fixed, scale):
    best = None; size = np.ptp(X, 0).max(); m = (X.min(0) + X.max(0)) / 2; span = np.ptp(uv, 0).max()
    for yaw0 in np.radians([-60, -40, -20, 0, 20, 40, 60]):
        for F0 in ([math.log(fixed)] if fixed else [math.log(span * k) for k in (1.2, 2.5)]):
            pitch0 = -0.2; r, u, f = cam_axes(yaw0, pitch0); dist = math.exp(F0) * size / span; p = np.concatenate([m - f * dist, [yaw0, pitch0], [] if fixed else [F0], [0, 0] if scale else []]); lam = 1e-2; n = len(p)
            w = np.full(n, 0.0)
            if scale: w[-2:] = 0.02 * span      # sizes change only where the drawing asks for it
            def res(q): return np.concatenate([(project(np.append(q, 0) if not scale else q, X, fixed, scale)[0] - (uv - c)).ravel(), w * q if scale else [], [] if fixed else [0.03 * span * (q[5] - math.log(span * 1.7))]])
            e = res(p); E = e @ e
            for _ in range(120):
                J = np.stack([(res(p + np.eye(n)[i] * h) - e) / h for i, h in enumerate([1e-4 * size] * 3 + [1e-5] * (n - 3))], 1); A = J.T @ J; g = J.T @ e
                try: d = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
                except np.linalg.LinAlgError: break
                q = p + d; e2 = res(q); E2 = e2 @ e2
                if E2 < E: gain = E - E2; p, e, E, lam = q, e2, E2, lam * 0.4; 
                else: lam *= 4; gain = 1
                if lam > 1e9 or gain < 1e-7 * E: break
            if best is None or E < best[0]: best = (E, p)
    return best[1]
def solve_dims(S, N, uv, c, fixed, H):
    """camera and dimensions together: Gauss-Newton on the points, each dimension held a little by its first guess"""
    D = list(S["dims"]); v0 = np.array([float(S["dims"][k]) for k in D]); code = [[compile(str(q), n, "eval") for q in S["points"][n][:3]] for n in N]
    def pts(v): e = dict(zip(D, v)); return np.array([[float(eval(q, {"__builtins__": {}}, e)) for q in r] for r in code])
    q = solve(pts(v0), uv, c, fixed, False); m = len(q); p = np.concatenate([q, np.zeros(len(D))]); span = np.ptp(uv, 0).max(); lam = 1e-2; step = np.array([1e-4 * H] * 3 + [1e-5] * (len(p) - 3))
    def res(p): X = pts(v0 * np.exp(p[m:])); return np.concatenate([(project(np.append(p[:m], 0), X, fixed, False)[0] - (uv - c)).ravel(), 0.03 * span * p[m:], [] if fixed else [0.03 * span * (p[5] - math.log(span * 1.7))]])
    e = res(p); E = e @ e
    for _ in range(200):
        J = np.stack([(res(p + np.eye(len(p))[i] * step[i]) - e) / step[i] for i in range(len(p))], 1); A = J.T @ J; g = J.T @ e; d = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g); e2 = res(p + d); E2 = e2 @ e2
        if E2 < E: gain = E - E2; p, e, E, lam = p + d, e2, E2, lam * .4
        else: lam *= 4; gain = 1
        if lam > 1e9 or gain < 1e-8 * E: break
    v = v0 * np.exp(p[m:]); print("dims  " + "   ".join("%s %.2f (was %.2f)" % (k, b, a) for k, a, b in zip(D, v0, v))); return pts(v), p[:m]
def main():
    a = sys.argv[1:]; S = json.load(open(a[0], encoding="utf8")); N = list(S["points"]); env = {k: float(v) for k, v in S.get("dims", {}).items()}; P = np.array([[float(eval(str(q), {"__builtins__": {}}, env)) for q in S["points"][k]] for k in N]); X, uv = P[:, :3], P[:, 3:]; w, h = S.get("size", [uv[:, 0].max() + uv[:, 0].min(), uv[:, 1].max() + uv[:, 1].min()]); c = np.array([w / 2, h / 2])
    if len(N) < 7: sys.exit(print("7 points at the least, on different heights, depths and sides") or 2)
    fov = float(a[a.index("--fov") + 1]) if "--fov" in a else None; fixed = h / 2 / math.tan(math.radians(fov) / 2) if fov else None
    H = np.ptp(X[:, 2]) or 1.0
    if env: X, q = solve_dims(S, N, uv, c, fixed, H); H = np.ptp(X[:, 2])
    else: q = solve(X, uv, c, fixed, False)
    got, z = project(np.append(q, 0), X, fixed, False); F = fixed or math.exp(q[5]); d = uv - c - got; M = d * z[:, None] / F; r, u, f = cam_axes(q[3], q[4]); t = q[:3] + f * z.mean(); fo = math.degrees(2 * math.atan(h / 2 / F))
    print("cam  --cam %s,%.1f     (picture %d x %d)" % (",".join("%.2f" % v for v in (q[0], q[2], -q[1], t[0], t[2], -t[1])), fo, w, h))
    for i in np.argsort(-np.hypot(*M.T)): e = np.hypot(*M[i]) / H * 100; print("%-14s off %4.1f %%   the drawing has it %+.2f m to the right, %+.2f m higher %s" % (N[i], e, M[i, 0], -M[i, 1], "" if e > 3 else "ok"))
    if len(N) >= 8 and not env:
        s = solve(X, uv, c, fixed, True); before = np.sqrt((d ** 2).sum(1).mean()); g2, _ = project(s, X, fixed, True); after = np.sqrt(((uv - c - g2) ** 2).sum(1).mean()); kx, ky = math.exp(s[-2]), math.exp(s[-1])
        print("size for its height: %.2f x as wide, %.2f x as deep  (mean error %.1f -> %.1f px)%s" % (kx, ky, before, after, "" if after < before * 0.75 else "   weak: the error is not one of size, look at the points"))
if __name__ == "__main__":
    import contract
    if len(sys.argv) < 2: sys.exit(print(__doc__) or 2)
    main()
