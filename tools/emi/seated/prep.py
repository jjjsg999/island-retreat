# prep.py: her figure with fewer points, cut at the waist, and its joints: which point follows which joint
import os,sys,time; os.environ['WHO']='woman'; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from rig import *; import bpy; from scipy.spatial import cKDTree; from scipy.sparse.linalg import spsolve
t0=time.time(); log=lambda *a: print('%.0f'%(time.time()-t0),*a,flush=True)
b=np.load('b1.npz'); OFF,SC=b['off'],float(b['sc']); J=dict(zip(KEEP,b['J'])); IX={n:i for i,n in enumerate(KEEP)}
m=np.load('m1.npz'); P,T,side,C=m['P']*SC+OFF,m['T'],m['side'],m['C']; L=lambda y: y*SC+OFF[1]     # L: a height on her own measure
YC=L(-.222); skin=C[:,0]-C[:,2]>.10
drop=(side!=0)&(skin|(P[T][:,:,1].max(1)<L(-.3065))); T=T[~drop]; C=C[~drop]; side=side[~drop]
from scipy.sparse.csgraph import connected_components as cc
def main_piece(T,extra):
    _,l=cc(sparse.coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(T.max()+1,)*2),directed=False); k=np.bincount(l[T[:,0]]); keep=l[T[:,0]]==k.argmax(); print('loose pieces dropped',(~keep).sum(),np.sort(k)[::-1][:6]); return T[keep],[e[keep] for e in extra]
T,(C,side)=main_piece(T,[C,side]); u,t=np.unique(T,return_inverse=True); t=t.reshape(-1,3); P=P[u]; log('points',len(P),'triangles',len(t))
def fewer(P,t,ratio,wt):
    me=bpy.data.meshes.new('u'); me.from_pydata(P.tolist(),[],t.tolist()); ob=bpy.data.objects.new('u',me); bpy.context.scene.collection.objects.link(ob); g=ob.vertex_groups.new(name='k'); r=np.round(wt,2)
    for v in np.unique(r): g.add(np.where(r==v)[0].tolist(),float(v),'REPLACE')
    m=ob.modifiers.new('d','DECIMATE'); m.ratio=ratio; m.vertex_group='k'; m.invert_vertex_group=True; m.vertex_group_factor=1.; m.use_collapse_triangulate=True; ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n=len(ev.vertices); X=np.empty(n*3); ev.vertices.foreach_get('co',X); return X.reshape(-1,3).astype(float),np.array([p.vertices[:] for p in ev.polygons])
face=S(.03,.06,P[:,2])*S(L(.20),L(.23),P[:,1])*S(L(.44),L(.42),P[:,1])*S(.12,.10,np.abs(P[:,0]-.025)); legs=S(YC-.06,YC-.10,P[:,1]); P2,t2=fewer(P,t,float(os.environ.get('RATIO',.74)),np.clip(.30+.7*face-.13*legs,0,1)); log('fewer',len(P2),len(t2))
t2,c=clip(t2,dict(P=P2),np.where(np.abs(P2[:,0])<10,1,1)); P2=c['P']
# the colour of each point, for finding hair, skin and cloth
mid=P[t].mean(1); d,i=cKDTree(mid).query(P2,k=4); w=1/(d+1e-4); col=(C[i]*w[...,None]).sum(1)/w.sum(1)[:,None]; lum=col.mean(1); warm=col[:,0]-col[:,2]
hair=(lum<.36)&(P2[:,1]>L(-.03))&(warm<.12); cloth=(warm<.09)&(lum>.45)&(P2[:,1]<L(.27)); sk=~hair&~cloth
tri_side=side[cKDTree(mid).query(P2[t2].mean(1))[1]]

