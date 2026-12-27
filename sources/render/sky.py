"""The sky as numbers: a colour for every direction, all of our own making. python sky.py OUT.png 800 pier-wide: a quick picture for that camera.
The stripes of the sun are thin, uneven bands of cloud in front of it; nothing is drawn as a line."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
D = 180/math.pi
GAIN = np.array((.50,.46,.50), F32)
def ramp(x, *st):
    p = [a for a, _ in st]; c = np.array([b for _, b in st], F32); return np.stack([np.interp(x, p, c[:, i]) for i in range(3)], -1).astype(F32)
def clear(az, el):
    """the sky without cloud"""
    e = np.maximum(el*D, 0); da = np.abs((az-SUN_AZ+math.pi) % (2*math.pi)-math.pi)*D
    near = ramp(e, (0, (1.00,.36,.115)), (5, (1.02,.33,.13)), (11, (.98,.235,.19)), (17, (.68,.115,.27)), (24, (.31,.066,.30)), (34, (.140,.047,.235)), (60, (.062,.036,.150)), (90, (.036,.028,.105)))
    far = ramp(e, (0, (.46,.165,.24)), (6, (.42,.135,.27)), (12, (.27,.090,.28)), (21, (.130,.058,.225)), (45, (.060,.040,.145)), (90, (.036,.028,.105)))
    back = ramp(e, (0, (.115,.085,.19)), (7, (.20,.10,.23)), (16, (.15,.075,.21)), (35, (.07,.047,.155)), (90, (.036,.028,.105)))
    w = np.exp(-(da/34)**2)[..., None]; b = smooth(70, 160, da)[..., None]; c = near*w+far*(1-w); c = c*(1-b)+back*b
    dusk = ramp(e, (0, (.62,.185,.14)), (3, (.60,.150,.165)), (8, (.38,.085,.20)), (15, (.175,.055,.205)), (25, (.075,.038,.160)), (45, (.034,.026,.105)), (90, (.018,.017,.070)))*(.30+.70*w)+np.array((.020,.012,.045), F32)*(1-w); k = float(smooth(.35, 1., HOUR)); c = c*(1-.42*HOUR)*(1-k)+dusk*k
    cosg = np.clip(np.sin(el)*math.sin(SUN_EL)+np.cos(el)*math.cos(SUN_EL)*np.cos(az-SUN_AZ), -1, 1); g = np.arccos(cosg)*D
    c = c+(1-.80*smooth(.3, 1, HOUR))*np.array((1.0,.40,.12), F32)*(.62*np.exp(-np.maximum(g-SUN_R*D, 0)/3.2)+.30*np.exp(-g/15))[..., None]
    return c.astype(F32), g, da
def sun(az, el, g):
    """disc: pale gold at its top, hot pink at its foot, where the air is thickest; its rim trembles a little"""
    x = (az-SUN_AZ)*np.cos(el)*D; y = (el-SUN_EL)*D; R = SUN_R*D; edge = .10*perlin(el*D*2.6, az*0+3.1, 40)*smooth(7, 0, el*D)
    r = np.hypot(x+edge, y); a = smooth(R+.045, R-.045, r); t = y/R
    c = ramp(t, (-1, (1.9,.12,.44)), (-.55, (2.6,.27,.36)), (-.1, (3.9,.86,.24)), (.4, (4.6,1.50,.33)), (1, (4.6,1.72,.46)))
    limb = .80+.20*np.sqrt(np.clip(1-(r/R)**2, 0, 1)); return c*limb[..., None], a
# height, half thickness, middle, half length (degrees), and how whole it is (1 unbroken): no two alike, two lie close together, one is only a thread
LAYERS = [(12.2, .10, 3., 9., .75), (10.65, .27, -3., 14., .75), (9.55, .13, 5., 10., .6), (8.10, .46, 1., 18., .85), (6.50, .32, -4., 17., .70), (5.05, .70, 3., 22., .92), (3.45, .46, -2., 21., .75), (2.45, .24, 7., 16., .6), (1.10, .62, 0., 28., .9)]
def bands(az, el, g):
    """opacity and light of the stratus before the sun: nine thin layers, thicker towards the sea, each a drift of cloud with holes, torn ends and billows. Thin places let the light through, thick ones are dark"""
    x = (az-SUN_AZ)*D; y = el*D; r = np.random.default_rng(12); wx = fbm(x/5, y/2.1, 4, 50); wy = .30*fbm(x/9, y/2.4, 4, 52)+.13*fbm(x/2.2, y/.8, 4, 54)
    R1 = r.uniform(-.020, .020, len(LAYERS))
    def dens(x, y):
        b = np.zeros(x.shape, F32); yy = y+wy
        for k, (yc, th, x0, half, whole) in enumerate(LAYERS):
            run = fbm(x/7.5+k*7.7, y*0+k*3.3, 4, 60+k); ends = smooth(1.3, .35, np.abs(x-x0)/half+.45*fbm(x/4+k, y/.9, 4, 80)); torn = whole+(1-whole)*smooth(-.24, .10, fbm(x/2.7+k*11.3, y/1.6+k*2.1, 4, 90+k)); ends = ends*torn; t = th*np.clip(1+1.7*run+.5*fbm(x/1.7+k*3.1, y*0+k, 3, 70+k), .22, 2.4); d = yy-yc-R1[k]*x
            b = np.maximum(b, np.exp(-np.abs(d/np.where(d > 0, t*1.15, t*.80))**2.2)*ends*(.62+.045*k))
        big = fbm(x/3.4+wx*.9, y/.85, 6, 100, .56); puff = 1-2*np.abs(fbm(x/1.15+wx*1.6, y/.42+wx*.5, 5, 110, .55)); m = np.minimum(b*2, 1); return b*1.22+.46*big*m+.17*puff*m
    q = dens(x, y); tx, ty = -x, SUN_EL*D-y; l = .22/(np.hypot(tx, ty)+1.5)
    q2 = dens(x+tx*l, y+ty*l); o = smooth(.26, .98, q)*np.clip(.92+.75*fbm(x/4.2+3, y/1.3, 4, 118), .35, 1); lit = np.clip(.42+(q-q2)*1.5, 0, 1); return np.clip(o*1.02, 0, .97), lit
def high(az, el, g):
    """high cloud: rippled fields on a plane far above, lit from below by the low sun; one side of every heap is in shade"""
    e = np.maximum(np.sin(el), .012); h = 1/(e+.035); X = np.sin(az)*np.cos(el)*h; Y = np.cos(az)*np.cos(el)*h
    ca, sa = math.cos(.42), math.sin(.42); U = X*ca-Y*sa; V = X*sa+Y*ca
    def dens(U, V):
        wx = fbm(U*.35+5, V*.35, 4, 120); wy = fbm(U*.35-8, V*.35+4, 4, 125); big = fbm(U*.23+wx*.6+2.2, V*.34+wy*.6+.7, 5, 130)
        streak = fbm(U*.55+wx*1.3, V*2.1+wy*1.6, 6, 140, .56); heap = fbm(U*2.3+wx*2.2, V*3.6+wy*2.2, 5, 150, .55); return big*1.35+streak*.55+heap*.24
    d = dens(U, V); s2 = dens(U+.10*math.sin(SUN_AZ-.42), V+.10*math.cos(SUN_AZ-.42)); da = np.abs((az-SUN_AZ+math.pi) % (2*math.pi)-math.pi)*D
    cover = .07-.12*smooth(8, 40, az*D)+.05*smooth(0, -30, az*D); o = smooth(cover, cover+.42, d)*smooth(3.5, 13, el*D); shade = np.clip(.52+(d-s2)*2.3, 0, 1)
    hot = np.exp(-(g/27)**2)[..., None]; w = np.exp(-(g/52)**2)[..., None]
    bright = np.array((1.45,.50,.17), F32)*hot+np.array((1.02,.20,.27), F32)*(1-hot)*w+np.array((.27,.10,.22), F32)*(1-w); dark = np.array((.40,.085,.16), F32)*hot+np.array((.20,.062,.175), F32)*(1-hot)*w+np.array((.055,.036,.105), F32)*(1-w)
    core = smooth(.1, .75, o)[..., None]; c = bright*shade[..., None]+dark*(1-shade[..., None]); return o*.90, c*(1.12-.30*core)*(1-.60*HOUR)
def hills(az, el, lift=0.):
    """two far lines of hills on the right and a faint one on the left, sunk in the evening's haze"""
    a = az*D; y = el*D; out = []
    for seed, amp, base, f, lo, hi, op in ((200, 1.5, 1.55, 6.5, 6, 20, .50), (210, 1.9, 2.0, 5., 14, 31, .72), (220, .8, .85, 7., -21, -33, .42)):
        env = smooth(lo, hi, a)*smooth(176, 128, np.abs(a))
        top = env*(base+amp*fbm(a/f, a*0+seed, 6, seed, .47)); out.append((smooth(top+.035, top-.035, y)*op*(top > .02), top))
    return out
