"""Beachview, all five places. python scene.py WORKDIR cam(home|about|pier|posts|kiosk, each -wide or -phone) percent samples [dense=1] [part] [border=x0,x1,y0,y1] [tag=name]
part: all (default) | nocar | caronly (a grey yard for judging the car alone, with view=azimuth,elevation,distance)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import sky, beach, palms, car, props
W, CAM, PCT, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); O = dict(a.split('=', 1) for a in sys.argv[5:] if '=' in a); PART = ([a for a in sys.argv[5:] if '=' not in a]+['all'])[0]
T0 = time.time(); s = reset(int(O.get('threads', 2))); dense = float(O.get('dense', 1)); C = s.collection
ENV = f'{W}/env_{HOUR:.2f}.exr'
if not os.path.exists(ENV): sky.env(ENV)
w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; n = N(w); im = bpy.data.images.load(ENV); im.colorspace_settings.name = 'Non-Color'
v = n('ShaderNodeMapping', Vector=n('ShaderNodeTexCoord').outputs['Generated'], Rotation=(0, 0, -math.pi/2)); n.nodes['Background'].inputs[1].default_value = 1.; n.links.new(n('ShaderNodeTexEnvironment', dict(image=im), Vector=v.outputs[0]).outputs[0], n.nodes['Background'].inputs[0])
l = bpy.data.lights.new('sun', 'SUN'); l.angle = 2*SUN_R; l.energy = 2.0*float(np.interp(HOUR, [0, .22, .48, .74, 1], [1, .95, .62, .22, 0])); l.color = (1, .47-.12*HOUR, .20); lo = bpy.data.objects.new('sun', l); C.objects.link(lo)
from mathutils import Vector; lo.rotation_euler = Vector(SUN).to_track_quat('Z', 'Y').to_euler(); lo.visible_glossy = False
l2 = l.copy(); l2.energy = float(O.get('road', .5*float(np.interp(HOUR, [0, .22, .48, .74, 1], [1, .62, .6, .3, 0])))); l2.color = (1, .36, .12); l2.use_shadow = True; road = bpy.data.objects.new('road', l2); C.objects.link(road); road.rotation_euler = lo.rotation_euler; road.visible_diffuse = False; road.visible_transmission = False
if PART == 'caronly':
    road.hide_render = True; rt = car.build((0, 0, 0), 0., door=float(O.get('door', 0)))
    if 'door' in O: props.coat(rt); props.cup(rt)
    m, n, b = pbr('yard', (.30,.23,.18), .8); mesh('yard', [(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)], [(0,1,2,3)], m)
    az, el, d = [float(q) for q in O['view'].split(',')]; az, el = math.radians(az), math.radians(el); cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); C.objects.link(co); s.camera = co; aim = Vector([float(q) for q in O.get('aim', '0,0,.5').split(',')]); p = Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)))*d+aim
    co.location = p; co.rotation_euler = (p-aim).to_track_quat('Z', 'Y').to_euler(); cd.lens = float(O.get('lens', 45)); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, PCT
else:
    beach.sand(CAM, dense); wat = beach.sea(CAM, dense); co = bpy.data.collections.new('road'); co.objects.link(wat[1]); road.light_linking.receiver_collection = co; palms.palms(); palms.grass(); palms.litter(); props.pier(); props.posts(); props.kiosk(); opened = 62. if NAME.startswith('about') else 0.
    if PART != 'nocar':
        g = lambda a, b: float(beach.ground(np.array([beach.CP[0]+beach.SIDE[0]*a+beach.HEAD[0]*b]), np.array([beach.CP[1]+beach.SIDE[1]*a+beach.HEAD[1]*b]))[0]); f, r, le, ri = g(0, 1.30), g(0, -1.46), g(-.8, 0), g(.8, 0)
        rt = car.build((*beach.CP, (f*1.46+r*1.30)/2.76-.026), beach.CY, pitch=math.atan2(f-r, 2.76), roll=math.atan2(ri-le, 1.6), door=opened, sheet=.36 if opened else 1.)
        if opened:
            props.coat(rt); props.cup(rt); [bpy.data.collections['car'].objects.link(q) for q in rt.children if q.name.split('.')[0] in ('cupbody', 'handle')]
    camera(CAM, PCT, 'nodof' not in O)
c = s.cycles; c.samples = SPP; c.adaptive_threshold = .012; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.max_bounces = 8; c.diffuse_bounces = 3; c.glossy_bounces = 5; c.transparent_max_bounces = 24; c.transmission_bounces = 5; c.sample_clamp_indirect = 5; c.sample_clamp_direct = 40
s.render.film_transparent = PART != 'caronly'; s.render.use_persistent_data = False; vl = s.view_layers[0]; vl.use_pass_position = True
if 'border' in O: s.render.use_border = True; s.render.use_crop_to_border = False; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = [float(q) for q in O['border'].split(',')]
for m in bpy.data.materials:      # the haze is a faint glow seen by the camera alone; without this line every triangle of sand would be taken for a lamp (three times the memory, and slower)
    if m.name.split('.')[0] not in ('lamp', 'frost', 'frosthalf', 'within', 'flame'): m.cycles.emission_sampling = 'NONE'
if 'full' in O:
    import layers; print('built', round(time.time()-T0), 's', flush=True); layers.run(s, CAM, O['full'], SPP); sys.exit()
tag = O.get('tag', CAM); print('built', round(time.time()-T0), 's', flush=True); s.render.filepath = f'{W}/{tag}.exr'; bpy.ops.render.render(write_still=True); print('done', round(time.time()-T0), 's')
a = load(f'{W}/{tag}.exr'); h, w = a.shape[:2]
if s.render.film_transparent: a = a[..., :3]+sky.sky(*rays(CAM, w, h))*(1-a[..., 3:4])
png(f'{W}/{tag}.png', grade(a[..., :3], float(O.get('ex', CAMS[CAM]['ex'] if CAM in CAMS else 1.))))
