"""Town walls, towers, gates, stairs, terraces, quays and moles in dressed stone; sizes and tones are arguments.   from townwalls import *
size(walk=5.0) and tones(wall="b9a98a", cut="c9b996", ..) FIRST (ashlar.py), then the pieces: wall gate tower_piece wallstair stairs_ retaining quay beacon jetty rowboat watergate; KINDS = a ready set for homekit.main({**KINDS, ..}).
Pieces of the wall: x along it, outside to -y, z 0 = the ground at its foot, 0,0 = the middle of its thickness (2.4 m).  Join: wall ends at x -L/2 and L/2.  Tower 5.6 m square: its walls meet it at y 0 of the wall = y -1.25 of the tower;
gate: towers at x +-(4.4 + way / 2), walls meet it at y 0 = y -1.25 of the gate.  So a tower or gate stands 1.25 m farther in than the line of the wall.  Its inner doors look to the town (+y)."""
from ashlar import *
from more import leaves_, flame
def size(walk=5.0):
    """height of the walk over the foot; parapet 1.05, merlons 1.12 more; towers 3 m higher"""
    global ZK, ZR; ZK = walk; ZR = walk + 3.0
HP, HM = 1.05, 1.12; YO, YI = -1.2, 1.2; size()
def strip(b, x0, x1, dz=0., low=-3., inner=True, face_=True):      # inner False: no low parapet on the town side (head of a stair)
    """wall body between x0 and x1 with its walk at ZK + dz"""
    k = b.k; z = ZK + dz
    if face_: k.quad((x0, YO, low), (x1, YO, low), (x1, YO, z - .22), (x0, YO, z - .22), WALL); k.quad((x1, YI, low), (x0, YI, low), (x0, YI, z - .02), (x1, YI, z - .02), WALL, (.97,) * 3)
    k.quad((x0, YO + .5, z), (x1, YO + .5, z), (x1, YI - .28, z), (x0, YI - .28, z), PAVE, (.94,) * 3)
    k.quad((x0, YO - .14, z - .22), (x1, YO - .14, z - .22), (x1, YO - .14, z - .02), (x0, YO - .14, z - .02), CUT, (.96,) * 3); k.quad((x0, YO - .14, z - .02), (x1, YO - .14, z - .02), (x1, YO, z - .02), (x0, YO, z - .02), CUT); k.quad((x0, YO, z - .22), (x1, YO, z - .22), (x1, YO - .14, z - .22), (x0, YO - .14, z - .22), CUT, (.62,) * 3)
    k.quad((x0, YO, z - .02), (x1, YO, z - .02), (x1, YO, z + HP), (x0, YO, z + HP), WALL); k.quad((x1, YO + .5, z), (x0, YO + .5, z), (x0, YO + .5, z + HP), (x1, YO + .5, z + HP), WALL, (.95,) * 3); k.quad((x0, YO, z + HP), (x1, YO, z + HP), (x1, YO + .5, z + HP), (x0, YO + .5, z + HP), CUT, (.52, .50, .48))
    if not inner: k.quad((x0, YI - .28, z), (x1, YI - .28, z), (x1, YI, z), (x0, YI, z), PAVE, (.94,) * 3)
    else: k.quad((x0, YI - .28, z), (x1, YI - .28, z), (x1, YI - .28, z + .85), (x0, YI - .28, z + .85), WALL, (.95,) * 3); k.quad((x1, YI, z - .02), (x0, YI, z - .02), (x0, YI, z + .85), (x1, YI, z + .85), WALL, (.97,) * 3); k.quad((x0, YI - .28, z + .85), (x1, YI - .28, z + .85), (x1, YI, z + .85), (x0, YI, z + .85), CUT)
    H = b.H; hz = low if face_ else z - .3; H.quad((x0, YO, hz), (x1, YO, hz), (x1, YO, z + 1.3), (x0, YO, z + 1.3)); H.quad((x1, YI, hz), (x0, YI, hz), (x0, YI, z + (1.2 if inner else 0)), (x1, YI, z + (1.2 if inner else 0))); H.quad((x0, YO + .5, z), (x1, YO + .5, z), (x1, YI, z), (x0, YI, z)); H.quad((x1, YO + .5, z), (x0, YO + .5, z), (x0, YO + .5, z + 1.3), (x1, YO + .5, z + 1.3))
    if inner: H.quad((x0, YI - .28, z), (x1, YI - .28, z), (x1, YI - .28, z + 1.2), (x0, YI - .28, z + 1.2))
    else: [k.quad(*[(x, a, c) for a, c in ((YI - .28, z), (YI, z), (YI, z + .85), (YI - .28, z + .85))][::s_], CUT, (.95,) * 3) or H.quad(*[(x, a, c) for a, c in ((YI - .28, z), (YI, z), (YI, z + 1.2), (YI - .28, z + 1.2))][::s_]) for x, s_ in ((x0, 1), (x1, -1))]
def merlon(b, x, z, w=1.0, y=YO, th=.62, turn=0, h=HM):
    k = b.k
    if turn: M = k.M; k.M = M @ Matrix.Rotation(A0(turn), 4, "Z")
    f = k.rnd(.95, 1.05); k.box((x, y + th / 2, z + h / 2 - .06), (w, th, h - .12), WALL, (f,) * 3, skip="z"); k.box((x, y + th / 2, z + h - .06), (w + .12, th + .12, .13), CUT, (k.rnd(1.16, 1.24),) * 3, skip="")
    if turn: k.M = M
