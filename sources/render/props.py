"""What stands along the beach besides the car: the pier with its lamps (Projects), the marker posts (Roadmap), the closed kiosk (How to get the coin), and on the car the coat and the cup (About us).
Nothing bears a name or a word. PROJECTS and STEPS say how many lamps and posts there are."""
from common import *
from beach import ground
import car as carmod
from mathutils import Vector, Matrix
PROJECTS = 7; STEPS = ['done', 'done', 'half', 'todo', 'todo']
if os.environ.get('STEPS_ALL'): STEPS = [os.environ['STEPS_ALL']]*len(STEPS)
def z0(x, y): return float(ground(np.array([x]), np.array([y]))[0])
def wood(name, axis, light=(.33,.26,.205), dark=(.095,.070,.055), wet=False):
    """old wood without paint, greyed by salt; the grain runs along the axis (0 x, 1 y, 2 z)"""
    m, n, b = pbr(name, rough=.78); sc = [16, 16, 16]; sc[axis] = .9; tc = n('ShaderNodeTexCoord').outputs['Object']; r = n.attr('rnd'); shift = n('ShaderNodeVectorMath', dict(operation='ADD'), i0=tc, i1=n('ShaderNodeCombineXYZ', X=n.math('MULTIPLY', r, 7.), Y=n.math('MULTIPLY', r, 11.), Z=n.math('MULTIPLY', r, 5.)).outputs[0]).outputs[0]
    g = n.noise(1.6, 6, .66, n('ShaderNodeMapping', Vector=shift, Scale=sc).outputs[0], .5); big = n.noise(2.3, 4, .6, tc); c = n.mix(n.step(.30, .72, g), dark, light); c = n.mix(1., c, n('ShaderNodeCombineColor', Red=n.lerp(r, .62, 1.15), Green=n.lerp(r, .62, 1.12), Blue=n.lerp(r, .64, 1.08)).outputs[0], 'MULTIPLY'); c = n.mix(n.math('MULTIPLY', n.step(.5, .75, big), .35), c, dark)
    if wet: z = n('ShaderNodeSeparateXYZ', Vector=n('ShaderNodeNewGeometry').outputs['Position']).outputs[2]; w = n.step(.62, .25, n.math('ADD', z, n.math('MULTIPLY', big, .2))); c = n.mix(w, c, (.022,.024,.018)); n.put(b.inputs['Roughness'], n.lerp(w, .78, .28))
    n.put(b.inputs['Base Color'], c); n.put(b.inputs['Normal'], n.bump(g, .006, .7)); n.out(n.haze(b.outputs[0])); return m
def boxes(name, items, m, parent=None):
    """many boards in one mesh: (middle, size, turn matrix or None)"""
    c = np.array([(a, b, d) for a in (-.5, .5) for b in (-.5, .5) for d in (-.5, .5)]); f = np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); V, Fc, Rn = [], [], []; r = np.random.default_rng(len(items))
    for i, (p, s, rot) in enumerate(items): v = c*np.array(s); v = v@np.array(rot).T if rot is not None else v; V.append(v+np.array(p)); Fc.append(f+8*i); Rn.append(np.full(8, r.random()))
    o = mesh(name, np.concatenate(V), np.concatenate(Fc), m, smooth_=False, attrs=dict(rnd=np.concatenate(Rn)), parent=parent); b = o.modifiers.new('b', 'BEVEL'); b.width = .006; b.segments = 2; b.limit_method = 'ANGLE'; return o
def turn(x=0, y=0, z=0): return np.array(Matrix.Rotation(z, 3, 'Z')@Matrix.Rotation(y, 3, 'Y')@Matrix.Rotation(x, 3, 'X'))
def frame(name, x, y, z, yaw): o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, 0, yaw); return o
def metals():
    a, n, b = pbr('brass', (.40,.25,.10), .38, 1.); n.put(b.inputs['Base Color'], n.mix(n.noise(18, 5, .6), (.10,.085,.06), (.52,.34,.14))); d, _, _ = pbr('iron', (.03,.028,.030), .55, .6); g = bpy.data.materials.new('lampglass'); g.use_nodes = True; n = N(g); fr = n('ShaderNodeFresnel', IOR=1.5); n.out(n.shmix(fr.outputs[0], n('ShaderNodeBsdfTransparent', Color=(.92,.90,.86,1)).outputs[0], n('ShaderNodeBsdfGlossy', Roughness=.02).outputs[0])); return a, d, g
