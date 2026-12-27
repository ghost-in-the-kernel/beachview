"""Sand and sea. `ground(x, y)` is the height of the sand anywhere on the beach, so a camera farther along finds the same place (and a pier, posts or a kiosk can be set on it).
The meshes are laid out as rings round the eye, fine where the camera looks."""
from common import *
CP, CY = np.array(CAR['pos']), CAR['yaw']
HEAD, SIDE = np.array([-math.sin(CY), math.cos(CY)]), np.array([math.cos(CY), math.sin(CY)])   # the car's nose and its right
WHEELS = [(sx*.805, sy) for sx in (-1, 1) for sy in (1.30, -1.46)]
def to_car(x, y): return (x-CP[0])*SIDE[0]+(y-CP[1])*SIDE[1], (x-CP[0])*HEAD[0]+(y-CP[1])*HEAD[1]
def base(x, y):
    """without ripples: a flat slope into the water, a soft rise behind, dunes on the headland"""
    s = seaward(x, y); z = -.036*s-.0009*np.minimum(s, 0)**2*0; z = z+smooth(-13, -34, s)*1.5*(1+.8*fbm(x/14, y/14, 3, 300)); z = z+smooth(-22, -60, s)*2.6*(.7+fbm(x/21, y/21, 3, 304))
    return np.where(s > 0, -.036*s-.0012*np.minimum(s, 60)**2, z)
_u0 = float(along(*(CP-1.46*HEAD))); _s0 = float((CP-1.46*HEAD)@NN-SHORE)      # the rear axle: up to here the car came along the beach, in a soft bend towards the sea
def _way(u): k = 1.732/4.2; e = 4.2*np.exp(np.clip((np.minimum(u, _u0)-_u0)*k, -60, 0)); w = .55*np.sin(np.minimum(u, _u0)/13.)*smooth(0, -25, u-_u0); return np.where(u > _u0, _s0+1.732*(u-_u0), _s0-4.2+e+w), np.where(u > _u0, 1.732, e*k)
_gu = np.linspace(-180, 30, 21001); _gl = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_gu), np.diff(_way(_gu)[0])))])
def track(x, y):
    """depth of the four tyres' traces and the pressed place under each wheel. Also returns how much is disturbed"""
    u = along(x, y); s = x*NN[0]+y*NN[1]-SHORE; v = u.copy()
    for _ in range(5): f, g = _way(v); v = v+((u-v)+(s-f)*g)/(1+g*g)*.9
    f, g = _way(v); a2 = -((s-f)-(u-v)*g)/np.sqrt(1+g*g); b = np.interp(v, _gu, _gl)-np.interp(_u0, _gu, _gl)-1.46; t = np.zeros(x.shape, F32); d = np.zeros(x.shape, F32)
    for sx, end, w0, dep in ((-.805, 1.30, .128, .030), (.805, 1.30, .128, .030), (-.79, -1.46, .142, .036), (.79, -1.46, .142, .036)):
        q = np.abs(a2-sx)/w0; on = smooth(end+.10, end-.05, b)*smooth(-175, -160, u)
        prof = -dep*smooth(1.0, .80, q)+dep*.75*np.exp(-((q-1.22)/.20)**2); lug = np.sin((b+np.abs(a2-sx)*.75)*2*math.pi/.062); rib = np.sin((a2-sx)*2*math.pi/.055)
        soft = .55+.45*smooth(-40, -2, b); t = np.where(np.abs(prof) > np.abs(t), prof*on*soft, t)+on*soft*smooth(.95, .75, q)*(.0042*np.clip(lug*2.2, -1, 1)+.0022*rib); d = np.maximum(d, smooth(1.9, 1.3, q)*on)
    return t.astype(F32), d
