# prep.py: her own upper body and head: fewer points, a new flat layout, and her pictures drawn again on it
import os,sys,time; os.environ['WHO']='woman'; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')]
from rig import *; import bpy,xatlas; from mathutils.bvhtree import BVHTree; from mathutils import Vector
t0=time.time(); log=lambda *a: print('%.0f'%(time.time()-t0),*a,flush=True); O=mh.WORK+'/guest/'; Z=int(sys.argv[1]) if len(sys.argv)>1 else 2048
s=np.load(O+'s2.npz'); SV,SF=s['V'],s['F']; SN=normals(SV,SF); UV=np.load(mh.WORK+'/guest/m.npz')['UV']; I0=cv2.imread(mh.WORK+'/guest/Image_0.png')[...,::-1].astype(np.float32)/255; I1=cv2.imread(mh.WORK+'/guest/Image_1.png')[...,::-1].astype(np.float32)/255; H_=I0.shape[0]
bv=BVHTree.FromPolygons([Vector(v) for v in SV],SF.tolist())
def on(P):
    "for each place: the nearest triangle of her surface and the place in it"
    f=np.empty(len(P),int); q=np.empty((len(P),3))
    for i,p in enumerate(P): h=bv.find_nearest(p.tolist() if hasattr(p,'tolist') else p); q[i]=h[0]; f[i]=h[2]
    a,b,c=(SV[SF[f,i]] for i in range(3)); v0,v1,v2=b-a,c-a,q-a; d00,d01,d11=(v0*v0).sum(1),(v0*v1).sum(1),(v1*v1).sum(1); d20,d21=(v2*v0).sum(1),(v2*v1).sum(1); den=np.maximum(d00*d11-d01*d01,1e-18); v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den; return f,np.clip(np.stack([1-v-w,v,w],1),0,1),q
def pick(im,x,y):
    n=len(x); m=-(-n//4096); X=np.resize(x,(m,4096)).astype(np.float32); Y=np.resize(y,(m,4096)).astype(np.float32); r=cv2.remap(im,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return r.reshape((-1,)+r.shape[2:])[:n]
def look(im,f,b): u=(UV[f]*b[...,None]).sum(1); return pick(im,u[:,0]*H_-.5,(1-u[:,1])*H_-.5)
CUTY=.935   # her own body ends here, under the tights
def arm_along(P,J): w=J['wrist.L']; e=J['lowerarm01.L']; u=(w-e)/np.linalg.norm(w-e); q=P*[1,1,1]; q=np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1); return np.where(q[...,0]>.24,(q-w)@u,-1.)   # metres past the wrist, less than 0 before it
WCUT=-.055
if __name__=='__main__':
    d=np.load(O+'f3.npz'); J=dict(zip(KEEP,d['J'])); y=SV[:,1]
    keepf=(y[SF].max(1)>CUTY-.02)&(arm_along(SV,J)[SF].min(1)<WCUT+.02)&~((np.abs(SV[SF][:,:,0]).min(1)>.24)&(y[SF].max(1)<.80)); u,t=np.unique(SF[keepf],return_inverse=True); t=t.reshape(-1,3); P=SV[u]; log('her upper body',len(P))
    me=bpy.data.meshes.new('u'); me.from_pydata(P.tolist(),[],t.tolist()); ob=bpy.data.objects.new('u',me); bpy.context.scene.collection.objects.link(ob); g=ob.vertex_groups.new(name='k')
    face=S(.03,.055,P[:,2]-.0)*S(1.42,1.45,P[:,1])*S(.085,.07,np.abs(P[:,0])); eye=np.exp(-(((np.abs(P[:,0])-.033)/.026)**4+((P[:,1]-1.537)/.022)**4))*(P[:,2]>.03); wt=np.clip(.15+.55*face+.8*eye,0,1)
    for v in np.unique(np.round(wt,2)): g.add(np.where(np.round(wt,2)==v)[0].tolist(),float(v),'REPLACE')
    m=ob.modifiers.new('d','DECIMATE'); m.ratio=43000/len(P); m.vertex_group='k'; m.invert_vertex_group=True; m.vertex_group_factor=1.; m.use_collapse_triangulate=True; dg=bpy.context.evaluated_depsgraph_get(); ev=ob.evaluated_get(dg).to_mesh(); n=len(ev.vertices); P=np.empty(n*3); ev.vertices.foreach_get('co',P); P=P.reshape(-1,3).astype(float); t=np.array([p.vertices[:] for p in ev.polygons]); log('fewer points',len(P),len(t))
    t,c=clip(t,dict(P=P),P[:,1]-CUTY); t,c=clip(t,c,WCUT-arm_along(c['P'],J)); t,c=tidy(t,c); P=c['P']; f,b,q=on(P); N=(SN[SF[f]]*b[...,None]).sum(1); N/=np.linalg.norm(N,axis=1,keepdims=True); log('cut',len(P),len(t))
    # the flat layout; the head gets more room than the body
    big=1+.9*S(1.36,1.43,P[:,1])+1.1*(np.exp(-(((np.abs(P[:,0]))/.075)**4+((P[:,1]-1.52)/.075)**4))*S(.0,.03,P[:,2])); hd_=P[t][:,:,1].min(1)>1.415; at=xatlas.Atlas(); parts=[]
    for k in (hd_,~hd_): uu,tt=np.unique(t[k],return_inverse=True); parts.append((uu,tt.reshape(-1,3))); at.add_mesh((P[uu]*1000*(2.0 if k is hd_ else 1.)).astype(np.float32),parts[-1][1].astype(np.uint32),N[uu].astype(np.float32))
    co=xatlas.ChartOptions(); co.max_iterations=4; co.max_cost=8.; co.normal_deviation_weight=1.2; co.normal_seam_weight=1.; po=xatlas.PackOptions(); po.resolution=Z; po.padding=max(2,Z//512); po.bilinear=True; po.bruteForce=False; at.generate(co,po); print('atlas',at.width,at.height,'pieces',at.chart_count,'filled',at.utilization)
    PP=[];NN=[];UU=[];TT=[];n=0
    for k,(uu,tt) in enumerate(parts): vm,ix,uv=at[k]; PP.append(P[uu][vm]); NN.append(N[uu][vm]); UU.append(uv); TT.append(ix.astype(int)+n); n+=len(vm)
    P,N,U,t=np.concatenate(PP),np.concatenate(NN),np.concatenate(UU).astype(float),np.concatenate(TT); log('points with the layout',len(P))
    im,hit=raster(Z,U,t,[P,N]); ys,xs=np.where(hit); f,b,q=on(im[ys,xs,:3]); C=look(I0,f,b); R=look(I1,f,b); log('pictures read'); np.savez(O+'u.npz',P=P,N=N,U=U,T=t,hit=hit,col=C.astype(np.float32),rou=R[:,1].astype(np.float32),pos=im[ys,xs,:3].astype(np.float32),nor=im[ys,xs,3:6].astype(np.float32),Z=Z)
