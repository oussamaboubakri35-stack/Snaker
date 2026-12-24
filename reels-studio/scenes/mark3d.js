// Turns ../assets/snaker.svg (absolute M/L/C/Z paths) into three.js shapes and a pixel grid.
import * as THREE from '../assets/three.module.min.js';
import { svgText } from './lib.js';
const X = (x) => (x - 350) / 100, Y = (y) => (900 - y) / 100;           // 7 x 9 units
function parse(d) {                                                     // first sub-path is the outline, the others are holes
  const subs = d.split('M').filter(Boolean).map((s) => 'M' + s), anchors = []; let shape = null;
  for (const s of subs) {
    const path = shape ? new THREE.Path() : new THREE.Shape();
    for (const [, c, a] of s.matchAll(/([MLCZ])([^MLCZ]*)/g)) {
      const n = (a.match(/-?[\d.]+/g) || []).map(Number);
      if (c === 'M') path.moveTo(X(n[0]), Y(n[1]));
      if (c === 'L') { path.lineTo(X(n[0]), Y(n[1])); if (!shape) anchors.push([X(n[0]), Y(n[1])]); }
      if (c === 'C') { path.bezierCurveTo(X(n[0]), Y(n[1]), X(n[2]), Y(n[3]), X(n[4]), Y(n[5])); if (!shape) anchors.push([X(n[4]), Y(n[5])]); }
    }
    if (shape) shape.holes.push(path); else shape = path;
  }
  return { shape, anchors };
}
export async function loadMark() {
  const svg = await svgText('../assets/snaker.svg'), d = Object.fromEntries(['body', 'tongue', 'diamond'].map((k) => [k, svg.match(new RegExp(`id="${k}"[^>]* d="([^"]+)"`))[1]]));
  const body = parse(d.body); return { d, body: body.shape, anchors: body.anchors, tongue: parse(d.tongue).shape, diamond: parse(d.diamond).shape };
}
const A = new THREE.Color('#2BFF9C'), B = new THREE.Color('#00B85C');
export const gradAt = (x, y, out = new THREE.Color()) => {              // the mark's own gradient, by position in units
  const ux = (x + 2.86) / 5.46, uy = (7.38 - y) / 5.88, k = Math.min(1, Math.max(0, (ux * 5.46 ** 2 + uy * 5.88 ** 2) / (5.46 ** 2 + 5.88 ** 2))); return out.copy(A).lerp(B, k); };
export function paint(geo) {                                            // bake the gradient into vertex colours
  const p = geo.attributes.position, c = new Float32Array(p.count * 3), q = new THREE.Color(); for (let i = 0; i < p.count; i++) gradAt(p.getX(i), p.getY(i), q).toArray(c, i * 3);
  geo.setAttribute('color', new THREE.BufferAttribute(c, 3)); return geo;
}
export function pixelGrid(d, cols) {                                    // average coverage per cell, like a small PNG
  const S = 16, rows = Math.round(cols * 9 / 7), c = document.createElement('canvas'); c.width = cols * S; c.height = rows * S;
  const g = c.getContext('2d', { willReadFrequently: true }); g.scale(c.width / 700, c.height / 900); g.fill(new Path2D(d.body), 'evenodd'); g.fill(new Path2D(d.tongue)); g.globalCompositeOperation = 'destination-out'; g.fill(new Path2D(d.diamond));
  const px = g.getImageData(0, 0, c.width, c.height).data, out = [];
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) { let s = 0; for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) s += px[(((y * S + j) * c.width) + x * S + i) * 4 + 3]; out.push({ x, y, a: s / (S * S * 255) }); }
  return { cols, rows, cells: out, size: 7 / cols };
}
// The body as a round, seamless volume (for glass): the mark's own centreline swept with its own width, head and tail included.
export function snakeTube(fat = 1, flat = .9, seg = 700, ring = 96) {
  const bz = (p, t) => { const u = 1 - t; return [0, 1].map((i) => u ** 3 * p[0][i] + 3 * u * u * t * p[1][i] + 3 * u * t * t * p[2][i] + t ** 3 * p[3][i]); };
  const line = []; for (let x = 179; x > 150; x -= .25) line.push([x, 40]);
  for (const c of [[[150, 40], [60, 30], [50, 95], [100, 100]], [[100, 100], [150, 105], [145, 170], [50, 160]]]) for (let i = 0; i < 400; i++) line.push(bz(c, i / 400));
  const q = Math.hypot(95, 10); for (let i = 0; i <= 80; i++) line.push([50 - 95 / q * i * .1, 160 - 10 / q * i * .1]);   // round tail, radius 8
  const s = [0]; for (let i = 1; i < line.length; i++) s.push(s[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]));
  const len = s.at(-1), jaw = []; for (let i = 0; i <= 200; i++) { const [x, y] = bz([[134, 32], [150, 27], [170, 31], [179, 40]], i / 200); jaw.push([179 - x, 40 - y]); }
  jaw.reverse();                          // jaw: [distance from the snout, half width], snout first
  const raw = (d) => { if (d >= 45) return 8; let k = 1; while (k < jaw.length - 1 && jaw[k][0] < d) k++; const [p, q2] = [jaw[k - 1], jaw[k]]; return p[1] + (q2[1] - p[1]) * Math.min(1, Math.max(0, (d - p[0]) / (q2[0] - p[0] || 1))); };
  const rad = (d) => { const e = len - d; if (e < 8) return Math.sqrt(Math.max(0, 64 - (8 - e) ** 2)); const w = Math.min(7, d * .6); let v = 0; for (let i = -6; i <= 6; i++) v += raw(d + i / 6 * w); return Math.max(.01, v / 13); };   // soft neck
  const at = (d) => { let lo = 0, hi = s.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (s[m] <= d) lo = m; else hi = m; } const k = (d - s[lo]) / (s[hi] - s[lo] || 1); return [0, 1].map((i) => line[lo][i] + (line[hi][i] - line[lo][i]) * k); };
  const pos = [], idx = [], K = .042;
  for (let i = 0; i <= seg; i++) {
    const u = i / seg, d = len * (u - Math.sin(2 * Math.PI * u) / (2 * Math.PI) * .75), a = at(Math.max(0, d - .8)), b = at(Math.min(len, d + .8)), c = at(d), n = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = (b[1] - a[1]) / n, ny = -(b[0] - a[0]) / n, r = rad(d) * fat;
    for (let j = 0; j < ring; j++) { const w = j / ring * 2 * Math.PI, o = Math.cos(w) * r; pos.push((c[0] + nx * o - 118) * K, 4.5 - (c[1] + ny * o - 98.5) * K, Math.sin(w) * r * flat * K); }
  }
  for (let i = 0; i < seg; i++) for (let j = 0; j < ring; j++) { const a = i * ring + j, b = i * ring + (j + 1) % ring; idx.push(a, b, a + ring, b, b + ring, a + ring); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const p = g.attributes.position, nn = g.attributes.normal, k = Math.floor(seg * .5) * ring; if (nn.getZ(k + ring / 4) * p.getZ(k + ring / 4) < 0) { idx.reverse(); g.setIndex(idx); g.computeVertexNormals(); }
  return g;
}
export const diamondShape = (x, y, half) => { const X0 = (x - 118) * .042, Y0 = 4.5 - (y - 98.5) * .042, h = half * .042, s = new THREE.Shape(); s.moveTo(X0, Y0 + h); s.lineTo(X0 + h, Y0); s.lineTo(X0, Y0 - h); s.lineTo(X0 - h, Y0); s.closePath(); return s; };
