# make.py: the seated mentor: her own figure on our joints, with our forearms and hands in her sleeves. Run it, then node ../arms.cjs sayo, and run it once more.
import sys,os,time; os.environ['WHO']='sayo'; HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,HERE)
from rig import *; import head as hd, sport, who; from who import ME; from scipy.spatial import cKDTree
t0=time.time(); log=lambda *a: print(f'{time.time()-t0:5.1f}',*a,flush=True); OUT=mh.HERE+'out/'+ME['file']; IX={n:i for i,n in enumerate(KEEP)}
b=np.load('b1.npz'); OFF,SC=b['off'],float(b['sc']); B,W=b['B'],b['W']; J=dict(zip(KEEP,b['J'])); PAR=np.load('par.npy',allow_pickle=True).item(); L=lambda y: y*SC+OFF[1]; FLOOR=L(-.4999)
for a_,m_,b_ in (('upperleg01','upperleg02','lowerleg01'),('lowerleg01','lowerleg02','foot'),('upperarm01','upperarm02','lowerarm01'),('lowerarm01','lowerarm02','wrist')):
    for s in ('.L','.R'): p0,p1=J[a_+s],J[b_+s]; e_=p1-p0; J[m_+s]=p0+e_*np.clip(((J[m_+s]-p0)@e_)/(e_@e_),.2,.8)
ROLL=np.radians(12.); EC=np.array([.022,1.517,.075])
for s,g in (('L',1),('R',-1)): J['eye.'+s]=EC+np.array([.032*g*np.cos(ROLL),-.032*g*np.sin(ROLL),-.02])
d=np.load('p1.npz'); P0,W0,N0,t0_=d['P'],d['W'],d['N'],d['T']; u=np.load('u.npz'); V,U,T_=u['V'],u['U'],u['T']; Z=int(u['Z']); n=len(P0)
e=np.r_[t0_[:,[0,1]],t0_[:,[1,2]],t0_[:,[2,0]]]; G=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); G.data[:]=1; G=sparse.diags(1/np.asarray(G.sum(1)).ravel())@G
# ---- hands and forearms, which start inside the cuffs ----
al=lambda Q: (lambda q: (q-J['lowerarm01.L'])@((J['wrist.L']-J['lowerarm01.L'])/np.linalg.norm(J['wrist.L']-J['lowerarm01.L'])))(np.stack([np.abs(Q[...,0]),Q[...,1],Q[...,2]],-1)); K_=ME['kit']; K_['guest']=lambda Q: np.where((np.abs(Q[...,0])>.17)&(Q[...,1]<L(-.1)),al(Q)-.055,-1.)
c=np.zeros((Z,Z,3),np.float32); hit=u['hit']; c[hit]=u['col']; pos=u['pos']; fa=(np.abs(pos[:,0])>9)
o=np.load('m1.npz'); tr=o['P'][o['T']].mean(1); fs=(np.abs(tr[:,0])>.2)&(tr[:,1]<-.32)&(tr[:,1]>-.40)&(o['C'][:,0]-o['C'][:,2]>.12); tone=np.median(o['C'][fs],0); print('forearm colour',tone.round(3)); base=getattr(hd,ME['skin'])['skin']; K_['bake']=lambda Q,c,Z: (c*(tone/base)).astype(np.float32)
AD=np.zeros((NB,21)); parts={}; parts['body'],BC,BR,BN=sport.make(B,W,J,2048,log,AD); q=parts['body']['P']; print('hands',len(q),q.min(0).round(3),q.max(0).round(3))
# ---- shoulders: the shape that the shirt needs when an arm goes up or forward ----
tw=t0_; fl=np.array([-1.,1,1]); swap=[IX[k[:-1]+{'L':'R','R':'L'}[k[-1]]] if k[-2:] in('.L','.R') else IX[k] for k in KEEP]; space=np.sqrt(np.linalg.norm(np.cross(P0[tw[:,1]]-P0[tw[:,0]],P0[tw[:,2]]-P0[tw[:,0]]),axis=1).mean()); more=int(np.clip((.0125/space)**2,1,12)); print('spacing',space.round(4),'x',more); f_=HERE+'/arms/sayo.json'
DL,ADIR=arms(P0,W0,J,KEEP,PAR,f_,mesh=(G,tw),more=more,mirror=False); DR,_=arms(P0*fl,W0[:,swap],J,KEEP,PAR,f_,mesh=(G,tw[:,[0,2,1]]),more=more,mirror=False); DA=np.where((P0[:,0]>0)[:,None,None],DL,DR*fl)*S(0,.015,np.abs(P0[:,0]))[:,None,None]
for _ in range(50): DA=DA+((G@DA.reshape(n,-1)).reshape(DA.shape)-DA)*.6
free=(1-W0[:,IX['head']])*(1-.8*d['hair']); 
for _ in range(20): free=.5*free+.5*(G@free)
DA*=free[:,None,None]; l=np.linalg.norm(DA,axis=2,keepdims=True); DA*=np.minimum(1,.079/np.maximum(l,1e-9)); print('most in mm',(l.max((0,2))*1000).round(1))
P,N,W2,D2=P0[V],N0[V],W0[V],DA[V]
# ---- blinking: the skin above the eye slides down over it, along the tilt of her head ----
px=lambda l: np.array([(x/11000-.045,1.555-y/11000) for x,y in l]); R2=np.array([[np.cos(ROLL),-np.sin(ROLL)],[np.sin(ROLL),np.cos(ROLL)]])   # turns her tilted face level
EY=[(px([(225,276),(270,266),(340,256),(400,258),(450,275),(500,315),(545,375),(562,406)]),px([(225,276),(280,310),(330,352),(400,365),(460,372),(520,384),(562,406)])),(px([(948,532),(985,500),(1040,480),(1100,478),(1160,487),(1220,512),(1270,540),(1300,556)]),px([(948,532),(1000,548),(1050,562),(1120,574),(1180,578),(1230,575),(1270,565),(1300,556)]))]
def finer(T_,cols,pick):
    "each picked triangle becomes four; its edges stay where they are"
    k=pick(T_); q=T_[k]; e=np.sort(np.stack([q,np.roll(q,-1,1)],-1).reshape(-1,2),1); u_,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.reshape(-1,3); n=len(cols['P']); c={i:np.concatenate([v,(v[u_[:,0]]+v[u_[:,1]])/2]) for i,v in cols.items()}; m=inv+n; a,b_,d_=q.T; x,y,z=m.T; return np.concatenate([T_[~k],np.c_[a,x,z],np.c_[x,b_,y],np.c_[z,y,d_],np.c_[x,y,z]]),c
