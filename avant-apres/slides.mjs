// Photo set, step 8: the words. The big word stands in the picture (behind the product, or painted on the wall) and its font comes from the lettering of the product itself.
// usage: node slides.mjs WORK_DIR snaker.svg OUT_DIR --choix [NAME...]     three fonts for each product, numbered 1 2 3: send these first and wait for the answer
//        node slides.mjs WORK_DIR snaker.svg OUT_DIR nike=1 7up=2 ...       the slides cut in two (before | after) and the full posts, with the fonts that were chosen
// reads NAME_before.png, NAME_after.png and NAME_cut.png (white = the product)
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url)), [work, logo, out, ...rest] = process.argv.slice(2), choix = rest.includes("--choix"), ask = rest.filter((a) => a !== "--choix").map((a) => a.split("=")), uri = (f, t) => `data:${t};base64,${fs.readFileSync(f).toString("base64")}`;
const face = fs.readdirSync(HERE + "/fonts").filter((f) => f.endsWith(".ttf")).map((f) => `@font-face{font-family:${f.slice(0, -4)};font-weight:100 1000;font-stretch:50% 150%;src:url(${uri(`${HERE}/fonts/${f}`, "font/ttf")})}`).join("");
const WALL = "mix-blend-mode:multiply;", LEAN = "transform:skewX(-11deg);";

