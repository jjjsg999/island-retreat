# mh.py: the open MakeHuman body (CC0): shape, joints and skin weights as plain arrays. Metres, y up, facing +z.
import numpy as np, gzip, json, os
WORK=os.environ.get('WORK') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','work'); D=os.path.join(WORK,'mpfb2/src/mpfb/data/'); HERE=os.path.join(WORK,'emi/'); os.makedirs(HERE+'out',exist_ok=True)
def obj():
    V=[];VT=[];F=[];g=''
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': VT.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f': F.append((g,[tuple(int(x)-1 for x in q.split('/')[:2]) for q in p[1:]]))
    return np.array(V),np.array(VT),F
_T={}
def target(n):
    if n not in _T:
        i=[];d=[]
        for l in gzip.open(D+'targets/'+n+'.target.gz','rt'):
            if l[0]=='#' or not l.strip(): continue
            p=l.split(); i.append(int(p[0])); d.append([float(x) for x in p[1:4]])
        _T[n]=(np.array(i,int),np.array(d).reshape(-1,3))
    return _T[n]
def shape(P):
    V,VT,F=obj(); g=P['gender']; m=P['muscle']; w=P['weight']; T={}
    def add(n,k):
        if abs(k)>1e-4: T[n]=T.get(n,0)+k
    for r,k in P['race'].items(): add(f'macrodetails/{r}-{g}-young',k)
    ms={'averagemuscle':1-max(0,m)-max(0,-m),'maxmuscle':max(0,m),'minmuscle':max(0,-m)}; ws={'averageweight':1-abs(w),'maxweight':max(0,w),'minweight':max(0,-w)}
    for a,x in ms.items():
        for b,y in ws.items():
            k=x*y
            if k<=0: continue
            add(f'macrodetails/universal-{g}-young-{a}-{b}',k)
            add(f'macrodetails/proportions/{g}-young-{a}-{b}-idealproportions',k*P.get('ideal',0))
            h=P.get('height',0); add(f'macrodetails/height/{g}-young-{a}-{b}-{"maxheight" if h>0 else "minheight"}',k*abs(h))
            if g=='female':
                c=P.get('cup',0); add(f'breast/{g}-young-{a}-{b}-{"maxcup" if c>0 else "mincup"}-averagefirmness',k*abs(c))
    for n,k in P.get('extra',{}).items():
        if n.startswith('lr:'):
            d,b=n[3:].split('/'); add(f'{d}/l-{b}',k); add(f'{d}/r-{b}',k)
        else: add(n,k)
    miss=[]
    for n,k in T.items():
        if not os.path.exists(D+'targets/'+n+'.target.gz'): miss.append(n); continue
        i,d=target(n); V[i]+=k*d
    if miss: print('missing',miss[:6])
    V=V*.1; V[:,1]-=V[:13380,1].min(); return V,VT,F
def groups(): return json.load(open(D+'mesh_metadata/basemesh_vertex_groups.json'))
def weights(): return json.load(open(D+'rigs/standard/weights.default.json'))['weights']
def rig(): r=json.load(open(D+'rigs/standard/rig.default.json')); return r.get('bones',r)
