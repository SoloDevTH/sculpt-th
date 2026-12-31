"""python compact.py a.glb [b.glb ..]   writes the same model smaller, in place: plain glTF 2.0, nothing a reader has to know about.
Corners with the same place, picture place and colour are one corner where the faces meet at less than 50 degrees (round things become smooth, boxes stay sharp; textured faces of the outside have their own picture places and stay as they are);
colours 8 bit, picture places 16 bit, indices 16 bit where they fit."""
import json, struct, sys
import numpy as np
D = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}; N_ = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def picture_of(n):
    import os; f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "atlas_%d.png" % n); return open(f, "rb").read()
def squeeze(path, atlas=0):
    """atlas: side of the picture kept inside the file (0 = as it is): the game never looks at it, every piece wears models/set/lu_atlas.png"""
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); c = N_[a["type"]]; r = np.frombuffer(B, D[a["componentType"]], a["count"] * c, o).reshape(-1, c); return r.astype(np.float64) / {5123: 65535.0, 5121: 255.0}[a["componentType"]] if a.get("normalized") else r
    buf = bytearray(); views = []; accs = []
    def view(raw, target=None):
        while len(buf) % 4: buf.append(0)
        v = {"buffer": 0, "byteOffset": len(buf), "byteLength": len(raw)}
        if target: v["target"] = target
        buf.extend(raw); views.append(v); return len(views) - 1
    def put(arr, ct, ty, target, norm=False, mm=False):
        a = {"bufferView": view(arr.tobytes(), target), "componentType": ct, "count": len(arr), "type": ty}
        if norm: a["normalized"] = True
        if mm: a["min"], a["max"] = [float(v) for v in arr.min(0)], [float(v) for v in arr.max(0)]
        accs.append(a); return len(accs) - 1
    for m in j["meshes"]:
        for p in m["primitives"]:
            A = p["attributes"]; P, N, U, C = (acc(A[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0")); I = acc(p["indices"]).reshape(-1).astype(np.int64)
            u16 = np.round(np.clip(U, 0, 1) * 65535).astype(np.uint16); c8 = np.round(np.clip(C, 0, 1) * 255).astype(np.uint8)
            if c8.shape[1] == 3: c8 = np.concatenate([c8, np.full((len(c8), 1), 255, np.uint8)], 1)
            c8[:, 3] = 255; key = np.concatenate([np.round(P * 2000).astype(np.int64), u16.astype(np.int64), c8.astype(np.int64)], 1); _, g = np.unique(key, axis=0, return_inverse=True); g = g.reshape(-1); order = np.argsort(g, kind="stable"); new = np.empty(len(P), np.int64); reps = []; nor = []; i = 0; L = len(order); gs = g[order]
            ends = np.flatnonzero(np.diff(gs)) + 1; ends = np.append(ends, L); lo = 0
            for hi in ends:      # the corners of one place: groups of like direction
                ids = order[lo:hi]; lo = hi; cl = []
                for v in ids:
                    nv = N[v]
                    for q in cl:
                        if float(nv @ q[1]) > 0.643 and all(float(nv @ e) > 0.5 for e in q[2]): new[v] = q[0]; q[2].append(nv); s = nor[q[0]] + nv; nor[q[0]] = s; q[1] = s / (np.linalg.norm(s) or 1); break
                    else: new[v] = len(reps); reps.append(v); nor.append(nv.astype(np.float64).copy()); cl.append([new[v], nv, [nv]])
            R = np.array(reps); NN = np.array(nor); NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-9); T = new[I].reshape(-1, 3); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
            _, first = np.unique(T, return_index=True); fo = np.empty(len(R), np.int64); seq = np.argsort(first); fo[_[seq]] = np.arange(len(seq)); keep = _[seq]; T = fo[T]
            small = len(keep) < 65536; p["indices"] = put(T.reshape(-1).astype(np.uint16 if small else np.uint32), 5123 if small else 5125, "SCALAR", 34963)
            p["attributes"] = {"POSITION": put(P[R][keep].astype(np.float32), 5126, "VEC3", 34962, mm=True), "NORMAL": put(NN[keep].astype(np.float32), 5126, "VEC3", 34962), "TEXCOORD_0": put(u16[R][keep], 5123, "VEC2", 34962, True), "COLOR_0": put(c8[R][keep], 5121, "VEC4", 34962, True)}
    for im in j.get("images", []):
        if "bufferView" in im: v = j["bufferViews"][im["bufferView"]]; raw = B[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]; im["bufferView"] = view(picture_of(atlas) if atlas else raw)
    while len(buf) % 4: buf.append(0)
    j["bufferViews"], j["accessors"], j["buffers"] = views, accs, [{"byteLength": len(buf)}]; t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(buf)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(buf), 0x004E4942) + bytes(buf)); return len(b), 28 + len(t) + len(buf)
