"""Palms, dune grass and small things of the tide line. Three palms are grown once and set in many places."""
from common import *
from beach import ground
from common import along
def leaf_mats():
    m, n, b = pbr('frond', (.045,.075,.022), .42); tc = n('ShaderNodeTexCoord').outputs['Object']; c = n.mix(n.noise(2.1, 4, .6, tc), (.030,.055,.018), (.085,.105,.030)); n.put(b.inputs['Base Color'], c); t = n('ShaderNodeBsdfTranslucent', Color=(.16,.17,.035,1)).outputs[0]; n.out(n.haze(n.shmix(.36, b.outputs[0], t)))
    d, n, b = pbr('deadfrond', (.16,.095,.05), .8)
    k, n, b = pbr('trunk', (.20,.15,.115), .9); tc = n('ShaderNodeTexCoord').outputs['UV']; ln = n.attr('ring'); a = n.noise(26, 5, .65); rg = n.math('ADD', n.math('MULTIPLY', a, .8), n.math('MULTIPLY', ln, .9)); n.put(b.inputs['Base Color'], n.mix(n.step(.4, 1.3, rg), (.065,.045,.035), (.30,.23,.175))); n.put(b.inputs['Normal'], n.bump(rg, .02, .9)); n.out(n.haze(b.outputs[0])); return m, d, k
