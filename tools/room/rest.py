# rest.py: the resting room. A wide window in a heavy cedar frame, and right outside it an old tree: a low gnarled bole that rests on props, one great limb that sweeps up to the left, a sawn stub, an upright stem and a flat limb to the right.
# An original room; the camera stands where it stands in room.py. Metres, z up, window at y=0, camera at -y.
import bpy, numpy as np, math, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import garden, room, terrace
from garden import mesh, mat, tube, scatter, link
from room import Mesh, wood, plain, lathe, MAT
from terrace import flat, Many, lamp, sky, haze, SPOT
R=np.random.default_rng(31); W=4.9; H=3.00; BACK=-9.6; WX=3.36; Z0=.11; Z1=2.64
PX=1.36 if 'tall' in sys.argv else 1.68   # the heavy posts: on a phone they stand closer, so that they are in the picture
LAMPS=((-3.76,-.42),(3.76,-.42))
def smooth(P,n=6):
    "a soft line through some points (Catmull-Rom); the fourth number is the thickness"
    P=[np.array(p,float) for p in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(Q)-2):
        for k in range(n): t=k/n; a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return o+[P[-1]]
def frame():
    post=wood('post',(.36,.150,.058),(.49,.225,.095),.40,'Z',ring=1.2,coat=.12); beam=wood('beam',(.34,.145,.058),(.46,.215,.092),.40,'X',coat=.10); dark=plain('sash',(.045,.030,.022),.35,.5); sill=plain('curb',(.20,.19,.175),.8,.2)
    b=Mesh()
    for x in (-PX,PX): b.box(x-.075,x+.075,-.15,.05,0,H)            # the two heavy posts run from the floor to the ceiling
    for x in (-WX-.075,WX+.075): b.box(x-.075,x+.075,-.15,.05,0,H)
    b.done('posts',post,.006); b=Mesh(); b.box(-WX-.15,WX+.15,-.125,.045,Z1,Z1+.115)   # the lintel, let in between the posts
    b.box(-WX,-PX-.075,-.085,.0,1.20,1.255); b.box(PX+.075,WX,-.085,.0,1.20,1.255)    # and a rail across each side window, a little under half-way
    b.box(-WX-.15,WX+.15,-.135,.045,.0,Z0-.03); b.done('lintel',beam,.005); s=Mesh()
    for x0,x1 in ((-WX,-PX-.075),(-PX+.075,PX-.075),(PX+.075,WX)):
        for a,c in ((x0,x0+.030),(x1-.030,x1)): s.box(a,c,-.035,.012,Z0-.03,Z1)
        s.box(x0,x1,-.035,.012,Z0-.03,Z0+.012); s.box(x0,x1,-.035,.012,Z1-.045,Z1)
    s.done('sashes',dark,.002); Mesh().box(-W,W,-.10,.03,Z1+.115,H).done('over',post,0)
    # glass gives back a little of the lanterns
    g=bpy.data.materials.new('glass'); g.use_nodes=True; N=g.node_tree.nodes; L=g.node_tree.links; t=N.new('ShaderNodeBsdfTransparent'); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; mx=N.new('ShaderNodeMixShader'); lp=N.new('ShaderNodeLightPath'); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.05; L.new(lp.outputs['Is Camera Ray'],mu.inputs[0]); L.new(mu.outputs[0],mx.inputs[0]); L.new(t.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N['Material Output'].inputs['Surface']); mesh('pane',[(-WX,-.012,Z0),(WX,-.012,Z0),(WX,-.012,Z1),(-WX,-.012,Z1)],[(0,1,2,3)],g)
    # outside: the curb, a narrow deck, a steel rail, and the eaves
    Mesh().box(-5.4,5.4,.05,.24,-.05,.10).done('curb',sill,.01); Mesh().box(-5.4,5.4,.24,1.25,-.14,-.08).done('odeck',wood('odeck',(.12,.075,.05),(.20,.13,.09),.6,'X'),.002); m=plain('rail',(.42,.41,.38),.32,.5,Metallic=.9); b=Mesh()
    for x in (-4.55,-2.72,-.92,.95,2.62,4.4): b.box(x-.012,x+.012,1.10,1.145,-.1,.80)
    b.done('railposts',m,.002)
    for z,r in ((.80,.017),(.62,.009),(.45,.009),(.28,.009)): a,f=tube([(-5.4,1.12,z),(0,1.12,z),(5.4,1.12,z)],[r]*3,10); mesh('railbar',a,f,m,True)
    ea=plain('eave',(.52,.55,.52),.8,.2); Mesh().box(-6,6,.05,1.55,Z1+.10,Z1+.14).done('eave',ea,.004); Mesh().box(-6,6,1.55,1.60,Z1+.02,Z1+.22).done('eaveedge',dark,.003)
def inside():
    floor=wood('floor',(.115,.042,.020),(.235,.095,.045),.27,'X',ring=.8,plank=.16,s=.5,coat=.25); wall=wood('panel',(.125,.043,.020),(.19,.072,.034),.5,'Z',plank=.05); ceil=wood('ceil',(.55,.35,.20),(.66,.45,.27),.5,'Y',plank=.05); bat=wood('bat',(.46,.27,.14),(.56,.35,.20),.45,'Y'); dark=plain('ldark',(.05,.028,.018),.4); black=plain('lacquer',(.012,.010,.010),.10,.6); b=Mesh(); y=-9.5; w=.135
    while y<-.14:
        x=-W-R.uniform(0,1.8)
        while x<W: l=R.uniform(1.5,2.4); b.box(max(x,-W)+.0012,min(x+l,W)-.0012,y+.0012,min(y+w,-.13)-.0012,-.02,0); x+=l
        y+=w
    b.done('floor',floor,.0012)
    # the ceiling: long panels that run towards the window, with thin battens between them
    b=Mesh(); xs=np.linspace(-W,W,8); [b.box(xs[i]+.003,xs[i+1]-.003,BACK,-.05,H,H+.03) for i in range(7)]; b.done('ceiling',ceil,.002); b=Mesh(); [b.box(x-.016,x+.016,BACK,-.10,H-.022,H+.01) for x in xs[1:-1]]; b.done('battens',bat,.003); Mesh().box(-W,W,-.62,-.585,H-.022,H+.01).done('batx',bat,.003); b=Mesh()
    for x in (-3.35,-1.36,1.36,3.35): [b.box(x-.30,x+.30,-.46+.026*k,-.448+.026*k,H-.004,H-.0005) for k in range(4)]
    b.done('vents',dark,0)
    for s in (-1,1):   # deep side walls of dark cedar
        b=Mesh(); x=WX+.15
        while x<W: b.box(min(s*x,s*min(x+.22,W))+.0015,max(s*x,s*min(x+.22,W))-.0015,-.06,.03,0,H); x+=.22
        b.done('panels',wall,.002); Mesh().box(*sorted((s*(WX+.15),s*W)),-.16,-.05,-.02,.085).done('skirt',wall,.003); Mesh().box(*sorted((s*W,s*(W+.1))),BACK,0,0,H+.1).done('side',wall,0)
    Mesh().box(-W-.1,W+.1,BACK-.1,BACK,0,H+.1).done('bwall',wall,0)
    # tall paper lanterns
    pl=plain('lpaper',(.55,.36,.13),.8,.1); N,L,b_=room.nodes(pl); g=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,1,1.2); L.new(g.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); mr.name='glow'; mr.inputs['To Min'].default_value=.62; mr.inputs['To Max'].default_value=1.05; L.new(n.outputs[0],mr.inputs['Value']); L.new(mr.outputs[0],b_.inputs['Emission Strength']); b_.inputs['Emission Color'].default_value=(1,.40,.045,1)
    for x,y in LAMPS:
        Mesh().box(x-.135,x+.135,y-.135,y+.135,.16,1.62).done('lampp',pl,.004); b=Mesh(); [b.box(x+a-.009,x+a+.009,y+c-.009,y+c+.009,0,1.64) for a in (-.143,.143) for c in (-.143,.143)]; b.box(x-.150,x+.150,y-.150,y+.150,.135,.16); b.box(x-.150,x+.150,y-.150,y+.150,1.62,1.645); [b.box(x-.146,x+.146,y-.1405,y-.1365,z-.003,z+.003) for z in (.52,.89,1.26)]; b.done('lampf',dark,.0015)
    # lacquer tables under the window
    for x0,x1 in ((-2.75,-1.80),(1.80,2.75)): Mesh().box(x0,x1,-.86,-.36,.30,.345).box(x0+.12,x1-.12,-.78,-.44,.0,.30).done('table',black,.005)
    # a fern in a pot wound with vine
    px,py,pz=(-1.60 if PX<1.5 else -2.02),-.60,.345; clay=plain('clay',(.055,.045,.04),.35,.5); lathe('pot',[(0,0),(.095,0),(.13,.06),(.145,.15),(.13,.23),(.115,.25),(.105,.25),(.10,.20)],(px,py,pz),clay); vine=plain('vine',(.20,.075,.035),.5,.4)
    for k in range(9):
        a0=R.uniform(0,6.28); t=R.uniform(-.35,.35); z=R.uniform(.05,.19); P=[(px+math.cos(a)*(.152+R.uniform(-.004,.010)),py+math.sin(a)*(.152+R.uniform(-.004,.010)),pz+z+t*.12*math.sin(a+a0)) for a in np.linspace(0,6.28,26)]; a,f=tube(P,[.0055]*26,6); mesh('vine',a,f,vine,True)
    fg=flat('fern',(.13,.25,.05),.4,.25); V=[];F=[]
    for k in range(64):
        a0=R.uniform(0,6.28); l=R.uniform(.30,.62); d=Vector((math.cos(a0)*.7,math.sin(a0)*.7,R.uniform(.5,1.6))).normalized(); p=Vector((px+R.normal(0,.03),py+R.normal(0,.03),pz+.22)); n=16
        for i in range(n):
            q=p+d*(l/n); d=(d+Vector((0,0,-.115))).normalized(); sd=d.cross(Vector((0,0,1))).normalized(); wd=.060*math.sin(math.pi*min(1,(i+1.5)/n))**.8*l/.36
            for s in (-1,1): b=len(V); V+=[p,p+sd*s*wd*.55+d*.010,p+sd*s*wd+d*.018-Vector((0,0,.006)),p+sd*s*wd*.5-d*.004]; F.append((b,b+1,b+2,b+3))
            p=q
    mesh('fernl',V,F,fg)
    # daybeds: one long curve each, low at the foot and rising to the head, on cedar trestles
    moss=plain('mosscloth',(.115,.165,.050),.92,.12); shell=plain('shell',(.020,.017,.015),.45,.4); leg=wood('leg',(.30,.15,.075),(.40,.22,.11),.42,'X'); prof=smooth([(0,.375,0),(.55,.345,0),(1.05,.375,0),(1.45,.505,0),(1.80,.690,0),(2.10,.790,0),(2.32,.800,0)],6)
    for s in (-1,1):
        def slab(n,m,t0,t1,y0,y1,x0=0,x1=9,puff=0):
            Q=[p for p in prof if x0<=p[0]<=x1]; V=[];F=[]; k=len(Q)
            for y in (y0,y1):
                for t in (t0,t1): V+=[(s*(1.24+p[0]),y,p[1]+t) for p in Q]
            for i in range(k-1): F+=[(i,i+1,k+i+1,k+i),(2*k+i,3*k+i,3*k+i+1,2*k+i+1),(k+i,k+i+1,3*k+i+1,3*k+i),(i,2*k+i,2*k+i+1,i+1)]
            F+=[(0,k,3*k,2*k),(k-1,3*k-1,4*k-1,2*k-1)]; o=mesh(n,V,F,m,True); b=o.modifiers.new('b','BEVEL'); b.width=.03 if puff else .012; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=.9; return o
        slab('bedshell',shell,-.135,-.030,-1.72,-.98); slab('bedtop',moss,-.030,.050,-1.70,-1.00,puff=1); b=Mesh()
        for x in (.42,1.62): xx=s*(1.24+x); z=float(np.interp(x,[p[0] for p in prof],[p[1] for p in prof]))-.13; b.box(xx-.028,xx+.028,-1.66,-1.04,z-.05,z); b.box(xx-.024,xx+.024,-1.64,-1.59,.0,z-.05); b.box(xx-.024,xx+.024,-1.11,-1.06,.0,z-.05); b.box(xx-.028,xx+.028,-1.70,-1.00,0,.028)
        b.done('bedlegs',leg,.003)
    rug(); mt=plain('mat',(.34,.33,.19),.9,.12); N,L,b_=room.nodes(mt); wv=N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=46; wv.bands_direction='X'; g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],wv.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.3; bp.inputs['Distance'].default_value=.0015; L.new(wv.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b_.inputs['Normal'])
    Mesh().box(-1.0,1.0,MAT[1]-.36,MAT[1]+.36,0,.007).done('mat',mt,.003); Mesh().box(-1.0,1.0,MAT[1]-.36,MAT[1]-.315,.0071,.0078).box(-1.0,1.0,MAT[1]+.315,MAT[1]+.36,.0071,.0078).done('mathem',plain('hem',(.035,.055,.075),.8,.2),0)
def rug():
    "a woven rug of our own pattern: a dark border with small flowers, and a faded field of diamonds"
    n,k=1500,1126; y,x=np.mgrid[0:k,0:n].astype(np.float32); u=np.abs(x-n/2)/(n/2); v=np.abs(y-k/2)/(n/2); hv=k/n; e=np.minimum(1-u,hv-v)*30; q=np.random.default_rng(4)
    C=dict(red=(.235,.060,.040),wine=(.145,.040,.036),navy=(.045,.055,.080),sand=(.40,.31,.19),gold=(.34,.215,.085),olive=(.15,.145,.070)); im=np.zeros((k,n,3),np.float32); im[:]=C['red']; a=u*15; b=v*15
    def paint(m,c,o=1.): im[m]=im[m]*(1-o)+np.array(C[c],np.float32)*o
    cell=lambda s,ox=0,oy=0: (np.abs((a/s+ox)%1-.5),np.abs((b/s+oy)%1-.5)); c1=cell(1.6); d=c1[0]+c1[1]; paint((d>.40)&(d<.44),'sand',.8); paint(d<.17,'navy'); paint(d<.10,'sand'); paint(d<.05,'red'); c2=cell(1.6,.5,.5); d2=c2[0]+c2[1]; paint((d2<.20)&(d2>.15),'gold'); paint(d2<.10,'olive'); c3=cell(.4); paint((np.maximum(*c3)<.12)&(d>.22)&(d<.38),'gold',.7); r=np.hypot(u*15,v*15*1.25); paint((r<3.6),'navy',.9); st=np.abs(np.sin(np.arctan2(v,u+1e-6)*4)); paint((r<1.4+1.9*st)&(r>.9),'red'); paint((r<1.2+1.5*st)&(r>1.0+1.2*st),'sand',.9); paint(r<.8,'gold'); paint(r<.45,'wine')
    m=e<3.6; paint(m,'navy'); cb=(np.abs((a/.9)%1-.5),np.abs((e/3.6)-.5)*2) ; w=np.where((1-u)<(hv-v),b,a); f=np.hypot((w/.95)%1-.5,(e/3.6-.5)*1.6); an=np.arctan2(e/3.6-.5,(w/.95)%1-.5); paint(m&(f<.22+.10*np.cos(an*5)),'sand',.85); paint(m&(f<.14),'red'); paint(m&(f<.06),'gold'); [paint((e>p)&(e<p+.16),c) for p,c in ((3.55,'sand'),(3.85,'wine'),(4.1,'gold'),(.35,'sand'),(.62,'wine'))]
    import cv2; g=cv2.GaussianBlur(q.normal(0,1,(k,n)).astype(np.float32),(0,0),34); g/=g.std(); im=im*(1+.10*g[...,None])*(1+.07*q.normal(0,1,(k,1,1)))+.012*np.clip(g,0,2)[...,None]; gr=im.mean(-1,keepdims=True); im=np.clip((im*.70+gr*.30)*.80+np.array([.150,.085,.055])*.20,0,1)
    I=bpy.data.images.new('rug',n,k,float_buffer=True); I.pixels.foreach_set(np.dstack([im,np.ones((k,n),np.float32)]).astype(np.float32).ravel()); m=plain('rug',(1,1,1),.95,.08); N,L,b_=room.nodes(m); t=N.new('ShaderNodeTexImage'); t.image=I; L.new(t.outputs[0],b_.inputs['Base Color']); x0,x1,y0,y1=-3.55,3.55,-6.25,-.92; o=mesh('rug',[(x0,y0,.0006),(x1,y0,.0006),(x1,y1,.0006),(x0,y1,.0006)],[(0,1,2,3)],m); uv=o.data.uv_layers.new(); [setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]