def buttress(b, x, h=4.6, w=1.05, d=1.35):
    k = b.k; q = [(YO + .02, -3), (YO - d, -3), (YO - d, .9), (YO - .35, h), (YO + .02, h + .35)]; 
    for s in (-1, 1): X = x + s * w / 2; k.poly((X, 0, 0), (0, s, 0), Z, [(s * a, c) for a, c in (q if s < 0 else q)][::1 if s > 0 else -1][::-1] if False else ([(a, c) for a, c in q][::-1] if s > 0 else [(-a, c) for a, c in q]), WALL, (.95,) * 3)
    for (ya, za), (yc, zc), c in ((q[1], q[2], WALL), (q[2], q[3], CUT), (q[3], q[4], CUT)): k.quad((x - w / 2, ya, za), (x + w / 2, ya, za), (x + w / 2, yc, zc), (x - w / 2, yc, zc), c, (.98,) * 3)
    b.H.box(x - w / 2, YO - d, -3, x + w / 2, YO, 3.0)
def patches(b, L, seed):
    """what makes a length its own: mended blocks, a runnel of damp, ivy, putlog holes"""
    k = b.k; R = random.Random(seed)
    if k.far: return
    for s, y in ((-1, YO), (1, YI)):
        F = Face(k, (-L / 2, y), (L / 2, y)) if s < 0 else Face(k, (L / 2, y), (-L / 2, y)); k.faces.remove(F)
        for _ in range(3): u, z = R.uniform(.5, L - 1.2), .46 * R.randrange(1, 13); F.box(u + .4, z + .23, .012, .9, .40, .03, WALL, (R.choice((.84, .9, 1.06)),) * 3, "Y")
        for zz in (2.76, 5.52):
            for u in (L * .25, L * .75): k.sw(F.q(u - .09, zz + .1, u + .09, zz + .3, .018), "night")
        if R.random() < .6:
            u = R.uniform(.8, L - .8); [k.leafs(F.P(u + R.uniform(-.5, .5) * (1 - z / 5), max(.1, z), .06), F.N, R.uniform(.2, .34), 1, (1.0, 1.05, .8)) for z in [R.uniform(0, 1) ** 1.6 * 4.2 for _ in range(26)]]
def wall(form, name, L=6, sec=(0,), but=False, seed=1, gap=None):
    """L metres of town wall with its walk and battlements; sec = steps of the walk along it, but = a buttress, gap = the section without the inner parapet (head of a stair)"""
    b = B(name, 6, form, seed=seed); k = b.k; k.lowest = -3.2; b.H.k.lowest = -3.2; h = L / 2; n = len(sec); w = L / n
    for i, dz in enumerate(sec):
        x0, x1 = -h + i * w, -h + (i + 1) * w; strip(b, x0, x1, dz, inner=i != gap)
        if i and sec[i] != sec[i - 1]:      # the riser of a step, and the end of the higher parapets
            d = sec[i] - sec[i - 1]; z0 = ZK + min(sec[i], sec[i - 1]); s = 1 if d > 0 else -1; q = lambda ya, yc, za, zc: [(x0, yc, za), (x0, ya, za), (x0, ya, zc), (x0, yc, zc)][::s]
            k.quad(*q(YO + .5, YI - .28, z0, z0 + abs(d)), CUT, (.75,) * 3); b.H.quad(*q(YO + .5, YI - .28, z0, z0 + abs(d))); k.quad(*q(YO, YO + .5, z0 + HP, z0 + HP + abs(d)), CUT, (.9,) * 3); k.quad(*q(YI - .28, YI, z0 + .85, z0 + .85 + abs(d)), CUT, (.9,) * 3)
    for x, s, dz in ((-h, -1, sec[0]), (h, 1, sec[-1])): z = ZK + dz; [k.quad(*[(x, a, c) for a, c in ((ya, za), (yc, za), (yc, zc), (ya, zc))][::s], WALL, (.9,) * 3) for ya, yc, za, zc in ((YO, YI, -3, z), (YO, YO + .5, z, z + HP), (YI - .28, YI, z, z + .85))]
    m = round(L / (2.0 if L > 4 else 1.5))
    for i in range(m): x = -h + (i + .5) * L / m; merlon(b, x, ZK + HP + sec[min(n - 1, int((x + h) / w))], 1.32 if L > 4 else 1.0)
    if but: buttress(b, 0)
    if L > 5: patches(b, L, seed)
    b.save(L, 2.4, ZK + 1.9, {"role": "wall", "in": False, "walk": ZK, "rise": round(sec[-1] - sec[0], 2)})
