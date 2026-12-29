# hair.py: styled hair, lock by lock: drawn back to a high ponytail, with a side-swept fringe and long locks at the temples
from lib import *; import head as hd, who
HS_=who.ME.get('hairset',dict(root='0C0807',mid='221612',tip='553929',band='26262C',dip=0.,fringe=0)); ROOT,MID,TIP,BAND=[hx(HS_[k]) for k in ('root','mid','tip','band')]; SHEET=(.0,.25); LOCK=[(.25+.105*i,.25+.105*(i+1)) for i in range(5)]; WISP=(.78,.90); DARKU,BANDU=(.97,.03),(.97,.14); DARKTIP=(.955,.985)
C=np.array([0,38,45.]); KD=np.array([0,.50,-.866])
DIP=HS_['dip']   # how much of the ends is dyed
def atlas(OUT,Z=1024):
    rg=np.random.default_rng(7); a=np.zeros((Z,Z,4),np.float32); yy=np.linspace(0,1,Z)[:,None]
    def streaks(w,n,seed):
        r=np.random.default_rng(seed); s=np.zeros((Z,w),np.float32)
        for sg,k in ((1.0,1.),(2.6,.9),(7,.8)): q=cv2.GaussianBlur(r.normal(size=(1,w)).astype(np.float32),(0,0),sg); q=q/q.std(); q2=cv2.GaussianBlur(r.normal(size=(1,w)).astype(np.float32),(0,0),sg); q2/=q2.std(); t=(np.sin(yy*3.1+r.uniform(0,6))*.5+.5); s+=k*(q*t+q2*(1-t))
        return s/s.std()
    def tone(v): return np.where((v<.45)[...,None],ROOT+(MID-ROOT)*(v/.45)[...,None],MID+(TIP-MID)*((v-.45)/.55)[...,None])
    # the drawn-back sheet: v = 0 at the tie, 1 at the hairline, with a soft band of light across it
    w=int(Z*.25); s=streaks(w,0,1); v=np.broadcast_to(yy,(Z,w)); b=np.exp(-((v-.56+.035*s)/.085)**2); g=.40+.05*np.cos(v*6.28)+.10*s+.30*b; g=g*S(1.02,.90,v)*.9+.1*g; a[:,:w,:3]=tone(np.clip(g,0,1)); a[:,:w,:3]*=(.70+.30*S(0,.12,v))[...,None]; a[:,:w,3]=1
    for i,(u0,u1) in enumerate(LOCK):
        x0,x1=int(u0*Z),int(u1*Z); w=x1-x0; s=streaks(w,0,20+i); u=np.linspace(-1,1,w)[None]; v=np.broadcast_to(yy,(Z,w)); base=[.12,.26,.36,.44,.50][i]; b=np.exp(-((v-.34+.03*s)/.09)**2); g=base+.34*v+.11*s+.20*b*(i>0); c=tone(np.clip(g,0,1))*((1-.30*np.abs(u)**3)*(.45+.55*S(0,.20,v)))[...,None]; edge=1-np.abs(u); fr=s*.05; tip=S(1.05,.97,v+.03*s*.6); al=((edge+fr*.6)>.06+.10*S(.6,1,v)).astype(np.float32)*(tip>.35); dip=S(.55,1.0,v+.05*s)*(i>2)*DIP; c=over(c,hx('2FA6C4')*(.80+.20*np.clip(s,-1,1))[...,None],dip); a[:,x0:x1,:3]=c; a[:,x0+1:x1-1,3]=cv2.GaussianBlur(al,(0,0),.7)[:,1:-1]
    x0,x1=int(WISP[0]*Z),int(WISP[1]*Z); w=x1-x0; al=np.zeros((Z,w),np.float32)
    for k in range(5): x=rg.uniform(.15,.85)*w; pts=np.stack([x+np.sin(np.linspace(0,1,40)*rg.uniform(2,5)+rg.uniform(0,6))*w*.10,np.linspace(0,rg.uniform(.7,1),40)*Z],1); cv2.polylines(al,[np.round(pts*16).astype(np.int32)],False,1.,4,cv2.LINE_AA,4)
    a[:,x0:x1,:3]=tone(np.clip(.35+.4*np.broadcast_to(yy,(Z,w)),0,1)); a[:,x0:x1,3]=al
    m=a[...,3]<.05; col=a[...,:3].copy(); a[...,:3]=col; x=int(.93*Z); a[:,x:,3]=1; a[:int(.08*Z),x:,:3]=hx('24161A')*(.8 if HS_['fringe'] else .55); a[int(.08*Z):int(.2*Z),x:,:3]=BAND; a[int(.2*Z):,x:,:3]=ROOT
    save(OUT+'-opacity_color.webp',a,90)
