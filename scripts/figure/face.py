"""face.py: a grown person's head as one field, with numbers of its own; built straight, then set on the body.
F_ = Face(crown=1.85, chin=1.616, y=0., turn=0., **K)      crown, chin: heights off the drawing; y: forward or back; turn: degrees to its own left
K (all in the face's own frame: crown 1.85, chin 1.616, metres; defaults = a calm face):
  breadth [(z, half breadth) ..]   the outline as the drawing has it: corrected until it measures so (within about 1 mm)
  upper, lower [(x, z) ..]         edges of the lids, inner to outer corner.  Hard stare: upper edge over a third of the iris.  Wide open: above it
  brow [(x, z) ..]                 closed figure of the brow     mouth [(x, z) ..] middle to corner      hairline [(x, z) ..] middle to temple: above it the skin takes the scalp's tone
  skin_, lips, brows, iris, scalp  colours
F_.parts('head', 'eyes')   builds both parts     F_.field(x,y,z): for hair and collar     F_.hair(x,y,z) < 0 where hair grows"""
from fields import *
TB=np.array([(1.600,.012,-.090,-.060),(1.612,.0150,-.0950,-.066),(1.620,.0240,-.0995,-.056),(1.632,.0320,-.1015,-.040),(1.645,.0420,-.1010,-.020),(1.660,.0515,-.1010,-.002),(1.680,.0590,-.1005,.010),(1.700,.0622,-.0990,.020),(1.715,.0650,-.0975,.020),(1.735,.0665,-.0950,.020),(1.760,.0675,-.0965,.020),(1.790,.066,-.092,.02)])
UPPER=[(.0130,1.7240),(.0172,1.7277),(.024,1.7306),(.031,1.7313),(.039,1.7300),(.0468,1.7262)]
LOWER=[(.0130,1.7240),(.0185,1.7222),(.026,1.7211),(.033,1.7213),(.041,1.7229),(.0468,1.7262)]
BROWS=[(.0105,1.7420),(.0108,1.7372),(.0180,1.7392),(.0280,1.7425),(.0410,1.7452),(.0500,1.7436),(.0540,1.7416),(.0500,1.7462),(.0380,1.7486),(.0220,1.7460)]
MOUTH=[(0,1.6603),(.007,1.6608),(.017,1.6602),(.0255,1.6603),(.0300,1.6608)]
HAIRLINE=[(0,1.8010),(.018,1.8020),(.034,1.7985),(.048,1.7820),(.058,1.7650),(.068,1.7480),(.080,1.7380)]
EY=(.0297,-.0780,1.7280); ER=.0150; C=srgb
def t_(X,y,z,P,R): return tube(X,y,z,P,R)[0]
IC=(EY[0]-.0002,EY[2]-.0010)          # middle of the iris
class Face:
    def __init__(s,crown=1.85,chin=1.616,y=0.,turn=0.,breadth=None,upper=UPPER,lower=LOWER,brow=BROWS,mouth=MOUTH,hairline=HAIRLINE,skin_='#ecc3a6',lips='#c07a66',brows='#2a1a12',iris='#5a4636',scalp='#b9a294'):
        s.k=(crown-chin)/.234; s.z0=chin; s.y0=y; s.a=np.radians(turn); s.TB=TB.copy(); s.U,s.L=curve(upper,8),curve(lower,8); s.B,s.M=brow,mouth; s.H=curve(hairline,6); s.c=dict(skin=C(skin_),lips=C(lips),brows=C(brows),iris=C(iris),scalp=C(scalp)); s._t()
        if breadth is not None: s.fit(breadth)
    def _t(s): s.T=np.array([[*q] for q in curve(s.TB,12)])
    def tab(s,z,i): return np.interp(z,s.T[:,0],s.T[:,i]).astype(F)
    def own(s,x,y,z): y=y-s.y0-.02; c,n=np.cos(s.a),np.sin(s.a); return (c*x+n*y)/s.k,(-n*x+c*y+.02)/s.k,(z-s.z0)/s.k+1.616          # body -> face
    def out(s,V): x,y=V[:,0]*s.k,V[:,1]*s.k-.02*s.k; c,n=np.cos(s.a),np.sin(s.a); return np.stack([c*x-n*y,n*x+c*y+.02*s.k+s.y0+.02*(1-s.k),(V[:,2]-1.616)*s.k+s.z0],-1).astype(F)
    def field(s,x,y,z): return s.skin(*[v.astype(F) for v in s.own(x,y,z)])*s.k
    def region(s,x,y,z): X=np.abs(x); return smin((np.interp(X,s.H[:,0],s.H[:,1])-z).astype(F),(np.interp(z,[1.64,1.70,1.732,1.742,1.757,1.79,1.9],[.030,.026,.020,-.022,-.040,-.050,-.050])-y).astype(F),.006)
    def hair(s,x,y,z): return s.region(*[v.astype(F) for v in s.own(x,y,z)])
    def fit(s,W):
        W=np.array(W,float); w=s.TB[:,1].copy()
        for _ in range(6): s.TB[:,1]=w; s._t(); V,_q=mesh(s.skin,(-.09,-.14,1.60),(.09,-.030,1.79),.0018); got=np.array([np.abs(V[(np.abs(V[:,2]-z)<.0012)&(V[:,1]<-.036),0]).max() for z in W[:,0]]); e=W[:,1]-got; w=np.maximum(w+np.interp(s.TB[:,0],W[:,0],e)*.8,.006)
        print('       face: breadths still off by at most %.1f mm'%(1000*np.abs(e).max()))
    def opening(s,X,z): U,L=s.U,s.L; return np.maximum(np.maximum(z-np.interp(X,U[:,0],U[:,1]),np.interp(X,L[:,0],L[:,1])-z),np.maximum(U[0,0]-X,X-U[-1,0])).astype(F)
    def skin(s,x,y,z):
        X=np.abs(x)
        w,yf,yb=s.tab(z,1),s.tab(z,2),s.tab(z,3); yc=(yf+yb)/2; l=(yb-yf)/2; a=X/w; b=np.abs(y-yc)/l; q=(a**2.35+b**2.35+1e-9)**(1/2.35); d=(q-1)*np.minimum(w,l)*.95
        d=smax(d,1.6205-z-(y+.10)*.10,.008)
        d=smax(d,z-1.782,.03)
        d=smin(d,smin(ell(x,y,z,(0,-.005,1.768),(.0735,.0935,.083)),ell(x,y,z,(0,.022,1.728),(.0630,.0640,.052)),.03),.026)
        d=smin(d,t_(X,y,z,[(.0,-.0970,1.7405),(.011,-.0985,1.7385),(.030,-.0945,1.7440),(.050,-.0745,1.7480)],[.0045,.0056,.0056,.0045]),.011)          # brow ridge
        d=smin(d,ell(X,y,z,(.0430,-.0705,1.7105),(.0185,.0150,.0095)),.020)          # cheekbone
        d=smin(d,t_(X,y,z,[(.044,-.064,1.7115),(.0635,-.028,1.716)],[.007,.005]),.016)
        d=smax(d,-ell(X,y,z,(.0725,-.090,1.682),(.016,.024,.022)),.028)          # hollow cheek
        d=smax(d,-ell(X,y,z,(.0300,-.1085,1.7275),(.0190,.0165,.0105)),.008)          # eye socket
        d=smax(d,-ell(X,y,z,(.0135,-.109,1.7300),(.0060,.0115,.0095)),.008)          # beside the root of the nose
        # nose
        d=smin(d,t_(X,y,z,[(0,-.0955,1.7395),(0,-.1020,1.7260),(0,-.1095,1.7100),(0,-.1170,1.6945)],[.0060,.0052,.0056,.0064]),.007)
        d=smin(d,ell(X,y,z,(.0016,-.1168,1.6895),(.0074,.0080,.0066)),.006)
        d=smin(d,t_(X,y,z,[(.0060,-.096,1.722),(.0080,-.1015,1.704),(.0092,-.1070,1.692)],[.0045,.0064,.0058]),.009)
        d=smin(d,ell(X,y,z,(.0112,-.1055,1.6900),(.0050,.0088,.0054)),.007)
        d=smin(d,t_(X,y,z,[(0,-.1155,1.6850),(0,-.1050,1.6805)],[.0040,.0042]),.005)
        d=smax(d,-ell(X,y,z,(.0068,-.1080,1.6810),(.0032,.0052,.0026)),.0025)
        # mouth, chin
        d=smin(d,ell(X,y,z,(0,-.0850,1.6625),(.0320,.0205,.0200)),.014)
        d=smin(d,t_(X,y,z,[(0,-.1045,1.6642),(.0055,-.1050,1.6652),(.015,-.1018,1.6640),(.0290,-.0905,1.6598)],[.0030,.0032,.0026,.0008]),.0032)
        d=smin(d,t_(X,y,z,[(0,-.1038,1.6548),(.011,-.1026,1.6549),(.0275,-.0910,1.6585)],[.0045,.0042,.0010]),.0035)
        d=smax(d,-t_(X,y,z,[(0,-.1115,1.6465),(.016,-.1060,1.6475)],[.0050,.0030]),.007)
        d=smin(d,ell(X,y,z,(.0040,-.0895,1.6290),(.0120,.0130,.0100)),.012)
        d=smin(d,ell(X,y,z,(.0425,-.022,1.662),(.0080,.022,.0120)),.026)          # corner of the jaw
        fr=ss(-.055,-.070,y); G=lambda P,w,h: h*np.exp(-(line(X,z,P)/w)**2)*fr          # pressed in lines: mouth, philtrum, frown, fold beside the mouth
        d=d+G(s.M,.00115,.0028)*(.12+.88*ss(.0305,.0200,X))+G([(0,1.6770),(0,1.6695)],.0022,.0009)+G([(.0185,1.6900),(.0290,1.6740),(.0350,1.6600)],.0035,.0006)
        # lids round the ball
        b=ln(X-EY[0],y-EY[1],z-EY[2]); op=s.opening(X,z); lid=b-(ER+.0016); lid=np.where(y<EY[1],lid,np.maximum(lid,y-EY[1]))
        d=smin(d,lid,.0035); cut=np.maximum(op,y-EY[1]); d=smax(d,-np.maximum(cut,-.02),.0009); d=np.maximum(d,-(np.maximum(b-ER-.0002,y-EY[1]-.004)))
        d=smin(d,ell(X,y,z,(.0146,-.0900,1.7249),(.0022,.0030,.0016)),.002)          # inner corner
        # ear
        yy=y+(z-1.71)*.22; xx=X-.0665-np.clip(y+.008,0,.03)*.42          # leans back, stands off a little behind
        def E_(c,r): return ell(xx,yy,z,c,r)
        e=smin(E_((0,.006,1.7180),(.0042,.0165,.0230)),E_((0,.000,1.6950),(.0038,.0075,.0085)),.008)
        e=smax(e,-E_((.0050,.005,1.7200),(.0046,.0118,.0172)),.0025); e=smin(e,t_(xx,yy,z,[(.0010,-.002,1.7290),(.0012,.0085,1.7230),(.0010,.0075,1.7050)],[.0018,.0024,.0018]),.003); e=smax(e,-E_((.0045,-.001,1.7100),(.0060,.0052,.0085)),.003); e=smin(e,E_((.0016,-.0075,1.7090),(.0026,.0028,.0042)),.003)
        d=smin(d,e,.004)
        # neck
        n=cone(X,y,z,(0,.020,1.68),(0,.030,1.49),.0500,.0560); n=smin(n,t_(X,y,z,[(.052,.018,1.69),(.040,-.008,1.60),(.014,-.026,1.51)],[.008,.009,.008]),.014); n=smin(n,ell(X,y,z,(0,-.0340,1.588),(.007,.006,.012)),.016)
        return smin(d,n,.010)
    def skinpaint(s,x,y,z,n):
        X=np.abs(x); nx=n[:,0]*np.sign(x); q_=lambda e:np.clip(1-s.skin(x+n[:,0]*e,y+n[:,1]*e,z+n[:,2]*e)/e,0,1); ao,fine=q_(.0075),q_(.0022)
        m=noise(x,y,z,.011,3)*.6+noise(x,y,z,.004,4)*.4; front=ss(-.03,-.06,y)
        c=mix(s.c['skin']*.93,np.minimum(s.c['skin']*1.10,1),ss(.3,.7,m)); c=mix(c,np.minimum(s.c['skin']*1.18,1),.4*ss(1.742,1.765,z)*front*ss(.055,.02,X))
        red=.22*np.exp(-((X-.043)**2+(z-1.697)**2)/.020**2)+.55*np.exp(-(X**2+(z-1.689)**2)/.011**2)+.30*np.exp(-((z-1.628)/.011)**2-(X/.03)**2)+.0; c=mix(c,C('#d98d74'),np.clip(red*front+.35*ss(.064,.072,X)*ss(-.03,-.01,y)*ss(.05,.02,y),0,.6))
        c=mix(c,C('#a8614c'),.50*ss(.15,.65,ao)*front*ss(.066,.040,X)+.0*X); c=mix(c,C('#6b2f25'),.8*ss(.25,.75,fine)*front)
        c=mix(c,C('#b9785f'),.40*ss(1.632,1.617,z)*ss(1.53,1.60,z)); c=mix(c,C('#c08a72'),.45*ss(1.612,1.60,z))
        c=mix(c,C('#c98a72'),-.0+.05*np.exp(-((X-.052)/.010)**2-((z-1.683)/.016)**2)*front)          # hollow cheek
        # lips
        up=np.interp(X,[0,.006,.015,.029],[1.6660,1.6674,1.6660,1.6602]); dn=np.interp(X,[0,.011,.0275],[1.6512,1.6516,1.6582]); lip=ss(.0010,-.0010,np.maximum(z-up,dn-z))*ss(.0305,.027,X)*front
        c=mix(c,mix(s.c['lips']*1.25,s.c['lips'],(z>1.6602).astype(F)),.7*lip); c=mix(c,C('#4a1d17'),np.exp(-(line(X,z,s.M)/.0007)**2)*front*.9*(.15+.85*ss(.0305,.0230,X)))
        # eyes: lash line, lids
        o=s.opening(X,z); near=(y<-.072)&(y>-.105); mid=(np.interp(X,s.U[:,0],s.U[:,1])+np.interp(X,s.L[:,0],s.L[:,1]))/2; u=(z>mid)
        c=mix(c,C('#6b3a2d'),near*.60*ss(.0050,.0008,o)); c=mix(c,C('#1c0f0c'),near*np.where(u,ss(.0027,.0015,o),.70*ss(.0009,.0003,o)))
        c=mix(c,C('#2c130e'),near*.30*ss(.0125,.0045,o)*u*ss(.007,.013,X)*ss(.057,.045,X))          # shade between lid and brow
        # brows: single hairs
        b=poly(X,z,s.B); q=(X-.0085)/.045; st=noise(X*1.0+z*(.9-1.5*q),z*0,X*0,.0011,8); c=mix(c,s.c['brows'],near*ss(.0014,-.0012,b+.0018*(st-.45))*(.94+.06*st))
        c=mix(c,s.c['scalp'],.80*ss(.0035,-.0050,s.region(x,y,z)+.004*(noise(x,y,z,.0016,9)-.5)))          # scalp under the hair: pale, no dark slit
        return dict(col=c*(.84+.16*ss(1.725,1.705,z)*ss(.018,.040,X))[:,None],emit=c*(.05*front)[:,None],rough=np.clip(.50-.10*np.exp(-(X/.02)**2)*front-.04*lip+.1*m,.3,.7))
    def eye(s,x,y,z):
        X=np.abs(x); d=ln(X-EY[0],y-EY[1],z-EY[2])-ER; return smin(d,ln(X-IC[0],y-EY[1]+.0098,z-IC[1])-.0058,.001)          # with the cornea
    def eyepaint(s,x,y,z,n):
        X=np.abs(x); r=np.hypot(X-IC[0],z-IC[1]); a=np.arctan2(z-IC[1],X-IC[0]); k=noise(np.cos(a),np.sin(a),r*0,.09,5)
        c=mix(C('#e6e0da'),C('#8f6a60'),.6*ss(.009,.015,r)); ir=mix(s.c['iris'],s.c['iris']*.25,ss(.0032,.0062,r)); ir=mix(ir,np.minimum(s.c['iris']*2.2,1),.35*k*ss(.0060,.0036,r)); c=mix(ir,c,ss(.0061,.0068,r)); c=mix(C('#020202'),c,ss(.0024,.0030,r))
        o=np.interp(X,s.U[:,0],s.U[:,1])-z; c=c*(.35+.65*ss(.0000,.0030,o))[...,None]
        gl=ss(.0008,.0003,np.hypot(x-np.sign(x)*IC[0]-.0016,z-EY[2]+.0012)); return dict(col=mix(c*.72,(.6,.6,.6),gl),rough=.30,emit=gl[...,None]*np.array([.10,.10,.10],F))
    def parts(s,head='head',eyes='eyes',h=.0009):
        for nm,f,lo,hi,hh,pt in ((head,s.skin,(-.09,-.14,1.50),(.09,.11,1.87),h,s.skinpaint),(eyes,s.eye,(-.048,-.10,1.712),(.048,-.06,1.748),.0005,s.eyepaint)):
            V,Q=mesh(f,lo,hi,hh); N=normals(f,V,.0006)
            with ThreadPoolExecutor(TH) as ex: L=list(ex.map(lambda k:{a:np.broadcast_to(np.asarray(v,F),(len(k),3) if a in('col','emit') else (len(k),)) for a,v in pt(*V[k].T,N[k]).items()},np.array_split(np.arange(len(V)),max(1,len(V)//20000))))
            save(nm,s.out(V),Q,{a:np.concatenate([l[a] for l in L]) for a in L[0]})