def glow(name, k, col=(1,.52,.20)):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = N(m); n.out(n('ShaderNodeEmission', Color=col, Strength=k).outputs[0]); return m
def turned(name, prof, m, at, parent, seg=40): p = np.array(prof, float); a = np.linspace(0, 2*np.pi, seg, endpoint=False); v = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1][:, None], seg, 1)], -1).reshape(-1, 3); o = mesh(name, v, grid_faces(len(p), seg, True), m, parent=parent); o.location = at; return o
def light(at, watt, parent, size=.05, col=(1, .56, .25)):
    l = bpy.data.lights.new('lamp', 'POINT'); l.energy = watt; l.color = col; l.shadow_soft_size = size; o = bpy.data.objects.new('lamp', l); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = at; o.visible_camera = False; return o
def lantern(M, at, parent, k=1.):
    """a storm lamp: foot, glass, wick, hood, handle"""
    brass, iron, glass = M; x, y, z = at; turned('lfoot', [(.0, 0), (.075, 0), (.078, .02), (.06, .045), (.05, .06)], brass, at, parent); turned('lglass', [(.05, .06), (.078, .10), (.085, .15), (.074, .21), (.052, .25)], glass, at, parent); turned('lhood', [(.056, .25), (.082, .262), (.080, .275), (.045, .32), (.030, .335), (.030, .36), (.0, .365)], iron, at, parent)
    if k: turned('lflame', [(.0, .085), (.020, .10), (.026, .135), (.017, .175), (.0, .205)], glow('flame', 13*min(k, 2)), at, parent, 16); light((x, y, z+.14), 26*k, parent, .03)
PIER = dict(at=(-19.8, -19.0), az=-20., length=50.0, wide=2.3, deck=1.02)
def pier():
    x, y = PIER['at']; w, L, dz = PIER['wide'], PIER['length'], PIER['deck']; f = frame('pier', x, y, 0, -math.radians(PIER['az'])); r = np.random.default_rng(31); M = metals(); g0 = z0(x, y); it = []; yy = -2.6; dirv = np.array([math.sin(math.radians(PIER['az'])), math.cos(math.radians(PIER['az']))])
    while yy < L:      # the deck's boards lie across; the first few climb from the sand
        d = r.normal(.150, .010); up = float(np.interp(yy, [-2.6, 0, .2], [g0+.04, dz-.02, dz])); it.append(((r.normal(0, .018), yy, up+r.normal(0, .004)), (w+r.normal(0, .05), d-.014, .042), turn(math.atan2(dz-g0, 2.6) if yy < 0 else r.normal(0, .012), r.normal(0, .006), r.normal(0, .010)))); yy += d
    boxes('deck', it, wood('deckwood', 0), f); it = [((q, L/2, dz-.12), (.10, L, .19), None) for q in (-w/2+.22, 0, w/2-.22)]; boxes('beams', it, wood('beamwood', 1), f); posts, cross, rail = [], [], []
    for i, yy in enumerate(np.arange(.3, L, 3.55)):
        for q in (-1, 1): high = dz+(1.02 if q == 1 else .16); low = -4.; posts.append(((q*(w/2+.06), yy, (high+low)/2), (.17, .17, high-low), turn(r.normal(0, .010), r.normal(0, .010), r.normal(0, .1))))
        cross.append(((0, yy, dz-.30), (w+.35, .09, .17), None)); 
        if i % 2: cross.append(((0, yy+.10, dz-.95), (w+.3, .06, .12), turn(0, .52, 0))); cross.append(((0, yy-.10, dz-.95), (w+.3, .06, .12), turn(0, -.52, 0)))
    for z in (.52, .93): rail.append(((w/2+.06, L/2, dz+z), (.055, L-.5, .10), None))
    boxes('piles', posts, wood('pilewood', 2, wet=True), f); boxes('cross', cross, wood('crosswood', 0, wet=True), f); boxes('rail', rail, wood('railwood', 1), f); mast, arm = [], []
    for i in range(PROJECTS):      # a lamp for each project, on the side the visitor stands on
        yy = .8+i*(L-3)/PROJECTS*1.03; a = -w/2-.06; mast.append(((a, yy, dz+.75), (.115, .115, 2.7), turn(r.normal(0, .014), r.normal(0, .014), .1))); arm.append(((a+.20, yy, dz+2.02), (.58, .06, .07), None)); arm.append(((a+.17, yy, dz+1.86), (.42, .045, .05), turn(0, -.72, 0))); lantern(M, (a+.42, yy, dz+1.60), f, 1.); turned('hook', [(.006, .36), (.006, .40)], M[1], (a+.42, yy, dz+1.60), f, 8)
    boxes('masts', mast, wood('mastwood', 2), f); boxes('arms', arm, wood('armwood', 0), f)
