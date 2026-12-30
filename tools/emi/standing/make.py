# make.py: the standing mentor: her own upper body down to the waist, the rest of her shirt as it hangs, plain shorts under it in the colour of the shirt, and our legs and hands in the colour of her skin.
# First run length.py, parts.py and drape.py. Then this, then node ../arms.cjs sayo-stand, then drape.py legs, and this once more.
import sys,os,time; os.environ['WHO']='sayo'; HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),HERE]
from parts import *; import head as hd,sport,who; from who import ME; import xatlas; from scipy.ndimage import gaussian_filter as g2,gaussian_filter1d as gf; from tail import zipper,grid_,LEGPOSES,weights,soft
t0=time.time(); log=lambda *a: print(f'{time.time()-t0:5.1f}',*a,flush=True); OUT=mh.HERE+'out/sayo-stand'; PAR=np.load('par.npy',allow_pickle=True).item(); FA=HERE+'/arms/sayo-stand.json'
h1=np.load('h1.npz'); J=dict(zip(KEEP,h1['J'])); ADIR=h1['adir'].tolist(); d=pickle.load(open('st/parts.pkl','rb')); (tu,cu),rg,(ts,cs)=d['up'],d['ring'],d['shorts']; B=d['B']; parts={}
u=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
parts['head']=dict(P=cu['P'],N=u(cu['N']),U=cu['U'],W=cu['W'],I=tu,blink=cu['blink'],breath=cu['breath'],arms=cu['arms'])
# ---- legs, feet, forearms and hands ----
al=lambda Q: (lambda q: (q-J['lowerarm01.L'])@((J['wrist.L']-J['lowerarm01.L'])/np.linalg.norm(J['wrist.L']-J['lowerarm01.L'])))(np.stack([np.abs(Q[...,0]),Q[...,1],Q[...,2]],-1))
K_=ME['kit']; arm_=lambda Q: np.where((np.abs(Q[...,0])>.17)&(Q[...,1]<L(-.1))&(Q[...,1]>.62),al(Q)-.055,-1.); K_['guest']=lambda Q: np.where((np.abs(Q[...,0])<.185)&(Q[...,1]<.90)&(arm_(Q)<0),LEG+.034-Q[...,1],arm_(Q)); K_['bake']=lambda Q,c,Z: legskin((c*h1['kit'][0]).astype(np.float32),Q); K_['bare']=1
def legskin(c,Q):
    near=lambda p,r: np.exp(-((((Q*[1,1,1]-p)/r)**2).sum(-1))); y=Q[...,1]
    for s,g in (('.L',1),('.R',-1)):
        k,f,t=J['lowerleg01'+s],J['foot'+s],J['toes'+s]; c=over(c,c*[1.02,.90,.86],.55*near(k+[0,.012,.055],[.045,.050,.045])); c=over(c,c*[1.02,.88,.84],.50*near(t+[0,-.004,.035],[.055,.030,.045])); c=over(c,c*[1.02,.88,.84],.55*near(f+[0,-.045,-.045],[.045,.035,.035])); c=over(c,c*[1.0,.93,.90],.35*near(f+[0,.005,0],[.060,.026,.050]))
    return np.clip(c,0,1)
