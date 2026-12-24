// Shared helpers for every scene. All motion is a pure function of t (seconds).
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const p = (t, a, d) => clamp((t - a) / d);            // progress of a segment starting at a, lasting d
export const lerp = (a, b, k) => a + (b - a) * k;
export const outCubic = (k) => 1 - (1 - k) ** 3;
export const outExpo = (k) => (k >= 1 ? 1 : 1 - 2 ** (-10 * k));
export const inOut = (k) => (k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2);
export const inCubic = (k) => k ** 3;
export const back = (k, s = 1.9) => 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2;
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const el = (tag, cls = '', html = '', parent = null) => {
  const e = document.createElement(tag); if (cls) e.className = cls; e.innerHTML = html; if (parent) parent.append(e); return e;
};
export const show = (e, on) => { e.style.visibility = on ? 'visible' : 'hidden'; };
export const loadImg = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('image ' + src)); i.src = src; });
export const svgText = async (src) => (await fetch(src)).text();
export async function assetsReady() {
  await Promise.all(['500 20px Familjen', '700 20px Familjen', '900 20px "Big Shoulders"', '400 20px Anton', '600 20px InterV'].map((f) => document.fonts.load(f)));
  await document.fonts.ready;
  await Promise.all([...document.images].map((i) => (i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; }))));
}
// small deterministic random
export const rng = (seed) => () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let x = Math.imul(seed ^ (seed >>> 15), 1 | seed); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };
