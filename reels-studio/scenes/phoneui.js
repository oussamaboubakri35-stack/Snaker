// The Snaker profile as separate layers (canvas pictures), so a scene can lift them off the screen. Units: points on a 390 x 844 screen.
import { svgText, loadImg } from './lib.js';
import { NEON, DEEP, INK, BONE, mark } from './brand.js';
export const SW = 390, SH = 844;
const cv = (w, h, k) => { const c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k); const g = c.getContext('2d'); g.scale(k, k); g.textBaseline = 'middle'; g.k = k; return [c, g]; };
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
const txt = (g, s, x, y, font, col, al = 'left') => { g.font = font; g.fillStyle = col; g.textAlign = al; g.fillText(s, x, y); };
export const svgImg = (svg, w, h) => loadImg('data:image/svg+xml,' + encodeURIComponent(svg.replace('<svg ', `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" `)));
export async function buildUI({ handle, name, role, bio, link, stats, logos, posts }) {
  const L = [], layer = (id, x, y, w, h, k, draw, o = {}) => { const [c, g] = cv(w, h, k); draw(g, w, h); L.push({ id, x, y, w, h, canvas: c, ...o }); return c; };
  const S = '#aab3ad', LINE = '#26302b', CARD = '#1a221e';
  layer('screen', 0, 0, SW, SH, 3, (g) => {
    g.fillStyle = '#0b0f0d'; g.fillRect(0, 0, SW, SH);
    txt(g, '9:41', 44, 27, '600 16px InterV', '#fff', 'center'); g.fillStyle = '#fff';
    for (let i = 0; i < 4; i++) { rr(g, 300 + i * 5, 31 - 3 - i * 2.4, 3.2, 4 + i * 2.4, 1); g.fill(); }
    rr(g, 330, 21, 24, 11.5, 3.4); g.lineWidth = 1; g.strokeStyle = '#8b958f'; g.stroke(); rr(g, 332, 23, 17, 7.5, 2); g.fill();
    rr(g, 145, 12, 100, 29, 15); g.fillStyle = '#000'; g.fill();
    txt(g, handle, 195, 70, '700 20px InterV', '#fff', 'center'); g.strokeStyle = '#fff'; g.lineWidth = 2; g.lineCap = 'round';
    g.beginPath(); g.moveTo(22, 70); g.lineTo(36, 70); g.moveTo(29, 63); g.lineTo(29, 77); g.stroke(); g.beginPath(); for (const y of [64, 70, 76]) { g.moveTo(352, y); g.lineTo(368, y); } g.stroke();
    for (let i = 0; i < 9; i++) { g.fillStyle = '#101613'; g.fillRect((i % 3) * 130.5, 424 + Math.floor(i / 3) * 174, 129, 172); }
    g.fillStyle = LINE; g.fillRect(0, 420, SW, 1); g.strokeStyle = NEON; g.lineWidth = 2; for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) g.strokeRect(57 + a * 6.4, 393 + b * 6.4, 4.6, 4.6); g.strokeStyle = '#7d8882'; rr(g, 186, 392, 18, 18, 4); g.stroke(); g.beginPath(); g.moveTo(193, 397); g.lineTo(199, 401); g.lineTo(193, 405); g.closePath(); g.stroke(); g.beginPath(); g.arc(325, 398, 4.5, 0, 7); g.moveTo(334, 411); g.arc(325, 412, 9, 0, Math.PI, true); g.stroke();
    g.fillStyle = NEON; g.fillRect(40, 418.5, 50, 2);
  });
  layer('avatar', 16, 100, 92, 92, 12, (g) => {
    const q = g.createLinearGradient(0, 0, 92, 92); q.addColorStop(0, NEON); q.addColorStop(1, DEEP);
    g.beginPath(); g.arc(46, 46, 44.6, 0, 7); g.strokeStyle = q; g.lineWidth = 2.6; g.stroke();
    const d = g.createRadialGradient(46, 46, 4, 46, 46, 41); d.addColorStop(0, '#0f2219'); d.addColorStop(1, '#070a08'); g.beginPath(); g.arc(46, 46, 40.5, 0, 7); g.fillStyle = d; g.fill();
  }, { z: .55 });
  layer('name', 122, 100, 256, 30, 5, (g) => { txt(g, name, 4, 15, '700 17px InterV', '#fff'); }, { z: .7, dx: .55, dy: -.12 });
  layer('stats', 122, 134, 256, 52, 5, (g) => { stats.forEach((s, i) => { const x = 4 + i * 84; g.save(); g.translate(x + 9, 14); g.strokeStyle = NEON; g.lineWidth = 2; g.lineJoin = 'round';
    if (i === 0) { rr(g, -9, -7, 18, 14, 3); g.stroke(); g.beginPath(); g.moveTo(-2, -3.5); g.lineTo(4, 0); g.lineTo(-2, 3.5); g.closePath(); g.fillStyle = NEON; g.fill(); }
    if (i === 1) { g.beginPath(); g.moveTo(-9, 6); g.bezierCurveTo(-3, 6, -2, -6, 9, -6); g.stroke(); g.fillStyle = BONE; g.save(); g.rotate(.785); g.fillRect(-3, -3, 6, 6); g.restore(); }
    if (i === 2) { g.save(); g.rotate(.785); g.strokeRect(-6, -6, 12, 12); g.restore(); }
    g.restore(); txt(g, s, x, 40, '700 16px InterV', '#fff'); }); }, { z: 1.3, dx: .75 });
  layer('bio', 16, 204, 358, 62, 5, (g) => { txt(g, role, 2, 10, '500 14.5px InterV', S); txt(g, bio, 2, 31, '500 14.5px InterV', '#fff'); txt(g, link, 2, 52, '600 14.5px InterV', NEON); }, { z: .3, dy: -.55, dx: .5 });
  layer('follow', 14, 276, 178, 36, 5, (g, w, h) => { rr(g, .5, .5, w - 1, h - 1, 9); g.fillStyle = NEON; g.fill(); txt(g, 'Follow', w / 2, h / 2 + .5, '700 15px InterV', INK, 'center'); }, { z: 1.5, dx: -.9, dy: -.5, tilt: [.12, -.1, .03] });
  layer('message', 198, 276, 178, 36, 5, (g, w, h) => { rr(g, .5, .5, w - 1, h - 1, 9); g.fillStyle = '#242e29'; g.fill(); txt(g, 'Message', w / 2, h / 2 + .5, '600 15px InterV', '#fff', 'center'); }, { z: 1.5, tilt: [.1, .12, -.03] });
  const lim = await Promise.all(logos.map((l) => loadImg(l)));
  lim.forEach((im, i) => layer('hl' + i, 16 + i * 92, 322, 62, 62, 7, (g) => { g.beginPath(); g.arc(31, 31, 30, 0, 7); g.strokeStyle = '#3a4640'; g.lineWidth = 1.6; g.stroke(); g.beginPath(); g.arc(31, 31, 27, 0, 7); g.save(); g.clip(); g.drawImage(im, -4, -4, 70, 70); g.restore(); }, { z: 1.1 + (i % 2) * .7 }));
  posts.forEach((p, i) => L.push({ id: 'post' + i, x: (i % 3) * 130.5, y: 424 + Math.floor(i / 3) * 174, w: 129, h: 172, post: p, z: p.z, tilt: p.tilt }));
  layer('tabs', 0, 772, SW, 72, 4, (g) => {
    g.fillStyle = 'rgba(8,12,10,.93)'; rr(g, 14, 4, SW - 28, 54, 27); g.fill(); g.lineWidth = 1; g.strokeStyle = 'rgba(255,255,255,.16)'; g.stroke(); g.strokeStyle = '#fff'; g.lineWidth = 2.2; g.lineJoin = 'round'; g.lineCap = 'round';
    g.beginPath(); g.moveTo(47, 30); g.lineTo(58, 20); g.lineTo(69, 30); g.lineTo(69, 42); g.lineTo(47, 42); g.closePath(); g.stroke(); rr(g, 116, 21, 21, 21, 5); g.stroke(); g.beginPath(); g.moveTo(123.5, 27); g.lineTo(131, 31.5); g.lineTo(123.5, 36); g.closePath(); g.stroke();
    g.beginPath(); g.moveTo(183, 23); g.lineTo(207, 21); g.lineTo(195, 42); g.lineTo(192, 31); g.closePath(); g.stroke(); g.beginPath(); g.arc(261, 30, 8.5, 0, 7); g.moveTo(267.5, 36.5); g.lineTo(273, 42); g.stroke(); g.beginPath(); g.arc(332, 31, 12, 0, 7); g.fillStyle = INK; g.fill(); g.strokeStyle = NEON; g.stroke();
  }, { z: .9 });
  return L;
}
export const markImg = (o, px = 1024) => svgImg(mark(o), px, Math.round(px * 150 / 160));