def stars(az, el):
    """the first few, high up, away from the last light"""
    c = 1.15; i = np.floor(az*D*np.cos(el)/c).astype(np.int64); j = np.floor(el*D/c).astype(np.int64); r = np.random.default_rng(77); t = r.random((4, 4096)); k = (i*73856093 ^ j*19349663) & 4095
    dx = az*D*np.cos(el)/c-i-(.15+.7*t[0][k]); dy = el*D/c-j-(.15+.7*t[1][k]); m = 1.6*np.exp(-t[2][k]*7)+.03; return np.exp(-((dx*dx+dy*dy)*c*c)/(2*.026**2))*m*(t[3][k] > .74)*smooth(9, 19, el*D)*smooth(.7, 1, HOUR)
def moon(az, el):
    """the full moon comes up on the land side while the sun goes down over the sea, as it does in nature; three times its real width. It gives no light here"""
    ma, me, R = 138., float(np.interp(HOUR, [0, 1], [7.5, 15.])), 1.55; x = (az*D-ma)*np.cos(el); y = el*D-me; r = np.hypot(x, y); a = smooth(R+.035, R-.035, r); seas = smooth(-.12, .28, fbm(x/1.1+4, y/1.1+9, 5, 500, .55)); limb = np.sqrt(np.clip(1-(r/R)**2, 0, 1))
    c = np.array((1.55, 1.02, .86), F32)*(.62+.38*limb**.5)[..., None]*(1-.42*seas)[..., None]; return c, a, np.array((.62,.33,.42), F32)*(.20*np.exp(-np.maximum(r-R, 0)/1.1)+.10*np.exp(-r/6.5))[..., None]
