# cast.py <woman|man> : puts a trainer together from pieces of Rocketbox people (MIT licence) and writes the app's files
import bpy,sys,json,struct,numpy as np,cv2,os
sys.path.insert(0,'/home/claude/work/people/rb'); from look import load; from isl import islands
name=sys.argv[1]; OUT='/home/claude/work/people/rb/out/'; TX='/home/claude/work/people/rb/tex/'
hx=lambda h: np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
F02='Professions/Sports_Female_02'; F01='Professions/Sports_Female_01'; M10='Adults/Male_Adult_10'; M09='Adults/Male_Adult_09'; M01='Professions/Sports_Male_01'
# each piece: whose, which faces (kind of picture, uv box low, uv box high, place low, place high), and the first letter of its pictures
wfoot=lambda k,a,b,c,d:k=='body' and a[1]>.71 and b[1]<1 and d[2]<.13 and (a[0]>.14 and b[0]<.86); mfoot=lambda k,a,b,c,d:k=='body' and d[2]<.15 and b[1]<.28
F09='Adults/Female_Adult_09'; LEGS=os.environ.get('LEGS','leggings'); wleg=lambda k,a,b,c,d:k=='body' and b[1]<.46 and (b[0]<.31 or a[0]>.69)
CAST={'woman':dict(H=1.655,pieces=[(F02,'f013',lambda k,a,b,c,d:k!='body' or not(wfoot(k,a,b,c,d) or (b[1]<.11 and c[0]>.48) or wleg(k,a,b,c,d))),(F01,'f021',wfoot),(F01,'f021',lambda k,a,b,c,d:wleg(k,a,b,c,d) and b[1]>.4) if LEGS=='leggings' else (F09,'f009',lambda k,a,b,c,d:wleg(k,a,b,c,d) and b[1]>.4)],
  face=dict(AK_44_MouthSmileLeft=.6,AK_45_MouthSmileRight=.6,AK_28_MouthDimpleLeft=.4,AK_29_MouthDimpleRight=.4,AK_36_MouthPressLeft=.4,AK_37_MouthPressRight=.4,AK_07_CheekSquintLeft=.2,AK_08_CheekSquintRight=.2,AK_03_BrowInnerUp=.08),skin='DEA988',hem=.035),
 'man':dict(H=1.76,pieces=[(M10,'m024',lambda k,a,b,c,d:k!='body' or (a[1]>.56 and (b[0]<.29 or a[0]>.71))),(M09,'m017',lambda k,a,b,c,d:k=='body' and (a[1]>.43 and b[1]<.57 or .1<a[1]<.2 and b[1]>.9 or b[1]<.43 and d[2]>.5)),(M01,'m021',mfoot)],
  face=dict(AK_44_MouthSmileLeft=.6,AK_45_MouthSmileRight=.6,AK_28_MouthDimpleLeft=.4,AK_29_MouthDimpleRight=.4,AK_36_MouthPressLeft=.4,AK_37_MouthPressRight=.4,AK_07_CheekSquintLeft=.2,AK_08_CheekSquintRight=.2,AK_03_BrowInnerUp=.22,AK_04_BrowOuterUpLeft=.08,AK_05_BrowOuterUpRight=.08),skin='D29B78',hem=.05)}[name]
