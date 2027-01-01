"""Colours without guessing: which colour must be PAINTED so that the picture SHOWS the colour one wants (the eyedropper's colour on the lit side of the drawing)?
python lib/light.py HEX ..                 paint and plaster tint for each colour, on a wall and on a roof
paint(rgb, up)   0..255 to paint so that the light shows rgb; arrays too.  up = 0 walls and cliffs, 1 roofs, floors, ground
flat("#8a6a44", up=0) -> (cell, tint)   ANY geometry of your own in exactly this colour as seen: k.quad(a, b, c, d, *flat("#8a6a44")), k.box(middle, size, *flat(..)), k.tube(a, b, r0, r1, n, *flat(..)); up = 1 for roofs, floors, decks
tint("d9ab68")   the vertex tint that turns a wall of the neutral plaster cell into that colour          shows(rgb, up)   what one will see
The light is that of this package's own renderer (render.py uses the numbers below).  A project with an engine of its own measures it and names the table in sculpt.json: {"light": "x.npz"} with levels (n, 0..1),
wall and roof (n, n, n, 3): the LINEAR colour seen for each painted sRGB colour levels[r], levels[g], levels[b]."""
import os, math, numpy as np
SUN = (-35.0, 50.0)          # where the sun stands: degrees from the front (-y) to the right (+x), and over the horizon
SUN_E, AMB, EXPO, HAZE = 1.3, 1.3, .68, .00012          # strength of the sun, of the sky, exposure, haze a metre
SUN_C, SKY_C = np.array([1.0, .97, .92]) * .95, np.array([.80, .86, .96]) * .78
WATER = ("3d6b74", "e4ece8")          # deep and foam of water made by ground.py, as seen
REF = {0: (.50, .0), 1: (.85, .94)}          # the face a colour is meant for: (cosine to the sun, upward part of its normal); 0 a wall on the lit side, 1 roof or ground
def sun_dir(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])          # plan axes: x right, y back, z up
def tone(x):          # linear light -> linear picture: a soft toe and shoulder
    return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
def untone(y): y = np.clip(y, 0, .97); a, b, c = 2.51 - 2.43 * y, .03 - .59 * y, -.14 * y; return (-b + np.sqrt(b * b - 4 * a * c)) / (2 * a)
def lit(up, sun_e=SUN_E, amb=AMB): d, n = REF[int(up)]; return d * SUN_C * sun_e + (.62 + .38 * n) * SKY_C * amb
hexa = lambda h: np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)
def scene(rgb, expo=EXPO): return untone((np.clip(np.asarray(rgb, float), 0, 255) / 255) ** 2.2) / (expo * 1.5)          # seen colour -> light that leaves the surface
_T = [None]
def _table():
    if _T[0] is None:
        import cfg; s, d = cfg.project(); _T[0] = _Measured(os.path.join(d, s["light"])) if s.get("light") else False
    return _T[0]
class _Measured:
    """a light measured in an engine: table painted -> seen, turned round by steps"""
    def __init__(s, p): z = np.load(p); s.lv, s.t = z["levels"], (z["wall"].astype(float), z["roof"].astype(float)); s.inv = {}
    def tri(s, T, q, lv):
        i = np.clip(np.searchsorted(lv, q, side="right") - 1, 0, len(lv) - 2); f = np.clip((q - lv[i]) / (lv[i + 1] - lv[i]), -1, 1); out = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): out = out + T[i[..., 0] + a, i[..., 1] + b, i[..., 2] + c] * ((f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2]))[..., None]
        return out
    def shows(s, rgb, up): c = np.clip(s.tri(s.t[up], np.asarray(rgb, float) / 255, s.lv), 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255
    def paint(s, rgb, up):
        g = np.linspace(0, 255, 24)
        if up not in s.inv:
            w = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1); p = w * .75
            for _ in range(60): p = np.clip(p * ((w + 4) / (s.shows(p, up) + 4)) ** .5, 6, 235)
            s.inv[up] = p
        return s.tri(s.inv[up], np.clip(np.asarray(rgb, float), 0, 255), g)
def shows(rgb, up=0):
    up = int(up > .5); m = _table()
    return m.shows(rgb, up) if m else tone((np.clip(np.asarray(rgb, float), 0, 255) / 255) ** 2.2 * lit(up) * EXPO * 1.5) ** (1 / 2.2) * 255
def paint(rgb, up=0):
    up = int(up > .5); m = _table()
    if m: return m.paint(rgb, up)
    p = (scene(rgb) / lit(up)) ** (1 / 2.2) * 255; return p * np.minimum(1, 252 / np.maximum(p.max(-1, keepdims=True), 1))          # lighter than the light allows: as light as it gets, the hue kept
def waters(W, i=None):
    """the colours of WATER in form.py: {"deep": "#..", "shallow": "#..", "foam": "#.."} for all water, and for river number i its own ones out of WATER[i]; {} without WATER"""
    o = {k: v for q in (W or {}, (W or {}).get(i) or {}) for k, v in q.items() if k in ("deep", "shallow", "foam")}
    for k, v in o.items(): assert isinstance(v, str) and len(v.lstrip("#")) == 6 and all(c in "0123456789abcdefABCDEF" for c in v.lstrip("#")), "WATER: %s must be a colour \"#rrggbb\", it is %r" % (k, v)
    return {**({"deep": WATER[0], "foam": WATER[1]} if o else {}), **o}
def water_lin(own=None): return [(paint(hexa(h), 1) / 255) ** 2.2 for h in ((own["deep"], own["foam"]) if own else WATER)]          # their vertex colours; foam 0..1 lies between them
NEUTRAL = "f2ecdf"          # what the plaster cell shows untinted
def tint(want, cell=NEUTRAL, up=0): a, b = paint(hexa(want), up), paint(hexa(cell), up); return tuple(float(round(v, 3)) for v in np.clip(a / b, 0, 1))
def flat(h, up=0):
    """any geometry of your own in exactly the colour "#rrggbb" as it shall be SEEN -> (cell, tint): k.quad(a, b, c, d, *flat("#8a6a44")); up = 1 for roofs, floors, decks"""
    return 3, tint(h, up=up)          # cell 3 = PLASTER, neutral.  Lighter than #f2ecdf it cannot get; the lowest 1.6 m are darker unless k.foot = 1
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    for h in sys.argv[1:]:
        for up in (0, 1): p = paint(hexa(h), up); x = lambda c: "".join("%02x" % int(round(v)) for v in c); print("%s %s: paint #%s -> seen #%s   tint on plaster %s" % (h, "roof" if up else "wall", x(p), x(shows(p, up)), tint(h, up=up)))
