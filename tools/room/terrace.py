# terrace.py: a wooden terrace under weeping cherry trees, above a valley with tiled roofs. An original place: everything is grown and built in code. Metres, z up, camera at -y, as in room.py, so that the trainers stand on the same mat.
import bpy, numpy as np, math, os, sys
from mathutils import Vector, Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import garden, room
from garden import mesh, mat, tube, tree, scatter, link
from room import Mesh, wood, plain, lathe, MAT
R=np.random.default_rng(23); garden.R=np.random.default_rng(9)
EDGE=.95                                        # how far the deck goes; on the right its corner is cut off
edge=lambda x: EDGE-max(0,x-2.7)*.95-max(0,-x-4.4)*.5
LAMPS=[(-1.02,.50),(.98,.56),(3.35,-.55)]       # the paper lanterns on the deck
SPOT=(.66,-MAT[1]-.16)                          # where the app puts its own lantern in the evening: x, and how far before the back wall
def flat(n,col,trans=.45,var=.10,rough=.6):
    "thin petals and young leaves: the light comes through them in their own colour"
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.2; i=N.new('ShaderNodeObjectInfo'); mr=N.new('ShaderNodeMix'); mr.data_type='RGBA'; mr.inputs['A'].default_value=(*[c*(1-var) for c in col],1); mr.inputs['B'].default_value=(*[min(.97,c*(1+var)) for c in col],1); L.new(i.outputs['Random'],mr.inputs['Factor']); c=mr.outputs['Result']; L.new(c,b.inputs['Base Color']); t=N.new('ShaderNodeBsdfTranslucent'); L.new(c,t.inputs['Color']); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=trans; L.new(b.outputs[0],mx.inputs[1]); L.new(t.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],N['Material Output'].inputs['Surface']); return m
def blossom(n,count,ball,size,m,heart):
    "a ball of five-petalled flowers"
    V=[];F=[];M=[]
    for _ in range(count):
        d=R.normal(0,1,3); d/=np.linalg.norm(d); p=Vector(d*ball*R.uniform(.45,1)**.5); q=Vector(d+R.normal(0,.35,3)).to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(R.uniform(0,6.28),3,'Z'); s=size*R.uniform(.8,1.2); cup=R.uniform(.15,.5)
        for k in range(5):
            a=k*2*math.pi/5; b=len(V)
            for (u,v) in ((0,.06),(.30,.45),(.34,.80),(.10,1.0),(0,.90),(-.10,1.0),(-.34,.80),(-.30,.45)): x=u*math.cos(a)-v*math.sin(a); y=u*math.sin(a)+v*math.cos(a); V.append(p+q@Vector((x*s,y*s,cup*v*v*s)))
            F.append(tuple(range(b,b+8))); M.append(0)
        b=len(V); V+=[p+q@Vector((math.cos(k*2.094)*.17*s,math.sin(k*2.094)*.17*s,.05*s)) for k in range(3)]; F.append((b,b+1,b+2)); M.append(1)
    o=mesh(n,V,F); o.data.materials.append(m); o.data.materials.append(heart); o.data.polygons.foreach_set('material_index',M); return o
def crown(n,m,count,leaf,r=(1,1,.8),kind='oval',seed=0):
    "the top of a tree far away: lumps of leaves"
    q=np.random.default_rng(seed); P,Fs=garden.leaf_shape(kind); V=[];F=[]; C=[(Vector(q.normal(0,.42,3)),q.uniform(.35,.62)) for _ in range(9)]
    for i in range(count):
        c,s=C[i%9]; d=q.normal(0,1,3); d/=np.linalg.norm(d); p=c+Vector(d*s*q.uniform(.75,1.05)); a=Vector(d+q.normal(0,.5,3)).to_track_quat('Z','Y').to_matrix()@Matrix.Rotation(q.uniform(0,6.28),3,'Z'); b=len(V); V+=[Vector((x[0]*r[0],x[1]*r[1],x[2]*r[2])) for x in ((p+a@Vector(v*leaf*q.uniform(.7,1.3))) for v in P)]; F+=[tuple(j+b for j in f) for f in Fs]
    return mesh(n,V,F,m)
