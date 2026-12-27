// The 4 feed posts: text and logo as HTML over the 3D pictures, 1080x1350, exported at 2x.
//   node ras-el-3am/tools/posts.mjs PICTURES_DIR OUT_DIR [scale]
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { mark, lockup, NEON, INK, BONE, RED } from '../assets/brand.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const HERE = path.dirname(fileURLToPath(import.meta.url)), A = 'file://' + path.join(HERE, '..', 'assets') + '/';
const [pics, out, scale = 2] = process.argv.slice(2).map((v, i) => (i < 2 ? path.resolve(v) : +v));
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const css = `@font-face{font-family:Anton;src:url(${A}anton-latin-400-normal.woff2)}@font-face{font-family:F;font-weight:500;src:url(${A}familjen-grotesk-latin-500-normal.woff2)}
@font-face{font-family:F;font-weight:700;src:url(${A}familjen-grotesk-latin-700-normal.woff2)}@font-face{font-family:'Big Shoulders';font-weight:900;src:url(${A}big-shoulders-display-latin-900-normal.woff2)}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;position:relative;overflow:hidden;font:500 36px/1.25 F;color:${BONE};background:${INK}}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.a{position:absolute}.h{font-family:Anton;font-weight:400;line-height:1;white-space:nowrap}
.k{display:inline-block;padding:.17em .2em .13em;background:${NEON};color:${INK}}.r{background:${RED};color:#fff}.c{left:0;right:0;text-align:center}
.grain{position:absolute;inset:0;opacity:.13;mix-blend-mode:overlay;pointer-events:none}`;
const grain = `<svg class="grain" width="1080" height="1350"><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="3"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1350" filter="url(#gr)"/></svg>`;
const pic = (n) => `<img class="bg" src="file://${pics}/p${n}.jpg">`;
const shade = (v) => `<div class="a" style="inset:0;background:${v}"></div>`;

const post1 = pic(1) + shade('linear-gradient(#04100bcc,#04100b00 24%,#04100b00 70%,#04100bd9 84%)') + `
<div class="a c h" style="top:78px;font-size:104px">PACK <span class="k">FIN D’ANNÉE</span></div>
<div class="a c h" style="top:1050px;font-size:62px;display:flex;justify-content:center;gap:26px"><span>LOGO</span><i style="color:${NEON};font-style:normal">+</i><span>LOGO ANIMÉ</span><i style="color:${NEON};font-style:normal">+</i><span>3 POSTS</span></div>
<div class="a" style="left:64px;right:64px;top:1168px;height:112px;display:flex;align-items:center;justify-content:space-between">
<div style="font-weight:700;font-size:42px;line-height:1.22">L’offre tsakkar <span style="color:${NEON}">31/12</span><br>Ab3ath “2027” fel DM</div>${lockup(74)}</div>`;

const post2 = pic(2) + shade('linear-gradient(#14123399,#14123300 26%,#14123300 66%,#0a0a0af2 88%)') + `
<div class="a c h" style="top:70px;font-size:190px;text-shadow:0 8px 40px #14123399">MAZELOU</div>
<div class="a c" style="top:930px"><span class="h k r" style="font-size:138px;transform:rotate(-3deg);box-shadow:0 18px 40px #0008">AYEM</span></div>
<div class="a" style="left:64px;right:64px;top:1138px;display:flex;justify-content:space-between;align-items:end">
<div><div class="h" style="font-size:66px;margin-bottom:16px">PACK FIN D’ANNÉE</div><div style="font-size:36px;font-weight:700;line-height:1.25">Logo + logo animé + 3 posts<br>Ab3ath <span style="color:${NEON}">“2027”</span> fel DM 9bal 31/12</div></div>${lockup(74)}</div>`;