# ---- joints. Our own body lies inside her clothes: each point takes the joints of the nearest place on it that faces the same way ----
from mathutils.bvhtree import BVHTree; from mathutils import Vector
N2=normals(P2,t2); _,CB,_=subdivide(np.array(Q),dict(P=b['B'],W=b['W']),{},lin=('W',)); q2=subdivide(np.array(Q),dict(P=b['B']),{})[0]; mt=tri(q2); bv=BVHTree.FromPolygons([Vector(v) for v in CB['P']],mt.tolist())
arm_=CB['W'][:,[i for i,k in enumerate(KEEP) if k.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1)
def under(P,N,far=.09):
    f=np.empty(len(P),int); X=np.empty((len(P),3))
    for i in range(len(P)):
        h=bv.find_nearest(P[i])
        if h[1]@Vector(N[i])<.2:
            g=[x for x in bv.find_nearest_range(P[i],far) if x[1]@Vector(N[i])>.35]; h=min(g,key=lambda x:x[3]) if g else h
        f[i]=h[2]; X[i]=h[0]
    a,b_,c=(CB['P'][mt[f,k]] for k in range(3)); v0,v1,v2=b_-a,c-a,X-a; d00,d01,d11,d20,d21=(v0*v0).sum(1),(v0*v1).sum(1),(v1*v1).sum(1),(v2*v0).sum(1),(v2*v1).sum(1); den=np.maximum(d00*d11-d01*d01,1e-18); v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den; e=np.clip(np.stack([1-v-w,v,w],1),0,1); return mt[f],e/e.sum(1,keepdims=True)
fi,fb=under(P2,N2); W=np.einsum('nk,nkj->nj',fb,CB['W'][fi]); log('nearest places')
n=len(P2); e=np.r_[t2[:,[0,1]],t2[:,[1,2]],t2[:,[2,0]]]; G=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); G.data[:]=1; G=sparse.diags(1/np.asarray(G.sum(1)).ravel())@G
one=lambda k:(lambda a:(a.__setitem__(IX[k],1.),a)[1])(np.zeros(len(KEEP))); y=P2[:,1]; x=P2[:,0]; z=P2[:,2]; ax=np.abs(x)
grp=lambda *k: [i for i,q in enumerate(KEEP) if q.startswith(k)]
# below the armpit a point belongs to a sleeve or to the shirt, never to both
sl=np.zeros(n); q=t2[P2[t2][:,:,1].max(1)<L(-.152)]; _,lb=cc(sparse.coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),(n,n)),directed=False)
for c_ in np.unique(lb[q[:,0]]):
    v=np.where(lb==c_)[0]; print('below the armpit',len(v),P2[v].mean(0).round(2)); sl[v]=(np.abs(P2[v,0]).min()>.10)*1.
low=y<L(-.115); band=low&(sl==0)&~np.isin(np.arange(n),np.unique(q)); sl[band]=(ax[band]>.1505*SC)*1.; trunkpt=low&(sl==0)
A_=grp('upperarm','lowerarm','wrist','finger'); w=W[trunkpt]; w[:,A_]=0; bad=w.sum(1)<.05; w[bad]=one('spine04'); W[trunkpt]=w/w.sum(1,keepdims=True)
s_=low&(sl>0); w=W[s_]; keep=np.zeros(len(KEEP),bool); keep[grp('upperarm','lowerarm')]=True; w[:,~keep]=0
# along the sleeve: upper arm, elbow, forearm, by the place along the arm, so that the loose cloth turns as one tube
for g,q in ((1,'.L'),(-1,'.R')):
    k=(x*g>0)&(sl>0); el,wr,sh=J['lowerarm01'+q],J['wrist'+q],J['upperarm01'+q]; u=(wr-sh)/np.linalg.norm(wr-sh); a=(P2-el)@u; f=S(-.045,.045,a); r=S(-.10,-.16,a)[:,None]; tgt=(1-f)[:,None]*(one('upperarm01'+q)*r+one('upperarm02'+q)*(1-r))+f[:,None]*one('lowerarm01'+q); W[k]=tgt[k]
    # the sleeve above the armpit line: from the body, but the outer half follows the arm
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
# above the armpit: the seam of the armhole decides, not the body underneath, or the side of the shirt would swing out with the arm
ys=(y-OFF[1])/SC; xa=np.interp(ys,[-.13,-.10,-.05,0,.05,.10,.15,.19],[.150,.150,.152,.156,.163,.168,.166,.160])*SC; hw=np.interp(ys,[-.13,-.08,0,.08,.15],[.009,.012,.018,.034,.042])*SC; k=~hair&~low&(ys<.21)&(ax>.085)&~(sk&(ax<.10)&(ys>.12)); aw=S(-1,1,(ax-xa)/hw); wt=W.copy(); wt[:,A_]=0; wt[wt.sum(1)<.05]=one('spine01'); wt/=wt.sum(1,keepdims=True)
for g,q in ((1,'.L'),(-1,'.R')):
    kk=k&(x*g>0); top_=S(.02,.12,ys)[:,None]; r=S(-.10,-.16,(P2-J['lowerarm01'+q])@((J['wrist'+q]-J['upperarm01'+q])/np.linalg.norm(J['wrist'+q]-J['upperarm01'+q])))[:,None]; aa=one('upperarm01'+q)*(1-.22*top_)*r+one('upperarm02'+q)*(1-r)+one('shoulder01'+q)*.22*top_*r; W[kk]=(wt*(1-aw[:,None])+aa*aw[:,None])[kk]
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
# the shirt from the waist down goes with the hips and the lower back; the folded legs with the hips alone
LG=grp('upperleg','lowerleg','foot','toes'); W[:,IX['pelvis']]+=W[:,LG].sum(1); W[:,LG]=0
# fingers and such never move cloth
F_=grp('finger','wrist','eye'); W[:,F_]=0; W/=np.maximum(W.sum(1,keepdims=True),1e-9)
fix=np.zeros(n,bool)
def soft(W,it,m=1.):
    for _ in range(it): W=W+((G@W)-W)*(.5*np.asarray(m).reshape(-1,1) if np.ndim(m) else .5*m)
    return W
