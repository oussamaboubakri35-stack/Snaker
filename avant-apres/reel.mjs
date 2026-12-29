// Reel, step 2: everything that is drawn (1080 x 1920, transparent): the phone camera, the words in the fonts of the products, the last screen.
// usage: node reel.mjs snaker.svg OUT_DIR        writes OUT_DIR/NAME.png. The big words (w_NAME) go behind the product in reel.py, the others in front.
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url)), [logo, out] = process.argv.slice(2), uri = (f, t) => `data:${t};base64,${fs.readFileSync(f).toString("base64")}`;
const face = fs.readdirSync(HERE + "/fonts").filter((f) => f.endsWith(".ttf")).map((f) => `@font-face{font-family:${f.slice(0, -4)};font-weight:100 1000;font-stretch:50% 150%;src:url(${uri(`${HERE}/fonts/${f}`, "font/ttf")})}`).join("");
const NIKE = "font-family:JostI;font-weight:900;transform:scaleX(.68);", UP = "font-family:ExoI;font-weight:900;letter-spacing:-.02em;", BULL = "font-family:Jost;font-weight:700;letter-spacing:-.03em;", NUT = "font-family:Urbanist;font-weight:900;letter-spacing:-.035em;", HEINZ = "font-family:Amaranth;", HAND = "font-family:Kaushan;";
// text, left, top of the letters, width, font, colour: the size follows from the width
const fit = (t, x, y, w, css, c) => `<div class="fit" data-y="${y}" data-w="${w}" style="left:${x}px;color:${c};${css}transform-origin:0 0">${t}</div>`;
const label = (t, x, y, s, bg, c) => `<div class="label" style="left:${x}px;top:${y}px;font-size:${s}px;background:${bg};color:${c}">${t}</div>`;
const pill = (t, bg, c) => `<div class="c" style="top:1364px"><span style="display:inline-block;font:700 44px/1 Archivo;font-stretch:108%;padding:17px 30px 19px;border-radius:99px;color:${c};background:${bg}">${t}</span></div>`;
const ui = `<svg class="a" style="left:0;top:0" width="1080" height="1920" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><g opacity=".85"><path d="M96 196l-22 34h20l-8 28 30-38H96z"/><circle cx="984" cy="226" r="24"/><circle cx="984" cy="226" r="9"/></g><g opacity=".3" stroke-width="2"><path d="M360 285V1635M720 285V1635M0 735H1080M0 1185H1080"/></g><circle cx="540" cy="1772" r="62" stroke-width="8"/><circle cx="540" cy="1772" r="46" fill="#fff" stroke="none"/><rect x="118" y="1728" width="88" height="88" rx="14" fill="#2a2a2a" stroke="#777" stroke-width="3"/><path d="M900 1752a34 34 0 0 1 58 12M964 1792a34 34 0 0 1-58-12M958 1740v24h-24M906 1804v-24h24" stroke-width="5"/></svg><div class="c" style="top:1660px;font:700 28px/1 Montserrat;letter-spacing:.1em;color:#FFC93A">PHOTO</div>`;
const parts = {
  phone: `<div class="a" style="inset:0 0 auto 0;height:285px;background:#000"></div><div class="a" style="left:0;right:0;top:1635px;bottom:0;background:#000"></div>${ui}`,
  focus: `<svg class="a" style="left:0;top:0" width="1080" height="1920" fill="none" stroke="#FFC93A" stroke-width="5"><path d="M330 730v-60h60M750 730v-60h-60M330 1190v60h60M750 1190v60h-60"/></svg>`,
  handle: `<div class="a" style="left:492px;top:912px;width:96px;height:96px;border-radius:50%;background:#fff;display:grid;place-items:center"><svg width="54" height="32" viewBox="0 0 40 24" fill="none" stroke="#0A0A0A" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4 3 12l8 8M29 4l8 8-8 8"/></svg></div>`,
  avant: pill("9bal", "rgba(12,12,12,.72)", "#fff"), apres: pill("Ba3d", "#2BFF9C", "#0A0A0A"),
  sig: `<div class="c" style="top:1452px;font:600 25px/1 Montserrat;letter-spacing:.03em;color:#fff;text-shadow:0 1px 9px rgba(0,0,0,.8),0 0 3px rgba(0,0,0,.5)">CONCEPT · DESIGN BY SNAKER</div>`,
  hook: fit("NAFS", 80, 318, 520, NIKE, "#fff") + fit("ESSABBAT.", 74, 556, 800, NIKE, "#fff"),
  w_nike1: fit("DENYA", 86, 240, 900, NIKE, "#E8372B"), w_nike2: fit("O5RA.", 80, 528, 690, NIKE, "#E8372B"),
  w_7up: fit("berda.", 76, 346, 928, UP, "#F1FFE4"), f_7up: fit("bel théli, bel 9ares!", 500, 262, 470, UP, "#C9F23A"),
  w_redbull: fit("Tayer.", 398, 300, 940, BULL, "#D3162B"), f_redbull: label("EL 9AHWA<br>MA KFETCH?", 76, 800, 44, "#16269B", "#fff"),
  w_nutella: fit(`<span style="color:#2A2523">s</span>be7`, 92, 262, 880, NUT, "#DC1F2B"), f_nutella: fit("el 5ir!", 746, 670, 270, HAND + "transform:rotate(-7deg);", "#57270F"),
  f_heinz1: label("BLA BIH?", 252, 420, 110, "#FFC83D", "#7C0A10"), w_heinz: fit("LÉÉÉ.", 76, 262, 928, HEINZ, "#FFF4E0"),
  end1: fit("W PRODUITEK", 90, 610, 900, "font-family:Archivo;font-weight:900;font-stretch:72%;word-spacing:.08em;", "#fff"), end2: fit("ENTI?", 262, 810, 556, "font-family:Archivo;font-weight:900;font-stretch:72%;", "#fff"),
  end3: `<div class="c" style="top:1130px"><span style="display:inline-block;background:#2BFF9C;color:#0A0A0A;font:900 58px/1 Archivo;font-stretch:84%;padding:26px 38px 28px;border-radius:14px">AB3ATH TASWIRTOU FEL DM</span></div>`,
  logo: `<img class="a" style="left:450px;top:345px;width:180px;border-radius:40px;box-shadow:0 6px 40px rgba(0,0,0,.45)" src="${uri(logo, "image/svg+xml")}">`,
};
const css = `${face}*{margin:0;box-sizing:border-box}body{width:1536px;height:1920px;position:relative;overflow:hidden;background:transparent}.a{position:absolute}.c{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap}.fit{position:absolute;top:0;font-size:100px;line-height:.98;white-space:nowrap;font-variant-numeric:lining-nums}.label{position:absolute;font-family:Montserrat;font-weight:800;line-height:1.08;padding:.36em .5em .38em;letter-spacing:-.01em;white-space:nowrap}`;
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); fs.mkdirSync(out, { recursive: true });
for (const [n, h] of Object.entries(parts)) {
  await p.setContent(`<style>${css}</style>${h}`);
  await p.evaluate(async () => {
    await document.fonts.ready; await Promise.all([...document.querySelectorAll(".fit")].map((e) => document.fonts.load(`${getComputedStyle(e).fontWeight} 100px ${getComputedStyle(e).fontFamily}`))); const x0 = document.createElement("canvas").getContext("2d");
    for (const e of document.querySelectorAll(".fit")) {                    // the size comes from the width, and the top of the letters stands on the asked line whatever the font
      const c = getComputedStyle(e), z = (100 * e.dataset.w) / e.getBoundingClientRect().width; x0.font = `${c.fontWeight} 100px ${c.fontFamily}`; const t = x0.measureText(e.innerText), top = (98 - t.fontBoundingBoxAscent - t.fontBoundingBoxDescent) / 2 + t.fontBoundingBoxAscent - t.actualBoundingBoxAscent;
      e.style.fontSize = z + "px"; e.style.top = e.dataset.y - (top * z) / 100 + "px"; e.style.left = parseFloat(c.left) + parseFloat(c.left) - e.getBoundingClientRect().left + "px";
    }
    await Promise.all([...document.images].map((q) => q.decode()));
  });
  await p.setViewportSize({ width: n === "w_redbull" ? 1536 : 1080, height: 1920 });
  await p.screenshot({ path: `${out}/${n}.png`, omitBackground: true });
}
await b.close();
