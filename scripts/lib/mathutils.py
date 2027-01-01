"""The few vectors and matrices the builder needs, in plain Python.  (Not Blender's module of that name: this folder must come first in sys.path.)"""
import math
class Vector:
    __slots__ = ("v",)
    def __init__(s, v=(0, 0, 0)): s.v = [float(q) for q in (v.v if isinstance(v, Vector) else v)]
    x = property(lambda s: s.v[0], lambda s, q: s.v.__setitem__(0, q)); y = property(lambda s: s.v[1], lambda s, q: s.v.__setitem__(1, q)); z = property(lambda s: s.v[2], lambda s, q: s.v.__setitem__(2, q))
    def __len__(s): return len(s.v)
    def __iter__(s): return iter(s.v)
    def __getitem__(s, i): return s.v[i]
    def __setitem__(s, i, q): s.v[i] = q
    def __add__(s, o): return _v([a + b for a, b in zip(s.v, o)])
    __radd__ = __add__
    def __sub__(s, o): return _v([a - b for a, b in zip(s.v, o)])
    def __rsub__(s, o): return _v([b - a for a, b in zip(s.v, o)])
    def __mul__(s, f): return _v([a * f for a in s.v])
    __rmul__ = __mul__
    def __truediv__(s, f): return _v([a / f for a in s.v])
    def __neg__(s): return _v([-a for a in s.v])
    def dot(s, o): return sum(a * b for a, b in zip(s.v, o))
    __matmul__ = dot
    def cross(s, o): a, b = s.v, o.v; return _v([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])
    length = property(lambda s: math.sqrt(sum(a * a for a in s.v)))
    def normalized(s): l = s.length; return _v([a / l for a in s.v]) if l > 1e-12 else _v(list(s.v))
    def normalize(s): s.v = s.normalized().v
    def lerp(s, o, t): return _v([a + (b - a) * t for a, b in zip(s.v, o)])
    def copy(s): return _v(list(s.v))
    def orthogonal(s):
        a = [abs(q) for q in s.v]; x, y, z = s.v; m = a.index(max(a))
        return _v([[-y - z, x, x], [y, -x - z, y], [z, z, -x - y]][m])
    def __repr__(s): return "V(%s)" % ", ".join("%.3f" % q for q in s.v)
def _v(l): r = Vector.__new__(Vector); r.v = l; return r
class Matrix:
    __slots__ = ("m",)
    def __init__(s, r): s.m = [[float(q) for q in l] for l in r]
    @staticmethod
    def Identity(n): return Matrix([[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)])
    @staticmethod
    def Translation(v): M = Matrix.Identity(4); M.m[0][3], M.m[1][3], M.m[2][3] = v[0], v[1], v[2]; return M
    @staticmethod
    def Diagonal(v): return Matrix([[v[i] if i == j else 0.0 for j in range(len(v))] for i in range(len(v))])
    @staticmethod
    def Rotation(a, n, ax):
        c, s = math.cos(a), math.sin(a)
        if ax == "X": r = [[1, 0, 0], [0, c, -s], [0, s, c]]
        elif ax == "Y": r = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
        elif ax == "Z": r = [[c, -s, 0], [s, c, 0], [0, 0, 1]]
        else: x, y, z = Vector(ax).normalized().v; t = 1 - c; r = [[t * x * x + c, t * x * y - s * z, t * x * z + s * y], [t * x * y + s * z, t * y * y + c, t * y * z - s * x], [t * x * z - s * y, t * y * z + s * x, t * z * z + c]]
        return Matrix(r) if n == 3 else Matrix([l + [0] for l in r] + [[0, 0, 0, 1]])
    def __getitem__(s, i): return s.m[i]
    def __iter__(s): return iter(s.m)
    def __matmul__(s, o):
        if isinstance(o, Matrix): return Matrix([[sum(s.m[i][k] * o.m[k][j] for k in range(len(o.m))) for j in range(len(o.m[0]))] for i in range(len(s.m))])
        v = o.v if isinstance(o, Vector) else o
        if len(s.m) == 4: return _v([r[0] * v[0] + r[1] * v[1] + r[2] * v[2] + r[3] for r in s.m[:3]])
        return _v([r[0] * v[0] + r[1] * v[1] + r[2] * v[2] for r in s.m])
    def transposed(s): return Matrix(list(zip(*s.m)))
    def to_3x3(s): return Matrix([r[:3] for r in s.m[:3]])
    def to_4x4(s): return Matrix([list(r) + [0] for r in s.m] + [[0, 0, 0, 1]]) if len(s.m) == 3 else s.copy()
    def copy(s): return Matrix(s.m)
    def determinant(s): a, b, c = [r[:3] for r in s.m[:3]]; return a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    def inverted(s):
        n = len(s.m); A = [list(r) + [1.0 if i == j else 0.0 for j in range(n)] for i, r in enumerate(s.m)]
        for i in range(n):
            p = max(range(i, n), key=lambda q: abs(A[q][i])); A[i], A[p] = A[p], A[i]; f = A[i][i]; A[i] = [q / f for q in A[i]]
            for j in range(n):
                if j != i: f = A[j][i]; A[j] = [a - f * b for a, b in zip(A[j], A[i])]
        return Matrix([r[n:] for r in A])
