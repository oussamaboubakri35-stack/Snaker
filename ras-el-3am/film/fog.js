// Light, shadow and moving fog for the New Year films. stage(o, t) draws one frame; every value is a pure function of t.
import { mark, NEON, INK, BONE, RED } from '../assets/brand.mjs';
export { NEON, INK, BONE, RED };
export const W = 1080, H = 1920;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k;
export const ramp = (t, a, b) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
export const out3 = (t, a, d) => 1 - (1 - clamp((t - a) / d)) ** 3;
export const back = (t, a, d) => { const k = clamp((t - a) / d) - 1; return 1 + 2.7 * k ** 3 + 1.7 * k * k; };
export const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
export const hash = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const mk = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const canvas = document.body.appendChild(mk(W, H)); canvas.style.display = 'block';
export const out = canvas.getContext('2d');
const occ = mk(540, 960), glo = mk(540, 960), glc = mk(540, 960), lay = mk(W, H), grain = mk(540, 960);
const gl = glc.getContext('webgl', { premultipliedAlpha: true, preserveDrawingBuffer: true });
const VS = 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
const NOISE = `precision highp float;varying vec2 v;uniform float t,dens,flr,wall,pw,rad;uniform vec2 L;uniform vec3 C,A;uniform sampler2D M,G;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
float fog(vec2 u){vec2 q=u*vec2(2.2,3.4);vec2 w=vec2(fbm(q+vec2(t*.10,0.)),fbm(q+vec2(5.2,t*.07)));return fbm(q*1.1+w*1.5+vec2(-t*.12,t*.03));}`;
const BACK = NOISE + `void main(){vec2 a=vec2(1.,1.7778);float f=fog(v);float d=length((v-L)*a);float r=0.,wt=0.;vec2 st=(L-v)/40.;vec2 p=v+st*h(v*917.);
for(int i=0;i<40;i++){float w=1.-float(i)/56.;r+=w*(1.-texture2D(M,p).a);wt+=w;p+=st;}r/=wt;r=pow(r,2.2);
float fall=1./(1.+d*d*5.5);float core=exp(-d*d*16.);vec3 cc=C*pw;vec3 c=A*(.35+.8*f);
if(wall>.5){float s=smoothstep(rad,rad*.5,d);float sh=texture2D(M,v).a;c=A*.5+cc*s*(.62+.4*f)*(1.-.93*sh);}
else{c+=cc*r*fall*(.25+2.5*f*f)*dens+cc*core*.9*(1.-texture2D(M,v).a);}
if(v.y>flr){float k=(v.y-flr)/(1.-flr);c=mix(c,cc*r*fall*(1.1-.5*k)*(.6+.5*f)+A*.25,.75);}
c+=texture2D(G,v).rgb;c*=1.-.72*pow(length((v-.5)*vec2(1.,1.25)),2.2);gl_FragColor=vec4(c,1.);}`;
const FRONT = NOISE + `void main(){float f=fog(v*vec2(.8,.7)+vec2(3.,1.));float g=smoothstep(.32,.80,f)*mix(.10,.92,smoothstep(.35,1.,v.y))*dens*.8;float d=length((v-L)*vec2(1.,1.7778));vec3 c=mix(A*1.6,C*pw*.75,1./(1.+d*d*7.));gl_FragColor=vec4(c*g,g);}`;
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0);
const prog = (fs) => { const p = gl.createProgram(); for (const [a, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(a); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); return p; };
const PB = prog(BACK), PF = prog(FRONT);
const tex = [0, 1].map((i) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, x] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, x); return t; });
function pass(P, o, t) {
  gl.useProgram(P); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const u = (n, ...x) => { const l = gl.getUniformLocation(P, n); if (l) gl['uniform' + x.length + 'f'](l, ...x); };
  u('t', t + 20); u('dens', P === PF ? o.front ?? o.dens ?? 1 : o.dens ?? 1); u('flr', o.floor ?? 2); u('wall', o.wall ? 1 : 0); u('rad', o.radius ?? .62); u('pw', o.power ?? 1); u('L', o.light[0] / W, o.light[1] / H); u('C', ...o.col); u('A', ...o.amb);
  ['M', 'G'].forEach((n, i) => { const l = gl.getUniformLocation(P, n); if (l) gl.uniform1i(l, i); });
  if (P === PB) [occ, glo].forEach((c, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); });
  gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish();
}
{ const g = grain.getContext('2d'), d = g.createImageData(540, 960); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (hash(i * .37) - .5) * 150; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); }

