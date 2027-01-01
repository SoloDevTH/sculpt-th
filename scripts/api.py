"""python api.py [WORD ..]     what the kit can do, in one line each, without opening a file.  No word: the list of names by file; words: signatures and what they say of themselves
python api.py --in FILE-or-FOLDER [.. more] [-- WORD ..]     the same for any other scripts (a town's own scripts): what a file is, its functions with signatures, WITHOUT reading it.  Then `sed -n` only the function you take"""
import ast, glob, os, sys, io
import contract
if sys.argv[1:2] == ["--in"]:
    A = sys.argv[2:]; i = A.index("--") if "--" in A else len(A); W = [w.lower() for w in A[i + 1:]]
    for f in [g for p in A[:i] for g in (sorted(glob.glob(p + "/*.py")) if os.path.isdir(p) else [p])]:
        try: src = open(f, encoding="utf8").read(); T = ast.parse(src)
        except (OSError, SyntaxError) as e: print(f, "not read:", e); continue
        l = src.split("\n"); d = (ast.get_docstring(T) or "").split("\n")[0][:220]; O = []
        for n in T.body:
            for q, own in ([(n, "")] if isinstance(n, ast.FunctionDef) else [(m, n.name + ".") for m in n.body if isinstance(m, ast.FunctionDef)] if isinstance(n, ast.ClassDef) else []):
                c = (ast.get_docstring(q) or "").split("\n")[0] or (l[q.lineno - 1].rsplit("          #", 1)[1].strip() if "          #" in l[q.lineno - 1] else ""); c = c or (l[q.lineno - 2].strip("# ") if l[q.lineno - 2].startswith("#") else "")
                if not W or any(w in (own + q.name + " " + c).lower() for w in W): O.append("  %d  %s%s(%s)  %s" % (q.lineno, own, q.name, ast.unparse(q.args)[:150], c[:130]) if W else own + q.name)
        if O or not W: print("%s  %.0f KB  %s" % (f.replace("\\", "/"), len(src) / 1000, d)); O and print("\n".join(O) if W else "  " + " ".join(O))
    sys.exit()
L = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"); W = [w.lower() for w in sys.argv[1:]]; seen = set()
for f in ("homekit", "townwalls", "yardpieces", "ashlar", "tiledparts", "thatchparts", "roundhouse", "props", "yardkit", "dz", "build", "parts", "extras", "more", "furnish", "inside", "kit", "loft", "carve", "atlas", "paint", "light", "backdrop", "render", "glbio", "tex", "compact"):
    src = open("%s/%s.py" % (L, f), encoding="utf8").read(); T = ast.parse(src); lines = src.split("\n"); N = []
    for n in T.body:
        for d, own in ([(n, "")] if isinstance(n, ast.FunctionDef) else [(m, n.name + ".") for m in n.body if isinstance(m, ast.FunctionDef)] if isinstance(n, ast.ClassDef) else []):
            if d.name.startswith("__") and d.name != "__init__" or (d.name, own) in seen: continue
            seen.add((d.name, own)); doc = (ast.get_docstring(d) or "").split("\n")[0]; ln = lines[d.lineno - 1]; c = ln.split("      #", 1)[1].strip() if "      #" in ln else ""; N.append(own + d.name)
            if W and any(w in (own + d.name).lower() or w == f for w in W): print("%s.py  %s%s(%s)  %s" % (f, own, d.name, ast.unparse(d.args), doc or c))
    C = [n for n in T.body if isinstance(n, ast.Assign) and f in ("kit", "dz", "props")]      # names that are not functions: W_ D_ F0 TINT, cells, swatches
    for n in C:
        name = ast.unparse(n.targets[0])
        if W and any(w in name.lower() for w in W) or not W and name in ("W_", "D_", "TINT") or not W and "PLASTER" in name and "range" in ast.unparse(n.value): print("%s.py  %s = %s" % (f, name, ast.unparse(n.value)[:420]))
    if not W: print("%s.py: %s" % (f, " ".join(N)))
if not W: print("YOUR OWN SHAPES: demo/shapes.py (hall, gate, horse, man; winding, signatures, save).   ANY geometry in an exact seen colour: light.flat(\"#hex\", up=0) -> (cell, tint):  k.quad(a, b, c, d, *flat(\"#8a6a44\")), up=1 for roofs and floors.   Round bodies: loft.loft(k, sections, n)")