// move: size and place of the photo, so that the product stands on the line. words: lines of text, box: [left, top of the letters, width]. fonts: the first one is the nearest to the label. low: small letters. first: colour of the first letter
export const SLIDES = [
  { id: "nike", move: [1.06, 0, 46], words: { left: ["NAFS", "ESSABBAT."], half: ["DENYA", "O5RA."], full: ["3AL HWA."] }, box: { left: [38, 70, 452], half: [578, 70, 300], full: [46, 96, 984] },
    fonts: [{ css: "font-family:JostI;font-weight:900;transform:scaleX(.68);", color: "#E8372B" }, { css: "font-family:ArchivoItalic;font-weight:900;font-stretch:62%;", color: "#E8372B" }, { css: "font-family:LeagueGothic;" + LEAN, color: "#E8372B" }] },
  { id: "7up", move: [1.05, 22, 60], words: { half: ["berda."], full: ["berda."] }, box: { half: [584, 70, 440], full: [70, 70, 930] },
    fonts: [{ css: "font-family:ExoI;font-weight:900;letter-spacing:-.02em;", color: "#F1FFE4" }, { css: "font-family:KanitI;letter-spacing:-.02em;", color: "#F1FFE4", caps: 1 }, { css: "font-family:ChangaI;", color: "#C9F23A", caps: 1 }] },
  { id: "redbull", move: [1.1, -50, 0], words: { half: ["Tayer."], full: ["Tayer."] }, box: { half: [584, 80, 430], full: [84, 84, 900] },
    fonts: [{ css: "font-family:Jost;font-weight:700;letter-spacing:-.02em;" + WALL, color: "#D3162B" }, { css: "font-family:Jost;font-weight:600;letter-spacing:.12em;" + WALL, color: "#16269B", caps: 1 }, { css: "font-family:Bebas;" + WALL, color: "#D3162B", caps: 1 }] },
  { id: "nutella", move: [1.05, 12, 40], words: { half: ["sbe7", "el 5ir."], full: ["sbe7 el 5ir."] }, box: { half: [584, 84, 390], full: [80, 104, 920] },
    fonts: [{ css: "font-family:Urbanist;font-weight:900;letter-spacing:-.035em;" + WALL, color: "#DC1F2B", first: "#2A2523" }, { css: "font-family:Outfit;font-weight:800;letter-spacing:-.04em;" + WALL, color: "#57270F" }, { css: "font-family:Caprasimo;" + WALL, color: "#57270F" }] },
  { id: "heinz", move: [1.05, -8, 70], words: { half: ["BLA BIH?", "LÉ."], full: ["BLA BIH? LÉ."] }, box: { half: [582, 78, 410], full: [84, 96, 912] },
    fonts: [{ css: "font-family:Amaranth;", color: "#FFF4E0" }, { css: "font-family:AlegreyaSans;", color: "#FFF4E0" }, { css: "font-family:AlfaSlab;", color: "#FFF4E0" }], cta: ["W PRODUITEK ENTI?", "Ab3ath taswirtou fel DM."] },
];
const word = (s, k, f, color) => { const [x, y, w] = s.box[k]; return `<div class="fit" data-y="${y}" data-w="${w}" style="left:${x}px;color:${color || f.color};${f.css}transform-origin:0 0">${s.words[k].map((l, i) => { l = f.caps ? l.toUpperCase() : l; return f.first && !i ? `<span style="color:${f.first}">${l[0]}</span>${l.slice(1)}` : l; }).join("<br>")}</div>`; };
const css = `${face}*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#0A0A0A}.ph,canvas{position:absolute;left:0;top:0;width:1080px;height:1350px;transform-origin:50% 0}.w div{position:absolute;white-space:nowrap;font-variant-numeric:lining-nums}.w .fit{top:0;font-size:100px;line-height:.98}
.clip{position:absolute;inset:0;overflow:hidden}.line{position:absolute;left:538px;top:0;width:4px;height:1350px;background:#fff}.low{position:absolute;left:0;right:0;bottom:0;height:170px;background:linear-gradient(transparent,rgba(5,5,6,.62))}
.k{position:absolute;left:540px;top:1150px;width:60px;height:60px;border-radius:50%;background:#fff;transform:translate(-50%,-50%);box-shadow:0 3px 16px rgba(0,0,0,.35);display:grid;place-items:center}.tag{position:absolute;top:1150px;transform:translateY(-50%);font:700 34px/1 Archivo;font-stretch:108%;padding:14px 22px 15px;border-radius:99px;color:#fff;background:rgba(12,12,12,.58)}
.sig{position:absolute;bottom:36px;font:600 23px/1 Archivo;letter-spacing:.07em;color:#fff;white-space:nowrap;display:flex;align-items:center;gap:12px;height:36px}.sig img{width:36px;height:36px;border-radius:8px}.num{position:absolute;left:40px;bottom:40px;width:120px;height:120px;border-radius:50%;background:#fff;color:#0A0A0A;font:900 76px/120px Archivo;text-align:center;box-shadow:0 4px 24px rgba(0,0,0,.35)}.cta{position:absolute;left:0;right:0;bottom:0;height:190px;background:#0A0A0A;color:#fff;padding:34px 40px 0;text-align:center}.cta b{display:block;font:900 62px/1 Archivo;font-stretch:80%;color:#fff}.cta i{display:block;font:600 38px/1 Archivo;margin-top:16px;color:#2BFF9C}`;
const arrows = `<svg width="34" height="20" viewBox="0 0 40 24" fill="none" stroke="#0A0A0A" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4 3 12l8 8M29 4l8 8-8 8"/></svg>`, sign = `<img src="${uri(logo, "image/svg+xml")}">CONCEPT · DESIGN BY SNAKER`;