class Pile:
    def __init__(s): s.P=[];s.N=[];s.U=[];s.I=[];s.T=[];s.n=0
    def add(s,P,N,U,I,T): s.P.append(P);s.N.append(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9));s.U.append(U);s.I.append(I+s.n);s.T.append(T);s.n+=len(P)
def grid(a,b): i=np.arange(a-1)[:,None]*b+np.arange(b-1)[None]; i=i.ravel(); return np.concatenate([np.stack([i,i+b,i+b+1],1),np.stack([i,i+b+1,i+1],1)])
def bezier(p,n): 
    p=np.array(p,float); t=np.linspace(0,1,n)[:,None]
    from scipy.special import comb
    m=len(p)-1; return sum(comb(m,i)*(1-t)**(m-i)*t**i*p[i] for i in range(m+1))
def ribbon(pl,c,nor,w,col,arch=.35,nx=5,soft=.6,tail=0.,v0=0.,v1=1.,twist=0.):
    "a lock along the points c. nor: which way it faces at each point; w: its width at each point; arch: how round it is across"
    n=len(c); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); nn=nor-t*(nor*t).sum(1,keepdims=True); nn/=np.linalg.norm(nn,axis=1,keepdims=True); s=np.cross(t,nn); u=np.linspace(-1,1,nx); a=twist*np.linspace(0,1,n)[:,None]; s,nn=s*np.cos(a)+nn*np.sin(a),nn*np.cos(a)-s*np.sin(a); hw=(np.asarray(w)/2)[:,None,None]
    P=c[:,None]+s[:,None]*u[None,:,None]*hw-nn[:,None]*(u[None,:,None]**2)*hw*arch; N=nn[:,None]+s[:,None]*u[None,:,None]*arch*1.6*soft; U=np.stack([np.broadcast_to(col[0]+(col[1]-col[0])*(u*.5+.5),(n,nx)),np.broadcast_to((v0+(v1-v0)*np.linspace(0,1,n))[:,None],(n,nx))],-1); T_=np.broadcast_to(np.asarray(tail,float).reshape(-1,1) if np.ndim(tail) else np.full((n,1),tail),(n,nx)); pl.add(P.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),grid(n,nx),T_.reshape(-1))
