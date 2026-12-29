# fit.py: puts our joints into her. The skeleton is turned and stretched until our body lies inside hers.
import os,sys; os.environ['WHO']='woman'; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
from rig import *; from scipy.spatial import cKDTree; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
s=np.load(mh.WORK+'/guest/s.npz'); S_,F=s['V'].copy(),s['F']; S_[:,0]-=np.interp(S_[:,1],[0,.5,.9,1.3,1.42,1.68],[.001,.003,.005,.006,.008,.008]); np.savez(mh.WORK+'/guest/s1.npz',V=S_,F=F); NS=normals(S_,F)
# the average of her two sides, so that the skeleton is even
S2=np.r_[S_,S_*[-1,1,1]]; N2=np.r_[NS,NS*[-1,1,1]]
P=dict(gender='female',race={'asian':.3,'caucasian':.7},muscle=.55,weight=0.,ideal=.4,height=.05,cup=.1,extra={'breast/nipple-point-decr':1,'breast/nipple-size-decr':1,'lr:legs/upperleg-muscle-incr':.3,'hip/hip-scale-horiz-incr':.2})
V,_,_=mh.shape(P); k=1.655/V[:NB,1].max(); V=V*k; W,J,PAR=rigof(V); B=V[:NB]; W=W[:NB]; IX={n:i for i,n in enumerate(KEEP)}
keys=['pelvis','spine03','spine01','neck01','head','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L','toes.L']; mid=set(keys[:5])
tip=J['finger3-3.L']; 
SEG={'pelvis':('pelvis','spine03'),'spine05':('pelvis','spine03'),'spine04':('pelvis','spine03'),'spine03':('spine03','spine01'),'spine02':('spine03','spine01'),'spine01':('spine01','neck01'),'neck01':('neck01','head'),'neck02':('neck01','head'),'neck03':('neck01','head'),'head':('head',None),'eye.L':('head',None),'clavicle.L':('clav','upperarm01.L'),'shoulder01.L':('clav','upperarm01.L'),'upperarm01.L':('upperarm01.L','lowerarm01.L'),'upperarm02.L':('upperarm01.L','lowerarm01.L'),'lowerarm01.L':('lowerarm01.L','wrist.L'),'lowerarm02.L':('lowerarm01.L','wrist.L'),'wrist.L':('wrist.L','tip'),'upperleg01.L':('upperleg01.L','lowerleg01.L'),'upperleg02.L':('upperleg01.L','lowerleg01.L'),'lowerleg01.L':('lowerleg01.L','foot.L'),'lowerleg02.L':('lowerleg01.L','foot.L'),'foot.L':('foot.L','toes.L'),'toes.L':('foot.L','toes.L')}
for i in range(1,6):
    for j in range(1,4): SEG[f'finger{i}-{j}.L']=('wrist.L','tip')
J0={a:J[a] for a in keys}|{'tip':tip,'clav':J['clavicle.L']}
def unpack(x):
    n={}; i=0
    for a in keys+['tip']:
        if a in mid: n[a]=np.array([0,x[i],x[i+1]]); i+=2
        else: n[a]=x[i:i+3]; i+=3
    n['wrist.L']=WR; n['tip']=WR+HD*HL; n['headrot']=x[i]; n['twist']=np.r_[x[i+1:i+3],np.clip(x[i+3],-.6,.3)]; n['girth']=x[i+4:i+8]; u=n['spine01']-J0['spine01']; n['clav']=J0['clav']+u*.5+(n['neck01']-J0['neck01'])*.5; return n
def rot(a,b): a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def xf(n):
    T_={}
    for b,(p,q) in SEG.items():
        if q is None: R=Ro.from_euler('x',n['headrot']).as_matrix(); T_[b]=(R,J0['head'],n['head']); continue
        a0,a1=J0[p],J0[q]; b0,b1=n[p],n[q]; u=(a1-a0)/np.linalg.norm(a1-a0); l=np.linalg.norm(b1-b0)/np.linalg.norm(a1-a0); g=1.
        if 'arm' in b and b!='wrist.L': g=n['girth'][0]
        if 'leg' in b: g=n['girth'][1]
        if b.startswith(('pelvis','spine')): g=n['girth'][2]
        R=rot(a1-a0,b1-b0); tw=0
        if 'upperarm' in b: tw=n['twist'][0]
        if 'lowerarm' in b: tw=n['twist'][1]
        if b=='wrist.L' or 'finger' in b: tw=n['twist'][2]; g=l=1.03
        if b in('foot.L','toes.L'): g=1.
        R=Ro.from_rotvec(tw*(b1-b0)/np.linalg.norm(b1-b0)).as_matrix()@R; G_=np.eye(3)*g+(l-g)*np.outer(u,u); T_[b]=(R@G_,a0,b0)
    return T_