class Many:
    "copies of one thing, put in many places"
    def __init__(s,child): s.c=child; s.p=[];s.n=[];s.s=[]
    def at(s,p,n=(0,0,1),k=1.): s.p.append(tuple(p)); s.n.append(tuple(n)); s.s.append(k)
    def done(s,name):
        if s.p: o=scatter(name,s.c,s.p,s.n,s.s); return o
        s.c.hide_render=True
ground=lambda x,y: (-.95-.42*max(0,y-1.2)**.95 if y<10 else -4.6)+.10*math.sin(x*1.7+y)+(.0 if y<19 else (y-19)*(.375+.05*math.sin(x*.05+1.2)+.045*math.sin(x*.021-.6))+1.6*math.sin(x*.09+y*.05)*min(1,(y-19)/12))
def roofs():
    tile=plain('tile',(.17,.185,.20),.38,.5); N,L,b=room.nodes(tile); g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=2.4; t.inputs['Detail'].default_value=5; L.new(g.outputs['Position'],t.inputs['Vector']); mr=N.new('ShaderNodeMix'); mr.data_type='RGBA'; mr.inputs['A'].default_value=(.10,.11,.12,1); mr.inputs['B'].default_value=(.27,.29,.31,1); L.new(t.outputs[0],mr.inputs['Factor']); L.new(mr.outputs['Result'],b.inputs['Base Color']); wall=plain('rwall',(.60,.52,.40),.9,.1); beam=plain('rbeam',(.09,.055,.04),.6)
    def one(cx,cy,ridge,turn,w,s,pitch=.50):
        M=Matrix.Translation((cx,cy,ridge))@Matrix.Rotation(turn,4,'Z'); tw=.29; th=.25; nu=int(w/tw)*8; nv=int(s/th)
        for side in (-1,1):
            V=[];F=[]
            for j in range(nv):
                for e in (0,1):
                    d=(j+e*1.12)*th; lift=.030*(1-e)*0+.034*e
                    for i in range(nu+1): u=i/8; f=u%1; h=.044*math.exp(-((f-.5)/.20)**2); V.append(M@Vector((-w/2+u*tw,side*d*math.cos(pitch),-d*math.sin(pitch)-.05*(d/s)*(s-d)*.6+h+lift)))
            for j in range(nv):
                a=j*2*(nu+1)
                for i in range(nu): F.append((a+i,a+i+1,a+nu+1+i+1,a+nu+1+i))
            mesh('roof',V,F,tile,True)
        b=Mesh(); b.box(-w/2-.06,w/2+.06,-.11,.11,-.05,.16); b.box(-w/2-.02,w/2+.02,-.15,.15,-.05,.03); o=b.done('ridge',tile,.02); o.matrix_world=M; P=[(-w/2-.12,0,.19),(w/2+.12,0,.19)]; a,f=tube(P,[.085,.085],12); o=mesh('ridgetop',a,f,tile,True); o.matrix_world=M
        b=Mesh(); e=s*math.cos(pitch)-.65; b.box(-w/2+.45,w/2-.45,-e,e,-s*math.sin(pitch)-2.6,-s*math.sin(pitch)*.55); o=b.done('house',wall,0); o.matrix_world=M; b=Mesh(); [b.box(-w/2+.43,-w/2+.49,y-.05,y+.05,-s*math.sin(pitch)-2.6,-.75) for y in np.linspace(-e,e,5)]; [b.box(x-.05,x+.05,-e-.02,-e+.04,-s*math.sin(pitch)-2.6,-.9) for x in np.linspace(-w/2+.45,w/2-.45,7)]; o=b.done('beams',beam,0); o.matrix_world=M
    one(-.9,11.2,.02,.16,8.4,3.3); one(8.2,9.4,-.45,-.34,8.6,3.6); one(3.6,15.5,.75,.10,9.5,3.4); one(-9.5,14.0,.35,-.2,8.,3.4)