def ground(x, y, detail=False):
    x = np.asarray(x, np.float64); y = np.asarray(y, np.float64); z = base(x, y)
    if not detail: return z+.0
    s = seaward(x, y); r = np.hypot(x-EYE[0], y-EYE[1]); dry = smooth(-4.6, -7.0, s); a, b = to_car(x, y)
    z = z+.030*fbm(x/1.9, y/1.9, 4, 310)*smooth(-3, -7, s)+.045*fbm(x/6, y/6, 2, 314)*smooth(-3, -7, s)*smooth(9, 14, np.hypot(a, b)+6)
    # wind ripples on the dry sand, tide ripples lower down; both wander, split and die out
    p = x*math.cos(.95)+y*math.sin(.95); q = -x*math.sin(.95)+y*math.cos(.95); ph = p/.082+2.1*fbm(x/.9, y/.9, 4, 320)+1.0*fbm(q/.30, p/.8, 3, 324); w = (ph-np.floor(ph)); saw = np.where(w < .68, w/.68, (1-w)/.32); saw = saw*saw*(3-2*saw)-.5
    wind = saw*.0058*smooth(-.20, .30, fbm(x/1.9, y/1.9, 4, 326)+.02)*(.65+.8*np.abs(fbm(x/.5, y/.5, 2, 328)))*dry
    u = along(x, y); ph = s/.108+2.3*fbm(x/.8, y/.8, 4, 330)+1.1*fbm(u/.22, s/.6, 3, 334); tide = (np.sin(ph*2*math.pi)+.35*np.sin(ph*4*math.pi+.9))*.0021*smooth(-1.6, -3.4, s)*smooth(-7.2, -5.2, s)*smooth(-.22, .30, fbm(x/1.7, y/1.7, 4, 336)+.04)
    t, d = track(x, y); fade = smooth(75, 25, r); z = z+(wind+tide)*fade*(1-.93*d)+t+.0060*fbm(x/.11, y/.11, 5, 340, .58)*dry*fade*(1+d)+.0042*fbm(x/.035, y/.035, 3, 345)*smooth(11, 6, r)*dry
    return z
def ran(x, y):
    """metres inside (positive) the places the last runs of water have just left: two sets of lobes, one over the other"""
    s = seaward(x, y); u = along(x, y); f = lambda b, a, l, k: b+a*np.abs(fbm(u/l, u*0+.7, 3, k))*1.5+.16*fbm(u/.7, u*0+k, 3, k+3); return np.maximum(s-f(-3.7, 1.9, 3.9, 361), s-f(-4.3, 2.8, 6.3, 371))
def film(x, y):
    """height of the thin water left standing on the wet sand"""
    s = seaward(x, y); return base(x, y)+smooth(-7.6, -3.2, s)*.0125-.0085+.007*fbm(x/2.7, y/2.7, 3, 350)
def rings(cam, dense, r0, r1, step, both=True):
    """polar places round the eye: radii finer near, angles fine in the picture and coarse outside it"""
    c = CAMS[cam]; e = np.array(c['pos']); fov = math.degrees(math.atan(18/c['lens']*min(1, c['size'][0]/c['size'][1])))+6; n = int(1500*dense*(1 if cam.endswith('wide') else .72)); inn = np.linspace(-fov, fov, n); out = np.linspace(fov, 360-fov, 110)[1:-1]
    if ROUND: k = int(dense*float(os.environ.get('FINE', 1))*2600); q = np.linspace(-180, 180, 7200); w = 1/(1+1.6*smooth(55, 100, np.abs(q))); w = np.concatenate([[0], np.cumsum(w[1:])]); out = np.interp(np.linspace(0, w[-1], k), w, q); inn = out[:0]      # all round, finer where the page looks first
    ang = np.radians(np.concatenate([inn, out])+c['az']); r = [r0]
    while r[-1] < r1: r.append(r[-1]+min(max(step/dense*max(1, (r[-1]/9)**1.6), r[-1]*.0016/dense), r[-1]*.09))
    r = np.array(r); A, RR = np.meshgrid(ang, r); return e[0]+np.sin(A)*RR, e[1]+np.cos(A)*RR, RR
