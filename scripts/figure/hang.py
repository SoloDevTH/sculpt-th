"""hang.py: a cape, banner or coat tail cut exactly along the torn outline of the drawing: a height field over the picture (point -> metres behind the figure), so it is like the drawing from the front and hangs as you say from the side.
hang(name, OUT, HOLES, depth, paint[, under=[parts], step=1.5, fray=(row, points)])
  OUT, HOLES: closed figures in points of the drawing (trace every tooth; what the body hides is made up)      depth(px, py) -> metres behind the axis, along the view
  under: parts it must not sink into (already built): it is lifted 7 mm off their furthest back point      paint(px, py, front) -> colour (N,3); front True = the side one sees in the drawing"""
from fields import *
def hang(name,OUT,HOLES,depth,paint,under=(),step=1.5,fray=None,thick=.0013,gap=.007):
    O=np.array(OUT,float); gx=np.arange(O[:,0].min()-9,O[:,0].max()+9,step); gy=np.arange(O[:,1].min()-9,O[:,1].max()+9,step); PX,PY=[a.astype(F) for a in np.meshgrid(gx,gy,indexing='ij')]; sh=PX.shape; x,y=PX.ravel().copy(),PY.ravel().copy()
    def sdf(a,b):
        d=poly(a,b,OUT)
        for h in HOLES: d=np.maximum(d,-poly(a,b,h))
        return d
    k=ss(fray[0],fray[0]+40,y)*fray[1] if fray else 0*x; jx,jy=(noise(x/1000,y/1000,0*x,.014,31)-.5)*k,(noise(x/1000,y/1000,0*x,.014,32)-.5)*k; e=.5
    sd=sdf(x+jx,y+jy); G=np.stack([sdf(x+jx+e,y+jy)-sdf(x+jx-e,y+jy),sdf(x+jx,y+jy+e)-sdf(x+jx,y+jy-e)],-1); G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-6); near=(sd>-.45*step)&(sd<1.3*step); x=np.where(near,x-sd*G[:,0],x); y=np.where(near,y-sd*G[:,1],y); keep=sd<1.3*step          # edge points go ON the line: no steps
    D=depth(x,y).astype(F)
    if under:          # the furthest back point of the parts under each spot, widened and softened
        g=6.; n=(int((gx[-1]-gx[0])/g)+2,int((gy[-1]-gy[0])/g)+2); H=np.full(n,-9.,F)
        for nm in under: v=np.load(os.path.join(W,'parts',nm+'.npz'))['V']; q=seen(v); i=((q[:,0]-gx[0])/g).astype(int); j=((q[:,1]-gy[0])/g).astype(int); m=(i>=0)&(i<n[0])&(j>=0)&(j<n[1]); np.maximum.at(H,(i[m],j[m]),(v@CF.astype(F))[m])
        H=np.max([np.roll(np.roll(H,a,0),b,1) for a in range(-3,4) for b in range(-3,4)],0); H=np.maximum(H,-.2)
        for _ in range(10): H=(H+np.roll(H,1,0)+np.roll(H,-1,0)+np.roll(H,1,1)+np.roll(H,-1,1))/5
        fi,fj=np.clip((x-gx[0])/g-.5,0,n[0]-1.01),np.clip((y-gy[0])/g-.5,0,n[1]-1.01); i,j=fi.astype(int),fj.astype(int); a,b=fi-i,fj-j; U=(H[i,j]*(1-a)+H[i+1,j]*a)*(1-b)+(H[i,j+1]*(1-a)+H[i+1,j+1]*a)*b
        print('       sank into the body before the lift: %d of %d points'%(((U>D)&keep).sum(),keep.sum())); D=smax(D,U+gap,.02)
    P=place(x,y,D).reshape(*sh,3); N=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9); M=P.shape[0]*P.shape[1]; idx=np.arange(M).reshape(sh); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); Q=q[keep[q].all(1)]
    V=np.vstack([(P+N*thick).reshape(-1,3),(P-N*thick).reshape(-1,3)]); E=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); ky=E[:,0].astype(np.int64)*M+E[:,1]; rv=E[:,1].astype(np.int64)*M+E[:,0]; o=E[~np.isin(ky,rv)]
    QQ=np.vstack([Q,Q[:,::-1]+M,np.stack([o[:,1],o[:,0],o[:,0]+M,o[:,1]+M],-1)]); us=np.unique(QQ); mp=np.full(2*M,-1); mp[us]=np.arange(len(us)); fr=(-N.reshape(-1,3)@CF>0); c=np.vstack([paint(x,y,fr),paint(x,y,~fr)]); save(name,V[us],mp[QQ],dict(col=c[us],rough=.9,metal=0.))