def oldtree():
    bark=mat('obark',(.175,.135,.095),.9,.2,noise=9,var=.62,bump=1.6); N=bark.node_tree.nodes; bark.node_tree.links; cut=plain('cut',(.36,.27,.17),.8,.15); post=mat('prop',(.21,.165,.125),.9,.2,noise=5,var=.5,bump=.5); V=[];F=[]; tips=[]
    def lump(P,k=14,rough=.10,end=True,seed=0):
        "a limb with knots and hollows"
        q=np.random.default_rng(seed); f=q.uniform(0,6.28,6); up=None; o=len(V); n=len(P)
        for i,p in enumerate(P):
            c=Vector(p[:3]); d=(Vector(P[min(i+1,n-1)][:3])-Vector(P[max(i-1,0)][:3])).normalized(); u=(up-d*up.dot(d)).normalized() if up else d.orthogonal().normalized(); up=u; v=d.cross(u); t=i/max(n-1,1)
            for j in range(k):
                a=2*math.pi*j/k; g=1+rough*(math.sin(2*a+f[0]+3*t)+.7*math.sin(3*a-f[1]+7*t)+.5*math.sin(a*5+f[2]+11*t))+rough*1.3*max(0,math.sin(t*17+f[3]))**6*math.cos(a-f[4]); V.append(tuple(c+(u*math.cos(a)+v*math.sin(a))*p[3]*g))
        for i in range(n-1):
            for j in range(k): F.append((o+i*k+j,o+i*k+(j+1)%k,o+(i+1)*k+(j+1)%k,o+(i+1)*k+j))
        if end: mesh('sawn',[Vector(V[o+(n-1)*k+j]) for j in range(k)],[tuple(range(k))],cut)
    Y=2.75; wide=1.0 if PX<1.5 else 1.14; at=lambda x,y,z,r: (x*wide,Y+y,z*1.06,r*1.05)
    L=dict(
      bole=[at(.05,.10,-.75,.30),at(-.02,.05,-.30,.27),at(-.16,.0,.12,.25),at(-.30,-.02,.50,.27),at(-.44,.0,.78,.25),at(-.60,.02,.93,.21)],
      great=[at(-.42,.0,.66,.20),at(-.80,.04,.80,.165),at(-1.14,.02,1.02,.145),at(-1.34,-.08,1.42,.130),at(-1.62,-.12,1.80,.118),at(-2.12,-.06,2.06,.108),at(-2.46,.02,2.58,.100),at(-2.36,.06,2.98,.080),at(-2.52,.05,3.45,.06)],
      stub=[at(-.42,-.10,.74,.115),at(-.56,-.24,1.08,.098),at(-.66,-.30,1.36,.090),at(-.84,-.36,1.58,.088),at(-.93,-.38,1.67,.092)],
      stem=[at(-.26,.02,.62,.15),at(-.19,.02,.98,.108),at(-.14,.0,1.45,.092),at(-.04,-.02,1.95,.086),at(-.07,.0,2.50,.088),at(-.10,.02,3.1,.075),at(-.02,.04,3.9,.055)],
      flat=[at(-.36,.04,.76,.16),at(-.24,.0,1.02,.120),at(.04,-.04,1.19,.108),at(.38,-.08,1.21,.100),at(.72,-.12,1.13,.098),at(.90,-.13,1.08,.092)],
      reach=[at(-.12,-.02,1.26,.075),at(.34,-.04,1.42,.060),at(.80,-.05,1.44,.050),at(1.24,-.08,1.34,.040),at(1.62,-.10,1.26,.030),at(2.05,-.16,1.40,.018)],
      root=[at(.0,.05,.10,.17),at(.34,-.05,-.12,.13),at(.72,-.12,-.42,.10),at(1.05,-.15,-.70,.08)])
    for i,(k,P) in enumerate(L.items()): lump(smooth(P,7),16,.19 if k=='bole' else .13 if k=='great' else .085,end=k in ('stub','flat'),seed=i+3)
    thin=[('great',4,[(.30,-.05,.36),(.56,-.02,.74),(.66,.05,1.25)],.050),('great',3,[(-.42,-.12,.02),(-.78,-.16,.16),(-1.10,-.2,.42)],.034),('great',6,[(-.30,-.1,.20),(-.62,-.15,.52)],.040),('great',2,[(-.30,-.14,.30),(-.38,-.2,.62)],.026),('stem',4,[(-.34,.0,.44),(-.60,.06,.92),(-.66,.1,1.5)],.042),('stem',3,[(.36,.04,.40),(.62,.05,.86),(.70,.0,1.5)],.040),('reach',2,[(.12,.0,.42),(-.02,.05,.86),(.08,.1,1.45)],.036),('reach',3,[(.34,-.05,.36),(.72,-.08,.60)],.024),('reach',1,[(.26,-.10,.26),(.52,-.16,.66)],.026),('stem',2,[(-.22,-.08,.26),(-.48,-.15,.44)],.022)]
    for i,(k,j,D,r) in enumerate(thin):
        b=np.array(L[k][j][:3]); P=[(*b,r)]+[(*(b+np.array(d)),r*(1-.55*(h+1)/len(D))) for h,d in enumerate(D)]; P=smooth(P,6); lump(P,8,.06,False,seed=40+i); tips+=[(Vector(p[:3]),Vector(P[-1][:3])-Vector(P[-3][:3])) for p in P[6:]]
        for h in range(5): p=P[R.integers(6,len(P))]; d=np.array([R.normal(0,1),R.normal(0,.7),R.uniform(-.1,.9)]); d/=np.linalg.norm(d); T=smooth([(*p[:3],.014),(*(np.array(p[:3])+d*.22),.010),(*(np.array(p[:3])+d*.42+[0,0,-.03]),.005)],4); lump(T,5,.02,False,seed=80+h); tips+=[(Vector(t[:3]),Vector(d)) for t in T[4:]]
    tips+=[(Vector(p[:3]),Vector((1,0,.2))) for p in smooth(L['reach'],4)[13:]]+[(Vector(p[:3]),Vector((0,0,1))) for p in smooth(L['stem'],4)[18:]]+[(Vector(p[:3]),Vector((-.3,0,1))) for p in smooth(L['great'],4)[24:]]
    mesh('oldtree',V,F,bark,True)
    # two props carry the bole
    for x,y,z,lx in ((-.72*wide,-.12,.66,-.10),(.12*wide,-.20,.98,.03)): a,f=tube([(x+lx,Y+y-.05,-1.1),(x+lx*.4,Y+y,-.2),(x,Y+y,z)],[.092,.088,.082],14); f=f+[tuple(range(len(a)-14,len(a)))]; mesh('propp',a,f,post,False)
    # big leaves in fans of seven, hanging a little
    lf=flat('biglf',(.42,.54,.10),.66,.20,.5); lf2=flat('biglf2',(.58,.62,.17),.68,.14,.5)
    def fan(n,m,seed):
        q=np.random.default_rng(seed); V=[];F=[]; prof=((.0,.012),(.25,.045),(.5,.095),(.72,.120),(.88,.085),(1.,.0))
        for k,a in enumerate(np.linspace(-2.05,2.05,7)):
            l=.235*(1-.12*abs(a)**1.2/2)*q.uniform(.9,1.08); dr=q.uniform(.25,.55); ca,sa=math.cos(a),math.sin(a); b=len(V)
            for t,w in prof:
                for s in (-1,0,1): x=t*l; y=s*w*l/.235*.62; z=-dr*x*x*3.2+abs(s)*w*.22; V.append((x*ca-y*sa,x*sa+y*ca,z))
            for i in range(5):
                for s in (0,1): F.append((b+i*3+s,b+i*3+s+1,b+i*3+s+4,b+i*3+s+3))
        return mesh(n,V,F,m,True)
    A=[Many(fan('fan%d'%i,(lf,lf2)[i%2],i)) for i in range(4)]
    for p,d in tips:
        for _ in range((2 if R.uniform()<.5 else 1) if p[0]>-.75 else int(R.uniform()<.42)): A[R.integers(4)].at(p+Vector(R.normal(0,.10,3))+Vector((0,-.05,.02)),(R.normal(0,.45),R.normal(-.35,.35),1),R.uniform(.62,1.15))
    [m.done('at'+m.c.name) for m in A]; print('fans',sum(len(m.p) for m in A))
