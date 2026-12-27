"""Shared by all parts of Beachview: places, cameras, noise, pictures, shader helpers. Metres; +Y is out to sea, +X to the right along the beach, Z up; the sea's level is z = 0.
Helpers load/save/tone/blur/N were taken over from the boardroom's common.py."""
import bpy, numpy as np, math, os, sys, time
F32 = np.float32
T, NN = np.array([math.sin(math.radians(40)), math.cos(math.radians(40))]), np.array([-math.cos(math.radians(40)), math.sin(math.radians(40))])
SHORE = 9.6
def place(u, s): return tuple(float(q) for q in T*u+NN*(s+SHORE))      # u metres along the beach, s metres out from the water's edge (negative on land)
CAR = dict(pos=(2.05, 7.6), yaw=math.radians(20))          # the middle between its axles; yaw to the left of +Y
# one walks from the car back along the beach, so that the sun stays on the left and the car ahead. 't' is the hour: 0 sun whole, 1 sun gone
CAMS = {   # eye above the sand, where it looks (azimuth, degrees), lens for a 36 mm sensor on the longer side, size, f-number, focus, hour, exposure
 'home-wide':  dict(pos=(0.0, 0.0), up=.98, az=-1.6, shift=(0.0, .012), lens=25.6, size=(1280, 720), f=2.2, focus=6.6, t=0., ex=1.12),
 'home-phone': dict(pos=(0.75, -3.0), up=1.12, az=.6, shift=(0.0, -.12), lens=24.3, size=(390, 844), f=2.2, focus=9.4, t=0., ex=1.12),
 'about-wide':  dict(pos=(-1.62, 4.0), up=1.50, az=25.5, shift=(0.0, -.035), lens=22.5, size=(1280, 720), f=2.8, focus=4.3, t=.22, ex=1.35),
 'about-phone': dict(pos=(-3.75, 2.35), up=1.45, az=44, shift=(0.0, -.17), lens=20.5, size=(390, 844), f=2.8, focus=7.4, t=.22, ex=1.4),
 'pier-wide':  dict(pos=place(-36, -8.5), up=1.75, az=4.6, shift=(0.0, .03), lens=25.5, size=(1280, 720), f=4., focus=11, t=.48, ex=1.35),
 'pier-phone': dict(pos=place(-36.5, -8.5), up=1.7, az=7, shift=(0.0, -.12), lens=20.5, size=(390, 844), f=4., focus=11, t=.48, ex=1.45),
 'posts-wide':  dict(pos=place(-62.9, -7.0), up=1.55, az=12, shift=(0.0, .02), lens=25.5, size=(1280, 720), f=2.8, focus=8, t=.74, ex=1.7),
 'posts-phone': dict(pos=place(-63.2, -6.7), up=1.4, az=10, shift=(0.0, -.12), lens=21.5, size=(390, 844), f=2.8, focus=8, t=.74, ex=1.75),
 'kiosk-wide':  dict(pos=place(-118, -9.4), up=1.45, az=34, shift=(0.0, .04), lens=25.5, size=(1280, 720), f=2.8, focus=10, t=1., ex=1.8),
 'kiosk-phone': dict(pos=place(-117.6, -9.6), up=1.45, az=46, shift=(0.0, -.11), lens=20.8, size=(390, 844), f=2.8, focus=9, t=1., ex=2.1),
}
ROUND = next((int(a[6:]) for a in sys.argv[1:] if a.startswith('round=')), 0)      # round=8192: the whole circle from the wide camera's place, that many pixels wide; the middle column looks along +Y, 60 degrees up and down
NAME = next((a for a in sys.argv[1:] if a in CAMS), 'home-wide'); HOUR = CAMS[NAME]['t']; EYE = CAMS[NAME]['pos']      # the evening belongs to the picture that is made
SUN_AZ, SUN_R = math.radians(-4.5), math.radians(7.4)      # azimuth from +Y to the right; half its (stylised) width
SUN_EL = SUN_R*float(np.interp(HOUR, [0, .22, .48, .74, 1], [1.03, .74, .12, -.60, -1.7]))
SUN = np.array([math.sin(SUN_AZ), math.cos(SUN_AZ), math.sin(max(SUN_EL, .030))])
# ---- the beach: one height for every place, so that a camera farther along it finds the same beach
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def along(x, y): return x*T[0]+y*T[1]
def seaward(x, y):
    """metres out from the mean water's edge; negative on land. A headland comes in from the right about 110 m along."""
    u = along(x, y); s = x*NN[0]+y*NN[1]-SHORE
    return s-62*np.exp(-((u-128)/46.)**2)-150*smooth(150, 420, u)+1.1*np.sin(u/9.7+.6)*smooth(4, 22, np.abs(u-6))
