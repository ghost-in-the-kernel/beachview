"""The page with everything in it. python3 build.py PACKDIR STILLDIR OUT.html [quality]   (Pillow with AVIF; PACKDIR comes from render/pack.py)"""
import sys, os, io, json, base64
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None; IN, ST, OUT = sys.argv[1:4]; QU = int(sys.argv[4]) if len(sys.argv) > 4 else 62; H = os.path.dirname(os.path.abspath(__file__)); rd = lambda n: open(f'{H}/{n}', encoding='utf-8').read(); e64 = lambda b: base64.b64encode(b).decode(); kb = {}
NAMES = dict(home='home', about='about', projects='pier', roadmap='posts', get='kiosk'); MORE = dict(projects=['lamps'], roadmap=['done', 'half']); T = np.array([.64278761, .76604444]); N = np.array([-.76604444, .64278761])
def at(u, s): q = T*u+N*(s+9.6); return [round(float(v), 3) for v in q]
EYES = dict(home=([0., 0.], .98, 0.), about=([-1.62, 4.0], 1.50, .22), projects=(at(-36, -8.5), 1.75, .48), roadmap=(at(-62.9, -7.0), 1.55, .74), get=(at(-118, -9.4), 1.45, 1.))
LOOK = dict(home=-3.4, about=22.5, projects=.5, roadmap=7., get=31.)      # which way each page looks first on a computer (degrees right of straight ahead), so that the words have calm space
def avif(im, q):
    import hashlib; c = f'{IN}/{hashlib.sha1(im.tobytes()).hexdigest()[:16]}-{q}.avif'      # packed once, kept beside the pictures
    if not os.path.exists(c): im.save(c, 'AVIF', quality=q, subsampling='4:2:0', speed=3)
    return open(c, 'rb').read()
def pic(n): return Image.open(next(p for p in (f'{IN}/{n}.png', f'{IN}/{n}.avif') if os.path.exists(p))).convert('RGB')      # as pack.py wrote it, or as it lies in sources/layers
def script(i, b, t='image/avif'): kb[i] = len(b)//1024; return f'<script type="text/plain" id="pic-{i}" data-t="{t}">{e64(b)}</script>\n'
lay, places = '', {}
for k, f in NAMES.items():
    j = json.load(open(f'{IN}/{f}.json')); lay += script(k, avif(pic(f), QU)); m = np.asarray(Image.open(f'{IN}/{f}-map.png').convert('RGB')).astype(np.float32)
    kind = np.round(m[..., 1]/255*8); h, w = kind.shape; el = (.5-(np.arange(h)+.5)/h)*120; soft = lambda a, r, least=0: np.asarray(Image.fromarray((np.clip(np.pad(a, ((0, 0), (48, 48)), 'wrap'), 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)))[:, 48:-48].astype(np.float32)/255
    if k == 'roadmap':      # a post that burns is taller than the bare stake in this map: keep the water still behind it too
        for x in j['posts']:
            c = slice(int((x-.012)*w), int((x+.014)*w)); on = np.nonzero((kind[:, c] == 6).any(1) & (el < 1))[0]; on = on[on > np.nonzero(el < -1)[0][0]] if len(on) else on
            if len(on): t = int(on.min()-2.0*(on.max()-on.min())); b_ = kind[max(0, t):on.max()+1, c]; e_ = np.repeat(el[max(0, t):on.max()+1, None], b_.shape[1], 1); b_[(e_ < 6)] = 6
    ground = np.isin(kind, (1, 2, 3)); thing = (kind >= 4).astype(np.float32); water = soft(ground.astype(np.float32), 2)*np.clip(1-3*soft(np.asarray(Image.fromarray((thing*(el[:, None] < 5)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))).astype(np.float32)/255, 2.5), 0, 1)      # red: ground and water that may move (not round posts, car and pier)
    palm = (kind == 5).astype(np.float32); near = (m[..., 0]/255)**2; high = np.clip((el[:, None]-1)/22, 0, 1); leaf = np.clip(soft(palm*np.clip(near*22, 0, 1), 7)*2.6, 0, 1)*high      # green: leaves, more the higher
    air = np.clip(1.6*soft((kind == 0).astype(np.float32), 9)-.6, 0, 1); air = np.where(soft(thing, 9) > .03, 0, air)      # blue: open sky
    b = io.BytesIO(); Image.fromarray((np.stack([water, leaf, soft(air, 5)], -1)*255).astype(np.uint8)).resize((1024, h*1024//w), Image.LANCZOS).save(b, 'WEBP', quality=80, method=6); lay += script(k+'-map', b.getvalue(), 'image/webp')
    for n in MORE.get(k, []): lay += script(f'{k}-{n}', avif(pic(f'{f}-{n}'), QU))
    j['view']['wide'][0] = LOOK[k]; j['view']['phone'][0] += 5.5 if k == 'home' else 0; e, up, late = EYES[k]; places[k] = dict(view={d: dict(zip(('az', 'lens', 'shift', 'size'), v)) for d, v in j['view'].items()}, eye=e, up=up, late=late, sun=j['sun'], more=MORE.get(k, []), part=j.get({'projects': 'lamps', 'roadmap': 'done'}.get(k, '')), marks=j.get({'projects': 'lamps_at', 'roadmap': 'posts'}.get(k, '')))
def still(p, d, w):
    f = f'{ST}/{p}-{d}.png'
    im = Image.open(f).convert('RGB') if os.path.exists(f) else Image.new('RGB', (16, 9), (120, 40, 90)); im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'WEBP', quality=72, method=6); kb[f'still {p} {d}'] = len(b.getvalue())//1024; return e64(b.getvalue())
stills = '\n'.join(f'<picture class="p-{p}" aria-hidden="true"><source media="(max-aspect-ratio: 4/5)" srcset="data:image/webp;base64,{still(p, "phone", 720)}"><img alt="" src="data:image/webp;base64,{still(p, "wide", 1600)}"></picture>' for p in NAMES)
s = rd('page.html').replace('{{CSS}}', rd('page.css')).replace('{{STILLS}}', stills).replace('{{PLACES}}', json.dumps(places)).replace('{{LAYERS}}', lay).replace('{{JS}}', rd('scene.js')); open(OUT, 'w', encoding='utf-8').write(s); print(kb, 'page', round(len(s.encode())/1e6, 2), 'MB')
