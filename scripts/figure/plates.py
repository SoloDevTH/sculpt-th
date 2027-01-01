"""plates.py: plates, rims, ornament, seams, light lines: closed figures off the drawing's own points, laid on a field f in a chart (u, v) and lifted off it.  See figure.md.
charts: trunk(cy, r) round an upright axis (r = the body's own half breadth there, else breadths along u come out wrong), limb(origin, axes, r) round a limb, dome(centre, radii, axis, k) over a shoulder, knee, helmet.  All with |x|: one side traced, both made."""
from fields import *
def trunk(cy=.02,r=.15): return lambda x,y,z:(np.arctan2(np.abs(x),-(y-cy))*r,z)
def limb(o,R,r=.045):          # R = frame(direction down the limb, (0,-1,0)): u 0 = front, + = outside; v = metres along
    def c(x,y,z): p=[np.abs(x)-o[0],y-o[1],z-o[2]]; q=[sum(R[i][j]*p[j] for j in range(3)) for i in range(3)]; return np.arctan2(q[0],q[1])*r,q[2]
    return c
def dome(c,r,axis=(1,0,.25),k=.10):          # returns field and chart of an ellipsoid; u forward, v up from the axis
    c,r,o=np.array(c,float),np.array(r,float),np.array(axis,float); o/=np.linalg.norm(o); e1=np.array([0,-1.,0]); e2=-np.cross(e1,o); e2=e2 if e2[2]>0 else -e2
    def ch_(x,y,z): p=[(np.abs(x)-c[0])/r[0],(y-c[1])/r[1],(z-c[2])/r[2]]; l=np.maximum(ln(*p),1e-6); q=[sum(a[i]*p[i] for i in range(3))/l for a in (e1,e2,o)]; t=np.arccos(np.clip(q[2],-1,1)); n=np.maximum(np.hypot(q[0],q[1]),1e-6); return (t*q[0]/n*k).astype(F),(t*q[1]/n*k).astype(F)
    return (lambda x,y,z:ell(np.abs(x),y,z,c,r)),ch_