def hash_table(seed): r = np.random.default_rng(seed); p = r.permutation(256).astype(np.int32); a = r.random(256)*2*np.pi; return np.concatenate([p, p]), np.cos(a).astype(F32), np.sin(a).astype(F32)
_tables = {}
def perlin(x, y, seed=0):
    if seed not in _tables: _tables[seed] = hash_table(seed)
    p, gx, gy = _tables[seed]; x = np.asarray(x, np.float64); y = np.asarray(y, np.float64); xi = np.floor(x); yi = np.floor(y); fx = (x-xi).astype(F32); fy = (y-yi).astype(F32)
    X = xi.astype(np.int64) & 255; Y = yi.astype(np.int64) & 255; u = fx*fx*fx*(fx*(fx*6-15)+10); v = fy*fy*fy*(fy*(fy*6-15)+10)
    def g(a, b, dx, dy): h = p[p[(X+a) & 255]+((Y+b) & 255)]; return gx[h]*dx+gy[h]*dy
    n0 = g(0, 0, fx, fy)*(1-u)+g(1, 0, fx-1, fy)*u; n1 = g(0, 1, fx, fy-1)*(1-u)+g(1, 1, fx-1, fy-1)*u
    return (n0*(1-v)+n1*v)*1.5
def fbm(x, y, octaves=5, seed=0, gain=.5, lac=2.03):
    o = 0.; a = 1.; t = 0.
    for i in range(octaves): o = o+a*perlin(x+i*17.3, y-i*9.1, seed+i); t += a; a *= gain; x = x*lac; y = y*lac
    return o/t
# ---- camera
def eye(name):
    from beach import ground
    c = CAMS[name]; return (*c['pos'], float(ground(np.array([c['pos'][0]]), np.array([c['pos'][1]]))[0])+c['up'])
def camera(name, pct=100, dof=True):
    if ROUND:
        cd = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, cd); s = bpy.context.scene; s.collection.objects.link(ob); s.camera = ob; ob.location = eye(name); ob.rotation_euler = (math.pi/2, 0, 0); cd.type = 'PANO'; cd.panorama_type = 'EQUIRECTANGULAR'; cd.latitude_min, cd.latitude_max = -math.pi/3, math.pi/3; cd.longitude_min, cd.longitude_max = -math.pi, math.pi; cd.clip_end = 60000; cd.clip_start = .05; cd.dof.use_dof = False
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = ROUND, ROUND//3, 100; return ob
    c = CAMS[name]; cd = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, cd); s = bpy.context.scene; s.collection.objects.link(ob); s.camera = ob
    ob.location = eye(name); ob.rotation_euler = (math.pi/2, 0, -math.radians(c['az'])); cd.sensor_fit = 'AUTO'; cd.sensor_width = 36; cd.lens = c['lens']; cd.shift_x, cd.shift_y = c['shift']; cd.clip_end = 60000; cd.clip_start = .05
    cd.dof.use_dof = dof; cd.dof.focus_distance = c['focus']; cd.dof.aperture_fstop = c['f']; cd.dof.aperture_blades = 7
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = *c['size'], pct; return ob
def rays(name, w, h):
    """azimuth and elevation (radians) of every pixel of a camera"""
    if ROUND: return np.meshgrid(((np.arange(w)+.5)/w*2-1)*math.pi, (.5-(np.arange(h)+.5)/h)*2*math.pi/3)
    c = CAMS[name]; k = 36/c['lens']/max(w, h); x = (np.arange(w)+.5-w/2)*k+c['shift'][0]*36/c['lens']; z = -(np.arange(h)+.5-h/2)*k+c['shift'][1]*36/c['lens']
    x, z = np.meshgrid(x, z); return np.arctan2(x, 1)+math.radians(c['az']), np.arctan2(z, np.hypot(x, 1))
def reset(threads=2):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = threads
    s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'
    s.cycles.use_adaptive_sampling = True; s.cycles.use_light_tree = True; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; return s
def load(path):
    im = bpy.data.images.load(path, check_existing=False); im.colorspace_settings.name = 'Non-Color'
    w, h = im.size; a = np.empty(w*h*im.channels, F32); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[::-1]; bpy.data.images.remove(im); return a.copy()
