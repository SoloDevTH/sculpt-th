"""python selftest.py [--keep]      runs the whole package on the demo town in a temporary folder (2 to 4 minutes, two processes) and says PASS or what failed.  --keep leaves the folder, with drawing.png and out/view_town.png"""
import sys, os, shutil, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = tempfile.mkdtemp(prefix="sculpt_"); D = os.path.join(W, "drawn"); bad = []; t0 = time.time()
E = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "KIT_SET")}; E.update(OPENBLAS_NUM_THREADS="1", SCULPT_LIB=os.path.join(H, "lib"), PYTHONIOENCODING="utf8")
def run(name, script, *a, at=W, want=0):
    t = time.time(); r = subprocess.run([sys.executable, script if os.path.exists(os.path.join(at, script)) else os.path.join(H, script), *a], cwd=at, env=E, capture_output=True, text=True, encoding="utf8", errors="replace"); o = (r.stdout + r.stderr).strip(); ok = r.returncode == want and "BUILD FAILED" not in o
    print("%-4s %-34s %4.0f s  %s" % ("ok" if ok else "BAD", name, time.time() - t, "" if ok else o[-500:]), flush=True); ok or bad.append(name); return o
for f in ("form.py", "homes.py", "layout.py"): shutil.copy(os.path.join(H, "demo", f), W)
os.makedirs(D); shutil.copy(os.path.join(W, "form.py"), D)
run("pictures of materials", "lib/atlas.py", "town")
r = subprocess.run([sys.executable, "homes.py"], cwd=W, env=E, capture_output=True, text=True); K = (r.stdout + r.stderr).split("kinds: ")[1].split()
def piece(k): r = subprocess.run([sys.executable, "homes.py", k], cwd=W, env=E, capture_output=True, text=True, errors="replace"); return None if r.returncode == 0 else k + ": " + r.stderr[-300:]
with ThreadPoolExecutor(2) as ex: no = [v for v in ex.map(piece, K) if v]
print("%-4s %d pieces  %s" % ("BAD" if no else "ok", len(K), " | ".join(no)), flush=True); no and bad.append("pieces")
run("what the drawing shows", "layout.py", D); shutil.copytree(os.path.join(W, "out"), os.path.join(D, "out"))
run("cliff", "cut.py", D); run("ground", "ground.py", D); run("the drawing", "town.py", D); shutil.copy(os.path.join(D, "out", "view_town.png"), os.path.join(W, "drawing.png"))
run("camera and places off the drawing", "place.py", "fit", "place.json"); run("our layout", "layout.py"); shutil.copytree(os.path.join(D, "out"), os.path.join(W, "out"), dirs_exist_ok=True); [os.remove(os.path.join(W, "out", f)) for f in ("view_town.png", "town.glb")]          # the land is the same: not cut twice
run("our town", "town.py", W)
with ThreadPoolExecutor(2) as ex:
    for q in [ex.submit(run, *a) for a in (("plan check", "place.py", "check", "place.json"), ("boxes", "place.py", "boxes", "place.json"), ("gate: places", "place.py", "gate", "gate.json"), ("colour", "place.py", "colour", "gate.json"), ("design list", "detail.py", "list", "parts.json"), ("design sheet", "detail.py", "sheet", "parts.json"), ("design gate", "detail.py", "gate", "parts.json"), ("walls, doors, ways", "check.py", W), ("leak", "leak.py", "out/h1.glb"), ("one picture", "shot.py", "shot.jpg", "out/h1.glb", "--size", "500x400"), ("names of the builder", "api.py", "tower"))]: q.result()
open(os.path.join(W, "pieces.json"), "w").write('{"h1": {"script": "homes.py", "cam": "-6,6,14,0,3,0,40"}}'); run("a single house", "go.py", "h1")
print(("PASS" if not bad else "FAILED: " + ", ".join(bad)) + "   %.0f s" % (time.time() - t0))
if "--keep" in sys.argv or bad: print(W)
else: shutil.rmtree(W, ignore_errors=True)
sys.exit(bool(bad))