W=soft(W,9)
# the face, and the neck that bends between collar and jaw
jaw=y-(L(.222)+(.07*SC+OFF[2]-z)*.42-(x-.01)*.16); neck=sk&(y>L(.165))&(jaw<.012)&(z<L(0)*0+.09); hd=S(-.004,.014,jaw)*(~cloth)
t_=np.clip((y-J['neck01'][1])/(J['head'][1]-J['neck01'][1]),0,1); ch=np.stack([S(.30,.0,t_),S(.0,.30,t_)*S(.62,.33,t_),S(.33,.62,t_)*S(1.,.66,t_),S(.66,1.,t_)],1); neckW=ch[:,[0]]*one('neck01')+ch[:,[1]]*one('neck02')+ch[:,[2]]*one('neck03')+ch[:,[3]]*one('head'); neckW/=neckW.sum(1,keepdims=True)
up_=S(L(.135),L(.185),y)[:,None]; chest=sk&(y>L(.02))&(y<L(.30))&(z>-.12); W[chest]=(one('spine01')*(1-up_)+neckW*up_)[chest]
facept=sk&(jaw>-.004); W[facept]=(W*(1-hd[:,None])+one('head')*hd[:,None])[facept]
collar=cloth&(y>L(.150))&(ax<.115); W[collar]=.88*one('spine01')+.12*one('neck01')
# hair: the head carries it at the top, the shoulders and the back where it rests; between them the change is even along the strands
hy=np.zeros(n); known=~hair; hy[facept]=hd[facept]; top=hair&(y>L(.285)); tips=hair&((y<L(.02))|((y<L(.10))&(z>.0)));
free=hair&~top&~tips; rest_=np.where(hair[:,None],0,W); val=np.zeros(n); val[top]=1; val[facept]=hd[facept]; val[sk&~facept]=np.where(ch.argmax(1)>1,.6,.2)[sk&~facept]*0+ch[:,3][sk&~facept]
fr=np.where(free)[0]; Lp=sparse.eye(n).tocsr()-G; Aff=Lp[fr][:,fr]; rhs=-(Lp[fr]@np.where(free,0,val)); 
kn=cKDTree(P2[~hair&cloth]); dd,_=kn.query(P2[fr]); hold=np.clip(1-dd/.012,0,1)*.6; Aff=Aff+sparse.diags(hold+1e-4); val[fr]=spsolve(Aff.tocsc(),rhs); val=np.clip(val,0,1)
low_=np.maximum(np.einsum('nk,nkj->nj',fb,CB['W'][fi]),0); low_[:,grp('head','neck','eye','wrist','finger','lowerarm','upperarm02','upperleg','pelvis')]=0; low_[:,IX['spine01']]+=.3; low_/=low_.sum(1,keepdims=True)
for _ in range(60): low_=np.where(hair[:,None],G@low_,low_)
Wh=val[:,None]*one('head')+(1-val)[:,None]*low_; W[hair]=Wh[hair]; W=soft(W,3); W/=W.sum(1,keepdims=True); log('hair')
np.savez('p1.npz',P=P2,T=t2,N=N2,W=W,col=col,hair=hair,cloth=cloth,side=tri_side,YC=YC,val=val)
