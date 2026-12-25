// The Snaker mark brought to life: it lies as the S of the logo, then slides out of it along a path in space, growing as it leaves.
import * as THREE from '../assets/three.module.min.js';
import { clamp, lerp } from './lib.js';
const v3 = (...a) => new THREE.Vector3(...a), sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const bez = (p, t) => { const u = 1 - t; return [0, 1].map((i) => u ** 3 * p[0][i] + 3 * u * u * t * p[1][i] + 3 * u * t * t * p[2][i] + t ** 3 * p[3][i]); };
const JAW = Array.from({ length: 201 }, (_, i) => { const [x, y] = bez([[134, 32], [150, 27], [170, 31], [179, 40]], i / 200); return [179 - x, 40 - y]; }).reverse();   // [distance from the snout, half width], from the logo
const head = (d) => { if (d >= 45) return 8; let k = 1; while (k < 200 && JAW[k][0] < d) k++; const [a, b] = [JAW[k - 1], JAW[k]]; return lerp(a[1], b[1], clamp((d - a[0]) / (b[0] - a[0] || 1))); };
const jaw = (d) => { const e = Math.min(7, d * .6); let s = 0; for (let i = -4; i <= 4; i++) s += head(d + i / 4 * e); return s / 9; };
function scaleTexture() {                                            // skin: small diamonds, the shape of the logo's keyframe
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#707070'; g.fillRect(0, 0, 256, 256);
  for (let y = -1; y < 5; y++) for (let x = -1; x < 3; x++) { const X = x * 128 + (y % 2 ? 64 : 0) + 64, Y = y * 64 + 32; g.save(); g.translate(X, Y); g.scale(1, 1); g.beginPath(); g.moveTo(0, -58); g.lineTo(58, 0); g.lineTo(0, 58); g.lineTo(-58, 0); g.closePath(); const q = g.createRadialGradient(0, -12, 2, 0, 0, 58); q.addColorStop(0, '#fff'); q.addColorStop(1, '#8a8a8a'); g.fillStyle = q; g.fill(); g.restore(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
export class Snake {
  // at: [x, y, z] centre of the flat mark, k: its scale, way: points after the snout, R: grown radius, grow: distance over which it reaches R
  constructor({ at, k, way, R = .36, grow = 5, seg = 420, ring = 28, env }) {
    Object.assign(this, { R, r0: 8 * k, k, grow, seg, ring }); const P = [], m = (x, y) => v3(at[0] + (x - 118) * k, at[1] - (y - 98.5) * k, at[2]);
    const cs = [[[50, 160], [145, 170], [150, 105], [100, 100]], [[100, 100], [50, 95], [60, 30], [150, 40]]];
    for (const c of cs) for (let i = 0; i < 160; i++) P.push(m(...bez(c, i / 160))); for (let x = 150; x <= 179; x += .5) P.push(m(x, 40));
    const nS = P.length, crv = new THREE.CatmullRomCurve3([P.at(-12), P.at(-1), ...way.map((w) => v3(...w))], false, 'centripetal'), n = 2600, pts = crv.getSpacedPoints(n), t0 = 1 / (crv.points.length - 1);
    const from = pts.findIndex((q) => q.distanceTo(P.at(-1)) < crv.getLength() / n * 1.01); for (let i = from + 1; i <= n; i++) P.push(pts[i]);
    this.P = P; const s = [0]; for (let i = 1; i < P.length; i++) s.push(s[i - 1] + P[i].distanceTo(P[i - 1])); this.s = s; this.len = s.at(-1); this.sS = s[nS - 1];
    // frames that follow the path without twisting, starting flat like the logo
    this.T = P.map((q, i) => P[Math.min(P.length - 1, i + 1)].clone().sub(P[Math.max(0, i - 1)]).normalize()); let up = v3(0, 0, 1); this.U = this.T.map((t) => { up = up.clone().addScaledVector(t, -up.dot(t)).normalize(); return up; });
    this.roll = null;
    const N = (seg + 1) * ring, g = this.geo = new THREE.BufferGeometry(); for (const [a, z] of [['position', 3], ['normal', 3], ['color', 3], ['uv', 2]]) g.setAttribute(a, new THREE.BufferAttribute(new Float32Array(N * z), z).setUsage(THREE.DynamicDrawUsage));
    const idx = []; for (let i = 0; i < seg; i++) for (let j = 0; j < ring; j++) { const a = i * ring + j, b = i * ring + (j + 1) % ring; idx.push(a, a + ring, b, b, a + ring, b + ring); } g.setIndex(idx);
    this.mat = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .3, metalness: .05, clearcoat: 1, clearcoatRoughness: .16, envMap: env, envMapIntensity: 1.1, bumpMap: scaleTexture(), bumpScale: 0, emissive: 0x00ff88, emissiveIntensity: .05 });
    this.mesh = new THREE.Group(); const body = new THREE.Mesh(g, this.mat); body.frustumCulled = false; this.mesh.add(body);
    const dia = new THREE.OctahedronGeometry(1, 0); this.gem = new THREE.Mesh(dia, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .15, envMap: env, emissive: 0xffffff, emissiveIntensity: .55 }));
    this.eyes = [-1, 1].map(() => new THREE.Mesh(dia, new THREE.MeshPhysicalMaterial({ color: 0x050807, roughness: .05, clearcoat: 1, envMap: env })));
    this.tongue = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ color: 0x2bff9c, emissive: 0x2bff9c, emissiveIntensity: .5, side: THREE.DoubleSide }));
    { const w = 1.25, q = [[0, -w], [9, -w], [15, -5.7], [15.9, -3.6], [10.4, 0], [15.9, 3.6], [15, 5.7], [9, w], [0, w]], sh = new THREE.Shape(q.map(([a, b]) => new THREE.Vector2(a, b))); this.tongue.geometry = new THREE.ShapeGeometry(sh); }
    this.mesh.add(this.gem, ...this.eyes, this.tongue); this.red = new THREE.Color('#ff2d3d'); this.C = [new THREE.Color('#2BFF9C'), new THREE.Color('#00B85C')];
  }
  at(s) { const a = this.s; let lo = 0, hi = a.length - 1; if (s <= 0) return [this.P[0], this.T[0], this.U[0]]; if (s >= this.len) return [this.P[hi], this.T[hi], this.U[hi]]; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m] <= s) lo = m; else hi = m; } const k = (s - a[lo]) / (a[hi] - a[lo] || 1), L = (A) => A[lo].clone().lerp(A[hi], k); return [L(this.P), L(this.T).normalize(), L(this.U).normalize()]; }
  rad(s) { return lerp(this.r0, this.R, sm((s - this.sS) / this.grow)); }
  aim(s, dir) { const [, T, U] = this.at(s), d = v3(...dir), B = T.clone().cross(U), a = Math.atan2(d.dot(B), d.dot(U)); this.roll = (x) => a * sm((x - this.sS) / (s - this.sS)); }      // turn the top of the head towards dir at s
  // head: distance of the snout along the path, length: body length, wave: idle movement, tongue: 0..1
  set(headS, length, { t = 0, wave = 0, tongue = 1, lift = null } = {}) {
    const { seg, ring, geo } = this, p = geo.attributes.position.array, nn = geo.attributes.normal.array, cc = geo.attributes.color.array, uu = geo.attributes.uv.array, c = new THREE.Color(), w = v3(), W = [];
    for (let i = 0; i <= seg; i++) {
      const u = i / seg, d = length * (1 - (u - Math.sin(2 * Math.PI * u) / (2 * Math.PI) * .72)), s = headS - d, [P, T, U0] = this.at(Math.max(0, s)), R = this.rad(s), q = d / (R / 8), a = this.roll ? this.roll(s) : 0, B0 = T.clone().cross(U0), U = U0.clone().multiplyScalar(Math.cos(a)).addScaledVector(B0, Math.sin(a)), B = T.clone().cross(U);
      const big = sm((R - this.r0) / (this.R - this.r0)), e = length - d, tail = R / 8, end = e < tail * 8 * (1 + 9 * big) ? Math.sqrt(Math.max(0, 1 - (1 - e / (tail * 8 * (1 + 9 * big))) ** 2)) : 1, hw = jaw(q) * tail * end, flat = lerp(.86, 1, sm((q - 18) / 40)) * lerp(.62, 1, sm(q / 22));
      const C = P.clone(); if (wave) C.addScaledVector(B, wave * big * Math.sin(s * 1.5 - t * 5) * sm(q / 60) * .5).addScaledVector(U, wave * big * .35 * Math.sin(s * 1.1 - t * 3.7)); if (lift) lift(C, s);
      W.push([C, T, U, B, tail, hw]);
      c.copy(this.C[0]).lerp(this.C[1], clamp(d / length) ** .9);
      for (let j = 0; j < ring; j++) { const an = j / ring * 2 * Math.PI, x = Math.cos(an), y = Math.sin(an), o = (i * ring + j) * 3; w.copy(C).addScaledVector(B, x * Math.max(hw, 1e-4)).addScaledVector(U, y * Math.max(hw * flat, 1e-4)); p[o] = w.x; p[o + 1] = w.y; p[o + 2] = w.z;
        const under = lerp(1, .5, sm(-y * .8 + .1) * big) * lerp(1, .8, big); cc[o] = c.r * under; cc[o + 1] = c.g * under; cc[o + 2] = c.b * under; uu[(i * ring + j) * 2] = j / ring * 5; uu[(i * ring + j) * 2 + 1] = d / Math.max(R, .02) * .8; }
    }
    // normals from neighbours (the ring is closed, so no seam)
    const V = (i, j, out) => { const o = (clamp(i, 0, seg) * ring + (j + ring) % ring) * 3; return out.set(p[o], p[o + 1], p[o + 2]); }, a = v3(), b = v3(), e = v3(), f = v3();
    for (let i = 0; i <= seg; i++) for (let j = 0; j < ring; j++) { V(i + 1, j, a).sub(V(i - 1, j, b)); V(i, j + 1, e).sub(V(i, j - 1, f)); a.cross(e); const [C] = W[i]; const o = (i * ring + j) * 3; w.set(p[o], p[o + 1], p[o + 2]).sub(C); if (a.dot(w) < 0) a.negate(); if (a.lengthSq() < 1e-12) a.copy(W[i][1]).multiplyScalar(i < seg / 2 ? -1 : 1); a.normalize(); nn[o] = a.x; nn[o + 1] = a.y; nn[o + 2] = a.z; }
    for (const k of ['position', 'normal', 'color', 'uv']) geo.attributes[k].needsUpdate = true;
    const near = (dist) => { const R = this.rad(headS), want = dist * R / 8; let best = seg; while (best > 0 && (() => { const u = best / seg; return length * (1 - (u - Math.sin(2 * Math.PI * u) / (2 * Math.PI) * .72)); })() < want) best--; return W[best]; };
    const m4 = new THREE.Matrix4(), place = (o, [C, T, U, B], off, up, sc) => { m4.makeBasis(T, B, U); o.quaternion.setFromRotationMatrix(m4); o.position.copy(C).addScaledVector(B, off).addScaledVector(U, up); o.scale.set(...sc); };
    const E = near(17.75), z = E[4], big = sm((this.rad(headS) - this.r0) / (this.R - this.r0)); this.eyes.forEach((o, i) => { const side = i ? 1 : -1; o.visible = big > .15 || i === 1; const f0 = lerp(2.75, 5.2 * side, big); place(o, E, f0 * z, (lerp(5.6, 4.6, big)) * z, [lerp(3.3, 4.6, big) * z, lerp(3, 3.6, big) * z, lerp(2, 3, big) * z]); });
    const G = W[Math.round(seg * .5)]; place(this.gem, G, 0, G[5] * 1.0, [lerp(8, 6, big) * G[4], lerp(8, 6, big) * G[4], lerp(3.6, 3, big) * G[4]]); const N = near(.4), k = N[4]; place(this.tongue, N, 0, 0, [k * Math.max(.001, tongue), k, k]); this.headPos = W[seg][0]; const tm = this.tongue.material; tm.color.set(0x2bff9c).lerp(this.red, big); tm.emissive.copy(tm.color); this.mat.bumpScale = 2.2 * big;
  }
}