def piece(av,keep):
    load(av); ob=[o for o in bpy.data.objects if o.type=='MESH'][0]; ar=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; me=ob.data
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    I=islands(me); M=ob.matrix_world; drop=np.zeros(len(me.polygons),bool)
    for i in np.unique(I):
        js=np.where(I==i)[0]; ps=[me.polygons[j] for j in js]; k=me.materials[ps[0].material_index].name.split('_')[-1]; U=np.array([me.uv_layers[0].data[l].uv for p in ps for l in p.loop_indices]); V=np.array([M@me.vertices[v].co for p in ps for v in p.vertices])
        if not keep(k,U.min(0),U.max(0),V.min(0),V.max(0)): drop[js]=True
    print(av,'kept',(~drop).sum(),'of',len(drop))
    if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
    bpy.context.view_layer.objects.active=ob; ob.select_set(True); me.polygons.foreach_set('select',drop); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); me.vertices.foreach_set('select',np.zeros(len(me.vertices),bool)); me.edges.foreach_set('select',np.zeros(len(me.edges),bool)); me.polygons.foreach_set('select',drop); bpy.ops.object.mode_set(mode='EDIT')
    if drop.any(): bpy.ops.mesh.delete(type='FACE')
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.tris_convert_to_quads(face_threshold=.7,shape_threshold=.9,uvs=True,materials=True); bpy.ops.object.mode_set(mode='OBJECT')
    s=ob.modifiers.new('s','SUBSURF'); s.levels=1; s.boundary_smooth='PRESERVE_CORNERS'; s.uv_smooth='PRESERVE_BOUNDARIES'; KB=me.shape_keys.key_blocks
    def shape(k):
        for b in KB: b.value=k.get(b.name,0)
        bpy.context.view_layer.update(); return ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    def co(m,w='co'): a=np.empty(len(m.vertices)*3); (m.vertices.foreach_get('co',a) if w=='co' else m.vertices.foreach_get('normal',a)); return a.reshape(-1,3)
    MM=np.array(M); wld=lambda a,w=1:(a@MM[:3,:3].T+MM[:3,3]*w)[:,[0,2,1]]*np.array([1,1,-1]); fk=CAST['face']; bl=co(shape({**fk,'AK_09_EyeBlinkLeft':1,'AK_10_EyeBlinkRight':1,'AK_07_CheekSquintLeft':0,'AK_08_CheekSquintRight':0})); m=shape(fk); P=wld(co(m)); N=wld(co(m,'n'),0); N/=np.linalg.norm(N,axis=1,keepdims=True); G=[g.name.replace('Bip01 ','') for g in ob.vertex_groups]; W=np.zeros((len(P),len(G)))
    for v in m.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    W/=np.maximum(W.sum(1,keepdims=True),1e-9); m.calc_loop_triangles(); LT=m.loop_triangles; n=len(LT); tv=np.empty(n*3,int); LT.foreach_get('vertices',tv); tl=np.empty(n*3,int); LT.foreach_get('loops',tl); mi=np.empty(n,int); LT.foreach_get('material_index',mi); uv=np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv',uv)
    return dict(P=P,N=N,B=wld(bl)-P,G=G,W=W,tv=tv.reshape(-1,3),uv=uv.reshape(-1,2)[tl].reshape(-1,3,2),kind=np.array([x.name.split('_')[-1] for x in me.materials])[mi],J={b.name.replace('Bip01 ',''):np.array(ar.matrix_world@b.head_local)[[0,2,1]]*[1,1,-1] for b in ar.data.bones})
PC=[piece(a,k) for a,_,k in CAST['pieces']]; b0=PC[0]['J']; G=PC[0]['G']
for p in PC[1:]:
    # settle the piece on the first person's skeleton
    d=np.array([b0[g]-p['J'][g] if g in b0 and g in p['J'] else [0,0,0] for g in p['G']]); print('moved by up to',np.abs(p['W']@d).max().round(3)); p['P']=p['P']+p['W']@d; w=np.zeros((len(p['P']),len(G)))
    for i,g in enumerate(p['G']): w[:,G.index(g)]+=p['W'][:,i]
    p['W']=w
off=np.cumsum([0]+[len(p['P']) for p in PC]); P=np.concatenate([p['P'] for p in PC]); N=np.concatenate([p['N'] for p in PC]); BL=np.concatenate([p['B'] for p in PC]); W0=np.concatenate([p['W'] for p in PC]); TV=np.concatenate([p['tv']+o for p,o in zip(PC,off)]); UVT=np.concatenate([p['uv'] for p in PC]); KD=np.concatenate([p['kind'] for p in PC]); SRC=np.concatenate([np.full(len(p['tv']),i) for i,p in enumerate(PC)])
fi=[i for i,(_,c,_k) in enumerate(CAST['pieces']) if c in('f021','m021')][0]; top=P[:,1].max(); floor=P[off[fi]:off[fi+1],1].min(); sc=CAST['H']/(top-floor); org=np.array([0,floor,(b0['L Foot'][2]+b0['R Foot'][2])/2-.025/sc]); P=(P-org)*sc; BL=BL*sc; b={k:(v-org)*sc for k,v in b0.items()}; S=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
# trousers end at the ankle, so the bare feet show
li=2 if name=='woman' else 0; tr=np.zeros(len(P),bool); lo=np.unique(TV[(SRC==li)&(KD=='body')]); tr[lo]=P[lo,1]<.5
if name=='woman' and LEGS=='leggings': 
    # cloth has a thickness, and the waistband goes in under the top
    lo=lo[np.isin(lo,TV[SRC==2])]; P[lo]+=N[lo]*(.0035-.0145*S(.868,.900,P[lo,1]))[:,None]; CAST['hem']=.012; cut=(SRC==2)&(P[TV][:,:,1].min(1)>.945); TV,UVT,KD,SRC=TV[~cut],UVT[~cut],KD[~cut],SRC[~cut]
