# hair_ren.py: Ren's hair, lock by lock: short at the sides and the back, longer on top, parted on his left and swept across the forehead. Dark brown with bronze lights.
from lib import *; import head as hd, hair as hb
from hair import Pile,ribbon,bezier,LOCK
atlas=hb.atlas; SIDE=-1.   # the hair on top falls to his right
def make(HP,HT,HN,J,ey,one,name):
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    M=HP*1000-[0,ey,0]; bv=BVHTree.FromPolygons([Vector(v) for v in M],HT.tolist()); rg=np.random.default_rng(5); pl=Pile(); C=np.array([0,40,42.]); u_=lambda v: v/np.maximum(np.linalg.norm(v),1e-9)
    def out(d,far=260.): h=bv.ray_cast(Vector(C+d*far),Vector(-d),far)[0]; return np.array(h) if h is not None else C+d*85
    def near(p): h=bv.find_nearest(Vector(p)); q=np.array(h[0]); n=u_(q-C)*.75+u_(np.array(h[1])*np.sign(np.array(h[1])@(q-C)))*.25; return q,u_(n)
    az=lambda p: np.degrees(np.arctan2(abs(p[0]),p[2]-45)); hl=lambda p: np.interp(az(p),*np.array(hd.HAIR_M).T); lt=lambda t,v: np.interp(t,np.linspace(0,1,len(v)),v)
    def comb(root,way,L,w,off,col,n=9,nx=3,arch=.45,twist=0.,tipw=.0,v1=.8):
        "a lock that starts at root and follows way(p), at a height off (along its length) over the scalp"
        c=[];no=[]; q,nn=near(root); d=None; t=np.linspace(0,1,n); o=lt(t,off)
        for i in range(n):
            c.append(q+nn*o[i]); no.append(nn); v=way(q); v=v-nn*(v@nn); v=u_(v); d=v if d is None else u_(.45*d+.55*v); q,nn=near(q+d*L/(n-1))
        c=np.array(c); c=.25*np.r_[c[:1],c[:-1]]+.5*c+.25*np.r_[c[1:],c[-1:]]; ribbon(pl,c,np.array(no),np.interp(t,[0,.25,.6,.85,1],np.array([.7,1,.86,.46,tipw])*w),LOCK[col],arch,nx=nx,twist=twist,v0=rg.uniform(.04,.14),v1=v1*rg.uniform(.85,1.15))
    # ---- short hair at the sides and the back: small locks that lie down and back, longer the higher they grow ----
    pts=[]; g=np.pi*(3-5**.5)
    for i in range(1900):
        y=1-2*(i+.5)/1900; r=np.sqrt(1-y*y); d=np.array([r*np.cos(i*g),y,r*np.sin(i*g)]); p=out(d)
        if p[1]<hl(p)+(9 if az(p)>112 else 1.5) or (p[1]>84 and p[2]>-20 and abs(p[0])<44) or p[1]>106: continue
        if az(p)<40: continue
        pts.append(p)
    pts.sort(key=lambda p:p[1])
    for p in pts:
        a=az(p); up=np.clip((p[1]-hl(p))/85,0,1); sg=np.sign(p[0]) or 1; b=S(95,150,a); way=lambda q,b=b,sg=sg: np.array([sg*.10*(1-b)-.12*sg*b,-.85-.15*b,-.62*(1-b)-.05*b]); L=16+36*up+rg.normal()*2; comb(p+rg.normal(size=3)*2.0,lambda q: way(q)+rg.normal(size=3)*.05,L,6.0+6*up,[.5,1.6+3.0*up,2.0+5.5*up,1.5+4.6*up],int(rg.integers(1,3)),n=5,arch=.16,twist=rg.normal()*.12,v1=.46)
    # ---- the top: locks that leave the parting, follow the head and end in points: across the forehead, over the sides and down the back ----
    ang=lambda p: u_(p-C)
    def arc(a,b,off,w,col,n=11,bend=0.,arch=.40,tw=0.,v=(.04,.62)):
        d0,d1=ang(a),ang(b); th=np.arccos(np.clip(d0@d1,-1,1)); ax_=u_(np.cross(d0,d1)); c=[];no=[]; t=np.linspace(0,1,n); o=lt(t,off)
        for i,k in enumerate(t): d=(np.sin((1-k)*th)*d0+np.sin(k*th)*d1)/np.sin(th); d=u_(d+ax_*bend*np.sin(np.pi*k)); p=out(d); c.append(p+d*o[i]); no.append(d)
        c=np.array(c); c=.25*np.r_[c[:1],c[:-1]]+.5*c+.25*np.r_[c[1:],c[-1:]]; ribbon(pl,c,np.array(no),np.interp(t,[0,.2,.6,.85,1],np.array([.55,1,.90,.46,.0])*w),LOCK[col],arch,nx=5,twist=tw,v0=v[0],v1=v[1])
    part=lambda z: np.array([np.interp(z,[-20,90],[10,25])*-SIDE,125.,z]); aa=np.radians(np.arange(-180,180,8.5)); tipy=lambda d: np.interp(abs(d),[0,20,40,62,80,110,140,180],[31,30,28,25,30,42,46,40])
    for lay_,(up,of,w,cols) in enumerate(((0,0,18,(0,1)),(7,3.5,17,(0,1,2)),(17,6.5,15,(1,2)),(29,9.,13,(1,2)))):
        for a in aa+lay_*.05:
            a=a+rg.normal()*.03; dg=np.degrees(a)*-SIDE; near_part=np.exp(-((dg-19)/15)**2); y=tipy(dg)+up+30*near_part+rg.normal()*(3.2+1.6*lay_); f=np.array([np.sin(a),0,np.cos(a)]); lo,hi=C.copy(),None
            q=out(u_(np.array([f[0]*90,y-C[1],f[2]*90]))); q=out(u_(np.array([f[0]*np.hypot(q[0],q[2]-C[2]),y-C[1],f[2]*np.hypot(q[0],q[2]-C[2])])))
            z0=np.interp(abs(dg),[0,40,80,120,180],[74,58,30,2,-14])+rg.normal()*5; r=part(z0); r[0]+=rg.normal()*2.; r=near(r)[0]; front=S(75,35,abs(dg)); tall=(.72+.62*front+.30*S(120,160,abs(dg)))*(1+.10*lay_)
            arc(r-(r-C)*0+SIDE*np.array([rg.uniform(1,5),0,0])*(1 if dg<17 else -1)*-1,q,[2.5+lay_,(9+of)*tall,(11+of)*tall,8+of*.9,(3.0+of*.55)+rg.uniform(0,2.6)+rg.uniform(0,5)*(lay_>1)],w*rg.uniform(.85,1.15),int(rg.choice(cols)),bend=(.24*front+.05)*SIDE*-1*rg.uniform(.4,1.4)*(1 if dg<17 else -1),tw=rg.normal()*.22,v=(.05+.03*lay_,rg.uniform(.50,.72)))
    P=(np.concatenate(pl.P)+[0,ey,0])/1000; return dict(P=P,N=np.concatenate(pl.N),U=np.concatenate(pl.U),W=np.tile(one('head'),(len(P),1)),I=np.concatenate(pl.I))