def tube(path, rad, sides, col=None):
    path = np.asarray(path, float); t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; a = np.cross(t, (0, 1, .13)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(t, a); q = np.linspace(0, 2*np.pi, sides, endpoint=False)
    v = path[:, None]+np.asarray(rad)[:, None, None]*(np.cos(q)[None, :, None]*a[:, None]+np.sin(q)[None, :, None]*b[:, None]); return v.reshape(-1, 3), grid_faces(len(path), sides, True)
def palm(k, mats, height, lean):
    r = np.random.default_rng(700+k); t = np.linspace(0, 1, 260); bow = lean*(t**1.7); path = np.stack([bow*height, .05*height*np.sin(t*2.6+k)*t, height*t*(1-.10*lean)], -1); ringp = (t*height/.085); ring = ringp-np.floor(ringp)
    rad = (.155-.055*t+.13*np.exp(-t*height/.35))*(1+.055*ring); V, Fc, M, A = [], [], [], []; v, f = tube(path, rad, 18); V.append(v); Fc.append(f); M.append(np.full(len(f), 2)); A.append(np.repeat(ring, 18)); top = path[-1]; off = len(v)
    nf = 30
    for i in range(nf):
        young = i/nf; az = i*2.39996+r.normal(0, .12); up = math.radians(78-108*young**.85+r.normal(0, 5)); L = (2.5+.9*math.sin(math.pi*min(1, .25+young)))*r.uniform(.88, 1.1); dead = young > .90
        S = 34; u = np.linspace(0, 1, S); ang = up-(1.05+.75*young)*u**1.35*(1.25 if dead else 1); step = L/(S-1); rr = np.concatenate([[0], np.cumsum(np.cos(ang[:-1])*step)]); zz = np.concatenate([[0], np.cumsum(np.sin(ang[:-1])*step)]); side = np.array([-math.sin(az), math.cos(az), 0]); out = np.array([math.cos(az), math.sin(az), 0])
        sway = .22*r.normal()*u**2; spine = top+out*rr[:, None]+np.array([0, 0, 1])*zz[:, None]+side*sway[:, None]; v, f = tube(spine, .021*(1-u)**.8+.0025, 5); V.append(v); Fc.append(f+off); off += len(v); M.append(np.full(len(f), int(dead))); A.append(np.zeros(len(v)))
        nl = 74; ul = np.linspace(.11, .995, nl); P = np.stack([np.interp(ul, u, spine[:, j]) for j in range(3)], -1); ta = np.interp(ul, u, ang); tan = out*np.cos(ta)[:, None]+np.array([0, 0, 1])*np.sin(ta)[:, None]; nor = -out*np.sin(ta)[:, None]+np.array([0, 0, 1])*np.cos(ta)[:, None]
        for sg in (-1, 1):
            ln = .62*np.sin(np.pi*np.clip(ul*.93+.06, 0, 1))**.62*r.uniform(.82, 1.1, nl)*(L/3); sweep = .55+.65*ul+r.normal(0, .06, nl); d0 = side*sg*np.cos(sweep)[:, None]+tan*np.sin(sweep)[:, None]+nor*(.30-.25*young+r.normal(0, .07, nl))[:, None]; d0 /= np.linalg.norm(d0, axis=1)[:, None]
            Q = 5; q = np.linspace(0, 1, Q); droop = (.42+.5*young+r.uniform(0, .25, nl)); pts = P[:, None]+d0[:, None]*(ln[:, None]*q[None])[..., None]; pts[..., 2] -= (ln*droop)[:, None]*q[None]**2.1*.85; wd = np.array([.55, 1, .9, .55, .03])*.017; cr = np.cross(d0, nor); cr /= np.linalg.norm(cr, axis=1)[:, None]
            ridge = pts+nor[:, None]*.006; a = pts+cr[:, None]*wd[None, :, None]; b = pts-cr[:, None]*wd[None, :, None]; v = np.stack([a, ridge, b], 2).reshape(-1, 3); idx = np.arange(nl*Q*3).reshape(nl, Q, 3); f = np.concatenate([np.stack([idx[:, :-1, j], idx[:, :-1, j+1], idx[:, 1:, j+1], idx[:, 1:, j]], -1).reshape(-1, 4) for j in (0, 1)])
            keep = r.random(nl) > (.55 if dead else .03); f = f[np.concatenate([np.repeat(keep, Q-1)]*2)]; V.append(v); Fc.append(f+off); off += len(v); M.append(np.full(len(f), int(dead))); A.append(np.zeros(len(v)))
    for i in range(7):      # nuts
        a = i*.9; c = top+np.array([math.cos(a)*.17, math.sin(a)*.17, -.17-.05*(i % 2)]); p = np.linspace(0, math.pi, 9); q = np.linspace(0, 2*np.pi, 12, endpoint=False); v = (c+np.stack([np.sin(p)[:, None]*np.cos(q)*.095, np.sin(p)[:, None]*np.sin(q)*.095, np.cos(p)[:, None]*np.ones(12)*.125], -1)).reshape(-1, 3); f = grid_faces(9, 12, True); V.append(v); Fc.append(f+off); off += len(v); M.append(np.full(len(f), 1)); A.append(np.zeros(len(v)))
    o = mesh(f'palm{k}', np.concatenate(V), np.concatenate(Fc), mats, index=np.concatenate(M), attrs=dict(ring=np.concatenate(A))); return o
#          x, y, kind, turn (degrees, which way it leans; 0 = right), size
PALMS = [(8.3, 11.6, 0, 158, 1.0), (10.9, 13.4, 1, 20, 1.02), (13.4, 17.5, 2, 200, .95)]
PALMS += [(*place(u, s), k, turn, size) for u, s, k, turn, size in ((-24.5, -14.5, 1, 150, .95), (-22, -17, 0, 200, .9), (-12, -19, 2, 60, 1.), (-47, -14.0, 0, 145, .92), (-44, -16.5, 2, 20, 1.), (-30, -20, 1, 90, 1.05), (-103.5, -16.2, 1, 170, .9), (-106.5, -18.5, 0, 215, .82), (-96, -19, 2, 100, 1.), (-78, -21, 0, 130, 1.05), (-70, -18, 1, 190, .95))]
# groups on the dunes behind, seen when one turns round
PALMS += [(*place(u, s), k, turn, size) for u, s, k, turn, size in ((-6, -31, 0, 40, 1.1), (-9, -33.5, 1, 170, 1.0), (-7.5, -36, 2, 260, .85), (-24, -39, 1, 120, 1.15), (-27, -37, 2, 300, .95), (-41, -33, 0, 80, 1.05), (-43.5, -35.5, 1, 200, .9), (-40.5, -38, 2, 10, 1.1), (-57, -42, 1, 150, 1.2), (-60, -40, 0, 330, .95), (-73, -34, 2, 60, 1.05), (-75.5, -36, 0, 190, 1.15), (-89, -38, 1, 110, 1.1), (-92, -36.5, 2, 250, .9), (-104, -33, 0, 20, 1.1), (-107, -35, 1, 160, 1.2), (-126, -27, 2, 140, 1.0), (-129, -29.5, 0, 60, 1.1), (-131, -21, 1, 220, .85), (12, -30, 1, 90, 1.1), (15, -33, 0, 230, .95))]
def palms():
    mats = leaf_mats(); kinds = [palm(0, mats, 6.6, .30), palm(1, mats, 7.9, .16), palm(2, mats, 7.1, .10)]; r = np.random.default_rng(8); far = []
    for _ in range(4000):
        x, y = r.uniform(-10, 330), r.uniform(60, 420); s = float(seaward(np.array([x]), np.array([y]))[0])
        if -40 < s < -9 and len(far) < 95 and all((x-a)**2+(y-b)**2 > 9 for a, b, *_ in far): far.append((x, y, int(r.integers(3)), r.uniform(0, 360), r.uniform(.8, 1.35)))
    for i, (x, y, k, turn, size) in enumerate(PALMS+far):
        o = kinds[k] if i < 3 and False else bpy.data.objects.new(f'p{i}', kinds[k].data); bpy.context.scene.collection.objects.link(o); o.location = (x, y, float(ground(np.array([x]), np.array([y]))[0])-.12); o.rotation_euler = (0, 0, math.radians(turn)); o.scale = (size,)*3
    for o in kinds: bpy.data.objects.remove(o)
def grass():
    """tufts at the palms' feet and on the headland"""
    r = np.random.default_rng(9); V, Fc = [], []; off = 0; spots = [(px+r.normal(0, .42), py+r.normal(0, .42), 1.) for px, py, *_ in PALMS for _ in range(13)]+[(*place(r.uniform(-125, 6), r.uniform(-22, -14)), 1.2) for _ in range(190)]
    for _ in range(46):      # whole beds of dune grass farther up
        u, s = r.uniform(-135, 20), r.uniform(-46, -19); spots += [(*place(u+r.normal(0, 1.5), s+r.normal(0, .8)), r.uniform(1.0, 1.9)) for _ in range(int(r.integers(9, 26)))]
    for x, y, k in spots:
        z = float(ground(np.array([x]), np.array([y]))[0]); nb = int(r.integers(26, 60)); a = r.uniform(0, 6.283, nb); L = r.uniform(.16, .55, nb)*k; q = np.linspace(0, 1, 7); tilt = r.uniform(.05, .55, nb); p0 = np.stack([x+r.normal(0, .05, nb), y+r.normal(0, .05, nb), np.full(nb, z-.02)], -1); d = np.stack([np.cos(a), np.sin(a), 0*a], -1)
        c = p0[:, None]+d[:, None]*(L[:, None]*(tilt[:, None]*q+.55*q**2.2))[..., None]; c[..., 2] += L[:, None]*(q-.33*q**2.6); w = .0032*(1-q**2)+.0003; side = np.stack([-np.sin(a), np.cos(a), 0*a], -1); v = np.stack([c+side[:, None]*w[None, :, None], c-side[:, None]*w[None, :, None]], 2).reshape(-1, 3); i = np.arange(nb*14).reshape(nb, 7, 2)
        f = np.stack([i[:, :-1, 0], i[:, :-1, 1], i[:, 1:, 1], i[:, 1:, 0]], -1).reshape(-1, 4); V.append(v); Fc.append(f+off); off += len(v)
    m, n, b = pbr('grass', (.13,.12,.045), .6); t = n('ShaderNodeBsdfTranslucent', Color=(.30,.24,.08,1)).outputs[0]; n.out(n.shmix(.4, b.outputs[0], t)); mesh('grass', np.concatenate(V), np.concatenate(Fc), m)
def litter():
    """pebbles, bits of shell and a few strands of weed along the last high water"""
    r = np.random.default_rng(10); V, Fc, M = [], [], []; off = 0; p = np.linspace(0, math.pi, 7); q = np.linspace(0, 2*np.pi, 10, endpoint=False); ball = np.stack([np.sin(p)[:, None]*np.cos(q), np.sin(p)[:, None]*np.sin(q), np.cos(p)[:, None]*np.ones(10)], -1).reshape(-1, 3); bf = grid_faces(7, 10, True)
    e0 = float(along(*EYE))
    for i in range(520):
        u = e0+r.uniform(-9, 24); s = -5.6+r.normal(0, .5)+.5*math.sin(u*.8) if i < 380 else r.uniform(-12, -3); x, y = T*u+NN*(s+SHORE)
        if math.hypot(x-EYE[0], y-EYE[1]) < 1.3: continue
        k = r.lognormal(-5.0, .45); z = float(ground(np.array([x]), np.array([y]), True)[0]); a = r.uniform(0, 6.28); v = ball*(k, k*r.uniform(.55, .9), k*r.uniform(.3, .6)); v = np.stack([v[:, 0]*math.cos(a)-v[:, 1]*math.sin(a)+x, v[:, 0]*math.sin(a)+v[:, 1]*math.cos(a)+y, v[:, 2]+z+k*.12], -1); V.append(v); Fc.append(bf+off); off += len(v); M.append(np.full(len(bf), int(r.random() < .35)))
    a, _, _ = pbr('pebble', (.10,.085,.085), .45); b, _, _ = pbr('shell', (.62,.52,.46), .35); mesh('litter', np.concatenate(V), np.concatenate(Fc), [a, b], index=np.concatenate(M))