P[tr,1]+=CAST['hem']*(1-S(.03,.42,P[tr,1]))
if name=='man':
    from collections import Counter
    from scipy.spatial import cKDTree
    t=TV[KD=='head']; e=Counter(tuple(sorted(x)) for q in t for x in ((q[0],q[1]),(q[1],q[2]),(q[2],q[0]))); bd=np.unique([x for x,c in e.items() if c==1]); yh=(b['LEye'][1]); bd=bd[(P[bd,1]<yh-.13)&(P[bd,1]>yh-.30)]; print('neck edge',len(bd),P[bd,1].min().round(3),P[bd,1].max().round(3)); hv=np.unique(t); d=cKDTree(P[bd]).query(P[hv])[0]; f=1-S(0,.055,d); r=P[hv]-np.array([0,0,b['Neck'][2]]); r[:,1]=0; r/=np.linalg.norm(r,axis=1,keepdims=True); P[hv]+=f[:,None]*(r*.009+np.array([0,-.045,0])); k=G.index('Spine2'); W0[hv]*=(1-f*.75)[:,None]; W0[hv,k]+=f*.75
# ---- our joints from theirs ----
names=[];PAR={};J={}
def add(n,p,at): names.append(n); PAR[n]=p; J[n]=np.array(at,float)
mix=lambda a,c,t:a*(1-t)+c*t; eye=(b['LEye']+b['REye'])/2; head=eye-np.array([0,.031,.072])
add('pelvis',None,b['Pelvis']); add('spine05','pelvis',b['Pelvis']); add('spine04','spine05',b['Spine']); add('spine03','spine04',mix(b['Spine'],b['Spine1'],.5)); add('spine02','spine03',b['Spine1']); add('spine01','spine02',b['Spine2'])
add('neck01','spine01',b['Neck']); add('neck02','neck01',mix(b['Neck'],head,.33)); add('neck03','neck02',mix(b['Neck'],head,.66)); add('head','neck03',head)
for s in 'LR':
    k=lambda n:b[s+' '+n]; c=k('Clavicle'); u=k('UpperArm'); inn=mix(c,b['Spine2']*[1,0,1]+[0,c[1],0],.45)
    add('clavicle.'+s,'spine01',inn); add('shoulder01.'+s,'clavicle.'+s,mix(c,u,.4)); add('upperarm01.'+s,'shoulder01.'+s,u); add('upperarm02.'+s,'upperarm01.'+s,mix(u,k('Forearm'),.35)); add('lowerarm01.'+s,'upperarm02.'+s,k('Forearm')); add('lowerarm02.'+s,'lowerarm01.'+s,mix(k('Forearm'),k('Hand'),.45)); add('wrist.'+s,'lowerarm02.'+s,k('Hand'))
    for i in range(5):
        for j,q in enumerate(('','1','2')): add(f'finger{i+1}-{j+1}.{s}',f'finger{i+1}-{j}.{s}' if j else 'wrist.'+s,k(f'Finger{i}{q}'))
    add('upperleg01.'+s,'pelvis',k('Thigh')); add('upperleg02.'+s,'upperleg01.'+s,mix(k('Thigh'),k('Calf'),.22)); add('lowerleg01.'+s,'upperleg02.'+s,k('Calf')); add('lowerleg02.'+s,'lowerleg01.'+s,mix(k('Calf'),k('Foot'),.5)); add('foot.'+s,'lowerleg02.'+s,k('Foot')); add('toes.'+s,'foot.'+s,k('Toe0')); add('eye.'+s,'head',b[s+'Eye'])
