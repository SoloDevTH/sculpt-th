"""python go.py [KIND ..] [--walk] [--studio] [--out NAME.jpg]        run in the work folder.   python go.py --run layout.py ..  = a script of your own with the kit on its path (from place import metres, from light import flat).  One call = build, check, ONE picture (OUT/look.jpg) with the drawing at the left.
pieces.json there: {"h1": {"script": "homes.py", "ref": "town.png@x0,y0,x1,y1", "cam": "ex,ey,ez,tx,ty,tz,fov", "in": ["ex,ey,ez,tx,ty,tz,fov", ..]}, ..}      cam as fit.py prints it (glb axes), left out = from the front, a little from the left and above; "in" = views into the rooms (OUT/KIND_in.glb); no "ref" = no drawing
build : old files away, script.py KIND, all kinds side by side, errors in short.  A kind that fails stops no other: it is a RED field in the picture with its error, never an old picture; exit 1.   leak: faces seen from behind.   The colours are those of the light in lib/light.py, the same as in town.py.
--walk, --studio: a project's own checks out of sculpt.json ({"walk": "command with {glb}", "studio": "command with {glb} {cam} {out}"}); without that file they are left out with a word."""
import sys, os, re, json, subprocess, shlex, time, textwrap
from concurrent.futures import ProcessPoolExecutor
import warnings; warnings.filterwarnings("ignore")
K = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [K, K + "/lib"]; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); WALK = {}; import cfg, render, leak
from PIL import Image, ImageDraw
sys.stdout.reconfigure(line_buffering=True); a = sys.argv[1:]; walk, studio = "--walk" in a, "--studio" in a; name = a[a.index("--out") + 1] if "--out" in a else "look.jpg"; kinds = [v for i, v in enumerate(a) if not v.startswith("--") and (i == 0 or a[i - 1] != "--out")]
if __name__ == "__main__" and a[:1] == ["--run"] and a[1:]: sys.exit(subprocess.run([sys.executable, *a[1:]], env={**os.environ, "SCULPT_LIB": K + "/lib", "PYTHONPATH": os.pathsep.join([K, K + "/lib"])}).returncode)
P = json.load(open("pieces.json", encoding="utf8")) if os.path.exists("pieces.json") else __name__ == "__main__" and sys.exit(print(__doc__ + "\n\nno pieces.json in " + os.getcwd()) or 2) or {}; kinds = kinds or list(P); O = cfg.OUT.replace("\\", "/"); t0 = time.time(); BIG = 620
def ref(s): f, _, r = s.partition("@"); f = f if os.path.exists(f) else os.path.join(cfg.SET, f); im = Image.open(f).convert("RGB"); return im.crop([int(v) for v in r.split(",")]) if r else im
for _k, _p in P.items():
    _f = _p.get("ref", "").partition("@")[0]
    if _f and not os.path.exists(_f) and not os.path.exists(os.path.join(cfg.SET, _f)): del _p["ref"]; __name__ == "__main__" and print("%s: no drawing at %s" % (_k, _f))
def views(k):
    p = P[k]; L = []
    if p.get("cam") or p.get("ref") or not p.get("in"): r = ref(p["ref"]) if p.get("ref") else None; w, h = r.size if r else (4, 3); L.append(("", p.get("cam"), (round(BIG * w / h), BIG) if w <= h * 1.6 else (1000, round(1000 * h / w))))
    return L + [("_in", c, (760, BIG)) for c in p.get("in", [])]
def shoot(q, g, v, W, H):
    S = render.Scene(); S.add(g); inside = g.endswith("_in.glb"); v = v or render.frame(S.world()[1], W=W, H=H); S.shot(v, W, H, ss=1.4, ground=(-.02, P0.get("ground", "8f8a63")), **(dict(shadows=False, sun_e=.35, amb=2.6) if inside else {})).save(q); return v
P0 = {}; ENV = {**os.environ, "SCULPT_LIB": K + "/lib", "PYTHONPATH": os.pathsep.join([K, K + "/lib"] + [v for v in [os.environ.get("PYTHONPATH")] if v])}          # a script of your own finds the kit, place.py and landkit
SAYS = re.compile(r"error|exception|traceback|fail|cut off|open hole|warning|not found|missing|no such|cannot|denied|killed", re.I)
def one(k):
    """builds and looks at one kind; whatever breaks is told in its line -> kind, words, pictures"""
    try: return build(k)
    except Exception as e: return k, "BUILD FAILED: %s: %s" % (type(e).__name__, str(e)[:400]), []