def save(path, a):
    a = np.asarray(a, F32); h, w = a.shape[:2]
    if a.shape[2] == 3: a = np.concatenate([a, np.ones((h, w, 1), F32)], 2)
    im = bpy.data.images.new('o', w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(a[::-1].ravel()); im.filepath_raw = path; im.file_format = 'OPEN_EXR'; im.save(); bpy.data.images.remove(im)
def tone(x, ex=1.0):
    x = np.maximum(x*ex, 0); m = x.max(-1, keepdims=True); x = x*np.where(m > 1.1, (1.1+2.3*(1-np.exp(-(m-1.1)/2.3)))/np.maximum(m, 1e-6), 1); m = x.max(-1, keepdims=True)      # bright places bend over softly and keep their colour
    k = np.clip((m-1.5)/9, 0, .45); t = x*(1-k)+m*k
    return np.clip((t*(2.51*t+.03))/(t*(2.43*t+.59)+.14), 0, 1)**(1/2.2)
def grade(a, ex=1.):
    """light to picture: glow of the bright places, the tone curve, a little more depth, darker corners"""
    if ROUND:      # the glow runs on across the seam behind the visitor; no darker corners, the page adds them
        h, w = a.shape[:2]; k = 4 if w > 4000 else 1; H = h//k*k; b = np.zeros((h//k, w//k, 3), F32)      # the glow is soft: worked out on a quarter of the size, the rest in strips, to save memory
        for i in range(k): b += np.minimum(a[i:H:k], 5).reshape(h//k, w//k, k, 3).mean(2)/k
        p = b.shape[1]//16; b = np.concatenate([b[:, -p:], b, b[:, :p]], 1); m = b.shape[1]*70/360/(1+1/8); g = (.05*blur(b, m/300)+.06*blur(b, m/45)+.045*blur(b, m/12))[:, p-1:-p+1]; del b; out = np.empty((h, w, 3), F32); x = (np.arange(w)+.5)/k+.5; x0 = np.floor(x).astype(int); fx = (x-x0)[None, :, None].astype(F32)
        for q in range(0, h, 128):
            y = np.clip((np.arange(q, min(h, q+128))+.5)/k-.5, 0, g.shape[0]-1.001); y0 = y.astype(int); fy = (y-y0)[:, None, None].astype(F32); r = g[y0]*(1-fy)+g[y0+1]*fy; t = tone(a[q:q+128]+r[:, x0]*(1-fx)+r[:, x0+1]*fx, ex); t = t+.42*(t*t*(3-2*t)-t); l = t@np.array((.3,.59,.11), F32); out[q:q+128] = np.clip(l[..., None]+(t-l[..., None])*1.06, 0, 1)
        return out
    h, w = a.shape[:2]; m = max(w, h); b = np.minimum(a, 5); a = a+.05*blur(b, m/300)+.06*blur(b, m/45)+.045*blur(b, m/12); y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x-w/2)/(w/2), (y-h/2)/(h/2))
    y = tone(a, ex*(1-.17*smooth(.65, 1.45, r))[..., None]); y = y+.42*(y*y*(3-2*y)-y); g = y@np.array((.3,.59,.11), F32); return np.clip(g[..., None]+(y-g[..., None])*1.06, 0, 1)
def png(path, a):
    import subprocess
    h, w = a.shape[:2]; a8 = np.empty((h, w, 3), np.uint8); r = np.random.default_rng(0)
    for q in range(0, h, 128): a8[q:q+128] = np.clip(a[q:q+128, :, :3], 0, 1)*255+r.random(a[q:q+128].shape[:2]+(1,), F32)*.99
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-','-frames:v','1',path], input=a8.tobytes(), check=True)
def blur(a, s):
    if a.ndim == 2: return blur(a[..., None], s)[..., 0]
    p = int(min(3*s+1, min(a.shape[:2])-1)); b = np.pad(a, ((p, p), (p, p), (0, 0)), 'reflect'); fy = np.fft.fftfreq(b.shape[0])[:, None]; fx = np.fft.rfftfreq(b.shape[1])[None]
    g = np.exp(-2*(math.pi*s)**2*(fx**2+fy**2))[..., None]; o = np.fft.irfft2(np.fft.rfft2(b, axes=(0, 1))*g, s=b.shape[:2], axes=(0, 1)); return o[p:p+a.shape[0], p:p+a.shape[1]].astype(F32)