if name=='woman': add('tail','head',[0,1.462,-.072])  # the ponytail swings on its own
IX={n:i for i,n in enumerate(names)}; W=np.zeros((len(P),len(names)))
def along(a,c): d=c-a; return ((P-a)@d)/(d@d)
def give(w,*to):
    for n,f in to: W[:,IX[n]]+=w*f
for i,g in enumerate(G):
    w=W0[:,i]
    if g in('','Bip01','Footsteps','Pelvis') : give(w,('pelvis',1))
    elif g=='Spine': t=S(0,1,along(b['Spine'],b['Spine1'])); give(w,('spine04',1-t),('spine03',t))
    elif g=='Spine1': t=S(.1,1,along(b['Spine1'],b['Spine2'])); give(w,('spine02',1-t),('spine01',t))
    elif g=='Spine2': give(w,('spine01',1))
    elif g=='Neck': t=np.clip(along(b['Neck'],head),0,1)*2; give(w,('neck01',np.clip(1-t,0,1)),('neck02',1-np.abs(t-1)),('neck03',np.clip(t-1,0,1)))
    elif g in('LEye','REye'): give(w,('eye.'+g[0],1))
    elif g[:2] in('L ','R '):
        s,q=g[0],g[2:]; k=lambda n:b[s+' '+n]
        if q=='Clavicle': t=S(.15,.95,along(k('Clavicle'),k('UpperArm'))); give(w,('clavicle.'+s,1-t),('shoulder01.'+s,t))
        elif q=='UpperArm': t=S(.05,.6,along(k('UpperArm'),k('Forearm'))); give(w,('upperarm01.'+s,1-t),('upperarm02.'+s,t))
        elif q=='Forearm': t=S(.1,.85,along(k('Forearm'),k('Hand'))); give(w,('lowerarm01.'+s,1-t),('lowerarm02.'+s,t))
        elif q=='Hand': give(w,('wrist.'+s,1))
        elif q.startswith('Finger'): give(w,(f'finger{int(q[6])+1}-{int(q[7:] or 0)+1}.{s}',1))
        elif q=='Thigh': t=S(-.05,.3,along(k('Thigh'),k('Calf'))); give(w,('upperleg01.'+s,1-t),('upperleg02.'+s,t))
        elif q=='Calf': t=S(.15,.9,along(k('Calf'),k('Foot'))); give(w,('lowerleg01.'+s,1-t),('lowerleg02.'+s,t))
        elif q=='Foot': give(w,('foot.'+s,1))
        elif q=='Toe0': give(w,('toes.'+s,1))
        else: give(w,('head',1))
    else: give(w,('head',1))
if name=='woman':
    op=np.unique(TV[KD=='opacity']); hd=(KD=='head')&(UVT[:,:,0].min(1)>.55)&(UVT[:,:,1].max(1)<.31); core=np.unique(TV[hd]); print('tail core',len(core),P[core].min(0).round(3),P[core].max(0).round(3)); tl=np.concatenate([op[(P[op,1]<1.47)&(P[op,2]<-.02)],core[(P[core,1]<1.49)&(P[core,2]<-.03)],(lambda h:h[(P[h,1]<1.47)&(P[h,2]<-.054)])(np.unique(TV[KD=='head']))]); tl=np.unique(tl); f=1-S(1.445,1.478,P[tl,1]); W[tl]*=(1-f)[:,None]; W[tl,IX['tail']]+=f
ch=J['spine02']+np.array([0,.06,.09]); be=J['spine04']+np.array([0,.03,.09]); BR=N*(.0075*np.exp(-(((P-ch)/np.array([.13,.10,.12]))**2).sum(1))+.0085*np.exp(-(((P-be)/np.array([.11,.085,.10]))**2).sum(1)))[:,None]
# ---- pictures ----
Z=2048; rd=lambda c,k:cv2.imread(f'{TX}{c}_{k}.png',cv2.IMREAD_UNCHANGED)
def area(sel,grow=10):
    m=np.zeros((Z,Z),np.uint8); q=np.round(np.stack([UVT[sel][...,0]*Z,(1-UVT[sel][...,1])*Z],-1)).astype(np.int32); [cv2.fillConvexPoly(m,t,255) for t in q]; return cv2.dilate(m,np.ones((3,3),np.uint8),iterations=grow) if grow else m
