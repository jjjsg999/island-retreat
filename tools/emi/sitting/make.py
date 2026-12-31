# make.py: Grace sitting: her own head, hair and face, her own clothes made again, and a body in her measures. Her lying figure stays as it is.
# turned.py, join.py, clothes.py, then this, then node ../arms.cjs grace-sit, and this once more (all.sh does it all).
import sys,os,time; os.environ['WHO']='sayo'; HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),HERE]; PEOPLE=os.path.join(HERE,'../../public/people'); SIT=os.environ['WORK']+'/sitting/'
import numpy as np,pickle,json; from rig import *; import sport; from who import ME; import xatlas; from scipy.spatial import cKDTree
t0=time.time(); log=lambda *a: print(f'{time.time()-t0:5.1f}',*a,flush=True); OUT=mh.HERE+'out/grace-sit'; FA=HERE+'/arms/grace-sit.json'; u=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
b=np.load(SIT+'b1.npz'); B,W=b['B'],b['W']; J=dict(zip(KEEP,b['J'])); PAR=np.load(SIT+'par.npy',allow_pickle=True).item(); IX={n:i for i,n in enumerate(KEEP)}; HS,OFF=float(b['sc']),b['off']; ang,RY,RR,RC=b['ang'],b['RY'],b['RR'],b['RC']; NBn=normals(B,T); d=pickle.load(open(SIT+'clothes.pkl','rb')); (t1,c1),(t2,c2),st=d['cami'],d['shorts'],d['straps']
armw=W[:,[i for i,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1); TONE=np.array([.735,.545,.438])
axz=lambda y: np.interp(y,[J[k][1] for k in ('spine01','neck01','neck02','neck03')],[J[k][2] for k in ('spine01','neck01','neck02','neck03')]); lk=lambda a,v: np.stack([np.interp(np.abs(a),ang,v[:,i]) for i in range(v.shape[1])],-1) if v.ndim>1 else np.interp(np.abs(a),ang,v); az=lambda X: np.arctan2(X[...,0],X[...,2]-axz(X[...,1]))
AD=np.zeros((NB,21)); ADIR=LDIR=[]; have=os.path.exists(FA)
if have: DA,ADIR=arms(B,W,J,KEEP,PAR,FA); DL,LDIR=arms(B,W,J,KEEP,PAR,FA,'leg'); AD=np.concatenate([DA.reshape(NB,-1),DL.reshape(NB,-1)],1); log('shapes',AD.shape)
# ---- skin: everything outside the clothes and below the cut of her neck ----
cp=np.r_[c1['P'],c2['P']]; cf=np.r_[c1['f'],c2['f']][:,0]; kc=cKDTree(cp)
def keep(P):
    dd,i=kc.query(P,k=4); w=1/(dd+1e-3); inside=(cf[i]*w).sum(1)/w.sum(1); f=np.where(dd[:,0]>.035,1.,.022-inside); a=az(P); neck=lk(a,RY)+.007+.080*S(np.radians(100),np.radians(140),np.abs(a))-P[:,1]; hd_=(P[:,1]>1.36)&(np.abs(P[:,0])<.12); return np.where(hd_,np.minimum(f,neck),f)
KIT=ME['kit']; KIT['guest']=keep; KIT['bare']=1; KIT['hands']=1; SK=np.array(hx('D9A98C'),np.float32)
def bake(Q,c,Z):
    c=(c*(TONE/SK)).astype(np.float32); near=lambda p,r: np.exp(-((((Q-p)/r)**2).sum(-1)))
    for s in ('.L','.R'):
        k,f,t=J['lowerleg01'+s],J['foot'+s],J['toes'+s]; c=over(c,c*[1.02,.90,.86],.50*near(k+[0,.012,.055],[.045,.050,.045])); c=over(c,c*[1.02,.88,.84],.50*near(t+[0,-.004,.035],[.055,.030,.045])); c=over(c,c*[1.02,.88,.84],.55*near(f+[0,-.045,-.045],[.045,.035,.035]))
    # the neck goes over into the colour of her own
    a=az(Q); down=lk(a,RY)-Q[...,1]; m=(Q[...,1]>1.30)&(np.abs(Q[...,0])<.12); rc=lk(a,RC).astype(np.float32); hi=c/np.maximum(cv2.GaussianBlur(c,(0,0),6),.05); w=np.exp(-(np.clip(down,0,1)/.026)**1.5)*m; c=c*(1-w[...,None])+rc*hi*w[...,None]
    # a thin chain with a small pearl
    x,y=np.abs(Q[...,0]),Q[...,1]; yc=1.292+1.05*x**1.35*.9+.0; line=np.exp(-((y-yc)/.0007)**2)*S(.075,.060,x)*(Q[...,2]>.0)*S(1.37,1.35,y); bead=.72+.28*np.sin(y*np.pi*2/.0021+x*2000); c=over(c,np.array([.80,.66,.46])[None,None]*bead[...,None],.62*line); r=np.hypot(Q[...,0],y-1.2885); r=np.where(Q[...,2]>0,r,1); c=over(c,c*.66,.6*np.exp(-((r-.0032)/.0009)**2)); c=over(c,[.93,.88,.84],S(.0032,.0024,r)); c=over(c,[1,1,1],.8*np.exp(-(((Q[...,0]+.0008)**2+(y-1.2895)**2)/.0008**2))*(Q[...,2]>0)); return np.clip(c,0,1)
_f=sport.fields; sport.fields=lambda *a: (lambda r: (r[0]*0-1.,r[1],r[2]))(_f(*a)); KIT['bake']=bake; q,BC,BR,BN=sport.make(B,W,J,2048,log,AD); D_=q.pop('D'); q['arms'],q['legs']=D_[:,:12],D_[:,12:]; parts={'body':q}
rib=lambda P,N: N*(.0040*np.exp(-(((np.abs(P)*[0,1,1]-[0,1.17,.03])/[1,.11,.14])**2).sum(1))+.0028*np.exp(-(((P*[1,1,1]-[0,1.02,.06])/[.13,.07,.10])**2).sum(1)))[:,None]; q['breath']=rib(q['P'],q['N'])
# the nape goes on up under the knot of her hair, so that no gap shows below it
aa=np.radians(np.linspace(75,285,43)); aa=np.where(aa>np.pi,aa-2*np.pi,aa); k=(B[:,1]>1.41)&(B[:,1]<1.45)&(np.abs(B[:,0])<.10)&(armw<.2); ra=np.hypot(B[k][:,0],B[k][:,2]-axz(B[k][:,1])); ka=cKDTree(np.c_[np.cos(az(B[k]))*.05,np.sin(az(B[k]))*.05,B[k][:,1]]); rows=[]
for y_,in_ in ((1.424,.0010),(1.434,.0008),(1.446,.0012),(1.462,.0030),(1.480,.0060),(1.500,.0100)): dd,i=ka.query(np.c_[np.cos(aa)*.05,np.sin(aa)*.05,np.full(len(aa),min(y_,1.438))],k=6); w=1/(dd+2e-3)**2; r=(ra[i]*w).sum(1)/w.sum(1)-in_; rows.append(np.stack([r*np.sin(aa),np.full(len(aa),y_),axz(y_)+r*np.cos(aa)],1))
X=np.stack(rows); nr,nc=X.shape[:2]; i=np.arange(nr-1)[:,None]*nc+np.arange(nc-1); t=tri(np.stack([i,i+1,i+nc+1,i+nc],-1).reshape(-1,4)); X=X.reshape(-1,3); out_=u(np.c_[X[:,0],X[:,0]*0,X[:,2]-axz(X[:,1])]); fn=np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]); t=t if (fn*out_[t].mean(1)).sum()>0 else t[:,::-1]; near=np.where((armw<.2)&(B[:,1]>1.36))[0]; dd,i=cKDTree(B[near]).query(X,k=6); w=1/(dd+3e-3)**2; w/=w.sum(1,keepdims=True); one_=np.argmin(np.linalg.norm(q['P']-[.0,1.432,-.045],axis=1)); n0=len(q['P'])
q['P']=np.r_[q['P'],X]; q['N']=np.r_[q['N'],out_]; q['U']=np.r_[q['U'],np.tile(q['U'][one_],(len(X),1))]; q['W']=np.r_[q['W'],(W[near[i]]*w[...,None]).sum(1)]; q['I']=np.r_[q['I'],t+n0]
for k in ('arms','legs','breath'): q[k]=np.r_[q[k],np.zeros((len(X),q[k].shape[1]))]
# ---- her head, with everything that her face can do. It uses the pictures of her lying figure; K says where it has to be darker ----
h=np.load(SIT+'head.npz'); P,N,U,K,Th,MV,LV=h['P'],h['N'],h['U'],h['K'],h['T'],h['M'],h['L']; X=P*HS+OFF; from turned import necky,hair,WAYS,FACES
low=P[:,1]-necky(P); nk=(np.abs(P[:,0])<.069)&(P[:,2]<.078)&(P[:,2]>-.055)&~hair(h['c']); wn=S(.040,.0,low)*nk; kb=cKDTree(B[(armw<.2)&(B[:,1]>1.30)]); ib=np.where((armw<.2)&(B[:,1]>1.30))[0]
dd,i=kb.query(np.c_[X[:,0],np.minimum(X[:,1],lk(az(X),RY)),X[:,2]],k=6); w=1/(dd+2e-3)**2; w/=w.sum(1,keepdims=True); Wn=(W[ib[i]]*w[...,None]).sum(1); WH=np.zeros((len(X),len(KEEP))); WH[:,IX['head']]=1; WH=WH*(1-wn[:,None])+Wn*wn[:,None]; WH/=WH.sum(1,keepdims=True)
# where neck meets neck both turn the light the same way, and nothing that the face does reaches the seam
dd,i=cKDTree(B[ib]).query(X,k=5); w=1/(dd+1e-3)**2; nb=u((NBn[ib][i]*w[...,None]).sum(1)); k=(S(.030,.002,low)*nk)[:,None]; N=u(N*(1-k)+nb*k); MV=MV*(1-S(.022,.004,low)*nk)[:,None]*HS; LV=LV*(1-S(.022,.004,low)*nk)[:,None]
i=np.where(np.abs(MV).max(1)<3e-5)[0]; MV[i]=0; LV[i]=0; way=lambda M,a,b: M[:,a*3:b*3]; ins=dict(P=h['mP']*HS+OFF,N=u(h['mN']),U=h['mU'],W=np.eye(len(KEEP))[np.full(len(h['mP']),IX['head'])],I=h['mT']); mM=h['mM']*HS
face=(np.abs(MV)>0).any(1)[Th].any(1); hp={}
for k,m in (('head',~face),('face',face)): i,t=np.unique(Th[m],return_inverse=True); hp[k]=dict(P=X[i],N=N[i],U=U[i],W=WH[i],I=t.reshape(-1,3),blink=way(MV[i],0,1),breath=X[i]*0,mouth=way(MV[i],1,5),K=K[i],face=way(MV[i],5,10),faceN=LV[i]); parts[k]={q:v for q,v in hp[k].items() if q not in ('K','face','faceN')}; log(k,len(i),m.sum())
parts['mouth']=ins|dict(blink=way(mM,0,1),breath=ins['P']*0,mouth=way(mM,1,5)); hp['mouth']=dict(face=way(mM,5,10),faceN=h['mL'])
for k in ('head',): parts[k].pop('mouth')
# ---- her clothes: each place takes the colour that it has on her ----
def cols(t,c,strap=False):
    near=np.where(armw<(2 if strap else .35))[0]; dd,i=cKDTree(B[near]).query(c['P'],k=8); w=1/(dd+(1e-3 if strap else 4e-3))**2; w/=w.sum(1,keepdims=True); i=near[i]; Wc=(W[i]*w[...,None]).sum(1); ak=[j for j,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist','finger'))]; Wc[:,ak]*=strap; Wc/=Wc.sum(1,keepdims=True); c=dict(P=c['P'],N=u(c['N']),W=Wc,D=(AD[i]*w[...,None]).sum(1),f=c['f'] if 'f' in c else np.full((len(c['P']),1),.004)); return t,c
def smoothW(t,c,n=12):
    k=np.unique(np.round(c['P']*1e6).astype(int),axis=0,return_inverse=True)[1].ravel(); m=k.max()+1; e_=k[np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]]; G=sparse.coo_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(m,m)).tocsr(); G.data[:]=1; G=sparse.diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))@G
    for q_ in ('W','D'):
        v=np.zeros((m,c[q_].shape[1])); np.add.at(v,k,c[q_]); v/=np.bincount(k,minlength=m)[:,None]
        for _ in range(n): v=v*.5+(G@v)*.5
        c[q_]=v[k]
    return c
