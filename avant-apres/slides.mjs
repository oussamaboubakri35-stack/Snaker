// Step 4: the words. Makes the slides cut in two (before | after) and the full "after" posts.
// usage: node slides.mjs WORK_DIR snaker.svg OUT_DIR [NAME...]     reads NAME_before.png, NAME_after.png (and NAME_split.png when it exists)
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

// the 7 of this font hangs below the line: lift it
const SEVEN = `<span style="display:inline-block;transform:translateY(-.16em) scale(1.22);transform-origin:50% 80%;margin:0 .03em">7</span>`;
const HERE = path.dirname(fileURLToPath(import.meta.url));
const [work, logo, out, ...only] = process.argv.slice(2);
const uri = (f, t) => `data:${t};base64,${fs.readFileSync(f).toString("base64")}`;
const F = HERE + "/../snaker-reel/assets/fonts/";
const fonts = { Anton: F + "Anton.ttf", Barlow: F + "BarlowCondensedwght700.ttf", Lobster: F + "Lobster.ttf", Playfair: F + "PlayfairDisplaywght800.ttf", Grotesk: F + "SchibstedGroteskwght800.ttf", Chango: HERE + "/fonts/Chango-Regular.ttf" };
const face = Object.entries(fonts).map(([n, f]) => `@font-face{font-family:${n};src:url(${uri(f, "font/ttf")})}`).join("");

// split: words for the right half (540 to 1080). full: words for the whole post. Order = order of the slides.
export const SLIDES = [
  { id: "harissa", split: ``, hook: ["NAFS EL 7OKKA.", "DENYA O5RA."],
    full: `<div class="t c" style="top:52px;font:98px/1 Anton;white-space:nowrap;color:#FFF1D2">EL PHARE MTA3 KOL TAWLA.</div>` },
  { id: "manar", split: `<div class="t" style="left:540px;width:540px;top:122px;text-align:center;font:74px/.98 Lobster;color:#FFF6E2;text-shadow:0 5px 0 #A8231C">El b7ar,<br>fi 7okka.</div>`,
    full: `<div class="t c" style="top:78px;font:138px/1 Lobster;color:#FFF6E2;text-shadow:0 7px 0 #A8231C">El b7ar, fi 7okka.</div>` },
  { id: "boga", split: ``, full: `<div class="lab" style="bottom:96px;background:#FFF1D6;color:#7A2305">Tesma3ha 9bal ma tochrobha.</div>` },
  { id: "warda", split: `<div class="t" style="left:566px;width:490px;top:128px;font:66px/1.02 Playfair;color:#A5121A">Nhar el ${SEVEN}ad<br>yebda houni.</div>`,
    full: `<div class="t c" style="top:74px;font:118px/1.02 Playfair;color:#A5121A">Nhar el ${SEVEN}ad<br><span style="font-size:88px">yebda houni.</span></div>` },
  { id: "oxo", split: ``, tag: 238, cta: ["W PRODUITEK?", "AB3ATH TASWIRTOU FEL DM."], full: `<div class="lab" style="bottom:84px;background:#141212;color:#FFC21A;transform:translateX(-50%) rotate(-2deg)">Te5ou wa7da. Tkammel el bakou.</div>` },
];
const css = `${face}*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#0A0A0A}img{display:block}
.bg{position:absolute;inset:0;width:1080px;height:1350px}.half{position:absolute;left:0;top:0;width:540px;height:1350px;overflow:hidden}.t{position:absolute;font-variant-numeric:lining-nums}.c{left:0;width:1080px;text-align:center}
.lab{position:absolute;left:50%;transform:translateX(-50%);font:42px/1 Grotesk;font-variant-numeric:lining-nums;padding:20px 30px 22px;white-space:nowrap;border-radius:6px}
.tag{position:absolute;top:44px;font:46px/1 Anton;letter-spacing:.02em;padding:9px 18px 11px;border-radius:5px}.sig{position:absolute;bottom:34px;font:27px/1 Barlow;letter-spacing:.09em;color:#fff;white-space:nowrap}
.shade{position:absolute;left:0;right:0;bottom:0;height:190px;background:linear-gradient(transparent,rgba(5,5,8,.72))}.line{position:absolute;left:537px;top:0;width:6px;height:1350px;background:#fff}
.key{position:absolute;left:540px;top:1096px;width:62px;height:62px;background:#fff;transform:translate(-50%,-50%) rotate(45deg);border-radius:7px;box-shadow:0 4px 18px rgba(0,0,0,.45)}
.arr{position:absolute;left:540px;top:1096px;transform:translate(-50%,-50%)}.mark{position:absolute;bottom:26px;width:42px;height:42px;border-radius:9px}`;
const sig = (x, a) => `<img class="mark" src="${uri(logo, "image/svg+xml")}" style="${x}"><div class="sig" style="${a}">CONCEPT &nbsp;·&nbsp; DESIGN BY SNAKER</div>`;
const arrows = `<svg class="arr" width="40" height="24" viewBox="0 0 40 24" fill="none" stroke="#0A0A0A" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4 3 12l8 8M29 4l8 8-8 8"/></svg>`;

const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
fs.mkdirSync(out, { recursive: true });
for (const [i, s] of SLIDES.entries()) {
  if (only.length && !only.includes(s.id)) continue;
  const pic = (k) => uri(`${work}/${s.id}_${k}.png`, "image/png"), after = pic("after"), half = fs.existsSync(`${work}/${s.id}_split.png`) ? pic("split") : after;
  const top = s.tag || (s.hook ? 150 : 44), hook = s.hook ? s.hook.map((w, j) => `<div class="t" style="${j ? "left:566px;color:#2BFF9C" : "left:34px;color:#fff"};top:34px;font:${j ? 88 : 78}px/1 Anton;white-space:nowrap;text-shadow:0 2px 22px rgba(0,0,0,.55)">${w}</div>`).join("") : "";
  const cta = s.cta ? `<div class="t c" style="bottom:104px;height:0"></div><div class="lab" style="bottom:92px;background:#0A0A0A;color:#fff;font:62px/1 Anton;padding:20px 30px 24px"><span style="color:#2BFF9C">${s.cta[0]}</span> ${s.cta[1]}</div>` : "";
  const cut = `<img class="bg" src="${half}"><div class="half"><img class="bg" src="${pic("before")}"></div><div class="shade"></div><div class="line"></div>${s.cta ? "" : `<div class="key"></div>${arrows}`}
    <div class="tag" style="left:34px;top:${top}px;background:rgba(10,10,10,.78);color:#fff">9BAL</div><div class="tag" style="right:34px;top:${top}px;background:#2BFF9C;color:#0A0A0A">BA3D</div>${hook}${s.split}${cta}
    <div class="sig" style="left:34px">TASWIRA B TELIFOUN</div>${sig("right:34px", "right:90px")}`;
  const full = `<img class="bg" src="${after}"><div class="shade"></div>${s.full}${sig("left:50%;margin-left:-216px", "left:50%;margin-left:-160px")}`;
  for (const [n, h] of [[`slide_${i + 1}_${s.id}`, cut], [`post_${s.id}`, full]]) {
    await p.setContent(`<style>${css}</style>${h}`); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: `${out}/${n}.png` });
  }
}
await b.close();
