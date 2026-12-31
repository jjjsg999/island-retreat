# clothes.py: her own camisole and shorts, made again as loose sheets in the shape they have on a body that sits or stands. Colours come from her own cloth, place by place.
from body import *; import sport; from sport import poly; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter1d as gf,gaussian_filter as g2; import xatlas,pickle
b=np.load(SIT+'b1.npz'); B=b['B']; W=b['W']; armw=W[:,[i for i,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1); qa=np.array(Q); u=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
HEM=1.052; TOP=1.272
def sec(y): return np.interp(y,[J[q][1] for q in('spine04','spine02','spine01','neck01')],[J[q][2] for q in('spine04','spine02','spine01','neck01')])+.012
def camisole():
    t=T[armw[T].max(1)<.45]; bv=BVHTree.FromPolygons([Vector(v) for v in B],t.tolist()); dy=.006; ys=np.arange(HEM-.012,TOP+.03,dy); nc=104; th=np.arange(nc)*2*np.pi/nc-np.pi; R=np.full((len(ys),nc),np.nan)
    for i,y in enumerate(ys):
        for j,a in enumerate(th):
            h=bv.ray_cast(Vector((0,y,sec(y))),Vector((np.sin(a),0,np.cos(a))),.4); R[i,j]=h[3] if h[0] is not None else np.nan
    for i in range(len(ys)):
        bad=np.isnan(R[i]); R[i,bad]=np.interp(np.where(bad)[0],np.where(~bad)[0],R[i,~bad],period=nc)
    from scipy.spatial import ConvexHull; H=R.copy()
    for i in range(len(ys)):
        p=np.c_[R[i]*np.sin(th),R[i]*np.cos(th)]; q=p[ConvexHull(p).vertices]; e=np.roll(q,-1,0)-q
        for j,a in enumerate(th):
            d=np.array([np.sin(a),np.cos(a)]); den=d[0]*e[:,1]-d[1]*e[:,0]; den=np.where(abs(den)<1e-9,1e-9,den); s=(q[:,0]*e[:,1]-q[:,1]*e[:,0])/den; k=(q[:,0]*d[1]-q[:,1]*d[0])/den; ok=(s>0)&(k>=-1e-6)&(k<=1+1e-6); H[i,j]=s[ok].max() if ok.any() else R[i,j]
    up=S(1.205,1.245,ys)[:,None]; V=R+(H-R)*(.86*(1-up)+.35*up); fr=np.cos(th)
    for i in range(len(ys)-2,-1,-1): V[i]=np.maximum(V[i],V[i+1]-dy*np.where(fr>0,.30,.22))   # from the fullest place the cloth hangs, a little inwards
    Rs=g2(np.tile(R,(1,3)),(3.7,3.2),mode='nearest')[:,nc:2*nc]; V=g2(np.tile(np.maximum(V,Rs+.004),(1,3)),(3.4,2.9),mode='nearest')[:,nc:2*nc]; V=V+gf(gf(np.maximum(R+.0025-V,0),4.7,0,mode='nearest'),4.3,1,mode='wrap')*2.2; down=S(1.20,HEM,ys)[:,None]; rng=np.random.default_rng(5); fold=sum(rng.uniform(.5,1)*np.cos(k*th[None]+rng.uniform(0,6.28)+(.5-down)*rng.uniform(-1.2,1.2)) for k in (5,7,8,11)); V=V+.0035+down*(.0050+.0016*fold); V=np.maximum(gf(V,1.,0),R-.001)
    X=np.stack([V*np.sin(th),np.repeat(ys[:,None],nc,1),np.array([sec(y) for y in ys])[:,None]+V*np.cos(th)],-1); return X,th,ys,V-R
F_=[(-.3,HEM),(.3,HEM),(.3,1.205),(.185,1.205),(.150,1.212),(.120,1.232),(.098,1.255),(.088,1.274),(.080,1.276),(.070,1.268),(.045,1.240),(.020,1.208),(.0,1.190),(-.05,1.19)]
K_=[(-.3,HEM),(.3,HEM),(.3,1.185),(.185,1.185),(.140,1.192),(.110,1.212),(.092,1.240),(.086,1.276),(.075,1.276),(.066,1.232),(.050,1.196),(.025,1.176),(0,1.170),(-.05,1.170)]
from lib import cut
def top_():
    X,th,ys,gap=camisole(); nr,nc=X.shape[:2]; j=np.arange(nc+1)%nc; P=X[:,j].reshape(-1,3); i=np.arange(nr-1)[:,None]*(nc+1)+np.arange(nc); q=np.stack([i,i+1,i+nc+2,i+nc+1],-1).reshape(-1,4); t=tri(q); N=normals(X.reshape(-1,3),tri(np.stack([(np.arange(nr-1)[:,None]*nc+np.arange(nc)),(np.arange(nr-1)[:,None]*nc+(np.arange(nc)+1)%nc),(np.arange(1,nr)[:,None]*nc+(np.arange(nc)+1)%nc),(np.arange(1,nr)[:,None]*nc+np.arange(nc))],-1).reshape(-1,4))).reshape(nr,nc,3)[:,j].reshape(-1,3)
    out=np.stack([np.sin(th),0*th,np.cos(th)],1)[j]; s=np.sign((N.reshape(nr,nc+1,3)*out).sum(-1).mean()); N*=s; t=t if s>0 else t[:,::-1]; ax,y=np.abs(P[:,0]),P[:,1]; f1,f2=poly(ax,y,cut(F_)),poly(ax,y,cut(K_)); z=P[:,2]-np.array([sec(v) for v in y]); w=S(-.035,.035,z); f=f1*w+f2*(1-w); wave=.0022*np.sin(3*np.arctan2(P[:,0],z)+1.); f=np.minimum(f,y-HEM-wave)
    return t,dict(P=P,N=N,f=f[:,None])
def straps():
    "a thin strap over each shoulder, from the top corner in front to the one behind"
    bv=BVHTree.FromPolygons([Vector(v) for v in B],T[armw[T].max(1)<.5].tolist()); out=[]
    for g in (1,-1):
        c=np.array([0,1.262,J['clavicle.L'][2]-.010]); a=np.radians(np.linspace(-8,188,46)); s=np.linspace(0,1,46); xs=np.interp(s,[0,.5,1],[.0785,.088,.080]); pts=[];ns=[]
        for a_,x in zip(a,xs):
            d=Vector((0,np.sin(a_),np.cos(a_))); h=bv.ray_cast(Vector((x*g,c[1],c[2]))+d*.35,-d,.40); pts.append(np.array(h[0]) if h[0] is not None else np.full(3,np.nan)); ns.append(np.array(h[1]) if h[0] is not None else np.full(3,np.nan))
        p=np.array(pts); n=np.array(ns); ok=~np.isnan(p[:,0]); i=np.arange(len(p)); p=np.stack([np.interp(i,i[ok],p[ok,k]) for k in range(3)],1); n=u(np.stack([np.interp(i,i[ok],n[ok,k]) for k in range(3)],1)); p=gf(p,1.5,0,mode='nearest'); n=u(gf(n,2.,0,mode='nearest')); tg=u(np.gradient(p,axis=0)); sd=u(np.cross(tg,n)); prof=[(-.0044,.0004),(-.0038,.0030),(0,.0036),(.0038,.0030),(.0044,.0004)]; m=len(prof); X=np.stack([p+sd*x_+n*h_ for x_,h_ in prof],1); Nn=np.stack([u(n+sd*np.sign(x_)*(.9 if abs(x_)>.004 else .35 if x_ else 0)) for x_,h_ in prof],1); k=np.arange(len(p)-1)[:,None]*m+np.arange(m-1); t=tri(np.stack([k,k+1,k+m+1,k+m],-1).reshape(-1,4)); X=X.reshape(-1,3); Nn=Nn.reshape(-1,3); fn=np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]); t=t if (fn*Nn[t].mean(1)).sum(1).mean()>0 else t[:,::-1]; out.append((t,dict(P=X,N=Nn)))
    return out