pieces=[]; 
for t,c,kind in ((t1,c1,0),(t2,c2,1),*[(a,b_,3) for a,b_ in st],*[(a,b_,2) for a,b_ in d['bows']]): t,c=cols(t,c,kind==3); c=smoothW(t,c,14 if kind<2 else 2); kind=min(kind,2); pieces.append((t,c,kind))
DK=np.array([1-12/2048,1-12/2048])   # a dark corner of the picture, for the inside of the cloth
# laid out in one picture
a_=xatlas.Atlas(); hemd=[]
for t,c,kind in pieces: t,c=hem(t,c,.0018) if kind<2 else (t,c); hemd.append((t,c,kind)); a_.add_mesh((c['P']*1000).astype(np.float32),t.astype(np.uint32),c['N'].astype(np.float32))
po=xatlas.PackOptions(); po.padding=6; po.resolution=2048; co=xatlas.ChartOptions(); co.max_iterations=2; a_.generate(co,po); wh=np.array([a_.width,a_.height]); print('cloth picture',wh,a_.chart_count); PC={k:[] for k in ('P','N','W','D','f','U','kind')}; IC=[]; n=0
for j,(t,c,kind) in enumerate(hemd): vm,ix,uv=a_[j]; uv=(uv*(wh/wh.max()) if uv.max()<=1.001 else uv/wh.max())*.985+.004; [PC[k].append(c[k][vm]) for k in ('P','N','W','D','f')]; PC['U'].append(uv); PC['kind'].append(np.full((len(vm),1),kind)); IC.append(ix.astype(int)+n); n+=len(vm)
no=n
for t,c,kind in pieces[:2]: # the inside
    PC['P'].append(c['P']-c['N']*.0016); PC['N'].append(-c['N']); PC['W'].append(c['W']); PC['D'].append(c['D']); PC['f'].append(c['f']); PC['U'].append(np.tile(DK,(len(c['P']),1))); PC['kind'].append(np.full((len(c['P']),1),3)); IC.append(t[:,::-1]+n); n+=len(c['P'])