S2 = 2.8; 
def tower(b, cx, ways, stair=True, door="door", tag="a", cy=0., front_low=-3., over=.18):
    """a square tower 5.6 m; ways = [(side 0 front 1 right 2 back 3 left, place along it from its left as seen from outside, sill dz)] at the height of the walk; stair: a flight along each side from the ground to the walk"""
    k = b.k; H = b.H
    with b.at(cx, cy):
        C = [(-S2, -S2), (S2, -S2), (S2, S2), (-S2, S2)]; L = 2 * S2; ops = {i: [] for i in range(4)}
        for s, u in ways: ops[s].append(("way", u, ZK, 1.2, 2.15, {"frame": False}))
        if stair: ops[2].append(("door", L / 2, F0, 1.42, 2.38, {"name": door, "arch": True, "stone": False, "steps": False}))
        for s in range(4):
            if s in (0,): ops[s].append(("rwin", L / 2, ZK + .95, .42, 1.15, {"sill": False, "wide": .18}))
            if s in (0, 1, 3) and not any(w[0] == s for w in ways): ops[s].append(("rwin", L / 2, min(4.2, ZK * .55), .34, 1.1, {"sill": False, "wide": .16}))
            if s == 2 and not any(w[0] == s for w in ways): ops[s].append(("win", L / 2, ZK + 1.0, .7, 1.0, {"lead": True, "shutter": (.8, .55, .35)}))
        for s in range(4):
            F = b.wall(C[s], C[(s + 1) % 4], 0, ZR, WALL, ops[s], trim=(T, T), low=front_low)
            for o in ops[s]:
                if o[0] == "door": surround(F, o[1], F0, 1.6, 2.6, wide=.28, rise=.6)
                if o[0] == "way" and not k.far: F.box(o[1], ZK + 2.3, 0, 1.7, .32, .1, CUT, (1.0,) * 3)
            if not k.far:      # corner stones, a foot, the band under the crown
                for e, d in ((.0, 1), (L, -1)):
                    for i in range(12): ww = .62 if i % 2 else .42; F.box(e + d * ww / 2, -.05 + i * .86, 0, ww, .84, .045, CUT, (k.rnd(.92, 1.0),) * 3, "Y")
        if front_low > -4: [k.quad(*q, WALL, (.92,) * 3) for q in [[(C[i][0] * 1.06, C[i][1] * 1.06, -3), (C[(i + 1) % 4][0] * 1.06, C[(i + 1) % 4][1] * 1.06, -3), (C[(i + 1) % 4][0] * 1.0, C[(i + 1) % 4][1] * 1.0, .1), (C[i][0], C[i][1], .1)] for i in range(4)]]
        # crown
        o = S2 + over; P = [(-o, -o), (o, -o), (o, o), (-o, o)]
        for i in range(4):
            a, c = P[i], P[(i + 1) % 4]; e, f = C[i], C[(i + 1) % 4]
            k.quad((*e, ZR - .75), (*f, ZR - .75), (*c, ZR - .45), (*a, ZR - .45), CUT, (.75,) * 3); k.quad((*a, ZR - .45), (*c, ZR - .45), (*c, ZR + 1.0), (*a, ZR + 1.0), WALL)
            t = .5 / o; g = lambda p: (p[0] * (1 - t), p[1] * (1 - t)); k.quad((*g(c), ZR), (*g(a), ZR), (*g(a), ZR + 1.0), (*g(c), ZR + 1.0), WALL, (.93,) * 3); k.quad((*a, ZR + 1.0), (*c, ZR + 1.0), (*g(c), ZR + 1.0), (*g(a), ZR + 1.0), CUT, (.52, .50, .48))
            for x in (-o + .5, 0, o - .5) if i % 2 == 0 else (-o * .5 - .0, o * .5): merlon(b, x if i % 2 == 0 else x * .72, ZR + 1.0, 1.15 if i % 2 == 0 else 1.05, -o, .62, turn=90 * i, h=1.12)
        k.quad((-o + .5, -o + .5, ZR), (o - .5, -o + .5, ZR), (o - .5, o - .5, ZR), (-o + .5, o - .5, ZR), PAVE, (.95,) * 3); H.box(-o, -o, ZR - .4, o, o, ZR + 1.2)
        # inside
        i0 = S2 - T; b.floor(F0, -i0, i0, -i0, i0, ceil=False, stone=FLOORTILE)
        if stair:
            zs = [F0 + (ZK - F0) * i / 4 for i in range(5)]; e = i0 - .65; g = i0 - 1.26; hole = (-i0, g + .02, .35, i0); b.floor(ZK, -i0, i0, -i0, i0, hole)
            for i, (x, y, t_) in enumerate(((e, g, 0), (g, -e, -90), (-e, -g, 180), (-g, e, 90))):
                m = math.ceil((zs[i + 1] - zs[i]) / .272); b.stairs(x, y, zs[i], zs[i + 1], t_, 1.24, sides=(-1,), run=2 * g / (m - 1))
            for i, (sx, sy) in enumerate(((1, -1), (-1, -1), (-1, 1))):
                z = zs[i + 1]; x0, x1 = sorted((sx * g, sx * i0)); y0, y1 = sorted((sy * g, sy * i0)); b.do(block, x0, y0, z - .16, x1, y1, z, PLANK, (.95, .85, .7)); H.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
            b.do(ins.rail, (-i0, .32), (g + .02, .32), ZK); b.do(ins.rail, (g + .08, .32), (g + .08, g - .05), ZK); b.do(ins.barrel, .5, -.6, F0, .32, .9); b.do(ins.barrel, -.3, -.8, F0, .32, .9); H.box(-.7, -1.2, 0, .9, -.2, 1.15); b.light("light_lamp_g" + tag, 0, 0, 3.0); b.room("guard", F0, 3, -.9, .9, .2, 1.2)
        else: b.floor(ZK, -i0, i0, -i0, i0)
        b.lid(ZR - .1, -i0, i0, -i0, i0); b.do(ins.bench, 0, -i0 + .32, ZK, 1.5) if False else None; b.light("light_lamp_w" + tag, 0, -.6, ZK + 2.3); b.room("watch", ZK, 2.7, -i0 + .4, i0 - .4, -1.9, .0); b.inners = []