def deck():
    hin=wood('hinoki',(.50,.305,.145),(.64,.43,.23),.50,'Y',ring=.9,plank=.075,s=.35); trim=wood('trim',(.40,.24,.12),(.50,.33,.18),.5,'X',plank=.05); under=plain('under',(.02,.015,.01),.9,.1); w=.128; x=-8.; b=Mesh()
    while x<8:
        y=-10.-R.uniform(0,2); e=min(edge(x),edge(x+w))-.085
        while y<e: l=R.uniform(2.2,3.6); y1=min(y+l,e); b.box(x+.0028,x+w-.0028,y+.002,y1-.002,-.03,0); y+=l
        x+=w
    b.done('deck',hin,.0026); Mesh().box(-8,8,-10,EDGE-.12,-.10,-.06).done('under',under,0)
    def strip(a,c,wd,z0,z1,m,n):
        a,c=Vector(a),Vector(c); d=(c-a); l=d.length; o=Mesh().box(0,l,-wd,0,z0,z1).done(n,m,.004); o.location=(a[0],a[1],0); o.rotation_euler=(0,0,math.atan2(d[1],d[0])); return o
    for a,c in (((-4.4,edge(-4.4)),(2.7,edge(2.7))),((2.7,edge(2.7)),(8,edge(8))),((-8,edge(-8)),(-4.4,edge(-4.4)))): strip(a,c,.085,-.16,.004,trim,'rimboard')
    # a low fence of dark twigs between bamboo poles, just past the edge
    twig=mat('twig',(.10,.075,.055),.9,.2,noise=14,var=.45); bam=plain('bamboo',(.22,.16,.085),.4,.45); V=[];F=[]
    for x in np.arange(-8,8,.017):
        y=edge(x)+.34+R.normal(0,.03); h=.03+R.normal(0,.05); o=len(V); a,f=tube([(x,y,-1.3),(x+R.normal(0,.03),y+R.normal(0,.02),-.5),(x+R.normal(0,.05),y+R.normal(0,.03),h)],[.007,.006,.003],4); V+=a; F+=[tuple(i+o for i in g) for g in f]
    mesh('fence',V,F,twig)
    for z in (-.09,-.42):
        P=[(x,edge(x)+.29,z) for x in (-8,-4.4,0,2.7,8)]; a,f=tube(P,[.021]*5,10); mesh('pole',a,f,bam,True)
    # a low bench along the left edge with cushions
    slate=plain('slate',(.115,.12,.125),.7,.25); Mesh().box(-5.7,-2.55,-.28,.62,.27,.325).done('bench',slate,.008); Mesh().box(-5.62,-2.63,-.21,.55,.0,.27).done('benchu',trim,.006)
    def cushion(p,s,rot,m):
        bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=bpy.context.object; o.scale=s; o.rotation_euler=rot; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); k=o.modifiers.new('b','BEVEL'); k.width=min(s)*.46; k.segments=6; o.modifiers.new('s','SUBSURF').render_levels=2; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); return o
    cl=[plain('cl%d'%i,c,.95,.1) for i,c in enumerate(((.40,.44,.20),(.55,.36,.33),(.36,.33,.33),(.085,.095,.13)))]
    for x,k,r in ((-3.05,0,.1),(-3.42,1,-.12),(-3.80,2,.08)): cushion((x,.38,.52),(.38,.13,.36),(-.30,0,r),cl[k])
    # two floor chairs: a thick seat, and a leaning back of cedar slats
    ced=wood('slat',(.30,.165,.09),(.40,.235,.135),.42,'Z',plank=.06)
    def chair(x,y,turn):
        M=Matrix.Translation((x,y,0))@Matrix.Rotation(turn,4,'Z'); b=Mesh(); b.box(-.37,.37,-.40,.40,.035,.065); [b.box(a-.03,a+.03,-.38,.38,0,.035) for a in (-.3,.3)]; o=b.done('chairbase',ced,.004); o.matrix_world=M; c=cushion((0,0,0),(.70,.72,.15),(0,0,0),cl[3]); c.matrix_world=M@Matrix.Translation((0,.03,.135))
        b=Mesh(); [b.box(a-.017,a+.017,-.011,.011,0,.56+.05*math.cos(a*4.2)) for a in np.linspace(-.33,.33,10)]; b.box(-.35,.35,-.018,.004,.44,.475); b.box(-.35,.35,-.018,.004,.12,.155); o=b.done('chairback',ced,.004); o.matrix_world=M@Matrix.Translation((0,-.37,.05))@Matrix.Rotation(.33,4,'X')
        c=cushion((0,0,0),(.42,.13,.34),(0,0,0),cl[1 if x>0 else 0]); c.matrix_world=M@Matrix.Translation((.02,-.245,.36))@Matrix.Rotation(.33,4,'X')
    chair(3.55,-1.75,.52); chair(-3.75,-1.95,-.42)
    # tea on a small table
    b=Mesh(); b.box(2.10,2.78,-.72,-.22,.215,.250); b.box(2.20,2.68,-.62,-.32,.0,.215); b.done('table',ced,.006); iron=plain('iron',(.035,.035,.038),.45,.5); cup=plain('cup',(.55,.56,.50),.35,.5); lathe('pot',[(0,0),(.055,0),(.082,.03),(.085,.06),(.06,.095),(.03,.102),(.012,.108),(.012,.122),(0,.124)],(2.36,-.44,.25),iron); a,f=tube([(2.36+.075*math.cos(t),-.44,.33+.085*math.sin(t)) for t in np.linspace(.15,3.0,14)],[.0045]*14,8); mesh('handle',a,f,iron,True); a,f=tube([(2.43,-.44,.30),(2.475,-.44,.325),(2.50,-.44,.352)],[.014,.010,.008],8); mesh('spout',a,f,iron,True)
    for x,y in ((2.56,-.38),(2.60,-.55)): lathe('cup',[(0,0),(.022,0),(.032,.02),(.035,.052),(.031,.052),(.027,.02),(0,.008)],(x,y,.25),cup)
    # paper lanterns on the deck
    paper=plain('lpaper',(.90,.84,.70),.9,.1); fr=plain('lframe',(.05,.03,.02),.5)
    for x,y in LAMPS:
        Mesh().box(x-.075,x+.075,y-.075,y+.075,.03,.265).done('lampp',paper,.002); b=Mesh(); b.box(x-.092,x+.092,y-.092,y+.092,0,.02); b.box(x-.084,x+.084,y-.084,y+.084,.262,.274); [b.box(x+a-.006,x+a+.006,y+c-.006,y+c+.006,.0,.274) for a in (-.079,.079) for c in (-.079,.079)]; b.done('lampf',fr,.001)
    # the mat, as in the room
    mt=plain('mat',(.17,.27,.27),.9,.15); N,L,b_=room.nodes(mt); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=420; g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],n.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.001; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b_.inputs['Normal']); Mesh().box(-1.0,1.0,MAT[1]-.36,MAT[1]+.36,0,.007).done('mat',mt,.003); Mesh().box(-.975,.975,MAT[1]-.335,MAT[1]-.329,.0072,.0076).box(-.975,.975,MAT[1]+.329,MAT[1]+.335,.0072,.0076).done('matline',plain('ml',(.55,.60,.52),.9),0)
