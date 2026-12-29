# parts.py: what the standing figure is made of, before the cloth hangs: her own upper body down to the waist, our legs and feet in her measures, and plain shorts.
import os,sys; os.environ.setdefault('WHO','woman'); sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from rig import *; from scipy.spatial import cKDTree,ConvexHull; from scipy.sparse.csgraph import connected_components as cc
import pickle
b=np.load('b1.npz'); OFF,SC=b['off'],float(b['sc']); L=lambda y: y*SC+OFF[1]; B,W=b['B'].copy(),b['W'].copy(); J=dict(zip(KEEP,b['J'])); IX={n:i for i,n in enumerate(KEEP)}; Y0=L(-.170); AXZ=-.06*SC+OFF[2]
def weldp(P): i=cKDTree(P).query_pairs(3e-6,output_type='ndarray'); return cc(sparse.coo_matrix((np.ones(len(i)),(i[:,0],i[:,1])),(len(P),)*2),directed=False)[1]   # points at the same place count as one
# ---- her upper body ends at the waist; the sleeves go on ----
def upper():
    h=np.load('h1.npz'); P,T=h['P'],h['I']; aw=h['W'][:,[i for i,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist'))]].sum(1); trunk=(P[:,1]<L(-.150))&(aw<.5)   # a point belongs to a sleeve or to the shirt, never to both
    f=np.where(trunk,P[:,1]-Y0,1.); cols={k:h[k].reshape(len(P),-1) for k in ('P','N','U','W','blink','arms','breath')}; t,c=clip(T,cols,f); return t,c
def ring(t,c):
    "the edge at the waist, as one line all the way round"
    P=c['P']; aw=c['W'][:,[i for i,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist'))]].sum(1); k=(np.abs(P[:,1]-Y0)<1e-6)&(aw<.5); w=weldp(P); E={}
    for q in t:
        for i in range(3):
            a,b_=q[i],q[(i+1)%3]
            if k[a] and k[b_]: E[(w[a],w[b_])]=(a,b_)
    nx={a:(b_,v) for (a,b_),v in E.items() if (b_,a) not in E}; best=[]
    todo=set(nx)
    while todo:
        s=next(iter(todo)); l=[]; q=s
        while q in todo: todo.discard(q); l.append(nx[q][1][0]); q=nx[q][0]
        if len(l)>len(best): best=l
        if len(l)>8: print('edge line',len(l))
    return np.array(best)
# ---- legs in her measures ----
def legs(B):
    B=B.copy(); hy,ky,ay=J['upperleg01.L'][1],J['lowerleg01.L'][1],J['foot.L'][1]; y=B[:,1]; g=np.interp(y,[ay,ay+.08,ky-.24,ky-.10,ky,ky+.06,ky+.15,ky+.25],[1,1,1.055,1.03,1.03,1.06,1.03,1.])
    leg=W[:,[i for i,k in enumerate(KEEP) if k.startswith(('upperleg','lowerleg','foot','toes'))]].sum(1)>.6
    for s,q in (('L',1),('R',-1)):
        k=leg&(B[:,0]*q>0)&(y<hy-.1); a=np.stack([np.interp(y,[ay,ky,hy],[J[n+s][i] for n in ('foot.','lowerleg01.','upperleg01.')]) for i in (0,2)],1); B[k,0]=a[k,0]+(B[k,0]-a[k,0])*g[k]; B[k,2]=a[k,1]+(B[k,2]-a[k,1])*g[k]
    return B
B=legs(B); B[:,0]=np.where(np.abs(B[:,0])<1e-6,0,B[:,0]); qa=np.array(Q)
# the outside of the body from the waist to the feet, with one more level of detail
armw=W[:,[i for i,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1)
TOP,CROTCH,LEG=.975,.812,.766   # the shorts: the waistband is hidden under the shirt; the legs end 4 to 5 cm below the crotch
def shorts():
    "plain loose shorts: a sheet that lies a little outside the body, straighter towards the edge of each leg"
    ff=np.where((B[qa][:,:,1].min(1)>LEG-.09)&(B[qa][:,:,1].max(1)<TOP+.09)&(armw[qa].max(1)<.05))[0]; q=qa[ff]; hv,q=np.unique(q,return_inverse=True); q=q.reshape(-1,4); q,c,_=subdivide(q,dict(P=B[hv],W=W[hv]),{},lin=('W',)); q,c,_=subdivide(q,c,{},lin=('W',)); P0,Wq=c['P'],c['W']; n=len(P0); e=np.stack([q,np.roll(q,-1,1)],-1).reshape(-1,2); G=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); G.data[:]=1; G=sparse.diags(1/np.asarray(G.sum(1)).ravel())@G
    N=normals(P0,tri(q)); X=P0.copy()
    for _ in range(60): X+=(G@X-X)*.5
    y=P0[:,1]; d=((X-P0)*N).sum(1); inner=S(.055,.010,np.abs(P0[:,0]))*S(CROTCH+.03,CROTCH-.01,y); off=np.interp(y,[LEG,CROTCH,.86,.93,TOP],[.0125,.0085,.0055,.005,.003]); off=off*(1-.72*inner); X=P0+N*np.maximum(d*(1-.5*inner)+off*.8,off)[:,None]
    # below the seat and in front the cloth hangs down and does not follow the leg inwards
    for s in (1,-1):
        k=(P0[:,0]*s>-.002); ax_=np.interp(y,[J['lowerleg01.L'][1],J['upperleg01.L'][1]],[J['lowerleg01.L'][0],J['upperleg01.L'][0]])*s; az=np.interp(y,[J['lowerleg01.L'][1],J['upperleg01.L'][1]],[J['lowerleg01.L'][2],J['upperleg01.L'][2]]); v=np.c_[X[:,0]-ax_,X[:,2]-az]; a=np.degrees(np.arctan2(v[:,0]*s,v[:,1])); r=np.linalg.norm(v,axis=1); w=k&(y<CROTCH+.05)&(np.abs(P0[:,0])<.4)
        out=S(-60,-20,a)+S(-120,-150,a)+(a>150); out=np.clip(np.where(a<0,np.where(a<-120,S(-130,-160,a),S(-50,-20,a)),1.),0,1); hang=np.zeros(n); yb=np.linspace(LEG-.09,CROTCH+.05,40); ab=np.arange(-180,181,12); top_={}
        for i in ab: kk=w&(np.abs((a-i+180)%360-180)<10)&(np.abs(y-(CROTCH+.02))<.012); top_[i]=r[kk].mean() if kk.any() else np.nan
        tr=np.array([top_[i] for i in ab]); ok=~np.isnan(tr); tr=np.interp(ab,ab[ok],tr[ok]); want=np.interp(a,ab,tr)-(CROTCH+.02-y)*.10; m=w&(y<CROTCH+.02)&(r<want); f=np.where(m,(want/np.maximum(r,1e-6)-1)*out*.85,0); X[:,0]+=v[:,0]*f; X[:,2]+=v[:,1]*f
    # in front, plain cloth goes straight across from one leg to the other
    ys=np.arange(LEG-.06,.95,.006); zf=np.array([(lambda v: v[:,2].max() if len(v) else np.nan)(X[(np.abs(X[:,1]-y_)<.006)&(np.abs(np.abs(X[:,0])-.060)<.010)]) for y_ in ys]); zf=np.convolve(np.pad(np.interp(ys,ys[~np.isnan(zf)],zf[~np.isnan(zf)]),4,'edge'),np.ones(9)/9,'valid'); k=(N[:,2]>.05)&(np.abs(X[:,0])<.064)&(y>CROTCH-.012); want=np.interp(X[:,1],ys,zf)-.004; w=S(CROTCH-.012,CROTCH+.012,y)*S(.064,.040,np.abs(X[:,0])); X[k,2]+=(np.maximum(want-X[:,2],0)*w*.9)[k]
    for _ in range(8): X+=(G@X-X)*.5
    gap=np.where(np.abs(P0[:,0])<1e-6,0,np.sign(P0[:,0])); lowx=(y<CROTCH-.004)&(gap!=0); X[lowx,0]=np.where(X[lowx,0]*gap[lowx]<.0012,.0012*gap[lowx],X[lowx,0]); X[gap==0,0]=0
    t=tri(q); N=normals(X,t); f=np.minimum(TOP-y,X[:,1]-(LEG+.004*S(.02,.14,np.abs(X[:,0])))); t,c=clip(t,dict(P=X,N=N,W=Wq,F=(np.c_[y])),f); return t,c
if __name__=='__main__':
    t,c=upper(); print('upper',len(c['P']),len(t)); r=ring(t,c); p=c['P'][r]; print('ring',len(r),p.min(0).round(3),p.max(0).round(3),'round',np.linalg.norm(np.roll(p,-1,0)-p,axis=1).sum().round(3)); ts,cs=shorts(); print('shorts',len(cs['P']),len(ts))
    pickle.dump(dict(up=(t,c),ring=r,shorts=(ts,cs),B=B),open('st/parts.pkl','wb'))
