# wrap.py: wraps our own body closely round hers, so that every one of her points can take its joints from ours.
import os,sys; os.environ['WHO']='woman'; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
from rig import *; from scipy.spatial import cKDTree
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
s=np.load(mh.WORK+'/guest/s1.npz'); S_,F=s['V'],s['F']; NS=normals(S_,F); d=np.load(mh.WORK+'/guest/f1.npz'); B=d['B'].copy(); W=d['W']; J={k:v for k,v in zip(KEEP,d['J'])}; mi=d['mi']; IX={n:i for i,n in enumerate(KEEP)}
S2=np.r_[S_,S_*[-1,1,1]]; N2=np.r_[NS,NS*[-1,1,1]]
hand=W[:,[i for i,k in enumerate(KEEP) if k.startswith(('wrist','finger'))]].sum(1); fing=W[:,[i for i,k in enumerate(KEEP) if k.startswith('finger')]].sum(1); toe=W[:,[i for i,k in enumerate(KEEP) if k.startswith('toes')]].sum(1); arm=W[:,[i for i,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1)
# the hem of the shorts stands out from the thigh: no point is asked to follow it. The top's edges also only softly
def okS(p): return ~((p[:,1]>.700)&(p[:,1]<.745)&(np.abs(p[:,0])<.25))
keep=okS(S2); S2,N2=S2[keep],N2[keep]
base=B.copy(); X=B.copy()
inhead=np.zeros(NB,bool); import face as fc; inhead[fc.HEAD]=True
use=(hand<.30)&~(inhead&(B[:,1]>J['head'][1]-.03))
for it,(w,ang,far,kn) in enumerate([(.002,.3,.05,.05)]*4+[(.01,.3,.04,.05)]*4+[(.05,.4,.03,.04)]*4+[(.3,.5,.02,.03)]*5+[(1.5,.6,.015,.02)]*4):
    N=normals(X,T); tr=cKDTree(np.c_[S2,N2*kn]); dd,ii=tr.query(np.c_[X,N*kn],k=1); c=S2[ii]; n=N2[ii]; ok=use&((N*n).sum(1)>ang)&(np.linalg.norm(c-X,axis=1)<far)
    tgt=X+n*((c-X)*n).sum(1)[:,None]*.9+(c-X)*.1    # mostly along the surface's own direction, so points can slide
    X=pull(X,{i:tgt[i] for i in np.where(ok&(toe<.2))[0]},w,fing+(hand>.9)<.5); X=.5*(X+X[mi]*[-1,1,1]); X[np.abs(B[:,0])<1e-4,0]=0
    if it%4==3 or it>19: e=np.linalg.norm(c-X,axis=1)[ok]; pl=np.abs(((c-X)*n).sum(1))[ok]; print(it,'on',ok.sum(),'of',use.sum(),'mean mm %.2f p95 %.2f'%(pl.mean()*1000,np.percentile(pl,95)*1000))
np.savez(mh.WORK+'/guest/f2.npz',B=X,W=W,J=d['J'],mi=mi)
