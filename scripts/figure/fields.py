"""fields.py: forms as distance fields in numpy, cut into quads by openvdb, colour asked at every point; the camera of ONE drawing.  Metres, z up, the figure looks to -y, its left hand is +x.
Runs in Blender's own python (5.x; needs its openvdb):  blender -b --factory-startup -P part.py   started IN the work folder, which holds figure.json:
  {"picture": "ref_big.png", "ppm": points a metre, "x0": column of the body's axis, "y0": row of the height "z0" (metres; crown of the skull), "turn": degrees the body is turned to the viewer's left (- = right)}
part(name, f, lo, hi, h, paint[, mirror])   f(x,y,z) -> distance, h fineness (body .0025, plates .0016, face .0008), paint(x,y,z,normal) -> dict(col, rough, metal, emit)  -> parts/<name>.npz
hit(f, points of the drawing) -> where they lie on f      forms: cone ell box tube smin smax ss poly line curve noise"""
import json
import numpy as np, os, sys, time, ctypes
from concurrent.futures import ThreadPoolExecutor
W=os.environ.get('FIGURE',os.getcwd()); F=np.float32; J=json.load(open(os.path.join(W,'figure.json'),encoding='utf8')); os.makedirs(os.path.join(W,'parts'),exist_ok=True)
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
TH=int(os.environ.get('TH','12'))
# ---------- the drawing's camera
PPM,X0,Y0,Z0,YAW=float(J['ppm']),float(J['x0']),float(J['y0']),float(J['z0']),np.radians(float(J['turn']))
CR=np.array([np.cos(YAW),np.sin(YAW),0.]); CF=np.array([-np.sin(YAW),np.cos(YAW),0.])      # right and forward of the camera
Zpy=lambda y:Z0-(y-Y0)/PPM          # row of the drawing -> height
def seen(P): P=np.asarray(P); return np.stack([(P@CR)*PPM+X0,(Z0-P[...,2])*PPM+Y0],-1)          # metres -> points of the drawing
def place(px,py,dep): return ((np.asarray(px,float)-X0)/PPM)[...,None]*CR+Zpy(np.asarray(py,float))[...,None]*np.array([0,0,1.])+np.asarray(dep,float)[...,None]*CF          # a point of the drawing, dep metres behind the axis
def ray(px,py):          # point of the drawing -> start of its ray, 3 m before the figure; direction CF
    px=np.asarray(px,float);py=np.asarray(py,float); return ((px-X0)/PPM)[...,None]*CR+(Z0-(py-Y0)/PPM)[...,None]*np.array([0,0,1.])-3*CF
def hit(f,pts,it=90):          # points of the drawing -> where they lie on the body f
    p=ray(np.array(pts)[:,0],np.array(pts)[:,1])
    b=np.full(len(p),9.);q=p.copy()
    for _ in range(it):
        d=f(*(p[:,i].astype(F) for i in range(3))); m=np.abs(d)<b-1e-5; b=np.where(m,np.abs(d),b); q=np.where(m[:,None],p,q); p=p+np.maximum(np.clip(d,-.05,.5)*.8,np.where(d>.0015,.0015,-1))[:,None]*CF
    return q          # a ray that misses: its nearest point
def srgb(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16) for i in (0,2,4)])/255.; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(F)
# ---------- forms
ln=lambda *a:np.sqrt(sum(v*v for v in a))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ell(x,y,z,c,r,rot=None):          # ellipsoid; rot = 3x3, rows are its own axes
    p=[x-c[0],y-c[1],z-c[2]]
    if rot is not None: p=[sum(rot[i][j]*p[j] for j in range(3)) for i in range(3)]
    k0=ln(*(p[i]/r[i] for i in range(3))); k1=ln(*(p[i]/r[i]**2 for i in range(3))); return k0*(k0-1)/np.maximum(k1,1e-6)
def cone(x,y,z,a,b,ra,rb):          # round cone: capsule with two radii (near enough)
    a=np.array(a,F);b=np.array(b,F);d=b-a; t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/max((d*d).sum(),1e-9),0,1); return ln(x-a[0]-t*d[0],y-a[1]-t*d[1],z-a[2]-t*d[2])-(ra+(rb-ra)*t)
