"""What a set of pieces is called and where it goes: set.json in the work folder (or in the folder named by the variable KIT_SET):  {"prefix": "t1", "atlas": "t1_atlas.png", "out": "out"}
All three may be left out.  project() finds sculpt.json there or in a folder above: {"walk": "command with {glb}", "studio": "command with {glb} {cam} {out}", "light": "x.npz"}, all optional."""
import os, json
SET = os.path.abspath(os.environ.get("KIT_SET") or os.getcwd()); _p = os.path.join(SET, "set.json"); C = json.load(open(_p, encoding="utf8")) if os.path.exists(_p) else {}
PREFIX = C.get("prefix", "x"); ATLAS = C.get("atlas", PREFIX + "_atlas.png"); OUT = os.path.join(SET, C.get("out", "out"))          # made by whoever writes into it
def project():
    """(settings of sculpt.json, folder it lies in), or ({}, None)"""
    d = SET
    while True:
        p = os.path.join(d, "sculpt.json")
        if os.path.exists(p): return json.load(open(p, encoding="utf8")), d
        if os.path.dirname(d) == d: return {}, None
        d = os.path.dirname(d)
