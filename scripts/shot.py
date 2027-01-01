"""python shot.py OUT.jpg MODEL.glb [MORE.glb ..] [--cam ex,ey,ez,tx,ty,tz,fov] [--size 1200x800] [--view yaw,pitch] [options]      a picture of any GLB, without an engine: some seconds to a minute
--cam     glb axes (x right, y up, z to the viewer), upright angle; as fit.py prints it.   Without it the whole model is shown from --view (degrees to the right of the front, degrees from above; -28,20)
--sun az,el   where the sun stands: degrees from the front to the right, over the horizon (-35,50)     --light sun,sky,exposure (1.3,1.3,.68)     --haze a metre (.00012)
--water H   endless water at height H      --ground H,hex   a plain floor (none: 0,8f8a63 for things without land)      --sky horizon,zenith   --sea deep,foam(,shallow)   colours as they shall be SEEN; rivers of ground.py bring their own along (WATER in form.py), --form WORK takes the sea's out of WORK/form.py
--lines .38   darker edges, 0 none     --corner .55   shade in corners     --smooth 1.6   drawn so much larger and made small again      --skip NAME,..   nodes left out"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
def options(a):
    """the light and look out of the command line -> dict for Scene.shot"""
    g = lambda n: a[a.index("--" + n) + 1] if "--" + n in a else None; fl = lambda s: [float(v) for v in s.split(",")]; o = {}
    if g("sun"): o["sun"] = tuple(fl(g("sun")))
    if g("light"): o["sun_e"], o["amb"], o["expo"] = fl(g("light"))
    for n, k in (("haze", "haze"), ("lines", "lines"), ("corner", "corner"), ("smooth", "ss"), ("water", "water")):
        if g(n): o[k] = float(g(n))
    for n in ("sky", "sea"):
        if g(n): o[n] = tuple(g(n).split(","))
    if g("form"):          # the colours of the water out of form.py of a work folder
        import cut, light; W = light.waters(getattr(cut.read_form(os.path.abspath(g("form"))), "WATER", None)); W and "sea" not in o and o.update(sea=(W["deep"], W["foam"], *([W["shallow"]] if "shallow" in W else [])))
    if g("ground") and g("ground") != "none": h, _, c = g("ground").partition(","); o["ground"] = (float(h), c or "8f8a63")
    return o
if __name__ == "__main__":
    import contract
    a = sys.argv[1:]; pos = [v for i, v in enumerate(a) if not v.startswith("--") and (i == 0 or not a[i - 1].startswith("--"))]
    if len(pos) < 2: sys.exit(print(__doc__) or 2)
    import render, time; t = time.time(); g = lambda n, d=None: a[a.index("--" + n) + 1] if "--" + n in a else d; S = render.Scene(); [S.add(f, skip=tuple(filter(None, g("skip", "").split(",")))) for f in pos[1:]]; W, H = map(int, g("size", "1200x800").split("x")); P = S.world()[1]; o = options(a)
    if "ground" not in o and g("ground") != "none" and "water" not in o and P[..., 1].min() > -3 and abs(P[..., 0]).max() < 60: o["ground"] = (0., "8f8a63")
    c = [float(v) for v in g("cam").split(",")] if g("cam") else render.frame(P, *[float(v) for v in g("view", "-28,20").split(",")], W=W, H=H); contract.gone(pos[0]); S.shot(c, W, H, **{"ss": 1.6, **o}).save(pos[0], quality=90); print("%s  %d triangles  --cam %s   %.0f s" % (pos[0], len(P), ",".join("%.2f" % v for v in c), time.time() - t))