def sand(cam, dense=1.):
    x, y, r = rings(cam, dense, .45, 900, .0105); z = ground(x, y, True); s = seaward(x, y); rv = ran(x, y); f = film(x, y)+.0030*smooth(0, .8, rv)-z; t, d = track(x, y)
    m, n, b = pbr('sand', rough=.85); tc = n('ShaderNodeTexCoord').outputs['Object']; sea, fl = n.attr('sea'), n.attr('film')
    grain = n.noise(330, 3, .7, tc); mid = n.noise(38, 5, .62, tc); big = n.noise(1.3, 5, .6, tc); col = n.mix(n.step(.28, .72, big), (.43,.305,.205), (.50,.37,.255)); col = n.mix(n.step(.30, .70, mid), n.mix(.22, col, (.17,.11,.08)), col)
    spec = n.noise(105, 3, .72, tc); col = n.mix(n.math('MULTIPLY', n.step(.56, .70, spec), .55), col, (.80,.66,.50)); col = n.mix(n.math('MULTIPLY', n.step(.43, .30, spec), .65), col, (.16,.10,.075)); col = n.mix(n.step(.54, .68, grain), col, (.90,.76,.60)); col = n.mix(n.math('MULTIPLY', n.step(.44, .32, grain), .85), col, (.10,.062,.05))
    wet = n.step(-7.4, -4.7, n.math('ADD', sea, n.math('MULTIPLY', n.math('SUBTRACT', big, .5), 3.4))); rn = n.math('ADD', n.attr('ran'), n.math('MULTIPLY', n.math('SUBTRACT', mid, .5), .10)); fresh = n.step(-.012, .035, rn); damp = n.math('MULTIPLY', n.lerp(wet, 1., .40), n.lerp(fresh, 1., .72)); rim = n.math('MULTIPLY', n.math('MULTIPLY', n.step(.05, .012, n.math('ABSOLUTE', rn)), n.step(.44, .60, n.noise(60, 3, .7, tc))), n.step(.42, .60, big)); col = n.mix(1., col, n('ShaderNodeCombineColor', Red=damp, Green=n.math('MULTIPLY', damp, 1.0), Blue=n.math('MULTIPLY', damp, 1.05)).outputs[0], 'MULTIPLY')
    col = n.mix(n.math('MULTIPLY', rim, .75), col, (.80,.70,.66)); n.put(b.inputs['Base Color'], col); n.put(b.inputs['Roughness'], n.lerp(wet, .92, .50)); b.inputs['Specular IOR Level'].default_value = .35
    pool = n.step(-.0022, .0016, n.math('ADD', fl, n.math('MULTIPLY', n.math('SUBTRACT', mid, .5), .003))); pool = n.math('MULTIPLY', pool, wet)
    n.put(b.inputs['Normal'], n.bump(n.math('ADD', n.math('MULTIPLY', grain, .55), n.math('ADD', n.math('MULTIPLY', mid, .7), n.math('MULTIPLY', n.noise(95, 3, .6, tc), .7))), n.lerp(wet, .0085, .0040), .9))
    # the film: a true mirror lying over the sand, trembling very little
    shine = n.math('MAXIMUM', pool, n.math('MULTIPLY', fresh, .80)); sheen = n.math('MULTIPLY', wet, n.lerp(shine, .28, 1.)); n.put(b.inputs['Coat Weight'], sheen); n.put(b.inputs['Coat Roughness'], n.lerp(shine, .30, .085)); b.inputs['Coat IOR'].default_value = 1.34
    n.put(b.inputs['Coat Normal'], n.bump(n.noise(5.5, 4, .55, tc), .0022, .7, n.bump(n.math('ADD', mid, n.noise(95, 3, .6, tc)), n.lerp(pool, .0042, .0), .8))); n.out(n.haze(b.outputs[0]))
    z = np.where(f > 0, z+f*smooth(0, .004, f)*smooth(-7.6, -6.4, s), z); return mesh('sand', np.stack([x, y, z], -1).reshape(-1, 3), grid_faces(*x.shape)[:, ::-1], m, attrs=dict(sea=s, film=f, track=d, ran=rv))
