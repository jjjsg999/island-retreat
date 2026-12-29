# make.py [size]: turns a finished figure that somebody supplied into a trainer. The steps before it are beside this file: dump, fit, wrap, repose, prep.
import sys,os,time; os.environ['WHO']='naomi'; HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,HERE)
from rig import *; import face as fc, head as hd, sport, shoe, who; from who import ME; from scipy.spatial import cKDTree
import prep
O=prep.O; Z=int(sys.argv[1]) if len(sys.argv)>1 else 2048; t0=time.time(); log=lambda *a: print(f'{time.time()-t0:5.1f}',*a,flush=True); OUT=mh.HERE+'out/'+ME['file']
d=np.load(O+'f3.npz'); B,W=d['B'],d['W']; J=dict(zip(KEEP,d['J'])); PAR=np.load(O+'par.npy',allow_pickle=True).item()
IX={n:i for i,n in enumerate(KEEP)}; u=np.load(O+'u.npz'); P,N,U,T_=u['P'],u['N'],u['U'],u['T']; K_=ME['kit']; K_['waist']=1.007-J['spine04'][1]
# the joints in the middle of a limb lie exactly on the line between its ends, or a turned leg would push the foot into the floor
for a_,m_,b_ in (('upperleg01','upperleg02','lowerleg01'),('lowerleg01','lowerleg02','foot'),('upperarm01','upperarm02','lowerarm01'),('lowerarm01','lowerarm02','wrist')):
    for s in ('.L','.R'): p0,p1=J[a_+s],J[b_+s]; e_=p1-p0; J[m_+s]=p0+e_*np.clip(((J[m_+s]-p0)@e_)/(e_@e_),.2,.8)
for s,g in (('L',1),('R',-1)): J['eye.'+s]=np.array([.033*g,1.537,.045])
AD,ADIR=arms(B,W,J,KEEP,PAR,HERE+'/arms/naomi.json'); LD,LDIR=arms(B,W,J,KEEP,PAR,HERE+'/arms/naomi.json','leg'); AD=np.concatenate([AD,LD],1)
one=lambda n:(lambda a:(a.__setitem__(IX[n],1.),a)[1])(np.zeros(len(KEEP)))
# ---- the parts that are ours: tights, socks, shoes, and hands with a little of the forearm in her own colours ----
along=lambda Q: prep.arm_along(Q,J); K_['guest']=lambda Q: np.where(np.abs(Q[...,0])>.24,along(Q)-(prep.WCUT-.009),-1.)
COL=u['col']; pos=u['pos']
# the tights end where her own waistband did, a little higher all round, so that none of it shows
turn=lambda x,z: np.degrees(np.arctan2(x,z+.04)); sh=(COL.mean(1)<.36)&(COL[:,2]>COL[:,0]-.03)&(pos[:,1]<1.06)&(np.abs(pos[:,0])<.24); a_=np.abs(turn(pos[:,0],pos[:,2])); bins=np.arange(0,181,7.5); edge=np.array([np.percentile(pos[sh&(np.abs(a_-b)<5),1],99.7) for b in bins]); edge=np.convolve(np.r_[edge[2:0:-1],edge,edge[-2:-4:-1]],[.1,.2,.4,.2,.1],'valid')+.007; print('waist',edge.round(3)); K_['line']=lambda x,z: np.interp(np.abs(turn(x,z)),bins,edge)
ar=(np.abs(pos[:,0])>.24)&(along(pos)>prep.WCUT-.035); near=cKDTree(pos[ar][::3]); nc=COL[ar][::3]; tone=nc.mean(0); print('forearm colour',tone.round(3))
def bake(Q,c,Z):
    "the hands: painted like the others, in her tone, and exactly her own colours where they meet her forearm"
    a=along(Q); m=(np.abs(Q[...,0])>.24)&(a>-.10); base=getattr(hd,ME['skin'])['skin']; r=c.copy(); r[m]=c[m]*(tone/base); k=m&(a<.035); dd,ii=near.query(Q[k],k=24); w=1/(dd+.003)**2; q=(nc[ii]*w[...,None]).sum(1)/w.sum(1)[:,None]; f=S(.035,-.028,a[k])[:,None]; r[k]=r[k]*(1-f)+q*f; return r.astype(np.float32)
