"""Reading and writing GLB files with numpy alone.   Model axes of glTF: x right, y up, z to the viewer; plan axes here: x right, y back, z up  ->  glb (x, z, -y).
read(path) -> [Prim ..]      every triangle of the scene, nodes and their turns applied          write(path, meshes, nodes, materials)      meshes shared by nodes, pictures inside or beside the file"""
import json, struct, os, io, math, numpy as np
from PIL import Image
CT = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32, 5122: np.int16, 5120: np.int8}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
class Prim:
    """P N (n, 3, 3), U (n, 3, 2), C (n, 3, 3) linear colour; mat = dict(key, image, factor, mask, name, extras); node = name of the node"""
    __slots__ = ("P", "N", "U", "C", "mat", "node")
    def __init__(s, P, N, U, C, mat, node=""): s.P, s.N, s.U, s.C, s.mat, s.node = P, N, U, C, mat, node
def chunks(path):
    b = open(path, "rb").read(); assert b[:4] == b"glTF", path + " is no GLB"; n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def accessor(j, B, i):
    a = j["accessors"][i]; D, w = CT[a["componentType"]], NC[a["type"]]; n = a["count"]
    if "bufferView" not in a: return np.zeros((n, w), np.float32)
    v = j["bufferViews"][a["bufferView"]]; st = v.get("byteStride") or w * D().itemsize; r = np.ndarray((n, w), D, B, v.get("byteOffset", 0) + a.get("byteOffset", 0), (st, D().itemsize)); return r.astype(np.float32) / np.iinfo(D).max if a.get("normalized") else np.array(r)
def matrix(q):
    if "matrix" in q: return np.array(q["matrix"], float).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = q.get("rotation", (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); M[:3, :3] = R * np.array(q.get("scale", (1, 1, 1)), float); M[:3, 3] = q.get("translation", (0, 0, 0)); return M
def image_of(j, B, i, folder):
    im = j["images"][i]
    if "bufferView" in im: v = j["bufferViews"][im["bufferView"]]; o = v.get("byteOffset", 0); return bytes(B[o:o + v["byteLength"]])
    if im["uri"].startswith("data:"): import base64; return base64.b64decode(im["uri"].split(",", 1)[1])
    import urllib.parse; return os.path.abspath(os.path.join(folder, urllib.parse.unquote(im["uri"])))
def materials(j, B, folder):
    out = []
    for m in j.get("materials", []):
        p = m.get("pbrMetallicRoughness", {}); t = p.get("baseColorTexture"); src = image_of(j, B, j["textures"][t["index"]]["source"], folder) if t and "source" in j["textures"][t["index"]] else None; f = tuple(p.get("baseColorFactor", (1, 1, 1, 1)))
        out.append(dict(key=(src if isinstance(src, str) else hash(src) if src else None, f, m.get("alphaMode", "OPAQUE") == "MASK", json.dumps(m.get("extras") or 0, sort_keys=True)), image=src, factor=f, mask=m.get("alphaMode", "OPAQUE") == "MASK", name=m.get("name", ""), extras=m.get("extras")))
    return out
PLAIN = dict(key=(None, (1, 1, 1, 1), False, "0"), image=None, factor=(1, 1, 1, 1), mask=False, name="", extras=None)
def read(path, skip=()):
    """all triangles, in the axes of the file; nodes whose name begins with one of skip are left out"""
    j, B = chunks(path); M = materials(j, B, os.path.dirname(os.path.abspath(path))); out = []; nodes = j.get("nodes", [])
    if any("KHR_draco" in e or "meshopt" in e for e in j.get("extensionsRequired", [])): raise SystemExit(path + ": packed with " + ", ".join(j["extensionsRequired"]) + "; write it without")
    def go(i, T):
        q = nodes[i]; name = q.get("name", "")
        if skip and name.startswith(tuple(skip)): return
        T = T @ matrix(q)
        if "mesh" in q:
            for m in j["meshes"][q["mesh"]]["primitives"]:
                if m.get("mode", 4) != 4: continue
                a = m["attributes"]; P = accessor(j, B, a["POSITION"]); I = accessor(j, B, m["indices"]).astype(np.int64).ravel() if "indices" in m else np.arange(len(P)); k = len(I) // 3; I = I[:k * 3]; X = (P @ T[:3, :3].T + T[:3, 3]).astype(np.float32)[I].reshape(k, 3, 3)
                if np.linalg.det(T[:3, :3]) < 0: X = X[:, ::-1]; I = I.reshape(k, 3)[:, ::-1].ravel()
                if "NORMAL" in a: N = accessor(j, B, a["NORMAL"]) @ np.linalg.inv(T[:3, :3]); N = (N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)).astype(np.float32)[I].reshape(k, 3, 3)
                else: N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); N = np.repeat((N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12))[:, None], 3, 1).astype(np.float32)
                U = accessor(j, B, a["TEXCOORD_0"])[I].reshape(k, 3, 2).astype(np.float32) if "TEXCOORD_0" in a else np.zeros((k, 3, 2), np.float32); C = accessor(j, B, a["COLOR_0"])[I][:, :3].reshape(k, 3, 3).astype(np.float32) if "COLOR_0" in a else np.ones((k, 3, 3), np.float32); out.append(Prim(X, N, U, C, M[m["material"]] if "material" in m else PLAIN, name))
        for c in q.get("children", []): go(c, T)
    kids = {c for q in nodes for c in q.get("children", [])}; roots = j["scenes"][j.get("scene", 0)]["nodes"] if j.get("scenes") else [i for i in range(len(nodes)) if i not in kids]
    for i in roots: go(i, np.eye(4))
    return out