def outside():
    old=garden.tree; T0=(-1.25,3.4,-.95); garden.tree=lambda b,*a,**k: ([],[],[]) if tuple(b)==T0 else old(b,*a,**k); hz=garden.haze; garden.haze=lambda: None; sc0=garden.scatter
    def clear(n,c,p,d,z): k=[i for i,a in enumerate(p) if a[1]>1.75]; return sc0(n,c,[p[i] for i in k],[d[i] for i in k],[z[i] for i in k])   # nothing grows in under the eaves
    garden.scatter=clear; garden.build('summer'); garden.tree=old; garden.haze=hz; garden.scatter=sc0
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('lantern') or (o.name.startswith('oldtree'))]
    # a dark trunk leans across the left window, and thin ones stand further back
    g2=[flat('ml0',(.34,.50,.07),.62,.2),flat('ml1',(.52,.61,.13),.66,.15),flat('ml2',(.20,.36,.05),.5,.22)]; sp=[Many(garden.spray('mls%d'%i,'maple',26,.046,.26,m,.45)) for i,m in enumerate(g2)]; q=np.random.default_rng(77); bb=mat('mlb',(.10,.075,.05),.9,.2,noise=10,var=.4)
    for i,(x,y,h,k) in enumerate(((-4.3,4.4,1.7,2),(-2.9,5.6,1.8,0),(-1.7,4.7,1.25,1),(-.5,6.3,1.7,0),(.75,5.0,1.2,1),(1.9,4.3,1.35,0),(2.6,6.2,1.9,1),(3.9,4.6,1.6,0),(5.0,6.2,1.9,2),(.2,8.4,2.2,2),(-3.6,8.2,2.2,1))):
        V,F,T=old((x,y,-.75+.05*y),h,(q.uniform(-.15,.15),0),1.0,4,.06+.012*h,.38,seed=90+i,up=.30); mesh('mlt',V,F,bb,True)
        for t,_ in T:
            if q.uniform()<.8: sp[k if q.uniform()<.7 else q.integers(3)].at(t+Vector(q.normal(0,.14,3)),(q.normal(0,.35),q.normal(-.1,.35),1),q.uniform(.8,1.35))
    [m.done('at'+m.c.name) for m in sp]
    b=mat('lean',(.075,.058,.045),.9,.2,noise=8,var=.4,bump=.7); a,f=tube(smooth3([(-3.45,3.6,-1.),(-3.12,3.55,.2),(-2.86,3.5,1.3),(-2.62,3.5,2.4),(-2.55,3.5,3.6)]),list(np.linspace(.115,.065,25)),12); mesh('leant',a,f,b,True)
    for x,y,l,r in ((-4.05,4.6,.18,.05),(-3.75,5.1,-.12,.04),(-1.62,5.4,.10,.045),(-1.15,6.0,-.1,.04),(1.35,5.6,.06,.045),(2.5,6.2,-.12,.05),(4.1,5.2,.1,.05)): a,f=tube(smooth3([(x,y,-1),(x+l*.4,y,.8),(x+l*.7,y,2.2),(x+l*1.8,y,4.5)]),list(np.linspace(r,r*.55,19)),8); mesh('thint',a,f,b,True)