WT,LEG,CROTCH=.940,.672,.766
def shorts():
    "loose shorts with an elastic waist: a sheet that lies a little outside the body, and rests on the thigh: on top, where one looks into the leg of the shorts when she sits, it lies close, and behind it hangs a little looser"
    ff=np.where((B[qa][:,:,1].min(1)>LEG-.09)&(B[qa][:,:,1].max(1)<WT+.09)&(armw[qa].max(1)<.05))[0]; q=qa[ff]; hv,q=np.unique(q,return_inverse=True); q=q.reshape(-1,4); q,c,_=subdivide(q,dict(P=B[hv],W=W[hv]),{},lin=('W',)); P0,Wq=c['P'],c['W']; n=len(P0); e=np.stack([q,np.roll(q,-1,1)],-1).reshape(-1,2); G=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); G.data[:]=1; G=sparse.diags(1/np.asarray(G.sum(1)).ravel())@G; N=normals(P0,tri(q)); X=P0.copy()
    for _ in range(15): X+=(G@X-X)*.5
    y=P0[:,1]; d=((X-P0)*N).sum(1); inner=S(.055,.010,np.abs(P0[:,0]))*S(CROTCH+.03,CROTCH-.01,y); off=np.interp(y,[LEG,CROTCH,.83,.90,.925,WT],[.0062,.0078,.0092,.0088,.0040,.0022]); off=off*(1-.76*inner); X=P0+N*np.maximum(d*(1-.5*inner)+off*.8,off)[:,None]
    for s in (1,-1):
        k=(P0[:,0]*s>-.002); jx=lambda i:np.interp(y,[J['lowerleg01.L'][1],J['upperleg01.L'][1]],[J['lowerleg01.L'][i],J['upperleg01.L'][i]]); v=np.c_[X[:,0]-jx(0)*s,X[:,2]-jx(2)]; a=np.degrees(np.arctan2(v[:,0]*s,v[:,1])); r=np.linalg.norm(v,axis=1); w=k&(y<CROTCH+.05); out=np.clip(np.where(a<0,np.where(a<-120,S(-130,-160,a),S(-50,-20,a)),1.),0,1); ab=np.arange(-180,181,12); tr=[]
        for i in ab: kk=w&(np.abs((a-i+180)%360-180)<10)&(np.abs(y-(CROTCH+.02))<.012); tr.append(r[kk].mean() if kk.any() else np.nan)
        tr=np.array(tr); ok=~np.isnan(tr); tr=np.interp(ab,ab[ok],tr[ok]); want=np.interp(a,ab,tr)-(CROTCH+.02-y)*.12; m=w&(y<CROTCH+.02)&(r<want); f=np.where(m,(want/np.maximum(r,1e-6)-1)*out*(.10+.50*S(60,120,np.abs(a))),0); X[:,0]+=v[:,0]*f; X[:,2]+=v[:,1]*f
    ys=np.arange(LEG-.06,.93,.006); zf=np.array([(lambda v: v[:,2].max() if len(v) else np.nan)(X[(np.abs(X[:,1]-y_)<.006)&(np.abs(np.abs(X[:,0])-.060)<.010)]) for y_ in ys]); zf=np.convolve(np.pad(np.interp(ys,ys[~np.isnan(zf)],zf[~np.isnan(zf)]),4,'edge'),np.ones(9)/9,'valid'); k=(N[:,2]>.05)&(np.abs(X[:,0])<.064)&(y>CROTCH-.012); want=np.interp(X[:,1],ys,zf)-.004; w=S(CROTCH-.012,CROTCH+.012,y)*S(.064,.040,np.abs(X[:,0])); X[k,2]+=(np.maximum(want-X[:,2],0)*w*.9)[k]
    # gathers under the waistband
    th=np.arctan2(X[:,0],X[:,2]); g=S(WT-.020,WT-.034,y)*S(LEG+.02,WT-.05,y); X+=N*(.0016*g*np.sin(26*th+2.*np.sin(3*th))+.0012*S(WT-.024,WT-.012,y)*S(WT,WT-.006,y))[:,None]
    for _ in range(2): X+=(G@X-X)*.5
    gap=np.where(np.abs(P0[:,0])<1e-6,0,np.sign(P0[:,0])); lowx=(y<CROTCH-.004)&(gap!=0); X[lowx,0]=np.where(X[lowx,0]*gap[lowx]<.0012,.0012*gap[lowx],X[lowx,0]); X[gap==0,0]=0
    t=tri(q); N=normals(X,t); f=np.minimum(WT+.008*np.cos(np.arctan2(X[:,0],X[:,2])*2+np.pi)-y,X[:,1]-(LEG+.012*S(.02,.16,np.abs(X[:,0])))); return t,dict(P=X,N=N,f=f[:,None],y=y[:,None])