def build(k):
    f = [O + "/" + k + s for s in (".glb", "_in.glb", "_far.glb", "_hull.glb", ".json")]
    for q in f: os.path.exists(q) and os.remove(q)
    r = subprocess.run([sys.executable, P[k]["script"], k], env=ENV, capture_output=True, text=True, encoding="utf8", errors="replace"); o = (r.stdout + r.stderr).splitlines(); err = [l.strip()[:300] for l in o if SAYS.search(l) and not re.match(r"\s*(Traceback|raise |File )", l)][-3:]
    if r.returncode or not os.path.exists(f[0]): return k, "BUILD FAILED: " + ("exit %d: " % r.returncode if r.returncode else "") + (" | ".join(err or [l.strip() for l in o[-4:]])[:600] or "no file written: %s knows no kind \"%s\"?" % (P[k]["script"], k)), []
    T = [(l.split()[1][len(k):-4].strip("_") or "near") + " " + l.split()[2] for l in o if l.startswith("[kit]") and l.endswith("triangles")]; s, at = leak.leaks(f[0]); say = "%s%s%s" % (", ".join(T), "   " + " | ".join(err) if err else "", "   LEAK %.1f %% near x %.1f y %.1f z %.1f" % (s, *at) if s >= .2 else "")
    pics = []
    for i, (suf, c, (W, H)) in enumerate(views(k)):
        v = [float(x) for x in c.replace("--cam", "").split(",")] if c else None; q = "%s/_%s%s%d.png" % (O, k, suf, i); g = O + "/" + k + suf + ".glb"; g = g if os.path.exists(g) else f[0]; pics.append((q, g, v, W, H)); os.path.exists(q) and os.remove(q)
        P0.clear(); P0.update(P[k]); v = shoot(q, g, v, W, H); pics[-1] = (q, g, v, W, H)
    return k, say, pics
def red(k, words):
    """what stands in the picture in place of a piece that was not built"""
    i = Image.new("RGB", (620, 300), (150, 20, 20)); ImageDraw.Draw(i).text((14, 30), "\n".join(["NOT BUILT: " + k, ""] + textwrap.wrap(words, 92)[:16]), fill=(255, 235, 225)); return i
def sheet(todo, pics, lost={}):
    rows = []; top = 0
    for k in todo:
        L = ([ref(P[k]["ref"])] if P[k].get("ref") else []) + ([red(k, lost[k])] if k in lost else [Image.open(q[0]).convert("RGB") for q in pics[k] if os.path.exists(q[0])])
        if not L: continue
        h = min(620, 1200 / sum(i.width / i.height for i in L)); L = [i.resize((max(1, round(i.width / i.height * h)), round(h)), Image.LANCZOS) for i in L]; r = Image.new("RGB", (1200, round(h) + 4), (20, 20, 20)); x = 0
        for i in L: r.paste(i, (x, 0)); x += i.width + 4
        if P[k].get("ref") and len(L) > 1 and k not in lost: print("  %s in the picture: drawing 0,%d,%d,%d   ours %d,%d,%d,%d   (x,y,w,h for palette.py %s/%s twice)" % (k, top, L[0].width, r.height, L[0].width + 4, top, L[1].width, r.height, O, name))
        top += r.height
        ImageDraw.Draw(r).text((4, 2), k, fill=(255, 60, 60)); rows.append(r)
    if len(rows) > 3:          # many kinds: a grid, never a strip of thousands of pixels
        c = 2 if len(rows) <= 6 else 3; w = 1200 // c; rows = [r.resize((w, max(1, round(r.height * w / 1200)))) for r in rows]; H = [0] * c; put = []
        for r in rows: i = H.index(min(H)); put.append((i * w, H[i], r)); H[i] += r.height
        o = Image.new("RGB", (1200, max(H))); [o.paste(r, (x, y)) for x, y, r in put]; rows = [o]; print("  (a grid: the places above hold only for three kinds or fewer)")
    if rows:
        o = Image.new("RGB", (1200, sum(r.height for r in rows))); y = 0
        for r in rows: o.paste(r, (0, y)); y += r.height
        o.save(O + "/" + name, quality=84); print("look at ONE picture: %s/%s  (%d x %d, about %d tokens; drawing left)   %.0f s" % (O, name, o.width, o.height, o.width * o.height / 750, time.time() - t0))
if __name__ == "__main__":
    import contract
    bad = [k for k in kinds if k not in P]
    if bad: contract.wrong("not in pieces.json: " + ", ".join(bad))
    os.makedirs(O, exist_ok=True)
    os.path.exists(O + "/" + name) and os.remove(O + "/" + name)      # never an old picture after a failed build
    jobs = min(int(os.environ.get("JOBS", 2)), len(kinds))
    if jobs < 2: R = [one(k) for k in kinds]
    else:
        with ProcessPoolExecutor(jobs) as ex: R = list(ex.map(one, kinds))
    for k, s, _ in R: print("%-18s %s" % (k, s))
    todo = [k for k, s, _ in R if not s.startswith("BUILD")]; pics = {k: p for k, _, p in R}; hook, home = cfg.project()
    for word, on in (("walk", walk), ("studio", studio)):
        if not on: continue
        if not hook.get(word): print("--%s: no command for it in sculpt.json, left out" % word); continue
        for k in todo:
            for q, g, v, W, H in pics[k] if word == "studio" else [(None, O + "/" + k + ".glb", None, 0, 0)]:
                c = [w.format(glb=g, cam=",".join("%.3f" % x for x in v) if v else "", out=q or "") for w in shlex.split(hook[word])]; r = subprocess.run(c, cwd=home, capture_output=True, text=True, encoding="utf8", errors="replace"); WALK["bad"] = WALK.get("bad") or r.returncode; print("%s %s: %s  %s" % (word, k, "done" if r.returncode == 0 else "NOT RIGHT (exit %d)" % r.returncode, " | ".join((r.stdout + r.stderr).strip().splitlines()[-3:])[:400]))
    sheet(kinds, pics, {k: s for k, s, _ in R if k not in todo}); len(todo) < len(kinds) and print("NOT BUILT: " + " ".join(k for k in kinds if k not in todo))
    sys.exit(any(s.startswith("BUILD") or "LEAK" in s for _, s, _ in R) or bool(WALK.get("bad")))
