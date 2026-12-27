"""Full quality, in layers, so that the page can move them. Called by scene.py with full=DIR. Every piece is a file in DIR; a piece that is there is not made again.
CAM-plate.exr   everything but the near palms (their shade and mirror image stay)      CAM-palms.exr  the near palms alone, with how much they cover
CAM-map.exr     red: metres from the eye, green: what it is (KINDS), blue: foam        pier: CAM-lamps.exr  the light of the pier's lamps alone, to be added
posts: STEPS_ALL=done|half|todo makes every post alike and the plate is called CAM-plate-done.exr ...; compose.py takes each post from the plate it needs."""
from common import *
KINDS = dict(sand=1, sea=2, swash=3, car=4, palms=5, other=6)
TILES, LAP = 8, .004      # the circle is made in upright pieces that overlap a little: the whole of it at once needs more than 8 GB when the noise is smoothed
def round_(s, cam, out, spp):
    """the whole circle: CAM-upper (everything above 35 degrees down), CAM-lower (what lies at one's feet, half as fine), CAM-map; for the posts and the pier's lamps only the part of the circle where they stand"""
    cam = cam.split('-')[0]; os.makedirs(out, exist_ok=True); st = os.environ.get('STEPS_ALL', ''); obs = [o for o in bpy.data.objects if o.type in ('MESH', 'LIGHT')]; r = s.render; cut = 25/120
    def top(o):
        while o.parent: o = o.parent
        return o.name.split('.')[0]
    def shot(name, n, b=None, pct=100, crop=False):
        f = f'{out}/{cam}-{name}.exr'
        if os.path.exists(f): return
        t = time.time(); s.cycles.samples = n; r.resolution_percentage = pct; r.use_border = b is not None; r.use_crop_to_border = crop
        if b: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b
        r.filepath = f'{out}/part.exr'; bpy.ops.render.render(write_still=True); os.replace(f'{out}/part.exr', f); print('piece', cam, name, round(time.time()-t), 's', flush=True)
    lamps = [o for o in obs if top(o) == 'pier' and o.name.split('.')[0] in ('lflame', 'lamp')] if cam == 'pier' else []
    for o in lamps: o.hide_render = True
    if st in ('done', 'half'): return shot('upper-'+st, spp, (.45, .64, cut, .56))
    for i in range(TILES): shot(f'upper{i}', spp, (max(0, i/TILES-LAP), min(1, (i+1)/TILES+LAP), cut, 1), crop=True)
    shot('lower', max(16, spp//2), (0, 1, 0, cut+.02), 50); tell(s, obs, top, lambda: shot('map', 8, None, 25))
    if lamps: dark(s, obs, lamps); shot('lamps', spp, (.44, .625, cut, .62))
def run(s, cam, out, spp):
    if ROUND: return round_(s, cam, out, spp)
    os.makedirs(out, exist_ok=True); C = s.collection; eye_ = s.camera.location; st = os.environ.get('STEPS_ALL', ''); obs = [o for o in bpy.data.objects if o.type in ('MESH', 'LIGHT')]
    def top(o):
        while o.parent: o = o.parent
        return o.name.split('.')[0]
    near = [o for o in obs if o.name[0] == 'p' and o.name[1:].isdigit() and (o.location-eye_).length < 32]
    from bpy_extras.object_utils import world_to_camera_view as see
    from mathutils import Vector
    def around(lst, m=.03):
        q = [see(s, s.camera, o.matrix_world@Vector(c)) for o in lst for c in o.bound_box]; q = [p for p in q if p.z > 0]
        if not q: return None
        x0, x1, y0, y1 = [min(1, max(0, v)) for v in (min(p.x for p in q)-m, max(p.x for p in q)+m, min(p.y for p in q)-m, max(p.y for p in q)+m)]; return (x0, x1, y0, y1) if x1-x0 > .01 and y1-y0 > .01 else None
    def shot(name, n, border=None):
        f = f'{out}/{cam}-{name}.exr'
        if os.path.exists(f): return
        t = time.time(); s.cycles.samples = n; r = s.render; r.use_border = border is not None; r.use_crop_to_border = False
        if border: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border
        r.filepath = f'{out}/part.exr'; bpy.ops.render.render(write_still=True); os.replace(f'{out}/part.exr', f); print('piece', cam, name, round(time.time()-t), 's', border or '', flush=True)
    bpy.context.view_layer.update(); lampset = [o for o in obs if top(o) == 'pier' and o.name.split('.')[0] in ('lflame', 'lamp')] if cam.startswith('pier') else []
    for o in near: o.visible_camera = False
    for o in lampset: o.hide_render = True
    region = (.18, .88, 0, .66) if cam == 'posts-wide' else (0, 1, .28, .72); part = st in ('done', 'half')
    shot('plate'+('-'+st if cam.startswith('posts') else ''), spp, region if part else None)
    if part: return
    b = around(near)
    if near and b:
        for o in near: o.visible_camera = True
        rest = [o for o in obs if o not in near and o.type == 'MESH']
        for o in rest: o.is_holdout = True
        shot('palms', spp, b)
        for o in rest: o.is_holdout = False
        for o in near: o.visible_camera = False
    tell(s, obs, top, lambda: shot('map', 8))
    if lampset: dark(s, obs, lampset); shot('lamps', spp)
def tell(s, obs, top, go):
    """what is where: one material for all that only tells distance, kind and foam"""
    for o in obs: k = o.name.split('.')[0]; o.pass_index = KINDS.get(k, KINDS['car'] if top(o) == 'car' else KINDS['palms'] if k[0] == 'p' and k[1:].isdigit() else KINDS['other'])
    m = bpy.data.materials.new('tell'); m.use_nodes = True; n = N(m); n.out(n('ShaderNodeEmission', Color=n('ShaderNodeCombineColor', Red=n('ShaderNodeCameraData').outputs['View Distance'], Green=n('ShaderNodeObjectInfo').outputs['Object Index'], Blue=n.attr('foam')).outputs[0]).outputs[0]); m.cycles.emission_sampling = 'NONE'
    vl = s.view_layers[0]; vl.material_override = m; dof = s.camera.data.dof.use_dof; s.camera.data.dof.use_dof = False; s.cycles.use_denoising = False; s.cycles.sample_clamp_direct = 0; go(); s.cycles.sample_clamp_direct = 40; s.cycles.use_denoising = True; s.camera.data.dof.use_dof = dof; vl.material_override = None
def dark(s, obs, lampset):
    """nothing shines but the pier's lamps"""
    for o in obs: o.hide_render = o.hide_render or (o.type == 'LIGHT' and o not in lampset) or o.name.split('.')[0] in ('lampbar', 'lightbody', 'behind', 'lflame')
    for o in lampset: o.hide_render = False
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0
    for q in bpy.data.materials:
        if q.name.split('.')[0] == 'flame' or not q.node_tree: continue
        for d in q.node_tree.nodes:
            for i in d.inputs:
                if (d.type == 'EMISSION' and i.name == 'Strength') or i.name == 'Emission Strength':
                    for l in list(i.links): q.node_tree.links.remove(l)
                    i.default_value = 0