def ribbon(p,n,w):
    "a flat band along a line of points; n: which way it faces"
    p=np.asarray(p,float); tg=u(np.gradient(p,axis=0)); n=u(np.asarray(n,float)-(np.asarray(n,float)*tg).sum(1,keepdims=True)*tg); sd=np.cross(tg,n); X=np.stack([p-sd*w/2,p+sd*w/2],1).reshape(-1,3); Nn=np.repeat(n,2,0); k=np.arange(len(p)-1)*2; t=np.concatenate([np.stack([k,k+1,k+3],1),np.stack([k,k+3,k+2],1)]); fn=np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]); t=t if (fn*Nn[t].mean(1)).sum()>0 else t[:,::-1]; m=len(X); return np.r_[t,t[:,::-1]+m],dict(P=np.r_[X,X-Nn*.0008],N=np.r_[Nn,-Nn])
def bows(cs):
    "a small bow at each side of the waist"
    out=[]
    for g in (1,-1):
        P,N=cs['P'],cs['N']; k=(np.abs(P[:,1]-(WT-.010))<.006)&(P[:,0]*g>0); i=np.where(k)[0][np.argmin(np.abs(np.degrees(np.arctan2(P[k][:,0]*g,P[k][:,2]))-78))]; o=P[i]+N[i]*.0025; n=u(N[i]*[1,0,1]); e=u(np.cross([0,1.,0],n)); y_=np.array([0,1.,0])
        for q in (1,-1):
            a=np.linspace(0,2*np.pi,15); r=np.stack([o+e*q*(.0105*(1-np.cos(v)))+y_*(.0040*(1-np.cos(v))-.0015)+n*(.0045*np.sin(v)+.003) for v in a]); out.append(ribbon(r,np.stack([n*np.sin(v)-e*q*np.cos(v)*.8+n*.01 for v in a]),.0085)); s_=np.linspace(0,1,8); out.append(ribbon(np.stack([o+e*q*(.003+.012*v+.004*v*v)-y_*(.030*v)+n*(.003+.003*np.sin(v*3)) for v in s_]),np.repeat(n[None],8,0),.0065))
        a=np.linspace(0,2*np.pi,9); out.append(ribbon(np.stack([o+y_*(.0045*np.cos(v))+n*(.0035+.0045*np.sin(v)) for v in a]),np.stack([y_*np.cos(v)+n*np.sin(v) for v in a]),.0065))
    return out
if __name__=='__main__':
    t1,c1=top_(); t1c,c1c=clip(t1,c1,c1['f'][:,0]); t2,c2=shorts(); t2c,c2c=clip(t2,c2,c2['f'][:,0]); st=straps(); bw=bows(c2c); print('camisole',len(c1c['P']),len(t1c),'shorts',len(c2c['P']),len(t2c)); pickle.dump(dict(cami=(t1c,c1c),shorts=(t2c,c2c),straps=st,bows=bw),open(SIT+'clothes.pkl','wb'))