# ---- shader helpers
class N:
    """n = N(material); n('ShaderNodeTexNoise', Scale=3, Vector=socket) -> node"""
    def __init__(s, m): s.nt = m.node_tree; s.nodes = s.nt.nodes; s.links = s.nt.links
    def __call__(s, t, props=None, **inp):
        n = s.nodes.new(t)
        for k, v in (props or {}).items(): setattr(n, k, v)
        for k, v in inp.items():
            k2 = k.replace('_', ' ') if k.replace('_', ' ') in n.inputs else k
            i = n.inputs[int(k[1:])] if k[0] == 'i' and k[1:].isdigit() else n.inputs[k2]; s.put(i, v)
        return n
    def put(s, i, v):
        if isinstance(v, bpy.types.NodeSocket): s.links.new(v, i)
        else: i.default_value = (*v, 1) if hasattr(v, '__len__') and i.type == 'RGBA' and len(v) == 3 else v
    def math(s, op, a, b=0.0, c=0.0): return s('ShaderNodeMath', dict(operation=op), i0=a, i1=b, i2=c).outputs[0]
    def step(s, a, b, x):
        """smooth step from 0 at a to 1 at b (a may be the larger)"""
        r = s('ShaderNodeMapRange', dict(interpolation_type='SMOOTHSTEP'), Value=x)
        lo, hi, t0, t1 = (a, b, 0., 1.) if a < b else (b, a, 1., 0.)
        for i, v in zip(range(1, 5), (lo, hi, t0, t1)): r.inputs[i].default_value = v
        return r.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        m = s('ShaderNodeMix', dict(data_type='RGBA', blend_type=mode)); s.put(m.inputs[0], f); s.put(m.inputs[6], a); s.put(m.inputs[7], b); return m.outputs[2]
    def lerp(s, f, a, b): m = s('ShaderNodeMix'); s.put(m.inputs[0], f); s.put(m.inputs[2], a); s.put(m.inputs[3], b); return m.outputs[0]
    def attr(s, name): return s('ShaderNodeAttribute', dict(attribute_name=name)).outputs['Fac']
    def noise(s, scale, detail=4, rough=.5, vec=None, dist=0.):
        n = s('ShaderNodeTexNoise', Scale=scale, Detail=detail, Roughness=rough, Distortion=dist); s.links.new(vec or s('ShaderNodeTexCoord').outputs['Object'], n.inputs['Vector']); return n.outputs[0]
    def bump(s, h, dist, strength=1., normal=None):
        b = s('ShaderNodeBump', Strength=strength, Distance=dist, Height=h)
        if normal: s.links.new(normal, b.inputs['Normal'])
        return b.outputs[0]
    def shmix(s, f, a, b): m = s('ShaderNodeMixShader'); s.put(m.inputs[0], f); s.links.new(a, m.inputs[1]); s.links.new(b, m.inputs[2]); return m.outputs[0]
    def haze(s, sh, far=1000.):
        """evening air between the eye and a far thing"""
        f = s.math('SUBTRACT', 1., s.math('EXPONENT', s.math('DIVIDE', s('ShaderNodeCameraData').outputs['View Distance'], -far))); f = s.math('MULTIPLY', s.math('MULTIPLY', f, .82), s('ShaderNodeLightPath').outputs['Is Camera Ray'])
        x = s('ShaderNodeSeparateXYZ', Vector=s('ShaderNodeNewGeometry').outputs['Position']); a = s.math('ARCTAN2', s.math('SUBTRACT', x.outputs[0], EYE[0]), s.math('SUBTRACT', x.outputs[1], EYE[1])); c = s.mix(s.step(.62, .08, s.math('ABSOLUTE', s.math('SUBTRACT', a, SUN_AZ))), tuple(np.array((.21,.068,.115))*(1-.62*HOUR)), tuple(np.array((.58,.165,.095))*(1-.70*HOUR))); return s.shmix(f, sh, s('ShaderNodeEmission', Color=c).outputs[0])
    def out(s, sh): s.links.new(sh, s.nodes['Material Output'].inputs[0])
def pbr(name, base=(.5,.5,.5), rough=.5, metal=0., **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v if not (hasattr(v, '__len__') and len(v) == 3 and b.inputs[a.replace('_', ' ')].type == 'RGBA') else (*v, 1)
    return m, N(m), b
def mesh(name, verts, faces, mats=(), smooth_=True, attrs=None, parent=None, index=None):
    """verts (n,3); faces (m,3 or 4) or list of such; attrs name -> per-vertex floats; index: per-face material"""
    me = bpy.data.meshes.new(name); v = np.asarray(verts, F32); f = np.asarray(faces, np.int32); k = f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32))
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if index is not None: me.polygons.foreach_set('material_index', np.asarray(index, np.int32))
    if smooth_: me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    for a, x in (attrs or {}).items(): t = me.attributes.new(a, 'FLOAT', 'POINT'); t.data.foreach_set('value', np.asarray(x, F32).ravel())
    me.update(calc_edges=True); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def grid_faces(h, w, wrap=False):
    i = np.arange(h*w, dtype=np.int32).reshape(h, w)
    if wrap: i = np.concatenate([i, i[:, :1]], 1)
    return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