def cherries(few=1.):
    bark=mat('cbark',(.13,.095,.08),.85,.25,noise=10,var=.45,bump=.8); heart=plain('heart',(.62,.16,.26),.7); PINK=[flat('p0',(.93,.765,.80),.5),flat('p1',(.90,.62,.69),.5),flat('p2',(.95,.86,.865),.5)]
    B=[Many(blossom('bl%d%d'%(i,j),11+3*j,.055+.012*j,.0185,PINK[i],heart)) for i in range(3) for j in range(2)]; young=Many(garden.spray('young','oval',7,.022,.07,flat('yl',(.40,.36,.12),.5),.6)); V=[];F=[]
    def put(p,k=1.,shade=None):
        i=(R.choice([0,0,0,1,2,2]) if shade is None else R.choice([shade,shade,0]))*2+R.integers(2); B[i].at(p,R.normal(0,1,3)+np.array([0,0,.4]),k*R.uniform(.8,1.25))
        if R.uniform()<.035: young.at(Vector(p)+Vector(R.normal(0,.04,3)),R.normal(0,1,3),R.uniform(.7,1.2))
    def add(a,f): o=len(V); V.extend(a); F.extend([tuple(i+o for i in g) for g in f])
    def string(p,d,l,shade=None):   # a hanging twig, with flowers all the way down
        n=max(5,int(l/.09)); P=[Vector(p)]; d=Vector(d).normalized()
        for i in range(n): d=(d*.80+Vector((0,0,-.24))+Vector(R.normal(0,.055,3))).normalized(); P.append(P[-1]+d*(l/n))
        add(*tube(P,[.0055*(1-i/(n+3)) for i in range(n+1)],4))
        for i in range(1,n+1):
            for _ in range(2 if R.uniform()<.55*few else 1): put(P[i]+Vector(R.normal(0,.030,3)),.80 if i<n-2 else .62,shade)
    def limb(P0,d,l,r,sag,lev,shade):   # a branch that goes out, sinks, and carries smaller ones
        n=11; P=[Vector(P0)]; d=Vector(d).normalized(); rr=[r]
        for i in range(n): d=(d+Vector(R.normal(0,.13,3))+Vector((0,0,-sag*(i/n)))).normalized(); P.append(P[-1]+d*(l/n)); rr.append(r*(1-.78*(i+1)/n))
        add(*tube(P,rr,9 if lev==0 else 6))
        if lev<2:
            for i in range(3,n+1,1 if lev else 1):
                if R.uniform()<(.80 if lev==0 else .55): s=Vector((R.normal(0,1),R.normal(0,1),R.uniform(-.1,.55))).normalized(); limb(P[i],(d*.45+s*.9),l*R.uniform(.26,.44),rr[i]*.52,sag*1.1,lev+1,shade)
        for i in range(4 if lev==0 else 1,n+1):
            for _ in range((1,2,3)[lev]): put(P[i]+Vector(R.normal(0,.045+.018*lev,3)),R.uniform(.8,1.15),shade)
            if R.uniform()<(.30,.26,.13)[lev]*few: string(P[i],(d[0],d[1],.1),R.uniform(.35,1.25)*(1 if P[i][2]>2.6 else .45),shade)
    # the old tree behind the deck
    b=Vector((1.78,3.0,-1.5)); T=[b,b+Vector((.05,0,.8)),b+Vector((-.03,.03,1.7)),b+Vector((-.16,.02,2.5)),b+Vector((-.10,.05,3.2)),b+Vector((.06,0,3.9)),b+Vector((.10,.1,4.7))]; add(*tube(T,[.24,.20,.175,.165,.135,.10,.06],14))
    for i,(k,d,l,r,sag) in enumerate(((3,(-1,.1,.42),3.1,.095,.17),(3,(1,-.25,.40),2.7,.085,.17),(4,(-.75,-.65,.55),2.7,.075,.18),(4,(.7,.55,.62),2.5,.07,.16),(5,(-.55,.5,.75),2.3,.06,.16),(5,(.65,-.45,.8),2.2,.055,.18),(6,(-.35,-.2,.9),1.9,.05,.2),(6,(.3,.3,.9),1.7,.045,.2),(5,(-.95,-.15,.5),2.6,.055,.2))): limb(T[k],d,l,r,sag,0,None)
    # a second one, to the right of the picture, whose branches come over the deck
    for p,d,l,r in (((6.4,1.3,3.1),(-1,-.10,.20),3.7,.085),((6.2,.4,3.5),(-1,-.25,.18),3.3,.07),((6.5,2.2,2.5),(-1,.1,.14),2.9,.07)): limb(p,d,l,r,.13,0,1)
    # branches high over the left of the deck: they are above the picture, and give the boards their moving shade
    for p,d,l,r in (((-5.2,.9,4.45),(1,-.22,.06),4.2,.07),((-5.0,.2,4.75),(1,-.50,.06),4.0,.06)): limb(p,d,l,r,.07,0,0)
    # and a third to the left, further back, paler
    b=Vector((-4.9,5.2,-2.4)); T=[b,b+Vector((.1,0,1.6)),b+Vector((.0,.0,2.9)),b+Vector((.12,.0,4.0)),b+Vector((.0,.0,5.2))]; add(*tube(T,[.20,.17,.14,.10,.06],10))
    for k,d,l,r in ((2,(-1,-.1,.5),2.6,.08),(2,(1,-.2,.5),2.6,.08),(3,(-.6,-.6,.7),2.3,.06),(3,(.7,.2,.7),2.4,.06),(4,(.2,-.3,1),1.9,.05),(4,(-.4,.2,.9),1.8,.05)): limb(T[k],d,l,r,.17,0,2)
    mesh('cherrywood',V,F,bark,True); [m.done('at'+m.c.name) for m in B]; young.done('atyoung'); print('flower balls',sum(len(m.p) for m in B),flush=True)
    # petals on the boards
    pt=Many(mesh('petal',[Vector((u*.013,v*.013,.003*v)) for u,v in ((0,.0),(.42,.45),(.45,.85),(.10,1.0),(0,.88),(-.10,1.0),(-.45,.85),(-.42,.45))],[tuple(range(8))],PINK[2]))
    for _ in range(520):
        x=R.normal(1.6,2.4) if R.uniform()<.75 else R.uniform(-6,6); y=EDGE-abs(R.normal(0,2.3)); 
        if y<edge(x)-.03 and not (abs(x)<1.05 and abs(y-MAT[1])<.42 and R.uniform()<.93): pt.at((x,y,.004 if abs(x)>1 or abs(y-MAT[1])>.36 else .011),(R.normal(0,.12),R.normal(0,.12),1),R.uniform(.8,1.25))
    pt.done('atpetal')