INT = (.90, .84, .72)          # the plaster inside
def way_u(side, off): return {0: S2 + off, 1: S2 + off, 2: S2 - off, 3: S2 - off}[side]      # off = y (sides) or x (front, back) of the way
OW = -1.25      # the walk of the wall stands 1.25 m before the tower's middle: its face .35 behind the tower's
def tower_piece(form, name, corner=False):
    """a tower between two walls (ways left and right), or at a corner of the ring (corner=True: ways to the right and to the back); a stair inside climbs to the walk"""
    b = B(name, 6, form, seed=3); k = b.k; k.lowest = -3.2; b.H.k.lowest = -3.2; b.roomy = True; b.intint = INT
    if not corner: tower(b, 0, [(1, way_u(1, OW)), (3, way_u(3, OW))]); b.tell("gates", 0, 3.4, 0, w=2, h=2.4)
    else: tower(b, 0, [(1, way_u(1, OW)), (2, way_u(2, OW))], stair=False)
    b.save(5.96, 5.96, ZR + 1.8, {"role": "tower", "walk": ZK, "ways": "x+ and " + ("y+" if corner else "x-"), **({"in": False} if corner else {})})
def arch(b, x, y0, y1, w, spring, low, floor=0.):
    """the wall over the way between two towers: both faces, vault, walk, battlements"""
    k = b.k; H = b.H; R = w / 2; n = 12 if not k.far else 6; A = arc_pts(0, spring, R, n)
    for y, s in ((y0, -1), (y1, 1)):
        F = Face(k, (-x, y), (x, y)) if s < 0 else Face(k, (x, y), (-x, y)); k.faces.remove(F); U = lambda v: (v + x) if s < 0 else (x - v); top = ZK - .02
        for a, c in ((-x, -R), (R, x)): ua, uc = sorted((U(a), U(c))); k.poly(F.p0, F.U, Z, [(ua, low), (uc, low), (uc, top), (ua, top)], WALL); H.wall((a, y) if s < 0 else (c, y), (c, y) if s < 0 else (a, y), low, ZK)
        for (xa, za), (xc, zc) in zip(A, A[1:]):
            p = [(U(xc), zc), (U(xa), za), (U(xa), top), (U(xc), top)]; p = p if s < 0 else [p[1], p[0], p[3], p[2]]; k.poly(F.p0, F.U, Z, p, WALL); q = [(xc, y, zc), (xa, y, za), (xa, y, ZK), (xc, y, ZK)]; H.quad(*(q if s < 0 else [q[1], q[0], q[3], q[2]]))
        surround(F, x, floor, w, spring + R - floor, wide=.55, deep=.13, stones=13)
    for (xa, za), (xc, zc) in zip(A, A[1:]): q = [(xa, y0, za), (xc, y0, zc), (xc, y1, zc), (xa, y1, za)]; k.quad(*q, CUT, (.62,) * 3); H.quad(*q)
    for X, s in ((-R, 1), (R, -1)): q = [(X, y0, low), (X, y1, low), (X, y1, spring), (X, y0, spring)][::s]; k.quad(*q, WALL, (.8,) * 3); H.quad(*q)
    global YO, YI; o = YO, YI; YO, YI = y0, y1; strip(b, -x, x, face_=False); [merlon(b, -x + (i + .5) * 2 * x / 5, ZK + HP, y=y0) for i in range(5)]; YO, YI = o
def torch(b, x, y, z, name):
    """a pitch torch on an iron arm"""
    k = b.k; k.box((x, y - .2, z), (.05, .4, .05), IRON, (1.2,) * 3); k.tube((x, y - .34, z - .45), (x, y - .4, z + .12), .035, .06, 6, BEAM, (.9,) * 3); flame(k, x, y - .4, z + .1, .8 if not k.far else .7) if not k.far else k.box((x, y - .4, z + .3), (.16, .16, .4), SWATCH, sw="glow"); b.light(name, x, y - .5, z + .4)
def gate(form, name, way=4.0, spring=2.7):
    """two towers and the arch between them, two leaves; way = clear breadth"""
    b = B(name, 6, form, seed=5); k = b.k; k.lowest = -3.2; b.H.k.lowest = -3.2; b.roomy = True; b.intint = INT; X = 4.4 + way / 2
    ow, iw = OW, -.45      # ways to the town wall and to the walk over the arch
    tower(b, -X, [(3, way_u(3, ow)), (1, way_u(1, iw))], door="door", tag="a"); tower(b, X, [(1, way_u(1, ow)), (3, way_u(3, iw))], door="door_B", tag="b")
    spring = min(spring, ZK - way / 2 - .7); r = way / 2; arch(b, X - S2, -1.85, 1.15, way, spring, -3.); k.quad((-r, -1.85, .03), (r, -1.85, .03), (r, 1.15, .03), (-r, 1.15, .03), PAVE); b.H.quad((-r, -1.85, .03), (r, -1.85, .03), (r, 1.15, .03), (-r, 1.15, .03))
    leaves_(b, way, spring, .55); [torch(b, s * (r + .75), -1.95, 2.7, "light_torch_%s" % t) for s, t in ((-1, "a"), (1, "b"))]
    b.tell("gates", 0, -3.2, 0, w=way, h=spring + r - .2); b.save(2 * (X + S2) + .4, 5.96, ZR + 1.8, {"role": "gate", "walk": ZK, "way": [way, round(spring + r, 2)], "leaves": ["gate_l", "gate_r"]})
