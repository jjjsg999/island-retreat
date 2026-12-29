# dump.py figure.blend: opens the figure (its own scripts stay off) and writes its shape and pictures to $WORK/guest. Run it with python -I.
import bpy,sys,os,numpy as np
OUT=os.path.join(os.environ['WORK'],'guest/'); os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=sys.argv[1],load_ui=False,use_scripts=False)
o=next(o for o in bpy.data.objects if o.type=='MESH'); m=o.data; M=np.array(o.matrix_world); n=len(m.vertices); v=np.empty(n*3); m.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
f=np.empty(len(m.loops),int); m.loops.foreach_get('vertex_index',f); ls=np.empty(len(m.polygons),int); m.polygons.foreach_get('loop_total',ls); assert (ls==3).all(); uv=np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv',uv)
nn=np.empty(len(m.loops)*3); m.corner_normals.foreach_get('vector',nn)
np.savez(OUT+'m.npz',V=np.c_[v[:,0],v[:,2],-v[:,1]],F=f.reshape(-1,3),UV=uv.reshape(-1,3,2),N=nn.reshape(-1,3,3)[...,[0,2,1]]*[1,1,-1])
for nd in m.materials[0].node_tree.nodes:
    if nd.type=='TEX_IMAGE': print(nd.name,nd.image.name,[ (l.to_node.name,l.to_socket.name) for l in nd.outputs[0].links])
    if nd.type=='BSDF_PRINCIPLED': print({i.name:(i.default_value if not hasattr(i.default_value,'__len__') else list(i.default_value)) for i in nd.inputs if i.name in('Base Color','Roughness','Metallic')})
for i in bpy.data.images: i.filepath_raw=OUT+i.name+'.png'; i.file_format='PNG'; i.save()
v=np.load(OUT+'m.npz')
q,i=np.unique(np.round(v['V']*1e5).astype(np.int64),axis=0,return_inverse=True); np.savez(OUT+'s.npz',V=q/1e5,F=i.ravel()[v['F']])
