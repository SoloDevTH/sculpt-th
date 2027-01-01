"""python verdict.py add FILE PICTURE passed|refused|unclear "what was said, word for word" [--what NAME] [--marks "place 1.1, colour 78"] [--by WHO]
python verdict.py list FILE [WORD]        python verdict.py state FILE PICTURE        python verdict.py gates FILE
The word of whoever ordered the work, bound to the exact picture (sha256): a changed picture is NOT JUDGED again.  FILE = verdicts.jsonl of the project, one line each, only added to.
Only what the person really said goes in; never a mark, a guess or another machine's opinion.  gates: how often each mark agreed with the person (marks are read from --marks as "name number")."""
import sys, json, hashlib, os, re, time
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def read(f): return [json.loads(l) for l in open(f, encoding="utf8") if l.strip()] if os.path.exists(f) else []
def main(a):
    if len(a) < 2 or a[0] not in ("add", "list", "state", "gates"): sys.exit(print(__doc__) or 2)
    f = a[1]; R = read(f)
    if a[0] == "add":
        o = {}; b = a[2:]
        for k in ("what", "marks", "by"):
            if "--" + k in b: i = b.index("--" + k); o[k] = b[i + 1]; del b[i:i + 2]
        if len(b) != 3 or b[1] not in ("passed", "refused", "unclear") or not b[2].strip(): sys.exit(print(__doc__) or 2)
        p = b[0]; r = {"when": time.strftime("%Y-%m-%d %H:%M"), "picture": os.path.abspath(p).replace("\\", "/"), "sha": sha(p) if os.path.exists(p) else None, "verdict": b[1], "said": b[2], **o}
        with open(f, "a", encoding="utf8", newline="\n") as h: h.write(json.dumps(r, ensure_ascii=False) + "\n")
        print("written, line %d%s" % (len(R) + 1, "" if r["sha"] else "   (the picture is not there: words only)"))
    elif a[0] == "state":
        s = sha(a[2]); q = [r for r in R if r.get("sha") == s]; print("%s: %s" % (q[-1]["verdict"].upper(), q[-1]["said"]) if q else "NOT JUDGED (this exact picture)"); sys.exit(0 if q and q[-1]["verdict"] == "passed" else 1)
    elif a[0] == "list":
        for r in R:
            if len(a) < 3 or a[2].lower() in json.dumps(r, ensure_ascii=False).lower(): print("%s  %-8s %-24s %s%s" % (r["when"], r["verdict"], r.get("what", "")[:24], r["said"][:140], "   [%s]" % r["marks"] if r.get("marks") else ""))
    else:
        M = {}
        for r in R:
            for n, v in re.findall(r"([A-Za-z][A-Za-z ]*?)\s+(-?\d+(?:\.\d+)?)", r.get("marks", "")): r["verdict"] != "unclear" and M.setdefault(n.strip().lower(), []).append((float(v), r["verdict"] == "passed"))
        for n, L in sorted(M.items(), key=lambda t: -len(t[1])):
            p, q = [v for v, g in L if g], [v for v, g in L if not g]; s = "%-22s passed %s   refused %s" % (n, sorted(p) or "-", sorted(q) or "-")
            if p and q: au = sum((x > y) + .5 * (x == y) for x in p for y in q) / len(p) / len(q); s += "   higher when passed in %d %% of the pairs%s" % (100 * au, "  <- SAYS NOTHING, only a warning" if .3 < au < .7 else "")
            print(s)
        print("%d verdicts, %d passed, %d refused; under about 10 of each this is a hint, no rule" % (len(R), sum(r["verdict"] == "passed" for r in R), sum(r["verdict"] == "refused" for r in R)))
if __name__ == "__main__":
    import contract
    sys.stdout.reconfigure(encoding="utf8"); main(sys.argv[1:])