def posts():
    """one post for each step of the way, told apart by shape as well as light: done is a tall post with two white rings and a full lamp; half is as tall, with one ring, its lamp burning low and amber and its cap still off; todo is a short bare stake, cut slantwise, without a lamp"""
    r = np.random.default_rng(41); M = metals(); wd = wood('postwood', 2, wet=True); smoke, n, b = pbr('darkglass', (.16,.15,.19), .10, Transmission_Weight=.0, Coat_Weight=1.); frosted = glow('frost', 4.6); half = glow('frosthalf', 1.5, (1,.20,.035))
    white, n, b = pbr('ring', (.80,.74,.68), .6); n.put(b.inputs['Base Color'], n.mix(n.step(.56, .66, n.noise(14, 7, .7)), (.80,.74,.68), (.24,.18,.14)))
    fresh, n, b = pbr('freshwood', (.86,.68,.50), .7); g = n.noise(9, 5, .6); n.put(b.inputs['Base Color'], n.mix(g, (.95,.78,.60), (.62,.44,.30)))
    for i, st in enumerate(STEPS):
        u = -58.7+i*2.6; s = -3.4+.25*math.sin(i*2.1); x, y = place(u, s); z = z0(x, y); f = frame(f'post{i}', x, y, z, math.radians(40+r.uniform(-8, 8))); f.rotation_euler[0] = r.normal(0, .018); f.rotation_euler[1] = r.normal(0, .018); h = 1.12
        if st == 'todo':
            q = .115; hh = .66; v = [(a*q, b*q, z) for z in (-.5, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; v = [(a, b, c if c < 0 else hh+a*1.15) for a, b, c in v]; o = mesh('stake', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [wd, fresh], index=[0, 1, 0, 0, 0, 0], smooth_=False, attrs=dict(rnd=np.full(8, .75)), parent=f); b = o.modifiers.new('b', 'BEVEL'); b.width = .008; b.segments = 2; continue
        for zz in ((.94, .76) if st == 'done' else (.94,)): boxes('whitering', [((0, 0, zz), (.222, .222, .085), None)], white, f)
        boxes('post', [((0, 0, h/2-.3), (.21, .21, h+.6), None)], wd, f); turned('collar', [(.0, 0), (.128, 0), (.132, .012), (.132, .035), (.110, .045)], M[0], (0, 0, h), f); (turned('cap', [(.112, .425), (.136, .432), (.136, .452), (.085, .492), (.022, .508), (.020, .53), (0, .535)], M[0], (0, 0, h), f) if st == 'done' else None); turned('band', [(.126, -.16), (.150, -.16), (.150, -.13), (.126, -.13)], M[1], (0, 0, h), f)
        for q in range(4): a = q*math.pi/2+.785; turned('bar', [(.006, .04), (.006, .43)], M[0], (.112*math.cos(a), .112*math.sin(a), h), f, 8)
        lo, mi, hi = .045, .235, .425; full = lambda a, b: [(0, a), (.095, a), (.098, a+.008), (.098, b-.008), (.095, b), (0, b)]
        if st == 'done': turned('lightbody', full(lo, hi), frosted, (0, 0, h), f); light((0, 0, h+.17), 30, f, .10)
        elif st == 'half': turned('lightbody', full(lo, mi), half, (0, 0, h), f); light((0, 0, h+.11), 9, f, .09, (1, .34, .10))
KIOSK = dict(u=-109.2, s=-12.6)
def kiosk():
    x, y = place(KIOSK['u'], KIOSK['s']); z = z0(x, y)-.02; nrm = -.62*T+.78*NN; f = frame('kiosk', x, y, z, math.atan2(nrm[1], nrm[0])+math.pi/2); r = np.random.default_rng(51); M = metals(); W, Dp, H = 2.7, 2.1, 2.35; fl = .26      # the front looks to -y in its own frame
    paint, n, b = pbr('hutpaint', (.10,.26,.27), .62); g = n.noise(3, 6, .68); col = n.mix(n.lerp(n.attr('rnd'), .1, .8), (.070,.135,.195), (.105,.185,.250)); chip = n.step(.57, .64, n.noise(9, 7, .7)); n.put(b.inputs['Base Color'], n.mix(chip, n.mix(n.step(.3, .8, g), col, (.12,.21,.20)), (.24,.185,.14))); n.put(b.inputs['Normal'], n.bump(n.math('SUBTRACT', 1., chip), .002, .6)); cream, n, b = pbr('cream', (.62,.52,.40), .6); n.put(b.inputs['Base Color'], n.mix(n.step(.55, .68, n.noise(11, 7, .7)), (.60,.50,.385), (.24,.18,.135)))
    raw = wood('hutwood', 0); up = wood('hutpost', 2); wall = []; bw = .145
    for k in range(int(W/bw)+1):      # upright boards, front (below and beside the hatch), back
        q = -W/2+bw/2+k*bw
        if q > W/2: break
        inhatch = abs(q) < 1.02
        if inhatch: wall.append(((q, -Dp/2, fl+.42), (bw-.008, .028, .84), None)); wall.append(((q, -Dp/2, H+fl-.16), (bw-.008, .028, .32), None))
        else: wall.append(((q, -Dp/2, fl+H/2), (bw-.008, .028, H), None))
        wall.append(((q, Dp/2, fl+H/2), (bw-.008, .028, H), None))
    for k in range(int(Dp/bw)+1):
        q = -Dp/2+bw/2+k*bw
        if q < Dp/2:
            for sx in (-1, 1): wall.append(((sx*W/2, q, fl+H/2), (.028, bw-.008, H), None))
    boxes('walls', wall, paint, f); boxes('corner', [((sx*W/2, sy*Dp/2, fl+H/2), (.10, .10, H+.04), None) for sx in (-1, 1) for sy in (-1, 1)]+[((sx*1.05, -Dp/2-.012, fl+1.44), (.08, .07, 1.24), None) for sx in (-1, 1)], cream, f)
    boxes('sleeper', [((0, sy*(Dp/2-.1), .10), (W+.3, .20, .34), None) for sy in (-1, 1)], raw, f); boxes('floorh', [((0, 0, fl-.02), (W+.1, Dp+.1, .06), None)], raw, f); boxes('counter', [((0, -Dp/2-.17, fl+.86), (2.24, .40, .045), None), ((-.85, -Dp/2-.12, fl+.72), (.05, .24, .22), None), ((.85, -Dp/2-.12, fl+.72), (.05, .24, .22), None)], raw, f); boxes('head', [((0, -Dp/2-.012, fl+2.06), (2.18, .07, .09), None)], cream, f)
    slat = [((0, -Dp/2+.012, fl+.90+.074*k), (2.04, .016, .068), turn(.16, 0, 0)) for k in range(16)]; boxes('shutter', slat, cream, f); mesh('behind', [(-1.0, -Dp/2+.07, fl+.86), (1.0, -Dp/2+.07, fl+.86), (1.0, -Dp/2+.07, fl+2.03), (-1.0, -Dp/2+.07, fl+2.03)], [(0, 1, 2, 3)], glow('within', 5., (1,.50,.18)), smooth_=False, parent=f)
    pitch = .16; roof = []; q = -W/2-.32      # the roof falls to the back; old boards, a lath over each joint
    while q < W/2+.32: roof.append(((q+.1, .02, fl+H+.13), (.192, Dp+1.05, .030), turn(-pitch, 0, 0))); roof.append(((q, .02, fl+H+.155), (.045, Dp+1.05, .022), turn(-pitch, 0, 0))); q += .2
    boxes('roof', roof, wood('roofwood', 1, (.21,.175,.15), (.06,.048,.042)), f); boxes('fascia', [((0, -Dp/2-.50, fl+H+.20), (W+.66, .035, .15), None)], cream, f); boxes('gable', [((0, -Dp/2, fl+H+.08), (W, .05, .28), None)], paint, f)
    boxes('bracket', [((.0, -Dp/2-.24, fl+H-.04), (.045, .46, .045), None)], up, f); lantern(M, (0, -Dp/2-.40, fl+H-.44), f, 5.5); turned('hook', [(.006, .36), (.006, .43)], M[1], (0, -Dp/2-.40, fl+H-.44), f, 8)
    boxes('step', [((0, -Dp/2-.55, .10), (1.3, .34, .05), None), ((-.55, -Dp/2-.55, .0), (.06, .30, .2), None), ((.55, -Dp/2-.55, .0), (.06, .30, .2), None)], raw, f); crate = [((-1.62, -Dp/2-.15, .10+.115*k), (.62, .02, .10), None) for k in range(4)]+[((-1.62, -Dp/2+.27, .10+.115*k), (.62, .02, .10), None) for k in range(4)]+[((-1.62+sx*.31, -Dp/2+.06, .10+.115*k), (.02, .42, .10), None) for k in range(4) for sx in (-1, 1)]+[((-1.62, -Dp/2+.06, .52), (.66, .46, .03), None)]; boxes('crate', crate, raw, f)
# ---------------------------------------------------------------- on the car
def coat(root):
    """a wool coat thrown over the seat by the open door: cloth that falls on the seat's own shapes"""
    s = bpy.context.scene; seats = [o for o in root.children if o.name.split('.')[0] in ('seatback', 'cushion', 'headrest') and o.location.x < 0]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hard = []
    for o in seats:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); c = bpy.data.objects.new('hard', me); s.collection.objects.link(c); c.location = o.location; c.rotation_euler = o.rotation_euler; c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = .012; c.collision.cloth_friction = 70; hard.append(c)
    st = .0145; nx, ny = 80, 82; X, Y = np.meshgrid((np.arange(nx)-(nx-1)/2)*st, np.arange(ny)*st); L = Y; ax = np.abs(X); body = ax < .235+.05*smooth(.45, 1.1, L); sleeve = (L < .55) & (np.abs(L-.05-(ax-.2)*.62-.085) < .085+.02*smooth(.6, .2, ax)) & (ax < .575); neck = (np.hypot(X, L+.01) < .075); ok = (body | sleeve) & ~neck
    # laid along the back of the seat and out over the cushion, in loose waves
    bend = .24; yy = np.where(L < bend, -.46+L*.30, -.46+bend*.30+(L-bend)*.93); zz = np.where(L < bend, .80-L*.95, .80-bend*.95-(L-bend)*.03)+.045; amp = .016*np.sin(X*27+3*np.sin(L*5))+.012*np.sin(L*31+X*9); yy = yy+amp*np.where(L < bend, .95, .1); zz = zz+amp*np.where(L < bend, .3, 1.)
    v = np.stack([-.40+X*.92-.10*L, yy, zz], -1).reshape(-1, 3); f = grid_faces(ny, nx); f = f[ok.ravel()[f].all(1)]; us = np.unique(f); k = np.full(len(v), -1); k[us] = np.arange(len(us)); m, n, b = pbr('wool', (.50,.42,.33), .92, Sheen_Weight=.6, Sheen_Roughness=.4); w = n.noise(260, 3, .7); n.put(b.inputs['Base Color'], n.mix(n.step(.35, .7, w), (.50,.42,.33), (.80,.70,.58))); n.put(b.inputs['Normal'], n.bump(w, .0012, .8))
    o = mesh('coat', v[us], k[f], m); q = o.modifiers.new('cloth', 'CLOTH'); q.settings.quality = 7; q.settings.mass = .35; q.settings.tension_stiffness = 30; q.settings.bending_stiffness = 9; q.settings.air_damping = 2.5; q.collision_settings.use_self_collision = True; q.collision_settings.self_distance_min = .008; q.collision_settings.distance_min = .006; q.point_cache.frame_end = 34
    for fr in range(1, 35): s.frame_set(fr); bpy.context.evaluated_depsgraph_get()
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); c = bpy.data.objects.new('coat', me); s.collection.objects.link(c); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); a = c.modifiers.new('t', 'SOLIDIFY'); a.thickness = .007; a = c.modifiers.new('s', 'SUBSURF'); a.levels = a.render_levels = 1; c.parent = root
    for h in hard: bpy.data.objects.remove(h)
    s.frame_set(1); return c
