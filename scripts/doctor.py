"""python doctor.py [FOLDER]      is this computer ready for the package?  Reads only, needs nothing installed.   One line each: OK, WARN (works, with a drawback), MISSING (needed) with the remedy.   exit 1 only when something needed is missing.   FOLDER = where the work will lie (else here)."""
import sys, os, shutil, subprocess, platform, tempfile
def lines(folder):
    """[(state, what, remedy)]"""
    o = []; say = lambda s, w, r="": o.append((s, w, r)); v = sys.version_info; here = os.path.dirname(os.path.abspath(__file__)); pip = '"%s" -m pip install ' % sys.executable
    say(*(("OK", "Python %d.%d.%d on %s" % (*v[:3], platform.system())) if v >= (3, 9) else ("MISSING", "Python %d.%d is too old" % v[:2], "install Python 3.9 or newer from python.org")))
    if sys.maxsize < 2 ** 32: say("WARN", "Python of 32 bit: large towns run out of memory", "install the 64 bit one")
    for name, mod, low in (("numpy", "numpy", (1, 20)), ("Pillow", "PIL", (8, 0))):
        try: m = __import__(mod); n = tuple(int("".join(c for c in p if c.isdigit()) or 0) for p in m.__version__.split(".")[:2]); say(*(("OK", "%s %s" % (name, m.__version__)) if n >= low else ("WARN", "%s %s is old" % (name, m.__version__), pip + "-U " + name)))
        except ImportError: say("MISSING", name, pip + name)
    try: free = shutil.disk_usage(folder).free / 1e9; say(*(("OK", "%.0f GB free" % free) if free > 1 else ("WARN", "only %.1f GB free: a town takes some hundred MB" % free, "make room")))
    except OSError: pass
    e = (sys.stdout.encoding or "").lower().replace("-", ""); say(*(("OK", "console writes UTF-8") if e in ("utf8", "cp65001") else ("WARN", "console writes %s: rare letters come out as ?" % (e or "nothing known"), "set PYTHONIOENCODING=utf8 (Windows also: chcp 65001)")))
    if not os.path.isdir(folder): say("MISSING", "no such folder: " + folder, "make it first")
    elif os.access(folder, os.W_OK): say("OK", "folder can be written: " + folder)
    else: say("MISSING", "folder cannot be written: " + folder, "take a folder of your own")
    for n, p in (("the work folder", folder), ("the package", here)):
        if any(ord(c) > 127 for c in p): say("WARN", "%s has letters outside plain English in its path" % n, "this package copes, some engines and Blender add-ons do not: a plain path is safer")
        if " " in p: say("WARN", "%s has spaces in its path" % n, 'put paths in quotes: python "%s"' % os.path.join(here, "town.py"))
    n = os.cpu_count() or 1; say("OK" if n > 1 else "WARN", "%d processor%s" % (n, "s" if n > 1 else ""), "" if n > 1 else "cutting rock takes twice as long: cut.py --jobs 1")
    f = shutil.which("ffmpeg"); say("OK" if f else "WARN", "ffmpeg" if f else "no ffmpeg (optional): only specks.py --clip wants it", "" if f else "ffmpeg.org")
    found = [(k, w) for k, names in (("Godot", ("godot", "godot4", "Godot")), ("Blender", ("blender",))) for w in [next((shutil.which(x) for x in names if shutil.which(x)), None)] if w]
    if platform.system() == "Darwin": found += [(k, p) for k, p in (("Godot", os.path.join(os.sep, "Applications", "Godot.app")), ("Blender", os.path.join(os.sep, "Applications", "Blender.app"))) if os.path.exists(p) and k not in dict(found)]
    if platform.system() == "Windows":
        b = os.path.join(os.environ.get("ProgramFiles", ""), "Blender Foundation"); os.path.isdir(b) and "Blender" not in dict(found) and found.append(("Blender", b))
    say("OK", "renderers: this package's own" + "".join(", %s (%s)" % q for q in found) + ("" if found else "; no Godot or Blender on the path, none is needed")); return o
if __name__ == "__main__":
    if sys.argv[1:2] and sys.argv[1].startswith("-"): print(__doc__); sys.exit(2)
    try: sys.stdout.reconfigure(errors="replace")
    except AttributeError: pass
    L = lines(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd()))
    for s, w, r in L: print("%-8s %s%s" % (s, w, "   -> " + r if r else ""))
    bad = sum(s == "MISSING" for s, *_ in L); print("ready: python selftest.py proves it (3 to 6 minutes)" if not bad else "%d needed thing%s missing" % (bad, "s" if bad > 1 else "")); sys.exit(bool(bad))
