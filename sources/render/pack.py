"""The circles as pictures for the page, out of the pieces. python3 pack.py ROUNDDIR OUTDIR [places]
PLACE.png the whole circle with everything unlit that depends on the founder's words; posts-done.png, posts-half.png, pier-lamps.png the same with all of them lit (only the part that differs, see PLACE.json); PLACE-map.png red: nearness, green: kind, blue: foam"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); IN, OUT = sys.argv[1:3]; WHICH = sys.argv[3:]
if len(WHICH) != 1:
    import subprocess
    for c in WHICH or ['home', 'about', 'pier', 'posts', 'kiosk']: subprocess.run([sys.executable, os.path.abspath(__file__), IN, OUT, c], check=True)
    sys.exit()
P = WHICH[0]; import bpy; f = lambda n: f'{IN}/{P}-{n}.exr'; i = bpy.data.images.load(f('lower')); WIDE = i.size[0]*2; bpy.data.images.remove(i); sys.argv += [P+'-wide', f'round={WIDE}']
from common import *
import sky, json
os.makedirs(OUT, exist_ok=True); from layers import TILES, LAP
w, h = WIDE, WIDE//3; a = np.zeros((h, w, 4), F32); sure = np.zeros((1, w, 1), F32)
for i in range(TILES):
    q = load(f(f'upper{i}')); x0 = int(max(0, i/TILES-LAP)*w); q = q[:, :w-x0]; x = (np.arange(q.shape[1])+x0+.5)/w; g = (smooth(i/TILES-LAP*.8, i/TILES+LAP*.8, x) if i else np.ones(len(x)))*(1-smooth((i+1)/TILES-LAP*.8, (i+1)/TILES+LAP*.8, x) if i < TILES-1 else 1); g = g[None, :, None].astype(F32); a[:q.shape[0], x0:x0+q.shape[1]] += q*g; sure[:, x0:x0+q.shape[1]] += g; del q
a /= np.maximum(sure, 1e-4); ex = CAMS[P+'-wide']['ex']
lo = load(f('lower')); k = h/lo.shape[0]; yy = (np.arange(h)+.5)/k-.5; y0 = np.clip(np.floor(yy).astype(int), 0, lo.shape[0]-2); fy = np.clip(yy-y0, 0, 1)[:, None, None].astype(F32); xx = (np.arange(w)+.5)*lo.shape[1]/w-.5; x0 = np.floor(xx).astype(int); fx = (xx-x0)[None, :, None].astype(F32); m = lo.shape[1]
t = 1-(np.arange(h)+.5)/h; j = smooth(25/120+.018, 25/120+.003, t).astype(F32); rows = np.nonzero(j > 0)[0]
r = lambda yi, xi: lo[yi[rows]][:, xi % m]; up = (r(y0, x0)*(1-fx)+r(y0, x0+1)*fx)*(1-fy[rows])+(r(y0+1, x0)*(1-fx)+r(y0+1, x0+1)*fx)*fy[rows]; a[rows] = a[rows]*(1-j[rows])[:, None, None]+up*j[rows][:, None, None]; del lo, up
S = np.empty((h, w, 3), F32)
AZ = ((np.arange(w)+.5)/w*2-1)*math.pi
for q in range(0, h, 64): az, el = np.meshgrid(AZ, (.5-(np.arange(q, min(h, q+64))+.5)/h)*2*math.pi/3); S[q:q+64] = sky.sky(az, el) if el.max() > -.06 else 0
base = np.empty((h, w, 3), F32)
for q in range(0, h, 128): base[q:q+128] = a[q:q+128, :, :3]+S[q:q+128]*(1-np.clip(a[q:q+128, :, 3:4], 0, 1))
del a
if P != 'posts': del S
png(f'{OUT}/{P}.png', grade(base, ex)); info = {}
def part(name, light, box):
    x0, x1, y0, y1 = box; X0, X1, Y0, Y1 = int(x0*w), int(x1*w), int((1-y1)*h), int((1-y0)*h); g = grade(light, ex)[Y0:Y1, X0:X1]; png(f'{OUT}/{P}-{name}.png', g); info[name] = [X0/w, Y0/h, X1/w, Y1/h]
cut = 25/120
if P == 'posts':
    for st in ('done', 'half'):
        l = load(f('upper-'+st)); y = 1-(np.arange(h)+.5)/h; x = (np.arange(w)+.5)/w; k = (smooth(.45, .46, x)*smooth(.64, .63, x))[None, :, None]*(smooth(cut, cut+.02, y)*smooth(.56, .55, y))[:, None, None]; L = l[..., :3]+S*(1-np.clip(l[..., 3:4], 0, 1)); part(st, base*(1-k)+L*k, (.45, .64, cut, .56))
    p = [place(-58.7+i*2.6, -3.4+.25*math.sin(i*2.1)) for i in range(5)]; info['posts'] = [math.atan2(x-EYE[0], y-EYE[1])/2/math.pi+.5 for x, y in p]
if P == 'pier':
    part('lamps', base+load(f('lamps'))[..., :3], (.44, .625, cut, .62)); q = math.radians(-20); L = []
    for i in range(7): yy = .8+i*(50.-3)/7*1.03; xx = -1.21+.42; x, y = -19.8+xx*math.cos(q)+yy*math.sin(q), -19.0-xx*math.sin(q)+yy*math.cos(q); L.append(math.atan2(x-EYE[0], y-EYE[1])/2/math.pi+.5)
    info['lamps_at'] = L
q = load(f('map')); d = np.where(q[..., 3] > .5, 1/np.maximum(q[..., 0]/np.maximum(q[..., 3], .01), .5), 0); png(f'{OUT}/{P}-map.png', np.stack([np.sqrt(np.clip(d, 0, 1)), np.round(q[..., 1]/np.maximum(q[..., 3], .01))*(q[..., 3] > .5)/8, np.clip(q[..., 2], 0, 1)], -1))
info['view'] = {d: [CAMS[f'{P}-{d}'][k] for k in ('az', 'lens', 'shift', 'size')] for d in ('wide', 'phone')}; info['sun'] = [math.degrees(SUN_AZ), math.degrees(SUN_EL)]; json.dump(info, open(f'{OUT}/{P}.json', 'w')); print(P, w, h, {k: v for k, v in info.items() if k != 'view'})