AD=np.zeros((NB,21)); legs_=os.path.exists(FA) and 'half' in json.load(open(FA)); LDIR=[]; armw_=W[:,[i for i,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1)
if legs_: DL,LDIR=arms(B,W,J,KEEP,PAR,FA,'leg',names=LEGPOSES); AD=np.concatenate([np.zeros((NB,9)),DL.reshape(NB,-1)],1)
q,BC,BR,BN=sport.make(B,W,J,2048,log,AD); print('skin',len(q['P']),q['P'].min(0).round(3),q['P'].max(0).round(3)); D_=q.pop('D'); q['legs']=D_[:,9:]; q['breath']=q['P']*0; parts['body']=q
# ---- the rest of the shirt ----
z=np.load('st/rest.npz'); X,th,ln=z['X'].copy(),z['th'],z['ln']; NR,NC=X.shape[:2]
X=soft(X)
P0=cu['P'][rg]; a=np.unwrap(np.arctan2(P0[:,0],P0[:,2]-AXZ)); rg=rg if np.median(np.diff(a))>0 else rg[::-1]; P0=cu['P'][rg]; s0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P0,P0[:1]],axis=0),axis=1))]; s0,round0=s0[:-1]/s0[-1],s0[-1]
n0=len(rg); s1=np.arange(NC)/NC; f=np.linspace(0,1,NR); at=lambda V: np.stack([np.interp(s1,np.r_[s0,1],np.r_[V[:,i],V[:1,i]]) for i in range(V.shape[1])],1)
RW,RN,RA,RB=(cu[k][rg] for k in ('W','N','arms','breath')); RN=u(RN); W0,A0,B0,N0=at(RW),at(RA),at(RB),u(at(RN)); depth=f[:,None]*ln[None]   # how far below the waist, in metres
X+=z['lip'][None]*S(.030,.0,depth)[...,None]   # just under the waist line the front edge still lies over the other side
from drape import collider; CP,CT,CW=collider(); WT=weights(X,depth,W0,CP,CW,KEEP,S); fade=S(.10,0,depth)[...,None]; AT=A0[None]*fade; BT=B0[None]*S(.13,0,depth)[...,None]
q=grid_(NR,NC); NT=normals(X.reshape(-1,3),tri(q)).reshape(X.shape); NT=NT*np.sign((NT*np.stack([np.sin(th),0*th,np.cos(th)],1)).sum(-1).mean()); k=S(0,.030,depth)[...,None]; NT=u(N0[None]*(1-k)+NT*k)
INSIDE=np.array([.985,.985]); Vs=.56; HT=1.05*.96   # INSIDE: a corner of the picture with the shade that cloth has on its inside. the picture: the shirt in a band at the top, the shorts below it
vv=depth/HT/Vs*Vs+.004; us=s1; LD=len(LEGPOSES)*3; DT=np.zeros((NR,NC,LD))
if legs_ and os.path.exists('st/legs.npz'): DT=np.load('st/legs.npz')['D']
# points: the old edge, then the rows; the last column is there twice, for the picture
ucol=np.r_[s1,1.]; cid=np.arange(NC+1)%NC; rows=lambda V: V[1:][:,cid].reshape((NR-1)*(NC+1),-1); id0=np.r_[np.arange(n0),0]; u0=np.r_[s0,1.]
sh=dict(P=np.r_[P0[id0],rows(X)],N=np.r_[RN[id0],rows(NT)],W=np.r_[RW[id0],rows(WT)],arms=np.r_[RA[id0],rows(AT)],breath=np.r_[RB[id0],rows(BT)],legs=np.r_[np.zeros((n0+1,LD)),rows(DT)],U=np.r_[np.c_[u0,np.full(n0+1,.004)],np.c_[np.tile(ucol,NR-1),vv[1:][:,cid].ravel()]]); base=n0+1
i=np.arange(NR-2)[:,None]*(NC+1)+np.arange(NC)+base; body_=tri(np.stack([i,i+NC+1,i+NC+2,i+1],-1).reshape(-1,4)); top_=zipper(np.arange(n0+1),u0,np.arange(NC+1)+base,ucol); t_sh=np.concatenate([top_,body_])
# the inside of the shirt, half as fine, and the edge between the two
ro=np.unique(np.r_[0,np.arange(1,NR-1,2),NR-1]); co=np.arange(0,NC+1,2); ni=len(sh['P']); gi=lambda V: V[ro][:,cid[co]].reshape(len(ro)*len(co),-1); th_=.0013; Xi=X-NT*th_
inn=dict(P=gi(Xi),N=-gi(NT),W=gi(WT),arms=gi(AT),breath=gi(BT),legs=gi(DT),U=np.tile(INSIDE,(len(ro)*len(co),1))); m_=len(co); i=np.arange(len(ro)-1)[:,None]*m_+np.arange(m_-1)+ni; t_in=tri(np.stack([i,i+1,i+m_+1,i+m_],-1).reshape(-1,4)); last=(NR-2)*(NC+1)+base+np.arange(NC+1); inn={k:np.r_[v,v[-m_:]] for k,v in inn.items()}; inn['U'][-m_:]=np.c_[ucol[co],vv[-1][cid[co]]]; li=ni+len(ro)*m_+np.arange(m_); t_ed=zipper(last,ucol,li,ucol[co])   # the edge itself is as light as the outside
sh={k:np.r_[sh[k],inn[k]] for k in sh}; t_sh=np.concatenate([t_sh,t_in,t_ed])
fn=np.cross(sh['P'][t_sh[:,1]]-sh['P'][t_sh[:,0]],sh['P'][t_sh[:,2]]-sh['P'][t_sh[:,0]]); 
for a_,b_ in ((0,len(top_)+len(body_)),(len(top_)+len(body_),len(top_)+len(body_)+len(t_in))):
    if (fn[a_:b_]*sh['N'][t_sh[a_:b_]].mean(1)).sum(1).mean()<0: t_sh[a_:b_]=t_sh[a_:b_][:,::-1]
