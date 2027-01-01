"""head and hair of the demo bust"""
from face import Face; from locks import *; import outline as O
E_=Face(crown=1.80,chin=1.566,turn=6,breadth=[(1.6223,.0230),(1.631,.0315),(1.6446,.0430),(1.658,.0530),(1.680,.0610),(1.7116,.0665),(1.735,.0680)]); E_.parts()
B='#3a2618'; cap('cap',E_.field,E_.hair,(-.10,-.13,1.60),(.10,.12,1.83),dark=B)
L=Locks(E_.field,(0,0,1.685),dark='#24150c',light='#8a6244'); kw=dict(line=E_.hair,brow=(0,-.10,1.752))
L.comb(46,lambda P:P[:,1]>-.03,(.07,.13),(.007,.011),(.003,.007),tone=-.15,**kw); L.comb(40,lambda P:P[:,2]>1.72,(.09,.17),(.008,.012),(.007,.012),tone=-.05,**kw)
L.comb(16,lambda P:(P[:,2]>1.775)&(np.abs(P[:,0])<.035),(.10,.16),(.008,.012),(.012,.016),**kw)
for p in O.LOCKS: L.trace(p)
L.save('hair','hairtips')