cl={k:np.concatenate(v) for k,v in PC.items()}; cl['I']=np.concatenate(IC); Dc=cl.pop('D'); cl['arms'],cl['legs']=Dc[:,:12],Dc[:,12:]; cl['breath']=rib(cl['P'],cl['N']*np.where(cl['kind']==3,-1,1)); kd_=cl.pop('kind')[:,0]; fd_=cl.pop('f')[:,0]; log('cloth',len(cl['P']),len(cl['I']))
from cloth import picture; CC,CR,CN=picture(cl,no,kd_,fd_,log); parts['cloth']=cl
if not have:
    for p in parts.values(): p.pop('arms',None),p.pop('legs',None)
# ---- how her head compares, for hands that touch it ----
FIRST=dict(top=.0944,back=-.0892,front=.0540,side=.0501); H_=J['head'][1]+.16; Pq=(X-J['head'])/H_; up=Pq[Pq[:,1]>.03]; new=dict(top=np.percentile(Pq[:,1],99.7),back=up[:,2].min(),front=up[(abs(up[:,0])<.03)&(up[:,1]>.055)][:,2].max(),side=np.abs(up[up[:,1]>.045][:,0]).max()); sz=(new['front']-new['back'])/(FIRST['front']-FIRST['back']); FIT=[round(float(v),4) for v in (new['side']/FIRST['side']*.97,new['top']/FIRST['top']*.965,sz,0,0,new['back']-FIRST['back']*sz)]
g=json.loads((lambda b: b[8:8+int.from_bytes(b[4:8],'little')])(open(PEOPLE+'/grace.body','rb').read())); Ro=h['R']; back=np.eye(4); back[:3,:3]=Ro.T/HS; back[:3,3]=h['O']-Ro.T@OFF/HS   # from her sitting face back to the place where her eyes were painted
EYES=dict(g['eyes'],back=[round(float(v),6) for v in back.T.ravel()],here=[round(float(v),4) for v in OFF+[0,0,.085*HS]],turn=round(float(np.degrees(np.arctan2(Ro[2,0],Ro[2,2]))),2)); write(OUT+'.body',{k:parts[k] for k in ('body','head','face','cloth','mouth')},J,PAR,skull=FIT,armsAt=ADIR,legsAt=LDIR,tilt=[3,7],soft=1,faces=FACES,eyes=EYES,col=1)
# the shapes of the face and the darker places go into the finished file
sys.argv=['x',PEOPLE,PEOPLE]; import alive as A; H,Q_=A.read(OUT+'.body'); full=lambda v: np.round(np.clip(v,-1,1)*32767).astype(np.int16)
for k in ('head','face'): Q_[k]['col']=np.c_[np.round(np.clip(hp[k]['K'],0,1)*255),np.full(len(hp[k]['K']),255)].astype(np.uint8).ravel()
for k in ('face','mouth'): F_=hp[k]['face']/.04; i=np.where(np.abs(F_).max(1)>8e-4)[0]; Q_[k]|=dict(faceIx=i.astype(np.uint16),face=full(F_[i]).ravel(),faceN=np.round(np.clip(hp[k]['faceN'][i],-1,1)*127).astype(np.int8).ravel())
A.write(OUT+'.body',H,Q_)
sk=lambda R,K: np.stack([K,R,R],-1).astype(np.float32); save(OUT+'-body_color.webp',BC,88,2048); save(OUT+'-body_rough.webp',sk(BR,sport.SKIN),86,1024); save(OUT+'-body_normal.webp',BN,86,1024); save(OUT+'-cloth_color.webp',CC,90); save(OUT+'-cloth_rough.webp',sk(CR,CR*0),86,1024); save(OUT+'-cloth_normal.webp',CN,88,1024); log('done')