def watergate(form, name):
    """a gate for boats: the arch goes down into the water (z -2.6), towers on the quay"""
    b = B(name, 6, form, seed=6); k = b.k; k.lowest = -7.6; b.H.k.lowest = -7.6; b.roomy = True; b.intint = INT; X = 6.1
    tower(b, -X, [(3, way_u(3, OW)), (1, way_u(1, -.45))], door="door", tag="a", front_low=-7.4); tower(b, X, [(1, way_u(1, OW)), (3, way_u(3, -.45))], door="door_B", tag="b", front_low=-7.4)
    arch(b, X - S2, -1.85, 1.15, 4.8, 2.2, -7.4, floor=-2.6); old = k.lowest
    leaves_(b, 4.8, 2.2, .55, floor=-3.3, h=5.4); [torch(b, s * 3.15, -1.95 if False else -2.0, 2.6, "light_torch_%s" % t) for s, t in ((-1, "a"), (1, "b"))]
    b.tell("gates", -X, -3.6, 0, w=3, h=2.6); b.save(18.2, 5.96, ZR + 1.8, {"role": "water gate", "walk": ZK, "way": [4.8, 4.6], "leaves": ["gate_l", "gate_r"]})
def wallstair(form, name):
    """a flight of stone along the inner side of the wall (x along it, the wall's inner face at y 0, the stair to +y); landing at the walk; the parapet of the wall behind is opened by the piece's own landing"""
    b = B(name, 6, form, seed=8); k = b.k; k.lowest = -1; n = math.ceil(ZK / .268); d = .3; r = ZK / n; w = 1.35; run = n * d; H = b.H
    for i in range(n if not k.far else 1):
        if k.far: k.quad((-run / 2, w, 0), (-run / 2, 0, 0), (run / 2, 0, ZK), (run / 2, w, ZK), CUT, (.9,) * 3); break
        x = -run / 2 + i * d; z = (i + 1) * r; f = k.rnd(.95, 1.03); k.quad((x, w, z - r), (x, 0, z - r), (x, 0, z), (x, w, z), CUT, (.74,) * 3); k.quad((x, 0, z), (x + d, 0, z), (x + d, w, z), (x, w, z), CUT, (f,) * 3)
    for i in range(n): x = -run / 2 + i * d; z = (i + 1) * r; H.quad((x, w, z - r), (x, 0, z - r), (x, 0, z), (x, w, z)); H.quad((x, 0, z), (x + d, 0, z), (x + d, w, z), (x, w, z))
    e = run / 2; xe = e + 1.5; k.quad((e, 0, ZK), (xe, 0, ZK), (xe, w, ZK), (e, w, ZK), PAVE); H.quad((e, 0, ZK), (xe, 0, ZK), (xe, w, ZK), (e, w, ZK)); t = .3; rail = .85
    P = [(-e - .2, -1), (xe + t, -1), (xe + t, ZK + rail), (e - .1, ZK + rail), (-e + .1, rail + r), (-e - .2, rail + r)]; m_ = lambda L: [(-x, z) for x, z in L][::-1]; between(k, (0, w + t, 0), (-1, 0, 0), m_(P[:2]), m_(P[2:][::-1]), WALL); q = [(-e, r), (e, ZK), (xe, ZK), (xe, ZK + rail), (e - .1, ZK + rail), (-e + .1, rail + r)]; between(k, (0, w, 0), (1, 0, 0), [(-e - .2, -1), (-e - .001, -1), (-e, 0), (e, ZK), (xe, ZK)], [(-e - .2, rail + r)] + q[3:][::-1], WALL, (.9,) * 3)
    between(k, (0, 0, 0), (1, 0, 0), [(-e, -1), (xe + t, -1)], [(-e, r), (e - d, ZK), (xe + t, ZK)], WALL, (.8,) * 3); k.quad((-e, w, -1), (-e, 0, -1), (-e, 0, 0), (-e, w, 0), CUT, (.7,) * 3)          # its back against the wall
    for (xa, za), (xc, zc) in zip([P[5], P[4], P[3]], [P[4], P[3], P[2]]): [k.quad((xc, y0, zc - .04), (xa, y0, za - .04), (xa, y1, za - .04), (xc, y1, zc - .04), CUT, (.6,) * 3) for y0, y1 in ((w - .05, w), (w + t, w + t + .05))]; k.quad((xa, w - .05, za + .1), (xc, w - .05, zc + .1), (xc, w + t + .05, zc + .1), (xa, w + t + .05, za + .1), CUT); k.quad((xc, w + t + .05, zc - .04), (xa, w + t + .05, za - .04), (xa, w + t + .05, za + .1), (xc, w + t + .05, zc + .1), CUT, (.9,) * 3); k.quad((xa, w - .05, za - .04), (xc, w - .05, zc - .04), (xc, w - .05, zc + .1), (xa, w - .05, za + .1), CUT, (.8,) * 3)
    k.quad((-e - .2, w + t, -1), (-e - .2, w, -1), (-e - .2, w, rail + r + .1), (-e - .2, w + t, rail + r + .1), CUT); k.quad((xe + t, 0, -1), (xe + t, w + t, -1), (xe + t, w + t, ZK), (xe + t, 0, ZK), WALL); k.box((xe + t / 2, (w + t) / 2, ZK + rail / 2), (t, w + t, rail), WALL, skip="z"); k.box((xe + t / 2, (w + t) / 2, ZK + rail + .05), (t + .1, w + t + .1, .12), CUT)
    a = 1.45; zr = lambda x: max(r, min(ZK, (x + e) / run * ZK)) + a
    for xa, xc in ((-e - .2, e), (e, xe + t)):
        for y, s in ((w, 1), (w + t, -1)): q = [(xa, y, -1), (xc, y, -1), (xc, y, zr(xc) if xc <= e else ZK + 1.2), (xa, y, zr(xa) if xa < e else ZK + 1.2)]; H.quad(*(q if s > 0 else q[::-1]))
        H.quad((xa, w, zr(xa)), (xc, w, zr(xc)), (xc, w + t, zr(xc)), (xa, w + t, zr(xa)))
    H.box(xe, 0, -1, xe + t, w + t, ZK + 1.2); H.quad((-e - .2, w + t, -1), (-e - .2, w, -1), (-e - .2, w, r + a), (-e - .2, w + t, r + a)); H.wall((xe, -.02), (-e, -.02), -1, 0)
    b.room("walk", ZK, 2, e + .1, xe - .1, .05, w - .05); b.tell("gates", -e - 1.0, 1.2, 0, w=1.35, h=2.4); b.save(run + 1.8, w + t, 8.5, {"role": "wall stair", "walk": ZK, "top": [round(e, 2), round(xe, 2)]})
