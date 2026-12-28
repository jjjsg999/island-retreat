# base.py: the free body as a mesh: its faces, its flat layout, and which faces belong together
import mh,numpy as np
from collections import defaultdict
_,VT,F=mh.obj(); NB=13380; FB=[q for g,q in F if g=='body']
# islands of the flat layout
par=list(range(len(VT)))
def find(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for q in FB:
    r=find(q[0][1])
    for _,t in q[1:]: par[find(t)]=r
ISL=defaultdict(list)
for i,q in enumerate(FB): ISL[find(q[0][1])].append(i)
ISL=sorted(ISL.values(),key=len,reverse=True)
