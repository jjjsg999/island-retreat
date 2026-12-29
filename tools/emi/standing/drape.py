# drape.py: the lower part of her shirt hangs over the hips by its own weight. Every line of the cloth has the length that was measured on the seated figure (length.py), so the shirt is not a finger longer than it was.
# It is worked out once for legs that stand, and once for each way that the legs can move.
from parts import *; import time; from scipy.ndimage import gaussian_filter1d as gf
t0=time.time(); log=lambda *a: print('%.0f'%(time.time()-t0),*a,flush=True); NC,NR=int(os.environ.get('NC',200)),int(os.environ.get('NR',46)); HEM=float(os.environ.get('HEM',1.10))
d=pickle.load(open('st/parts.pkl','rb')); (tu,cu),rg,(ts,cs)=d['up'],d['ring'],d['shorts']; B=d['B']
def start():
    p=cu['P'][rg]; a=np.arctan2(p[:,0],p[:,2]-AXZ); 
    if np.median(np.diff(np.unwrap(a)))<0: p=p[::-1]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,0)-p,axis=1))]; pc=np.r_[p,p[:1]]; x=np.arange(NC)/NC*s[-1]; r0=np.stack([np.interp(x,s,pc[:,i]) for i in range(3)],1); th=np.arctan2(r0[:,0],r0[:,2]-AXZ)
    # where the front edge lies over the other side, the waist line doubles back on itself. Just below, the cloth is one even sheet, and the edge is only in the picture
    ta=np.unwrap(th); k=np.where((np.abs(r0[:,0]-.014)<.030)&(r0[:,2]>.05))[0]; i,j=k[0],k[-1]; r1=r0.copy(); t_=np.linspace(0,1,j-i+1); out=np.stack([np.interp(t_,[0,1],[r0[i,q],r0[j,q]]) for q in range(3)],1); r1[i:j+1]=out; r1[:,[0,2]]=gf(r1[:,[0,2]],1.2,axis=0,mode='wrap'); r1[:,2]=np.where((np.arange(NC)>=i)&(np.arange(NC)<=j),r1[:,2]+.0035*np.sin(np.pi*np.clip((np.arange(NC)-i)/(j-i),0,1)),r1[:,2]); th=np.arctan2(r1[:,0],r1[:,2]-AXZ)
    ta,_,ln=pickle.load(open('st/line.pkl','rb')); ln=gf(.5*(ln+np.interp(-ta,ta,ln,period=2*np.pi)),3,mode='wrap'); l0=ln.copy()
    for _ in range(2): ln=np.minimum(gf(ln,4,mode='wrap'),l0)   # both sides the same, and the crooked edge evened out: on the whole not longer than it was
    ln=gf(ln,3,mode='wrap')*SC; print('length in front, at the sides, behind',[round(float(np.interp(np.radians(q),ta,ln)),3) for q in (0,50,75,180)]); ln=np.interp(th,ta,ln,period=2*np.pi)
    c0=np.linalg.norm(np.roll(r1,-1,0)-r1,axis=1).sum(); f=np.linspace(0,1,NR); X=np.zeros((NR,NC,3)); X[0]=r1; rad=np.stack([np.sin(th),np.zeros(NC),np.cos(th)],1); r=np.hypot(r1[:,0],r1[:,2]-AXZ)
    for j in range(1,NR):
        k0,k1=(1+(HEM/c0-1)*S(0,1,f[j-1])*1.),(1+(HEM/c0-1)*S(0,1,f[j])); dr=r*(k1-k0); dl=ln*(f[j]-f[j-1]); X[j]=X[j-1]+rad*dr[:,None]; X[j,:,1]-=np.sqrt(np.maximum(dl**2-dr**2,1e-10))
    return X,th,ln,r0-r1
def quads(nr,nc): i=np.arange(nr-1)[:,None]*nc+np.arange(nc); j=np.arange(nr-1)[:,None]*nc+(np.arange(nc)+1)%nc; return np.stack([i,i+nc,j+nc,j],-1).reshape(-1,4)
def collider():
    "legs, hips and shorts as one closed enough shape, with the joints that move it"
    q=qa[(armw[qa].max(1)<.05)&(B[qa][:,:,1].min(1)>.60)&(B[qa][:,:,1].max(1)<1.10)]; hv,q=np.unique(q,return_inverse=True); q=q.reshape(-1,4); q,c,_=subdivide(q,dict(P=B[hv],W=W[hv]),{},lin=('W',)); return np.concatenate([c['P'],cs['P']]),np.concatenate([tri(q),ts+len(c['P'])]),np.concatenate([c['W'],cs['W']])