def make(HP,HT,HN,J,ey,one,name):
    import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
    M=HP*1000-[0,ey,0]; bv=BVHTree.FromPolygons([Vector(v) for v in M],HT.tolist()); rg=np.random.default_rng(11); pl=Pile()
    def out(d,far=260.):  # the scalp in one direction from the middle of the skull
        o=C+d*far; h=bv.ray_cast(Vector(o),Vector(-d),far); return np.array(h[0]) if h[0] is not None else C+d*85
    def near(p): h=bv.find_nearest(Vector(p)); q=np.array(h[0]); n=np.array(h[1]); n=n if n@(q-np.array([0,min(q[1],30),45.]))>0 else -n; return q,n
    hl=lambda p: np.interp(np.degrees(np.arctan2(abs(p[0]),p[2]-45)),*np.array(hd.HAIRLINE if HS_['fringe'] else hd.HAIR_W).T)
    e1=np.array([1,0,0.]); e2=np.cross(KD,e1); K=out(KD); dirn=lambda th,f: np.cos(th)*KD+np.sin(th)*(np.cos(f)*e1+np.sin(f)*e2)
    # ---- the drawn-back hair: lines from the tie out to the hairline ----
    nf,ns=180,30; fs=np.linspace(0,2*np.pi,nf+1); base=np.zeros((nf+1,ns,3)); th_=np.zeros(nf+1)
    for i,f in enumerate(fs):
        lo,hi=.25,2.75; 
        for th in np.arange(.25,2.8,.03):
            p=out(dirn(th,f)); 
            if p[1]<hl(p)-2: break
        th_[i]=th
    th_[-1]=th_[0]; q=np.r_[th_[:-1]]; q=cv2.GaussianBlur(np.r_[q,q,q].astype(np.float32)[None],(0,0),1.6)[0][nf:2*nf]; th_=np.r_[q,q[0]]
    s_=np.linspace(0,1,ns); fr=np.random.default_rng(3); amp=[(k,fr.normal()/k**.35,fr.uniform(0,6.28)) for k in (5,8,11,17,23,31,41)]; ridge=lambda f,s: sum(a*np.cos(k*f+p+s*1.4) for k,a,p in amp)/2.2
    P=np.zeros((nf+1,ns,3))
    for i,f in enumerate(fs):
        for j,s in enumerate(s_):
            th=.10+(th_[i]-.10)*s; d=dirn(th,f); p=out(d); lift=1.2+(8.5 if HS_['fringe'] else 7.)*np.sin(np.pi*min(1,(1-s)*1.12))**.8*(.55+.45*(p[1]>10)) if s<1 else .6; lift=lift*S(1.0,.86 if HS_['fringe'] else .74,s)+(.8 if HS_['fringe'] else .3); lift+=ridge(f,s)*1.25*S(1,.8,s)*S(0,.15,s)+7*S(.16,0,s); P[i,j]=p+d*lift
    g=grid(nf+1,ns); Ng=normals(P.reshape(-1,3),g); Ng=Ng.reshape(nf+1,ns,3); Ng[0]=Ng[-1]=(Ng[0]+Ng[-1]); sgn=np.sign((Ng*(P-C)).sum(-1,keepdims=True)); Ng=Ng*sgn; k=fs/(2*np.pi)*22; tw=np.abs((k%2)-1); U=np.stack([np.broadcast_to((SHEET[0]+.004+(SHEET[1]-SHEET[0]-.008)*tw)[:,None],(nf+1,ns)),np.broadcast_to(s_[None],(nf+1,ns))],-1); pl.add(P.reshape(-1,3),Ng.reshape(-1,3),U.reshape(-1,2),g,np.zeros((nf+1)*ns))
    shell=BVHTree.FromPolygons([Vector(v) for v in P.reshape(-1,3)],g.tolist())
    # looser strands lying on it
    for _ in range(70):
        f=rg.uniform(0,2*np.pi); i=np.interp(f,fs,th_); a,b=rg.uniform(.0,.25),rg.uniform(.6,1.0); c=[];no=[]; df=rg.normal()*.10
        for s in np.linspace(b,a,12):
            d=dirn(.10+(i-.10)*s,f+df*(s-a)); h=shell.ray_cast(Vector(C+d*260),Vector(-d),260)[0]; p=np.array(h) if h is not None else out(d); c.append(p+d*(.5+1.6*np.sin(np.pi*(s-a)/(b-a)))); no.append(d)
        ribbon(pl,np.array(c),np.array(no),np.interp(np.linspace(0,1,12),[0,.2,.8,1],[3,10,9,4])*rg.uniform(.7,1.2),LOCK[rg.integers(1,3)],arch=.15,nx=3,v0=.22)
    if not HS_['fringe']:
        # fine hairs along the hairline, so that it does not end like a cap
        for _ in range(560):
            f=rg.uniform(0,2*np.pi); i=np.interp(f,fs,th_); p=out(dirn(.10+(i-.10),f))
            if p[2]<30: continue
            a,b=rg.uniform(.50,.80),1+abs(rg.normal())*.011; c=[];no=[]; df=rg.normal()*.05
            for s in np.linspace(b,a,7):
                d=dirn(.10+(i-.10)*s,f+df*(b-s)*2); h=shell.ray_cast(Vector(C+d*260),Vector(-d),260)[0] if s<.985 else None; p=np.array(h) if h is not None else out(d); q=out(d); k=S(1.0,.90,s); c.append(q*(1-k)+p*k+d*(.35+.75*k)); no.append(d)
            ribbon(pl,np.array(c),np.array(no),np.interp(np.linspace(0,1,7),[0,.15,.6,1],[.25,1.3,4.0,2.0])*rg.uniform(.6,1.2),LOCK[rg.integers(0,3)],arch=.10,nx=3,v0=.10,v1=.45)
    # ---- the fringe and the locks at the temples ----
    def lay(ctrl,off,w,col,n=16,arch=.4,twist=0.,free=99.):
        c=bezier(ctrl,n); no=[]; o=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(off)),off)
        for i in range(n):
            q,nn=near(c[i]); d=c[i]-q; 
            if c[i][1]>-free: c[i]=q+nn*o[i]
            no.append(nn)
        c=.25*np.r_[c[:1],c[:-1]]+.5*c+.25*np.r_[c[1:],c[-1:]]; no=np.array(no); no=(np.r_[no[:1],no[:-1]]+no+np.r_[no[1:],no[-1:]])/3; ribbon(pl,c,no,np.interp(np.linspace(0,1,n),[0,.25,.6,.85,1],np.array([.55,1,.84,.36,.0])*w),col,arch,twist=twist)
    part=16.
    R=[(-4,30),(-15,19),(-27,12),(-40,13),(-51,6),(-60,-10),(-65,-30)]; L_=[(27,27),(40,20),(52,8),(62,-14)]
    for lay_,(cols,w,dy,of) in enumerate(() if not HS_['fringe'] else ((0,24,-2,0.),(2,19,0,2.0),(3,10,5,3.6))):
        for tips,sg in ((R,-1),(L_,1)):
            for i,(tx,ty) in enumerate(tips):
                k=i/(len(tips)-1); jx,jy=rg.normal()*2.2,rg.normal()*2.4; root=np.array([part+sg*(2+k*13)+rg.normal()*1.5,105-k*7,82-k*24]); m1=np.array([part+sg*(9+k*30),95-k*12,122-k*24]); m2=np.array([tx*.80+part*.2-sg*2,60-k*14,142-k*22]); tip=np.array([tx+jx,ty+jy+dy,140-k*40]); 
                lay([root,m1,m2,tip],[1.0,7.0+of,9.5+of,8.0+of,3.2+of*.6],w*rg.uniform(.85,1.12),LOCK[min(2,cols+rg.integers(0,2))],arch=.5,twist=rg.normal()*.25)
    for sg in (-1,1):
        for i,(k,ln,w,sw,zt) in enumerate(((0,-62,9,4,104),(.35,-104,13,0,100),(.6,-86,11,-3,92),(.9,-70,9,-5,86),(.2,-40,7,6,108)) if HS_['fringe'] else ((.5,-46,5.5,0,96),(.9,-66,6.5,-3,90),(.75,-30,4,2,94))):
            z0=88-k*12; root=[sg*(40+k*5),78-k*8,z0-12]; lay([root,[sg*(62+k*3),54-k*6,z0+2],[sg*(72+k*2),24,z0+4],[sg*(77-i*.6),-18,z0+3],[sg*(72+sw*.3),(-18+ln)/2-14,(z0+zt)/2+2],[sg*(58+sw),ln,zt]],[0,3,7.5+i*.5,7+i*.5,6+i*.4,5],w*rg.uniform(.95,1.1),LOCK[(1,2,1,0,2)[i]],n=24,arch=.55,free=46,twist=sg*rg.uniform(.1,.8))
        for i in range(3): root=[sg*rg.uniform(20,45),rg.uniform(66,74),100]; lay([root,[sg*58,50,96],[sg*70,0,92],[sg*rg.uniform(58,72),rg.uniform(-60,-20),96]],[3,12,10,9],10,WISP,arch=.2,free=40)
    return tail(pl,K,J,ey,one,rg)
