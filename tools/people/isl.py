import bpy,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from look import load
def islands(me):
    uv=me.uv_layers[0].data; par=list(range(len(me.polygons)))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    seen={}
    for p in me.polygons:
        L=list(p.loop_indices); n=len(L); k=[(p.material_index,me.loops[l].vertex_index,round(uv[l].uv[0],4),round(uv[l].uv[1],4)) for l in L]
        for i in range(n):
            e=tuple(sorted((k[i],k[(i+1)%n])))
            if e in seen: par[f(p.index)]=f(seen[e])
            else: seen[e]=p.index
    return np.array([f(i) for i in range(len(par))])
if __name__=='__main__':
    for a in sys.argv[1:]:
        load(a); ob=[o for o in bpy.data.objects if o.type=='MESH'][0]; me=ob.data; I=islands(me); print('=====',a,[m.name for m in me.materials]); M=ob.matrix_world
        for i in np.unique(I):
            ps=[me.polygons[j] for j in np.where(I==i)[0]]; mt=me.materials[ps[0].material_index].name.split('_')[-1]
            if mt!='body': continue
            U=np.array([me.uv_layers[0].data[l].uv for p in ps for l in p.loop_indices]); V=np.array([M@me.vertices[v].co for v in {v for p in ps for v in p.vertices}]); w={}
            for v in {v for p in ps for v in p.vertices}:
                for g in me.vertices[v].groups: w[g.group]=w.get(g.group,0)+g.weight
            b=[ob.vertex_groups[g].name[6:] for g in sorted(w,key=lambda g:-w[g])[:3]]; print(i,len(ps),'uv',U.min(0).round(2),U.max(0).round(2),'xyz',V.min(0).round(2),V.max(0).round(2),b)