def cup(root, x=-.16, y=1.12):
    """a white cup of coffee on the bonnet, still steaming"""
    from mathutils.bvhtree import BVHTree
    sh = next(o for o in root.children if o.name.split('.')[0] == 'shell'); me = sh.data; t = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons]); z = t.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))[0].z; m, _, _ = pbr('china', (.82,.79,.74), .14, Coat_Weight=.6); c, _, _ = pbr('coffee', (.035,.015,.007), .05); at = (x, y, z-.001)
    turned('cupbody', [(0, .004), (.026, .003), (.030, .0), (.032, .006), (.041, .030), (.0445, .060), (.0450, .092), (.0435, .094), (.0418, .092), (.0412, .060), (.036, .030), (.026, .012), (0, .010)], m, at, root, 64); turned('coffee', [(.0415, .080), (0, .080)], c, at, root, 48)
    q = np.linspace(-1.35, 1.35, 30); path = np.stack([.043+.026*np.cos(q), 0*q, .050+.027*np.sin(q)/.975], -1); from palms import tube; v, f = tube(path, np.full(30, .0052), 12); h = mesh('handle', v, f, m, parent=root); h.location = at; h.rotation_euler = (0, 0, -.5)
    s = bpy.data.materials.new('steam'); s.use_nodes = True; n = N(s); uv = n('ShaderNodeSeparateXYZ', Vector=n('ShaderNodeTexCoord').outputs['Object']); X, Z = uv.outputs[0], uv.outputs[2]; tc = n('ShaderNodeTexCoord').outputs['Object']; bendx = n.math('ADD', X, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(9, 3, .5, tc), .5), n.lerp(n.step(0, .30, Z), .02, .16))); w = n.noise(1., 4, .6, n('ShaderNodeMapping', Vector=n('ShaderNodeCombineXYZ', X=bendx, Z=Z).outputs[0], Scale=(52, 1, 7)).outputs[0], .7)
    a = n.math('MULTIPLY', n.math('MULTIPLY', n.step(.46, .70, w), n.step(.055, .012, n.math('ABSOLUTE', bendx))), n.math('MULTIPLY', n.step(.0, .03, Z), n.step(.34, .08, Z))); n.out(n.shmix(n.math('MULTIPLY', a, .42), n('ShaderNodeBsdfTransparent').outputs[0], n('ShaderNodeEmission', Color=(1,.72,.56,1), Strength=.95).outputs[0]))
    p = mesh('steam', [(-.09, 0, 0), (.09, 0, 0), (.09, 0, .36), (-.09, 0, .36)], [(0, 1, 2, 3)], s, parent=root); p.location = (x, y, z+.085); p.visible_shadow = False; p.rotation_euler = (0, 0, math.atan2(-(EYE[0]-CAR['pos'][0]), (EYE[1]-CAR['pos'][1]))-CAR['yaw'])
