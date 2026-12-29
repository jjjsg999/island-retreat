# hair_life.py: hair like life: parted at one side, swept over the temples and back into a ponytail. A thin sheet lies close to the skull and thins out at the hairline; locks lie over it.
from hair import *
import hair as h0
PART=15.   # where the parting is, in degrees from the middle, on her left
def atlas(OUT,Z=1024):
    h0.atlas(OUT,Z); a=cv2.imread(OUT+'-opacity_color.webp',cv2.IMREAD_UNCHANGED).astype(np.float32)/255; rg=np.random.default_rng(12); w=int(Z*.25); yy=np.linspace(0,1,Z)[:,None]
    # the sheet: an even dark brown with fine strands, and strands that end one by one at the hairline
    s=np.zeros((Z,w),np.float32)
    for sg,k in ((.8,1.),(2.2,.8),(6.,.6)): q=cv2.GaussianBlur(rg.normal(size=(1,w)).astype(np.float32),(0,0),sg); q2=cv2.GaussianBlur(rg.normal(size=(1,w)).astype(np.float32),(0,0),sg); t=np.sin(yy*2.4+rg.uniform(0,6))*.5+.5; s+=k*(q/q.std()*t+q2/q2.std()*(1-t))
    s/=s.std(); g=np.clip(.52+.12*s+.12*np.exp(-((yy-.55+.03*s)/.12)**2),0,1); c=ROOT+(MID-ROOT)*np.minimum(g/.5,1)[...,None]+(TIP-MID)*np.maximum((g-.5)/.5,0)[...,None]; end=rg.uniform(.80,1.0,size=(1,w)).astype(np.float32); end=cv2.GaussianBlur(end,(0,0),1.6); end=(end-end.min())/(end.max()-end.min())*.12+.88
    a[:,:w,:3]=c[...,::-1]*(.80+.20*S(0,.12,yy))[...,None]; a[:,:w,3]=S(.010,-.010,yy-end)
    # the locks that are swept back: their edges are single hairs, not a cut line
    for i in (1,2,3):
        x0,x1=int(LOCK[i][0]*Z)+1,int(LOCK[i][1]*Z)-1; m=x1-x0; u=1-np.abs(np.linspace(-1,1,m))[None]; r1=cv2.GaussianBlur(rg.uniform(size=(1,m)).astype(np.float32),(0,0),.9); r1=(r1-r1.min())/(r1.max()-r1.min()); r2=cv2.GaussianBlur(rg.uniform(size=(1,m)).astype(np.float32),(0,0),.9); r2=(r2-r2.min())/(r2.max()-r2.min()); t=np.sin(yy*7+rg.uniform(0,6))*.5+.5; a[:,x0:x1,3]=np.minimum(np.clip((u-(.50*(r1*t+r2*(1-t))))*9+.5,0,1),np.where(yy>.8,a[:,x0:x1,3],1))
    cv2.imwrite(OUT+'-opacity_color.webp',np.clip(a*255+.5,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
def make(HP,HT,HN,J,ey,one,name):
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    M=HP*1000-[0,ey,0]; bv=BVHTree.FromPolygons([Vector(v) for v in M],HT.tolist()); rg=np.random.default_rng(11); pl=Pile()
    def out(d,far=260.): h=bv.ray_cast(Vector(C+d*far),Vector(-d),far); return np.array(h[0]) if h[0] is not None else C+d*85
    HAIRL=np.array(getattr(hd,who.ME['look']['hairline'])); hl=lambda p: np.interp(np.degrees(np.arctan2(abs(p[0]),p[2]-45)),*HAIRL.T)
    e1=np.array([1,0,0.]); e2=np.cross(KD,e1); K=out(KD); dirn=lambda th,f: np.cos(th)*KD+np.sin(th)*(np.cos(f)*e1+np.sin(f)*e2); sph=lambda az,el:(lambda a,e:np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]))(np.radians(az),np.radians(el))
    def edge(az):   # how high the hairline is there, as an angle
        for el in np.arange(-60,60,.5):
            p=out(sph(az,el))
            if p[1]>hl(p): return el
        return 0
    # ---- the sheet, from the tie out to just past the hairline ----
    nf,ns=180,26; fs=np.linspace(0,2*np.pi,nf+1); th_=np.zeros(nf+1)
    for i,f in enumerate(fs):
        for th in np.arange(.25,2.8,.02):
            p=out(dirn(th,f))
            if p[1]<hl(p)-1.5: break
        th_[i]=th
    th_[-1]=th_[0]; q=cv2.GaussianBlur(np.r_[th_[:-1]]*0+np.r_[th_[:-1]],(0,0),1.) if 0 else th_[:-1]; q=cv2.GaussianBlur(np.r_[q,q,q].astype(np.float32)[None],(0,0),2.0)[0][nf:2*nf]; th_=np.r_[q,q[0]]; s_=np.linspace(0,1,ns); P=np.zeros((nf+1,ns,3)); fr=np.random.default_rng(3); amp=[(k,fr.normal()/k**.4,fr.uniform(0,6.28)) for k in (5,8,11,17,23,31,41)]; ridge=lambda f,s: sum(a*np.cos(k*f+p+s*1.4) for k,a,p in amp)/2.2
    for i,f in enumerate(fs):
        for j,s in enumerate(s_): d=dirn(.10+(th_[i]-.10)*s,f); P[i,j]=out(d)+d*(.45+3.6*np.sin(np.pi*min(1,(1-s)*1.1))**.8+ridge(f,s)*.9*S(1,.7,s)*S(0,.15,s)+7*S(.16,0,s))
    g=grid(nf+1,ns); Ng=normals(P.reshape(-1,3),g).reshape(nf+1,ns,3); Ng[0]=Ng[-1]=(Ng[0]+Ng[-1]); Ng=Ng*np.sign((Ng*(P-C)).sum(-1,keepdims=True)); k=fs/(2*np.pi)*18; tw=np.abs((k%2)-1); U=np.stack([np.broadcast_to((SHEET[0]+.004+(SHEET[1]-SHEET[0]-.008)*tw)[:,None],(nf+1,ns)),np.broadcast_to(s_[None],(nf+1,ns))],-1); pl.add(P.reshape(-1,3),Ng.reshape(-1,3),U.reshape(-1,2),g,np.zeros((nf+1)*ns)); shell=BVHTree.FromPolygons([Vector(v) for v in P.reshape(-1,3)],g.tolist())
    def on(d,k): h=shell.ray_cast(Vector(C+d*260),Vector(-d),260)[0]; p=np.array(h) if h is not None else out(d); q_=out(d); p=p if (p-C)@d>(q_-C)@d else q_; return p+d*k
    from scipy.interpolate import CubicSpline
    tie=np.degrees(np.arcsin(KD[1]))
    def sweep(sg,k,w,col,layer,jit=1.,close=1.):
        "one lock: from the parting (k = 0 at the forehead, 1 near the crown), over the temple, above the ear, back to the tie"
        a0=PART+sg*(1.+2.2*rg.uniform()); e0=edge(PART)+2+k*62; E70=edge(sg*68); E100=edge(sg*98)
        A=[a0,a0+sg*(16+10*k)*close,sg*(66+8*k),sg*(100+16*k),sg*(140+14*k),sg*180]; L=[e0,e0+(4*(1-k)-6*k),E70+3+(1-(1-k)**1.4)*(56-E70),max(E100+9,17)+k*32,26+k*24,tie+3]; A=np.array(A)+np.r_[0,rg.normal(size=4)*1.6,0]*jit; L=np.array(L)+np.r_[0,rg.normal(size=4)*1.5,0]*jit; t=np.array([0,.14,.42,.62,.84,1.]); ts=np.linspace(0,.985,24); az=CubicSpline(t,A)(ts); el=CubicSpline(t,L)(ts); c=[];no=[]; lift=np.interp(ts,[0,.08,.22,.5,.85,1],[.4,3.2,4.6,2.6,1.8,5.])*(1-.35*k)+layer
        for x_,y_,l in zip(az,el,lift): d=sph(x_,y_); c.append(on(d,l)); no.append(d)
        c=np.array(c); c[1:-1]=.25*c[:-2]+.5*c[1:-1]+.25*c[2:]; ribbon(pl,c,np.array(no),np.interp(ts,[0,.10,.45,.85,1],[.55,1,1.05,.75,.45])*w,col,arch=.10,nx=5,v0=.04,v1=.78,twist=sg*rg.normal()*.05)
        # no edge of a lock ever dips into the skin
        q=pl.P[-1]
        for i,p in enumerate(q): d=p-C; r=np.linalg.norm(d); d/=r; need=(out(d)-C)@d+1.7+.4*layer; q[i]=C+d*max(r,need)
    for sg in (1,-1):
        for j in range(15): sweep(sg,(j/14)**1.1,26,LOCK[1],0.)
        for j in range(22): sweep(sg,rg.uniform(0,1)**1.2,rg.uniform(9,15),LOCK[rg.integers(1,4)],rg.uniform(.7,1.5),1.7)
        for j in range(7): sweep(sg,rg.uniform(0,.16),rg.uniform(8,13),LOCK[rg.integers(1,3)],rg.uniform(.3,1.),.6,close=.45)
    # ---- fine short hairs at the edge of the forehead and in front of the ears ----
    for _ in range(240):
        az=rg.choice([rg.uniform(-60,60),rg.uniform(58,82)*rg.choice([-1,1])]); e0=edge(az)+rg.uniform(-.5,4.5); sg=1 if az>PART else -1; ln=rg.uniform(6,17); go=rg.normal()*4+sg*rg.uniform(1,7); up=rg.uniform(4,13); t=np.linspace(0,1,5); c=np.array([out(sph(az+go*q*q,e0+up*q*(ln/14)))+sph(az,e0)*(.25+1.6*q) for q in t]); ribbon(pl,c,np.array([sph(az,e0)]*5),np.array([.26,.25,.22,.15,.05])*rg.uniform(.7,1.2),DARKTIP,arch=0,nx=2,v0=.5,v1=.5)
    return tail(pl,K,J,ey,one,rg)