def body(P,t):
    "points close together on the body, each with the way it faces, to keep the cloth outside"
    n=normals(P,t); a,b_,c=(P[t[:,i]] for i in range(3)); na,nb_,nc=(n[t[:,i]] for i in range(3)); w=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3,1/3,1/3]]); Q_=np.concatenate([a*u+b_*v+c*x for u,v,x in w]); N_=np.concatenate([na*u+nb_*v+nc*x for u,v,x in w]); return Q_,N_/np.maximum(np.linalg.norm(N_,axis=1,keepdims=True),1e-9)
def round_(CP,ease=.006,y0=1.07,y1=.66,dy=.004,steep=.16):
    "the shape that loose cloth feels: it goes straight over every hollow and between the legs, and hangs down from the widest place"
    ys=np.arange(y0,y1,-dy); th=np.arange(180)/180*2*np.pi-np.pi; D=np.stack([np.sin(th),np.cos(th)],1); R=np.zeros((len(ys),180)); c=np.array([0,AXZ])
    for i,y in enumerate(ys):
        p=CP[np.abs(CP[:,1]-y)<.005][:,[0,2]]-c; h=p[ConvexHull(p).vertices]; e=np.roll(h,-1,0)-h; den=D[:,[0]]*e[:,1]-D[:,[1]]*e[:,0]; den=np.where(np.abs(den)<1e-12,1e-12,den); s_=(h[:,0]*e[:,1]-h[:,1]*e[:,0])/den; u=(h[:,0]*D[:,[1]]-h[:,1]*D[:,[0]])/den; R[i]=np.where((s_>0)&(u>=-1e-6)&(u<=1+1e-6),s_,0).max(1)
    for i in range(1,len(ys)): R[i]=np.maximum(R[i],R[i-1]-steep*dy)
    R=gf(gf(R,3,axis=1,mode='wrap'),2.5,axis=0,mode='nearest')+ease; X=np.stack([R*D[:,0],np.tile(ys[:,None],(1,180)),R*D[:,1]+AXZ],-1); n=np.cross(np.roll(X,-1,1)-np.roll(X,1,1),np.gradient(X,axis=0)); n/=np.linalg.norm(n,axis=2,keepdims=True); n*=np.sign((n*np.stack([D[:,0],D[:,0]*0,D[:,1]],-1)).sum(2,keepdims=True))
    X=np.concatenate([X,(X+np.roll(X,-1,1))/2],1); n=np.concatenate([n,(n+np.roll(n,-1,1))/2],1); return X.reshape(-1,3),n.reshape(-1,3)
