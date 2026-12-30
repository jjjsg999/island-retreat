import sys,time,math,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy,room
kind=sys.argv[1]; H=int(sys.argv[2]); S=int(sys.argv[3]); out=sys.argv[4]; garden_png=sys.argv[5]
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=S; s.cycles.use_denoising=True; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=5; s.cycles.sample_clamp_indirect=6; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=0.
room.build(); room.branch(); g=room.light(garden_png); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; c.rotation_euler=(math.pi/2,0,0)
if kind=='wide': c.location=(0,-7.0,1.15); c.data.sensor_fit='VERTICAL'; c.data.angle=math.radians(39); s.render.resolution_x,s.render.resolution_y=int(H*2.2),H
if kind=='tall': c.location=(0,-8.4,1.15); c.data.sensor_fit='HORIZONTAL'; c.data.angle=math.radians(21.5); s.render.resolution_x,s.render.resolution_y=int(H*9/21),H
if 'near' in sys.argv: import near; near.camera(c,s,kind,H)   # from beside the futon instead
if kind=='env': c.location=(0,-2.9,1.1); c.data.type='PANO'; c.data.panorama_type='EQUIRECTANGULAR'; s.render.resolution_x,s.render.resolution_y=2*H,H; s.view_settings.view_transform='Raw'; s.view_settings.look='None'; bpy.data.objects['mat'].hide_render=False
if kind!='env': g.visible_camera=('preview' in sys.argv); s.render.film_transparent=not('preview' in sys.argv)
i=s.render.image_settings
if kind=='env': i.file_format='HDR'
elif 'preview' in sys.argv: i.file_format='JPEG'
else: i.file_format='PNG'; i.color_mode='RGBA'; i.color_depth='16'
s.render.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); print('took',time.time()-t)
