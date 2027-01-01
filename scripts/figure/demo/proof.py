"""does every traced outline come back out of the 3D form where the drawing has it?"""
from fields import *; import outline as O
bad=0
def say(ok,w):
    global bad; bad+=not ok; print('[part]','PASS' if ok else 'FAIL',w)
def back(name,P,half=False):          # corners: how near a point of the part comes; outside: how far it reaches over the outline
    v=np.load(W+'/parts/%s.npz'%name)['V']; q=seen(v[v[:,0]>-.002] if half else v); P=np.array([p for p in P if p[0] not in('c','m')],float); return max(np.linalg.norm(q-p,axis=1).min() for p in P),q
a,_=back('breast',O.BREAST,True); say(a<10,'breastplate: every traced corner met within %.1f points (it stands 12 points off its body)'%a)
a,_=back('pads',O.PAD[1:-1],True); say(a<10,'shoulder: %.1f points'%a)
a,q=back('cape',O.CAPE); o=poly(q[:,0].astype(F),q[:,1].astype(F),O.CAPE).max(); say(a<2 and o<2,'cape: corners %.1f, over the line %.1f points'%(a,o))
t=np.load(W+'/parts/hairtips.npz')['V']; a=max(np.linalg.norm(seen(t)-np.array(L[-1][:2]),axis=1).min() for L in O.LOCKS); say(a<8,'hair: every traced lock ends where it is drawn, within %.1f points'%a)
h=np.load(W+'/parts/head.npz')['V']; q=seen(h); say(abs(q[:,1].min()-Y0)<6,'crown at its row'); raise SystemExit(bool(bad))
