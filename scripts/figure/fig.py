"""fig.py: the hand on the kit; run with any Python that has Pillow, IN the work folder (figure.json, your part scripts, parts/, out/).  Blender: on the path, in its usual folder, or in the variable BLENDER.
  fig.py net PICTURE x0,y0,x1,y1 K OUT.png          that piece of the drawing K times larger with a net of its own points: read every outline here
  fig.py cut PICTURE x0,y0,x1,y1 K OUT.png          the same without the net: makes the working drawing
  fig.py over OUT.png PART[,PART] [--crop ..]      outline of your part(s), magenta, laid over the drawing, and how far the two edges lie apart is read there
  fig.py build a.py b.py ..                         all side by side; afterwards what depends on them (hair after scarf): a second call
  fig.py look OUT.jpg "ref|side|back" [parts|all] [--h 1000] [--w 900] [--crop x0,y0,x1,y1] [figshot.py's own: --grey --s 96 --noink]     the drawing first, then the views, one picture
        views: ref front side back q qb face facefront faceside faceq  or yaw,height,metres_high          [--crop cuts drawing and ref alike]
  fig.py turn OUT.mp4 [N] [parts]                   one turn round the figure, N pictures at 12 a second (ffmpeg); 60 pictures: some minutes, start it in the background
  fig.py glb OUT.glb [SHARE]                        everything in one file, thinned to SHARE (.16) of the triangles; minutes too"""
import sys,os,subprocess,json,glob,shutil
from concurrent.futures import ThreadPoolExecutor
S=os.path.dirname(os.path.abspath(__file__)); W=os.getcwd()
def blender():
    L=[os.environ.get('BLENDER')]+[shutil.which('blender')]+sorted(glob.glob(os.path.join(os.environ.get('ProgramFiles',''),'Blender Foundation','Blender */blender.exe')),reverse=True)+['/Applications/Blender.app/Contents/MacOS/Blender']
    for p in L:
        if p and os.path.exists(p): return p
    sys.exit('no Blender: set the variable BLENDER')
def run(script,args=()):
    p=script if os.path.isabs(script) else os.path.join(W,script); x="import sys;sys.dont_write_bytecode=True;sys.path[:0]=[%r,%r];exec(compile(open(%r,encoding='utf8').read(),%r,'exec'),{'__name__':'__main__','__file__':%r})"%(W,S,p,p,p)
    q=subprocess.run([blender(),'-b','--factory-startup','--python-exit-code','3','--python-expr',x,'--',*args],capture_output=True,text=True,encoding='utf8',errors='replace',env=dict(os.environ,FIGURE=W)); t=q.stdout+q.stderr
    L=[l for l in t.splitlines() if l.startswith(('[part]','[render]','[glb]','       '))]; bad=q.returncode!=0 or 'Traceback' in t
    if bad: i=t.rfind('Traceback'); L+=['FAIL '+script]+t[i:].splitlines()[-9:]
    return bad,'\n'.join(L)
def tidy(p):
    from PIL import Image
    i=Image.open(p).convert('RGBA'); g=Image.new('RGBA',i.size,(176,178,181,255)); g.alpha_composite(i); return g.convert('RGB')
def main():
    a=sys.argv[1:]
    if not a or a[0] not in('net','cut','over','build','look','turn','glb'): print(__doc__); sys.exit(2)
    o=lambda k,d:a[a.index(k)+1] if k in a else d
    if a[0]=='cut':
        from PIL import Image
        b=[int(v) for v in a[2].split(',')]; k=float(a[3]); im=Image.open(a[1]).convert('RGB').crop(b); im=im.resize((int(im.width*k),int(im.height*k)),3); im.save(a[4]); print(a[4],im.size); return
    if a[0]=='net':
        from PIL import Image,ImageDraw
        b=[int(v) for v in a[2].split(',')]; k=int(a[3]); im=Image.open(a[1]).convert('RGB').crop(b).resize(((b[2]-b[0])*k,(b[3]-b[1])*k),3); d=ImageDraw.Draw(im); s=50 if k<4 else 20
        for x in range(b[0]//s*s+s,b[2],s): d.line([((x-b[0])*k,0),((x-b[0])*k,im.height)],fill=(0,200,255)); d.text(((x-b[0])*k+2,2),str(x),fill=(255,255,0))
        for y in range(b[1]//s*s+s,b[3],s): d.line([(0,(y-b[1])*k),(im.width,(y-b[1])*k)],fill=(0,200,255)); d.text((2,(y-b[1])*k+2),str(y),fill=(255,255,0))
        im.save(a[4]); print(a[4],im.size); return
    if a[0]=='build':
        with ThreadPoolExecutor(6) as ex: R=list(ex.map(run,a[1:]))
        for b,t in R: print(t)
        sys.exit(any(b for b,_ in R))
    os.makedirs('out',exist_ok=True); J=json.load(open('figure.json',encoding='utf8'))
    if a[0]=='glb': b,t=run(os.path.join(S,'figglb.py'),[a[1],a[2] if len(a)>2 else '.16']); print(t); sys.exit(b)
    if a[0]=='turn':
        n=a[2] if len(a)>2 else '60'; d=os.path.join(W,'out','turn'); os.makedirs(d,exist_ok=True); b,t=run(os.path.join(S,'figshot.py'),['x.png','%g,%g,%g'%(J['turn'],J['z0']*.513,J['z0']*1.11),a[3] if len(a)>3 else 'all','--w','540','--s','16','--turn',n]); print(t)
        if b: sys.exit(1)
        sys.exit(subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','12','-i',d+'/%03d.png','-frames:v',n,'-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2:0:0:0xb0b2b5','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',a[1]]).returncode)
    from PIL import Image
    if a[0]=='over':
        import numpy as np
        b,t=run(os.path.join(S,'figshot.py'),['_over.png','ref',a[2],'--w',str(J['size'][0]),'--s','4','--noink']); print(t); n=Image.open('out/_over.png').split()[3]; r=Image.open(J['picture']).convert('RGB').resize(n.size); m=np.array(n)>128; e=m&~(np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)); A=np.array(r); A[e|np.roll(e,1,0)|np.roll(e,1,1)]=(255,0,255); i=Image.fromarray(A); c=o('--crop',None); i=i.crop([int(v) for v in c.split(',')]) if c else i; i.save(a[1]); print(a[1],i.size); return
    parts=a[3] if len(a)>3 and not a[3].startswith('--') else 'all'; h=int(o('--h','1000')); crop=o('--crop',None); ref=Image.open(J['picture']).convert('RGB'); ref=ref.crop([int(v) for v in crop.split(',')]) if crop else ref; L=[ref]
    for i,v in enumerate(a[2].split('|')):
        f='_%s_%d.png'%(os.path.splitext(os.path.basename(a[1]))[0],i); x=[f,v,parts,'--w',o('--w','900'),'--s',o('--s','48')]+(['--crop',crop] if crop and v=='ref' else [])+[k for k in('--grey','--noink','--cpu') if k in a]
        b,t=run(os.path.join(S,'figshot.py'),x); print(t)
        if b or not os.path.exists('out/'+f): sys.exit('no picture of '+v)
        L.append(tidy('out/'+f))
    L=[i.resize((max(1,int(i.width*h/i.height)),h),3) for i in L]; w=sum(i.width for i in L)+6*(len(L)-1); s=Image.new('RGB',(w,h),(255,255,255)); x=0
    for i in L: s.paste(i,(x,0)); x+=i.width+6
    s.save(a[1],quality=90); print(a[1],s.size)
if __name__=='__main__': main()
