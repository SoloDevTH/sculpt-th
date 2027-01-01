"""The pieces of the demo town.   python homes.py KIND | all [in near far]"""
import sys, os
sys.path.insert(0, os.environ.get("SCULPT_LIB") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from homekit import *
import townwalls as tw, yardpieces as yp
palette(stone=("c2b08c", "b8a683", "cbb996", "b09d7a", "c6b391", "ad9d7f"), mortar="9a8a69", plaster="eadbb8", plinth="a08f70", trim="d6c5a0", roofs={"a": "b0604a", "b": "9c5240", "c": "a8694a"}); tw.size(5.0); tw.tones(wall="b9a788", cut="cbb893", pave="bcae92", quay="a3967f")
def smith(b, out, H, zs): sign(b, out[0], 4.95, 2.9, KEY); b.do(ins.barrel, 2.2, -3.75, 0, .32, .95)
def inn(b, out, H, zs):
    sign(b, out[0], .5, 2.95, CUP); outer_stair(b, -3.0, 3.6, zs[1], turn=-90, w=1.1, cell=PLASTER, tint=T_(TONES["trim"])); shut_door(out[2], 3.3 - (-3.0 + run_of(0, zs[1]) + .9), zs[1])
def cottage(b, out, H, zs): logs(b, 1.5, -3.25, 0, 5, 1.1); stack_stone(b, 1.5, .5, H + .5, H + 3.05, .6, .55, pal=STONES, pots=1, seed=9)
z, q = 3.0, 3.2
main({**tw.KINDS, **yp.KINDS,
 "h1": dict(W=5.8, D=6.8, hs=(3.0, 2.8), walls="st", ridge="x", rh=3.0, roof="a", seed=11, jut=.45, stack=[(-1.7, .9)], dorm=[(1.3, 1)], more=smith, rooms=[("smithy",), ("bed",)],
            ops=[[[Dr(1.7), Wn(4.2, 1.15, 1.1, 1.05, OAK)], [Wn(3.0, 1.2)], [], [Wn(3.2, 1.2)]], [[Wn(1.7, z + .9), Wn(4.3, z + .9, sh=OAK)], [Wn(3.4, z + .9)], [Wn(3.0, z + .9)], [Wn(3.4, z + .9)]]]),
 "h2": dict(W=6.6, D=7.2, hs=(3.2, 3.0), walls="ss", ridge="x", rh=3.2, roof="b", seed=23, stack=[(-2.4, .9), (2.4, .9)], dorm=[(-1.5, 1), (1.5, 1)], more=inn, rooms=[("inn",), ("bed",)],
            ops=[[[Dr(4.8), Wn(1.8, 1.15, 1.0, 1.1, OAK)], [Wn(2.4, 1.2), Wn(5.0, 1.2)], [], [Wn(3.6, 1.2)]], [[Wn(1.6, q + .9), Wn(3.3, q + .9), Wn(5.0, q + .9, sh=OAK)], [Wn(3.6, q + .9)], [Wn(5.6, q + .9)], [Wn(3.6, q + .9)]]]),
 "h3": dict(W=4.8, D=5.6, hs=(3.2,), walls="t", ridge="x", rh=2.3, roof="thatch", seed=83, more=cottage, rooms=[("kitchen",)], ops=[[[Dr(1.4), Wn(3.5, 1.2, .8, .9, OAK)], [Wn(2.8, 1.3, .7, .8)], [], [Wn(2.8, 1.3, .7, .8)]]])})