const col = (n, t, e) => `<div style="flex:1"><div class="h" style="font-size:52px;display:flex;gap:14px;align-items:center"><span class="k" style="font-size:38px;min-width:54px;text-align:center">${n}</span>${t}</div><div style="font-size:36px;font-weight:700;margin-top:12px;color:#3b443f">${e}</div></div>`;
const post3 = pic(3) + `<div style="color:${INK}">
<div class="a h" style="left:64px;top:78px;font-size:138px">OFFRE BLA DATE?</div>
<div class="a h" style="left:64px;top:232px;font-size:138px"><span class="k r">7AD MA YEZREB.</span></div>
<div class="a" style="left:64px;right:64px;top:1070px;display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:36px"><span>Ekteb 3 7ajet fi kol offre. Methel:</span>${lockup(52, { body: INK, eye: "#E9EBE0" })}</div>
<div class="a" style="left:64px;right:64px;top:1156px;display:flex;gap:26px">${col(1, 'CHNOUWA', '9ahwa + cake')}${col(2, 'L’CHKOUN', 'lel talaba')}${col(3, 'L’WAQTECH', '7atta 31/12')}</div>
</div>`;

// ---- post 4: cut paper
const poly = (pts, step, jit) => { const o = []; pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length], n = Math.max(1, Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]) / step)); for (let k = 0; k < n; k++) o.push([p[0] + (q[0] - p[0]) * k / n + (rnd() - .5) * jit, p[1] + (q[1] - p[1]) * k / n + (rnd() - .5) * jit]); }); return o.map((p) => p.map((v) => v.toFixed(1)).join(',')).join(' '); };
const torn = (pts, fill, grow = 9) => { const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length, cy = pts.reduce((s, p) => s + p[1], 0) / pts.length; const big = pts.map(([x, y]) => { const d = Math.hypot(x - cx, y - cy); return [x + (x - cx) / d * grow, y + (y - cy) / d * grow]; }); return `<g filter="url(#sh)"><polygon points="${poly(big, 11, 9)}" fill="#fff"/><polygon points="${poly(pts, 12, 7)}" fill="${fill}"/></g>`; };
const dots = (x, y, n, m, s, r, c) => Array.from({ length: n * m }, (_, i) => `<circle cx="${x + (i % n) * s + (Math.floor(i / n) % 2) * s / 2}" cy="${y + Math.floor(i / n) * s * .86}" r="${r * (1 - Math.floor(i / n) / m)}" fill="${c}"/>`).join('');
const paper = `<svg class="a" style="inset:0" width="1080" height="1350"><defs><filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="4" dy="9" stdDeviation="9" flood-opacity=".38"/></filter></defs>
<rect width="1080" height="1350" fill="#E4E6DC"/>${torn([[-40, -40], [640, -40], [470, 330], [-40, 420]], NEON)}${torn([[620, -40], [1120, -40], [1120, 560], [820, 440]], INK)}${torn([[-40, 900], [330, 800], [430, 1390], [-40, 1390]], RED)}${torn([[640, 1010], [1120, 860], [1120, 1390], [560, 1390]], NEON)}
${dots(700, 40, 12, 9, 30, 9, '#ECEEE855')}${dots(30, 1130, 11, 8, 30, 10, '#ffffff66')}</svg>`;
const ph = (w, h) => `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" style="display:block;overflow:visible"><rect x="-22" y="-14" width="${w}" height="${h}" rx="64" fill="${RED}"/><rect x="22" y="16" width="${w}" height="${h}" rx="64" fill="#1F8F5F"/><rect x="-11" y="-11" width="${w + 22}" height="${h + 22}" rx="74" fill="#fff"/><rect width="${w}" height="${h}" rx="62" fill="${INK}"/><rect x="16" y="16" width="${w - 32}" height="${h - 32}" rx="48" fill="#17201C"/>
<circle cx="110" cy="142" r="66" fill="none" stroke="${NEON}" stroke-width="7"/><circle cx="110" cy="142" r="54" fill="${INK}"/>
<rect x="204" y="104" width="180" height="24" rx="12" fill="${BONE}"/><rect x="204" y="146" width="120" height="18" rx="9" fill="#6b7a73"/>
<rect x="46" y="242" width="330" height="18" rx="9" fill="${BONE}"/><rect x="46" y="274" width="270" height="18" rx="9" fill="#93a19a"/><rect x="46" y="306" width="180" height="18" rx="9" fill="${NEON}"/>
<rect x="46" y="350" width="${w - 92}" height="54" rx="14" fill="${NEON}"/>
${[0, 1, 2].map((i) => `<rect x="${32 + i * 130}" y="434" width="124" height="156" rx="8" fill="${[NEON, RED, BONE][i]}"/><path d="M${32 + i * 130 + 96} 446l14 14-7 3-8 8 0 9-6-6-9 9-2-2 9-9-6-6 9 0 8-8z" fill="${i === 2 ? INK : '#fff'}"/>`).join('')}${[0, 1, 2].map((i) => `<rect x="${32 + i * 130}" y="596" width="124" height="96" rx="8" fill="#2A3630"/>`).join('')}</svg><div class="a" style="left:74px;top:112px">${mark({ style: 'width:72px' })}</div>`;
const note = (n, x, y, w, rot, t, d, bg = '#fff', ink = INK) => `<div class="a" style="left:${x}px;top:${y}px;width:${w}px;transform:rotate(${rot}deg);background:${bg};color:${ink};padding:22px 24px 24px;filter:drop-shadow(3px 8px 9px #0006)"><span class="h a" style="left:-30px;top:-34px;width:76px;height:76px;border-radius:50%;background:${RED};color:#fff;font-size:44px;display:grid;place-items:center;border:5px solid #fff">${n}</span><div class="h" style="font-size:50px;margin-left:26px">${t}</div><div style="font-size:34px;font-weight:700;line-height:1.2;margin-top:10px">${d}</div></div>`;
const post4 = paper + `
<div class="a h" style="left:64px;top:66px;font-size:150px;color:${INK};transform:rotate(-2deg)">3 7AJET</div>
<div class="a h" style="left:64px;top:232px;font-size:92px;transform:rotate(-2deg)"><span class="k" style="background:${INK};color:${BONE}">BADDALHOM</span> <span class="k r">9BAL 2027</span></div>
<div class="a" style="left:378px;top:438px;transform:rotate(-5deg) scale(.96);filter:drop-shadow(8px 18px 18px #0007)">${ph(442, 712)}</div>
${note(1, 72, 470, 306, -3, 'EL PROFIL', 'Logo ndhif, yban 7atta s8ir.')}${note(2, 706, 742, 318, 3, 'EL BIO', 'Chnouwa ta3mel, win, w kifech ykallmouk.')}${note(3, 72, 970, 366, 2, 'EL ÉPINGLÉS', 'A7sen 3 posts mte3ek, dima el fou9.')}
<div class="a" style="right:64px;bottom:54px;color:${INK};display:flex;flex-direction:column;align-items:flex-end;gap:14px"><span class="h k" style="background:${INK};color:${NEON};font-size:56px">SAVE EL POST</span><span style="display:inline-flex;align-items:center;gap:14px">${mark({ body: INK, eye: NEON, style: 'height:62px' })}<b style="font:900 60px/1 'Big Shoulders'">SNAKER</b></span></div>`;

const b = await chromium.launch(), names = ['1_pack', '2_mazelou_3_ayem', '3_offre_bla_date', '4_3_7ajet'];
fs.mkdirSync(out, { recursive: true });
await Promise.all([post1, post2, post3, post4].map(async (html, i) => {
  const f = path.join(pics, `_${i + 1}.html`);
  fs.writeFileSync(f, `<!doctype html><meta charset="utf-8"><style>${css}</style><body>${html}${grain}</body>`);
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: scale });
  await p.goto('file://' + f); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(out, names[i] + '.png') });
}));
await b.close();
