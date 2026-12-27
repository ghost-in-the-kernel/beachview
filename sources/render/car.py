"""Our own car, modelled anew from the measures of sf-city-demo/src/city/coupe.ts (FRAMES, WHEEL, CABIN and the lamps are the same numbers): curved panels, rounded edges, real glass, a cabin.
Own frame: x right, y to the nose, z up, metres; the tyres stand on z = 0. Shape of nobody's but ours: no badge, no name, the plate bears only the half sun.
Seams, trim and the edges of the glass are signed distances kept per vertex and drawn by the shader, so they are sharp at any size."""
from common import *
FR = [(-2.06, (.30,.93), (.36,.97), (.62,.95), (.76,.84)), (-1.46, (.19,.93), (.36,.98), (.64,.96), (.79,.86)), (-.35, (.18,.90), (.34,.95), (.63,.92), (.78,.83)), (.50, (.18,.90), (.33,.95), (.61,.92), (.76,.82)),
      (1.30, (.18,.92), (.33,.96), (.59,.93), (.73,.80)), (1.82, (.18,.86), (.31,.91), (.52,.88), (.61,.74)), (2.13, (.20,.74), (.30,.82), (.44,.80), (.50,.68))]
AXLES, WH, HOLE, OUT = (-1.46, 1.30), .33, .358, .918
def pchip(xs, ys, x):
    xs, ys = np.array(xs), np.array(ys); h = np.diff(xs); d = np.diff(ys)/h; m = np.zeros(len(xs)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs)-1):
        if d[i-1]*d[i] > 0: a, b = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (a+b)/(a/d[i-1]+b/d[i])
    i = np.clip(np.searchsorted(xs, x)-1, 0, len(h)-1); t = (x-xs[i])/h[i]; return (2*t**3-3*t**2+1)*ys[i]+(t**3-2*t**2+t)*h[i]*m[i]+(-2*t**3+3*t**2)*ys[i+1]+(t**3-t**2)*h[i]*m[i+1]
def gauss(a, s, axis, wrap=False, mode='edge'):
    k = int(3*s+1); g = np.exp(-(np.arange(-k, k+1)/s)**2/2); g /= g.sum(); pad = [(0, 0)]*a.ndim; pad[axis] = (k, k); b = np.pad(a, pad, 'wrap' if wrap else mode, **({} if wrap or mode == 'edge' else {'reflect_type': 'odd'})); return np.apply_along_axis(lambda v: np.convolve(v, g, 'valid'), axis, b)
def poly(pts, r, x, y):
    """signed distance to a polygon with rounded corners (negative inside)"""
    p = np.array(pts, float); c = p.mean(0); e = np.roll(p, -1, 0)-p; ar = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-p[:, 1]*np.roll(p[:, 0], -1))
    if ar < 0: p = p[::-1]
    e = np.roll(p, -1, 0)-p; e /= np.linalg.norm(e, axis=1)[:, None]; nrm = np.stack([e[:, 1], -e[:, 0]], -1); q = []
    for i in range(len(p)): a, b = nrm[i-1], nrm[i]; k = (a+b)/(1+a@b); q.append(p[i]-k*r)
    q = np.array(q); d = np.full(x.shape, 1e9); inside = np.zeros(x.shape, bool)
    for i in range(len(q)):
        a, b = q[i], q[(i+1) % len(q)]; w = b-a; px, py = x-a[0], y-a[1]; t = np.clip((px*w[0]+py*w[1])/(w@w), 0, 1); d = np.minimum(d, np.hypot(px-w[0]*t, py-w[1]*t)); inside ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-12)+a[0])
    return np.where(inside, -d, d)-r
def bow(x, y):
    """the ends are a little round when seen from above"""
    return y+.050*(x/.9)**2*smooth(-1.2, -2.0, y)-.13*(x/.8)**2*smooth(1.1, 2.1, y)
