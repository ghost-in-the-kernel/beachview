/* Beachview: five places on one beach, each a whole circle. One turns by dragging, with the arrow keys or the buttons.
   Moving, drawn live: the water's edge running up and back, swell and glitter, palm leaves, high cloud, lamps. No outside code. */
(function () {
'use strict';
var root = document.documentElement, $ = function (i) { return document.getElementById(i); }, cv = $('scene'), btn = $('move'), back = $('back'), R = Math.PI / 180, Q = new URLSearchParams(location.search), DEV = self.SCENE_DEV;
var P = JSON.parse($('places').textContent), W = JSON.parse($('words').textContent), ORDER = ['home', 'about', 'projects', 'roadmap', 'get'];
if (Q.has('bare')) root.classList.add('bare'); if (Q.get('steps')) W.steps = Q.get('steps').split('.'); if (Q.get('projects')) W.projects = +Q.get('projects');
var less = matchMedia('(prefers-reduced-motion: reduce)'), want = !less.matches, gl, pr, U = {}, have = {}, page = '', now = null, was = null, mix = 1, dir = 1, raf = 0, last = 0, clock = 30, slow = 0, scale = 1, cw = 0, ch = 0;
var yaw = 0, pitch = 0, vy = 0, own = 0, turn = null, drag = null, per = .001, mx = 0, tx = 0, asked = 0, dead = false;
var VS = '#version 300 es\nin vec2 p;out vec2 q;void main(){q=p;gl_Position=vec4(p,0,1);}';
var FS = '#version 300 es\nprecision highp float;precision highp sampler2D;in vec2 q;out vec4 o;\n' +
 'uniform sampler2D A,MA,XA,YA,B,MB,XB,YB;uniform vec4 pl,pb;uniform vec2 look,lookb;uniform vec4 ea,eb,ra,rb;uniform vec2 sa,sb;uniform float t,m,lod,ka,kb,calm;uniform float ca[8],cb[8],la[7],lb[7],ha[7],hb[7];\n' +
 'const float PI=3.14159265;const vec2 N=vec2(-.76604444,.64278761);\n' +      /* N: straight out to sea */
 'float h(vec2 p){vec3 a=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}\n' +
 'float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}\n' +
 'vec2 uvof(float az,float el){return vec2(az/(2.*PI)+.5,.5-el/(2.*PI/3.));}\n' +
 'vec3 ray(vec2 s,vec4 pl,vec2 look){vec3 d=normalize(vec3(s.x*pl.x+pl.z,1.,s.y*pl.y+pl.w));float c=cos(look.y),k=sin(look.y);d=vec3(d.x,d.y*c-d.z*k,d.y*k+d.z*c);c=cos(look.x);k=sin(look.x);return vec3(d.x*c+d.y*k,-d.x*k+d.y*c,d.z);}\n' +
 /* e: the eye's place (x, y), its height, how late it is; r: the part of the circle that depends on the words; s: the sun (azimuth, height) */
 'vec3 seen(sampler2D T,sampler2D M,sampler2D X,sampler2D Y,vec3 d,vec4 e,vec4 r,vec2 s,float kind,float cut[8],float on[7],float hf[7]){\n' +
 ' float az=atan(d.x,d.y),el=asin(clamp(d.z,-1.,1.));vec2 u=uvof(az,el);vec3 k=textureLod(M,u,0.).rgb;vec2 v=u;float sky=0.,shine=0.;\n' +
 ' if(el<-.004){float D=min(e.z/tan(-el),400.);vec2 g=vec2(sin(az),cos(az))*D;vec2 w=g+e.xy;float out_=dot(w,N)-9.6,al=dot(w,vec2(N.y,-N.x));\n' +
 /* the run of the water: the whole edge breathes, each stretch in its own time */
 '  float ph=t*.62+n(vec2(al*.11,3.))*6.;float run=.42*sin(ph)+.16*sin(ph*1.7+al*.35);float we=k.r*exp(-pow((out_-.4)/2.3,2.))*smoothstep(60.,14.,D);\n' +
 /* swell that comes in, and small ripples on it */
 '  vec2 c=vec2(al*.35,out_*.9);float sw=n(c+vec2(0.,t*.55))-.5,rp=n(vec2(al,out_)*2.6+vec2(t*.35,t*1.0))-.5;float deep=k.r*smoothstep(.2,2.4,out_);\n' +
 '  vec2 g2=g+N*(run*we+deep*(sw*.42+rp*.10)*smoothstep(160.,40.,D))+vec2(N.y,-N.x)*deep*rp*.10;float D2=length(g2);v=uvof(atan(g2.x,g2.y),-atan(e.z*(1.+deep*sw*.06),D2));\n' +
 '  float df=v.x-u.x;if(abs(df)>.5)v.x=u.x;shine=deep;}\n' +
 ' else{float a=k.g;float gust=sin(t*.55+az*3.)*.6+sin(t*1.27+az*7.)*.28+sin(t*2.6+el*30.+az*21.)*.12;v.x+=a*gust*.0011;v.y+=a*sin(t*1.9+az*40.)*.00025;\n' +
 '  sky=k.b;}\n' +
 ' vec3 c=textureLod(T,v,lod).rgb;\n' +
 /* high cloud drifts: two pictures of it, each fading out before it is moved back */
 ' if(sky>.01){float a=acos(clamp(sin(el)*sin(s.y)+cos(el)*cos(s.y)*cos(az-s.x),-1.,1.));float f=sky*smoothstep(.26,.44,a)*smoothstep(.12,.24,el)*smoothstep(.10,.18,abs(az-2.41)+abs(el-.2))*(1.-step(.95,e.w));if(f>.01){float p1=fract(t/90.),p2=fract(p1+.5);vec2 mv=vec2(-.010,.0012)*f;vec3 c1=textureLod(T,v+mv*(p1-.5),lod).rgb,c2=textureLod(T,v+mv*(p2-.5),lod).rgb;c=mix(c1,c2,abs(p1*2.-1.));}}\n' +
 /* what the founder's words light: lamps on the pier, posts along the tide */
 ' if(kind>.5){vec2 x=(v-r.xy)/(r.zw-r.xy);if(x.x>0.&&x.x<1.&&x.y>0.&&x.y<1.){float ed=smoothstep(0.,.03,x.x)*smoothstep(1.,.97,x.x)*smoothstep(0.,.03,x.y)*smoothstep(1.,.96,x.y);float fd=0.,fh=0.;\n' +
 '  for(int i=0;i<7;i++){float w0=.0016;float q=smoothstep(cut[i]-w0,cut[i]+w0,v.x)*(1.-smoothstep(cut[i+1]-w0,cut[i+1]+w0,v.x));fd+=q*on[i]*(kind>1.5?1.:.965+.035*sin(t*(1.3+float(i)*.17)+float(i)*2.1));fh+=q*hf[i];}\n' +
 '  vec3 ld=textureLod(X,x,lod).rgb;c=mix(c,ld,clamp(fd,0.,1.)*ed);if(kind>1.5)c=mix(c,textureLod(Y,x,lod).rgb,clamp(fh,0.,1.)*ed);}}\n' +
 /* glitter: only what is bright already comes and goes, softly */
 ' float L=max(c.r,c.g);if(shine>.01){float gl=n(vec2(az*260.,el*900.)+vec2(0.,t*.5));float tw=.5+.5*sin(t*1.5+n(vec2(az*230.,el*700.))*14.);c*=1.+shine*smoothstep(.55,.95,L)*((tw-.5)*.34+(gl-.5)*.2);c*=1.+shine*(n(vec2(az*40.,el*260.)+t*vec2(.1,.35))-.5)*.10;}\n' +
 ' return c;}\n' +
 'void main(){vec3 d=ray(q,pl,look);vec3 c=seen(A,MA,XA,YA,d,ea,ra,sa,ka,ca,la,ha);if(m<1.){vec3 d2=ray(q,pb,lookb);vec3 c2=seen(B,MB,XB,YB,d2,eb,rb,sb,kb,cb,lb,hb);c=mix(c2,c,m);}\n' +
 ' c*=1.-.13*dot(q,q)*.5;c+=(h(gl_FragCoord.xy+fract(t)*91.)-.5)/200.;o=vec4(c,1.);}';
function sh(k, s) { var x = gl.createShader(k); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(x)); return x; }
function setup() {
  gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'low-power', preserveDrawingBuffer: !!DEV }); if (!gl) throw Error('no webgl2');
  pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(pr));
  for (var i = gl.getProgramParameter(pr, gl.ACTIVE_UNIFORMS); i--;) { var a = gl.getActiveUniform(pr, i), n = a.name.replace('[0]', ''); U[n] = gl.getUniformLocation(pr, a.name); }
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.useProgram(pr); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
}
/* a picture out of the page, no wider than this device needs */
function picture(id, most) {
  id = 'pic-' + id; var s = atob($(id).textContent.trim()), n = s.length, a = new Uint8Array(n); while (n--) a[n] = s.charCodeAt(n);
  return createImageBitmap(new Blob([a], { type: $(id).dataset.t }), { colorSpaceConversion: 'none' }).then(function (b) { if (b.width <= most) return b; var c = document.createElement('canvas'); c.width = most; c.height = Math.round(b.height * most / b.width); var x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(b, 0, 0, c.width, c.height); b.close(); return c; });
}
function texture(src, round, mip) {
  var x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB8, gl.RGB, gl.UNSIGNED_BYTE, src); if (mip) gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, round ? gl.REPEAT : gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); x.w = src.width; if (src.close) src.close(); return x;
}
function load(k) {
  if (have[k]) return have[k]; var big = Math.min(innerWidth, innerHeight) > 620 && gl.getParameter(gl.MAX_TEXTURE_SIZE) >= 8192, f = big ? 1 : .5, p = P[k];
  return have[k] = Promise.all([picture(k, 8192 * f), picture(k + '-map', 2048)].concat(p.more.map(function (n) { return picture(k + '-' + n, Math.round(4096 * f)); }))).then(function (b) { return { k: k, p: p, t: b.map(function (x, i) { return texture(x, i < 2, i !== 1); }) }; });
}
function forget(keep) { Object.keys(have).forEach(function (k) { if (keep.indexOf(k) < 0) { have[k].then(function (s) { s.t.forEach(function (x) { gl.deleteTexture(x); }); }, function () {}); delete have[k]; } }); }
function kind() { return innerWidth / innerHeight < .8 ? 'phone' : 'wide'; }
/* half the picture plane's width and height, and where its middle lies */
function plane(p, zoom) { var c = p.view[kind()], w = c.size[0], h = c.size[1], z = 36 / c.lens / Math.max(w, h) * zoom, va = innerWidth / cv.clientHeight, x = w * z / 2, y = h * z / 2; if (va > w / h) y = x / va; else x = y * va; return [x, y, 0, c.shift[1] * 36 / c.lens * zoom]; }
function size() { var r = Math.min(devicePixelRatio || 1, 1.75) * scale; cw = Math.round(innerWidth * r); ch = Math.round(cv.clientHeight * r); if (DEV && DEV.size) { cw = DEV.size[0]; ch = DEV.size[1]; } if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; } }
var pad = function (a, n, v) { a = a.slice(0, n); while (a.length < n) a.push(v); return a; };
function give(s, q, un, look, pl) {
  s.t.forEach(function (x, i) { gl.activeTexture(gl.TEXTURE0 + un + i); gl.bindTexture(gl.TEXTURE_2D, x); }); ['A', 'M' + q, 'X' + q, 'Y' + q].forEach(function (n, i) { if (i === 0) n = q; gl.uniform1i(U[n], un + (i < s.t.length ? i : 1)); });
  var l = q.toLowerCase(), p = s.p, r = p.part || [0, 0, 1, 1], cut = [], on = [], hf = [], i, m = p.marks || [];
  if (m.length) { var o = m.map(function (x, i) { return [x, i]; }).sort(function (a, b) { return a[0] - b[0]; }); for (i = 0; i < o.length; i++) { cut.push(i ? (o[i - 1][0] + o[i][0]) / 2 : 0); var w = s.k === 'projects' ? (o[i][1] < W.projects ? 1 : 0) : W.steps[o[i][1]] === 'done' ? 1 : 0; on.push(w); hf.push(s.k === 'roadmap' && W.steps[o[i][1]] === 'working' ? 1 : 0); } cut.push(1); }
  gl.uniform1fv(U['c' + l], pad(cut, 8, 2)); gl.uniform1fv(U['l' + l], pad(on, 7, 0)); gl.uniform1fv(U['h' + l], pad(hf, 7, 0)); gl.uniform1f(U['k' + l], p.more.length); gl.uniform4f(U['e' + l], p.eye[0], p.eye[1], p.up, p.late); gl.uniform4f(U['r' + l], r[0], r[1], r[2], r[3]); gl.uniform2f(U['s' + l], p.sun[0] * R, p.sun[1] * R);
  gl.uniform4f(U[q === 'A' ? 'pl' : 'pb'], pl[0], pl[1], pl[2], pl[3]); gl.uniform2f(U[q === 'A' ? 'look' : 'lookb'], look[0], look[1]);
}
function draw() {
  if (!now) return; gl.viewport(0, 0, cw, ch); var e = mix * mix * (3 - 2 * mix), z = was ? 1 - .10 * (1 - e) * dir : 1, a = plane(now.p, z), b = was ? plane(was.p, 1 + .10 * e * dir) : a; per = 2 * a[0] / innerWidth;
  give(now, 'A', 0, [yaw + mx * .02, pitch], a); give(was || now, 'B', 4, was ? was.at : [yaw, pitch], b); gl.uniform1f(U.t, clock % 5400); gl.uniform1f(U.m, was ? e : 1); gl.uniform1f(U.lod, Math.max(0, Math.log2(now.t[0].w / (2 * Math.PI) * 2 * a[0] / cw) - .35)); gl.drawArrays(gl.TRIANGLES, 0, 3);
}
function frame(at) {
  raf = 0; if (!now || document.hidden) return; var real = at - last, dt = Math.min(.1, (last ? real : 16) / 1000); last = at; if (want) clock += dt;
  if (was) { mix = Math.min(1, mix + dt / 1.1); if (mix >= 1) { was = null; near(); } }
  if (turn) { turn.t += dt / turn.d; var q = Math.min(1, turn.t), w = q * q * q * (q * (q * 6 - 15) + 10); yaw = turn.a + (turn.b - turn.a) * w; pitch = turn.p + (turn.q - turn.p) * w; if (q >= 1) turn = null; } else if (!drag && Math.abs(vy) > .01) { yaw += vy * dt; vy *= Math.exp(-dt * 4); } else if (!drag) vy = 0;
  mx += ((want ? tx : 0) - mx) * (1 - Math.exp(-dt * 3)); facing(); draw(); if (real > 36 && real < 400) { if (++slow > 40) { slow = 0; if (scale > .5) { scale *= .8; size(); } } } else if (slow > 0) slow -= .5;
  if (want || was || turn || vy || drag) go();
}
function go() { if (!raf && now && !document.hidden) raf = requestAnimationFrame(frame); } function wake() { last = 0; go(); }
function closest(a, b) { return b + Math.round((a - b) / (2 * Math.PI)) * 2 * Math.PI; }
function facing() { back.disabled = Math.abs(yaw - closest(yaw, own)) + Math.abs(pitch) < .1; }
var top_ = function () { return kind() === 'phone' ? .3 : .49; };
function face(y, p, quick) { p = Math.max(-top_(), Math.min(top_(), p)); vy = 0; if (quick || less.matches) { yaw = y; pitch = p; turn = null; facing(); draw(); } else { turn = { a: yaw, b: y, p: pitch, q: p, t: 0, d: Math.min(2.4, .7 + Math.abs(y - yaw) * .5) }; wake(); } }
/* the neighbours along the beach are made ready while nothing else happens; phones keep only one place */
function near() { var i = ORDER.indexOf(page), k = kind() === 'phone' ? [page] : [page, ORDER[i + 1] || ORDER[i - 1]]; forget(k); if (k[1]) setTimeout(function () { if (page === k[0] && !document.hidden) load(k[1]); }, 900); }
function stand(first) {
  var k = page, id = ++asked, y = P[k].view[kind()].az * R; if (!gl) { own = y; return; }
  return load(k).then(function (s) {
    if (id !== asked) return; var old = now; own = y; turn = null; vy = 0; if (old && !first && old.k !== k && !less.matches) { was = { p: old.p, t: old.t, k: old.k, at: [yaw, pitch] }; dir = ORDER.indexOf(k) > ORDER.indexOf(old.k) ? 1 : -1; mix = 0; }
    now = s; yaw = own; pitch = 0; size(); draw(); root.classList.add('alive'); if (!was) near(); wake();
  });
}
function begin() { if (gl || dead) { if (now) { root.classList.add('alive'); wake(); } return; } Promise.resolve().then(function () { setup(); return stand(true); }).catch(fail); }
function fail(e) { dead = true; now = null; root.classList.remove('alive'); btn.hidden = true; if (DEV) console.error(e); }
function open(first) {
  var h = location.hash.slice(1) || Q.get('view') || 'home'; page = P[h] ? h : 'home'; root.dataset.page = page; document.querySelector('.skip').hash = page;
  document.querySelectorAll('nav a').forEach(function (a) { if (a.hash === '#' + page) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); }); scrollTo(0, 0);
  if (!first) { if (gl && !dead) stand(false).catch(fail); if (!root.classList.contains('bare')) $(page).focus({ preventScroll: true }); }
}
function state() { btn.setAttribute('aria-pressed', String(!want)); btn.querySelector('span').textContent = want ? 'Hold still' : 'Let it move'; btn.title = btn.textContent; }
btn.hidden = false; btn.addEventListener('click', function () { want = !want; state(); if (want) begin(); }); state();
cv.addEventListener('pointerdown', function (e) { if (!now || e.button) return; drag = { x: e.clientX, y: e.clientY, t: performance.now() }; turn = null; vy = 0; cv.setPointerCapture(e.pointerId); root.classList.add('drags'); wake(); });
cv.addEventListener('pointermove', function (e) { if (!drag) return; var n_ = performance.now(), a = -(e.clientX - drag.x) * per, dt = Math.max(1, n_ - drag.t) / 1000; yaw += a; if (e.pointerType !== 'touch') pitch = Math.max(-top_(), Math.min(top_(), pitch + (e.clientY - drag.y) * per)); vy = vy * .6 + .4 * Math.max(-2.5, Math.min(2.5, a / dt)); drag = { x: e.clientX, y: e.clientY, t: n_ }; });
function drop() { if (drag && (performance.now() - drag.t > 90 || less.matches)) vy = 0; drag = null; root.classList.remove('drags'); } cv.addEventListener('pointerup', drop); cv.addEventListener('pointercancel', drop);
addEventListener('pointermove', function (e) { if (e.pointerType !== 'touch' && !drag) tx = e.clientX / innerWidth * 2 - 1; }, { passive: true }); document.addEventListener('pointerleave', function () { tx = 0; });
function step(a, b) { if (now) face((turn ? turn.b : yaw) + a * R, (turn ? turn.q : pitch) + (b || 0) * R); }
$('left').addEventListener('click', function () { step(-30); }); $('right').addEventListener('click', function () { step(30); }); back.addEventListener('click', function () { face(closest(yaw, own), 0); $('right').focus(); });
addEventListener('keydown', function (e) { if (!now || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return; var c = document.activeElement === cv; if (e.key === 'ArrowLeft') step(-15); else if (e.key === 'ArrowRight') step(15); else if (c && e.key === 'ArrowUp') step(0, 8); else if (c && e.key === 'ArrowDown') step(0, -8); else return; e.preventDefault(); });
/* another page that holds this one in a frame may lead it: frame.contentWindow.postMessage({ beachview: { view: 'projects', turn: 30 } }, '*') */
addEventListener('message', function (e) { var d = e.data && e.data.beachview; if (!d) return; if (P[d.view] && d.view !== page) location.hash = d.view; if (isFinite(d.turn)) step(+d.turn); });
addEventListener('resize', function () { if (now) { own = P[page].view[kind()].az * R; size(); draw(); wake(); } }); document.addEventListener('visibilitychange', function () { if (!document.hidden) wake(); });
cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); fail(Error('lost')); });
if (less.addEventListener) less.addEventListener('change', function () { want = !less.matches; state(); if (want) begin(); else root.classList.remove('alive'); });
root.classList.add('js'); addEventListener('hashchange', function () { open(false); }); open(true);
if (DEV) { self.pose = function (t, y, p, w, h) { DEV.size = w ? [w, h] : null; want = false; turn = was = null; mix = 1; clock = t; yaw = y === null ? own : y * R; pitch = (p || 0) * R; mx = 0; size(); draw(); return cv.toDataURL('image/png'); }; self.glide = function (m_) { mix = m_; draw(); }; self.ok = function () { return !!now && now.k === page; }; }
if (want) { if (document.readyState === 'complete') begin(); else addEventListener('load', begin); }
})();
