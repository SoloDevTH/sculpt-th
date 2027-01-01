"""The package's own renderer: numpy only, no engine, no graphics card.   Sun with soft-edged shadows, light of the sky with shade in corners, pictures with mip steps, cut-out leaves, water, sky, haze, thin dark lines at edges.
    S = Scene(); S.add("house.glb"); S.add("house.glb", placed(x, y, z, turn, size)); S.shot((ex, ey, ez, tx, ty, tz, fov), 1200, 800, sun=(-35, 50), water=0.0).save("a.jpg")
Cameras in glb axes (x right, y up, z to the viewer), fov upright in degrees.  Materials named "water" are drawn as running water (their vertex colour goes from deep to foam; their own colours in the material's "extras", else those of sea).  Materials named "backdrop.." are painted as SEEN: no light, no haze."""
import math, io, os, numpy as np
from PIL import Image
import light, glbio
_LIM = [None]
def splat(S, W, H):
    """S (n, 3, 3) = x, y in pixels and nearness -> nearness and number of the nearest triangle.  Line by line: the run of pixels each triangle covers on each line, many triangles at once"""
    zb = np.full(W * H, -1e18, np.float32); ib = np.full(W * H, -1, np.int64); S = S.astype(np.float64); x, y, w = S[..., 0], S[..., 1], S[..., 2]; ar = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0]); r0 = np.clip(np.ceil(y.min(1) - .5 - 1e-4), 0, H).astype(np.int64); r1 = np.clip(np.floor(y.max(1) - .5 + 1e-4) + 1, 0, H).astype(np.int64); q = np.flatnonzero((np.abs(ar) > 1e-7) & (r1 > r0) & (x.max(1) > 0) & (x.min(1) < W)); cum = np.cumsum((r1 - r0)[q]); at = 0
    while at < len(q):
        to = max(at + 1, int(np.searchsorted(cum, (cum[at - 1] if at else 0) + 1500000))); t = q[at:to]; at = to; n = (r1 - r0)[t]; k = np.repeat(t, n); row = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + r0[k]; py = row + .5; X, Y, A = x[k], y[k], ar[k]; lo, hi = np.zeros(len(k)), np.full(len(k), float(W)); gx, g0 = [], []
        for a, b in ((1, 2), (2, 0), (0, 1)):          # weight of the third corner = g0 + gx * px, 0 on the edge a-b
            dx = -(Y[:, b] - Y[:, a]) / A; c = ((X[:, b] - X[:, a]) * (py - Y[:, a]) + (Y[:, b] - Y[:, a]) * X[:, a]) / A + 1e-5; gx.append(dx); g0.append(c)
            with np.errstate(divide="ignore", invalid="ignore"): v = -c / dx
            lo = np.where(dx > 1e-12, np.maximum(lo, v), lo); hi = np.where(dx < -1e-12, np.minimum(hi, v), hi); hi = np.where((np.abs(dx) <= 1e-12) & (c < 0), -1, hi)
        c0 = np.ceil(lo - .5).astype(np.int64); m = np.minimum(np.floor(hi - .5).astype(np.int64), W - 1) - c0 + 1; ok = np.flatnonzero(m > 0); m = m[ok]; W3 = w[k[ok]]; dz = sum(gx[j][ok] * W3[:, j] for j in range(3)); z0 = sum(g0[j][ok] * W3[:, j] for j in range(3)); kc, rc, cc = k[ok], row[ok], c0[ok]; cm = np.cumsum(m); a2 = 0
        while a2 < len(m):
            t2 = max(a2 + 1, int(np.searchsorted(cm, (cm[a2 - 1] if a2 else 0) + 4000000))); s_ = slice(a2, t2); a2 = t2; mm = m[s_]; px = np.arange(mm.sum()) - np.repeat(np.cumsum(mm) - mm - cc[s_], mm); z = (np.repeat(z0[s_], mm) + np.repeat(dz[s_], mm) * (px + .5)).astype(np.float32); f = np.repeat(rc[s_] * W, mm) + px; i = np.repeat(kc[s_], mm)
            if _LIM[0] is not None: g = z < _LIM[0][f] * (1 - 2e-6); f, z, i = f[g], z[g], i[g]
            g = z > zb[f]; f, z, i = f[g], z[g], i[g]; np.maximum.at(zb, f, z); g = zb[f] == z; ib[f[g]] = i[g]
    return zb.reshape(H, W), ib.reshape(H, W)