# ---- the sea
WAVES = np.random.default_rng(5); K = 110; LAM = np.geomspace(.22, 15, K); DIR = math.radians(218)+WAVES.normal(0, .50, K)*np.interp(LAM, [.2, 15], [1.4, .26]); PHA = WAVES.uniform(0, 6.283, K); AMP = .0078*LAM**.80*np.exp(-(LAM/13)**2)*(1-.62*np.exp(-(np.log(LAM/3.2)/.75)**2))*WAVES.uniform(.5, 1.3, K)
BREAK = [(1.7, .10, .9), (5.6, .24, 1.35), (11.5, .36, 1.9), (20., .34, 2.6), (32., .24, 3.4)]      # how far out, how high, how thick each roller is
def rollers(s, u):
    z = np.zeros(s.shape, F32); foam = np.zeros(s.shape, F32); thin = np.zeros(s.shape, F32)
    for k, (s0, h, w) in enumerate(BREAK):
        c = s-s0-1.5*fbm(u/13+k*5, u*0+k, 3, 400+k)*(.6+.4*k)-.12*fbm(u/1.3, u*0+k*3, 3, 410); a = h*np.clip(.62+1.0*fbm(u/10.5+k*8, u*0+k, 3, 420+k), .04, 1.3)*smooth(420, 150, np.abs(u))
        prof = np.where(c > 0, np.exp(-(c/(w*1.25))**2), np.exp(-(np.abs(c)/(w*.36))**1.7)); z += a*prof
        broke = smooth(-.12, .22, fbm(u/7.5+k*4+3, u*0+k, 4, 430+k)+(.38, .22, .06, -.12, -.3)[k])
        front = np.where(c < 0, np.exp(-(np.abs(c)/(w*.62))**2), np.exp(-(c/(w*.10))**2)); foam = np.maximum(foam, broke*front*.98); trail = np.where(c > 0, np.exp(-np.maximum(c, 0)/(w*1.5)), 0)*.50*broke; foam = np.maximum(foam, trail*(.55+.9*np.abs(fbm(u/1.1, s/.5, 4, 445))))
        z += broke*front*a*.26*(.5+fbm(u/.34, s/.24, 4, 440+k)); thin = np.maximum(thin, np.exp(-((c+w*.13)/(w*.20))**2)*a/.36*(1-broke*.8))
    return z, foam, thin
