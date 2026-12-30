# make.py: the guide who lies on her front, exactly as the owner supplied her. Nothing of her shape, her clothes or her picture is changed: she only gets a few joints and shapes, so that she can breathe, blink, speak,
# move her head and the hand it rests on by a few degrees, and sway her feet. Run dump.py first (it unpacks the file), then this.
import sys,os,time; os.environ['WHO']='woman'; HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,HERE)
from rig import *; from scipy.spatial import cKDTree; from scipy.sparse.linalg import spsolve; from mouth import make as speak
t0=time.time(); log=lambda *a: print(f'{time.time()-t0:5.1f}',*a,flush=True); OUT=os.environ['WORK']+'/emi/out/grace'; SC=1.12; FLOOR=-.307; BONES=['pelvis','head','shin']; IX={n:i for i,n in enumerate(BONES)}
d=np.load('m0.npz'); V,N,U,F=d['V'],d['N'],d['U'],d['F']; W0=lambda x,y,z: np.array([x,y-FLOOR,z])*SC; L2=lambda l: [(x*SC,(y-FLOOR)*SC) for x,y in l]   # from the file's own measure to metres above the floor
_,first,w=np.unique(np.round(V*1e5).astype(int),axis=0,return_index=True,return_inverse=True); w=w.ravel(); p0=V[first]; m=len(p0); t=w[F]; e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; e=e[e[:,0]!=e[:,1]]; G=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(m,m)).tocsr(); G.data[:]=1; deg=np.asarray(G.sum(1)).ravel(); log('points',len(V),'places',m,'triangles',len(F))
tex=cv2.imread('im0.png')[...,::-1]; Z=len(tex); at=lambda uv,im: im[np.clip((uv[:,1]*len(im)).astype(int),0,len(im)-1),np.clip((uv[:,0]*len(im)).astype(int),0,len(im)-1)]; small=cv2.resize(tex,(1024,1024),interpolation=cv2.INTER_AREA)/255.; col=at(U[first],small); lum=col.mean(1); x,y,z=p0.T
# ---- which joint a place goes with: named in a few regions, and evenly in between ----
def between(one,zero):
    v=np.zeros(m); v[one]=1; known=one|zero; f=np.where(~known)[0]; A=sparse.diags(deg)-G; v[f]=spsolve(A[f][:,f].tocsc(),-A[f][:,known]@v[known]); return S(0,1,np.clip(v,0,1))
