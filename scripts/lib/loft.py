"""Round bodies as ONE smooth skin: animals, people, sacks, boats, trunks.  A tube has facets and seams; a loft runs over oval sections and its light is smooth.
loft(k, sections, n=8)      sections = [(middle (x, y, z), half breadth, half height, "#hex") ..] from one end to the other; the colour holds from its section to the next (left out = the one before)
                            breadth lies level and across the way of the body, height stands across both; both ends are closed and rounded.   n = corners round the body: 8 a trunk, 6 a limb.
sheet(k, P, nu, nv, thick, "#top", "#under", "#rim")      a bent slab with a thickness (bowed roofs, sails, cloths): P(u, v) -> (x, y, z), u and v 0..1, seen from its upper side u runs to the right and v away
Triangles: loft 2 n (sections - 1) + 2 n, sheet 4 nu nv + 4 (nu + nv)."""
import math
from mathutils import Vector as V
from light import flat
UV = [(.2, .2), (.6, .2), (.6, .6), (.2, .6)]; UL = [(.45, .45), (.50, .45), (.50, .50), (.45, .50)]          # a loft shows no grain, or one sees its patches
def loft(k, sections, n=8, up=0):
    """one smooth skin over oval sections [((x, y, z), half breadth, half height, "#hex") ..]"""
    S = []; hexa = None
    for q in sections: hexa = q[3] if len(q) > 3 and q[3] else hexa; S.append((V(q[0]), q[1], q[2], hexa))
    m = len(S); R = []; side = None
    for i, (c, a, b, _) in enumerate(S):
        t = (S[min(i + 1, m - 1)][0] - S[max(i - 1, 0)][0]).normalized(); s = t.cross(V((0, 0, 1))); s = s if s.length > .25 else side or V((1, 0, 0)); s = (s - t * s.dot(t)).normalized(); s = -s if side and s.dot(side) < 0 else s; side = s; h = s.cross(t)
        R.append([c + s * (a * math.cos(6.2832 * j / n)) + h * (b * math.sin(6.2832 * j / n)) for j in range(n)])
    ends = [S[0][0] + (S[0][0] - S[1][0]).normalized() * min(S[0][1:3]) * .5, S[-1][0] + (S[-1][0] - S[-2][0]).normalized() * min(S[-1][1:3]) * .5]; F = []          # faces as (points, their numbers, colour)
    for i in range(m - 1): F += [([R[i][j], R[i + 1][j], R[i + 1][(j + 1) % n], R[i][(j + 1) % n]], [(i, j), (i + 1, j), (i + 1, (j + 1) % n), (i, (j + 1) % n)], S[i][3]) for j in range(n)]
    for j in range(n): F += [([ends[0], R[0][j], R[0][(j + 1) % n]], ["a", (0, j), (0, (j + 1) % n)], S[0][3]), ([ends[1], R[-1][(j + 1) % n], R[-1][j]], ["b", (m - 1, (j + 1) % n), (m - 1, j)], S[-1][3])]
    p, q = F[0][0], R[0][0] - S[0][0]; out = (p[1] - p[0]).cross(p[2] - p[0]).dot(q) > 0; N = {}
    for f in range(len(F)):
        P, I, h = F[f]; P, I = (P, I) if out else (P[::-1], I[::-1]); F[f] = (P, I, h); w = (P[1] - P[0]).cross(P[2] - P[0]) + ((P[2] - P[0]).cross(P[3] - P[0]) if len(P) > 3 else V((0, 0, 0)))
        for i in I: N[i] = N.get(i, V((0, 0, 0))) + w
    for P, I, h in F:
        cell, tint = flat(h, up); G = [N[i].normalized() for i in I]
        for t in ((0, 1, 2), (0, 2, 3))[:len(P) - 2]: k.raw([P[i] for i in t], cell, [UL[i] for i in t], tint, nrm=[G[i] for i in t])
def sheet(k, P, nu, nv, thick, top, under=None, rim=None, up=1):
    """a bent slab: P(u, v) its upper side, `thick` metres straight down to its under side"""
    A = [[V(P(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; d = V((0, 0, -thick)); T, B, E = flat(top, up), flat(under or top), flat(rim or under or top)
    for i in range(nu):
        for j in range(nv): q = [A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1]]; f = 1 - .06 * ((i * 7 + j * 5) % 4) / 3; k.raw(q, T[0], UV, tuple(c * f for c in T[1])); k.raw([p + d for p in q[::-1]], B[0], UV, B[1])
    for q in [(A[i][0], A[i + 1][0]) for i in range(nu)] + [(A[-1][j], A[-1][j + 1]) for j in range(nv)] + [(A[i + 1][-1], A[i][-1]) for i in range(nu)] + [(A[0][j + 1], A[0][j]) for j in range(nv)]: k.raw([q[0] + d, q[1] + d, q[1], q[0]], E[0], UV, E[1])
