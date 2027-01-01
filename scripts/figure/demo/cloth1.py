"""scarf and cape of the demo bust"""
from hang import *; import outline as O
W_=[]
for i in range(6):          # the scarf: closed loops, each a little wider and lower; hard creases between them
    a,b,zf,zs=.072+.0115*i,.064+.0085*i,1.548-.0120*i,1.560-.0055*i; t=np.linspace(0,2*np.pi,37); c=np.maximum(np.cos(t),0)**1.5; W_.append((np.stack([a*(1+.05*np.sin(2*t+i*1.9))*np.sin(t),.026-b*np.cos(t),zs+(zf-zs)*c+.005*np.sin(2*t+i*2.3)],-1),(.0115+.0006*i)*(1+.25*np.sin(2*t+i*3))))
def loops(x,y,z):
    d=np.full(x.shape,9.,F); e=d.copy()
    for P,r in W_: q=tube(x,y,z,P,r)[0]; e=np.where(q<d,d,np.minimum(e,q)); d=np.minimum(d,q)
    return np.minimum(smin(d,e,.0016),ell(x,y,z,(0,.030,1.528),(.120,.088,.030))),e-d
def red(x,y,z,n): return dict(col=mix(srgb('#6e1f1d'),srgb('#b8403a'),ss(-.4,.9,n[:,2]))*(.35+.65*ss(0,.007,loops(x,y,z)[1]))[:,None],rough=.85)
part('scarf',lambda x,y,z:loops(x,y,z)[0],(-.20,-.15,1.44),(.20,.19,1.62),.0018,red)
def depth(x,y): t=np.clip((y-390)/500,0,1.1); p=np.abs(np.sin(np.arctan2(x-450,y-60)*16))**1.2; return .135-.21*(x-450)/1000-.5*np.maximum(np.abs(x-450)/1000-.12,0)**2*4+.07*ss(.2,1.1,t)+.02*np.sin(np.pi*t)+(p-.5)*.045*t**.8
def blue(x,y,front): p=np.abs(np.sin(np.arctan2(x-450,y-60)*16))**1.2; b=mix(srgb('#1f2c4a' if front.mean()>.5 else '#35507f'),srgb('#4a679e'),.25+.5*p)*.9; return mix(b,srgb('#d2a84f'),ss(-15,-13,poly(x,y,O.CAPE))*ss(-7,-9,poly(x,y,O.CAPE)))
hang('cape',O.CAPE,O.TEAR,depth,blue,under=['trunk','pads','scarf'])