K_['bake']=bake
# her two arms are not quite alike: each of our hands is fitted to her own forearm, and is our own from the wrist on
al=along(B); wr=np.where((np.abs(B[:,0])>.24)&(al>-.16)&(al<-.012))[0]; _,_,qh=prep.on(B[wr]); BH=B.copy(); BH[wr]+=(qh-B[wr])*S(-.012,-.045,al[wr])[:,None]; print('wrists moved, most mm',(np.linalg.norm(BH-B,axis=1).max()*1000).round(1))
parts={}; parts['body'],BC,BR,BN=sport.make(BH,W,J,Z,log,AD); log('kit')
# ---- her own upper body: which joint moves which point ----
q=np.array(Q); _,C2,_=subdivide(q,dict(P=B,W=W,D=AD.reshape(NB,-1)),{},lin=('W','D')); q2=subdivide(q,dict(P=B),{})[0]; mt=tri(q2); mt=mt[C2['P'][mt][:,:,1].max(1)>.86]; from mathutils.bvhtree import BVHTree; from mathutils import Vector; bv=BVHTree.FromPolygons([Vector(v) for v in C2['P']],mt.tolist())
def over_us(P,N):
    "for each of her points: the triangle of our body under it that faces the same way, and the place in it"
    f=np.empty(len(P),int); L=np.empty((len(P),3))
    for i in range(len(P)):
        h=bv.find_nearest(P[i])
        if h[1]@Vector(N[i])<.25:
            g=[x for x in bv.find_nearest_range(P[i],.035) if x[1]@Vector(N[i])>.35]; h=min(g,key=lambda x:x[3]) if g else h
        f[i]=h[2]; L[i]=h[0]
    a,b,c=(C2['P'][mt[f,k]] for k in range(3)); v0,v1,v2=b-a,c-a,L-a; d00,d01,d11,d20,d21=(v0*v0).sum(1),(v0*v1).sum(1),(v1*v1).sum(1),(v2*v0).sum(1),(v2*v1).sum(1); den=np.maximum(d00*d11-d01*d01,1e-18); v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den; b=np.clip(np.stack([1-v-w,v,w],1),0,1); return mt[f],b/b.sum(1,keepdims=True)
ti,tb=over_us(P,N); W2=np.einsum('nk,nkj->nj',tb,C2['W'][ti]); D2=np.einsum('nk,nkj->nj',tb,C2['D'][ti])
_,k0=np.unique(np.round(P*1e6).astype(np.int64),axis=0,return_inverse=True); k0=k0.ravel(); m=k0.max()+1; e=np.r_[T_[:,[0,1]],T_[:,[1,2]],T_[:,[2,0]]]; e=k0[e]; G=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(m,m)).tocsr(); G.data[:]=1; G=sparse.diags(1/np.asarray(G.sum(1)).ravel())@G; first=np.unique(k0,return_index=True)[1]; Pw=P[first]; Ww=W2[first]; Dw=D2[first]; Nw=N[first]
# hair and head move with the head alone; the neck bends under the jaw
f,b,_=prep.on(Pw); cw=prep.look(prep.I0,f,b); hair=(cw.mean(1)<.42)&(Pw[:,1]>1.40)&(cw[:,0]>cw[:,2]); hk=np.clip(np.maximum(hair*1.,S(1.452,1.470,Pw[:,1]-.10*np.clip(-(Pw[:,2]+.02),-.06,.05))),0,1); 
for _ in range(3): hk=np.maximum(hk,.0)*.5+.5*(G@hk)
Ww=Ww*(1-hk[:,None])+one('head')*hk[:,None]
def fewer(W):
    "the app gives each point four joints. Joints that turn nearly alike are joined here, little by little, so that four are enough and nothing jumps"
    W=W.copy(); ax=np.abs(Pw[:,0]); y=Pw[:,1]
    def give(a,to,f): f=np.broadcast_to(f,len(W)); w=W[:,IX[a]]*f; W[:,IX[a]]-=w; [W.__setitem__((slice(None),IX[b]),W[:,IX[b]]+w*k) for b,k in to.items()]
    for s in ('.L','.R'): give('shoulder01'+s,{'clavicle'+s:.55,'upperarm01'+s:.45},1.); give('upperarm02'+s,{'upperarm01'+s:1.},S(.215,.175,ax)); give('clavicle'+s,{'spine01':1.},S(1.25,1.19,y))
    for n in ('neck02','neck03','head'): give(n,{'neck01':1.},S(.045,.065,ax)*(y<J['neck01'][1]+.02))
    give('spine02',{'spine01':1.},S(1.25,1.30,y)); return W
