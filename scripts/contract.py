"""What every command of the package keeps to.   exit 0 = good, 1 = made or measured but NOT good, 2 = wrong call (text shown).   Old pictures are taken away before new ones are made, so a failed run leaves none that looks new.
import contract in the main part: a missing file or a senseless file ends in one line and exit 2 instead of a traceback; anything else that breaks is a fault of the package and shows its traceback (exit 1)."""
import sys, os, json
def wrong(text):
    """the call was wrong: say so, exit 2"""
    print(text, flush=True); sys.exit(2)
def tried(f, *a):
    """f(*a); whatever breaks in it is told in ONE line that names the file and line of the person's own script where there is one, exit 2"""
    try: return f(*a)
    except Exception as e:
        import traceback; here = os.path.dirname(os.path.abspath(__file__)); q = traceback.extract_tb(e.__traceback__); q = [v for v in q if not os.path.abspath(v.filename).startswith(here)] or q; wrong("WRONG INPUT: %s: %s   (%s line %d: %s)" % (type(e).__name__, e, os.path.basename(q[-1].filename), q[-1].lineno, (q[-1].line or "")[:120]))
def gone(*files):
    """take old results away before the work begins"""
    for f in files:
        if os.path.isfile(f): os.remove(f)
def _hook(kind, e, tb):
    if issubclass(kind, (FileNotFoundError, json.JSONDecodeError, AssertionError)) and str(e): print("WRONG CALL: " + (("file not found: %s" % e.filename) if isinstance(e, FileNotFoundError) and e.filename else str(e)), flush=True); sys.stdout.flush(); os._exit(2)
    sys.__excepthook__(kind, e, tb)
sys.excepthook = _hook
for _s in (sys.stdout, sys.stderr):          # consoles that do not know every letter
    try: _s.reconfigure(encoding="utf8", errors="replace")
    except (AttributeError, ValueError): pass
if __name__ == "__main__": wrong(__doc__)
