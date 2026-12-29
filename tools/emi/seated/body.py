# body.py: our own body with its joints where hers are: arms, trunk and head as she sits, legs standing. It gives her joints and skin weights, and the parts that her figure does not have.
import os,sys; os.environ['WHO']='woman'; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from rig import *; from scipy.spatial.transform import Rotation as Ro; from face import mirror
SC=.95
PB=dict(gender='female',race={'asian':.7,'caucasian':.3},muscle=.05,weight=-.25,ideal=.6,height=.0,cup=.05,extra={'breast/nipple-point-decr':1,'breast/nipple-size-decr':1,'buttocks/buttocks-volume-decr':.1,'lr:legs/lowerleg-fat-decr':.1})
V,_,_=mh.shape(PB); V=V*(1.62/V[:NB,1].max()); W,J,PAR=rigof(V); B=V[:NB]; W=W[:NB]; IX={n:i for i,n in enumerate(KEEP)}
keys=['pelvis','spine03','spine01','neck01','head','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L','toes.L']; mid=set(keys[:5]); tip=J['finger3-3.L']
SEG={'pelvis':('pelvis','spine03'),'spine05':('pelvis','spine03'),'spine04':('pelvis','spine03'),'spine03':('spine03','spine01'),'spine02':('spine03','spine01'),'spine01':('spine01','neck01'),'neck01':('neck01','head'),'neck02':('neck01','head'),'neck03':('neck01','head'),'head':('head',None),'eye.L':('head',None),'clavicle.L':('clav','upperarm01.L'),'shoulder01.L':('clav','upperarm01.L'),'upperarm01.L':('upperarm01.L','lowerarm01.L'),'upperarm02.L':('upperarm01.L','lowerarm01.L'),'lowerarm01.L':('lowerarm01.L','wrist.L'),'lowerarm02.L':('lowerarm01.L','wrist.L'),'wrist.L':('wrist.L','tip'),'upperleg01.L':('upperleg01.L','lowerleg01.L'),'upperleg02.L':('upperleg01.L','lowerleg01.L'),'lowerleg01.L':('lowerleg01.L','foot.L'),'lowerleg02.L':('lowerleg01.L','foot.L'),'foot.L':('foot.L','toes.L'),'toes.L':('foot.L','toes.L')}
for i in range(1,6):
    for j in range(1,4): SEG[f'finger{i}-{j}.L']=('wrist.L','tip')
J0={a:J[a] for a in keys}|{'tip':tip,'clav':J['clavicle.L']}
# her joints, measured on her figure (its own measure, before scaling)
HER={'pelvis':(0,-.320,-.112),'spine03':(0,-.198,-.108),'spine01':(0,.038,-.100),'neck01':(0,.180,-.088),'head':(0,.285,-.045),'upperarm01.L':(.163,.115,-.098),'lowerarm01.L':(.209,-.162,-.1065),'wrist.L':(.2505,-.412,-.0925),'upperleg01.L':(.088,-.335,-.100),'lowerleg01.L':(.092,-.761,-.092),'foot.L':(.094,-1.187,-.118)}
n={k:np.array(v,float)*SC for k,v in HER.items()}; n['toes.L']=n['foot.L']+(J0['toes.L']-J0['foot.L'])*1.0
hd_=n['wrist.L']-n['lowerarm01.L']; hd_/=np.linalg.norm(hd_); hd_=hd_*.985+np.array([-.03,0,.16]); hd_/=np.linalg.norm(hd_); HS=.97; n['tip']=n['wrist.L']+hd_*np.linalg.norm(J0['tip']-J0['wrist.L'])*HS
u=n['spine01']-J0['spine01']; n['clav']=J0['clav']*[.95,1,1]+u*.5+(n['neck01']-J0['neck01'])*.5
G_ARM,G_LEG,G_TR=.92,.97,.93; TW=dict(up=float(os.environ.get('TU',-.35)),lo=float(os.environ.get('TL',-.55)),hand=float(os.environ.get('TH',-.75)))
def rot(a,b): a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
T_={}
for b,(p,q) in SEG.items():
    if q is None: T_[b]=(np.eye(3),J0['head'],n['head']); continue
    a0,a1=J0[p],J0[q]; b0,b1=n[p],n[q]; u=(a1-a0)/np.linalg.norm(a1-a0); l=np.linalg.norm(b1-b0)/np.linalg.norm(a1-a0); g=G_ARM if 'arm' in b else G_LEG if 'leg' in b else G_TR if b.startswith(('pelvis','spine')) else 1.; tw=0
    if 'upperarm' in b: tw=TW['up']
    if 'lowerarm' in b: tw=TW['lo']
    if b=='wrist.L' or 'finger' in b: tw=TW['hand']; g=l
    R=Ro.from_rotvec(tw*(b1-b0)/np.linalg.norm(b1-b0)).as_matrix()@rot(a1-a0,b1-b0); T_[b]=(R@(np.eye(3)*g+(l-g)*np.outer(u,u)),a0,b0)
left=B[:,0]>=-1e-4; WL=W.copy()
for b in KEEP:
    if b.endswith('.R'): WL[:,IX[b]]=0
WL/=np.maximum(WL.sum(1,keepdims=True),1e-9); X=np.zeros_like(B)
for b,(M,a,c) in T_.items(): w=WL[:,IX[b]]; m=w>0; X[m]+=w[m][:,None]*((B[m]-a)@M.T+c)
JN={}
for b in J: bl=b if b.endswith('.L') or '.' not in b else b[:-2]+'.L'; M,a,c=T_[bl]; JN[b]=(M@(J[bl]-a)+c)*([-1,1,1] if b.endswith('.R') else 1)
for b in JN:
    if '.' not in b: JN[b][0]=0
mi,_=mirror(B); X[~left]=(X[mi]*[-1,1,1])[~left]; X[np.abs(B[:,0])<1e-4,0]=0
Y0=-X[:,1].min(); Z0=.045; OFF=np.array([0,Y0,Z0]); X+=OFF; JN={k:v+OFF for k,v in JN.items()}
np.savez('b1.npz',B=X,W=W,J=np.array([JN[b] for b in KEEP]),mi=mi,off=OFF,sc=SC); np.save('par.npy',PAR)
if __name__=='__main__': print('off',OFF,'top',X[:,1].max())