def woods():
    green=[flat('g0',(.26,.38,.07),.45,.22),flat('g1',(.40,.45,.09),.5,.18),flat('g2',(.15,.25,.06),.35,.25),flat('g3',(.060,.125,.050),.22,.25),flat('g4',(.30,.24,.13),.3,.2),flat('g5',(.80,.62,.68),.4,.10),flat('g6',(.86,.79,.80),.4,.08)]
    C=[Many(crown('cr%d'%i,m,1500,.085,(1,1,.85),seed=i)) for i,m in enumerate(green)]; ced=Many(crown('cedar',green[3],1500,.06,(.42,.42,1.9),seed=30)); soil=mat('soil',(.10,.12,.045),.95,.1,noise=2,var=.5)
    nx,ny=100,90; xs=np.linspace(-1,1,nx); ys=np.r_[np.linspace(1.3,19,40),np.linspace(20,95,ny-40)]; V=[(x*(14+y*1.1),y,ground(x*(14+y*1.1),y)) for y in ys for x in xs]; F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]; mesh('land',V,F,soil,True)
    for _ in range(4300):
        y=19+76*R.uniform()**.80; x=R.uniform(-1,1)*(12+y*.95); z=ground(x,y); s=R.uniform(1.0,2.1)*(1+.006*y)
        if R.uniform()<.12+.10*math.sin(x*.12+2): ced.at((x,y,z+s*1.5),(R.normal(0,.03),R.normal(0,.03),1),s*1.05); continue
        i=R.choice(7,p=(.25,.19,.20,.07,.13,.09,.07)); C[i].at((x,y,z+s*.75),(R.normal(0,.15),R.normal(0,.15),1),s)
    # close by: cedars and young maples on the left, shrubs under the deck
    cbk=mat('cedarbark',(.12,.07,.045),.9,.2,noise=10,var=.4); cV=[];cF=[]; ndl=Many(garden.spray('ndl','oval',46,.020,.17,green[3],.9))
    def cedar(x,y,z,h):
        o=len(cV); a,f=tube([(x,y,z+h*k/8) for k in range(9)],[.030*h*(1-k/8.6) for k in range(9)],9); cV.extend(a); cF.extend([tuple(i+o for i in g) for g in f])
        for k in range(int(h*17)):
            t=.12+.86*(k/(h*17))**.9; a0=R.uniform(0,6.28); l=(1-t)**.72*h*.27*R.uniform(.75,1.15)+.10; P=[Vector((x,y,z+h*t))]; d=Vector((math.cos(a0),math.sin(a0),-.12))
            for i in range(6): d=(d+Vector((0,0,-.10+.045*i))+Vector(R.normal(0,.05,3))).normalized(); P.append(P[-1]+d*l/6)
            o=len(cV); a,f=tube(P,[.012*(1-i/8) for i in range(7)],4); cV.extend(a); cF.extend([tuple(i+o for i in g) for g in f])
            for i in range(1,7):
                for _ in range(3 if i>2 else 1): ndl.at(P[i]+Vector(R.normal(0,.06+.03*i*l,3))+Vector((0,0,-.05)),(d[0]*.4+R.normal(0,.3),d[1]*.4+R.normal(0,.3),.8),R.uniform(.8,1.5))
    for x,y,s in ((-7.6,4.8,2.6),(-6.3,8.2,2.9),(-9.2,7.2,3.0),(-8.6,3.0,2.3),(9.6,6.8,2.4),(11.5,9.5,2.8)): cedar(x,y,ground(x,y)-.1,s*3.1)
    ndl.done('atndl'); mesh('cedarwood',cV,cF,cbk,True)
    for _ in range(170):
        x=R.uniform(-9,9); y=R.uniform(1.75,8.5); s=R.uniform(.22,.50); C[R.choice((0,1,2,4),p=(.3,.25,.25,.2))].at((x,y,ground(x,y)+s*.45),(0,0,1),s)
    [m.done('at'+m.c.name) for m in C+[ced]]
    mp=flat('ymaple',(.50,.50,.10),.55,.16); sp=Many(garden.spray('ymsp','maple',20,.045,.24,mp)); bk=mat('mbark',(.11,.08,.06),.9,.2,noise=12,var=.4)
    for (x,y,h,sd) in ((-3.3,3.6,1.55,4),(-6.6,3.1,1.9,6),(5.3,4.9,1.6,8)):
        V,F,T=tree((x,y,ground(x,y)-.1),h,(R.uniform(-.1,.1),0),.95,4,.085,.34,seed=sd,up=.35); mesh('ym',V,F,bk,True); [sp.at(t+Vector(R.normal(0,.12,3)),(R.normal(0,.35),R.normal(0,.35),1),R.uniform(.8,1.3)) for t,_ in T]
    sp.done('atym')