codes=[c for _,c,_ in CAST['pieces']]; body=(KD=='body'); reg=[area(body&(SRC==i)) for i in range(len(PC))]; raw=[area(body&(SRC==i),0) for i in range(len(PC))]
for i in range(len(PC)):
    for j in range(i): print('overlap',i,j,int(((raw[i]>0)&(raw[j]>0)).sum()))
def join(k): 
    a=rd(codes[0],k).copy()
    for i in range(1,len(PC)): t=(reg[i]>0)&~((raw[0]>0)&(raw[i]==0)); a[t]=rd(codes[i],k)[t]
    return a
C=join('body_color'); NM=join('body_normal'); HC=rd(codes[0],'head_color'); HN=rd(codes[0],'head_normal'); OC=rd(codes[0],'opacity_color')
def patch(src,box,to,mask=None):
    x0,y0,x1,y1=box; s=src[y0:y1,x0:x1]; m=np.zeros(s.shape[:2],np.uint8); m[6:-6,6:-6]=255; return cv2.seamlessClone(s,C,m,((to[0]+to[0]+x1-x0)//2,(to[1]+to[1]+y1-y0)//2),cv2.NORMAL_CLONE)
if name=='man':
    x0,y0,w,h=int(.415*Z),int(.52*Z),int(.18*Z),int(.165*Z); m=np.zeros((Z,Z),np.uint8); m[y0:y0+h,x0:x0+w]=255; k=8; lo_=cv2.resize(cv2.inpaint(cv2.resize(cv2.GaussianBlur(C,(0,0),6),(Z//k,Z//k),interpolation=cv2.INTER_AREA),cv2.resize(m,(Z//k,Z//k),interpolation=cv2.INTER_NEAREST),6,cv2.INPAINT_TELEA),(Z,Z),interpolation=cv2.INTER_CUBIC).astype(float); lo_=cv2.GaussianBlur(lo_,(0,0),14); det=C.astype(float)-cv2.GaussianBlur(C,(0,0),1.6).astype(float); de=np.zeros_like(det); th,sx,sy=int(.05*Z),int(.42*Z),int(.70*Z)
    for yy_ in range(y0,y0+h):
        for_=(yy_-y0)%(2*th); de[yy_,x0:x0+w]=det[sy+(for_ if for_<th else 2*th-1-for_),sx:sx+w]
    q_=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),9)[...,None]; C=np.clip(C*(1-q_)+(lo_+de)*q_,0,255).astype(np.uint8)
    x0,y0,w,h=int(.535*Z),int(.775*Z),int(.075*Z),int(.062*Z); C=patch(C[:,::-1],(x0,y0,x0+w,y0+h),(x0,y0))                                                  # the small mark at the hem
    x0,y0,w,h=int(.075*Z),int(.725*Z),int(.07*Z),int(.115*Z); C=patch(C[:,::-1],(x0,y0,x0+w,y0+h),(x0,y0))                                                    # the drawing on the forearm
    t=reg[0]>0; g=cv2.cvtColor(C,cv2.COLOR_BGR2GRAY); pip=((g>78)&t).astype(np.uint8)*255; C=cv2.inpaint(C,cv2.dilate(pip,np.ones((5,5),np.uint8),iterations=2),7,cv2.INPAINT_TELEA)                       # the white line down the trousers
hsv=lambda a:cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2HSV); lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); enc=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
isskin=lambda a:(lambda h:(((h[...,0]<24)|(h[...,0]>172))&(h[...,1]>40)&(h[...,1]<185)&(h[...,2]>105)))(hsv(a))
want=lin(hx(CAST['skin'])/255)[::-1]
def tone(a,where,sm=9,k=1.,at=None):  # brings the average skin of one picture to the wanted colour
    s=isskin(a)&where; m=lin(a[s if at is None else s&at].astype(float)/255); gain=want/np.median(m,0); q=cv2.GaussianBlur(cv2.dilate(s.astype(np.float32),np.ones((5,5))),(0,0),sm)[...,None]*where[...,None]; print('skin',(enc(np.median(m,0))*255).round()[::-1],'x',gain.round(2)[::-1]); return np.clip(enc(lin(a/255.)*(1+(gain-1)*k*q))*255,0,255).astype(np.uint8)
if name=='man': xs=np.arange(Z)[None]/Z; cu=UVT.mean(1); slv=body&(SRC==1)&(cu[:,1]>.435)&(cu[:,1]<.565)&((cu[:,0]<.29)|(cu[:,0]>.71)); armt=area(body&(SRC==1)&~slv&((cu[:,0]<.29)|(cu[:,0]>.71)),3)>0; shirt=(reg[1]>0)&(((area(slv,14)>0)&~armt)|((xs>.34)&(xs<.66)))
else: shirt=np.zeros((Z,Z),bool); xs=np.arange(Z)[None]/Z; ys=np.arange(Z)[:,None]/Z; h=hsv(C); shirt=((xs>.31)&(xs<.69)&(ys<.82))&(h[...,1]<45)
def dye(a,where,col,p=.9,sm=2):
    g=lin(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)/255.); md=np.median(g[where]); f=(g/md)**p; n=np.clip(enc(lin(hx(col)/255)[::-1]*f[...,None])*255,0,255); q=cv2.GaussianBlur(where.astype(np.float32),(0,0),sm)[...,None]; return (a*(1-q)+n*q).astype(np.uint8)
alls=np.ones((Z,Z),bool)
if name=='man':
    ft=reg[2]>0; arms=(reg[1]>0)&~shirt; C=tone(C,ft); C=tone(C,arms); C=dye(C,shirt,'3F5474',1.0)
else:
    # leggings: soft shading from the body, a fine weave, and no skin detail
    lg=area(body&(SRC==2),6)>0
    if LEGS=='leggings':
        g=cv2.GaussianBlur(cv2.cvtColor(C,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),22); md=np.median(g[lg]); rng=np.random.default_rng(5); w_=rng.normal(size=(Z,Z)).astype(np.float32); w_=cv2.GaussianBlur(w_,(0,0),.9); w_/=w_.std(); w2=cv2.GaussianBlur(rng.normal(size=(Z,Z)).astype(np.float32),(0,0),14); w2/=w2.std()
        k=np.clip((g/md)**.55*(1+.05*w_+.035*w2),0,2)[...,None]; col=np.clip(enc(lin(hx('3A3D45')/255)[::-1]*k)*255,0,255); q=cv2.GaussianBlur(lg.astype(np.float32),(0,0),1.2)[...,None]; C=(C*(1-q)+col*q).astype(np.uint8); NM=(NM[...,:3]*(1-q)+cv2.GaussianBlur(NM[...,:3],(0,0),9).astype(float)*q).astype(np.uint8)
    ft=(reg[1]>0)&~(raw[0]>0)&~lg; C=tone(C,ft); C=tone(C,(reg[0]>0)&~ft&~shirt&~lg); C=dye(C,shirt,'D8D0C2',.85)
face=(np.arange(Z)[:,None]<.80*Z)&alls; yf=np.arange(Z)[:,None]/Z; xf=np.arange(Z)[None]/Z; HC=tone(HC,face,14,1.,(yf>.2)&(yf<.5)&(xf>.36)&(xf<.64))
xx0,yy0=np.meshgrid(np.arange(Z)/Z,np.arange(Z)/Z)
if name=='woman':  # the skin at the neckline takes the colour of the chest above it
    z=isskin(HC)&(yf>.63)&(yf<.76)&(xf>.4)&(xf<.6); keepw=want; want=np.median(lin(HC[z].astype(float)/255),0); bx=(xf>.42)&(xf<.58)&(yf>.30)&(yf<.56); C=tone(C,bx,5); bb=((xf>.45)&(xf<.55)&(yf>.43)&(yf<.475)).astype(np.float32); bb=cv2.GaussianBlur(bb,(0,0),4)[...,None]; C=np.clip(C*(1-bb)+enc(want)*255*bb,0,255).astype(np.uint8); fl=np.array([255,128,128.]); NM=(NM[...,:3]*(1-bb)+fl*bb).astype(np.uint8); bh=cv2.GaussianBlur((((xx0-.476)**2/.06**2+(yy0-.83)**2/.04**2)<1).astype(np.float32),(0,0),10)[...,None]; HN=(HN[...,:3]*(1-bh)+fl*bh).astype(np.uint8); HC=np.clip(HC*(1-bh)+enc(want)*255*bh,0,255).astype(np.uint8); want=keepw
def strands(a,where):  # brings out the single hairs, which the room's soft light washes away
    l=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32); m=cv2.GaussianBlur(((l<95)&where).astype(np.float32),(0,0),5)[...,None]; f=a[...,:3].astype(np.float32); d=f-cv2.GaussianBlur(f,(0,0),7); return np.clip(f+d*2.4*m,0,255).astype(np.uint8)
