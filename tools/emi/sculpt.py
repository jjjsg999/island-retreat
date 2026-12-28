# sculpt.py: the body and the face as points. Sliders give the start, then the face is pulled to places of our own, smoothly.
from base import *
from scipy import sparse
from scipy.sparse.linalg import splu
Q=[[a for a,_ in q] for q in FB]; T=np.array([[q[0],q[1],q[2]] for q in Q]+[[q[0],q[2],q[3]] for q in Q if len(q)==4])
E=np.array(sorted({(min(a,b),max(a,b)) for q in Q for a,b in zip(q,q[1:]+q[:1])}))
A=sparse.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(NB,NB)).tocsr(); AV=sparse.diags(1/np.asarray(A.sum(1)).ravel())@A
def normals(P,T):
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros_like(P); [np.add.at(N,T[:,i],n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def pull(P,to,w,free):
    """moves the points in `free` so that the points in `to` (id: place) arrive, and everything between follows as a smooth sheet"""
    ids=np.where(free)[0]; ix=-np.ones(NB,int); ix[ids]=np.arange(len(ids)); n=len(ids); L=sparse.identity(NB).tocsr()-AV; K=(L.T@L)[ids][:,ids]
    c=[v for v in to if ix[v]>=0]; W=sparse.coo_matrix(([w.get(v,30.) if isinstance(w,dict) else w for v in c],(ix[c],ix[c])),(n,n)).tocsr(); b=np.zeros((n,3)); 
    for v in c: b[ix[v]]+=(w.get(v,30.) if isinstance(w,dict) else w)*(np.asarray(to[v])-P[v])
    d=splu((K+W+sparse.identity(n)*1e-7).tocsc()).solve(b); X=P.copy(); X[ids]+=d; return X

def fair(P,free):
    "redraws the points in `free` as the smoothest sheet that joins on to what is around them"
    a=np.where(free)[0]; b=np.where(~free)[0]; L=(sparse.identity(NB)-AV).tocsr(); K=(L.T@L).tocsr(); X=P.copy(); X[a]=splu((K[a][:,a]+sparse.identity(len(a))*1e-9).tocsc()).solve(-(K[a][:,b]@P[b])); return X