C_=dict(P=P,N=N,U=U,W=W2,D=D2.reshape(len(P),-1))
for _ in range(2):
    mid_=[(np.concatenate([a,b_]).mean(0)-EC[:2])@R2.T for a,b_ in EY]; near_eye=lambda T_: (C_['P'][T_][:,:,2].min(1)>.045)&(np.min([np.abs(((C_['P'][T_].mean(1)[:,:2]-EC[:2])@R2.T-c)/[.023,.019]).max(1) for c in mid_],0)<1)
    T_,C_=finer(T_,C_,near_eye)
P,N,U,W2,D2=C_['P'],C_['N'],C_['U'],C_['W'],C_['D']; N=N/np.linalg.norm(N,axis=1,keepdims=True); print('points now',len(P))
flat=(P[:,:2]-EC[:2])@R2.T; BL=np.zeros_like(P); nx=0
for up,lo in EY:
    up,lo=((x-EC[:2])@R2.T for x in (up,lo)); x,y=flat.T; x0,x1=up[0,0],up[-1,0]; yu=np.interp(x,*up.T); yl=np.interp(x,*lo.T); fr=(P[:,2]>.05)&(N[:,2]>-.2)&(x>x0-.006)&(x<x1+.006)&(y>lo[:,1].min()-.012)&(y<up[:,1].max()+.020); H=.0115; dy=np.zeros(len(P)); wx=S(x0-.003,x0+.003,x)*S(x1+.003,x1-.003,x); ins=fr&(y<=yu)&(y>=yl); abv=fr&(y>yu)&(y<yu+H); gap=yu-yl; dy[ins]=(yl-y)[ins]-.0005; dy[abv]=(-(gap+.0002)*np.clip(1-(y-yu)/H,0,1)**1.3)[abv]; dy*=wx
    tz=cKDTree(flat[fr]); zf=P[fr][:,2]; Y=np.c_[x,y+dy]; mv=fr&(np.abs(dy)>1e-5); dd,ii=tz.query(Y[mv],k=6); w=1/(dd+3e-4)**2; z1=(zf[ii]*w).sum(1)/w.sum(1); m2=np.c_[np.zeros(mv.sum()),dy[mv]]@R2; BL[mv,:2]=m2; BL[mv,2]=np.clip(z1-P[mv,2],-.004,.004)+np.where(ins[mv],-.0010,.0011*np.clip(-dy[mv]/.005,0,1)); nx+=mv.sum()