def haze(col,k,near=14,far=90,power=1.):
    for m in bpy.data.materials:
        if not m.node_tree or m.name.startswith(('hinoki','trim','slat','lpaper')): continue
        N=m.node_tree.nodes; L=m.node_tree.links; o=N.get('Material Output'); s=o.inputs['Surface'].links
        if not s: continue
        src=s[0].from_socket; cd=N.new('ShaderNodeCameraData'); mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=near; mr.inputs['From Max'].default_value=far; mr.inputs['To Max'].default_value=k; lp=N.new('ShaderNodeLightPath'); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=power; mx=N.new('ShaderNodeMixShader'); L.new(cd.outputs['View Distance'],mr.inputs['Value']); L.new(mr.outputs[0],mu.inputs[0]); L.new(lp.outputs['Is Camera Ray'],mu.inputs[1]); L.new(mu.outputs[0],mx.inputs[0]); L.new(src,mx.inputs[1]); L.new(e.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs['Surface'])
def sky(low,high,power):
    s=bpy.context.scene; w=bpy.data.worlds.new('sky'); s.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; b=N['Background']; g=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Generated'],sx.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=.02; mr.inputs['From Max'].default_value=.62; L.new(sx.outputs[2],mr.inputs['Value']); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['A'].default_value=(*low,1); mx.inputs['B'].default_value=(*high,1); L.new(mr.outputs[0],mx.inputs['Factor']); L.new(mx.outputs['Result'],b.inputs[0]); b.inputs[1].default_value=power
