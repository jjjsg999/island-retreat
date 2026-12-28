import bpy,sys,os,glob,math
from mathutils import Vector
# WORK is a folder for downloads and drafts, outside the repository or the ignored work/ inside it
WORK=os.path.abspath(os.environ.get('WORK',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../work')))+'/'
R=WORK+'rocketbox/Assets/Avatars/'
def load(path,facial=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f=glob.glob(R+path+'/Export/*%s.fbx'%('_facial' if facial else ''))[0]
    bpy.ops.import_scene.fbx(filepath=f); return f
if __name__=='__main__':
    for p in sys.argv[1:]:
        print('=====',p, load(p))
        for o in bpy.data.objects:
            print(o.name,o.type,tuple(round(v,3) for v in o.dimensions),o.parent and o.parent.name)
            if o.type=='MESH':
                print('  verts',len(o.data.vertices),'tris',sum(len(q.vertices)-2 for q in o.data.polygons),'mats',[ (m.name,[n.image.filepath for n in m.node_tree.nodes if n.type=='TEX_IMAGE']) for m in o.data.materials],'groups',len(o.vertex_groups))
                if o.data.shape_keys: k=[x.name for x in o.data.shape_keys.key_blocks]; print('  keys',len(k),k[:200])
            if o.type=='ARMATURE':
                for b in o.data.bones: h=o.matrix_world@b.head_local; print('   ',b.name,'<',b.parent and b.parent.name,tuple(round(v,3) for v in h))