HC=strands(HC,(yf<.62)&~((xf>.36)&(xf<.64)&(yf>.22))); OC[...,:3]=np.clip(strands(OC,np.ones((OC.shape[0],OC.shape[1]),bool)).astype(float)*1.5+4,0,255)
q=lambda n,a,z=Z: cv2.imwrite(f'{OUT}{name}-{n}.webp',a if z==Z else cv2.resize(a,(z,z),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,86])
# how rough each place is: cloth, skin, hair, wet eyes
sk=cv2.GaussianBlur(isskin(C).astype(np.float32),(0,0),3); q('body_rough',np.repeat(((.93-.38*sk)*255).astype(np.uint8)[...,None],3,2),512); hs=cv2.GaussianBlur((isskin(HC)&face).astype(np.float32),(0,0),4); r=.72-.2*hs; ey=[(.265*Z,.935*Z,.085*Z)]; yy,xx=np.mgrid[:Z,:Z]
for cx,cy,rr in ey: r[(xx-cx)**2+(yy-cy)**2<rr*rr]=.07
q('head_rough',np.repeat((r*255).astype(np.uint8)[...,None],3,2),512); q('body_color',C); q('head_color',HC); q('body_normal',NM,1024); q('head_normal',HN,1024); cv2.imwrite(f'{OUT}{name}-opacity_color.webp',cv2.resize(OC,(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,88])
cv2.imwrite(f'/home/claude/work/out/{name}-tex.jpg',np.hstack([cv2.resize(C,(900,900),interpolation=cv2.INTER_AREA),cv2.resize(HC,(900,900),interpolation=cv2.INTER_AREA)]),[1,88])
# ---- the file ----
blob=b''; # how much smaller this head is than the one the hand places were made for, and how many degrees the palms need to lie flat
FIT={'woman':[1.0079,.889,.8265,0,0,.0091],'man':[.9669,.8217,.9313,0,0,-.0091]}[name]
info={'skull':FIT,'tilt':[3,7],'bones':[[n,PAR[n],[round(float(x),5) for x in J[n]]] for n in names],'parts':{}}
def put(a):
    global blob; o=len(blob); d=a.tobytes(); blob+=d+b'\0'*(-len(d)%4); return [o,a.size,a.dtype.name]
for kind in('body','head','opacity'):
    t=TV[KD==kind]; u2=UVT[KD==kind].reshape(-1,2); key=np.c_[t.ravel(),np.round(u2*65536).astype(int)]; u,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); v=u[:,0]; UV=u2[first]; ix=inv.reshape(-1,3); w=W[v]; o=np.argsort(-w,axis=1)[:,:4]; ww=np.take_along_axis(w,o,1); ww/=np.maximum(ww.sum(1,keepdims=True),1e-9); wi=np.round(ww*255).astype(int); wi[:,0]+=255-wi.sum(1); z=np.zeros(len(v))
    d={'pos':put(np.c_[np.round((P[v]-[0,1,0])*25000),z].astype('int16')),'nor':put(np.c_[np.round(N[v]*127),z].astype('int8')),'bi':put(o.astype('uint8')),'bw':put(wi.astype('uint8')),'ix':put(ix.astype('uint16')),'uv':put(UV.astype('float32'))}
    if kind!='body': d['blink']=put(np.c_[np.round(BL[v]/.04*32767),z].astype('int16'))
    if kind!='head': d['breath']=put(np.c_[np.round(BR[v]/.04*32767),z].astype('int16'))
    info['parts'][kind]=d; print(kind,len(v),'points',len(ix),'triangles')
h=json.dumps(info,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); open(OUT+name+'.body','wb').write(struct.pack('<4sI',b'BODY',len(h))+h+blob); print({k:J[k].round(3).tolist() for k in('head','foot.L','toes.L')})
