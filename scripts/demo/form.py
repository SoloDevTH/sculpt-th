"""The land of the demo town: a level place by the sea, a terrace behind it, a cliff behind that.  x to the right, y into the picture, metres over the sea."""
from landkit import *
SEA = 0.0; WATER = {"deep": "#2c5560", "shallow": "#5b8784"}; LOW, HIGH = 2.0, 3.8          # the two levels of the town
FOOT = [(-120, 24), (-84, 30), (-50, 32.5), (-28, 34), (0, 36), (24, 34.5), (46, 36.5), (84, 33), (125, 38)]          # foot of the cliff; the hill lies left of this way
TOP = lambda x, y: 25 + 4 * vn(x, y, 60, 3) + 1.2 * vn(x, y, 17, 4) + .10 * np.maximum(np.asarray(y, float) - 40, 0)
QUAY = (-12.0, 12.0, -8.0)          # from x, to x, its edge
shore = line([(-300, -30), (-90, -14), (-40, -9), (-16, -7), (16, -7), (40, -10), (90, -20), (300, -40)])
def land(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); town = ss(6, -1, np.maximum(np.abs(x) - 27, 0)) * ss(-2, 1, y); s = y - shore(x) - 1.5 * vn(x, y, 14, 7)
    beach = np.where(s < 0, .45 * s, np.minimum(.17 * s, LOW + .035 * s)); meadow = beach + (.35 * vn(x, y, 22, 1) + .12 * vn(x, y, 7, 2)) * ss(6, 16, s); z = meadow * (1 - town) + town * np.where(y > 17.0, HIGH, LOW)
    z = np.where((np.abs(x) < 2.6) & (y > 12.4) & (y <= 17.0), LOW + 1.8 * np.clip((y - 12.6) / 4.2, 0, 1), z)          # under the stairs
    q = (x > QUAY[0]) & (x < QUAY[1]); z = np.where(q & (y > QUAY[2] + .3) & (y < 1), LOW, z); z = np.where(q & (y <= QUAY[2] + .3), np.minimum(z, -4.0), z); z = np.maximum(z, -7)
    k = escarp(x, y, FOOT, 6, 3.5); return z * (1 - k) + TOP(x, y) * k
cliff(FOOT[1:-1], lambda x, y: float(land(x, y).ravel()[0]) if np.ndim(x) == 0 else land(x, y - 2), TOP, lean=3.2, seed=5)
DOMAIN = (-80, 80, 16, 56); NOROCK = [[(-30, -20), (30, -20), (30, 32.5), (0, 34), (-30, 32)]]; fine = lambda x0, y0: .55
IN = [(-25.5, 2), (25.5, 2), (25.5, 31), (-25.5, 31)]; FIELD = [(-64, 6), (-41, 5), (-42, 22), (-62, 24)]
GROUND = dict(grass=("82944a", "98a656", "a6a75d", "6f8543", "929a50"), rock="979081", fields=[FIELD], ways=[([(-36, 2), (-44, 1), (-60, 0), (-90, 2)], 2.4)], gravel=[([IN], "ab9b7c")], pave=dict(polys=[], lines=[([(-24, 5), (24, 5)], 2.3), ([(0, 2), (0, 12.6)], 2.4), ([(-24, 19.3), (24, 19.3)], 1.9), ([(0, 17), (0, 27)], 2.6)], size=(1.0, .75)),
    lower=lambda X, Y: .3 * ((X > QUAY[0]) & (X < QUAY[1]) & (Y > QUAY[2]) & (Y < -1.6)), stones=dict(box=(-80, 80, -16, 44), n=3500, most=700, big=1.8, fans=[(-60, 28, 14, 4, .3), (52, 32, 14, 4, .3)], meadow=((-80, 80, -6, 30), 160, []), keep_off=lambda x, y: abs(x) < 33 and y > -9 or -66 < x < -38 and 3 < y < 26))
