# make.py [size] [who]: builds a trainer and writes the files to $WORK/emi/out. size is the width of the pictures: 2048, or 1024 for a quick try. who: emi or man (Ren).
import time,sys,os,importlib; os.environ['WHO']=sys.argv[2] if len(sys.argv)>2 else os.environ.get('WHO','emi')
from rig import *; import face as fc, head as hd; from who import ME
name=ME['file']; Z=int(sys.argv[1]) if len(sys.argv)>1 else 2048; t0=time.time(); OUT=mh.HERE+'out/'+name; log=lambda *a: print(f'{time.time()-t0:5.1f}',*a)
V,ey=fc.shape(); W,J,PAR=rigof(V)
if 'settle' in ME: V[:NB],J,W[:NB]=settle(V[:NB],W[:NB],J,KEEP,*ME['settle'])
if 'yoke' in ME: V[:NB]=yoke(V[:NB],W[:NB],J,**ME['yoke'])
eb=fc.eyeballs(ey)
for s in 'LR': J['eye.'+s]=eb[s][0]; J['foot.'+s]=J['foot.'+s]+[0,ME['ankle'],0]   # the ankle bends where it does on the other trainers
B=V[:NB].copy(); W=W[:NB]; mm=lambda P:P*1000-[0,ey,0]; IX={n:i for i,n in enumerate(KEEP)}; ex=(KEEP.append('tail'),PAR.__setitem__('tail','head'),IX.__setitem__('tail',len(KEEP)-1)) if ME['high'] else 0; W=np.c_[W,np.zeros((NB,len(KEEP)-W.shape[1]))]
AD,ADIR=arms(B,W[:,[i for i,k in enumerate(KEEP) if k in J]],J,[k for k in KEEP if k in J],PAR,os.path.dirname(os.path.abspath(__file__))+'/arms/'+name+'.json'); LD,LDIR=arms(B,W[:,[i for i,k in enumerate(KEEP) if k in J]],J,[k for k in KEEP if k in J],PAR,os.path.dirname(os.path.abspath(__file__))+'/arms/'+name+'.json','leg'); AD=np.concatenate([AD,LD],1)
one=lambda n,w=1.:(lambda a:(a.__setitem__(IX[n],w),a)[1])(np.zeros(len(KEEP)))
# ---- the blink: the upper lid slides down over the eyeball ----
P=mm(B); ax=np.abs(P[:,0]); L=fc.LID; upc=fc.bez(fc.UP,np.linspace(0,1,200)[:,None])[::-1]; loc=fc.bez(fc.LOW,np.linspace(0,1,200)[:,None]); yu=np.interp(ax,upc[:,0],upc[:,1]); yl=np.interp(ax,loc[:,0],loc[:,1]); (xo,yo),(xi,yi)=fc.UP[0],fc.UP[3]; gap=np.maximum(yu-yl+.35,0)*S(xo-.2,xo-1.6,ax)*S(xi-.2,xi+1,ax)*(ax>xi+.2)*(ax<xo-.6); slope=(yo-yi-.8)*(ax-xi)/(xo-xi-.6); D=13.; d=P[:,1]-yu; h=np.zeros(NB,bool); h[fc.HEAD]=True; skin=h&~np.isin(np.arange(NB),fc.SOCK)|np.isin(np.arange(NB),L); mov=skin&(d>-7)&(P[:,1]>yi+.6+slope)&(d<D)&(P[:,2]>90)&(gap>0); M_=fc.mirror(V)[0]; UPL=np.array(L[3:18]); UPL=np.r_[UPL,M_[UPL]]; mov[UPL]=True; d[UPL]=0
d_=np.maximum(d,0); go=-gap*(1-S(3.2,D,d_)); X=P.copy(); X[mov,1]+=go[mov]; r=fc.EYE['R']+.75+.05*d_; cz=fc.EYE['front']-fc.EYE['R']; q=r*r-(np.abs(X[:,0])-fc.EYE['c'][0])**2-(X[:,1]-fc.EYE['c'][1])**2; zb=cz+np.sqrt(np.maximum(q,0)); near_=np.where(q>0,zb,-1e9); X[mov,2]=np.maximum(np.where(d_<4,near_+(d<-.7)*np.clip(-d,0,5)*.35,X[:,2]),near_)[mov]; X[mov&(X[:,2]<-1e8),2]=P[mov&(X[:,2]<-1e8),2]
from scipy.spatial import cKDTree
top_=np.array([v for v in np.where(np.isin(np.arange(NB),L)|np.isin(np.arange(NB),fc.mirror(V)[0][L]))[0] if v in set(UPL)]); so=np.array([v for v in fc.SOCK if P[v,1]>yi+slope[v] and v not in set(top_)]); BL=X-P; q=skin*~np.isin(np.arange(NB),L)*~np.isin(np.arange(NB),fc.mirror(V)[0][L])*S(xo-12.6,xo-5.6,ax)*S(xo+17.4,xo+7.4,ax)*(P[:,2]>80)*(np.abs(P[:,1])<26)
for _ in range(8): BL+=(AV@BL-BL)*(.5*q)[:,None]
c_=np.array([fc.EYE['c'][0],fc.EYE['c'][1],cz]); e=(P+BL)*np.c_[np.sign(P[:,0]),np.ones((NB,2))]-c_; r=np.linalg.norm(e,axis=1); k=skin&(r<fc.EYE['R']+.75)&(np.linalg.norm(BL,axis=1)>.05); BL[k]+=(e[k]/r[k,None]*(fc.EYE['R']+.75-r[k])[:,None])*np.c_[np.sign(P[k,0]),np.ones((k.sum(),2))]
dd,ii=cKDTree(P[top_]).query(P[so]); BL[so]=BL[top_][ii]*S(18,6,dd)[:,None]-np.array([0,0,1.2])*S(.2,1.5,dd)[:,None]*(np.linalg.norm(BL[top_][ii],axis=1)>1)[:,None]; BL/=1000
skinned=lambda R,K: np.stack([R if K is None else K,R,R],-1)   # red: where there is skin
def relief(H,Z,k=.8):
    "a height picture as the slopes that the light follows"
    s=2048/Z; gx=cv2.Sobel(H,cv2.CV_32F,1,0,scale=1/8)/s; gy=cv2.Sobel(H,cv2.CV_32F,0,1,scale=1/8)/s; n=np.stack([-gx*k,gy*k,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return (n*.5+.5).astype(np.float32)
# ---- the head ----
hf=[i for n in (1,6,7,8) for i in ISL[n]]; isl=np.array([n for n in (1,6,7,8) for _ in ISL[n]]); hq=np.array([Q[i] for i in hf]); ou=np.array([[VT[t] for _,t in FB[i]] for i in hf]); u2=np.zeros_like(ou)
for n in (1,6,7,8): k=isl==n; a,b=hd.place(ou[k][...,0],ou[k][...,1],n); u2[k]=np.stack([a,b],-1)
hv,hq2=np.unique(hq,return_inverse=True); hq2=hq2.reshape(-1,4); Q2,C2,U2=subdivide(hq2,dict(P=B[hv],B=B[hv]+BL[hv],W=W[hv]),dict(u=u2,o=ou),lin=('W',)); HT=tri(Q2); HN=seam(hq2,normals(C2['P'],HT),normals(B,T)[hv])
# drawn figures have clean light on the face: around the nose and the eye sockets the light follows a simpler shape underneath
E2=np.unique(np.sort(np.stack([Q2,np.roll(Q2,-1,1)],-1).reshape(-1,2),1),axis=0); n2_=len(C2['P']); A2_=sparse.coo_matrix((np.ones(len(E2)*2),(np.r_[E2[:,0],E2[:,1]],np.r_[E2[:,1],E2[:,0]])),(n2_,n2_)).tocsr(); A2_=sparse.diags(1/np.asarray(A2_.sum(1)).ravel())@A2_
M2=mm(C2['P']); ax2=np.abs(M2[:,0]); y2=M2[:,1]; X2_=C2['P'].copy(); reg=S(80,100,M2[:,2])*S(-46,-38,y2)*S(46,34,y2)
for _ in range(220): X2_+=(A2_@X2_-X2_)*(.7*reg)[:,None]
NX=normals(X2_,HT); kk=reg*np.clip(.78*np.exp(-((ax2)/13)**4)*S(-36,-31,y2)+.72*np.exp(-((ax2-20)/22)**4-((y2-11)/13)**4)+.35,0,.80)*ME['clean']; HN=HN*(1-kk[:,None])+NX*kk[:,None]; HN/=np.linalg.norm(HN,axis=1,keepdims=True)
ao=light(C2['P'],HN,(np.r_[C2['P'],B],np.r_[HT,T[(B[T][:,:,1].max(1)<J['neck02'][1])]+len(C2['P'])]),.05); log('head',len(C2['P']))
hi,hu,ht=weld(Q2,U2['u']); _=None
hou=np.zeros((len(hi),2)); k=np.c_[Q2.reshape(-1,1),np.round(U2['u'].reshape(-1,2)*1e6)].astype(np.int64); inv=np.unique(k,axis=0,return_inverse=True)[1].ravel(); hou[inv]=U2['o'].reshape(-1,2); isl2=np.zeros(len(hi)); isl2[inv]=np.repeat(np.tile(isl,4).reshape(4,-1).T.reshape(-1),4)
im,hit=raster(Z,hu,ht,[mm(C2['P'][hi]),HN[hi],hou,ao[hi][:,None],isl2[:,None]]); im=spread(im,hit); im[...,8]=np.clip(im[...,8],0,1); log("head drawn")
HC,HR,lm,scalp=getattr(hd,ME['paint'])(Z,im[...,0:3],im[...,3:6],im[...,6:8],im[...,8],hit,np.round(im[...,9]).astype(int)); HC=HC.copy(); HR=HR.copy()
cx,cy,r=hd.EYEP; n=int(2*r*Z); e=cv2.resize((hd.iris_life if ME['face'].get('natural') else hd.iris)(),(n,n),interpolation=cv2.INTER_AREA); y0,x0=int((cy-r)*Z),int((cx-r)*Z); HC[y0:y0+n,x0:x0+n]=e; HR[max(0,y0-3):y0+n+3,max(0,x0-3):x0+n+3]=.06
if hd.SKIN is not None: hd.SKIN[max(0,y0-3):y0+n+3,max(0,x0-3):x0+n+3]=0
parts={'head':dict(P=C2['P'][hi],N=HN[hi],U=hu,W=C2['W'][hi],I=ht,blink=C2['B'][hi]-C2['P'][hi])}
def join(a,b): n=len(a['P']); keys=set(a)|set(b); z=lambda d,k: d.get(k,np.zeros((len(d['P']),3))); return {k:np.concatenate([a['I'],b['I']+n]) if k=='I' else np.concatenate([z(a,k),z(b,k)]) for k in keys}
# eyes: the front of a ball, with a small bulge over the iris
an=np.radians(np.r_[0,4,9,14,18.5,22,25,28.5,33,40,48,56,64]); m=36
for s,g in (('L',1),('R',-1)):
    c,R=eb[s]; pts=[];uv=[];nn=[]
    for a in an:
        for j in range(m+1): f=2*np.pi*j/m; d=np.array([np.sin(a)*np.cos(f),np.sin(a)*np.sin(f),np.cos(a)]); yw=np.radians(ME['face']['yaw'])*g; d=np.array([d[0]*np.cos(yw)+d[2]*np.sin(yw),d[1],d[2]*np.cos(yw)-d[0]*np.sin(yw)]); b=1+.018*np.exp(-(np.degrees(a)/17)**4); pts.append(c+d*R*b); nn.append(d); q=hd.eyeuv(np.degrees(a)); uv.append([cx+r*q*np.cos(f)*.985,cy-r*q*np.sin(f)*.985])
    I=np.array([[i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1] for i in range(len(an)-1) for j in range(m)]+[[i*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1] for i in range(1,len(an)-1) for j in range(m)]); parts['head']=join(parts['head'],dict(P=np.array(pts),N=np.array(nn),U=np.array(uv),W=np.tile(one('eye.'+s),(len(pts),1)),I=I))
# ---- lashes ----
import lash; parts['opacity']=lash.make(fc,eb,ey,one,ME['lash'])
outfit=importlib.import_module(ME['clothes']); parts['body'],BC,BR,BN=outfit.make(B,W,J,Z,log,AD)
# the skin of the head meets the skin of the neck in the same colour
bp=parts['body']; hp=C2['P'][hi]; dd,ii=cKDTree(bp['P']).query(hp); k=(dd<3e-4)&(isl2==1); at=lambda I,U: cv2.GaussianBlur(I,(0,0),Z/512)[np.clip((U[:,1]*Z).astype(int),0,Z-1),np.clip((U[:,0]*Z).astype(int),0,Z-1)]; rat=np.clip(at(BC,bp['U'][ii[k]])/np.maximum(at(HC,hu[k]),.02),.7,1.4); q=max(1,Z//512); ps=im[::q,::q,:3]; dd,ii=cKDTree(mm(hp[k])).query(ps.reshape(-1,3),k=12); w=1/(dd+2)**2; R_=(rat[ii]*w[...,None]).sum(1)/w.sum(1)[:,None]; R_=(1+(R_-1)*S(46,2,dd[:,0])[:,None]).reshape(ps.shape); R_=cv2.resize(cv2.GaussianBlur(R_.astype(np.float32),(0,0),1.5),(Z,Z)); keep=(np.round(im[...,9])==1)[...,None]*(1-scalp[...,None]); HC=np.where(keep>0,HC*(1+(R_-1)*keep),HC).astype(np.float32)
hair=importlib.import_module(ME['hair']); parts['opacity']=join(parts['opacity'],hair.make(C2['P'],HT,HN,J,ey,one,name)); log('hair')
# the head a little larger, as in drawn figures
HS=ME['head_size']; piv=J['neck02'].copy(); hw={k:v for k,v in {'neck02':.15,'neck03':.6,'head':1.,'tail':1.,'eye.L':1.,'eye.R':1.}.items() if k in J}
for p in parts.values(): w=sum(p['W'][:,IX[k]]*v for k,v in hw.items())[:,None]; p['P']=p['P']+(p['P']-piv)*HS*w; p['blink']=p['blink']*(1+HS*w) if 'blink' in p else np.zeros_like(p['P'])
for k,v in hw.items(): J[k]=J[k]+(J[k]-piv)*HS*v
# she stands tall: the finished head and neck come back over the shoulders
if 'tall' in ME:
    hw={k:v for k,v in {'neck01':.15,'neck02':.5,'neck03':.85,'head':1.,'tail':1.,'eye.L':1.,'eye.R':1.}.items() if k in J}
    for p in parts.values(): p['P']=p['P']-np.array([0,0,ME['tall']])*sum(p['W'][:,IX[k]]*v for k,v in hw.items())[:,None]
    for k,v in hw.items(): J[k]=J[k]-np.array([0,0,ME['tall']])*v
# the soles of the shoes lift the whole figure, and then it is made as tall as we want
import shoe
for p in parts.values(): p['P']=p['P']+[0,shoe.SOLE,0]
for k in J: J[k]=J[k]+[0,shoe.SOLE,0]
top_y=np.percentile(parts['head']['P'][:,1],99.9); SC=ME['height_m']/top_y; print('scale',round(SC,4))
for p in parts.values(): p['P']=p['P']*SC; p['blink']=p['blink']*SC
parts['body']['arms'],parts['body']['legs']=parts['body']['D'][:,:12]*SC,parts['body']['D'][:,12:]*SC
for k in J: J[k]=J[k]*SC
ch=J['spine02']+np.array([0,.06,.09]); be=J['spine04']+np.array([0,.03,.09])
for p in parts.values(): p['breath']=p['N']*(ME['breath'][0]*np.exp(-(((p['P']-ch)/np.array([.13,.10,.12]))**2).sum(1))+ME['breath'][1]*np.exp(-(((p['P']-be)/np.array([.11,.085,.10]))**2).sum(1)))[:,None]
for p in parts.values(): p.setdefault('blink',np.zeros((len(p['P']),3)))
del parts['body']['blink']; order=['body','head','opacity']; 
# where hands rest on this head, against the first trainer's head (shares of the body height), hair counted in
FIRST=dict(top=.0944,back=-.0892,front=.0540,side=.0501); H_=J['head'][1]+.16; Pq=np.concatenate([p['P'][(p['W'][:,IX['head']]>.99)] for k,p in parts.items() if k!='body']); Pq=Pq[np.linalg.norm(Pq-J['tail'],axis=1)>.034] if 'tail' in J else Pq; Pq=(Pq-J['head'])/H_; upq=Pq[Pq[:,1]>.03]; new=dict(top=np.percentile(Pq[:,1],99.7),back=upq[:,2].min(),front=upq[(abs(upq[:,0])<.02)&(upq[:,1]>.055)][:,2].max(),side=np.abs(upq[upq[:,1]>.045][:,0]).max()); sz=(new['front']-new['back'])/(FIRST['front']-FIRST['back']); FIT=[round(float(v),4) for v in (new['side']/FIRST['side']*.97,new['top']/FIRST['top']*.965,sz,0,0,new['back']-FIRST['back']*sz)]; print('FIT',FIT)
write(OUT+'.body',{k:parts[k] for k in order},J,PAR,skull=FIT,armsAt=ADIR,legsAt=LDIR,tilt=[3,7],**({'high':1} if ME['high'] else {}),**({'soft':1} if ME.get('soft') else {}))
save(OUT+'-head_color.webp',HC); save(OUT+'-head_rough.webp',skinned(HR,hd.SKIN),90,512); save(OUT+'-head_normal.webp',relief(hd.RELIEF,Z),88,min(Z,1024)) if hd.RELIEF is not None else save(OUT+'-head_normal.webp',np.zeros((64,64,3),np.float32)+[.5,.5,1]); save(OUT+'-body_color.webp',BC); save(OUT+'-body_rough.webp',skinned(BR,outfit.SKIN),90,512); save(OUT+'-body_normal.webp',BN,86,min(Z,1024)); hair.atlas(OUT); log('done')