def stairs_(form, name, w=4.5, run=4.4, rise=1.8):
    """broad stone steps between two terraces, foot at y 0, climbing to +y"""
    b = B(name, 6, form, seed=9); b.k.lowest = -2.2; flight(b, w - .8, run, 0, rise, math.ceil(rise / .235), side=.4, down=1.6, rail=.5); b.save(w, run, rise + .6, {"role": "stair", "rise": rise, "in": False})
def retaining(form, name, L=3.0, rise=1.8):
    """the wall under a terrace, L metres, its parapet over the upper level; face to -y"""
    b = B(name, 6, form, seed=round(L * 7)); t_ = rise + .65; k = b.k; k.lowest = -1.2; h = L / 2; k.quad((-h, -.26, -1), (h, -.26, -1), (h, -.26, t_), (-h, -.26, t_), WALL, (.95,) * 3); k.quad((h, .26, -1), (-h, .26, -1), (-h, .26, t_), (h, .26, t_), WALL); n = round(L / 1.0) if not k.far else 1
    for i in range(n): a, c = -h + L * i / n, -h + L * (i + 1) / n; f = k.rnd(.95, 1.04); block(k, a, -.33, t_, c - (.015 if n > 1 else 0), .33, t_ + .15, CUT, (f,) * 3)
    for x, s in ((-h, -1), (h, 1)): q = [(x, .26, -1), (x, -.26, -1), (x, -.26, t_), (x, .26, t_)][::-s]; k.quad(*q, WALL)
    if L > 2 and not k.far: F = Face(k, (-h, -.26), (h, -.26)); k.faces.remove(F); [k.leafs(F.P(L * .3 + k.rnd(-.4, .4), k.rnd(.1, 1.4), .05), F.N, k.rnd(.16, .28), 1, (1, 1.05, .8)) for _ in range(12)]; F.box(L * .7, .45, 0, .26, .26, .1, CUT, (.6,) * 3)
    b.H.box(-h, -.26, -1, h, .26, t_ + .52); b.save(L, .66, t_ + .15, {"role": "retaining wall", "in": False, "rise": rise})
# ---------------------------------------------------------------- the harbour
def qface(b, p, q, z1=0., z0=-8., n_ring=1):
    """a quay wall from p to q as seen from the water: blocks, coping, a dark wet foot, iron rings"""
    k = b.k; F = Face(k, p, q); k.faces.remove(F); L = F.L; o = getattr(k, "blocks_from", -.95); k.blocks_from = -4.2
    k.poly(F.p0, F.U, Z, [(0, z0), (L, z0), (L, -2.7), (0, -2.7)], QUAY, (.52, .56, .46)); k.poly(F.p0, F.U, Z, [(0, -2.7), (L, -2.7), (L, -2.1), (0, -2.1)], QUAY, (.68, .70, .58)); k.poly(F.p0, F.U, Z, [(0, -2.1), (L, -2.1), (L, z1 - .28), (0, z1 - .28)], QUAY); k.blocks_from = o; m = max(1, round(L / 1.2)) if not k.far else 1
    for i in range(m): a, c = L * i / m, L * (i + 1) / m; f = k.rnd(.94, 1.04); g = 0 if k.far else .012; k.quad(F.P(a + g, z1 - .3, .12), F.P(c - g, z1 - .3, .12), F.P(c - g, z1 + .06, .12), F.P(a + g, z1 + .06, .12), CUT, (f * .88,) * 3); k.quad(F.P(a + g, z1 + .06, .12), F.P(c - g, z1 + .06, .12), F.P(c - g, z1 + .06, -.62), F.P(a + g, z1 + .06, -.62), CUT, (f,) * 3)
    k.quad(F.P(0, z1 - .3, 0), F.P(L, z1 - .3, 0), F.P(L, z1 - .3, .12), F.P(0, z1 - .3, .12), CUT, (.55,) * 3); k.quad(F.P(L, z1 + .03, -.62), F.P(0, z1 + .03, -.62), F.P(0, z1 + .06, -.62), F.P(L, z1 + .06, -.62), CUT, (.8,) * 3)
    if not k.far:
        for i in range(n_ring): u = L * (i + .5) / n_ring + .7; c = F.P(u, z1 - 1.1, .16); R9 = [c + F.U * (.16 * math.cos(t)) + Z * (.16 * math.sin(t)) for t in [6.2832 * j / 8 for j in range(8)]]; [k.tube(R9[j], R9[(j + 1) % 8], .025, .025, 4, IRON, (1.2,) * 3, cap=False) for j in range(8)]; F.box(u, z1 - .92, 0, .16, .16, .18, IRON, (1.1,) * 3)
    b.H.wall(p, q, z0, z1 + .04)
    for u, s in ((0, -1), (L, 1)): k.quad(*[F.P(u, a, c) for a, c in ((z0, 0), (z0, -.62), (z1 + .03, -.62), (z1 + .03, 0))][::s], QUAY, (.8,) * 3)
