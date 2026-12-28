// Step 5a: the drawn parts of the film (1080 x 1920, transparent): the phone camera, the words, the last screen.
// usage: node film.mjs WORK_DIR snaker.svg OUT_DIR
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
// the 7 of this font hangs below the line: lift it
const SEVEN = `<span style="display:inline-block;transform:translateY(-.16em) scale(1.22);transform-origin:50% 80%;margin:0 .03em">7</span>`;
const HERE = path.dirname(fileURLToPath(import.meta.url)), F = HERE + "/../snaker-reel/assets/fonts/", [work, logo, out] = process.argv.slice(2);
const uri = (f, t) => `data:${t};base64,${fs.readFileSync(f).toString("base64")}`;
const fonts = { Anton: F + "Anton.ttf", Barlow: F + "BarlowCondensedwght700.ttf", Lobster: F + "Lobster.ttf", Playfair: F + "PlayfairDisplaywght800.ttf", Grotesk: F + "SchibstedGroteskwght600.ttf" };
const css = `${Object.entries(fonts).map(([n, f]) => `@font-face{font-family:${n};src:url(${uri(f, "font/ttf")})}`).join("")}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;background:transparent;font-variant-numeric:lining-nums}.a{position:absolute}.c{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap}`;
const corner = (x, y, r) => `<path d="M0 46V8a8 8 0 0 1 8-8h38" transform="translate(${x} ${y}) rotate(${r})"/>`;
const parts = {
  // the photo sits in the 4:5 window from y = 285 to 1635, exactly where the design puts the product
  phone: `<div class="a" style="inset:0 0 auto 0;height:285px;background:#000"></div><div class="a" style="left:0;right:0;top:1635px;bottom:0;background:#000"></div>
    <svg class="a" style="left:0;top:0" width="1080" height="1920" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">
    <g opacity=".85"><path d="M96 196l-22 34h20l-8 28 30-38H96z"/><circle cx="984" cy="226" r="24"/><circle cx="984" cy="226" r="9"/></g>
    <g opacity=".34" stroke-width="2"><path d="M360 285V1635M720 285V1635M0 735H1080M0 1185H1080"/></g>
    <circle cx="540" cy="1772" r="62" stroke-width="8"/><circle cx="540" cy="1772" r="46" fill="#fff" stroke="none"/><rect x="118" y="1728" width="88" height="88" rx="14" fill="#2a2a2a" stroke="#777" stroke-width="3"/><path d="M900 1752a34 34 0 0 1 58 12M964 1792a34 34 0 0 1-58-12M958 1740v24h-24M906 1804v-24h24" stroke-width="5"/></svg>
    <div class="c" style="top:1660px;font:30px/1 Barlow;letter-spacing:.12em;color:#FFC93A">PHOTO</div>`,
  avant: `<div class="c" style="top:1392px"><span style="display:inline-block;background:rgba(10,10,10,.8);color:#fff;font:64px/1 Anton;letter-spacing:.02em;padding:12px 26px 16px;border-radius:8px">9BAL</span></div>`,
  apres: `<div class="c" style="top:1392px"><span style="display:inline-block;background:#2BFF9C;color:#0A0A0A;font:64px/1 Anton;letter-spacing:.02em;padding:12px 26px 16px;border-radius:8px">BA3D</span></div>`,
  hook1: `<div class="c" style="top:330px;font:148px/1 Anton;color:#fff;text-shadow:0 4px 30px rgba(0,0,0,.5)">NAFS EL 7OKKA.</div>`,
  hook2: `<div class="c" style="top:300px;font:168px/1 Anton;color:#2BFF9C;text-shadow:0 4px 34px rgba(0,0,0,.55)">DENYA O5RA.</div>`,
  manar: `<div class="c" style="top:352px;font:138px/1 Lobster;color:#FFF6E2;text-shadow:0 7px 0 #A8231C">El b7ar, fi 7okka.</div>`,
  warda: `<div class="c" style="top:356px;font:124px/1.02 Playfair;color:#A5121A">Nhar el ${SEVEN}ad<br><span style="font-size:92px">yebda houni.</span></div>`,
  boga: `<div class="c" style="top:1268px"><span style="display:inline-block;font:48px/1 Grotesk;background:#FFF1D6;color:#7A2305;padding:20px 32px 24px;border-radius:7px">Tesma3ha 9bal ma tochrobha.</span></div>`,
  oxo: `<div class="c" style="top:1268px"><span style="display:inline-block;font:48px/1 Grotesk;background:#141212;color:#FFC21A;padding:20px 32px 24px;border-radius:7px;transform:rotate(-2deg)">Te5ou wa7da. Tkammel el bakou.</span></div>`,
  sig: `<div class="c" style="top:246px;font:30px/1 Barlow;letter-spacing:.12em;color:#fff;text-shadow:0 0 5px rgba(0,0,0,.75),0 0 16px rgba(0,0,0,.75)">CONCEPT &nbsp;·&nbsp; DESIGN BY SNAKER</div>`,
  end1: `<div class="c" style="top:880px;font:176px/1 Anton;color:#ECEEE8">W PRODUITEK?</div>`,
  end2: `<div class="c" style="top:1090px"><span style="display:inline-block;background:#2BFF9C;color:#0A0A0A;font:84px/1 Anton;padding:20px 34px 26px;border-radius:10px">AB3ATH TASWIRTOU FEL DM</span></div>`,
  logo: `<img class="a" style="left:425px;top:560px;width:230px;border-radius:50px" src="${uri(logo, "image/svg+xml")}"><div class="c" style="top:1290px;font:40px/1 Barlow;letter-spacing:.2em;color:#ECEEE8">SNAKER · DESIGN W VIDEO</div>`,
};
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
fs.mkdirSync(out, { recursive: true });
for (const [n, h] of Object.entries(parts)) { await p.setContent(`<style>${css}</style>${h}`); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: `${out}/${n}.png`, omitBackground: true }); }
await b.close();
