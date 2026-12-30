# python render_place.py terrace|rest wide|tall|env day|night height samples out.png [mask] [near] : a place, from the very spot where the app's camera stands. With near: from beside the futon, level with the eyes of the guide who lies there. With mask: white where branches may stir, for the wind.
import sys,time,math,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy,importlib
place=importlib.import_module(sys.argv[1]); kind,when,H,S,out=sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]; mask='mask' in sys.argv; t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=S; s.cycles.use_denoising=not mask; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.015; s.cycles.max_bounces=6; s.cycles.use_auto_tile=False; s.cycles.time_limit=840; s.cycles.diffuse_bounces=3; s.cycles.transmission_bounces=4; s.cycles.sample_clamp_indirect=5; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.0 if when=='day' else .35
place.build(); place.light(when=='night'); print('built',round(time.time()-t),flush=True); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.rotation_euler=(math.pi/2,0,0)
if kind=='wide': c.location=(0,-7.0,1.15); c.data.sensor_fit='VERTICAL'; c.data.angle=math.radians(39); s.render.resolution_x,s.render.resolution_y=int(H*2.2),H
if kind=='tall': c.location=(0,-8.4,1.15); c.data.sensor_fit='HORIZONTAL'; c.data.angle=math.radians(21.5); s.render.resolution_x,s.render.resolution_y=int(H*9/21),H
if 'near' in sys.argv: import near; near.camera(c,s,kind,H)   # from beside the futon instead
if kind=='env': c.location=(0,-2.9,1.1); c.data.type='PANO'; c.data.panorama_type='EQUIRECTANGULAR'; s.render.resolution_x,s.render.resolution_y=2*H,H; s.view_settings.view_transform='Raw'; s.view_settings.look='None'
if mask:
    s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; stir=('p0','p1','p2','heart','yl','ymaple','biglf','biglf2','ml0','ml1','ml2','leafa','leafb','leafc','leafd')
    for m in bpy.data.materials:
        if not m.node_tree: continue
        N=m.node_tree.nodes; e=N.new('ShaderNodeEmission'); v=1. if m.name in stir else 0.; e.inputs[0].default_value=(v,v,v,1); m.node_tree.links.new(e.outputs[0],N['Material Output'].inputs['Surface'])
    s.world.node_tree.nodes['Background'].inputs[1].default_value=0
i=s.render.image_settings
if kind=='env': i.file_format='HDR'
elif out.endswith('.jpg'): i.file_format='JPEG'; i.quality=92
else: i.file_format='PNG'; i.color_mode='RGB'; i.color_depth='16'
s.render.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); print('took',round(time.time()-t))