def tube(x,y,z,P,R):          # polyline with radii; smooth enough with many points.  -> distance, share of the way
    best=np.full(x.shape,9.,F); w=np.zeros(x.shape,F); n=len(P)-1
    for i in range(n):
        a=np.array(P[i],F);d=np.array(P[i+1],F)-a; t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/max((d*d).sum(),1e-9),0,1); q=ln(x-a[0]-t*d[0],y-a[1]-t*d[1],z-a[2]-t*d[2])-(R[i]+(R[i+1]-R[i])*t); m=q<best; best=np.where(m,q,best); w=np.where(m,(i+t)/n,w)
    return best,w
def box(x,y,z,c,r,rot=None,rd=0.):
    p=[x-c[0],y-c[1],z-c[2]]
    if rot is not None: p=[sum(rot[i][j]*p[j] for j in range(3)) for i in range(3)]
    q=[np.abs(p[i])-r[i]+rd for i in range(3)]; return ln(*(np.maximum(v,0) for v in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-rd
def rows(R,cap=.03,foot=.01):          # a body from rows read off the drawing: (z, half breadth, y in front, y behind), any order; closed above and below
    A=np.array(sorted(map(tuple,R)),float); A=A[np.r_[True,np.diff(A[:,0])>1e-6]]; A=curve(A,6) if len(A)>2 else A; A=A[np.argsort(A[:,0])]
    def f(x,y,z):
        w,a,b=[np.interp(z,A[:,0],A[:,i]) for i in (1,2,3)]; d=np.maximum((b-a)/2,1e-3); w=np.maximum(w,1e-3); Y=y-(a+b)/2; k0=np.hypot(x/w,Y/d); k1=np.hypot(x/w**2,Y/d**2); return smax(smax(k0*(k0-1)/np.maximum(k1,1e-3),z-A[-1,0],cap),A[0,0]-z,foot).astype(F)
    return f
def frame(d,up=(0,0,1)):          # rows: across, second, along d
    d=np.array(d,float);d/=np.linalg.norm(d);a=np.cross(up,d);a/=np.linalg.norm(a);return np.array([a,np.cross(d,a),d])
def rotz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
# ---------- flat figures in a chart (u, v), metres: for plates, rims, ornament, seams
def poly(u,v,P):          # signed distance to a closed figure, inside < 0
    P=np.array(P,F); d=np.full(u.shape,9.,F); s=np.ones(u.shape,F); n=len(P)
    for i in range(n):
        a,b=P[i],P[i-1]; e=b-a; wx=u-a[0];wy=v-a[1]; t=np.clip((wx*e[0]+wy*e[1])/max((e*e).sum(),1e-12),0,1); d=np.minimum(d,(wx-e[0]*t)**2+(wy-e[1]*t)**2)
        c1=v>=a[1];c2=v<b[1];c3=e[0]*wy>e[1]*wx; s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return s*np.sqrt(d)
def line(u,v,P,w=None):          # distance to an open line; w = half breadths at its points (taken off)
    P=np.array(P,F); d=np.full(u.shape,9.,F)
    for i in range(len(P)-1):
        e=P[i+1]-P[i]; wx=u-P[i][0];wy=v-P[i][1]; t=np.clip((wx*e[0]+wy*e[1])/max((e*e).sum(),1e-12),0,1); q=np.hypot(wx-e[0]*t,wy-e[1]*t); d=np.minimum(d,q if w is None else q-(w[i]+(w[i+1]-w[i])*t))
    return d
def curve(P,n=8):          # Catmull-Rom through the points
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
    return np.array(o+[P[-1]])
def noise(x,y,z,s,seed=0):          # soft noise 0..1, s = size in metres
    r=np.random.RandomState(seed); T=r.rand(32,32,32).astype(F); p=[v/s+100 for v in (x,y,z)]; i=[np.floor(v).astype(np.int32) for v in p]; f=[(v-k) for v,k in zip(p,i)]; f=[t*t*(3-2*t) for t in f]; o=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): o=o+T[(i[0]+a)&31,(i[1]+b)&31,(i[2]+c)&31]*(f[0] if a else 1-f[0])*(f[1] if b else 1-f[1])*(f[2] if c else 1-f[2])
    return o.astype(F)
# ---------- field -> quads
def mesh(f,lo,hi,h,lip=1.6,B=16):
    import openvdb as vdb
    lo=np.array(lo,float); n=(np.ceil((np.array(hi)-lo)/h/B).astype(int)+1)*B; A=np.full(n,3*h,F); g=[np.arange(0,n[i],B) for i in range(3)]
    G=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3); C=lo+(G+B/2)*h; c=f(*(C[:,i].astype(F) for i in range(3))); R=B/2*h*1.7321
    A_=np.where(c<0,-3*h,3*h).astype(F); near=np.abs(c)<R*lip+2*h; k=np.arange(B)*h; K=np.stack(np.meshgrid(k,k,k,indexing='ij'),-1).reshape(-1,3)
    for j in np.where(~near)[0]:
        if A_[j]<0: a,b,d=G[j]; A[a:a+B,b:b+B,d:d+B]=-3*h
    N=np.where(near)[0]
    def work(js):
        P=(lo+G[js][:,None]*h+K[None]).reshape(-1,3); v=f(*(P[:,i].astype(F) for i in range(3))).reshape(len(js),B,B,B)
        for q,j in enumerate(js): a,b,d=G[j]; A[a:a+B,b:b+B,d:d+B]=np.clip(v[q],-3*h,3*h)
    with ThreadPoolExecutor(TH) as ex: list(ex.map(work,[N[i:i+24] for i in range(0,len(N),24)]))
    gr=vdb.FloatGrid(3*h); gr.copyFromArray(A,tolerance=0.); V,Q=gr.convertToQuads(isovalue=0.)[:2] if True else None; return (V*h+lo).astype(F),Q.astype(np.int32)
