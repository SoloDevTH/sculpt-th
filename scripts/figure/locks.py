"""locks.py: hair as locks traced off the drawing; comb() for the back and the under layers, cap() for the scalp.  L = Locks(); L.trace([(px, py, metres behind the axis, half breadth in points), ..]) for every lock one can count, from under to over; L.save('hair', 'hairtips')
body of a lock = one broad flat strand + 6 bands that rise out of it and sink back + a few fine hairs.  The thin ends go into a part of their own: the black line of figshot.py would turn every tip black.
skull: field of the head; points are pushed out of it.  middle: a point inside the head (flat side of the locks looks away from it)."""
from fields import *
R=np.random.RandomState(11)
def smooth(P,k):
    for _ in range(k): P[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]
    return P
def resample(P,n): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,s[-1],n); return np.stack([np.interp(u,s,P[:,i]) for i in range(P.shape[1])],-1)
class Locks:
    def __init__(s,skull=None,middle=(0,0,1.735),dark='#646a71',light='#eceeef'): s.f,s.m,s.c=skull,np.array(middle),(srgb(dark),srgb(light)); s.V,s.Q,s.T,s.C,s.n=[],[],[],[],0
    def axes(s,P): T=np.gradient(P,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); N=P-s.m; N[:,2]*=.6; N-=(N*T).sum(1,keepdims=True)*T; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); return T,N,np.cross(T,N)
    def strand(s,P,w,tone=0.,thick=.30,M=16):          # centre line, half breadths
        n=len(P); t=np.linspace(0,1,n); _,N,B=s.axes(P); g=R.rand()*9; f=np.linspace(0,2*np.pi,M,endpoint=False); u,v=np.cos(f),np.sin(f); rip=np.cos(u[None]*max(1.5,w.max()/.0011)*2.2+g*1.7+1.2*np.sin(t[:,None]*3+g)); th=np.minimum(w*thick,.0042)
        V=P[:,None]+B[:,None]*(w[:,None]*u[None])[...,None]+N[:,None]*(th[:,None]*v[None]-.30*w[:,None]*u[None]**2+np.minimum(.00045,w*.10)[:,None]*rip*(v[None]>-.2))[...,None]
        i=np.arange(n-1)[:,None]*M; j=np.arange(M)[None]; q=np.stack([i+j,i+(j+1)%M,i+M+(j+1)%M,i+M+j],-1).reshape(-1,4)+s.n; c=mix(*s.c,np.clip(.44+.20*rip+tone+.16*ss(0,.5,t)[:,None]-.16*(1-ss(0,.06,t))[:,None]-.30*(v[None]<-.1),0,1))*.84
        k=int((n-1)*.66)*M if w.max()>.0016 else 0; s.V.append(V.reshape(-1,3)); s.C.append(c.reshape(-1,3)); s.Q.append(q[:k]); s.T.append(q[k:]); s.n+=n*M
    def trace(s,P,off=.010,tone=None):
        q=curve(np.array([(a,b,c*PPM,d) for a,b,c,d in P],float),10); d_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))]; u=np.linspace(0,d_[-1],52); q=np.stack([np.interp(u,d_,q[:,k]) for k in range(4)],-1); P=place(q[:,0],q[:,1],q[:,2]/PPM); w=np.maximum(q[:,3],.35)/PPM; t=np.linspace(0,1,52)
        if s.f:
            for _ in range(4):          # out of the skull; the root a little in it
                e=.001; a=[P[:,i].astype(F) for i in range(3)]; d=s.f(*a); G=np.stack([s.f(*[a[j]+(e if j==i else 0) for j in range(3)])-d for i in range(3)],-1); G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-9); P=P-np.minimum(d-off*(.3+.7*ss(0,.15,t)),0)[:,None]*G
            P=smooth(P,4)
        s.lock(P,w*(.30+.70*ss(0,.09,t)),R.normal(0,.06) if tone is None else tone)
    def lock(s,P,w,tone=0.):
        n=len(P); t=np.linspace(0,1,n); big=w.max()>.006; s.strand(P,w*.92,tone-.10,.42,30 if big else 12); _,N,B=s.axes(P); k=6 if big else 2
        for j in range(k):
            v=(j+.5)/k*2-1+R.normal(0,.08); a=R.uniform(0,.10) if R.rand()<.6 else R.uniform(.08,.28); e=1 if R.rand()<.6 else R.uniform(.75,.95); k0,k1=int(a*n),int(e*n); f=np.arange(k0,k1); x=np.linspace(0,1,k1-k0); up=ss(0,.30,x)*(1-.6*ss(.8,1,x)); c=(P+B*(w*v*.70)[:,None])[f]+N[f]*((w[f]*(.36-.30*v*v)+.0004)*up-.0012*(1-up))[:,None]
            x=np.linspace(0,1,44); pr=np.interp(np.linspace(k0,k1-1,44),np.arange(n),w)*.66/k*2*R.uniform(.75,1.15)*(.25+.75*ss(0,.25,x))*(1-ss(.72,1,x)*.9); s.strand(smooth(resample(c,44),2),np.maximum(pr,.0002),tone+R.normal(.10,.11))
        for j in range(6 if big else 2): c=P+(B*(w*np.clip(R.normal(0,.9),-1.3,1.3)*.9*ss(0,.25,t))[:,None]+N*(w*.2*ss(0,.25,t))[:,None]); c=resample(c[R.randint(0,12):R.randint(int(n*.7),n)],44); s.strand(c,R.uniform(.0005,.0010)*(1-ss(.45,1,np.linspace(0,1,44))*.98),tone+.12,M=7)
    def comb(s,n,where,length,w,lay,brow=(0,-.10,1.80),wind=0.,tone=0.,line=None):          # n locks from roots where(P) is true (and line(x,y,z) < 0: the hairline), away from the brow over the skull, then falling
        q=R.normal(0,1,(40000,3)); q/=np.linalg.norm(q,axis=1,keepdims=True); m=s.m+np.array([0,0,.035]); P=m+q*.10; f=lambda P:s.f(*[P[:,i].astype(F) for i in range(3)])
        def grad(P): e=.0015; d=f(P); G=np.stack([f(P+e*np.eye(3)[i])-d for i in range(3)],-1); return G/np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-9),d
        P=P[where(P)][:6000]
        for _ in range(4): g,d=grad(P); P=P-d[:,None]*g
        if line is not None: P=P[line(*[P[:,i].astype(F) for i in range(3)])<-.002]
        o=[P[0]]
        while len(o)<n: c=P[R.randint(0,len(P),12)]; o.append(c[np.argmax(np.min(np.linalg.norm(c[:,None]-np.array(o)[None],axis=2),axis=1))])
        p=np.array(o); of=R.uniform(*lay,n); L=R.uniform(*length,n); st=.006; Q=[p]; v=None; wd=R.normal(wind,.10,n); fl=R.choice([-1,1],n)*R.uniform(.2,.9,n); U=lambda a:a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-6); top,mid=m[2]+.055,m[2]-.02; B=np.array(brow,float)
        for i in range(int(length[1]/st)):
            g,d=grad(p); c=p-B; c[:,0]*=1.25; c=U(c); far=ss(0,.14,p[:,1]-B[1]-.04)+ss(top-.02,mid-.01,p[:,2]); a=c*np.maximum(0,1.1-far)[:,None]+np.array([0,.10,-1.])*(.25+far)[:,None]; en=ss(.62,1.,(i+1)*st/L); a[:,0]+=(wd*1.2*ss(mid,mid-.12,p[:,2])+en*fl); a[:,1]+=en*.4*np.abs(fl)
            a-=g*(np.clip((d-of)/.006,0,1.5)*ss(mid-.05,mid+.01,p[:,2]))[:,None]; e=(a*g).sum(1); a-=g*(e*np.where(d-of<.012,np.where(e<0,1.,.3),0))[:,None]; a=U(a); v=a if v is None else U(.72*v+.28*a); p=p+v*st; g,d=grad(p); p=p-np.minimum(d-of*ss(-.006,.022,(i+1)*st),0)[:,None]*g; Q.append(p)
        Q=np.stack(Q,1); t=np.linspace(0,1,52)
        for k in range(n): C=smooth(resample(Q[k][:max(6,int(L[k]/st))],52),5); b=R.uniform(*w)*(.55+.45*ss(0,.2,t))*(1-ss(.60,1.,t)*.96); s.lock(C,np.maximum(b,.0003),tone+R.normal(0,.08))
    def save(s,name,tips):
        V,C=np.vstack(s.V).astype(F),np.vstack(s.C)
        for nm,Q in ((name,np.vstack(s.Q)),(tips,np.vstack(s.T))): u,i=np.unique(Q,return_inverse=True); save(nm,V[u],i.reshape(Q.shape),dict(col=C[u],rough=.40))
def cap(name,skull,line,lo,hi,thick=.003,dark='#3a2a20',h=.0012):          # the scalp under the hair, pale enough that no dark slit shows
    f=lambda x,y,z:smax(smax(skull(x,y,z)-thick*ss(-.006,-.016,line(x,y,z)),line(x,y,z)+.006,.001),lo[2]+.012-z,.004)
    part(name,f,lo,hi,h,lambda x,y,z,n:dict(col=srgb(dark)*(.8+.5*noise(np.arctan2(x,y+.08)*.06,z*.12,x*0,.0022,3))[:,None],rough=.6))
