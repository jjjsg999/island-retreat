# bake.py [size]: a new flat layout for her figure, and her own colours and fine relief drawn on it
import os,sys,time; os.environ['WHO']='woman'; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from rig import *; import xatlas,bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
t0=time.time(); log=lambda *a: print('%.0f'%(time.time()-t0),*a,flush=True); Z=int(sys.argv[1]) if len(sys.argv)>1 else 3072
b=np.load('b1.npz'); OFF,SC=b['off'],float(b['sc']); L=lambda y: y*SC+OFF[1]; d=np.load('p1.npz'); P,t,N=d['P'],d['T'],d['N']
o=np.load('m1.npz'); OP,OT=o['P']*SC+OFF,o['T']; m0=np.load('m0.npz'); UV0=m0['UV']; n0=len(UV0); ON=normals(OP,OT); I0=cv2.imread('im0.png')[...,::-1].astype(np.float32)/255; I1=cv2.imread('im1.png')[...,::-1].astype(np.float32)/127.5-1
# the layout: the face gets the most room, legs and hidden cloth a little less
f_=P[t].mean(1); big=1+1.3*S(L(.20),L(.225),f_[:,1])*S(L(.445),L(.43),f_[:,1])*S(.02,.045,f_[:,2])*S(.115,.095,np.abs(f_[:,0]-.024)); fp=big>1.5
at=xatlas.Atlas(); parts=[]
for k,s in ((fp,2.3),(~fp,1.)): uu,tt=np.unique(t[k],return_inverse=True); parts.append((uu,tt.reshape(-1,3))); at.add_mesh((P[uu]*1000*s).astype(np.float32),parts[-1][1].astype(np.uint32),N[uu].astype(np.float32))
co=xatlas.ChartOptions(); co.max_iterations=3; co.max_cost=9.; co.normal_deviation_weight=1.; co.normal_seam_weight=1.; po=xatlas.PackOptions(); po.resolution=Z; po.padding=4; po.bilinear=True; at.generate(co,po); log('atlas',at.width,at.height,'pieces',at.chart_count,'filled',round(at.utilization,2))
V=[];U=[];T_=[];n=0
for k,(uu,tt) in enumerate(parts): vm,ix,uv=at[k]; V.append(uu[vm]); U.append(uv); T_.append(ix.astype(int)+n); n+=len(vm)
V,U,T_=np.concatenate(V),np.concatenate(U).astype(float),np.concatenate(T_); log('points with the layout',len(V))
im,hit=raster(Z,U,T_,[P[V],N[V]]); ys,xs=np.where(hit); q=im[ys,xs,:3]; log('drawn',len(q))
bv=BVHTree.FromPolygons([Vector(v) for v in OP],OT.tolist()); f=np.empty(len(q),int); h=np.empty((len(q),3)); fn=bv.find_nearest
for i,p in enumerate(q.tolist()): r=fn(p); h[i]=r[0]; f[i]=r[2]
log('nearest'); a,b_,c=(OP[OT[f,i]] for i in range(3)); v0,v1,v2=b_-a,c-a,h-a; d00,d01,d11,d20,d21=(v0*v0).sum(1),(v0*v1).sum(1),(v1*v1).sum(1),(v2*v0).sum(1),(v2*v1).sum(1); den=np.maximum(d00*d11-d01*d01,1e-18); v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den; e=np.clip(np.stack([1-v-w,v,w],1),0,1); e/=e.sum(1,keepdims=True)
real=f<n0; fu=np.where(real,f,0); uv=(UV0[fu]*e[...,None]).sum(1); H=I0.shape[0]
def pick(im,x,y): k=len(x); m=-(-k//4096); X=np.resize(x,(m,4096)).astype(np.float32); Y=np.resize(y,(m,4096)).astype(np.float32); r=cv2.remap(im,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return r.reshape((-1,)+r.shape[2:])[:k]
col=pick(I0,uv[:,0]*H-.5,uv[:,1]*H-.5); col[~real]=[.80,.79,.78]; nm=pick(I1,uv[:,0]*H-.5,uv[:,1]*H-.5); nm[~real]=[0,0,1]
# her fine relief: first as directions in the room, then as seen from the new layout
A_=UV0[fu]; du1,du2=A_[:,1]-A_[:,0],A_[:,2]-A_[:,0]; det=du1[:,0]*du2[:,1]-du2[:,0]*du1[:,1]; det=np.where(np.abs(det)<1e-14,1e-14,det); Tn=(v0*du2[:,[1]]-v1*du1[:,[1]])/det[:,None]; Bn=-(v1*du1[:,[0]]-v0*du2[:,[0]])/det[:,None]   # green points up in the picture
n_=(ON[OT[f]]*e[...,None]).sum(1); un=lambda x: x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12); n_=un(n_); Tn=un(Tn-n_*(Tn*n_).sum(1,keepdims=True)); Bn=un(Bn-n_*(Bn*n_).sum(1,keepdims=True)); nm[:,:2]*=np.minimum(1,.80/np.maximum(np.linalg.norm(nm[:,:2],axis=1),1e-6))[:,None]; nm[:,2]=np.sqrt(np.maximum(1-(nm[:,:2]**2).sum(1),.05)); wn=un(Tn*nm[:,[0]]+Bn*nm[:,[1]]+n_*nm[:,[2]])
wt=np.zeros((len(T_),3)); p=P[V][T_]; uu=U[T_]; e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0]; g1,g2=uu[:,1]-uu[:,0],uu[:,2]-uu[:,0]; de=g1[:,0]*g2[:,1]-g2[:,0]*g1[:,1]; de=np.where(np.abs(de)<1e-14,1e-14,de); tu=(e1*g2[:,[1]]-e2*g1[:,[1]])/de[:,None]; tv=-(e2*g1[:,[0]]-e1*g2[:,[0]])/de[:,None]
tu/=np.maximum(np.linalg.norm(tu,axis=1,keepdims=True),1e-12); tv/=np.maximum(np.linalg.norm(tv,axis=1,keepdims=True),1e-12); vt=np.zeros((len(V),3)); vb=np.zeros((len(V),3))
for i in range(3): np.add.at(vt,T_[:,i],tu); np.add.at(vb,T_[:,i],tv)
im2,_=raster(Z,U,T_,[vt,vb]); nn=un(im[ys,xs,3:6]); tt=im2[ys,xs,:3]; bb=im2[ys,xs,3:]; tt=un(tt-nn*(tt*nn).sum(1,keepdims=True)); bb=un(bb-nn*(bb*nn).sum(1,keepdims=True)); z=np.stack([(wn*tt).sum(1),(wn*bb).sum(1),(wn*nn).sum(1)],1); z[:,2]=np.maximum(z[:,2],.25); z=un(z); log('relief')
np.savez('u.npz',V=V,U=U,T=T_,hit=hit,col=col.astype(np.float32),nm=z.astype(np.float32),pos=q.astype(np.float32),Z=Z); C=np.ones((Z,Z,3),np.float32); C[hit]=col
