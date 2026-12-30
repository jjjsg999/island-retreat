# dump.py: unpacks the owner's file (a.glb, in the folder where this runs) into its points, triangles and two pictures, for make.py.
import json,struct,numpy as np,cv2,sys,os
b=open('a.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.frombuffer(B,t,a['count']*k,o).reshape(a['count'],k)
print(j.get('nodes'),j['materials']); p=j['meshes'][0]['primitives'][0]; A=p['attributes']; V=acc(A['POSITION']).astype(float); N=acc(A['NORMAL']) if 'NORMAL' in A else None; U=acc(A['TEXCOORD_0']).astype(float); F=acc(p['indices']).reshape(-1,3).astype(int)
for i,im in enumerate(j['images']): v=j['bufferViews'][im['bufferView']]; d=B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]; x=cv2.imdecode(np.frombuffer(d,np.uint8),1); print(i,im.get('name'),im['mimeType'],x.shape); cv2.imwrite(f'im{i}.png',x)
print(V.min(0),V.max(0),len(V),len(F)); q,first,inv=np.unique(np.round(V*1e5).astype(int),axis=0,return_index=True,return_inverse=True); P=V[first]; T=inv.ravel()[F]; np.savez('m0.npz',P=P,T=T,UV=U[F],F=F,V=V,N=N,U=U); print(len(P))
