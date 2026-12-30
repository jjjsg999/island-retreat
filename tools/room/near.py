# near.py: the camera beside the futon, close to the guide who lies there and level with her eyes. The numbers are those of NEAR in public/js/room.js: change both together.
# Everything behind her is a little out of focus, as a lens would show it. ACROSS is how wide the lens is open, in metres.
import math, bpy
NEAR = {'wide': dict(eye=(.072, .497, 4.75), tx=.616, ty=.28, cy=-.04), 'tall': dict(eye=(.068, .470, 4.75), tx=.1886, ty=.44, cy=-.135)}; FACE = 1.42; ACROSS = .016
def camera(c, s, kind, H):
    "c: the camera. The app counts depth towards the viewer from the window, Blender the other way"
    n = NEAR[kind]; x, y, z = n['eye']; c.location = (x, -z, y); d = c.data; d.sensor_fit = 'VERTICAL'; d.angle = 2 * math.atan(n['ty']); d.shift_y = n['cy'] / (2 * n['ty']); s.render.resolution_x, s.render.resolution_y = round(H * n['tx'] / n['ty']), H
    d.clip_start = .3; d.dof.use_dof = True; d.dof.focus_distance = FACE; d.dof.aperture_fstop = d.lens / 1000 / ACROSS
    for o in bpy.data.objects:
        if o.name.split('.')[0] in ('mat', 'mathem'): o.hide_render = True   # the futon lies there