def mips(src, factor):
    if src is None: a = np.ones((4, 4, 4), np.float32) * np.array(factor, np.float32); return [a]
    if isinstance(src, str) and not os.path.exists(src): print("picture not found, drawn plain:", src); return mips(None, (.5, .5, .5, 1))
    im = Image.open(io.BytesIO(src) if isinstance(src, bytes) else src).convert("RGBA"); o = []
    while True:
        a = np.asarray(im, np.float32) / 255; o.append(np.concatenate([a[..., :3] ** 2.2, a[..., 3:]], -1) * np.array(factor, np.float32))
        if min(im.size) < 8 or len(o) > 10: return o
        im = im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.BOX)
def _hs(a, b): v = np.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - np.floor(v)
def _vn(x, y): i, j = np.floor(x), np.floor(y); a, b = x - i, y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); return (_hs(i, j) * (1 - a) + _hs(i + 1, j) * a) * (1 - b) + (_hs(i, j + 1) * (1 - a) + _hs(i + 1, j + 1) * a) * b
def _bary(P, i, p):          # places inside the triangles i at the points p
    a, b, c = P[i, 0].astype(float), (P[i, 1] - P[i, 0]).astype(float), (P[i, 2] - P[i, 0]).astype(float); q = p - a; d00, d01, d11, d20, d21 = (b * b).sum(1), (b * c).sum(1), (c * c).sum(1), (q * b).sum(1), (q * c).sum(1); den = d00 * d11 - d01 * d01 + 1e-20; l1 = np.clip((d11 * d20 - d01 * d21) / den, 0, 1); l2 = np.clip((d00 * d21 - d01 * d20) / den, 0, 1); s = np.maximum(l1 + l2, 1); return np.stack([1 - (l1 + l2) / s, l1 / s, l2 / s], 1), np.linalg.norm(np.cross(b, c), axis=1) + 1e-12