def lamp(kind,loc,e,c,size=.05,at=None,cone=1.2):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=c; o=link(bpy.data.objects.new('l',l)); o.location=loc
    if kind=='SPOT': l.spot_size=cone; l.spot_blend=.9
    if kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    if at is not None: o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False; o.visible_glossy=False; return o
def light(night):
    if not night:
        haze((.70,.82,.95),.26,power=1.); sky((.80,.90,1.),(.10,.33,.92),1.0); lamp('SUN',(0,0,9),9.,(1,.925,.79),.010,at=(.56,-.58,8.10)); return
    haze((.050,.085,.19),.72,power=.55); sky((.115,.165,.36),(.018,.040,.135),.42); warm=(1,.56,.24)
    p=bpy.data.materials['lpaper'].node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(1,.52,.20,1); p.inputs['Emission Strength'].default_value=2.6
    for x,y in LAMPS: lamp('POINT',(x,y,.36),5.,warm,.07); lamp('POINT',(x,y-.17,.16),1.6,warm,.05)
    lamp('POINT',(SPOT[0],-SPOT[1],.30),11.,warm,.08)                       # the app's own lantern stands here
    for loc,at,e,cone in (((1.0,2.0,-.75),(1.6,3.0,3.2),230,1.5),((2.9,2.1,-.75),(2.4,3.1,3.4),170,1.4),((-3.8,3.9,-1.5),(-4.8,5.2,3),190,1.3),((4.6,.6,-.7),(4.6,.7,3.4),75,1.5)): lamp('SPOT',loc,e,(1,.74,.52),.10,at,cone)
    lamp('SUN',(0,0,9),.045,(.55,.68,1.),.05,at=(-.35,-.55,8.1))              # a little moonlight
def build(few=1.): deck(); roofs(); woods(); cherries(few)