def sky(az, el, light=False):
    az = az.astype(np.float64); el = el.astype(np.float64); c, g, da = clear(az, el); sc, sa = sun(az, el, g)
    if light: sc = sc*.80; c = c*(1+2.6*smooth(50, 120, da)[..., None]*np.array((.80,.95,1.15), F32))
    if not light: mc, ma, halo = moon(az, el); c = c+halo; c = c*(1-ma[..., None])+mc*ma[..., None]
    o, cc = high(az, el, g); c = c*(1-o[..., None])+cc*o[..., None]; c = c*(1-sa[..., None])+sc*sa[..., None]
    b, lit = bands(az, el, g); near = np.exp(-(g/13)**2)[..., None]; y = np.clip(el*D/13, 0, 1)[..., None]
    dim = 1-.62*HOUR; body = (np.array((.30,.035,.15), F32)*(1-y)+np.array((.46,.075,.12), F32)*y)*near+np.array((.33,.09,.20), F32)*(1-near); rim = np.array((1.35,.40,.15), F32)*near+np.array((.70,.18,.20), F32)*(1-near)
    bc = body+(rim-body)*(np.clip(1.25-1.35*b, 0, 1)*.62+lit*.42).clip(0, 1)[..., None]; bc = bc*dim; c = c*(1-b[..., None])+bc*b[..., None]
    haze = np.exp(-np.maximum(el*D, 0)/1.15)*.60; hc = dim*np.array((1.10,.27,.20), F32)*np.exp(-(da/24)**2)[..., None]+np.array((.44,.16,.25), F32)*(1-np.exp(-(da/24)**2))[..., None]; c = c*(1-haze[..., None])+hc*haze[..., None]
    hw = np.exp(-(da/26)**2)[..., None]
    for op, top in hills(az, el): hue = dim*np.array((.36,.075,.19), F32)*hw+np.array((.185,.070,.185), F32)*(1-hw); c = c*(1-op[..., None])+hue*op[..., None]
    if HOUR > .7 and not light: c = c+stars(az, el)[..., None]*np.array((.95,.93,1.05), F32)*(1-sa[..., None])*(1-np.maximum(o, b))[..., None]
    lo = smooth(0, -2.5*math.pi/180, el)[..., None]; return ((c*(1-lo)+np.array((.10,.05,.09), F32)*lo)*GAIN).astype(F32)
def env(path, w=2560):
    h = w//2; out = np.empty((h, w, 3), F32); out[:] = np.array((.10,.05,.09), F32)*GAIN; az = ((np.arange(w)+.5)/w*2-1)*math.pi
    for i in range(0, h//2+48, 256): el = (.5-(np.arange(i, min(h, i+256))+.5)/h)*math.pi; a, e = np.meshgrid(az, el); out[i:i+256] = sky(a, e, True)
    save(path, out)
if __name__ == '__main__':
    t = time.time(); w = int(sys.argv[2]) if len(sys.argv) > 2 else 800; cam = NAME; c = CAMS[cam]['size']
    a = sky(*rays(cam, w, w*c[1]//c[0])); png(sys.argv[1], grade(a, CAMS[cam]['ex'])); print(time.time()-t)