hair=(lum<.30)&(z>.13)&(y>-.06)&(np.abs(x-.02)<.125); top_=hair|((y>-.005)&(z>.12))|((y>-.052)&(z>.285)&(x<.118)&(x>-.058)); low=((z<.12)|(y<-.17)|(((x>.128)|(x<-.090))&(y<-.02)&(z>0)))&~top_; HW=between(top_,low); KW=between((z<-.28)&(y>-.09),(z>-.28)|(y<-.175)); KW[z>-.28]=0; log('head',(HW>.99).sum(),(HW>.01).sum(),'shins',(KW>.99).sum(),(KW>.01).sum())
W=np.stack([1-np.clip(HW+KW,0,1),HW,KW],1)[w]; P=np.stack([V[:,0],V[:,1]-FLOOR,V[:,2]],1)*SC; J=dict(pelvis=W0(0,-.17,-.12),head=W0(.015,-.075,.245),shin=W0(-.075,-.185,-.425)); PAR=dict(pelvis=None,head='pelvis',shin='pelvis')
# ---- breath: she lies on her front, so the ribs lift her back and widen her sides ----
rib=np.exp(-(((V-[0,-.07,.13])/[.17,.12,.13])**2).sum(1)); loin=np.exp(-(((V-[0,-.10,-.02])/[.16,.10,.10])**2).sum(1)); up=S(-.26,-.12,V[:,1])[:,None]; BR=(np.array([0,1.,.10])*(.0075*rib+.0055*loin)[:,None]+N*(.0040*rib+.0030*loin)[:,None])*up*(1-HW[w])[:,None]*(1-KW[w])[:,None]; print('breath, most mm',(np.linalg.norm(BR,axis=1).max()*1000).round(1))
# ---- two parts: the head with the hand, and the rest ----
c3=V[F].mean(1); hd=(c3[:,2]>.255)&(c3[:,1]>-.085)&(c3[:,0]>-.085)&(c3[:,0]<.125); full=dict(P=P,N=N,U=U,W=W,breath=BR); parts={}
for k,mask in (('head',hd),('body',~hd)): i,j=np.unique(F[mask],return_inverse=True); parts[k]=({q:v[i] for q,v in full.items()},j.reshape(-1,3))
# ---- her mouth: the lower lip parts from the teeth exactly where they meet ----
LINE=L2([(-.0290,.0036),(-.0260,.0004),(-.0225,-.0036),(-.0190,-.0052),(-.0155,-.0063),(-.0105,-.0072),(-.0050,-.0078),(.0000,-.0074),(.0050,-.0064),(.0100,-.0053),(.0150,-.0040),(.0200,-.0018),(.0240,.0002),(.0280,.0025),(.0322,.0052)]); TOP=L2([(-.0290,.0038),(-.0210,.0030),(-.0150,.0020),(-.0100,.0013),(-.0040,.0012),(.0010,.0017),(.0060,.0026),(.0110,.0034),(.0160,.0040),(.0210,.0044),(.0260,.0048),(.0322,.0054)])
HAND=np.array(L2([(.0229,-.070),(.0229,-.045),(.0286,-.0386),(.0371,-.0271),(.0443,-.0207),(.0543,-.0164),(.0614,-.0143),(.0636,-.0086),(.0700,.0014),(.0757,.010),(.0900,.030)]))
c,T_=parts['head']; q=c['P']; k=at(c['U'],small); s_=HAND[1:]-HAND[:-1]; r=q[:,None,:2]-HAND[None,:-1]; a=np.clip((r*s_).sum(-1)/(s_**2).sum(-1),0,1); dd=np.linalg.norm(r-a[...,None]*s_,axis=-1); i=dd.argmin(1); far=dd.min(1)*np.sign(s_[i,0]*r[np.arange(len(q)),i,1]-s_[i,1]*r[np.arange(len(q)),i,0]); lum_=k.mean(1); lips_=np.linalg.norm((q[:,:2]-W0(0,-.003,0)[:2])/[.045,.024],axis=1)<1
skin=S(.002,.018,far)*np.where(lips_,1,(lum_>.33)&(k[:,0]-k[:,2]>.09))*(q[:,2]>W0(0,0,.30)[2])
c,T_,D,ins=speak(c,T_,LINE,skin,J,IX,chin=-.046,jaw=(.050,-.085),size=1.05,top=TOP,go=.45); c['mouth']=D; ins['breath']=ins['P']*0; ins['blink']=ins['P']*0
# ---- blinking: the skin above the eye slides down over it ----
EY=[(L2([(-.0480,.0582),(-.0440,.0612),(-.0400,.0637),(-.0360,.0644),(-.0320,.0641),(-.0280,.0630),(-.0240,.0608),(-.0200,.0584)]),L2([(-.0480,.0582),(-.0440,.0588),(-.0400,.0580),(-.0380,.0576),(-.0340,.0576),(-.0300,.0582),(-.0260,.0583),(-.0200,.0584)])),(L2([(.0145,.0597),(.0180,.0625),(.0210,.0650),(.0240,.0662),(.0280,.0666),(.0330,.0660),(.0380,.0645),(.0420,.0624),(.0460,.0605)]),L2([(.0145,.0597),(.0200,.0597),(.0240,.0595),(.0280,.0596),(.0320,.0600),(.0360,.0610),(.0400,.0610),(.0460,.0605)]))]
from mouth import finer
mid=[np.concatenate([a,b_]).mean(0) for a,b_ in EY]; front=W0(0,0,.30)[2]
for _ in range(2): T_,c=finer(T_,c,lambda T: (c['P'][T][:,:,2].min(1)>front)&(np.min([np.abs((c['P'][T].mean(1)[:,:2]-m_)/[.021,.014]).max(1) for m_ in mid],0)<1))
P_,N_=c['P'],c['N']; BL=np.zeros_like(P_); n_=0
for up,lo in EY:
    up,lo=np.array(up),np.array(lo); x,y=P_[:,:2].T; x0,x1=up[0,0],up[-1,0]; yu=np.interp(x,*up.T); yl=np.interp(x,*lo.T); fr=(P_[:,2]>front)&(N_[:,2]>-.2)&(x>x0-.006)&(x<x1+.006)&(y>lo[:,1].min()-.010)&(y<up[:,1].max()+.018); H=.0095; dy=np.zeros(len(P_)); wx=S(x0-.003,x0+.003,x)*S(x1+.003,x1-.003,x); inn=fr&(y<=yu)&(y>=yl); abv=fr&(y>yu)&(y<yu+H); gap=yu-yl; dy[inn]=(yl-y)[inn]-.0012; dy[abv]=(-(gap+.0011)*np.clip(1-(y-yu)/H,0,1)**1.3)[abv]; dy*=wx
    tz=cKDTree(P_[fr][:,:2]); zf=P_[fr][:,2]; Y=np.c_[x,y+dy]; mv=fr&(np.abs(dy)>1e-5); d_,ii=tz.query(Y[mv],k=6); w_=1/(d_+3e-4)**2; z1=(zf[ii]*w_).sum(1)/w_.sum(1); BL[mv,1]=dy[mv]; BL[mv,2]=np.clip(z1-P_[mv,2],-.004,.004)+np.where(inn[mv],-.0010,.0011*np.clip(-dy[mv]/.005,0,1)); n_+=mv.sum()