const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 }); fs.mkdirSync(out, { recursive: true });
async function shot(html, s, file) {
  const pic = (k) => uri(`${work}/${s.id}_${k}.png`, "image/png"); await p.setContent(`<style>${css}</style>${html}`);
  await p.evaluate(async ([a, m]) => {
    await document.fonts.ready; await Promise.all([...document.querySelectorAll(".fit")].map((e) => document.fonts.load(`${getComputedStyle(e).fontWeight} 100px ${getComputedStyle(e).fontFamily}`))); const x0 = document.createElement("canvas").getContext("2d");
    for (const e of document.querySelectorAll(".fit")) {                    // the size comes from the width, and the top of the letters stands on the asked line whatever the font
      const c = getComputedStyle(e), z = (100 * e.dataset.w) / e.getBoundingClientRect().width; x0.font = `${c.fontWeight} 100px ${c.fontFamily}`; const t = x0.measureText(e.innerText.split("\n")[0]), top = (98 - t.fontBoundingBoxAscent - t.fontBoundingBoxDescent) / 2 + t.fontBoundingBoxAscent - t.actualBoundingBoxAscent;
      e.style.fontSize = z + "px"; e.style.top = e.dataset.y - (top * z) / 100 + "px"; e.style.left = parseFloat(c.left) + parseFloat(c.left) - e.getBoundingClientRect().left + "px";
    }
    const l = (u) => new Promise((r) => { const q = new Image(); q.onload = () => r(q); q.src = u; }), A = await l(a), M = await l(m), x = document.getElementById("c").getContext("2d", { willReadFrequently: true });
    x.drawImage(M, 0, 0, 2160, 2700); const k = x.getImageData(0, 0, 2160, 2700).data; x.drawImage(A, 0, 0, 2160, 2700); const d = x.getImageData(0, 0, 2160, 2700); for (let j = 0; j < k.length; j += 4) d.data[j + 3] = k[j]; x.putImageData(d, 0, 0); await Promise.all([...document.images].map((q) => q.decode()));
  }, [pic("after"), pic("cut")]);
  await p.screenshot({ path: `${out}/${file}.png` });
}
for (const [i, s] of SLIDES.entries()) {
  const want = ask.find(([n]) => n === s.id); if (ask.length && !want) continue;
  const pic = (k) => uri(`${work}/${s.id}_${k}.png`, "image/png"), t = `transform:translate(${s.move[1]}px,${s.move[2]}px) scale(${s.move[0]})`, up = s.cta ? 160 : 0;
  // the photo is moved down: the empty band at the top is the first rows of the photo, mirrored
  const ph = (src) => `<img class="ph" style="${t} scaleY(-1);transform-origin:50% 0;clip-path:inset(0 0 80% 0)" src="${src}"><img class="ph" style="${t}" src="${src}">`;
  const after = (w) => `<div class="clip">${ph(pic("after"))}<div class="w">${w}</div><canvas id="c" width="2160" height="2700" style="${t}"></canvas></div>`;
  const full = (f) => `${after(word(s, "full", f))}<div class="low"></div><div class="sig" style="left:0;width:1080px;justify-content:center">${sign}</div>`;
  const cut = (f) => `${after(f ? word(s, "half", f) : "")}<div class="clip" style="width:540px">${ph(pic("before"))}<div class="w">${f && s.words.left ? word(s, "left", f, "#fff;text-shadow:0 2px 30px rgba(0,0,0,.35)") : ""}</div></div><div class="low"></div><div class="line"></div><div class="k" style="margin-top:${-up}px">${arrows}</div><div class="tag" style="right:590px;margin-top:${-up}px">9bal</div><div class="tag" style="left:590px;margin-top:${-up}px">Ba3d</div>`
    + (s.cta ? `<div class="cta"><b>${s.cta[0]}</b><i>${s.cta[1]}</i></div><div class="sig" style="right:36px;bottom:208px">${sign}</div>` : `<div class="sig" style="left:36px">TASWIRA B TELIFOUN</div><div class="sig" style="right:36px">${sign}</div>`);
  if (choix) {
    for (const [k, f] of s.fonts.entries()) await shot(full(f) + `<div class="num">${k + 1}</div>`, s, `choix_${s.id}_${k + 1}`);
    await shot(cut(null), s, `coupe_${s.id}`);                             // the two halves without words, to judge the photo alone
    continue;
  }
  if (!want || !s.fonts[want[1] - 1]) throw new Error(`${s.id}: which font? Send the pictures of --choix first, then ${s.id}=1, 2 or 3`);
  const f = s.fonts[want[1] - 1]; await shot(cut(f), s, `slide_${i + 1}_${s.id}`); await shot(full(f), s, `post_${s.id}`);
}
await b.close();