DOOR = [(-.37, .20), (.62, .20), (.71, .36), (.70, .90), (-.42, .90)]; GILLS = [[(y, z), (y+.030, z), (y+.030-.62*h, z+h), (y-.62*h, z+h)] for y, z, h in ((-.60, .420, .185), (-.695, .450, .135))]      # two slashes behind the door, leaning as the pillar above them does
# ---------------------------------------------------------------- what it is made of
def materials():
    M = {}; tc = lambda n: n('ShaderNodeTexCoord').outputs['Object']
    def paint(name, col, deep, dust=True):
        m, n, b = pbr(name, col, .24, .80, Coat_Weight=1., Coat_Roughness=.018, Coat_IOR=1.85); v = tc(n); lw = n('ShaderNodeLayerWeight', Blend=.42).outputs[1]; fl = n('ShaderNodeTexVoronoi', Scale=900, Vector=v).outputs['Color']; c = n.mix(lw, col, deep); c = n.mix(.10, c, fl, 'SOFT_LIGHT')
        z = n('ShaderNodeSeparateXYZ', Vector=v).outputs[2]; low = n.math('MULTIPLY', n.step(.62, .20, z), n.step(.36, .72, n.noise(7, 6, .68, v))); du = n.math('ADD', n.math('MULTIPLY', low, .30), n.math('MULTIPLY', n.step(.45, .8, n.noise(3, 5, .6, v)), .025)) if dust else 0.
        c = n.mix(du, c, (.34,.26,.19)); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Metallic'], n.math('MULTIPLY', n.math('SUBTRACT', 1., du), .80)); n.put(b.inputs['Coat Weight'], n.math('SUBTRACT', 1., n.math('MULTIPLY', du, 1.6))); n.put(b.inputs['Coat Normal'], n.bump(n.noise(95, 2, .5, v), .00006, .5)); return m, n, b, v
    m, n, b, v = paint('paint', (.060,.095,.62), (.035,.028,.30)); trim = n('ShaderNodeBsdfPrincipled', Base_Color=(.012,.012,.015,1)); trim.inputs['Roughness'].default_value = .42; n.put(trim.inputs['Normal'], n.bump(n.noise(420, 2, .5, v), .0002, .5)); piano = n('ShaderNodeBsdfPrincipled', Base_Color=(.004,.004,.006,1)); piano.inputs['Roughness'].default_value = .07
    line = lambda a, w: n.step(w, w*.55, n.math('ABSOLUTE', n.attr(a))); seam = n.math('MAXIMUM', line('door', .0036), n.math('MAXIMUM', line('hood', .0036), n.math('MAXIMUM', line('trimline', .0030), line('bumper', .0030))))
    hole = n.math('MAXIMUM', n.step(.0008, -.0008, n.attr('intake')), n.step(.0008, -.0008, n.attr('handle'))); low = n.math('MAXIMUM', n.step(.0008, -.0008, n.attr('trimline')), hole); dark = n.step(.0008, -.0008, n.attr('field')); near = n.step(.013, .003, n.math('ABSOLUTE', n.attr('door'))); n.put(b.inputs['Normal'], n.bump(n.math('SUBTRACT', 1., near), .0009, .6))
    sh = n.shmix(low, b.outputs[0], trim.outputs[0]); sh = n.shmix(dark, sh, piano.outputs[0]); bk = n('ShaderNodeBsdfDiffuse', Color=(.002,.002,.003,1)); n.out(n.shmix(seam, sh, bk.outputs[0])); M['paint'] = m
    m, n, b, v = paint('roof', (.018,.014,.115), (.010,.008,.05), False); M['lip'] = m
    m, n, b, v = paint('cabin', (.018,.014,.115), (.010,.008,.05), False); g = n.attr('glass'); inn = n.step(.0008, -.0008, g); clear = n.step(-.022, -.0235, g); frit = n('ShaderNodeBsdfPrincipled', Base_Color=(.004,.004,.005,1)); frit.inputs['Roughness'].default_value = .05
    tint = n('ShaderNodeBsdfTransparent', Color=(.90,.88,.89,1)); gl = n('ShaderNodeBsdfGlossy', Roughness=.004); gl.inputs['Color'].default_value = (1,1,1,1); fr = n('ShaderNodeFresnel', IOR=2.25); pane = n.shmix(fr.outputs[0], tint.outputs[0], gl.outputs[0]); wire = n.math('MULTIPLY', n.step(.0016, .0008, n.math('ABSOLUTE', n.attr('wire'))), .75); pane = n.shmix(wire, pane, frit.outputs[0])
    sh = n.shmix(inn, b.outputs[0], frit.outputs[0]); sh = n.shmix(clear, sh, pane); bk = n('ShaderNodeBsdfDiffuse', Color=(.004,.004,.005,1)); n.out(n.shmix(n.step(.007, .0055, n.math('ABSOLUTE', n.math('SUBTRACT', g, .0062))), sh, bk.outputs[0])); M['cabin'] = m
    M['trim'], n, b = pbr('trim', (.012,.012,.014), .45); n.put(b.inputs['Normal'], n.bump(n.noise(300, 2), .0002, .5)); M['well'], _, _ = pbr('well', (.006,.006,.007), .9)
    M['tyre'], n, b = pbr('tyre', (.017,.016,.017), .72); d = n.step(.42, .75, n.noise(16, 6, .7)); n.put(b.inputs['Base Color'], n.mix(n.math('MULTIPLY', d, .42), (.016,.015,.016), (.26,.20,.15)))
    M['rim'], n, b = pbr('rim', (.62,.62,.68), .20, 1.); n.put(b.inputs['Roughness'], n.math('ADD', .16, n.math('MULTIPLY', n.noise(20, 5), .14))); M['disc'], n, b = pbr('disc', (.32,.31,.32), .32, 1.); M['caliper'], n, b = pbr('caliper', (.035,.035,.045), .4, .3); M['pipe'], n, b = pbr('pipe', (.55,.52,.52), .16, 1.)
    M['seat'], n, b = pbr('seat', (.035,.026,.040), .5); M['lining'], n, b = pbr('lining', (.125,.075,.085), .55); M['hide'], n, b = pbr('hide', (.34,.135,.060), .42); M['mirror'], n, b = pbr('mirror', (.10,.09,.12), .06, 1.); M['weld'], n, b = pbr('weld', (.12,.12,.13), .4)
    # lamps: a red lens over a hot thread; the lens keeps its own reflection of the sky
    m, n, b = pbr('lamp', (.30,.004,.010), .10, Coat_Weight=1., Coat_Roughness=.02); q = n.math('ABSOLUTE', n('ShaderNodeSeparateXYZ', Vector=n('ShaderNodeUVMap').outputs[0]).outputs[1]) if False else n.math('ABSOLUTE', n.attr('mid')); core = n.step(.0085, .0025, q); fine = n('ShaderNodeTexWave', Scale=52, Vector=tc(n)).outputs[1]
    n.put(b.inputs['Emission Color'], n.mix(core, (1,.012,.030), (1,.20,.20))); n.put(b.inputs['Emission Strength'], n.math('ADD', n.math('MULTIPLY', n.math('ADD', .75, n.math('MULTIPLY', fine, .5)), .85), n.math('MULTIPLY', core, 3.6))); M['lamp'] = m
    m, n, b = pbr('plate', (.50,.55,.72), .38); sx = n('ShaderNodeSeparateXYZ', Vector=tc(n)); X, Z = sx.outputs[0], sx.outputs[2]; r = n.math('SQRT', n.math('ADD', n.math('POWER', n.math('ABSOLUTE', X), 2.), n.math('POWER', n.math('ABSOLUTE', n.math('ADD', Z, .034)), 2.))); half = n.math('MULTIPLY', n.step(.0712, .0698, r), n.step(-.0345, -.0335, Z)); n.put(b.inputs['Base Color'], n.mix(half, (.46,.50,.66), (.52,.028,.17))); M['plate'] = m
    M['front'], n, b = pbr('front', (.75,.78,.85), .06, Coat_Weight=1.); return M