class Scene:
    def __init__(s): s.files, s.mats, s.inst, s.base, s.nb = {}, [], [], [], 0; s._w = None; s.bend = None; s.flat = None; s.tip = 0.0          # bend(points in glb axes) -> points: a second camera (backdrop.Fold); the light stays that of the unbent world
    def _mat(s, m):
        for i, q in enumerate(s.mats):
            if q["key"] == m["key"] and (q["name"] == "water") == (m["name"] == "water") and q["name"].startswith("backdrop") == m["name"].startswith("backdrop"): return i
        q = dict(m, tex=mips(m["image"], m["factor"])); q["holes"] = None
        if m["mask"]:          # where the picture has holes, on a coarse grid
            a = q["tex"][0][..., 3] < .5; h, w = a.shape; n = 64
            if a.any(): yy, xx = np.nonzero(a); g = np.zeros((n, n), bool); g[yy * n // h, xx * n // w] = True; q["holes"] = g
        s.mats.append(q); return len(s.mats) - 1
    def _keep(s, prims):
        prims = [p for p in prims if len(p.P)]
        if not prims: return 0, 0
        P = np.concatenate([p.P for p in prims]); N = np.concatenate([p.N for p in prims]); U = np.concatenate([p.U for p in prims]); C = np.concatenate([p.C for p in prims]); K = np.concatenate([np.full(len(p.P), s._mat(p.mat), np.int16) for p in prims]); L = np.zeros(len(P), bool)
        for k in np.unique(K):
            g = s.mats[k]["holes"]
            if g is not None: q = K == k; n = len(g); u = np.concatenate([U[q], U[q].mean(1, keepdims=True)], 1); i = np.clip((np.mod(u, 1) * n).astype(int), 0, n - 1); L[q] = g[i[..., 1], i[..., 0]].any(1)
        o = s.nb; s.base.append((P, N, U, C, K, L)); s.nb += len(P); s._w = None; return o, len(P)
    def add(s, what, M=None, skip=()):
        """a GLB file or a list of glbio.Prim, at the 4x4 matrix M (glb axes); a file used often is kept once"""
        if isinstance(what, str):
            k = (os.path.abspath(what), skip)
            if k not in s.files: s.files[k] = s._keep(glbio.read(what, skip))
            r = s.files[k]
        else: r = s._keep(what)
        if not r[1]: return
        s.inst.append((*r, np.eye(4) if M is None else np.asarray(M, float))); s._w = None
    def world(s):
        if s._w is None:
            B = [np.concatenate(v) for v in zip(*s.base)]; P = np.concatenate([(B[0][o:o + n] @ M[:3, :3].T + M[:3, 3]).astype(np.float32) for o, n, M in s.inst]); s.flat = P; P = P if s.bend is None else s.bend(P.reshape(-1, 3)).reshape(P.shape).astype(np.float32); I = np.concatenate([np.arange(o, o + n) for o, n, M in s.inst]); T = np.repeat(np.arange(len(s.inst)), [n for _, n, _ in s.inst]); G = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); G /= np.linalg.norm(G, axis=1, keepdims=True) + 1e-12; s._w = B, P, I, T, G, np.stack([np.linalg.inv(M[:3, :3]) for _, _, M in s.inst])
        return s._w
    def shot(s, cam, W=1200, H=800, sun=None, sun_e=None, amb=None, expo=None, haze=None, water=None, ground=None, sky=("b9c8d2", "7f9db8"), sea=("2c5560", "e4ece8"), lines=.38, corner=.55, ss=1.0, shadows=True, clouds=True):
        """sun = (degrees from the front to the right, over the horizon); water = height of an endless water plane or None; ground = (height, "hex") an endless plain floor; sky = (horizon, zenith), sea = (deep, foam(, shallow)) as SEEN;
        lines = how much darker the edges are drawn (0 none), corner = shade in corners, ss = drawn so much larger and made small again (smooth edges)"""
        sun, sun_e, amb, expo, haze = [d if v is None else v for v, d in ((sun, light.SUN), (sun_e, light.SUN_E), (amb, light.AMB), (expo, light.EXPO), (haze, light.HAZE))]; W0, H0 = W, H; W, H = round(W * ss), round(H * ss); sw = lambda v: np.array([v[0], v[2], -v[1]]); seen = lambda h: light.scene(light.hexa(h), expo)
        (_, BN, BU, BC, BK, BL), P, I, T, G, MI = s.world(); c = [float(v) for v in cam]; e = np.array(c[:3]); f = np.array(c[3:6]) - e; f /= np.linalg.norm(f); r = np.cross(f, [0, 1.0, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); k = H / 2 / math.tan(math.radians(c[6] / 2)); wat = np.array([m["name"] == "water" for m in s.mats]); bak = np.array([m["name"].startswith("backdrop") for m in s.mats]); PL = s.flat; low_ = np.array([m["name"] == "grass" for m in s.mats]); NEAR = .12          # the blades of high grass throw no shadow: it would only be noise
       
        Q = P - e.astype(np.float32); z = Q @ f.astype(np.float32); vis = (z > NEAR).any(1) & (((G * Q[:, 0]).sum(1) < 0) | wat[BK[I]]); m = float(np.hypot(W, H)) / 2 / k; vis &= (np.abs(Q @ r.astype(np.float32)).min(1) < np.maximum(z.max(1), 0) * (W / 2 / k) + np.ptp(Q @ r.astype(np.float32), 1) + 1); v = np.flatnonzero(vis); part = (z[v] <= NEAR).any(1); own = v[~part]; X = np.stack([Q[own] @ r, Q[own] @ u, z[own]], 2); more, mine = [], []
        for i in v[part]:          # cut at the plane before the eye
            q = [np.array([Q[i, a] @ r, Q[i, a] @ u, z[i, a]], float) for a in range(3)]; o = []
            for a in range(3):
                p0, p1 = q[a], q[(a + 1) % 3]
                if p0[2] > NEAR: o.append(p0)
                if (p0[2] > NEAR) != (p1[2] > NEAR): o.append(p0 + (p1 - p0) * (NEAR * 1.0001 - p0[2]) / (p1[2] - p0[2]))
            for a in range(1, len(o) - 1): more.append([o[0], o[a], o[a + 1]]); mine.append(i)
        if more: X = np.concatenate([X, np.array(more)]); own = np.concatenate([own, np.array(mine)])
        S = np.stack([W / 2 + k * X[..., 0] / X[..., 2], H / 2 - k * X[..., 1] / X[..., 2], 1 / X[..., 2]], 2); lf = BL[I[own]]; _LIM[0] = None; a = np.flatnonzero(~lf); zb, ib = splat(S[a], W, H); ib = np.where(ib >= 0, own[a][ib] if len(a) else -1, -1); D = f + ((np.arange(W) + .5 - W / 2) / k)[None, :, None] * r - ((np.arange(H) + .5 - H / 2) / k)[:, None, None] * u
        if lf.any():          # leaves: layer behind layer, where the picture is open one sees the next
            a = np.flatnonzero(lf); low = np.where(ib.ravel() >= 0, zb.ravel(), 0); lim = np.full(W * H, 1e18, np.float32); open_ = np.ones(W * H, bool)
            for layer in range(6):
                _LIM[0] = np.where(open_, lim, -1.0); z2, i2 = splat(S[a], W, H); z2, i2 = z2.ravel(), i2.ravel(); g = np.flatnonzero((i2 >= 0) & (z2 > low) & open_)
                if not len(g): break
                t = own[a][i2[g]]; L, _ = _bary(P, t, e + D.reshape(-1, 3)[g] / z2[g][:, None]); uv = np.einsum("ij,ijk->ik", L, BU[I[t]]); al = np.zeros(len(g), bool)
                for m in np.unique(BK[I[t]]): q = BK[I[t]] == m; A = s.mats[m]["tex"][0]; hh, ww = A.shape[:2]; al[q] = A[(np.mod(uv[q, 1], 1) * hh).astype(int) % hh, (np.mod(uv[q, 0], 1) * ww).astype(int) % ww, 3] > .5
                h = g[al]; zb.ravel()[h] = z2[h]; ib.ravel()[h] = t[al]; lim[g] = z2[g]; no = np.ones(W * H, bool); no[g[~al]] = False; open_ &= ~no
            _LIM[0] = None
        img = np.zeros((H, W, 3)); hit = ib >= 0; i = ib[hit]; dist = 1 / zb[hit]; Dh = D[hit]; p = e + Dh * dist[:, None]; far = np.where(hit, 1 / np.maximum(zb, 1e-9), np.inf); L, wa = _bary(P, i, p); b = I[i]; uv = np.einsum("ij,ijk->ik", L, BU[b]); col = np.einsum("ij,ijk->ik", L, BC[b]); kk = BK[b]; TX = np.zeros((len(i), 3)); Ub = BU[b]; ua = np.abs((Ub[:, 1, 0] - Ub[:, 0, 0]) * (Ub[:, 2, 1] - Ub[:, 0, 1]) - (Ub[:, 2, 0] - Ub[:, 0, 0]) * (Ub[:, 1, 1] - Ub[:, 0, 1])); cosv = np.clip(np.abs((G[i] * Dh).sum(1)) / np.linalg.norm(Dh, axis=1), .15, 1)
        for m in np.unique(kk):
            g = np.flatnonzero(kk == m); tx = s.mats[m]["tex"]; h0, w0 = tx[0].shape[:2]; lod = np.clip(np.log2(np.maximum(np.sqrt(ua[g] / wa[g] * w0 * h0) * dist[g] / k / cosv[g] ** (.5 + .5 * np.clip((dist[g] - 120) / 200, 0, 1)), 1e-6)) - .3, 0, len(tx) - 1).round().astype(int)
            for l in np.unique(lod):
                t = tx[l]; y = g[lod == l]; hh, ww = t.shape[:2]
                if l or cosv.size == 0 or min(hh, ww) < 8: TX[y] = t[(np.mod(uv[y, 1], 1) * hh).astype(int) % hh, (np.mod(uv[y, 0], 1) * ww).astype(int) % ww, :3]
                else:          # near the eye: between the pixels
                    a_, b_ = np.mod(uv[y, 0], 1) * ww - .5, np.mod(uv[y, 1], 1) * hh - .5; x0, y0 = np.floor(a_).astype(int), np.floor(b_).astype(int); fa, fb = (a_ - x0)[:, None], (b_ - y0)[:, None]; g_ = lambda yy, xx: t[yy % hh, xx % ww, :3]; TX[y] = (g_(y0, x0) * (1 - fa) + g_(y0, x0 + 1) * fa) * (1 - fb) + (g_(y0 + 1, x0) * (1 - fa) + g_(y0 + 1, x0 + 1) * fa) * fb
        nn = np.einsum("ij,ijk->ik", L, BN[b]).astype(float); tt = T[i]; nn = np.einsum("ij,ijk->ik", nn, MI[tt]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9; g = wat[kk]
        if g.any(): st = _vn(uv[g, 0] * 9, uv[g, 1] * .55) * .6 + _vn(uv[g, 0] * 23, uv[g, 1] * 1.3) * .4; TX[g] = s._water(kk[g], col[g], uv[g], st, sea, seen); col[g] = 1; nn[g] = (0, 1, 0)
        with np.errstate(all="ignore"): tg = lambda h: (h - e[1]) / D[..., 1]
        gr = np.zeros((H, W), bool)
        if ground:
            t = tg(ground[0]); gr = (t > 0) & (t < far) & (t < 4000); far = np.where(gr, t, far); pg = e + D[gr] * t[gr][:, None]
        sd = sw(light.sun_dir(*sun)); up = np.array([0, 1.0, 0]); sa = np.cross(sd, up); sa /= np.linalg.norm(sa); sb = np.cross(sa, sd); mk = None; p0 = p if s.bend is None else np.einsum("ij,ijk->ik", L, PL[i].astype(float))
        if shadows and hit.any():
            reach = np.quantile(dist, .97) * 1.05; mid = p0[(dist < reach) & ~bak[kk]]; mid = mid if len(mid) else p0; lo = np.array([(mid @ sa).min(), (mid @ sb).min()]) - 4; hi = np.array([(mid @ sa).max(), (mid @ sb).max()]) + 4; n_ = 2300; sc = n_ / (hi - lo).max(); x_, y_ = ((PL @ sa.astype(np.float32)) - lo[0]) * sc, ((PL @ sb.astype(np.float32)) - lo[1]) * sc; q = (x_.max(1) > 0) & (x_.min(1) < n_) & (y_.max(1) > 0) & (y_.min(1) < n_) & ~wat[BK[I]] & ~bak[BK[I]] & ~low_[BK[I]] & ~(BL[I] & (np.arange(len(I)) % 5 < 2)); mk = splat(np.stack([x_[q], y_[q], PL[q] @ sd.astype(np.float32)], 2), n_, n_)[0]
        def shade(pp):
            if mk is None: return np.ones(len(pp))
            x, y, d = (pp @ sa - lo[0]) * sc, (pp @ sb - lo[1]) * sc, pp @ sd; o_ = np.zeros(len(pp))
            for ox, oy in ((-.6, -.6), (.6, -.6), (-.6, .6), (.6, .6)): xi, yi = (x + ox).astype(int), (y + oy).astype(int); o = (xi >= 0) & (yi >= 0) & (xi < n_) & (yi < n_); t = np.ones(len(pp)); t[o] = d[o] + 1.6 / sc > mk[yi[o], xi[o]]; o_ += t / 4
            return o_
        cz = 1 - corner * _corners(far, ib, G, D, e, k, W, H) if corner else np.ones((H, W)); lit = (np.clip(nn @ sd, 0, 1) * shade(p0 + nn * .10))[:, None] * light.SUN_C * sun_e + (.62 + .38 * nn[:, 1:2]) * light.SKY_C * amb * cz[hit][:, None]; fog = lambda x, d: x + (seen(sky[0]) - x) * (1 - np.exp(-d * haze))[:, None]; img[hit] = fog(TX * col * lit, dist); g = bak[kk]
        if g.any(): h_ = np.flatnonzero(hit.ravel())[g]; img.reshape(-1, 3)[h_] = light.untone(np.clip(TX[g] * col[g], 0, 1)) / (expo * 1.5)
        if gr.any(): c_ = seen(ground[1]) / light.lit(1); img[gr] = fog(c_ * ((shade(pg) * sd[1])[:, None] * light.SUN_C * sun_e + light.SKY_C * amb * cz[gr][:, None]), far[gr])
        if water is not None:
            t = tg(water); w = (t > 0) & (t < far) & (t < 6000)
            if s.bend is not None: w[w] = np.abs(s.bend(e + D[w] * t[w][:, None]) - (e + D[w] * t[w][:, None])).max(1) < 1e-6          # behind the fold there is no endless water
            pt = e + D[w] * t[w][:, None]; under = np.where(np.isfinite(far[w]), (far[w] - t[w]) * np.abs(D[w][:, 1]), 20); wv = _vn(pt[:, 0] * .5 + _vn(pt[:, 0] * .2, pt[:, 2] * .2) * 3, pt[:, 2] * 1.1) * .5 + _vn(pt[:, 0] * 1.7, pt[:, 2] * 3.1) * .5; al = np.clip(1 - np.exp(-under * .9), 0, 1)[:, None]; fo = np.clip((.22 - under + (wv - .5) * .45) * 5, 0, 1)[:, None] * .8; low = np.clip(1.25 - under / 2.2 + (wv - .5) * .5, 0, 1)[:, None] * (len(sea) > 2); wc = seen(sea[0]) * (1 - low) + seen(sea[-1]) * low; img[w] = fog((img[w] * (1 - al) + wc * (1 + 1.5 * (wv[:, None] - .5)) * al) * (1 - fo) + seen(sea[1]) * fo, t[w]); far = np.where(w, t, far)
        y = ~np.isfinite(far)
        if y.any():
            d = D[y] / np.linalg.norm(D[y], axis=1, keepdims=True)
            if s.tip: d = np.c_[d[:, 0], np.sin(np.arcsin(np.clip(d[:, 1], -1, 1)) + s.tip), d[:, 2]]          # the sky of the flatter camera
            el = np.clip(d[:, 1], 0, 1)[:, None] ** .6; img[y] = seen(sky[0]) * (1 - el) + seen(sky[1]) * el
            if clouds: q = np.maximum(d[:, 1], .0) + .12; a, b_ = d[:, 0] / q * 1.3, d[:, 2] / q * 1.3; n = sum(_vn(a * 2 ** j + 7 * j, b_ * 2 ** j) * .5 ** j for j in range(4)) / 1.875; t = (np.clip((n - .52) * 4.5, 0, 1) * np.clip(d[:, 1] * 9, 0, 1))[:, None] * .8; img[y] = img[y] * (1 - t) + seen("eef1f0") * t
        im = light.tone(img * expo * 1.5) ** (1 / 2.2) * 255
        if lines:
            dd = np.where(np.isfinite(far), far, 6000.); ed = np.zeros((H, W), bool); g = lambda a, b: a > b * 1.045 + .12; ed[1:] |= g(dd[:-1], dd[1:]); ed[:, 1:] |= g(dd[:, :-1], dd[:, 1:]); ed[:, :-1] |= g(dd[:, 1:], dd[:, :-1]); im[ed] *= 1 - lines
        o = Image.fromarray(im.clip(0, 255).astype(np.uint8)); return o if (W, H) == (W0, H0) else o.resize((W0, H0), Image.LANCZOS)
    def _water(s, k, col, uv, st, sea, seen):
        """running water: deep in the middle, shallow at the banks and in its streaks, foam where the vertex colour says so; colours of the material's extras, else of sea"""
        out = np.zeros((len(k), 3)); L1 = light.lit(1); foam = np.zeros(len(k)); t = np.zeros((len(k), 1))
        for m in np.unique(k):
            g = k == m; x = s.mats[m].get("extras") or {}; wd, wf = light.water_lin(x if "deep" in x and "foam" in x else None); foam[g] = np.clip(((col[g] - wd) @ (wf - wd)) / ((wf - wd) @ (wf - wd) + 1e-9), 0, 1); t[g] = np.clip((st[g] - .72 + foam[g] * .62) * 4, 0, 1)[:, None]; deep, foam_, low = x.get("deep", sea[0]), x.get("foam", sea[1]), x.get("shallow", sea[2] if len(sea) > 2 else None); c = np.broadcast_to(seen(deep), (int(g.sum()), 3))
            if low: u = np.abs(np.clip(uv[g, 0], 0, 1) * 2 - 1); w = np.clip((u - .62 + .5 * (st[g] - .5)) * 3.2, 0, 1); w = np.maximum(w, np.clip((st[g] - .60) * 5, 0, 1) * .75)[:, None]; c = c * (1 - w) + seen(low) * w; t[g] *= np.clip(foam[g] * 1.6, 0, 1)[:, None]
            out[g] = (c * (1 - t[g]) + seen(foam_) * t[g]) / L1
        return out
def _corners(far, ib, G, D, e, k, W, H):
    """how much of the sky the neighbourhood of a point hides: 0 free .. 1 deep in a corner (rings of .35 and 1.1 m, from the picture's own depths)"""
    st = 2 if W * H > 900000 else 1; far, ib, D = far[::st, ::st], ib[::st, ::st], D[::st, ::st]; h, w_ = far.shape; k = k / st; ok = np.isfinite(far); d = np.where(ok, far, 1e6).astype(np.float32); o = np.zeros((h, w_), np.float32); n = np.where((ib >= 0)[..., None], G[np.maximum(ib, 0)], (0, 1.0, 0)).astype(np.float32); p = (e + D * d[..., None]).astype(np.float32); yy, xx = np.mgrid[0:h, 0:w_]; rnd = _hs(xx, yy).astype(np.float32)
    for R, w in ((.35, .4), (1.1, .6)):
        px = np.clip(R * k / d, 0, 90 / st)
        for j in range(6):
            a = (j + rnd) * (math.pi / 3); q = px * (.45 + .55 * ((j * .618 + rnd) % 1)); x, y = np.clip(xx + np.cos(a) * q, 0, w_ - 1).astype(np.int32), np.clip(yy + np.sin(a) * q, 0, h - 1).astype(np.int32); v = p[y, x] - p; l = np.sqrt((v * v).sum(-1)) + 1e-6; o += w / 6 * np.clip((v * n).sum(-1) / l - .12, 0, 1) * np.clip(2 - l / R, 0, 1) * (px > .8)
    o = np.where(ok, np.clip(o * 1.7, 0, 1), 0).astype(np.float32); o = (o * 2 + np.roll(o, 1, 0) + np.roll(o, 1, 1) + np.roll(o, -1, 0) + np.roll(o, -1, 1)) / 6
    return o if st == 1 else np.asarray(Image.fromarray(o).resize((W, H), Image.BILINEAR))
def frame(P, yaw=-28, pitch=20, fov=34, W=4, H=3):
    """a camera that shows the points P (glb axes) whole: yaw degrees from the front to the right"""
    P = P.reshape(-1, 3); c = (P.min(0) + P.max(0)) / 2; t, a = math.radians(yaw), math.radians(pitch); b = np.array([math.sin(t) * math.cos(a), math.sin(a), math.cos(t) * math.cos(a)]); r = np.cross(-b, [0, 1.0, 0]); r /= np.linalg.norm(r); u = np.cross(r, -b); Q = P - c; k = 1 / math.tan(math.radians(fov / 2)); d = max((np.abs(Q @ u) * k + Q @ b).max(), (np.abs(Q @ r) * k * H / W + Q @ b).max()) * 1.04; return (*(c + b * d), *c, fov)