def tail(pl,K,J,ey,one,rg):
    # ---- the tie and the ponytail ----
    out_=KD; T0=K+out_*10; mid=bezier([T0,T0+out_*34+[0,16,0],T0+[0,2,-66],T0+[0,-96,-62],T0+[0,-170,-60],T0+[0,-262,-44]],40); tt=np.linspace(0,1,40); tg=np.gradient(mid,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); sx=np.array([1,0,0.]); up=np.cross(tg,sx); rad=lambda t: np.interp(t,[0,.06,.25,.55,.8,1],[10,11,28,35,27,6]); tl=lambda t: S(.0,.10,t)
    n=14; ang=np.linspace(0,2*np.pi,n+1); Pc=np.array([[mid[i]+(sx*np.cos(a)*1.05+up[i]*np.sin(a)*.8)*rad(tt[i])*.72 for a in ang] for i in range(38)]); Nc=np.array([[sx*np.cos(a)+up[i]*np.sin(a) for a in ang] for i in range(38)]); Uc=np.array([[[LOCK[0][0]+.02+.065*abs((j/n*6)%2-1),tt[i]*.8] for j in range(n+1)] for i in range(38)]); pl.add(Pc.reshape(-1,3),Nc.reshape(-1,3),Uc.reshape(-1,2),grid(38,n+1),np.repeat(tl(tt[:38]),n+1))
    for k in range(96):
        a=k*2.39996+rg.normal()*.2; ring=1.0 if k<60 else .82; ln=rg.uniform(.72,1.0) if k<60 else rg.uniform(.85,1.0); t=np.linspace(.0,ln,18); i=t*39; mc=np.stack([np.interp(i,np.arange(40),mid[:,c]) for c in range(3)],1); uc=np.stack([np.interp(i,np.arange(40),up[:,c]) for c in range(3)],1); aa=a+.5*np.sin(t*5+k)*.35+t*.5; r=rad(t*(.80+.20/ln*ln))*ring*(1+.10*np.sin(t*9+k*1.7)); no=sx*np.cos(aa)[:,None]+uc*np.sin(aa)[:,None]; c=mc+(sx*np.cos(aa)[:,None]*1.05+uc*np.sin(aa)[:,None]*.8)*r[:,None]; c[:,0]+=6.5*np.sin(t*6.0+1)*S(.2,.8,t); ribbon(pl,c,no,np.interp(t/ln,[0,.15,.5,.85,1],[5,12,16,10,1.5])*rg.uniform(.75,1.15),LOCK[min(4,max(0,rg.integers(2,5) if k<60 else rg.integers(0,2)))],arch=.35,nx=3,tail=tl(t),twist=rg.normal()*.3)
    a1=np.linspace(0,2*np.pi,25); a2=np.linspace(0,2*np.pi,9); cB=T0+out_*4; u=np.cross(out_,sx); Pb=np.array([[cB+(sx*np.cos(a)+u*np.sin(a))*(11.5+4.2*np.cos(b))+out_*5.2*np.sin(b) for b in a2] for a in a1]); Nb=np.array([[(sx*np.cos(a)+u*np.sin(a))*np.cos(b)+out_*np.sin(b) for b in a2] for a in a1]); pl.add(Pb.reshape(-1,3),Nb.reshape(-1,3),np.tile(np.array(BANDU),(25*9,1)),grid(25,9),np.zeros(225))
    P=(np.concatenate(pl.P)+[0,ey,0])/1000; tw=np.concatenate(pl.T)[:,None]; J['tail']=(T0+[0,ey,0])/1000; W=one('head')*(1-tw)+one('tail')*tw
    return dict(P=P,N=np.concatenate(pl.N),U=np.concatenate(pl.U),W=W,I=np.concatenate(pl.I))