def sim(X0,shape,steps,rest=None,note='',it=14,dt=1/90,damp=.62,bend=(.14,.12),far=((2,4),(3,)),mar=.0010,fric=.15):
    """cloth as a net of lengths (position based). shape(i): points and directions of the body at step i. far: how many meshes a stiff line spans, which sets how wide the folds are"""
    rest=X0 if rest is None else rest; X=X0.copy(); V=np.zeros_like(X); nr,nc=X.shape[:2]; pin=X0[0].copy(); inv=np.ones((nr,1,1)); inv[0]=0
    def pairs():
        L=[]; hh=lambda k: np.linalg.norm(np.roll(rest,-k,1)-rest,axis=2); vv=lambda k: np.linalg.norm(rest[k:]-rest[:-k],axis=2)
        for o in (0,1): L.append(('v',1,o,vv(1),1.))
        for o in (0,1): L.append(('h',1,o,hh(1),1.))
        for s_ in (1,-1):
            r=np.linalg.norm(np.roll(rest,-s_,1)[1:]-rest[:-1],axis=2)
            for o in (0,1): L.append(('d',s_,o,r,.25))
        for k in far[0]:
            flat=sum(np.roll(hh(1),-i,1) for i in range(k)); L+=[('h',k,o,flat,bend[0]) for o in range(2*k)]
        for k in far[1]:
            flat=sum(vv(1)[i:nr-k+i] for i in range(k)); L+=[('v',k,o,flat,bend[1]) for o in range(2*k)]
        return L
    L=pairs(); down=np.linalg.norm(np.diff(rest,axis=0),axis=2); g=np.array([0,-9.81,0])*dt*dt; tree=None
    for i in range(steps):
        r=shape(i)
        if r is not None: BP,BN=r; tree=cKDTree(BP)
        Y=X+V*dt+g*inv; Y[0]=pin
        for j in range(it):
            for kind,k,o,rl,st in L:
                if kind=='v':
                    ia=np.arange(nr-k); ia=ia[(ia//k)%2==(o%2)] if k==1 else ia[ia%(2*k)==o]; 
                    if not len(ia): continue
                    A,C=Y[ia],Y[ia+k]; wa,wc=inv[ia],inv[ia+k]; ro=rl[ia]
                elif kind=='h':
                    ja=np.arange(nc); ja=ja[ja%(2*k)==o]; jb=(ja+k)%nc; A,C=Y[:,ja],Y[:,jb]; wa=wc=inv; ro=rl[:,ja]
                else:
                    ia=np.arange(nr-1); ia=ia[ia%2==o]; A=Y[ia]; C=np.roll(Y,-k,1)[ia+1]; wa,wc=inv[ia],inv[ia+1]; ro=rl[ia]
                D=C-A; l=np.linalg.norm(D,axis=2); e=(l-ro)/np.maximum(l,1e-9)
                if (kind in 'hv' and k>1): e=np.minimum(e,0)      # a stiff line only keeps its ends apart
                D=D*(e*st)[...,None]/np.maximum(wa+wc,1e-9); 
                if kind=='v': Y[ia]+=D*wa; Y[ia+k]-=D*wc
                elif kind=='h': Y[:,ja]+=D*wa; Y[:,jb]-=D*wc
                else: Y[ia]+=D*wa; Z=np.roll(Y,-k,1); Z[ia+1]-=D*wc; Y=np.roll(Z,k,1)
            if j%3==2 or j>=it-2:   # the cloth does not stretch downwards: each point stays within reach of the one above
                for k_ in range(1,nr): D=Y[k_]-Y[k_-1]; l=np.linalg.norm(D,axis=1); Y[k_]-=D*(np.maximum(l-down[k_-1]*1.001,0)/np.maximum(l,1e-9))[:,None]
            if j%5==4 or j==it-1:
                q=Y[1:].reshape(-1,3); dd,ii=tree.query(q,distance_upper_bound=.06); ok=np.isfinite(dd); ii=np.where(ok,ii,0); n=BN[ii]; h=((q-BP[ii])*n).sum(1); push=ok&(h<mar)&(h>-.05); m=np.where(push,mar-h,0)[:,None]; q=q+n*m; mv=q-X[1:].reshape(-1,3); mt=mv-n*(mv*n).sum(1,keepdims=True); q=q-np.where(push[:,None],mt*fric/ (it/5),0); Y[1:]=q.reshape(nr-1,nc,3)
        V=(Y-X)/dt*damp; X=Y
        if i%40==39 or i==steps-1: log(note,i+1,'lowest',X[...,1].min().round(3),'widest',np.abs(X[...,0]).max().round(3),'speed',np.abs(V).max().round(3))
    return X
def lengths(X): return np.linalg.norm(np.diff(X,axis=0),axis=2).sum(0)
def turn(CP,CD,CW,J,PAR,G,names,t,j):
    "the body with both legs part of the way (t) to position j"
    from scipy.spatial.transform import Rotation as Ro
    RQ={};PQ={}
    for k in KEEP:
        l=k[:-1]+'L' if k.endswith('.R') else k; q=G.get(l) if l.startswith(('upperleg','lowerleg','foot','toes')) else None
        r=Ro.identity() if q is None else Ro.from_quat(q)
        if k.endswith('.R'): v=r.as_rotvec(); r=Ro.from_rotvec(v*[1,-1,-1])
        r=Ro.from_rotvec(r.as_rotvec()*t); p=PAR[k]; RQ[k]=r.as_matrix() if q is not None else (RQ[p] if p else np.eye(3)); PQ[k]=J[k] if not p else PQ[p]+RQ[p]@(J[k]-J[p])
    M=np.stack([RQ[k] for k in KEEP]); T_=np.stack([PQ[k]-RQ[k]@J[k] for k in KEEP]); A=np.einsum('nb,bij->nij',CW,M); return np.einsum('nij,nj->ni',A,CP+CD[:,j]*t)+CW@T_,A,CW@T_
def legs_():
    from tail import LEGPOSES,weights,soft
    z=np.load('st/rest.npz'); X=soft(z['X']); X0=z['X0']; th,ln=z['th'],z['ln']; NR_,NC_=X.shape[:2]; PAR=np.load('par.npy',allow_pickle=True).item(); FA=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/arms/sayo-stand.json'; G=json.load(open(FA)); h1=np.load('h1.npz'); J1=dict(zip(KEEP,h1['J']))
    DL,_=arms(B,W,J1,KEEP,PAR,FA,'leg',names=LEGPOSES); CP,CT,CW=collider(); _,ii=cKDTree(B).query(CP,k=4); CD=DL[ii].mean(1); p=cu['P'][rg]; a=np.unwrap(np.arctan2(p[:,0],p[:,2]-AXZ)); g=rg if np.median(np.diff(a))>0 else rg[::-1]; p=cu['P'][g]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[p,p[:1]],axis=0),axis=1))]; s/=s[-1]; w=cu['W'][g]; W0=np.stack([np.interp(np.arange(NC_)/NC_,s,np.r_[w[:,i],w[:1,i]]) for i in range(w.shape[1])],1); depth=np.linspace(0,1,NR_)[:,None]*ln[None]; WT=weights(X,depth,W0,CP,CW,KEEP,S)
    HP,HN=round_(CP); a=np.degrees(np.arctan2(HP[:,0],HP[:,2]-AXZ)); k=(np.abs(a)>100)&(HP[:,1]<1.0); HP,HN=HP[k],HN[k]; D=np.zeros((NR_,NC_,len(LEGPOSES),3)); out={}
    for j,n in enumerate(LEGPOSES):
        def shape(i):
            if i>70: return None
            Q_,_,_=turn(CP,CD,CW,J1,PAR,G[n],LEGPOSES,float(S(0,70,i)),j); nn=normals(Q_,CT); c=Q_[CT].mean(1); cn=np.cross(Q_[CT[:,1]]-Q_[CT[:,0]],Q_[CT[:,2]]-Q_[CT[:,0]]); cn/=np.maximum(np.linalg.norm(cn,axis=1,keepdims=True),1e-12); return np.concatenate([Q_,c,HP]),np.concatenate([nn,cn,HN])
        Y=sim(X,shape,150,rest=X0,note=n,mar=.0085,fric=.12); Y[0]=X[0]; Y=X+soft(soft(soft(Y)-X)); _,A,t=turn(X.reshape(-1,3),np.zeros((NR_*NC_,3,3)),WT.reshape(-1,len(KEEP)),J1,PAR,G[n],LEGPOSES,1.,0); d_=np.linalg.solve(A,(Y.reshape(-1,3)-t)[...,None])[...,0]-X.reshape(-1,3); D[:,:,j]=d_.reshape(NR_,NC_,3); print(n,'most mm',(np.linalg.norm(D[:,:,j],axis=2).max()*1000).round(1)); out[n]=Y
    m=S(.004,.040,np.abs(X[...,0]))[...,None,None]*S(0,.05,depth)[...,None,None]; D=np.stack([gf(gf(D[:,:,j],2.,axis=1,mode='wrap'),1.2,axis=0,mode='nearest') for j in range(D.shape[2])],2)*m; np.savez('st/legs.npz',D=D.reshape(NR_,NC_,-1),**out)
if __name__=='__main__' and 'legs' in sys.argv: legs_()
elif __name__=='__main__':
    X0,th,ln,lip=start(); CP,CT,CW=collider(); BP,BN=round_(CP); log('start',len(BP)); k=S(1.05,1.0,BP[:,1])[:,None]; c=np.c_[np.zeros(len(BP)),BP[:,1],np.full(len(BP),AXZ)]
    grow=lambda i: (BP-(BP-c)*k*.16*(1-S(0,30,i)),BN) if i<=30 else None
    X=sim(X0,grow,int(os.environ.get('FR',200)),note='standing'); print('length kept',(lengths(X)/lengths(X0)).min().round(3),(lengths(X)/lengths(X0)).max().round(3)); np.savez('st/rest.npz',lip=lip,X=X,X0=X0,th=th,ln=ln)
