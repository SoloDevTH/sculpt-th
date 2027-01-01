"""A second form.py: a village on the steppe with high grass, a river in its own colours, soft hills and far mountains that the drawing shows by a second, flatter camera.  Copy it into a work folder AS form.py and change it."""
from landkit import *
SEA = None
RIVER = [(4 + 4 * math.sin(y / 8), y) for y in range(60, -9, -3)] + [(11, -11), (19, -15), (30, -17), (45, -20), (62, -24)]          # plan metres; with a fitted plan: g = place.metres("place.plan.json"), then g(px, py)
_way = lambda x, y: seg(x, y, [(*p, 0) for p in RIVER])[0]          # metres to the river
def land(x, y):          # level inside, hills round it, a valley the river comes from, the bed kept free
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); out = ss(4, 20, np.hypot(x, y) - 22)
    return out * (rolling(x, y, 1.0, 38) * ss(1.5, 6, _way(x, y)) + 5.0 * ss(8, 50, np.abs(x - 4)) * ss(14, 70, y) * (1 + .2 * vn(x, y, 34, 3)) - 1.2 * np.exp(-((x - 4) / 14) ** 2) * ss(24, 44, y))
DOMAIN = (-60, 60, -50, 60)          # x0, x1, y0, y1; nothing is steep here, so cut.py finds nothing to do
WATERS = [[(x, y, .07, 1.3, 0.0) for x, y in RIVER]]          # x, y, height, half breadth, foam
WATER = {"deep": "#3f6f84", "shallow": "#8fb0b4", 0: {"deep": "#6c99b3", "shallow": "#a2c0cd"}}          # all water; river 0 has its own
NOGRASS = [[(21 * math.cos(t), 21 * math.sin(t)) for t in np.linspace(0, 6.28, 40)]]          # trodden ground of the village
GROUND = dict(WIN=(-60, 60, -50, 50), FAR=(-160, 160, -110, 260), PPM=8, turf="cbae5e",
    grass={"height": .55, "hexes": ["#a9863f", "#bd9a50", "#c9a85c", "#d6b86e", "#e0c883"], "density": .9}, gravel=[(NOGRASS, "b2a856")], ways=[([(0, -21), (0, -50)], 3.0)], stones=dict(meadow=((-50, 50, -45, 45), 20, [])))
BACKDROP = [          # a farther, paler range first; "screen" = rows of foot and highest peak in the drawing, as shares of its height; "from" = metres where the second camera begins, just behind the village
    {"dist": 2600, "foot": 0, "from": 26, "screen": [.29, .14], "tones": ("#c3cccf", "#b4c2cb", "#e6edef"), "snow": .85, "seed": 3, "peaks": [(-320, 90, 270), (-60, 80, 260), (90, 95, 280), (330, 85, 260)]},
    {"dist": 2000, "foot": 0, "screen": [.32, .09], "tones": ("#a8a196", "#87929c", "#f4f7f6"), "snow": .56, "seed": 2, "peaks": [(-150, 126, 380), (-215, 100, 270), (-90, 98, 260), (0, 62, 240), (210, 105, 320), (270, 84, 240)]},
    {"dist": 2300, "foot": 0, "tones": ("#a8a196", "#87929c", "#f4f7f6"), "snow": .5, "seed": 6, "peaks": [(-1700, 240, 700), (-1200, 190, 600), (-700, 260, 640), (750, 200, 560), (1300, 280, 760)]}]          # without "screen": only for the eyes on the ground
