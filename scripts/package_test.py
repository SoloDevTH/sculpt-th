"""python package_test.py [--quick]      is the package itself whole?  Run it after every change of a page or script; under a minute (--quick: without calling the scripts).   exit 1 with the list of faults.
pages: every script and page named in ../*.md and README.md is there, `x.py word` is a word x.py knows, every link works; SKILL.md has name and description (at most 1024 characters)
files: no path of one computer, no private names (the words to forbid: one a line in a file named by the variable FORBIDDEN, which stays outside the package), under 3 MB, no caches, plain letters only in what is printed; files of one name in two places are the same, version numbers agree
calls: every command answers a call without arguments with its text and exit 2, never with a traceback; every module of lib can be loaded"""
import sys, os, re, ast, glob, subprocess, tempfile, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); OUTER = os.path.exists(os.path.join(TOP, "SKILL.md")); NO_CALL = ("contract.py", "doctor.py", "selftest.py", "package_test.py", "api.py")
def files():
    r = TOP if OUTER else HERE; return [os.path.join(d, f) for d, _, F in os.walk(r) for f in F if "__pycache__" not in d and os.sep + "." not in d[len(r):]]
def rd(f): return open(f, encoding="utf8", errors="replace").read()
rel = lambda f: os.path.relpath(f, TOP if OUTER else HERE).replace("\\", "/")
def pages(bad):
    M = [f for f in files() if f.endswith(".md")]; have = {os.path.basename(f) for f in files()}; docs = {os.path.basename(f): ast.get_docstring(ast.parse(rd(f))) or "" for f in files() if f.endswith(".py")}
    for f in M:
        s = rd(f); n = rel(f)
        for w in sorted(set(re.findall(r"(?<![\w*])(?:[\w.-]+/)*([\w-]+\.(?:py|md))\b", s))):
            if w not in have and w not in ("sculpt-project.md", "CLAUDE.md", "STATE.md"): bad.append("%s names %s, which is not there" % (n, w))
        for t in re.findall(r"`[^`]*?([\w-]+\.py) +([a-z]+)\b[^`]*`", s):
            if t[0] in docs and t[0] not in ("api.py", "homes.py", "layout.py", "palette.py", "pair.py") and not re.search(r"\b%s\b" % t[1], docs[t[0]]) and not os.path.exists(os.path.join(HERE, "demo", t[1])): bad.append("%s: `%s %s`: %s knows no such word" % (n, *t, t[0]))
        for l in re.findall(r"\]\(([^)\s]+)\)", s):
            if not re.match(r"[a-z]+:|#", l) and not os.path.exists(os.path.join(os.path.dirname(f), l.split("#")[0])): bad.append("%s: link to %s leads nowhere" % (n, l))
    if OUTER:
        s = rd(os.path.join(TOP, "SKILL.md")); m = re.match(r"---\n(.*?)\n---", s, re.S); h = dict(re.findall(r"^(\w[\w-]*):\s*(.*)$", m.group(1), re.M)) if m else {}; d = h.get("description", "")
        if not h.get("name"): bad.append("SKILL.md: no name in its head")
        if not 1 <= len(d) <= 1024: bad.append("SKILL.md: description of %d characters (1 to 1024)" % len(d))
def content(bad):
    words = []; p = os.environ.get("FORBIDDEN"); words += [re.escape(w.strip()) for w in rd(p).splitlines() if w.strip()] if p else []
    ab = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]\w[\w .-]*[\\/]|/(?:home|Users|mnt|root|cygdrive|[a-z]/Users)/\w"); size = 0; same = {}; ver = {}
    for f in files():
        n = rel(f); b = open(f, "rb").read(); size += len(b); same.setdefault(os.path.basename(f), set()).add(hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest())
        if not f.endswith((".py", ".md", ".json", ".txt", ".yml", ".toml")): continue
        s = b.decode("utf8", "replace")
        for i, l in enumerate(s.split("\n"), 1):
            for w in words:
                if re.search(w, l, re.I): bad.append("%s:%d holds a private name (%s)" % (n, i, w))
            if ab.search(l): bad.append("%s:%d holds an absolute path: %s" % (n, i, ab.search(l).group(0) + l[ab.search(l).end():][:24]))
        if f.endswith(".py") and any(ord(c) > 127 for c in s): bad.append("%s holds letters some consoles cannot print" % n)
        for v in re.findall(r"^[\"']?version[\"']?\s*[:=]\s*[\"']?(\d+(?:\.\d+)+)", s, re.M | re.I): ver.setdefault(v, []).append(n)
    bad += ["%s stands in %d places and differs" % (n, len(h)) for n, h in same.items() if len(h) > 1 and n not in ("README.md", "__init__.py")]
    if len(ver) > 1: bad.append("versions differ: " + ", ".join("%s in %s" % (v, "/".join(n)) for v, n in ver.items()))
    if size > 3e6: bad.append("%.1f MB: over 3" % (size / 1e6))
def calls(bad):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "OPENBLAS_NUM_THREADS": "1"}; [env.pop(k, None) for k in ("KIT_SET", "PYTHONPATH")]
    with tempfile.TemporaryDirectory() as d:
        for f in sorted(glob.glob(HERE + "/*.py")) + [HERE + "/figure/fig.py"]:
            if os.path.basename(f) in NO_CALL: continue
            r = subprocess.run([sys.executable, f], cwd=d, env=env, capture_output=True, text=True, encoding="utf8", errors="replace"); o = r.stdout + r.stderr; n = os.path.basename(f)
            if "Traceback" in o: bad.append("%s without arguments: traceback (%s)" % (n, o.strip().splitlines()[-1][:120]))
            elif r.returncode != 2 or len(o) < 60: bad.append("%s without arguments: exit %d, %d letters (wanted: its text and exit 2)" % (n, r.returncode, len(o)))
        if os.listdir(d): bad.append("a call without arguments leaves files behind: " + ", ".join(os.listdir(d)))
        m = [os.path.basename(f)[:-3] for f in sorted(glob.glob(HERE + "/lib/*.py"))]; r = subprocess.run([sys.executable, "-c", "import sys, importlib; sys.path[:0] = [%r, %r]\nfor m in %r:\n    try: importlib.import_module(m)\n    except Exception as e: print(m, type(e).__name__, e)" % (HERE + "/lib", HERE, m)], cwd=d, env=env, capture_output=True, text=True); bad += ["lib/%s cannot be loaded" % l for l in r.stdout.splitlines()] + (["lib: " + r.stderr[-200:]] if r.returncode else [])
if __name__ == "__main__":
    import contract; bad = []; a = sys.argv[1:]
    if [v for v in a if v != "--quick"]: contract.wrong(__doc__)
    pages(bad); content(bad); "--quick" in a or calls(bad); print("PACKAGE: %s" % ("PASS   (%d files)" % len(files()) if not bad else "%d faults\n- " % len(bad) + "\n- ".join(bad))); sys.exit(bool(bad))
