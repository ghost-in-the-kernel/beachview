"""The contact sheet: all five places in walking order. python3 sheet.py OUT.png [folder with finished stills]   (any Chromium: set CHROME)"""
import sys, os, subprocess, tempfile, glob
D = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pictures')); OUT = os.path.abspath(sys.argv[1]); FULL = len(sys.argv) > 2; D = os.path.abspath(sys.argv[2]) if FULL else D
P = [('home', '1 Home'), ('about', '2 About us'), ('projects', '3 Projects'), ('roadmap', '4 Roadmap'), ('get-the-coin', '5 How to get the coin')]
def fig(n, t, w):
    """the finished rough if it is there, else the quick test picture, else the first version, and the caption says which"""
    for name, note in ((f'{n}-{"wide" if w == 1280 else "phone"}', ''), (f'{n}-{w}', ''), (f'{n}-{w}-draft', ' (quick test)'), (f'{n.replace("-2", "")}-{w}', ' (first version)')):
        if os.path.exists(f'{D}/beachview-{name}.png'): return f'<figure><img src="file://{D}/beachview-{name}.png"><figcaption>{t}{note}</figcaption></figure>'
html = f'''<!doctype html><meta charset=utf-8><style>*{{margin:0;box-sizing:border-box}}body{{background:#17101f;color:#f3e6ea;font:24px/1.4 "DejaVu Sans",Arial,sans-serif;width:2400px;padding:40px}}
.w{{display:grid;grid-template-columns:1fr 1fr;gap:32px}}.p{{display:grid;grid-template-columns:repeat(5,1fr);gap:32px;margin-top:40px}}img{{display:block;width:100%;border-radius:6px}}figcaption{{padding:12px 2px 0}}.t{{align-self:center;padding:0 60px}}h1{{font-size:64px;font-weight:600;margin-bottom:20px}}</style>
<div class=w>{''.join(fig(n, t, 1280) for n, t in P)}<div class=t><h1>Beachview</h1><p>Five places on one beach, one evening. One starts at the car and walks away from it; the sun goes down on the way.</p><p style="margin-top:20px">{"Full quality" if FULL else "Mended rough pictures"}, 26 December 2026. Below: the same five on a phone, with the lower half kept calm for the words.</p></div></div><div class=p>{''.join(fig(n, t, 390) for n, t in P)}</div>'''
f = tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8'); f.write(html); f.close()
exe = os.environ.get('CHROME') or '/opt/pw-browsers/chromium_headless_shell'
subprocess.run([exe, '--no-sandbox', '--allow-file-access-from-files', '--hide-scrollbars', '--window-size=2400,3360', f'--screenshot={OUT}', 'file://'+f.name], check=True, stderr=subprocess.DEVNULL); os.unlink(f.name)