def normals(f,V,e=.0008):
    def one(v): x,y,z=v.T; g=np.stack([f(x+e,y,z)-f(x-e,y,z),f(x,y+e,z)-f(x,y-e,z),f(x,y,z+e)-f(x,y,z-e)],-1); return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
    with ThreadPoolExecutor(TH) as ex: return np.concatenate(list(ex.map(one,np.array_split(V,max(1,len(V)//20000)))))
def save(name,V,Q,c):
    n=len(V); o=dict(V=V.astype(F),Q=Q.astype(np.int32),col=np.broadcast_to(np.asarray(c.get('col',(.2,.2,.2)),F),(n,3)),emit=np.broadcast_to(np.asarray(c.get('emit',(0,0,0)),F),(n,3)),rough=np.broadcast_to(np.asarray(c.get('rough',.5),F),(n,)),metal=np.broadcast_to(np.asarray(c.get('metal',0),F),(n,)))
    tmp=os.path.join(W,'parts',name+'.tmp'); fh=open(tmp,'wb'); np.savez(fh,**o); fh.close(); os.replace(tmp,tmp[:-4]+'.npz'); print('[part] %-12s %7d points %7d faces'%(name,n,len(Q)),flush=True)
def part(name,f,lo,hi,h,paint,mirror=False):          # mirror: a second one at -x
    t=time.time(); V,Q=mesh(f,lo,hi,h); N=normals(f,V)
    def one(k): c=paint(*V[k].T,N[k]); return {a:np.broadcast_to(np.asarray(b,F),(len(k),3) if a in('col','emit') else (len(k),)) for a,b in c.items()}
    with ThreadPoolExecutor(TH) as ex: L=list(ex.map(one,np.array_split(np.arange(len(V)),max(1,len(V)//20000))))
    c={a:np.concatenate([l[a] for l in L]) for a in L[0]}
    if mirror: V2=V*np.array([-1,1,1],F); Q=np.vstack([Q,Q[:,::-1]+len(V)]); V=np.vstack([V,V2]); c={a:np.concatenate([b,b]) for a,b in c.items()}
    save(name,V,Q,c); print('       %.0f s'%(time.time()-t),flush=True)
def mix(a,b,t): t=np.asarray(t)[...,None] if np.ndim(t) else t; return np.asarray(a,F)*(1-t)+np.asarray(b,F)*t
