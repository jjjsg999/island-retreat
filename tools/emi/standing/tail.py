# tail.py: small tools for the lower part of the shirt
import numpy as np
LEGPOSES=('half','front','wide')   # the legs a little forward, far forward, and apart
def grid_(nr,nc): i=np.arange(nr-1)[:,None]*nc+np.arange(nc); j=np.arange(nr-1)[:,None]*nc+(np.arange(nc)+1)%nc; return np.stack([i,i+nc,j+nc,j],-1).reshape(-1,4)
def zipper(a,ua,b,ub):
    "triangles between two lines of points with different steps"
    i=j=0; out=[]
    while i<len(a)-1 or j<len(b)-1:
        if j==len(b)-1 or (i<len(a)-1 and ua[i+1]<=ub[j+1]): out.append([a[i],b[j],a[i+1]]); i+=1
        else: out.append([a[i],b[j],b[j+1]]); j+=1
    return np.array(out)
def weights(X,depth,W0,CP,CW,KEEP,S):
    "which joints carry which place of the lower shirt: at the waist the same as the cloth above, further down the hips, and near the edge partly the legs"
    from scipy.spatial import cKDTree
    NR,NC=X.shape[:2]; _,ii=cKDTree(CP).query(X.reshape(-1,3),k=12); wb=CW[ii].mean(1).reshape(NR,NC,-1); lg=[i for i,k in enumerate(KEEP) if k.startswith(('upperleg','lowerleg','foot','toes'))]; share=S(.05,.26,depth)[...,None]*.62; w=np.zeros_like(wb); w[...,lg]=wb[...,lg]*share; w[...,KEEP.index('pelvis')]=1-w.sum(-1)
    for _ in range(14): w=.4*w+.3*np.roll(w,3,1)+.3*np.roll(w,-3,1)
    for _ in range(6): w[1:-1]=.5*w[1:-1]+.25*w[:-2]+.25*w[2:]
    m=S(0,.115,depth)[...,None]; WT=W0[None]*(1-m)+w*m; return WT/WT.sum(-1,keepdims=True)
def soft(X):
    "takes the last small steps out of the cloth"
    for _ in range(2): Y=X.copy(); Y[1:]=.5*X[1:]+.25*np.roll(X,1,1)[1:]+.25*np.roll(X,-1,1)[1:]; Y[2:-1]=.5*Y[2:-1]+.25*Y[1:-2]+.25*Y[3:]; X=Y
    return X