def bollard(b, x, y):
    k = b.k; lathe(k, x, y, .03, [(.24, 0), (.22, .1), (.17, .16), (.16, .5), (.26, .58), (.27, .7), (.18, .8), (0, .82)], 8 if not k.far else 5, IRON, (1.25, 1.2, 1.1)); b.H.box(x - .24, y - .24, 0, x + .24, y + .24, 1.0)
def deck(b, x0, x1, y0, y1): b.k.quad((x0, y0, .035), (x1, y0, .035), (x1, y1, .035), (x0, y1, .035), PAVE); b.H.quad((x0, y0, .035), (x1, y0, .035), (x1, y1, .035), (x0, y1, .035))
def hb(name, form, seed): b = B(name, 6, form, seed=seed); b.k.lowest = -8.2; b.H.k.lowest = -8.2; return b
def quay(form, name, kind="quay"):
    """kind quay: 6 m of quay, edge at y 0, water to -y; face: only the edge; mole: 6 x 6 m with water on both sides"""
    b = hb(name, form, 12)
    if kind != "mole": e_ = 6.3 if kind == "quay" else 1.2; k = b.k; k.quad((3, e_, -8), (-3, e_, -8), (-3, e_, .03), (3, e_, .03), QUAY, (.7,) * 3); k.quad((-3, e_, -8), (-3, .6, -8), (-3, .6, .03), (-3, e_, .03), QUAY, (.7,) * 3); k.quad((3, .6, -8), (3, e_, -8), (3, e_, .03), (3, .6, .03), QUAY, (.7,) * 3)          # closed where the next piece or the earth lies
    if kind == "quay": qface(b, (-3, 0), (3, 0)); deck(b, -3, 3, .6, 6.3); bollard(b, -1.4, .75); b.save(6, 6.3, 8, {"role": "quay", "in": False})
    elif kind == "face": qface(b, (-3, 0), (3, 0)); deck(b, -3, 3, .6, 1.2); b.save(6, 1.2, 8, {"role": "quay face", "in": False})
    else: qface(b, (-3, -3), (3, -3)); qface(b, (3, 3), (-3, 3)); deck(b, -3, 3, -2.4, 2.4); bollard(b, .4, -2.3); bollard(b, -1.8, 2.3); b.save(6, 6, 8, {"role": "mole", "in": False})
def beacon(form, name, metal="dbab4c", dark="a8762c", rail="cf9c40"):
    """a light tower at the end of a mole with a metal crown; z 0 = the deck of the mole; mole to +y"""
    b = hb(name, form, 14); k = b.k; N = 20 if not k.far else 10; k.blocks_from = -4.2; rf = lambda *a, **kw: ring_face(k, *a, n=N, a0=-90 - 180 / N, **kw)
    rf(4.9, -8, 4.75, -2.7, QUAY, (.52, .56, .46)); rf(4.75, -2.7, 4.72, -2.1, QUAY, (.68, .7, .58)); rf(4.72, -2.1, 4.6, .92, QUAY); rf(4.72, .92, 4.72, 1.2, CUT, (.92,) * 3); rf(4.6, .92, 4.72, .92, CUT, (.6,) * 3); rf(4.72, 1.2, 4.0, 1.2, CUT); rf(4.0, 1.2, 2.2, 1.2, PAVE); k.blocks_from = -.95
    rf(2.75, 1.2, 2.6, 2.1, CUT, (.95,) * 3); rf(2.6, 2.1, 2.4, 2.25, CUT); rf(2.4, 2.25, 1.95, 6.5, WALL); rf(2.1, 6.5, 2.1, 6.75, CUT); rf(1.95, 6.5, 2.1, 6.5, CUT, (.6,) * 3); rf(2.1, 6.75, 1.9, 6.85, CUT); rf(1.9, 6.85, 1.8, 8.8, WALL); rf(1.8, 8.8, 2.35, 9.2, CUT, (.72,) * 3); rf(2.35, 9.2, 2.35, 9.45, CUT); rf(2.35, 9.45, 1.0, 9.45, PAVE)
    G = lambda h, u=0: col(h, u)
    if not k.far:
        for i in range(12): p = at(2.25, 30 * i + 15); lathe(k, p.x, p.y, 9.45, [(.05, 0), (.07, .3), (.04, .55)], 5, sw="white", tint=G(rail)); 
        for r0, z0, r1, z1, t in ((2.26, 10.0, 2.26, 10.1, "e0b24e"), (2.26, 10.1, 2.12, 10.1, "f0cc6e"), (2.12, 10.1, 2.12, 10.0, "b98534")): [k.sw([at(r0, -90 + 18 * i, z0), at(r0, -72 + 18 * i, z0), at(r1, -72 + 18 * i, z1), at(r1, -90 + 18 * i, z1)], "white", G(t)) for i in range(20)]
    n = 14 if not k.far else 6; lathe(k, 0, 0, 0, [(1.75, 9.45), (1.8, 9.75), (1.45, 10.0), (1.6, 10.3), (1.45, 10.34), (0, 10.2)], n, sw="white", tint=G(metal))
    for i in range(8): p, q = at(1.5, 45 * i + 22.5, 10.3), at(1.45, 45 * i + 22.5, 11.45); k.tube(p, q, .1, .09, 5 if not k.far else 3, SWATCH, G(metal), cap=False, sw="white")
    lathe(k, 0, 0, 0, [(1.6, 11.35), (1.85, 11.42), (1.85, 11.6), (1.72, 11.75), (1.78, 12.15), (1.5, 12.75), (.95, 13.2), (.42, 13.5), (.2, 13.7), (.32, 13.85), (.3, 14.0), (.1, 14.2), (0, 14.75)], n + 2, sw="white", tint=G(metal, 0)); lathe(k, 0, 0, 0, [(0, 11.75), (1.6, 11.37)], n, sw="white", tint=G(dark))
    flame(k, 0, 0, 10.25, 1.7) if not k.far else k.box((0, 0, 11.0), (.5, .5, .9), SWATCH, sw="glow"); b.light("light_fire", 0, 0, 11.0)
    F = Face(k, (-.75, 2.62), (.75, 2.62)); F = Face(k, (.75, 2.62), (-.75, 2.62)); k.faces.clear(); 
    if not k.far: k.box((0, 2.42, 2.3), (1.0, .4, 2.2), PLANK, (1.1,) * 3); surround(F, .75, 1.2, 1.0, 2.35, wide=.26, deep=.12, rise=.35); k.box((0, 2.62, 3.75), (1.7, .5, .2), CUT)
    for a, z in ((-90, 4.6), (30, 5.6), (150, 3.6)): p = at(2.2 - (z - 2.25) * .1, a, z); k.box(p, (.32, .22, .95), SWATCH, (1,) * 3, Matrix.Rotation(A0(a + 90), 3, "Z"), sw="night") if not k.far else None
    with b.at(0, 5.55, 0): pass
    M = k.M
    with b.at(0, 6.1, 0, 180): flight(b, 2.2, 1.6, 0, 1.2, 5, side=.3, both=(), down=.5)
    H = b.H; [H.quad(at(4.72, 18 * i, -8), at(4.72, 18 * i + 18, -8), at(4.72, 18 * i + 18, 1.2), at(4.72, 18 * i, 1.2)) for i in range(20)]; [H.k.raw([V((0, 0, 1.2)), at(4.72, 18 * i, 1.2), at(4.72, 18 * i + 18, 1.2)], ASH, [(0, 0)] * 3) for i in range(20)]; [H.quad(at(2.7, 30 * i, 1.2), at(2.7, 30 * i + 30, 1.2), at(2.2, 30 * i + 30, 9.4), at(2.2, 30 * i, 9.4)) for i in range(12)]
    b.save(9.6, 9.6, 14.7, {"role": "beacon", "in": False, "fire": [0, 0, 10.9]})