print('blink',nx,'points, most mm',(np.abs(BL).max(0)*1000).round(1))
parts['head']=dict(P=P,N=N,U=U,W=W2,I=T_,blink=BL,arms=D2.reshape(len(P),-1)); parts['body'].pop('D')
# ---- breath: chest and belly under the shirt ----
ch=J['spine01']+np.array([0,.02,.10]); be=J['spine04']+np.array([0,.02,.12])
for p in parts.values(): p['breath']=p['N']*(.0060*np.exp(-(((p['P']-ch)/np.array([.13,.11,.12]))**2).sum(1))+.0085*np.exp(-(((p['P']-be)/np.array([.12,.09,.10]))**2).sum(1)))[:,None]
# the same upper body is used for the standing figure (../standing)
np.savez('h1.npz',FLOOR=FLOOR,kit=np.array([tone/base]),**{k:parts['head'][k] for k in ('P','N','U','W','I','blink','arms','breath')},J=np.array([J[k] for k in KEEP]),adir=np.array(ADIR))
# ---- her mouth, parted exactly where her lips meet ----
from seated.speak import speak; flat_=np.zeros((Z,Z,3),np.float32); flat_[hit]=u['col']; parts['head'],parts['mouth']=speak(parts['head'],J,IX,spread(flat_,hit))
# ---- pictures ----
hair_=np.zeros((Z,Z),np.float32); col=u['col'].copy(); lum=col.mean(1); warm=col[:,0]-col[:,2]; sk=S(.10,.17,warm)*S(.30,.42,lum); hr=S(.34,.26,lum)*S(.13,.08,warm)*(pos[:,1]>L(-.03)); clo=(warm<.12)&(lum>.40)&(pos[:,1]<L(.205))
# deep shade painted into the armpits and the inner sleeves would show as stains when an arm lifts: there the cloth gets nearly its own even colour
ys=(pos[:,1]-OFF[1])/SC; axs=np.abs(pos[:,0])/SC; zone=S(.105,.135,axs)*S(.24,.215,axs)*S(-.30,-.26,ys)*S(.13,.06,ys)*clo; zone=np.maximum(zone,S(-.112,-.16,ys)*S(.150,.165,axs)*S(-.32,-.31,ys)*(warm<.2)*(lum<.7)*.9); arm_=S(.112,.135,axs)*S(.275,.255,axs)*S(-.310,-.300,ys)*S(.015,-.015,ys)*(pos[:,2]>-.185*SC+OFF[2]); zone=np.maximum(zone,arm_*(lum<.74)); white=np.median(col[clo&(lum>.75)],0); want=white*(1+.30*np.clip((lum/white.mean()-1),-.25,.2))[:,None]; k=(zone*S(.86,.74,lum))[:,None]; col=col*(1-k)+want*k; print('cloth',white.round(3)); ro=.80*np.ones(len(col),np.float32); ro=ro*(1-sk)+.50*sk; ro=ro*(1-hr)+.46*hr
inside=np.zeros(len(col),bool); q=(pos[:,:2]-EC[:2])@R2.T
for up,lo in EY: up,lo=((x-EC[:2])@R2.T for x in (up,lo)); inside|=(pos[:,2]>.05)&(q[:,0]>up[0,0])&(q[:,0]<up[-1,0])&(q[:,1]<np.interp(q[:,0],*up.T))&(q[:,1]>np.interp(q[:,0],*lo.T))
ro[inside]=.12; sk[inside]=0; im=np.zeros((Z,Z,8),np.float32); nm_=u['nm']*(1-.75*np.maximum(arm_,0)[:,None])+np.array([0,0,1.])*.75*np.maximum(arm_,0)[:,None]; im[hit]=np.c_[col,ro,sk,nm_]; im=spread(im,hit); log('pictures')
# ---- she sits on the floor ----
for p in parts.values(): p['P']=p['P']-[0,FLOOR,0]
for k in J: J[k]=J[k]-[0,FLOOR,0]
FIRST=dict(top=.0944,back=-.0892,front=.0540,side=.0501); H_=1.64; Pq=(parts['head']['P'][parts['head']['W'][:,IX['head']]>.99]-J['head'])/H_; up=Pq[Pq[:,1]>.03]; new=dict(top=np.percentile(Pq[:,1],99.7),back=up[:,2].min(),front=up[(abs(up[:,0])<.03)&(up[:,1]>.055)][:,2].max(),side=np.abs(up[up[:,1]>.045][:,0]).max()); sz=(new['front']-new['back'])/(FIRST['front']-FIRST['back']); FIT=[round(float(v),4) for v in (new['side']/FIRST['side']*.97,new['top']/FIRST['top']*.965,sz,0,0,new['back']-FIRST['back']*sz)]; print('FIT',FIT)
write(OUT+'.body',{k:parts[k] for k in ('body','head','mouth')},J,PAR,skull=FIT,armsAt=ADIR,legsAt=[],tilt=[3,7],soft=1,seat=dict(tall=H_,roll=16.5,yaw=0.))
skinned=lambda R,K: np.stack([K,R,R],-1); save(OUT+'-head_color.webp',im[...,:3],90); save(OUT+'-head_rough.webp',skinned(im[...,3],im[...,4]),88,1024); nz=im[...,5:]; save(OUT+'-head_normal.webp',nz*.5+.5,88,2048); save(OUT+'-body_color.webp',BC,88,1024); save(OUT+'-body_rough.webp',skinned(BR,sport.SKIN),88,512); save(OUT+'-body_normal.webp',BN,86,1024); save(OUT+'-opacity_color.webp',np.zeros((8,8,4),np.float32)); log('done')