def box(name, c, size, m, r=.006, root=None, rot=(0,0,0), taper=None, seg=3):
    x, y, z = [q/2 for q in size]; v = [(a*x, b*y, d*z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    if taper: v = [taper(*p) for p in v]
    o = mesh(name, v, [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], m, parent=root); o.location = c; o.rotation_euler = rot; b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = seg; b.harden_normals = True; return o
def lathe(name, prof, x0, y0, z0, side, m, seg=160, root=None, wave=None):
    """profile (out along the axle, radius) turned round the axle"""
    p = np.array(prof, float); a = np.linspace(0, 2*np.pi, seg, endpoint=False); R = p[:, 1][:, None]+(wave(p, a) if wave else 0)+0*a[None]; v = np.stack([np.broadcast_to(side*p[:, 0][:, None], R.shape), np.sin(a)*R, np.cos(a)*R], -1).reshape(-1, 3); f = grid_faces(len(p), seg, True); o = mesh(name, v, f if side < 0 else f[:, ::-1], m, parent=root); o.location = (x0, y0, z0); return o
def curve(pts, s, n):
    p = np.array(pts, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.linspace(0, d[-1], n); q = np.stack([np.interp(t, d, p[:, i]) for i in range(p.shape[1])], -1); return gauss(q, s, 0, mode='reflect')
# ---------------------------------------------------------------- the shell
def shell(M, root, open_=0.):
    ys = np.unique(np.round(np.concatenate([np.arange(-2.06, 2.13, .0085), -2.06+.055*(1-np.cos(np.linspace(0, np.pi/2, 12))), 2.13-.06*(1-np.cos(np.linspace(0, np.pi/2, 12)))]), 5)); seg = [18, 32, 22, 44, 54]
    fy = [f[0] for f in FR]; rows = np.array([[[pchip(fy, [f[r+1][c] for f in FR], y) for c in (1, 0)] for r in range(4)] for y in ys])    # (ny, 4, [x, z])
    rise = np.array([.030*(math.exp(-((y-1.30)/.36)**2)+.75*math.exp(-((y+1.46)/.40)**2)) for y in ys]); rows[:, 3, 1] += rise*.8; rows[:, 3, 0] += rise*.9
    c4 = np.stack([np.full(len(ys), .46), rows[:, 3, 1]+.034-rise*.8*.75], -1); c5 = np.stack([np.zeros(len(ys)), c4[:, 1]+.012], -1); ctl = np.concatenate([rows, c4[:, None], c5[:, None]], 1); S, par = [], []
    for k, m in enumerate(seg):
        t = np.arange(m)/m; S.append(ctl[:, k, None]*(1-t)[None, :, None]+ctl[:, k+1, None]*t[None, :, None]); par.append(k+t)
        if k in (1, 2): S[-1][..., 0] += (4*t*(1-t)*(.012, .010)[k-1])[None]
        if k == 3: S[-1][..., 1] += 4*t*(1-t)*.008
    S = np.concatenate(S+[ctl[:, 5:6]], 1); par = np.concatenate(par+[[5.]]); full = np.concatenate([S, (S[:, ::-1]*np.array([-1, 1]))[:, 1:]], 1); par = np.concatenate([par, 10-par[::-1][1:]]); full = gauss(full, .62, 1, mode='reflect'); n = full.shape[1]
    # blisters over the wheels
    pp = np.minimum(par, 10-par); wt = np.where(pp <= 2, smooth(.6, 1.1, pp), smooth(2.95, 2.55, pp))
    for ax in AXLES:
        rho = np.hypot(ys[:, None]-ax, full[..., 1]-WH); goal = .950-.20*np.maximum(rho-HOLE, 0)-3.2*np.maximum(rho-HOLE, 0)**2; ab = np.abs(full[..., 0]); k = .009; soft = np.logaddexp(ab/k, goal/k)*k; full[..., 0] = np.sign(full[..., 0])*(ab+(soft-ab)*wt[None]*(rho < .75))
    # round the two ends
    tg = np.gradient(full, axis=1); nr = np.stack([tg[..., 1], -tg[..., 0]], -1); nr /= np.linalg.norm(nr, axis=-1, keepdims=True)+1e-9; e = np.minimum((ys+2.06)/.055, (2.13-ys)/.06); e = np.clip(e, 0, 1); ins = (1-np.sqrt(np.clip(1-(1-e)**2, 0, 1)))*np.where(ys < 0, .055, .06)*.8; full -= nr*ins[:, None, None]
    x, z = full[..., 0], full[..., 1]; Y = np.broadcast_to(ys[:, None], x.shape).copy(); side = pp[None] < 3.02
    ik = np.where(side, np.minimum.reduce([poly(q, .010, Y, z) for q in GILLS]), 9.); x = x-np.sign(x)*.030*smooth(.003, -.006, ik)*side; hd = np.where(side, poly([(-.33, .668), (-.17, .668), (-.17, .692), (-.33, .692)], .011, Y, z), 9.); x = x-np.sign(x)*.014*smooth(.002, -.008, hd)
    door = np.where(side, poly(DOOR, .035, Y, z), 9.); hood = np.where(~side, poly([(-.64, 1.02), (.64, 1.02), (.54, 2.00), (-.54, 2.00)], .05, x, Y), 9.); mouth = np.minimum(*[poly([(q*.16, 1.62), (q*.34, 1.62), (q*.38, 1.2), (q*.20, 1.2)], .015, x, Y) for q in (-1, 1)]); under = poly([(-.60, -1.52), (.60, -1.52), (.60, .86), (-.60, .86)], .04, x, Y); ik = np.minimum(ik, np.where(~side, np.minimum(mouth, under), 9.))
    r1 = rows[:, 1, 1][:, None]; tl = np.where(pp[None] < 2.6, z-r1-.004, 9.); bump = np.where(side, np.where(ys < 0, -1.93-ys, ys-1.86)[:, None]*1., 9.); bump = np.where((z > .33), bump, 9.)
    v = np.stack([x, bow(x, Y), z], -1); fc = grid_faces(len(ys), n); cy, cz = Y.ravel()[fc].mean(1), z.ravel()[fc].mean(1); cx = np.abs(x.ravel()[fc]).mean(1); cut = np.zeros(len(fc), bool); V = v.reshape(-1, 3).copy(); lips = []
    cabin = (cx < .56) & (cz > .7) & (cy > -.80) & (cy < .42)
    for ax in AXLES: cut |= (np.hypot(cy-ax, cz-WH) < HOLE) & (cx > .5)
    kept = np.zeros(len(V), bool); kept[fc[~cut].ravel()] = True; gone = np.zeros(len(V), bool); gone[fc[cut].ravel()] = True; edge = np.nonzero(kept & gone)[0]
    for ax in AXLES:
        a = edge[np.abs(Y.ravel()[edge]-ax) < .5]; dy, dz = Y.ravel()[a]-ax, V[a, 2]-WH; r = np.hypot(dy, dz); V[a, 1] += dy*(HOLE/r-1); V[a, 2] = WH+dz*HOLE/r
        for sg in (-1, 1): q = a[np.sign(V[a, 0]) == sg]; th = np.arctan2(V[q, 1]-ax, V[q, 2]-WH); o = np.argsort(th); lips.append((ax, sg, th[o], np.abs(V[q, 0])[o]))
    at = dict(door=door, hood=hood, trimline=tl, bumper=bump, intake=ik, handle=hd, field=np.full(x.shape, 9.)); swing = (cz > .2) & (np.abs(cy-.13) < .60) & (x.ravel()[fc].mean(1) < -.56) & (np.where(cz > .72, -1, door.ravel()[fc].mean(1)) < 0) if open_ else np.zeros(len(fc), bool)
    mesh('shell', V, fc[~cut & ~cabin & ~swing], M['paint'], attrs=at, parent=root)
    if open_: leaf(M, root, V, fc[swing & ~cut & ~cabin], at, open_)
    # the two ends, row by row from side to side
    for end in (0, -1):
        half = full[end][:n//2+1]; xs, zs = half[:, 0], half[:, 1]; o = np.argsort(zs); xs, zs = xs[o], zs[o]; u = np.linspace(-1, 1, 260); X = u[None]*xs[:, None]; Z = np.broadcast_to(zs[:, None], X.shape); y0 = ys[end]
        if end == 0: fld = poly([(-.862, .474), (.862, .474), (.885, .50), (.868, .668), (-.868, .668), (-.885, .50)], .014, X, Z); off = .040*smooth(.003, -.010, fld); low = Z-.36; seam = np.full(X.shape, 9.)
        else: fld = poly([(-.72, .325), (.72, .325), (.72, .43), (-.72, .43)], .014, X, Z); off = -.02*smooth(.003, -.010, fld); low = Z-.30; seam = np.full(X.shape, 9.)
        nine = np.full(X.shape, 9.); f = grid_faces(*X.shape); mesh('end', np.stack([X, bow(X, np.full(X.shape, y0))+off, Z], -1).reshape(-1, 3), f if end == 0 else f[:, ::-1], M['paint'], attrs=dict(door=nine, hood=nine, trimline=low, bumper=nine, intake=nine, handle=nine, field=fld), parent=root)
    for ax, sg, th, xx in lips:        # rolled edge of the wheel's hole, and the dark behind it
        t = np.linspace(th[0], th[-1], 150); xr = gauss(np.interp(t, th, xx), 3, 0); q = np.linspace(0, 2*np.pi, 14, endpoint=False); rr = HOLE-.004+.0085*np.cos(q)[None]; vx = xr[:, None]-.006+.0105*np.sin(q)[None]
        v = np.stack([sg*vx, ax+np.sin(t)[:, None]*rr, WH+np.cos(t)[:, None]*rr], -1).reshape(-1, 3); mesh('lip', v, grid_faces(150, 14, True), M['paint'], attrs=dict(trimline=v[:, 2]-.362, **{q: np.full(len(v), 9.) for q in ('door', 'hood', 'bumper', 'intake', 'handle', 'field')}), parent=root)
        w = np.stack([np.stack([sg*(xr if k == 0 else np.full(150, .55)), ax+np.sin(t)*HOLE, WH+np.cos(t)*HOLE], -1) for k in (0, 1)]).reshape(-1, 3); mesh('well', w, grid_faces(2, 150), M['well'], parent=root); a = np.linspace(0, 6.283, 40)[:-1]; mesh('wellback', np.concatenate([[(sg*.55, ax, WH)], np.stack([np.full(39, sg*.55), ax+np.sin(a)*.40, WH+np.cos(a)*.40], -1)]), [(0, i+1, (i+1) % 39+1) for i in range(39)], M['well'], parent=root)
HINGE = (-.885, .705, 0.)
def leaf(M, root, V, f, at, deg):
    """the left door, swung out on its front edge: the shell's own skin outside, a lining inside, the rim between them. Its window is let down"""
    o = bpy.data.objects.new('door', None); bpy.context.scene.collection.objects.link(o); o.parent = root; o.location = HINGE; o.rotation_euler = (0, 0, -math.radians(deg)); H = np.array(HINGE); us = np.unique(f); k = np.full(len(V), -1); k[us] = np.arange(len(us)); v = V[us]-H; f = k[f]
    mesh('skin', v, f, M['paint'], attrs={a: np.asarray(x).ravel()[us] for a, x in at.items()}, parent=o); w = v.copy(); w[:, 0] = np.where(w[:, 2] < .74, w[:, 0]+.062, np.maximum(w[:, 0], -.79-H[0])); w[:, 2] = np.minimum(w[:, 2], .762); mesh('lining', w, f[:, ::-1], M['lining'], parent=o)
    e = np.concatenate([f[:, [a, (a+1) % 4]] for a in range(4)]); key = np.sort(e, 1); _, first, cnt = np.unique(key, axis=0, return_index=True, return_counts=True); b = e[first[cnt == 1]]; n = len(v); mesh('rim', np.concatenate([v, w]), np.stack([b[:, 0], b[:, 1], b[:, 1]+n, b[:, 0]+n], -1), M['trim'], smooth_=False, parent=o)
    box('armrest', (.115, -.50, .565), (.075, .46, .055), M['hide'], .02, o, seg=4); box('pocket', (.10, -.55, .34), (.05, .62, .12), M['hide'], .02, o, seg=4); box('pull', (.125, -.35, .665), (.025, .13, .022), M['pipe'], .008, o); return o
def cabin(M, root, open_=0.):
    base = dict(rb=(-1.66, .725, .775), fb=(1.00, .705, .742)); lv = [((-1.66, .725, .770), (1.00, .705, .735)), ((-.95, .47, 1.08), (.01, .47, 1.08)), ((-.86, .38, 1.118), (-.09, .38, 1.118)), ((-.478, .001, 1.140), (-.472, .001, 1.140))]; cnt = (170, 300, 166, 300); tr = [np.arange(92)/92, np.arange(13)/13, np.linspace(0, 1, 44)]
    P, A, SD, UP = [], [], [], []
    for k in range(3):
        for t in tr[k]:
            (yb, wb, zb), (yf, wf, zf) = [tuple((1-t)*np.array(lv[k][i])+t*np.array(lv[k+1][i])) for i in (0, 1)]; ring = []; full = math.sin(math.pi*t) if k == 0 else 0
            for sd, (a, b) in enumerate((((-wb, yb, zb), (wb, yb, zb)), ((wb, yb, zb), (wf, yf, zf)), ((wf, yf, zf), (-wf, yf, zf)), ((-wf, yf, zf), (-wb, yb, zb)))):
                s = np.arange(cnt[sd])/cnt[sd]; q = np.array(a)[None]*(1-s)[:, None]+np.array(b)[None]*s[:, None]; bl = 4*s*(1-s)
                if sd == 0: q[:, 1] -= bl*(.030+.02*full)*(1 if k < 2 else 1-t); q[:, 2] += bl*.012*full
                if sd == 2: q[:, 1] += bl*(.075+.02*full)*(1 if k < 2 else 1-t); q[:, 2] += bl*.012*full
                if sd in (1, 3): q[:, 0] += (1 if sd == 1 else -1)*(.034*full+.016*bl*(k == 0)); 
                ring.append(q)
            q = np.concatenate(ring)
            if k == 2: q[:, 2] = 1.118+.022*np.clip(1-(q[:, 0]/.38)**2, 0, 1)*np.clip(1-((q[:, 1]+.475)/.40)**2, 0, 1)
            P.append(q)
    P = np.array(P); P = gauss(gauss(P, 2.6, 1, wrap=True), 2.2, 0, mode='reflect'); h, w = P.shape[:2]; sid = np.repeat(np.arange(4), cnt); up = np.concatenate([tr[0], 1+tr[1], 2+tr[2]])[:, None]*np.ones(w)[None]; al = np.concatenate([np.arange(c)/c for c in cnt])[None]*np.ones(h)[:, None]
    g = np.full((h, w), 9.); wire = np.full((h, w), 9.); wall = up < 1; X, Y = P[..., 0], P[..., 1]
    sl = up*.745; r = poly([(-.61, .055), (.61, .055), (.385, .70), (-.385, .70)], .04, X, sl); on = wall & (sid[None] == 0); g = np.where(on, r, g); wire = np.where(on, (sl-.12+.0225) % .045-.0225, wire); wire = np.where((sl > .10) & (sl < .62) & (np.abs(X) < .60-.33*sl-.03), wire, 9.)
    sf = up*1.02; g = np.where(wall & (sid[None] == 2), poly([(-.635, .05), (.635, .05), (.42, .965), (-.42, .965)], .04, X, sf), g)
    f = al.copy(); f[:, sid == 3] = 1-f[:, sid == 3]; f = np.where(np.isin(sid, (1, 3))[None], f, 0); mid = lambda a, u: (-1.66+2.66*a)*(1-u)+(-.95+.96*a)*u
    pane = lambda c: [(mid(a, u), u*.41) for a, u in c]; q1 = poly(pane([(.175, .16), (.385, .16), (.365, .87), (.10, .87)]), .022, mid(f, up), up*.41); q2 = poly(pane([(.415, .16), (.865, .16), (.935, .87), (.395, .87)]), .022, mid(f, up), up*.41); g = np.where(wall & np.isin(sid, (1, 3))[None], np.minimum(q1, q2), g)
    f4 = grid_faces(h, w, True)
    if open_: hole = np.where((up < 1) & (sid[None] == 3), poly(pane([(.40, -.2), (.905, -.2), (.945, .90), (.38, .90)]), .02, mid(f, up), up*.41), 9.); f4 = f4[~(hole.ravel()[f4].mean(1) < 0)]
    mesh('cabin', P.reshape(-1, 3), f4, M['cabin'], attrs=dict(glass=g, wire=wire), parent=root)
def lamps(M, root):
    def bar(x0, x1, z, th):
        n = max(8, int(abs(x1-x0)/.01)); xs = np.linspace(x0, x1, n); q = np.linspace(0, 2*np.pi, 28, endpoint=False); c, s = np.cos(q), np.sin(q); py = np.sign(c)*np.abs(c)**.6*.016; pz = np.sign(s)*np.abs(s)**.55*th/2; e = np.minimum(xs-x0, x1-xs); sc = np.sqrt(np.clip(1-(1-np.clip(e/.012, 0, 1))**2, 0, 1))*.9+.1*(e > 0); sc[0] = sc[-1] = .02
        v = np.stack([np.broadcast_to(xs[:, None], (n, 28)), bow(xs, np.full(n, -2.062))[:, None]+.012+py[None]*sc[:, None], z+pz[None]*sc[:, None]], -1); mesh('lampbar', v.reshape(-1, 3), grid_faces(n, 28, True), M['lamp'], attrs=dict(mid=np.broadcast_to(pz[None], (n, 28))), parent=root)
    for z in (.629, .5725, .516):
        for g in (-1, 1): bar(*sorted((g*.475, g*.852)), z, .035)
    bar(-.442, .442, .5725, .035)
    for z in (.601, .544):
        for g in (-1, 1): box('fin', (g*.663, -2.036, z), (.38, .034, .0045), M['trim'], .0015, root, rot=(0, 0, g*.075))
    for x in (-.459, .459): box('post', (x, -2.034, .571), (.014, .03, .178), M['trim'], .002, root)
def small(M, root, open_=0.):
    # ducktail over the tail
    sec = np.array([(-1.70, .775), (-1.80, .806), (-1.95, .824), (-2.098, .832), (-2.102, .822), (-2.06, .790), (-2.0, .760)]); d = np.concatenate([sec, sec[:1]]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]); t = np.linspace(0, L[-1], 90, endpoint=False); p = np.stack([np.interp(t, L, d[:, i]) for i in (0, 1)], -1); p = gauss(p, 1.1, 0, wrap=True); xs = np.linspace(-.79, .79, 180); lw = smooth(.80, .60, np.abs(xs))*.97+.03; v = np.stack([np.broadcast_to(xs[:, None], (180, 90)), bow(xs, np.full(180, -2.0))[:, None]+2.0+p[None, :, 0], .770+(p[None, :, 1]-.770)*lw[:, None]], -1); mesh('ducktail', v.reshape(-1, 3), grid_faces(180, 90, True), M['lip'], parent=root)
    o = box('plate', (0, -2.070, .398), (.415, .010, .118), M['plate'], .003, root, taper=lambda x, y, z: (x*(1+.05*(1 if z > 0 else -1)), y, z)); box('platefoot', (0, -2.058, .398), (.45, .014, .150), M['trim'], .005, root)
    # under the tail
    box('diffuser', (0, -1.93, .235), (1.42, .26, .15), M['trim'], .02, root, rot=(.22, 0, 0), taper=lambda x, y, z: (x*(1 if z > 0 else .86), y, z))
    for x in (-.36, -.18, 0, .18, .36): box('fin', (x, -1.99, .195), (.009, .24, .125), M['trim'], .003, root, rot=(.10, 0, 0))
    leafs = [o for o in root.children if o.name.startswith('door')]
    for g in (-1, 1):
        old = root; n0 = set(bpy.data.objects); q = np.linspace(0, 2*np.pi, 48, endpoint=False); c, s = np.cos(q), np.sin(q); e = .5; ring = np.stack([np.sign(c)*np.abs(c)**e*.060, np.sign(s)*np.abs(s)**e*.034], -1); V = []
        for y, k in ((-1.90, 1.), (-2.112, 1.), (-2.117, .97), (-2.117, .90), (-2.112, .875), (-1.95, .85)): V.append(np.stack([g*.53+ring[:, 0]*k, np.full(48, y), .178+ring[:, 1]*(1-(1-k)*1.7)], -1))
        mesh('pipe', np.concatenate(V), grid_faces(6, 48, True), M['pipe'], parent=root); box('pipeend', (g*.53, -1.96, .178), (.10, .01, .055), M['well'], .002, root)
        box('skirt', (g*.885, -.03, .165), (.13, 1.86, .075), M['trim'], .018, root); arm = box('arm', (g*.765, .535, .790), (.15, .045, .026), M['trim'], .010, root, rot=(0, -g*.25, 0))
        box('mirrorcase', (g*.885, .53, .842), (.185, .115, .105), M['lip'], .030, root, rot=(0, 0, -g*.10), seg=5, taper=lambda x, y, z: (x*(1 if y < 0 else .80), y, z*(1 if y < 0 else .66))); box('mirrorglass', (g*.879, .4715, .842), (.150, .004, .074), M['mirror'], .0018, root, rot=(.05, 0, -g*.10+g*.16))
        if g == -1 and leafs:      # the mirror hangs on the open door
            for o in set(bpy.data.objects)-n0:
                if o.name.split('.')[0] in ('arm', 'mirrorcase', 'mirrorglass'): o.parent = leafs[0]; o.location = [p-q for p, q in zip(o.location, HINGE)]
        box('headlamp', (g*.55, 2.045, .378), (.32, .03, .075), M['front'], .012, root, rot=(0, 0, -g*.24))
    box('floor', (0, 0, .20), (1.62, 2.0, .05), M['well'], .01, root); box('tub', (0, -.05, .30), (1.08, 3.7, .16), M['well'], .02, root)
def inside(M, root):
    box('dash', (0, .60, .665), (1.18, .52, .20), M['seat'], .05, root, rot=(-.10, 0, 0), seg=5); box('hood2', (-.33, .40, .775), (.34, .16, .055), M['seat'], .022, root, seg=4); box('tunnel', (0, -.05, .43), (.20, 1.0, .22), M['seat'], .04, root); box('wallback', (0, -.78, .52), (1.12, .05, .56), M['hide'], .02, root)
    for g in (-1, 1):
        box('seatback', (g*.325, -.475, .665), (.44, .13, .50), M['hide'], .055, root, rot=(.30, 0, 0), seg=6, taper=lambda x, y, z: (x*(1 if z < 0 else .74), y, z)); box('headrest', (g*.325, -.575, .955), (.225, .085, .125), M['hide'], .036, root, rot=(.22, 0, 0), seg=6); box('cushion', (g*.325, -.15, .40), (.45, .52, .13), M['hide'], .05, root, seg=5)
        for q in (-1, 1): box('stalk', (g*.325+q*.05, -.555, .90), (.010, .010, .09), M['pipe'], .004, root, rot=(.22, 0, 0))
    a = np.linspace(0, 2*np.pi, 72, endpoint=False); q = np.linspace(0, 2*np.pi, 14, endpoint=False); R = .168+.0135*np.cos(q); v = np.stack([np.outer(np.cos(a), R), np.broadcast_to(.0135*np.sin(q), (72, 14)), np.outer(np.sin(a), R)], -1).reshape(-1, 3); f = grid_faces(72, 14, True); i = f.reshape(-1, 4); j = np.arange(14); extra = np.stack([71*14+j, 71*14+(j+1) % 14, (j+1) % 14, j], -1); wheel = mesh('steer', v, np.concatenate([i, extra]), M['seat'], parent=root); wheel.location = (-.33, .245, .775); wheel.rotation_euler = (-.42, 0, 0)
    for r in (0, 2.09, 4.19): box('steerspoke', (-.33+.08*math.sin(r+math.pi/2*0+3.14), .25, .775+.075*math.cos(r+3.14)), (.03, .012, .17), M['seat'], .004, root, rot=(-.42, r, 0))
    box('mirrorin', (0, .10, 1.035), (.20, .025, .05), M['seat'], .010, root, seg=4)
def details(M, root):
    """only with an open door: sill, side of the footwell, pillar, carpet, a small lamp in the foot room"""
    box('sill', (-.80, .13, .235), (.20, 1.20, .11), M['trim'], .015, root); box('step', (-.815, .13, .293), (.10, .80, .006), M['pipe'], .002, root); box('carpet', (0, .1, .335), (1.42, 1.4, .02), M['seat'], .005, root); box('kick', (-.68, .92, .50), (.38, .30, .46), M['seat'], .03, root); box('pillar', (-.67, -.62, .48), (.26, .42, .42), M['seat'], .03, root); box('pillartop', (-.53, -.70, .80), (.10, .25, .12), M['seat'], .02, root)
    l = bpy.data.lights.new('foot', 'POINT'); l.energy = 4; l.color = (1, .62, .32); l.shadow_soft_size = .04; o = bpy.data.objects.new('foot', l); bpy.context.scene.collection.objects.link(o); o.parent = root; o.location = (-.40, .48, .50)
def wheels(M, root):
    for ax, wd in zip(AXLES, (.275, .245)):
        for g in (-1, 1):
            c = (g*(OUT-wd/2), ax, WH); h = wd/2; pr = curve([(-h+.03, .236), (-h, .262), (-h-.004, .290), (-h+.020, .322), (-h+.05, .3295), (h-.05, .3295), (h-.020, .322), (h+.004, .290), (h, .262), (h-.012, .240), (h-.03, .232)], 2.2, 96); mark = lambda p, a, hh=h: np.where(np.abs(p[:, 0]) < hh-.03, -.0065*(np.abs(((p[:, 0]+hh) % .052)-.026) < .0045), 0)[:, None]-.0055*((np.abs(p[:, 0]) < hh-.012) & (p[:, 1] > .318))[:, None]*(np.sin(a[None]*62+np.abs(p[:, 0])[:, None]*70) > .80)-.0012*((p[:, 1] > .296) & (p[:, 1] < .3))[:, None]
            lathe('tyre', pr, *c, g, M['tyre'], 900, root, mark)
            lathe('rim', curve([(-h+.02, .232), (h-.055, .214), (h-.020, .2185), (h-.0035, .228), (h+.002, .236), (h-.004, .2415), (h-.016, .242)], 1.6, 60), *c, g, M['rim'], 220, root); lathe('barrel', [(h-.055, .2135), (-h+.02, .205), (-h+.02, .0)], *c, g, M['caliper'], 90, root)
            lathe('disc', [(h-.135, .0), (h-.135, .155), (h-.131, .158), (h-.112, .158), (h-.108, .155), (h-.108, .085), (h-.09, .080), (h-.09, 0)], *c, g, M['disc'], 120, root); lathe('hub', curve([(h-.09, .062), (h-.030, .060), (h-.018, .052), (h-.016, .030), (h-.012, .026), (h-.0105, .0)], 1.1, 40), *c, g, M['rim'], 90, root)
            box('caliper', (g*(OUT-.12), ax+.115*(1 if ax < 0 else -1), WH+.055), (.075, .075, .15), M['caliper'], .014, root, rot=((.45 if ax < 0 else -.45), 0, 0))
            for k in range(5):      # five flat spokes, wider and nearer outside, their edges rounded
                th = k/5*2*math.pi+(.33 if ax < 0 else 1.0)+.2*g; rs = np.linspace(.045, .222, 22); hw = np.interp(rs, [.045, .12, .19, .222], [.027, .0235, .028, .040]); xo = h-.034+.018*(rs-.045)/.177; q = np.linspace(0, 2*np.pi, 28, endpoint=False); cc, ss = np.cos(q), np.sin(q); pt = np.sign(cc)*np.abs(cc)**.35; px = np.sign(ss)*np.abs(ss)**.35
                loc = np.stack([g*(xo[:, None]-.016+px[None]*.016-.004*pt[None]**2*(px[None] > 0)), hw[:, None]*pt[None], np.broadcast_to(rs[:, None], (22, 28))], -1); yy = loc[..., 1]*math.cos(th)+loc[..., 2]*math.sin(th); zz = -loc[..., 1]*math.sin(th)+loc[..., 2]*math.cos(th); o = mesh('spoke', np.stack([loc[..., 0], yy, zz], -1).reshape(-1, 3), grid_faces(22, 28, True) if g > 0 else grid_faces(22, 28, True)[:, ::-1], M['rim'], parent=root); o.location = c
                b = th+.314*2; lathe('nut', [(h-.03, .0075), (h-.013, .0070), (h-.012, 0)], c[0], c[1]+math.sin(b)*.037, c[2]+math.cos(b)*.037, g, M['weld'], 12, root)
def build(at, yaw, pitch=0., roll=0., door=0., sheet=1.):
    root = bpy.data.objects.new('car', None); bpy.context.scene.collection.objects.link(root); M = materials(); inside(M, root); shell(M, root, door); cabin(M, root, door); lamps(M, root); small(M, root, door); wheels(M, root)
    if door: details(M, root)
    root.location = at; root.rotation_mode = 'YXZ'; root.rotation_euler = (pitch, -roll, yaw)
    # the evening sky's glow on its flank and tail, as a photographer would catch it with a white sheet: it shines on the car alone
    only = bpy.data.collections.new('car'); [only.objects.link(o) for o in root.children_recursive if 'mirrorglass' not in o.name and o.type == 'MESH']
    for name, p, size, e, col in (('sheet', (-5.6, -2.2, 3.1), (9.5, 3.0), 150, (1, .46, .42)), ('sheet2', (-1.0, -7.2, 3.0), (6.0, 2.2), 105, (.80, .48, .95))):
        l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = e*sheet; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.parent = root; o.location = p; from mathutils import Vector; o.rotation_euler = (Vector(p)-Vector((0, -.4, .5))).to_track_quat('Z', 'Y').to_euler(); o.light_linking.receiver_collection = only
    if door:      # the evening's light on the inside of the open door, so that its shape can be read
        inn = bpy.data.collections.new('doorin'); [inn.objects.link(o) for o in root.children_recursive if o.type == 'MESH' and o.parent and o.parent.name.startswith('door')]
        l = bpy.data.lights.new('doorlight', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = 1.4, .8; l.energy = 9; l.color = (1, .55, .40); o = bpy.data.objects.new('doorlight', l); bpy.context.scene.collection.objects.link(o); o.parent = root; p = (-1.5, -1.3, 1.5); o.location = p; o.rotation_euler = (Vector(p)-Vector((-1.1, .4, .5))).to_track_quat('Z', 'Y').to_euler(); o.light_linking.receiver_collection = inn
    return root