// o: light [x,y], col, amb, power, dens, front, floor, wall, radius, blur, cam {x,y,z}
//    occ(g) shapes that block light (white), sil [[draw, colour]...] the visible silhouettes, glow(g) soft lights, hot(g) sharp lights
export function stage(o, t) {
  const c = o.cam || { x: 540, y: 960, z: 1 }, view = (g, s = 1) => { g.setTransform(s, 0, 0, s, 0, 0); g.translate(540, 960); g.scale(c.z, c.z); g.translate(-c.x, -c.y); };
  const L = [540 + (o.light[0] - c.x) * c.z, 960 + (o.light[1] - c.y) * c.z], q = { ...o, light: L, floor: o.floor ? (960 + (o.floor * H - c.y) * c.z) / H : 2 };
  let g = occ.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 540, 960); view(g, .5); g.fillStyle = g.strokeStyle = '#fff'; g.filter = o.blur ? `blur(${o.blur}px)` : 'none'; o.occ?.(g); g.filter = 'none';
  g = glo.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 540, 960); view(g, .5); g.filter = 'blur(14px)'; o.glow?.(g); g.filter = 'none';
  pass(PB, q, t); out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = 1; out.imageSmoothingQuality = 'high'; out.drawImage(glc, 0, 0, W, H);
  for (const [f, col, al = 1] of o.sil || []) { const x = lay.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, W, H); view(x); x.fillStyle = x.strokeStyle = col; f(x); out.globalAlpha = al; out.drawImage(lay, 0, 0); out.globalAlpha = 1; }
  out.save(); view(out); o.hot?.(out); out.restore();
  if ((o.front ?? 1) > 0) { pass(PF, q, t); out.drawImage(glc, 0, 0, W, H); }
}
// a rendered 3D frame, with moving fog in front of it
export function plate(img, o, t) {
  out.setTransform(1, 0, 0, 1, 0, 0); out.globalAlpha = 1; out.imageSmoothingEnabled = true; out.imageSmoothingQuality = 'high'; out.fillStyle = '#000'; out.fillRect(0, 0, W, H);
  if (img) { const z = o.zoom || 1; out.drawImage(img, W / 2 * (1 - z), H / 2 * (1 - z), W * z, H * z); }
  const g = glo.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 540, 960); occ.getContext('2d').clearRect(0, 0, 540, 960);
  if (o.front > 0) { pass(PF, o, t); out.globalCompositeOperation = 'screen'; out.drawImage(glc, 0, 0, W, H); out.globalCompositeOperation = 'source-over'; }
}
// frames written by Blender: DIR/0000.jpg ... The nearest earlier one is used when a frame is not there yet
export async function frame(dir, i) {
  for (let k = i; k >= 0 && k > i - 48; k--) { const im = new Image(); im.src = `../${dir}/${String(k).padStart(4, '0')}.jpg`; try { await im.decode(); return im; } catch { if (k === i && window.ITEM?.strict) throw new Error(`frame ${i} missing in ${dir}`); } }
  return null;
}
export function finish(t, black = 0) {
  out.save(); out.globalCompositeOperation = 'overlay'; out.globalAlpha = .10; const f = Math.floor(t * 24); out.drawImage(grain, -hash(f) * 200, -hash(f + 9) * 200, W + 400, H + 400); out.restore();
  if (black > 0) { out.fillStyle = `rgba(4,6,5,${clamp(black)})`; out.fillRect(0, 0, W, H); }
}
// ---------------------------------------------------------------- words. lines: [text, {at, y, size, box, ink, c}]
export function say(t, a, b, lines) {
  if (t < a || t > b) return;
  for (const [s, o = {}] of lines) {
    const t0 = a + (o.at || 0); if (t < t0) continue;
    let size = o.size || 120; out.font = `${size}px Anton`; const max = o.max || 830; let w = out.measureText(s).width; if (w > max) { size *= max / w; out.font = `${size}px Anton`; w = max; }
    const k = o.hold ? 1 : out3(t, t0, .22), z = o.hold ? 1 : mix(1.14, 1, back(t, t0, .28)), fade = Math.min(k, clamp((b - t) / .14)), x = o.x || 540, y = o.y;
    out.save(); out.globalAlpha = fade; out.translate(x, y - size * .4); out.scale(z, z); out.rotate(o.rot || 0); out.translate(0, size * .4); out.textAlign = 'center'; out.textBaseline = 'alphabetic';
    if (o.box) { const p = size * .2; out.fillStyle = o.box; out.shadowColor = 'rgba(0,0,0,.45)'; out.shadowBlur = 24; out.shadowOffsetY = 8; out.fillRect(-w / 2 - p, -size * .98, w + 2 * p, size * 1.13); out.shadowColor = 'transparent'; out.fillStyle = o.ink || (o.box === RED ? '#fff' : INK); }
    else { out.shadowColor = 'rgba(0,0,0,.75)'; out.shadowBlur = 34; out.fillStyle = o.c || BONE; }
    out.fillText(s, 0, 0); out.restore();
  }
}
const img = (svg) => { const i = new Image(); i.src = 'data:image/svg+xml;utf8,' + encodeURIComponent(svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1500" ')); return i; };
const logo = img(mark());
export function lockup(t, a, y, h = 92, x = 540) {
  const k = out3(t, a, .35); if (k <= 0) return; out.save(); out.globalAlpha = k; out.font = `900 ${h * .95}px 'Big Shoulders'`; const w = out.measureText('SNAKER').width, lw = h * 1.067, tot = lw + h * .2 + w;
  out.shadowColor = 'rgba(0,0,0,.5)'; out.shadowBlur = 26; out.fillStyle = INK; out.beginPath(); out.roundRect(x - tot / 2 - h * .34, y - h * .72 + (1 - k) * 20, tot + h * .68, h * 1.44, h * .36); out.fill(); out.shadowColor = 'transparent'; out.drawImage(logo, x - tot / 2, y - h / 2 + (1 - k) * 20, lw, h); out.fillStyle = BONE; out.textAlign = 'left'; out.textBaseline = 'middle'; out.fillText('SNAKER', x - tot / 2 + lw + h * .2, y + h * .04 + (1 - k) * 20); out.restore();
}
export const fonts = () => Promise.all([logo.decode(), ...['100px Anton', "900 40px 'Big Shoulders'", '700 40px Familjen'].map((f) => document.fonts.load(f))]);

// ---------------------------------------------------------------- shapes, standing on (x, y). Fill and stroke use the current colour
export const at = (g, x, y, s, f, r = 0) => { g.save(); g.translate(x, y); g.rotate(r); g.scale(s, Math.abs(s)); f(g); g.restore(); };
const limb = (g, x, y, a1, l1, a2, l2, w1, w2, w3) => { const kx = x + Math.sin(a1) * l1, ky = y + Math.cos(a1) * l1, ex = kx + Math.sin(a2) * l2, ey = ky + Math.cos(a2) * l2; for (const [ax, ay, bx, by, r0, r1] of [[x, y, kx, ky, w1, w2], [kx, ky, ex, ey, w2, w3]]) { const n = Math.atan2(by - ay, bx - ax) + Math.PI / 2, c = Math.cos(n), s = Math.sin(n); g.beginPath(); g.moveTo(ax + c * r0, ay + s * r0); g.lineTo(bx + c * r1, by + s * r1); g.lineTo(bx - c * r1, by - s * r1); g.lineTo(ax - c * r0, ay - s * r0); g.fill(); for (const [px, py, r] of [[ax, ay, r0], [bx, by, r1]]) { g.beginPath(); g.arc(px, py, r, 0, 7); g.fill(); } } return [ex, ey]; };
const foot = (g, x, y, a) => at(g, x, y, 1, (g) => { g.beginPath(); g.moveTo(-9, -7); g.lineTo(8, -8); g.quadraticCurveTo(27, 1, 27, 8); g.lineTo(-10, 8); g.fill(); }, a);
const headgear = (g, o) => {
  if (o.hat) { g.beginPath(); g.ellipse(2, -252, 33, 6, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(-18, -252); g.quadraticCurveTo(-18, -276, 0, -272); g.quadraticCurveTo(20, -278, 20, -252); g.fill(); }
  if (o.chechia) { g.beginPath(); g.moveTo(-19, -246); g.lineTo(-17, -268); g.quadraticCurveTo(0, -274, 18, -267); g.lineTo(20, -245); g.fill(); }
  if (o.bun) { g.beginPath(); g.arc(-20, -252, 10, 0, 7); g.arc(-6, -246, 19, 0, 7); g.fill(); }
  if (o.scarf) { g.beginPath(); g.moveTo(12, -262); g.bezierCurveTo(-30, -274, -34, -226, -30, -196); g.lineTo(14, -198); g.lineTo(6, -222); g.fill(); }
};
// a person seen from the side, walking to the right (use a negative s to walk left)
export const walker = (g, x, y, s, ph, o = {}) => at(g, x, y, s, (g) => {
  g.translate(0, -3 * Math.abs(Math.cos(ph)));
  for (const p of [ph + Math.PI, ph]) { const th = .42 * Math.sin(p) + .04, kn = .10 + .85 * Math.max(0, Math.cos(p)) ** 1.6, [ex, ey] = limb(g, 0, -126, th, 60, th - kn, 58, 15, 10, 7); foot(g, ex, Math.min(ey, -8), (th - kn) * -.45); }
  const arm = (p) => limb(g, 2, -192, .5 * Math.sin(p) - .02, 42, .5 * Math.sin(p) + .38, 40, 9.5, 8, 6);
  const [hx, hy] = arm(ph + Math.PI); if (o.phone) limb(g, 2, -192, .55, 38, 1.9, 34, 9.5, 8, 6); else arm(ph);
  g.beginPath(); g.moveTo(-15, -206); g.quadraticCurveTo(2, -216, 16, -204); g.quadraticCurveTo(24, -178, 20, -136); const L = o.coat ? -78 : o.skirt ? -52 : -112, sw = Math.sin(ph) * (o.skirt ? 7 : 4); g.lineTo((o.skirt ? 34 : 24) + sw, L); g.lineTo((o.skirt ? -36 : -25) + sw, L); g.quadraticCurveTo(-26, -160, -15, -206); g.fill();
  g.save(); if (o.phone) { g.translate(4, -218); g.rotate(.28); g.translate(-4, 218); }
  g.fillRect(-8, -222, 17, 20); g.beginPath(); g.ellipse(3, -238, 17, 21, .1, 0, 7); g.fill(); g.beginPath(); g.moveTo(17, -244); g.lineTo(25, -234); g.lineTo(17, -229); g.fill(); headgear(g, o); g.restore();
  if (o.bag) { g.lineWidth = 3; g.beginPath(); g.moveTo(hx - 6, hy); g.lineTo(hx - 9, hy + 16); g.moveTo(hx + 6, hy); g.lineTo(hx + 9, hy + 16); g.stroke(); g.fillRect(hx - 18, hy + 15, 36, 42); }
  if (o.pack) { g.beginPath(); g.ellipse(-28, -176, 16, 32, .1, 0, 7); g.fill(); }
});
// the same person seen from behind, standing still. k = arm raised, 0 to 1
export const stand = (g, x, y, s, o = {}) => at(g, x, y, s, (g) => {
  for (const d of [-1, 1]) { limb(g, d * 12, -122, d * .05, 56, d * .02, 56, 15, 11, 8); g.beginPath(); g.ellipse(d * 18, -3, 12, 6, 0, 0, 7); g.fill(); const up = d > 0 ? o.k || 0 : 0; limb(g, d * 29, -190, d * mix(.16, 2.86, up), 44, d * mix(.04, 3.12, up), 42, 9.5, 8, 6); }
  g.beginPath(); g.moveTo(-9, -210); g.bezierCurveTo(-34, -206, -40, -196, -38, -176); const L = o.coat ? -78 : o.skirt ? -52 : -110, w = o.skirt ? 42 : 32; g.lineTo(-w, L); g.lineTo(w, L); g.lineTo(38, -176); g.bezierCurveTo(40, -196, 34, -206, 9, -210); g.fill();
  g.fillRect(-9, -222, 18, 20); g.beginPath(); g.ellipse(0, -238, 17, 21, 0, 0, 7); g.fill();
  if (o.hat || o.chechia) headgear(g, o); if (o.bun) { g.beginPath(); g.arc(0, -262, 11, 0, 7); g.fill(); } if (o.scarf) { g.beginPath(); g.moveTo(-19, -246); g.quadraticCurveTo(0, -276, 19, -246); g.lineTo(27, -192); g.lineTo(-27, -192); g.fill(); }
  if (o.pack) { g.beginPath(); g.roundRect(-24, -204, 48, 66, 14); g.fill(); }
});
export const cup = (g, x, y, s, r) => at(g, x, y, s, (g) => { g.beginPath(); g.moveTo(-60, -100); g.lineTo(60, -100); g.bezierCurveTo(60, -30, 40, -14, 26, -12); g.lineTo(-26, -12); g.bezierCurveTo(-40, -14, -60, -30, -60, -100); g.fill(); g.beginPath(); g.ellipse(0, -8, 86, 9, 0, 0, 7); g.fill(); g.lineWidth = 13; g.beginPath(); g.arc(66, -68, 22, -1.7, 1.9); g.stroke(); }, r);
export const crown = (g, x, y, s, r) => at(g, x, y, s, (g) => { g.beginPath(); g.moveTo(-70, 0); g.lineTo(-86, -78); g.lineTo(-42, -40); g.lineTo(0, -104); g.lineTo(42, -40); g.lineTo(86, -78); g.lineTo(70, 0); g.fill(); for (const [a, b] of [[-86, -84], [0, -112], [86, -84]]) { g.beginPath(); g.arc(a, b, 11, 0, 7); g.fill(); } }, r);
export const shoe = (g, x, y, s, r) => at(g, x, y, s, (g) => { g.beginPath(); g.moveTo(-112, -2); g.lineTo(106, -2); g.bezierCurveTo(124, -2, 126, -28, 108, -36); g.bezierCurveTo(80, -46, 54, -52, 36, -68); g.lineTo(12, -98); g.bezierCurveTo(4, -106, -8, -102, -14, -95); g.bezierCurveTo(-34, -78, -60, -82, -74, -102); g.bezierCurveTo(-82, -114, -100, -110, -102, -97); g.bezierCurveTo(-106, -60, -118, -40, -112, -2); g.fill(); }, r);
export const wing = (g, x, y, s, r) => at(g, x, y, s, (g) => { g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-10, -70, -70, -120, -170, -132); g.quadraticCurveTo(-160, -108, -132, -98); g.quadraticCurveTo(-148, -94, -156, -92); g.quadraticCurveTo(-138, -66, -104, -62); g.quadraticCurveTo(-116, -56, -124, -54); g.quadraticCurveTo(-100, -30, -66, -30); g.quadraticCurveTo(-40, -4, 0, 0); g.fill(); }, r);
export const house = (g, x, y, s) => at(g, x, y, s, (g) => { g.beginPath(); g.moveTo(-66, 0); g.lineTo(-66, -72); g.lineTo(-84, -72); g.lineTo(0, -138); g.lineTo(34, -111); g.lineTo(34, -134); g.lineTo(54, -134); g.lineTo(54, -95); g.lineTo(84, -72); g.lineTo(66, -72); g.lineTo(66, 0); g.lineTo(16, 0); g.lineTo(16, -42); g.lineTo(-16, -42); g.lineTo(-16, 0); g.fill(); });
export const castle = (g, x, y, s, t = 0) => at(g, x, y, s, (g) => {
  const tower = (cx, w, h) => { g.fillRect(cx - w / 2, -h, w, h); g.fillRect(cx - w / 2 - 7, -h - 6, w + 14, 14); const n = 3, b = (w + 14) / (2 * n - 1); for (let i = 0; i < n; i++) g.fillRect(cx - w / 2 - 7 + i * 2 * b, -h - 22, b, 18); };
  g.beginPath(); g.moveTo(-110, 0); g.lineTo(-110, -96); g.lineTo(110, -96); g.lineTo(110, 0); g.lineTo(26, 0); g.lineTo(26, -34); g.arc(0, -34, 26, 0, Math.PI, true); g.lineTo(-26, 0); g.fill();
  tower(-108, 50, 150); tower(108, 50, 150); tower(0, 62, 190);
  for (const [fx, fy] of [[-108, -172], [108, -172], [0, -212]]) { g.fillRect(fx - 2, fy - 48, 4, 50); g.beginPath(); g.moveTo(fx + 2, fy - 48); g.quadraticCurveTo(fx + 22, fy - 54 + 5 * Math.sin(t * 6 + fx), fx + 44, fy - 38 + 5 * Math.sin(t * 6 + fx + 1)); g.lineTo(fx + 2, fy - 24); g.fill(); } });
const SB = new Path2D('M150,40 C60,30 50,95 100,100 C150,105 145,170 50,160'), SH = new Path2D('M134,32 C150,27 170,31 179,40 C170,49 150,53 134,48 Z'), ST = new Path2D('M179,40 L188,40 L194,35.5 M188,40 L194,44.5');
// the logo as a shadow; k draws it from the tail (0) to the head (1)
export const snake = (g, x, y, s, k = 1) => at(g, x, y, s, (g) => { g.translate(-118, -169); g.lineCap = 'round'; g.lineWidth = 16; g.setLineDash([300, 900]); g.lineDashOffset = -300 * (1 - k) * 1.0; if (k > 0) g.stroke(SB); g.setLineDash([]); if (k > .96) { g.fill(SH); g.lineWidth = 2.5; g.stroke(ST); } });
export const dia = (g, x, y, r) => { g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r, y); g.lineTo(x, y + r); g.lineTo(x - r, y); g.fill(); };
