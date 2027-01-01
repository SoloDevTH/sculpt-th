"""figtest.py [--keep FOLDER] [--nopicture]     the figure kit on a made-up bust (demo/): paints its flat 'drawing', builds trunk, face, hair, armour, cloth, looks whether every traced outline comes back where it was traced, then one picture.  Wants Blender; 1 to 2 minutes.  exit 0 all right, 1 not"""
import sys,os,shutil,subprocess,tempfile
S=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[1:]
if [v for i,v in enumerate(a) if v not in('--keep','--nopicture') and (i==0 or a[i-1]!='--keep')]: print(__doc__); sys.exit(2)
top=a[a.index('--keep')+1] if '--keep' in a else tempfile.mkdtemp(prefix='figure_'); d=os.path.join(os.path.abspath(top),'demo'); shutil.copytree(os.path.join(S,'demo'),d,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__')); os.chdir(d)
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'); g=lambda *q:subprocess.run([sys.executable,*q],env=env).returncode; f=os.path.join(S,'fig.py')
n=[g('draw.py'),g(f,'build','trunk.py','face1.py'),g(f,'build','cloth1.py'),g(f,'build','proof.py')]
if '--nopicture' not in a: n.append(g(f,'look','out/bust.jpg','ref|90,1.36,1.06|150,1.36,1.06','all','--h','900','--w','640','--s','32'))
print('ALL PASS' if not any(n) else 'FAILED',n); os.chdir(S)
if '--keep' not in a: shutil.rmtree(top,ignore_errors=True)
sys.exit(any(n))
