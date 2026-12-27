"""The finished stills out of the layers. python3 compose.py LAYERDIR OUTDIR [cameras]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); IN, OUT = sys.argv[1:3]; WHICH = sys.argv[3:]
if len(WHICH) != 1:      # the hour belongs to the camera, so each picture is its own run
    import subprocess
    for c in WHICH or [f'{p}-{d}' for d in ('wide', 'phone') for p in ('home', 'about', 'pier', 'posts', 'kiosk')]: subprocess.run([sys.executable, os.path.abspath(__file__), IN, OUT, c], check=True)
    sys.exit()
from common import *
import sky
from beach import ground
c = WHICH[0]; f = lambda n: f'{IN}/{c}-{n}.exr'; SHOW = os.environ.get('STEPS', 'done done half todo todo').split()
def column(i):
    """where post i stands in the picture, 0..1 from the left"""
    x, y = place(-58.7+i*2.6, -3.4+.25*math.sin(i*2.1)); a = math.atan2(x-EYE[0], y-EYE[1])-math.radians(CAMS[c]['az']); w, h = CAMS[c]['size']; return .5+math.tan(a)*CAMS[c]['lens']/36*max(w, h)/w
if c.startswith('posts'):
    base = load(f('plate-todo')); h, w = base.shape[:2]; x = (np.arange(w)+.5)/w; p = [column(i) for i in range(len(SHOW))]; cut = [(a+b)/2 for a, b in zip(p, p[1:])]; edge = [-1]+cut+[2]; out = base.copy(); print('posts at', np.round(p, 3))
    ys, xs = np.nonzero(load(f('plate-done'))[..., 3] > 0) if 'done' in SHOW else (None, None)
    for i, st in enumerate(SHOW):
        if st == 'todo': continue
        soft = lambda e: max(.0015, .08*min([abs(e-q) for q in p])); m = smooth(edge[i]-soft(edge[i]), edge[i]+soft(edge[i]), x)*(1-smooth(edge[i+1]-soft(edge[i+1]), edge[i+1]+soft(edge[i+1]), x)); l = load(f('plate-'+st)); have = (l[..., 3:4] > 0) | (base[..., 3:4] <= 0)
        r = (.18, .88, 0, .66) if c == 'posts-wide' else (0, 1, .28, .72); yy = 1-(np.arange(h)+.5)/h; g = smooth(r[0], r[0]+.05, x)*(1-smooth(r[1]-.05, r[1], x)) if r[0] > 0 else np.ones(w); v = (smooth(r[2], r[2]+.05, yy) if r[2] > 0 else np.ones(h))*(1-smooth(r[3]-.03, r[3], yy)); k = (m*g)[None, :, None]*v[:, None, None]*have; out = out+(l-base)*k
    a = out
else: a = load(f('plate'))
h, w = a.shape[:2]; a = a[..., :3]+sky.sky(*rays(c, w, h))*(1-np.clip(a[..., 3:4], 0, 1))
if os.path.exists(f('lamps')): a = a+load(f('lamps'))[..., :3]
if os.path.exists(f('palms')): q = load(f('palms')); a = a*(1-np.clip(q[..., 3:4], 0, 1))+q[..., :3]
os.makedirs(OUT, exist_ok=True); n = dict(pier='projects', posts='roadmap', kiosk='get-the-coin').get(c.split('-')[0], c.split('-')[0]); png(f'{OUT}/beachview-{n}-{c.split("-")[1]}.png', grade(a, CAMS[c]['ex'])); print(c)