def move(n,P,w):
    T_=xf(n); out=np.zeros_like(P)
    for b,(M,a,c) in T_.items():
        i=IX[b]; m=w[:,i]>0; out[m]+=w[m,i][:,None]*((P[m]-a)@M.T+c)
    return out
left=B[:,0]>=-1e-4; WL=W.copy()
for b in KEEP:
    if b.endswith('.R'): WL[:,IX[b[:-2]+'.L']]+=WL[:,IX[b]]*0; WL[:,IX[b]]=0
WL/=np.maximum(WL.sum(1,keepdims=True),1e-9)
rg=np.random.default_rng(0); y=B[:,1]; use=left&(y<J['head'][1]+.02); hnd=W[:,[i for i,k in enumerate(KEEP) if k.startswith('finger')]].sum(1); use&=hnd<.05; ids=np.where(use)[0]; ids=rg.permutation(ids)[:4200]; N0=normals(B,T); tree=cKDTree(np.c_[S2,N2*.03])
x0=[]
WR=np.array([.384,.898,-.006]); HD=np.array([.036,-.095,.025]); HD/=np.linalg.norm(HD); HL=1.03*np.linalg.norm(J0['tip']-J0['wrist.L'])
G0={'pelvis':(.875,0-.02),'spine03':(1.0,-.045),'spine01':(1.24,-.035),'neck01':(1.39,-.05),'head':(1.51,-.01),'upperarm01.L':(.15,1.31,-.045),'lowerarm01.L':(.270,1.09,-.056),'wrist.L':tuple(WR),'upperleg01.L':(.09,.86,-.015),'lowerleg01.L':(.14,.47,-.02),'foot.L':(.155,.075,-.06),'toes.L':(.165,.02,.05),'tip':tuple(WR+HD*HL)}
for a in keys+['tip']: x0+=list(G0[a])
x0=np.array(x0+[0,0,0,0,1,1,1,1],float); ng=len(x0)
def res(x,c,n_): P=move(unpack(x),B[ids],WL[ids]); return np.r_[np.clip(((P-c)*n_).sum(1),-.03,.03)*1.,.25*np.clip(P-c,-.05,.05).ravel(),(x-x0)[:-8]*.6,(x-x0)[-8:-4]*.05,(x-x0)[-4:]*.15]
x=x0.copy()
for it in range(26):
    n=unpack(x); P=move(n,B[ids],WL[ids]); full=move(n,B,WL); Nn=normals(full*1.,T)[ids]; dd,ii=tree.query(np.c_[P,Nn*.03]); r=least_squares(res,x,args=(S2[ii],N2[ii]),method='trf',max_nfev=4,loss='soft_l1',f_scale=.004); x=r.x
    if it%5==4: print(it,'mean mm',(np.linalg.norm(P-S2[ii],axis=1).mean()*1000).round(2),'p95',(np.percentile(np.linalg.norm(P-S2[ii],axis=1),95)*1000).round(1))
n=unpack(x); [print(a,np.round(n[a],3)) for a in keys+['tip','headrot','twist','girth']]
full=move(n,B,WL); M=mh; T_=xf(n); JN={}
for b in J:
    bl=b if b.endswith('.L') or '.' not in b else b[:-2]+'.L'; A_,a,c=T_[bl]; q=J[bl] ; JN[b]=(A_@(q-a)+c)*([-1,1,1] if b.endswith('.R') else 1)
from face import mirror
mi,_=mirror(B); full[~left]=(full[mi]*[-1,1,1])[~left]; ctr=np.abs(B[:,0])<1e-4; full[ctr,0]=0; np.savez(mh.WORK+'/guest/f1.npz',B=full,W=W,J=np.array([JN[b] for b in KEEP]),mi=mi)
np.save(mh.WORK+'/guest/par.npy',PAR)