def rowboat(form, name):
    import props
    b = B(name, 6, form, seed=15); props.boat(b, 0, 0, 0, 4.2); b.save(4.2, 1.5, .8, {"role": "boat", "in": False, "axes": "bow to +-x, z 0 = keel"})
def jetty(form, name, L=9.0, W=2.7):
    """from the quay's edge (y 0) out to -y; deck level with the quay"""
    b = B(name, 6, form, seed=31); k = b.k; k.lowest = -8.2; b.H.k.lowest = -8.2; n = round(L / .30) if not k.far else 1
    for i in range(n): y = -L * (i + .5) / n; k.box((k.rnd(-.04, .04) if n > 1 else 0, y, -.03), (W + (k.rnd(-.06, .08) if n > 1 else 0), L / n - (.025 if n > 1 else 0), .09), PLANK, (k.rnd(.88, 1.1),) * 3 if n > 1 else (1.0, .93, .82))
    for x in (-W / 2 + .2, W / 2 - .2): k.box((x, -L / 2, -.22), (.2, L, .28), BEAM, (1.0, .93, .82))
    m = round(L / 2.2)
    for i in range(m + 1):
        y = -.35 - (L - .6) * i / m; k.box((0, y, -.45), (W + .5, .22, .24), BEAM, (1.0, .93, .82))
        for s in (-1, 1):
            top = .95 if i in (1, m) or (i + (s > 0)) % 2 else .12; k.tube((s * (W / 2 + .08), y, -6.5), (s * (W / 2 + .08), y, top), .16, .14, 8 if not k.far else 5, BEAM, (.95, .88, .78))
            if not k.far and top > .5: lathe(k, s * (W / 2 + .08), y, .54, [(.185, 0), (.2, .05), (.185, .1)], 8, sw="crust")
            b.H.box(s * (W / 2 + .08) - .16, y - .16, -3, s * (W / 2 + .08) + .16, y + .16, 1.1 if top > .5 else .1)
        if i < m and not k.far: y2 = -.35 - (L - .6) * (i + 1) / m; [k.beam((s * (W / 2 - .02), y, -.6), (s * (W / 2 - .02), y2, -2.6), .12, .1, (1, 0, 0), BEAM, (.8, .74, .66)) for s in (-1, 1)]
    b.H.box(-W / 2 - .1, -L, -.3, W / 2 + .1, .05, .02); b.save(W, L, 1, {"role": "jetty", "in": False})
U3, D3 = (0, .12, .24), (.24, .12, 0)
KINDS = {"wall6": lambda f, n: wall(f, n, 6, seed=21), "wall6b": lambda f, n: wall(f, n, 6, but=True, seed=22), "wall3": lambda f, n: wall(f, n, 3, seed=23), "wall_stairhead": lambda f, n: wall(f, n, 4.5, (0, 0, 0), seed=26, gap=1), "tower": tower_piece, "tower_corner": lambda f, n: tower_piece(f, n, True), "gate": gate, "watergate": watergate, "wallstair": wallstair,
         "stairs": stairs_, "terrace3": retaining, "terrace1": lambda f, n: retaining(f, n, 1.5), "quay6": quay, "quayface6": lambda f, n: quay(f, n, "face"), "mole6": lambda f, n: quay(f, n, "mole"), "beacon": beacon, "jetty": jetty, "rowboat": rowboat}