e=t_ed.copy(); ce=sh['P'][e].mean(1); fe=np.cross(sh['P'][e[:,1]]-sh['P'][e[:,0]],sh['P'][e[:,2]]-sh['P'][e[:,0]]); 
if fe[:,1].mean()>0: t_sh[-len(e):]=e[:,::-1]
# ---- shorts: only what the shirt can uncover, with a turned edge ----
t2,c2=clip(ts,dict(P=cs['P'],N=cs['N'],W=cs['W']),.935-cs['P'][:,1]); DSo=np.zeros((len(c2['P']),LD))
if legs_: # they take the shape that the skin under them takes
    _,ii=cKDTree(B).query(c2['P'],k=4); DSo=DL.reshape(NB,-1)[ii].mean(1)
c2['legs']=DSo; c2['P']=c2['P']-c2['N']*(.0085*S(.828,.862,c2['P'][:,1]))[:,None]   # where the shirt always covers them they lie closer, so that they never come through it
tb,cb=clip(t2,c2,LEG+.085-c2['P'][:,1]); cb['P']=cb['P']-cb['N']*.0022; cb['N']=-cb['N']; tb=tb[:,::-1]; t2,c2=hem(t2,c2,.0020); a_=xatlas.Atlas(); a_.add_mesh((c2['P']*1000).astype(np.float32),t2.astype(np.uint32),c2['N'].astype(np.float32)); po=xatlas.PackOptions(); po.padding=6; po.texels_per_unit=2048/1050; po.resolution=2048; a_.generate(xatlas.ChartOptions(),po); vm,ix,uv=a_[0]; print('shorts picture',a_.width,a_.height,a_.chart_count); y1=vv.max()+.012; uvp=uv*[a_.width,a_.height]/2048*[1,1]; uvp[:,1]=y1+uvp[:,1]; print('picture used to',uvp.max(0).round(3)); c2={k:v[vm] for k,v in c2.items()}; t2=ix.astype(int)
n=len(sh['P']); zz=lambda c,k,m: c[k] if k in c else np.zeros((m,sh[k].shape[1])); cl={k:np.r_[sh[k],zz(c2,k,len(vm)),zz(cb,k,len(cb['P']))] for k in ('P','N','W','arms','legs','breath')}; cl['U']=np.r_[sh['U'],uvp,np.tile(INSIDE,(len(cb['P']),1))]; cl['N']=u(cl['N']); cl['I']=np.concatenate([t_sh,t2+n,tb+n+len(vm)]); cl['far']=.16; parts['cloth']=cl
# ---- the picture of the cloth: her own cloth, unfolded ----
from cloth import picture; CC,CR,CN=picture(cl,n,n+len(vm),X,NT,th,s1,f,ln,cu,rg,log,(B,T,armw_)); 
for k in ('color','normal','rough'): pass
# ---- her mouth, as on the seated figure ----
sys.path.insert(0,HERE); from seated.speak import speak; parts['head'],parts['mouth']=speak(parts['head'],J,{n:i for i,n in enumerate(KEEP)},cv2.imread(mh.HERE+'out/sayo-head_color.webp')[...,::-1]/255.)
# ---- how she stands ----
FIRST=dict(top=.0944,back=-.0892,front=.0540,side=.0501); H_=J['head'][1]+.16; Pq=(parts['head']['P'][parts['head']['W'][:,IX['head']]>.99]-J['head'])/H_; up=Pq[Pq[:,1]>.03]; new=dict(top=np.percentile(Pq[:,1],99.7),back=up[:,2].min(),front=up[(abs(up[:,0])<.03)&(up[:,1]>.055)][:,2].max(),side=np.abs(up[up[:,1]>.045][:,0]).max()); sz=(new['front']-new['back'])/(FIRST['front']-FIRST['back']); FIT=[round(float(v),4) for v in (new['side']/FIRST['side']*.97,new['top']/FIRST['top']*.965,sz,0,0,new['back']-FIRST['back']*sz)]
if not legs_:
    for p in parts.values(): p.pop('legs',None)
write(OUT+'.body',{k:parts[k] for k in ('body','head','cloth','mouth')},J,PAR,skull=FIT,armsAt=ADIR,legsAt=LDIR,tilt=[3,7],soft=1,roll=16.5,pictures=dict(head='sayo'))
sk=lambda R,K: np.stack([K,R,R],-1); save(OUT+'-body_color.webp',BC,88,2048); save(OUT+'-body_rough.webp',sk(BR,sport.SKIN),86,1024); save(OUT+'-body_normal.webp',BN,86,1024); save(OUT+'-cloth_color.webp',CC,90); save(OUT+'-cloth_rough.webp',sk(CR,CR*0),86,1024); save(OUT+'-cloth_normal.webp',CN,90); log('done')