DARK,PLATE,SIL,RED=srgb('#262931'),srgb('#454850'),srgb('#8d9098'),np.array([.60,.016,.018],F)
class Suit:
    def __init__(s,f,chart): s.f,s.chart,s.L,s.px=f,chart,[],{}
    def C(s,P):          # points of the drawing (x,y); ('c',y) = on the middle line; ('m',u,v) = metres of the chart. A point that must be the APEX on the middle line is ('m', 0, v), with its mirror point ('m', -u, v) beside it
        o=[None]*len(P); k=[i for i,p in enumerate(P) if p[0] not in('m','c')]
        if k:
            q=hit(s.f,[[float(P[i][0]),float(P[i][1])] for i in k]); far=np.abs(s.f(*q.T.astype(F))); H=np.stack(s.chart(*q.T),-1)
            for i,d in zip(k,far):
                if d>.004: print('       point %s lies %.0f mm beside the body: the body is too narrow there, or the corner is hidden and wants (\'m\', u, v)'%(tuple(P[i]),d*1000))
            for i,h in zip(k,H): o[i]=h
        for i,p in enumerate(P):
            if p[0]=='m': o[i]=np.array(p[1:3],float)
            if p[0]=='c': o[i]=np.array([-.02,Z0-(p[1]-Y0)/PPM])
        return np.array(o)
    def add(s,P,t=.008,rim=.0035,rh=.0015,orn=(),cut=(),glow=(),col=PLATE,rcol=SIL,metal=.55,rough=.42,side=0,bev=.003,crown=0.,tilt=None,rmetal=.55,ocol='#b2b5bd',deep=.005):
        """P figure; t height over the skin; rim breadth, rh its height; orn/cut/glow: [(points, half breadth or list, height)]; crown: lifted in the middle; tilt: (direction v, height a metre); ocol colour of the ornament; side 1 left hand only, -1 right only"""
        s.L.append(dict(P=s.C(P),t=t,rim=rim,rh=rh,orn=[(curve(s.C(a),6) if len(a)>2 else s.C(a),b,h) for a,b,h in orn],cut=[(s.C(a),b,h) for a,b,h in cut],glow=[(s.C(a),b,h) for a,b,h in glow],col=np.asarray(col,F),rcol=np.asarray(rcol,F),metal=metal,rough=rough,side=side,bev=bev,crown=crown,tilt=tilt,rmetal=rmetal,deep=deep,ocol=srgb(ocol))); return s
    def both(s,P):          # a shoulder or knee piece: its front edge off the drawing, from the top to the lowest point; the back is the mirror image
        A=s.C(P); A=A[A[:,0]>.004]; A=np.vstack([[0,A[0,1]+.004],A,[0,A[-1,1]-.004]]); return [('m',*p) for p in np.vstack([A,A[-2:0:-1]*[-1,1]])]
    def cord(s,P,w=.0016,t=.004,col='#8b8e96',side=0,metal=.5):          # a raised seam along a line
        A=s.C(P); T=np.gradient(A,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.stack([-T[:,1],T[:,0]],-1)*w; s.L.append(dict(P=np.vstack([A+N,(A-N)[::-1]]),t=t,rim=0,rh=0,orn=[],cut=[],glow=[],col=srgb(col),rcol=SIL,metal=metal,rough=.4,side=side,bev=.0015,crown=0,tilt=None,rmetal=.5)); return s
    def one(s,q,d,u,v,x):
        sd=poly(u,v,q['P']); h=np.full(u.shape,q['t'],F); o=np.zeros(u.shape,F); c=np.zeros(u.shape,F); g=np.zeros(u.shape,F); near=sd<.02
        if q['crown']: h+=q['crown']*ss(0,.05,-sd)
        if q['tilt']: h+=np.clip((v-q['tilt'][0])*q['tilt'][1],0,.03)
        r=1-ss(q['rim'],q['rim']*1.35+.0006,-sd) if q['rim'] else o
        for A,w,hh in q['orn']: k=line(u,v,A,np.interp(np.linspace(0,1,len(A)),np.linspace(0,1,len(w)),w) if np.ndim(w) else None)-(0 if np.ndim(w) else w); k=1-ss(-.0006,.0009,k); o=np.maximum(o,k); h=h+hh*k
        for A,w,hh in q['cut']: k=1-ss(0,.0012,line(u,v,A)-w); c=np.maximum(c,k); h=h-hh*k
        for A,w,hh in q['glow']: k=1-ss(-.0006,.0016,line(u,v,A,np.interp(np.linspace(0,1,len(A)),np.linspace(0,1,len(w)),w) if np.ndim(w) else None)-(0 if np.ndim(w) else w)); g=np.maximum(g,k); h=h-hh*k
        h=h+q['rh']*r; D=smax(smax(d-h,sd,q['bev']),-d-q.get('deep',.005),.002)
        if q['side']: D=np.maximum(D,-x*q['side'])
        return D,r,c,g,o
    def __call__(s,x,y,z):
        d=s.f(x,y,z); u,v=s.chart(x,y,z); b=np.full(x.shape,9.,F)
        for q in s.L:
            lo,hi=q['P'].min(0),q['P'].max(0); w=np.maximum(np.maximum(lo[0]-u,u-hi[0]),np.maximum(lo[1]-v,v-hi[1])); w=np.maximum(np.maximum(w,d-q['t']-.03),-d-q.get('deep',.005)-.001); k=np.where(w<.012)[0]; b=np.minimum(b,np.maximum(w,.006))
            if len(k): b[k]=np.minimum(b[k],s.one(q,d[k],u[k],v[k],x[k])[0])
        return b
    def paint(s,x,y,z,n):
        d=s.f(x,y,z); u,v=s.chart(x,y,z); b=np.full(x.shape,9.,F); N=len(x); col=np.zeros((N,3),F); em=np.zeros((N,3),F); ro=np.zeros(N,F); me=np.zeros(N,F); gr=.86+.28*noise(x,y,z,.03,3); sc=ss(.62,.8,noise(x*3,y*3,z,.012,5))
        for q in s.L:
            lo,hi=q['P'].min(0),q['P'].max(0)
            if not ((u>lo[0]-.012)&(u<hi[0]+.012)&(v>lo[1]-.012)&(v<hi[1]+.012)).any(): continue
            D,r,c,g,o=s.one(q,d,u,v,x); m=D<b; b=np.where(m,D,b); w=mix(np.asarray(q['col'])*gr[:,None]*(1+.25*sc[:,None]),q['rcol'],r)*(1-.8*c[:,None]); w=mix(mix(w,q.get('ocol',srgb('#b2b5bd')),o),(.20,.012,.012),g)
            col=np.where(m[:,None],w,col); em=np.where(m[:,None],g[:,None]*RED*1.5+(ss(.97,1,g)[:,None]*np.array([.35,.22,.20],F)),em); ro=np.where(m,q['rough']*(1-.15*r)*(.85+.3*gr-.0),ro); me=np.where(m,(q['metal']+(q['rmetal']-q['metal'])*r)*(1-.6*o),me)
        return dict(col=np.clip(col,0,1),emit=em,rough=np.clip(ro,.15,.95),metal=np.clip(me,0,1))
def many(*S):          # several suits as one part: field and paint
    f=lambda x,y,z:np.min([s(x,y,z) for s in S],0)
    def paint(x,y,z,n):
        i=np.argmin(np.abs(np.stack([s(x,y,z) for s in S])),0); C=[s.paint(x,y,z,n) for s in S]; return {k:np.choose(i[:,None] if C[0][k].ndim==2 else i,[c[k] for c in C]) for k in C[0]}
    return f,paint
def flat(faces,k=.012):          # a faceted body for breastplates and shins: [(normal, point)], x taken as |x|
    N=[(np.array(n,float)/np.linalg.norm(n),q) for n,q in faces]
    def f(x,y,z):
        X=np.abs(x); d=None
        for n,q in N: e=(X-q[0])*n[0]+(y-q[1])*n[1]+(z-q[2])*n[2]; d=e if d is None else smax(d,e,k)
        return d
    return f