def edge(u): return -1.15+1.25*np.abs(fbm(u/4.6, u*0+.3, 3, 450))*1.5+.22*fbm(u/.8, u*0, 4, 455)      # the last run of water up the sand: lobes
def sea(cam, dense=1.):
    x, y, r = rings(cam, dense*.92, 2.5, 38000, .022); s = seaward(x, y); u = along(x, y); out = smooth(.5, 15, s); z = np.zeros(x.shape, np.float64); cell = np.maximum(.022*np.maximum(1, (r/9)**1.6), r*.0016)/dense; lost = np.zeros(x.shape)
    for l, d, p, a in zip(LAM, DIR, PHA, AMP):
        k = 2*math.pi/l; keep = smooth(2.2, 5, l/cell); near = r.max(1) > 0; rows = np.nonzero(keep.max(1) > 0)[0]
        if len(rows): i = slice(rows[0], rows[-1]+1); ph = k*(x[i]*math.cos(d)+y[i]*math.sin(d))+p; z[i] += a*keep[i]*(np.sin(ph)+.18*np.sin(2*ph+1.3))
        lost += (a*k)**2/2*(1-keep)
    group = .72+.55*fbm(x/38, y/90, 3, 460); z = z*(.10+.90*out)*group; rz, foam, thin = rollers(s, u); near = smooth(300, 120, r); z = z+rz*near
    e = edge(u); front = s-e; g = base(x, y); sheet = np.minimum(np.maximum(front, 0)*.035, .035)+g+.0; z = np.where(front > 0, np.maximum(z+.010, sheet), g-.05)
    lace = np.exp(-(np.maximum(front, 0)/.13)**1.2)*.95+np.exp(-np.maximum(front-.2, 0)/2.0)*.56*smooth(-.35, .20, fbm(u/2, s/1.2, 3, 470)); foam = np.maximum(foam*near, np.where(front > 0, lace, 0)); far = smooth(.26, .42, fbm(u/9, s/2.2, 4, 480))*smooth(30, 60, s)*.0
    ok = front > -.02; f = grid_faces(*x.shape)[:, ::-1]; f = f[ok.ravel()[f].all(1)]; used = np.unique(f); re = np.full(x.size, -1, np.int64); re[used] = np.arange(len(used))
    m, n, b = pbr('sea', (.018,.022,.040), .05, IOR=1.33); tc = n('ShaderNodeTexCoord').outputs['Object']; fo, dp, lo, th = n.attr('foam'), n.attr('depth'), n.attr('lost'), n.attr('thin')
    n.put(b.inputs['Roughness'], n.math('ADD', .035, n.math('MINIMUM', n.math('POWER', lo, .25), .30))); stretch = n('ShaderNodeMapping', Vector=tc, Scale=(1, 1.7, 1), Rotation=(0, 0, .66)).outputs[0]
    n.put(b.inputs['Normal'], n.bump(n.math('ADD', n.math('MULTIPLY', n.noise(2.6, 3, .5, stretch), 1.5), n.math('ADD', n.math('MULTIPLY', n.noise(8, 5, .64, stretch), .95), n.math('MULTIPLY', n.noise(26, 4, .66, stretch), .42))), n.lerp(n.step(.02, .5, dp), .004, .085), .9)); b.inputs['Base Color'].default_value = (.022,.030,.045,1)
    clear = n('ShaderNodeBsdfTransparent', Color=(.93,.90,.86,1)).outputs[0]; gloss = n('ShaderNodeBsdfGlossy', Roughness=.04); n.put(gloss.inputs['Normal'], b.inputs['Normal'].links[0].from_socket); fr = n('ShaderNodeFresnel', IOR=1.33); n.put(fr.inputs['Normal'], b.inputs['Normal'].links[0].from_socket); shallow = n.shmix(fr.outputs[0], clear, gloss.outputs[0])
    water = n.shmix(n.step(.0, .34, dp), shallow, b.outputs[0]); tr = n('ShaderNodeBsdfTranslucent', Color=(.62,.40,.34,1)).outputs[0]; water = n.shmix(n.math('MULTIPLY', n.math('MINIMUM', th, 1.), .42), water, tr)
    # foam: a lace of bubbles of three sizes, closed where there is much of it
    warp = n('ShaderNodeVectorMath', dict(operation='ADD')); n.links.new(tc, warp.inputs[0]); nz = n('ShaderNodeTexNoise', Scale=2.2, Detail=4, Vector=tc).outputs['Color']; sc = n('ShaderNodeVectorMath', dict(operation='SCALE')); n.links.new(nz, sc.inputs[0]); sc.inputs['Scale'].default_value = .55; n.links.new(sc.outputs[0], warp.inputs[1])
    cells = [n('ShaderNodeTexVoronoi', dict(feature='DISTANCE_TO_EDGE'), Scale=k, Vector=warp.outputs[0]).outputs[0] for k in (3.2, 9., 31.)]; lace = n.math('ADD', n.math('ADD', n.math('MULTIPLY', cells[0], 1.15), n.math('MULTIPLY', cells[1], .85)), n.math('MULTIPLY', cells[2], .5)); body = n.noise(11, 6, .66, tc)
    warpfine = n('ShaderNodeVectorMath', dict(operation='ADD'), i0=warp.outputs[0], i1=(3.7, 1.9, 0.)).outputs[0]; big2 = n('ShaderNodeTexVoronoi', dict(feature='DISTANCE_TO_EDGE'), Scale=5.6, Vector=warpfine).outputs[0]; thick = n.math('ADD', .035, n.math('MULTIPLY', fo, .13)); strand = lambda c, k: n.step(1., .35, n.math('DIVIDE', c, n.math('MULTIPLY', thick, k))); net = n.math('MAXIMUM', strand(cells[0], .75), n.math('MAXIMUM', strand(big2, .9), n.math('MULTIPLY', strand(cells[1], 1.1), n.step(.42, .62, body)))); net = n.math('MULTIPLY', n.math('MULTIPLY', net, n.step(.14, .46, fo)), n.step(.34, .52, n.noise(1.7, 4, .6, tc)))
    lim = n.math('SUBTRACT', n.math('MULTIPLY', fo, .84), n.math('ADD', n.math('MULTIPLY', lace, .95), n.math('MULTIPLY', body, .55))); on = n.math('MAXIMUM', n.math('MULTIPLY', n.step(-.08, .14, lim), n.step(.03, .15, fo)), n.math('MULTIPLY', net, .82))
    fb = n('ShaderNodeBsdfDiffuse', Color=(.93,.90,.90,1)); n.put(fb.inputs['Normal'], n.bump(n.math('ADD', body, n.noise(70, 3, .6, tc)), .035, .9)); ft = n('ShaderNodeBsdfPrincipled', Base_Color=(.95,.84,.80,1), Emission_Color=(1,.50,.42,1), Emission_Strength=.17, Roughness=.9); # glitter: short bright flecks where a ripple's side happens to throw the sun at the eye; close together under the sun, fewer to its sides, small with distance
    pos = n('ShaderNodeSeparateXYZ', Vector=n('ShaderNodeNewGeometry').outputs['Position']); gx, gy = n.math('SUBTRACT', pos.outputs[0], EYE[0]), n.math('SUBTRACT', pos.outputs[1], EYE[1]); ga = n.math('MULTIPLY', n.math('SUBTRACT', n.math('ARCTAN2', gx, gy), SUN_AZ), 57.3); ge = n.math('DIVIDE', (CAMS[cam]['up']+.3)*57.3, n.math('SQRT', n.math('ADD', n.math('MULTIPLY', gx, gx), n.math('MULTIPLY', gy, gy))))
    size = n.math('ADD', 1., n.math('MULTIPLY', ge, .11)); vor = n('ShaderNodeTexVoronoi', dict(voronoi_dimensions='2D'), Scale=1., Vector=n('ShaderNodeCombineXYZ', X=n.math('DIVIDE', ga, n.math('MULTIPLY', size, .21)), Y=n.math('DIVIDE', ge, n.math('MULTIPLY', size, .036))).outputs[0]); dice = n('ShaderNodeSeparateXYZ', Vector=vor.outputs['Color']); wd = n.math('DIVIDE', ga, 8.5); dense_ = n.math('EXPONENT', n.math('MULTIPLY', n.math('MULTIPLY', wd, wd), -1.)); clump = n.step(.36, .66, n.noise(.55, 3, .6, stretch))
    fleck = n.math('MULTIPLY', n.math('LESS_THAN', dice.outputs[0], n.math('MULTIPLY', n.math('MULTIPLY', dense_, clump), .62)), n.step(.30, .08, vor.outputs['Distance'])); k = float(np.interp(HOUR, [0, .22, .48, .74, 1], [2.6, 2.4, 1.6, .7, 0])); fleck = n.math('MULTIPLY', n.math('MULTIPLY', fleck, n.math('ADD', .35, dice.outputs[1])), n.math('MULTIPLY', n('ShaderNodeLightPath').outputs['Is Camera Ray'], n.step(.10, .45, dp)))
    ad = n('ShaderNodeAddShader'); n.links.new(water, ad.inputs[0]); n.links.new(n('ShaderNodeEmission', Color=(1,.62,.26,1), Strength=n.math('MULTIPLY', fleck, k)).outputs[0], ad.inputs[1]); water = ad.outputs[0]
    n.out(n.haze(n.shmix(n.math('MULTIPLY', on, .94), water, n.shmix(.55, fb.outputs[0], ft.outputs[0]))))
    depth = np.maximum(z-g, 0); v = np.stack([x, y, z], -1).reshape(-1, 3)[used]; at = lambda a: np.asarray(a).ravel()[used]
    o = []; deep = at(s)[re[f]].min(1) > 1.2      # two parts: only the outer one gets the lamp that makes the road of light
    for name, q in (('swash', ~deep), ('sea', deep)): i = np.unique(re[f][q]); k = np.full(len(used), -1, np.int64); k[i] = np.arange(len(i)); o.append(mesh(name, v[i], k[re[f][q]], m, attrs=dict(foam=at(foam)[i], depth=at(depth)[i], lost=at(lost)[i], thin=at(thin*near)[i])))
    return o