Ww=fewer(Ww)
for _ in range(14): Ww=.5*Ww+.5*(G@Ww); Dw=.5*Dw+.5*(G@Dw)
wm=S(.17,.10,np.linalg.norm(np.stack([np.abs(Pw[:,0]),Pw[:,1],Pw[:,2]],1)-(J['upperarm01.L']+np.array([.0,-.045,-.005])),axis=1))[:,None]*.5
wt=.6*S(.105,.055,np.linalg.norm(np.stack([np.abs(Pw[:,0]),Pw[:,1],Pw[:,2]],1)-(J['shoulder01.L']+np.array([.008,.030,-.010])),axis=1))[:,None]*.5; wm=np.maximum(wm,wt)*(Pw[:,1]<J['neck01'][1]+.03)[:,None]
for _ in range(110): Ww=Ww*(1-wm)+(G@Ww)*wm
Ww=fewer(Ww); five=np.sort(Ww,1)[:,-5]; print('points that need a fifth joint',(five>.03).sum(),'most',five.max().round(3))
# the top holds firmer than skin: near the armholes the cloth stays with the chest, and the skin above it does the stretching
firm=((cw[:,0]-cw[:,2]<.13)&(cw.mean(1)>.25)&~hair&(np.abs(Pw[:,0])>.075)&(np.abs(Pw[:,0])<.21)&(Pw[:,1]>1.08)&(Pw[:,1]<1.345)).astype(float)
edge_=firm.copy(); grow=(G>0).astype(float)
for _ in range(6): edge_=np.maximum(edge_,((grow@edge_)>0)*1.)   # and the skin a finger's width beyond the edge, so that the edge itself is never stretched
edge_*=(np.abs(Pw[:,0])<.185)*(Pw[:,1]<1.345); firm=edge_
for _ in range(22): firm=.4*firm+.6*(G@firm)
firm=np.clip(firm*1.25,0,1)*S(1.355,1.310,Pw[:,1])
for s in ('.L','.R'): w=Ww[:,IX['upperarm01'+s]]*firm; Ww[:,IX['upperarm01'+s]]-=w; Ww[:,IX['spine01']]+=w
for _ in range(3): Ww=.6*Ww+.4*(G@Ww)
raw=S(-.080,-.063,along(Pw))*(np.abs(Pw[:,0])>.24); Ww=Ww*(1-raw[:,None])+W2[first]*raw[:,None]; Ww/=Ww.sum(1,keepdims=True)
# the shoulders are corrected on her own surface, first the left one, then the right one as a left one in a mirror
tw=k0[T_]; tw=tw[(tw[:,0]!=tw[:,1])&(tw[:,1]!=tw[:,2])&(tw[:,0]!=tw[:,2])]; swap=[IX[k[:-1]+{'L':'R','R':'L'}[k[-1]]] if k[-2:] in('.L','.R') else IX[k] for k in KEEP]; fl=np.array([-1.,1,1]); G=G.tocsr(); space=np.sqrt(np.linalg.norm(np.cross(Pw[tw[:,1]]-Pw[tw[:,0]],Pw[tw[:,2]]-Pw[tw[:,0]]),axis=1).mean()); more=int(np.clip((.0125/space)**2,1,12)); print('spacing',space,'smoothing x',more)
DL,_=arms(Pw,Ww,J,KEEP,PAR,HERE+'/arms/naomi.json',mesh=(G,tw),more=more,mirror=False); DR,_=arms(Pw*fl,Ww[:,swap],J,KEEP,PAR,HERE+'/arms/naomi.json',mesh=(G,tw[:,[0,2,1]]),more=more,mirror=False); DA=np.where((Pw[:,0]>0)[:,None,None],DL,DR*fl)*S(0,.012,np.abs(Pw[:,0]))[:,None,None]; print('most in mm',(np.linalg.norm(DA,axis=2).max(0)*1000).round(1)); 
for _ in range(40): DA=DA+((G@DA.reshape(len(Pw),-1)).reshape(DA.shape)-DA)*.6   # what is needed is broad and even; the fine shape is her own
DA*=(1-.92*firm)[:,None,None]
l=np.linalg.norm(DA,axis=2,keepdims=True); DA*=np.minimum(1,.079/np.maximum(l,1e-9)); print('after smoothing',(l.max((0,2))*1000).round(1)); Dw=Dw.reshape(len(Pw),-1,3); Dw[:,:4]=DA
for _ in range(2): Dw=(Dw.reshape(len(Pw),-1)*.5+.5*(G@Dw.reshape(len(Pw),-1))).reshape(Dw.shape)
Dw=Dw.reshape(len(Pw),-1)*(1-hk)[:,None]; W2,D2=Ww[k0],Dw[k0]; log('joints')
# ---- the back of the top: a panel from the strap behind the neck down to the band ----
def panel(Q,Nz): hw=np.interp(Q[...,1],[1.19,1.205,1.215,1.23,1.26,1.30,1.33,1.352],[.120,.110,.085,.056,.032,.023,.021,.024]); return np.where((Q[...,2]<-.03)&(Q[...,1]>1.185)&(Q[...,1]<1.352)&(Nz<.1),hw-np.abs(Q[...,0]),-1.)
pf=panel(P,N[:,2]); P=P+N*(.0016*S(-.0005,.0030,pf))[:,None]
cutw=np.where(np.abs(P[:,0])<.23,K_['line'](P[:,0],P[:,2])-P[:,1],-1.); T_,c_=clip(T_,dict(P=P,N=N,U=U,W=W2,D=D2),.0055-cutw); T_,c_=tidy(T_,c_); P,N,U,W2,D2=(c_[k] for k in 'PNUWD'); N/=np.linalg.norm(N,axis=1,keepdims=True)
# ---- blinking: the skin above the eye slides down over it ----
EYE=dict(x0=.0185,x1=.0495,up=[(.0185,1.5325),(.024,1.5385),(.033,1.5425),(.042,1.5405),(.0495,1.5355)],lo=[(.0185,1.5325),(.024,1.5300),(.033,1.5288),(.042,1.5302),(.0495,1.5355)])
ax=np.abs(P[:,0]); yu=np.interp(ax,*np.array(EYE['up']).T); yl=np.interp(ax,*np.array(EYE['lo']).T); fr=(P[:,2]>.03)&(N[:,2]>-.2)&(P[:,1]>1.51)&(P[:,1]<1.57)&(ax>.006)&(ax<.064); wx=S(.0165,.0215,ax)*S(.0530,.0465,ax); H=.0125; dy=np.zeros(len(P)); y=P[:,1]; ins=fr&(y<=yu)&(y>=yl); abv=fr&(y>yu)&(y<yu+H); gap=(yu-yl)
dy[ins]=(yl-y)[ins]-.0006; dy[abv]=(-(gap+.0002)*np.clip(1-(y-yu)/H,0,1)**1.3)[abv]; dy*=wx; tz=cKDTree(P[fr][:,:2]); zf=P[fr][:,2]; Y=y+dy; dd,ii=tz.query(np.c_[P[:,0],Y],k=6); w=1/(dd+3e-4)**2; z1=(zf[ii]*w).sum(1)/w.sum(1); mv=fr&(np.abs(dy)>1e-5); BL=np.zeros_like(P); BL[mv,1]=dy[mv]; BL[mv,2]=(z1-P[:,2])[mv]+np.where(ins[mv],-.0012,.0010*np.clip(-dy[mv]/.006,0,1)); print('blink',mv.sum(),'points, most mm',(np.abs(BL).max(0)*1000).round(1))
# ---- her pictures ----
c=np.zeros((Z,Z,3),np.float32); r=np.zeros((Z,Z),np.float32); X=np.zeros((Z,Z,6),np.float32); hit=u['hit']; assert u['Z']==Z; c[hit]=COL; r[hit]=u['rou']; X[hit]=np.c_[u['pos'],u['nor']]; im=spread(np.dstack([c,r,X]),hit); c,r,X=im[...,:3].copy(),im[...,3],im[...,4:]
Qp,Qn=X[...,:3],X[...,3:]; pf=panel(Qp,Qn[...,2]); top=np.array([.560,.516,.497],np.float32); k=S(-.0008,.0006,pf); col=top*(1+.012*noise(Z,2,3)+.014*noise(Z,40,4))[...,None]*(1-.10*np.exp(-((pf-.0075)/.0010)**2)*(Qp[...,1]>1.21)-.06*S(.006,.0,pf))[...,None]; c=c*(1-k[...,None])+col*k[...,None]; r=np.where(k>.5,.8,r)
# the line between cloth and skin is ragged in her pictures: near it, each spot is decided by its neighbours
zone=hit&(Qp[...,1]>1.085)&(Qp[...,1]<1.42)&(np.abs(Qp[...,0])<.20); zp=Qp[zone]; zc=c[zone]; cl=(zc[:,0]-zc[:,2]<.13)&(zc.mean(1)>.25); hr=zc.mean(1)<.36; g=np.random.default_rng(1).permutation(len(zp))[:len(zp)//3]; g=g[~hr[g]]; ta=cKDTree(zp[g]); dd,ii=ta.query(zp,k=2); ed=np.zeros(len(zp),bool)
def around(q,k,rad): dd,ii=ta.query(q,k=k,distance_upper_bound=rad*2.2); ok=np.isfinite(dd); ii=np.where(ok,ii,0); return np.where(ok,np.exp(-(dd/rad)**2),0),g[ii]
w,ii=around(zp,40,.0045); m=(w*cl[ii]).sum(1)/np.maximum(w.sum(1),1e-9); ed=(m>.01)&(m<.99)&~hr; w,ii=around(zp[ed],160,.0075); wc=w*cl[ii]; ws=w*~cl[ii]; cc=(zc[ii]*wc[...,None]).sum(1)/np.maximum(wc.sum(1),1e-6)[:,None]; cs=(zc[ii]*ws[...,None]).sum(1)/np.maximum(ws.sum(1),1e-6)[:,None]; w,ii=around(zp[ed],160,.0070); me=(w*cl[ii]).sum(1)/np.maximum(w.sum(1),1e-9); k=S(.44,.56,me)[:,None]; mix=cs*(1-k)+cc*k; mix=np.where(wc.sum(1,keepdims=True)<1e-4,cs,np.where(ws.sum(1,keepdims=True)<1e-4,cc,mix)); zc=zc.copy(); zc[ed]=mix
# the armholes: a calmer line, judged over a wider place
side=(np.abs(zp[:,0])>.080)&(zp[:,1]>1.115)&(zp[:,1]<1.340)&~hr; cl=(zc[:,0]-zc[:,2]<.13)&(zc.mean(1)>.25); pick_=np.random.default_rng(2).permutation(np.where(~hr)[0])[:len(zp)//14]; tb_=cKDTree(zp[pick_]); q_=np.where(side)[0]; dd,ii=tb_.query(zp[q_],k=420,distance_upper_bound=.030); w=np.where(np.isfinite(dd),np.exp(-(dd/.0135)**2),0); ii=np.where(np.isfinite(dd),ii,0); share=(w*cl[pick_][ii]).sum(1)/np.maximum(w.sum(1),1e-9); core=np.zeros(len(zp)); core[q_]=share; to_c=np.zeros(len(zp),bool); to_s=to_c.copy(); to_c[q_]=(share>.5)&~cl[q_]; to_s[q_]=(share<=.5)&cl[q_]
sure=np.zeros(len(zp),bool); sure[q_]=np.abs(share-.5)>.22
for at_,own in ((to_c,cl),(to_s,~cl)): k=own&sure&~hr; tr_=cKDTree(zp[k][::2]); cs_=zc[k][::2]; dd,ii=tr_.query(zp[at_],k=40); w=1/(dd+.002)**2; zc[at_]=(cs_[ii]*w[...,None]).sum(1)/w.sum(1)[:,None]
print('armholes',to_c.sum(),to_s.sum())
# the lower hem of the top is one even line round her
cl=(zc[:,0]-zc[:,2]<.13)&(zc.mean(1)>.25)&~hr; tq=np.degrees(np.arctan2(zp[:,0],zp[:,2]+.02)); low=cl&(zp[:,1]<1.16)&(np.abs(zp[:,0])<.17); bn=np.arange(-180,180,6.); hy=np.array([np.percentile(zp[low&(np.abs((tq-b+180)%360-180)<5),1],3) for b in bn])-.0040; hy=np.real(np.fft.ifft(np.fft.fft(hy)*(np.abs(np.fft.fftfreq(60,1/60))<9))); hem_=np.interp(tq,np.r_[bn,180],np.r_[hy,hy[0]]); print('hem',hy[::10].round(3)); nh=(np.abs(zp[:,1]-hem_)<.016)&(np.abs(zp[:,0])<.17)&~hr; clean=~nh|(np.abs(zp[:,1]-hem_)>.006); tc=cKDTree(zp[cl&clean&(zp[:,1]<1.2)][::3]); cc=zc[cl&clean&(zp[:,1]<1.2)][::3]; tk=cKDTree(zp[~cl&~hr&clean&(zp[:,1]<1.12)][::3]); ck=zc[~cl&~hr&clean&(zp[:,1]<1.12)][::3]; up_=zp[:,1]>hem_; a1=nh&up_&~cl; a2=nh&~up_&cl
for at_,tr_,cs_ in ((a1,tc,cc),(a2,tk,ck)): dd,ii=tr_.query(zp[at_],k=30); w=1/(dd+.002)**2; zc[at_]=(cs_[ii]*w[...,None]).sum(1)/w.sum(1)[:,None]
# deep red shade in the armpits, which would show as a stain when the arm goes up
ap=np.array([.150,1.262,-.055]); q=zp*[1,1,1]; q=np.stack([np.abs(zp[:,0]),zp[:,1],zp[:,2]],-1); da=np.linalg.norm(q-ap,axis=1); sk=(zc[:,0]-zc[:,2]>.15)&(zc.mean(1)>.5); ring=sk&(da>.055)&(da<.095); ts=cKDTree(zp[ring][::7]); nr=(da<.075)&(zc[:,0]-zc[:,2]>.13)&~hr; dd,ii=ts.query(zp[nr],k=60); w=1/(dd+.02)**2; soft_=(zc[ring][::7][ii]*w[...,None]).sum(1)/w.sum(1)[:,None]; k=(.85*S(.075,.040,da[nr]))[:,None]; zc[nr]=zc[nr]*(1-k)+soft_*k; c[zone]=zc; c=spread(np.dstack([c]),hit); log('edges of the top')
lum=c.mean(-1); warm=c[...,0]-c[...,2]; skin=S(.13,.20,warm)*S(.42,.52,lum); ex=np.abs(Qp[...,0]); inside=(ex>EYE['x0'])&(ex<EYE['x1'])&(Qp[...,2]>.03)&(Qp[...,1]<np.interp(ex,*np.array(EYE['up']).T))&(Qp[...,1]>np.interp(ex,*np.array(EYE['lo']).T)); skin=np.where(inside,0,skin); skin=cv2.GaussianBlur(skin.astype(np.float32),(0,0),1.5); r=np.where(inside,.12,np.where(skin>.5,.52,r))
parts['head']=dict(P=P,N=N,U=U,W=W2,I=T_,blink=BL,D=D2.reshape(len(P),-1,3)); log('pictures')
# ---- the soles of the shoes lift her; her height is her own ----
for p in parts.values(): p['P']=p['P']+[0,shoe.SOLE,0]
for k in J: J[k]=J[k]+[0,shoe.SOLE,0]
for p in parts.values(): p['arms'],p['legs']=p['D'][:,:4].reshape(len(p['P']),-1),p['D'][:,4:].reshape(len(p['P']),-1)
ch=J['spine02']+np.array([0,.06,.09]); be=J['spine04']+np.array([0,.03,.09])
for p in parts.values(): p['breath']=p['N']*(ME['breath'][0]*np.exp(-(((p['P']-ch)/np.array([.13,.10,.12]))**2).sum(1))+ME['breath'][1]*np.exp(-(((p['P']-be)/np.array([.11,.085,.10]))**2).sum(1)))[:,None]
FIRST=dict(top=.0944,back=-.0892,front=.0540,side=.0501); H_=J['head'][1]+.16; p=parts['head']; Pq=p['P'][p['W'][:,IX['head']]>.99]; bun=(Pq[:,2]<-.125)&(Pq[:,1]>1.60); Pq=(Pq[~bun]-J['head'])/H_; up=Pq[Pq[:,1]>.03]; new=dict(top=np.percentile(Pq[:,1],99.7),back=up[:,2].min(),front=up[(abs(up[:,0])<.02)&(up[:,1]>.055)][:,2].max(),side=np.abs(up[up[:,1]>.045][:,0]).max()); sz=(new['front']-new['back'])/(FIRST['front']-FIRST['back']); FIT=[round(float(v),4) for v in (new['side']/FIRST['side']*.97,new['top']/FIRST['top']*.965,sz,0,0,new['back']-FIRST['back']*sz)]; print('FIT',FIT)
write(OUT+'.body',{k:parts[k] for k in ('body','head')},J,PAR,skull=FIT,armsAt=ADIR,legsAt=LDIR,tilt=[3,7],soft=1)
skinned=lambda R,K: np.stack([K,R,R],-1); flat=np.zeros((64,64,3),np.float32)+[.5,.5,1]
save(OUT+'-head_color.webp',c,88); save(OUT+'-head_rough.webp',skinned(r,skin),88,1024); save(OUT+'-head_normal.webp',flat); save(OUT+'-body_color.webp',BC); save(OUT+'-body_rough.webp',skinned(BR,sport.SKIN),90,512); save(OUT+'-body_normal.webp',BN,86,min(Z,1024)); save(OUT+'-opacity_color.webp',np.zeros((8,8,4),np.float32)); log('done')
