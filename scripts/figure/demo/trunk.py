"""trunk, plinth, breastplate, shoulders of the demo bust"""
from plates import *; import outline as O
M_=rows([(1.10,.118,-.086,.090),(1.20,.130,-.090,.095),(1.32,.152,-.098,.105),(1.42,.162,-.098,.110),(1.49,.150,-.082,.100),(1.535,.085,-.050,.070)])
def trunk_(x,y,z): X=np.abs(x); return smin(smin(M_(x,y,z),cone(X,y,z,(.168,.020,1.452),(.214,.026,1.325),.050,.046),.03),cone(X,y,z,(0,.030,1.49),(0,.026,1.515),.058,.046),.03)
FLAT=flat([((.33,-.94,0),(0,-.122,1.38)),((.27,-.82,.50),(.05,-.1045,1.432)),((.86,-.46,.10),(.137,-.070,1.38)),((.25,-.92,-.30),(.05,-.1045,1.300))])
if __name__=='__main__':
    STEEL,GOLD,ST=srgb('#8593ab'),srgb('#d2a84f'),srgb('#8d8a85')
    part('trunk',trunk_,(-.30,-.16,1.09),(.30,.17,1.64),.0025,lambda x,y,z,n:dict(col=srgb('#3c373f')*(.85+.3*noise(x,y,z,.01,1)[:,None]),rough=.75))
    base=rows([(.84,.165,-.165,.165),(.862,.165,-.165,.165),(.872,.150,-.150,.150),(.90,.128,-.128,.128),(1.04,.108,-.108,.108),(1.075,.124,-.116,.116),(1.100,.128,-.118,.118)],.006,.006); part('plinth',lambda x,y,z:base(x,y-.005,z),(-.2,-.2,.82),(.2,.2,1.13),.0025,lambda x,y,z,n:dict(col=ST*(.7+.5*noise(x,y,z,.03,2)+.2*noise(x,y,z,.004,3))[:,None],rough=.8))
    s=Suit(FLAT,trunk(0,.15)); s.add(O.BREAST,t=.012,rim=.0045,rh=.002,rcol=GOLD,col=STEEL,metal=.45,rough=.38,crown=.003,ocol='#d2a84f',deep=.02,orn=[(O.SWEEP,[.0008,.0022,.0024,.0020,.0006],.002)]+[(r,[.0026,.0005],.002) for r in O.RAYS])
    z=1.352; c=[('m',.021*np.cos(a),z-.152+.150+.021*np.sin(a)) for a in np.linspace(0,2*np.pi,25)[:-1]]; s.add(c,t=.017,rim=.004,rh=.0015,rcol=GOLD,col=srgb('#a9393a'),metal=.2,rough=.3,crown=.006)
    f,ch=dome((.212,.020,1.430),(.078,.090,.090)); a=Suit(f,ch); a.add(a.both(O.PAD),t=.007,rim=.0055,rh=.002,rcol=GOLD,col=STEEL,metal=.45,rough=.38,ocol='#d2a84f',orn=[(O.PADLINE,[.0008,.0024,.0026,.0018],.002)])
    f2,c2=dome((.216,.020,1.385),(.066,.078,.082)); b=Suit(f2,c2); b.add(b.both(O.LAME),t=.006,rim=.0045,rh=.0015,rcol=GOLD,col=STEEL*.8,metal=.45,rough=.4)
    part('breast',s,(-.22,-.19,1.03),(.22,.02,1.52),.0016,s.paint); g,p=many(a,b); part('pads',g,(.09,-.11,1.29),(.33,.15,1.56),.0016,p,mirror=True)