print('blink',n_,'points, most mm',(np.abs(BL).max(0)*1000).round(1))
c['blink']=BL; c['I']=T_; b_,Tb=parts['body']; b_['I']=Tb; b_['blink']=b_['P']*0; done=dict(head=c,body=b_,mouth=ins)
# ---- pictures: her own colours, and how much each place shines. Skin is where it is warm and light, hair where it is dark ----
if 'pics' in sys.argv or not os.path.exists(OUT+'-head_color.webp'):
    im=tex/255.; lu=im.mean(2); wa=im[...,0]-im[...,2]; g_=im[...,0]-im[...,1]; cloth=S(.52,.60,lu)*S(.17,.10,wa); hair_=S(.34,.26,lu); sk=np.clip(1-cloth-hair_,0,1); blur=lambda a: cv2.GaussianBlur(a.astype(np.float32),(0,0),3); sk,cl,ha=blur(sk),blur(cloth),blur(hair_); ro=(.50*sk+.86*cl+.46*ha)/np.maximum(sk+cl+ha,1e-3); save(OUT+'-head_color.webp',np.dstack([im,im[...,:1]*0+1]).astype(np.float32)[...,:3],90,3072); save(OUT+'-head_rough.webp',np.stack([sk,ro,ro],-1).astype(np.float32),88,1024); nz=cv2.imread('im1.png')[...,::-1]/255.; save(OUT+'-head_normal.webp',nz.astype(np.float32),88,2048); log('pictures')
write(OUT+'.body',done,J,PAR,armsAt=[],legsAt=[],soft=1,one=1,seat=dict(tall=1.65,lies=1,yaw=0.)); np.savez('out.npz',P=c['P'],N=c['N'],U=c['U'],I=T_,D=c['mouth'],blink=BL,**{'i'+k:v for k,v in ins.items()}); log('done')