def smooth3(P): return [tuple(p[:3]) for p in smooth([(*p,0) for p in P],6)]
def light(night):
    garden.HAZE[:]=[(.86,1.0,.46),.30]
    if not night:
        for m in ('lpaper',): pass
        outs=[m for m in bpy.data.materials]; haze((.86,1.0,.44),.36,near=11,far=25,power=4.4); sky((.90,1.,.86),(.70,.86,.95),5.4); lamp('SUN',(0,0,9),34,(1,.93,.78),.02,at=(.52,-.80,8.05)); warm=(1,.60,.27)
        def area(loc,at,sx,sy,e,c): l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=c; o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=False
        area((0,-.20,1.4),(0,-4,.5),5.8,2.1,95,(.93,1.,.80)); area((-1.2,-8.6,2.3),(0,-2.9,1),3.5,1.6,46,(1,.78,.54)); area((0,-4.8,2.5),(0,-4.8,4),7,3,16,(1,.72,.44))
        for x,y in LAMPS: lamp('POINT',(x*.97,y-.34,.9),13,warm,.15)
        return
    haze((.060,.095,.17),.62,near=9.8,far=24,power=.62); sky((.12,.18,.33),(.030,.060,.16),1.15); warm=(1,.55,.23); g=bpy.data.materials['lpaper'].node_tree.nodes['glow']; g.inputs['To Min'].default_value=.55; g.inputs['To Max'].default_value=.95
    for x,y in LAMPS: lamp('POINT',(x*.97,y-.34,.9),9.,warm,.15)
    lamp('POINT',(SPOT[0],-SPOT[1],.30),12.,warm,.08); lamp('POINT',(0,-6.4,2.3),13.,(1,.64,.36),.5)
    for loc,at,e,c in (((.9,1.75,-.45),(-.5,2.75,1.6),150,1.6),((-1.4,1.8,-.5),(-1.6,2.8,2.4),95,1.4),((2.7,3.2,-.6),(2.6,5.5,2.),120,1.5),((-3.9,3.,-.6),(-3.6,5.5,2.),90,1.5)): lamp('SPOT',loc,e,(1,.76,.50),.10,at,c)
    lamp('SUN',(0,0,9),.06,(.55,.68,1.),.05,at=(.35,-.55,8.1))
def build(): frame(); inside(); outside(); oldtree()