def weld(P, N, U, C):
    """corners that are the same in everything are written once -> arrays and indices"""
    P, N, U = P.reshape(-1, 3).astype(np.float32), N.reshape(-1, 3).astype(np.float32), U.reshape(-1, 2).astype(np.float32); C = (np.clip(np.c_[C.reshape(-1, 3), np.ones(len(P))], 0, 1) * 255).round().astype(np.uint8); R = np.concatenate([np.ascontiguousarray(a).view(np.uint8).reshape(len(P), -1) for a in (P, (N * 127).round().astype(np.int8), U, C)], 1); V = np.ascontiguousarray(R).view(np.dtype((np.void, R.shape[1]))).ravel(); _, first, inv = np.unique(V, return_index=True, return_inverse=True); return P[first], N[first], U[first], C[first], inv.ravel()
def write(path, meshes, nodes, mats, quiet=False):
    """meshes: [(name, [(P, N, U, C, material number) ..])], P (n, 3, 3) in glb axes; nodes: [(name, mesh number, 4x4 matrix or None)]; mats: [dict(name, image = path to be named beside the file / bytes kept inside / None, factor, mask, double, extras = a dict of your own, unlit = shown as painted)]"""
    buf = bytearray(); views, accs, ms, images, tex, gm = [], [], [], [], [], []
    def view(raw, target=None):
        buf.extend(b"\0" * (-len(buf) % 4)); views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(raw), **({"target": target} if target else {})}); buf.extend(raw); return len(views) - 1
    def put(a, ct, ty, target=34962, norm=False, mm=False):
        q = {"bufferView": view(a.tobytes(), target), "componentType": ct, "count": len(a), "type": ty, **({"normalized": True} if norm else {})}
        if mm: q["min"], q["max"] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(q); return len(accs) - 1
    seen = {}
    for m in mats:
        im = m.get("image"); pb = {"metallicFactor": 0, "roughnessFactor": .95}
        if im is not None:
            k = im if isinstance(im, str) else hash(im)
            if k not in seen:
                seen[k] = len(images); images.append({"uri": im, "name": os.path.splitext(os.path.basename(im))[0]} if isinstance(im, str) else {"bufferView": view(im), "mimeType": "image/png" if im[:4] == b"\x89PNG" else "image/jpeg"}); tex.append({"source": seen[k], "sampler": 0})
            pb["baseColorTexture"] = {"index": seen[k]}
        if m.get("factor") and tuple(m["factor"]) != (1, 1, 1, 1): pb["baseColorFactor"] = list(m["factor"])
        gm.append({"name": m.get("name", ""), "pbrMetallicRoughness": pb, **({"alphaMode": "MASK", "alphaCutoff": .5} if m.get("mask") else {}), **({"doubleSided": True} if m.get("double") else {}), **({"extras": m["extras"]} if m.get("extras") else {}), **({"extensions": {"KHR_materials_unlit": {}}} if m.get("unlit") else {})})
    for name, prims in meshes:
        pr = []
        for P, N, U, C, mi in prims:
            if not len(P): continue
            p, n, u, c, i = weld(np.asarray(P), np.asarray(N), np.asarray(U), np.asarray(C)); at = {"POSITION": put(p, 5126, "VEC3", mm=True), "NORMAL": put(n, 5126, "VEC3"), "TEXCOORD_0": put(u, 5126, "VEC2"), "COLOR_0": put(c, 5121, "VEC4", norm=True)}; pr.append({"attributes": at, "indices": put(i.astype(np.uint16), 5123, "SCALAR", 34963) if len(p) < 65535 else put(i.astype(np.uint32), 5125, "SCALAR", 34963), "material": mi})
        ms.append({"name": name, "primitives": pr})
    nd = [{"name": n, "mesh": m, **({"matrix": np.asarray(T, float).T.ravel().round(6).tolist()} if T is not None else {})} for n, m, T in nodes if ms[m]["primitives"]]; buf.extend(b"\0" * (-len(buf) % 4))
    j = {"asset": {"version": "2.0", "generator": "sculpt-from-reference"}, "scene": 0, "scenes": [{"nodes": list(range(len(nd)))}], "nodes": nd, "meshes": ms, "materials": gm, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    if any(m.get("unlit") for m in mats): j["extensionsUsed"] = ["KHR_materials_unlit"]
    if images: j.update(images=images, textures=tex, samplers=[{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}])
    b = json.dumps(j, separators=(",", ":")).encode(); b += b" " * (-len(b) % 4); open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(b) + len(buf)) + struct.pack("<II", len(b), 0x4E4F534A) + b + struct.pack("<II", len(buf), 0x004E4942) + bytes(buf))
    n = sum(len(P) for _, pr in meshes for P, *_ in pr); quiet or print("%s  %d triangles  %.1f MB" % (os.path.basename(path), n, os.path.getsize(path) / 1e6), flush=True); return n
def placed(x, y, z, turn=0.0, size=(1, 1, 1)):
    """4x4 matrix in glb axes of a piece at plan (x, y, z), turned by `turn` degrees counterclockwise seen from above, size = factors (breadth, depth, height)"""
    t = math.radians(turn); c, s = math.cos(t), math.sin(t); size = (size,) * 3 if np.isscalar(size) else size; a, d, h = size; return np.array([[c * a, 0, s * d, x], [0, h, 0, z], [-s * a, 0, c * d, -y], [0, 0, 0, 1.0]])
