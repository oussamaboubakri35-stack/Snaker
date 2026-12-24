// Turns ../assets/snaker.svg (absolute M/L/C/Z path) into three.js shapes and a pixel grid.
import * as THREE from '../assets/three.module.min.js';
import { svgText } from './lib.js';
export async function loadMark() {
  const d = (await svgText('../assets/snaker.svg')).match(/ d="([^"]+)"/)[1];
  const cmds = [...d.matchAll(/([MLCZ])([^MLCZ]*)/g)].map((m) => [m[1], (m[2].match(/-?[\d.]+/g) || []).map(Number)]);
  const X = (x) => (x - 350) / 100, Y = (y) => (900 - y) / 100;      // 7 x 9 units, standing on y = 0
  const shape = new THREE.Shape(), anchors = []; let cur = [0, 0];
  for (const [c, n] of cmds) {
    if (c === 'M') { shape.moveTo(X(n[0]), Y(n[1])); cur = n; }
    if (c === 'L') { shape.lineTo(X(n[0]), Y(n[1])); anchors.push({ p: [X(n[0]), Y(n[1])], h: null }); cur = n; }
    if (c === 'C') for (let i = 0; i < n.length; i += 6) { shape.bezierCurveTo(X(n[i]), Y(n[i + 1]), X(n[i + 2]), Y(n[i + 3]), X(n[i + 4]), Y(n[i + 5]));
      anchors.push({ p: [X(n[i + 4]), Y(n[i + 5])], h: [X(n[i + 2]), Y(n[i + 3])] }); cur = [n[i + 4], n[i + 5]]; }
  }
  return { d, shape, anchors };
}
export function pixelGrid(d, cols) {                                  // average coverage per cell, like a small PNG
  const S = 16, rows = Math.round(cols * 9 / 7), c = document.createElement('canvas'); c.width = cols * S; c.height = rows * S;
  const g = c.getContext('2d', { willReadFrequently: true }); g.scale(c.width / 700, c.height / 900); g.fill(new Path2D(d), 'evenodd');
  const px = g.getImageData(0, 0, c.width, c.height).data, out = [];
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) { let s = 0; for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) s += px[(((y * S + j) * c.width) + x * S + i) * 4 + 3]; out.push({ x, y, a: s / (S * S * 255) }); }
  return { cols, rows, cells: out, size: 7 / cols };
}
