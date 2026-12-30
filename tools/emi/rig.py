# rig.py: joints and skin weights on the app's skeleton, and the file writer
from lib import *
KEEP=['pelvis','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']
for q in 'LR': KEEP+=[b+'.'+q for b in ('clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist')]+[f'finger{i}-{j}.{q}' for i in range(1,6) for j in range(1,4)]+[b+'.'+q for b in ('upperleg01','upperleg02','lowerleg01','lowerleg02','foot','toes','eye')]
def goal(b,R):
    while b not in KEEP:
        if b.startswith('toe'): return 'toes.'+b[-1]
        if b in ('root','pelvis.L','pelvis.R'): return 'pelvis'
        b=R[b]['parent'] or 'pelvis'
    return b
def rigof(V):
    R=mh.rig(); G=mh.groups(); K=KEEP; W=np.zeros((len(V),len(K)))
    for b,l in mh.weights().items():
        a=np.array(l,float).reshape(-1,2); np.add.at(W[:,K.index(goal(b,R))],a[:,0].astype(int),a[:,1])
    W/=np.maximum(W.sum(1,keepdims=True),1e-9); cube=lambda n: V[slice(G['joint-'+n][0][0],G['joint-'+n][0][1]+1)].mean(0)
    def at(b): h=R[b]['head']; return cube(h['cube_name'][6:]) if h.get('strategy')=='CUBE' else V[h['vertex_indices']].mean(0)
    J={b:cube('pelvis') if b=='pelvis' else np.mean([at(f'toe{i}-1.{b[-1]}') for i in (1,2,3,4)],0) if b.startswith('toes') else at(b) for b in K}
    PAR={b:None if b=='pelvis' else 'foot.'+b[-1] if b.startswith('toes') else 'head' if b.startswith('eye') else goal(R[b]['parent'] or 'pelvis',R) for b in K}
    return W,J,PAR
def clip(t,cols,f):
    "keeps the cloth where f > 0 and cuts straight through the triangles at the edge"
    n=len(f); new={}; C={k:[v] for k,v in cols.items()}; cnt=n; out=[]; ins=f>0
    def cut(a,b):
        nonlocal cnt; k=(min(a,b),max(a,b))
        if k not in new:
            s=f[k[0]]/(f[k[0]]-f[k[1]]); [C[q].append((cols[q][k[0]]*(1-s)+cols[q][k[1]]*s)[None]) for q in C]; new[k]=cnt; cnt+=1
        return new[k]
    c=ins[t].sum(1); out+=t[c==3].tolist()
    for q in t[(c==1)|(c==2)]:
        q=[int(v) for v in q]; k=[ins[v] for v in q]; i=k.index(sum(k)==1); a,b,d=q[i],q[(i+1)%3],q[(i+2)%3]
        if sum(k)==1: out.append([a,cut(a,b),cut(a,d)])
        else: p,r=cut(a,b),cut(a,d); out+=[[p,b,d],[p,d,r]]
    return tidy(np.array(out),{k:np.concatenate(v) for k,v in C.items()})
def tidy(t,cols): u,i=np.unique(t,return_inverse=True); return i.reshape(-1,3),{k:v[u] for k,v in cols.items()}
def hem(t,c,th):
    "turns the edge inwards, so that the cloth looks as thick as cloth. Edges are found by place, so a seam in the picture is not taken for an edge"
    key=np.unique(np.round(c['P']*1e6).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); E={}
    for q in t:
        for i in range(3): a,b=int(q[i]),int(q[(i+1)%3]); E[(key[a],key[b])]=(a,b)
    e=[v for (a,b),v in E.items() if (b,a) not in E]; ids=sorted({i for v in e for i in v}); m={a:j for j,a in enumerate(ids)}; n=len(c['P']); d={k:v[ids].copy() for k,v in c.items()}; d['P']=d['P']-d['N']*th; add=[]
    for a,b in e: add+=[[b,a,n+m[a]],[b,n+m[a],n+m[b]]]
    return np.concatenate([t,np.array(add)]),{k:np.concatenate([v,d[k]]) for k,v in c.items()}
def write(f,parts,J,PAR,**extra):
    names=list(J); blob=b''; H={}
    def put(a,t):
        nonlocal blob; a=np.asarray(a); o=len(blob); blob+=a.tobytes(); blob+=b'\0'*((-len(blob))%4); return [o,int(a.size),t]
    for k,p in parts.items():
        P,N,U,W,I=[p[x] for x in 'PNUWI']; W=np.pad(W,((0,0),(0,max(0,5-W.shape[1])))); q=np.zeros((len(P),4),np.int16); q[:,:3]=np.round((P-[0,1,0])*25000); n=np.zeros((len(P),4),np.int8); n[:,:3]=np.round(np.clip(N,-1,1)*127); top=np.argsort(-W,1)[:,:5]; w=np.take_along_axis(W,top,1); w=w[:,:4]-w[:,4:]; top=top[:,:4]; w=w/w.sum(1,keepdims=True)   # four joints a point; the fifth is taken off all of them, so that nothing jumps where one joint takes over from another
        b=np.floor(w*255+.5).astype(int); b[:,0]+=255-b.sum(1); top[b==0]=0; assert len(P)<65536,(k,len(P))
        d=dict(pos=put(q,'int16'),nor=put(n,'int8'),uv=put(np.c_[U[:,0],1-U[:,1]].astype(np.float32),'float32'),bi=put(top.astype(np.uint8),'uint8'),bw=put(b.astype(np.uint8),'uint8'),ix=put(I.astype(np.uint16).ravel(),'uint16'))
        for m in('blink','breath'):
            if m in p: z=np.zeros((len(P),4),np.int16); z[:,:3]=np.round(np.clip(p[m]/.04,-1,1)*32767); d[m]=put(z,'int16')
        for m in ('arms','legs','mouth'):   # only the points that move: which, and how far for each place of the arm or the leg, or for each shape of the mouth, in steps of .08/32767 metre, or far/32767 when a part has to go further
            if m in p: z=np.asarray(p[m]).reshape(len(P),-1); j=np.where(np.abs(z).max(1)>(2e-5 if m=='mouth' else 2e-4))[0]; d[m+'Ix']=put(j.astype(np.uint16),'uint16'); far=.08 if m=='mouth' else p.get('far',.08); d[m]=put(np.round(np.clip(z[j]/far,-1,1)*32767).astype(np.int16),'int16'); print(m,len(j),'points, most',np.abs(z).max().round(3)); d.update({} if far==.08 else dict(far=far))
        H[k]=d; print(k,len(P),'points',len(I),'triangles')
    head=json.dumps(dict(bones=[[b,PAR[b],[round(float(x),5) for x in J[b]]] for b in names],parts=H,**extra),separators=(',',':')).encode(); head+=b' '*((-len(head))%4); a=b'BODY'+struct.pack('<I',len(head))+head+blob; open(f,'wb').write(a); import gzip; open(f+'z','wb').write(gzip.compress(a,9,mtime=0)); print(f,round((8+len(head)+len(blob))/1e6,2),'MB')
