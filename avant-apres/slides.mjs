// Photo set, step 8: the words. The big word stands in the picture (behind the product, or painted on the wall) and its font comes from the lettering of the product itself.
// usage: node slides.mjs WORK_DIR snaker.svg OUT_DIR --choix [NAME...]     three fonts for each product, numbered 1 2 3: send these first and wait for the answer
//        node slides.mjs WORK_DIR snaker.svg OUT_DIR nike=1 7up=2 ...       the slides cut in two (before | after) and the full posts, with the fonts that were chosen
//        … nike=1 7up=2 --site       only the two pictures of the slider of the site: whole phone photo and whole post at the same place, without the line at the bottom
// reads NAME_before.png, NAME_after.png and NAME_cut.png (white = the product)
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url)), [work, logo, out, ...rest] = process.argv.slice(2), choix = rest.includes("--choix"), site = rest.includes("--site"), ask = rest.filter((a) => !a.startsWith("--")).map((a) => a.split("=")), uri = (f, t) => `data:${t};base64,${fs.readFileSync(f).toString("base64")}`;
const face = fs.readdirSync(HERE + "/fonts").filter((f) => f.endsWith(".ttf")).map((f) => `@font-face{font-family:${f.slice(0, -4)};font-weight:100 1000;font-stretch:50% 150%;src:url(${uri(`${HERE}/fonts/${f}`, "font/ttf")})}`).join("");
const WALL = "mix-blend-mode:multiply;", LEAN = "transform:skewX(-11deg);";

// move: size and place of the photo, so that the product stands on the line. fonts: 3 to choose from, the first one is the nearest to the label.
// Words used like in the reference carousel: one giant word behind the product, one small line in a label or leaning, a small note with an arrow, at most one handwritten word.
// left = on the phone photo, half = right half of the slide, full = the whole post. big: [text, left, top of the letters, width], stands behind the product.
// fade: the bottom of the word melts into the air. label: [text, left, top, size, background, colour]. note: [lines, left, top, size, colour, arrow]. hand: [text, left, top, width, colour, turn]
const ARROW = { downleft: "M66 4C62 34 44 54 12 60M12 60l20-14M12 60l22 10", upright: "M6 62C14 34 34 16 64 10M64 10L42 6M64 10L48 27", down: "M34 4C46 26 44 44 30 66M30 66l-6-22M30 66l20-12" };
export const SLIDES = [
  { id: "nike", name: "NIKE AIR MAX 90", move: [1.06, 0, 62], top: 400,
    fonts: [{ css: "font-family:JostI;font-weight:900;transform:scaleX(.68);", color: "#E8372B" }, { css: "font-family:ArchivoItalic;font-weight:900;font-stretch:62%;", color: "#E8372B" }, { css: "font-family:LeagueGothic;" + LEAN, color: "#E8372B" }],
    left: { big: [["NAFS", 40, 62, 340], ["ESSABBAT.", 36, 262, 460]] }, half: { big: [["DENYA", 574, 62, 452], ["O5RA.", 570, 262, 460]] },
    full: { big: [["HWA.", 44, 222, 990]], small: [["3AL", 68, 72, 236]], fade: 1, note: [["SA9EK MA", "TMESSECH EL ARDH."], 56, 1092, 36, "#fff", "upright"] } },
  { id: "7up", name: "7UP ZERO SUGAR", move: [1.05, 22, 100],
    fonts: [{ css: "font-family:ExoI;font-weight:900;letter-spacing:-.02em;", color: "#F1FFE4" }, { css: "font-family:KanitI;letter-spacing:-.02em;", color: "#F1FFE4", caps: 1 }, { css: "font-family:ChangaI;", color: "#C9F23A", caps: 1 }],
    half: { big: [["berda.", 566, 150, 474]], small: [["bel théli, bel 9ares!", 580, 74, 400, "#C9F23A"]] }, full: { big: [["berda.", 30, 138, 1010]], small: [["bel théli, bel 9ares!", 640, 52, 380, "#C9F23A"]] } },
  { id: "redbull", name: "RED BULL", move: [1.13, -51, 0],
    fonts: [{ css: "font-family:Jost;font-weight:700;letter-spacing:-.03em;" + WALL, color: "#D3162B" }, { css: "font-family:Jost;font-weight:600;letter-spacing:.12em;" + WALL, color: "#16269B", caps: 1 }, { css: "font-family:Bebas;" + WALL, color: "#D3162B", caps: 1 }],
    half: { big: [["Tayer.", 566, 70, 474]], label: ["EL 9AHWA MA KFETCH?", 576, 280, 34, "#16269B", "#fff"] }, full: { big: [["Tayer.", 44, 48, 980]], label: ["EL 9AHWA<br>MA KFETCH?", 44, 500, 40, "#16269B", "#fff"] } },
  { id: "nutella", name: "NUTELLA", move: [1.05, 12, 66], top: 330,
    fonts: [{ css: "font-family:Urbanist;font-weight:900;letter-spacing:-.035em;" + WALL, color: "#DC1F2B", first: "#2A2523" }, { css: "font-family:Outfit;font-weight:800;letter-spacing:-.04em;" + WALL, color: "#57270F" }, { css: "font-family:Caprasimo;" + WALL, color: "#57270F" }],
    half: { big: [["sbe7", 570, 70, 440]], hand: ["el 5ir!", 790, 262, 230, "#57270F", -7] }, full: { big: [["sbe7", 60, 74, 940]], hand: ["el 5ir!", 742, 462, 300, "#57270F", -7], note: [["el le9ma", "lowla."], 806, 770, 36, "#57270F", "down"] } },
  { id: "heinz", name: "HEINZ TOMATO KETCHUP", move: [1.05, -8, 120],
    fonts: [{ css: "font-family:Amaranth;", color: "#FFF4E0" }, { css: "font-family:AlegreyaSans;", color: "#FFF4E0" }, { css: "font-family:AlfaSlab;", color: "#FFF4E0" }],
    half: { big: [["LÉÉÉ.", 572, 146, 470]], label: ["BLA BIH?", 576, 56, 40, "#FFC83D", "#7C0A10"] }, full: { big: [["LÉÉÉ.", 40, 170, 1000]], label: ["BLA BIH?", 60, 58, 58, "#FFC83D", "#7C0A10"] }, cta: ["W PRODUITEK ENTI?", "Ab3ath taswirtou fel DM."] },
];
const fit = ([t, x, y, w, c], css, f) => { t = f && f.caps ? t.toUpperCase() : t; return `<div class="fit" data-y="${y}" data-w="${w}" style="left:${x}px;color:${c || f.color};${css}transform-origin:0 0">${f && f.first && !c ? `<span style="color:${f.first}">${t[0]}</span>${t.slice(1)}` : t}</div>`; };
const behind = (k, f, c) => [...(k.big || []).map((b) => fit([...b.slice(0, 4), c], f.css + (k.fade ? "-webkit-mask-image:linear-gradient(#000 52%,rgba(0,0,0,.3) 88%);" : ""), f)), ...(k.small || []).map((b) => fit([...b.slice(0, 4), c || b[4] || f.color], f.css, null))].join("");
const front = (k, f) => (k.label ? `<div class="label" style="left:${k.label[1]}px;top:${k.label[2]}px;font-size:${k.label[3]}px;background:${k.label[4]};color:${k.label[5]}">${k.label[0]}</div>` : "") + (k.hand ? `<div class="w">${fit(k.hand.slice(0, 5), `font-family:Kaushan;transform:rotate(${k.hand[5]}deg);`, null)}</div>` : "")
  + (k.note ? `<div class="note" style="left:${k.note[1]}px;top:${k.note[2]}px;color:${k.note[4]};font-size:${k.note[3]}px"><svg width="72" height="72" viewBox="0 0 72 72" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="${ARROW[k.note[5]]}"/></svg><div>${k.note[0].join("<br>")}</div></div>` : "");
const css = `${face}*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#0A0A0A}.ph,canvas{position:absolute;left:0;top:0;width:1080px;height:1350px;transform-origin:50% 0}.w div{position:absolute;white-space:nowrap;font-variant-numeric:lining-nums}.w .fit{top:0;font-size:100px;line-height:.98}.label{position:absolute;font-family:Montserrat;font-weight:800;line-height:1.08;padding:.36em .5em .38em;letter-spacing:-.01em;white-space:nowrap}.note{position:absolute;font-family:Montserrat;font-weight:800;line-height:1.08;display:flex;gap:14px;align-items:center;white-space:nowrap;text-shadow:0 1px 14px rgba(0,0,0,.28)}.foot{position:absolute;left:44px;right:44px;bottom:38px;display:flex;justify-content:space-between;align-items:center;font:600 24px/36px Montserrat;letter-spacing:.02em;color:#fff}.foot span{display:flex;gap:12px;align-items:center}.foot img{width:36px;height:36px;border-radius:8px}
.clip{position:absolute;inset:0;overflow:hidden}.line{position:absolute;left:538px;top:0;width:4px;height:1350px;background:#fff}.low{position:absolute;left:0;right:0;bottom:0;height:170px;background:linear-gradient(transparent,rgba(5,5,6,.62))}
.k{position:absolute;left:540px;top:1150px;width:60px;height:60px;border-radius:50%;background:#fff;transform:translate(-50%,-50%);box-shadow:0 3px 16px rgba(0,0,0,.35);display:grid;place-items:center}.tag{position:absolute;top:1150px;transform:translateY(-50%);font:700 34px/1 Archivo;font-stretch:108%;padding:14px 22px 15px;border-radius:99px;color:#fff;background:rgba(12,12,12,.58)}
.sig{position:absolute;bottom:36px;font:600 22px/1 Montserrat;letter-spacing:.02em;color:#fff;white-space:nowrap;display:flex;align-items:center;gap:12px;height:36px;text-shadow:0 1px 10px rgba(0,0,0,.7)}.sig img{width:36px;height:36px;border-radius:8px}.num{position:absolute;left:40px;bottom:40px;width:120px;height:120px;border-radius:50%;background:#fff;color:#0A0A0A;font:900 76px/120px Archivo;text-align:center;box-shadow:0 4px 24px rgba(0,0,0,.35)}.cta{position:absolute;left:0;right:0;bottom:0;height:190px;background:#0A0A0A;color:#fff;padding:34px 40px 0;text-align:center}.cta b{display:block;word-spacing:.12em;font:900 62px/1 Archivo;font-stretch:80%;color:#fff}.cta i{display:block;font:600 38px/1 Archivo;margin-top:16px;color:#2BFF9C}`;
const arrows = `<svg width="34" height="20" viewBox="0 0 40 24" fill="none" stroke="#0A0A0A" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4 3 12l8 8M29 4l8 8-8 8"/></svg>`, sign = `<img src="${uri(logo, "image/svg+xml")}">DESIGN BY SNAKER · CONCEPT`;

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
  // the photo is moved down: the empty band at the top is the first rows of the photo, mirrored, or (top) the sky or wall above the product stretched a little
  const [z, dx, dy] = s.move, band = (src) => (!dy ? "" : s.top ? `<img class="ph" style="transform:translate(${dx}px,0) scale(${z},${(z * (s.top + dy)) / s.top});clip-path:inset(0 0 ${100 - (100 * (s.top + 1)) / z / 1350}% 0);" src="${src}">` : `<img class="ph" style="${t} scaleY(-1);transform-origin:50% 0;clip-path:inset(0 0 80% 0)" src="${src}">`);
  const ph = (src) => `<img class="ph" style="${t}" src="${src}">${band(src)}`;
  const after = (w, over = "") => `<div class="clip">${ph(pic("after"))}<div class="w">${w}</div><canvas id="c" width="2160" height="2700" style="${t}"></canvas>${over}</div>`;
  const full = (f) => `${after(behind(s.full, f), front(s.full, f))}<div class="low"></div><div class="foot"><span>${s.name}</span><span><img src="${uri(logo, "image/svg+xml")}">DESIGN BY SNAKER</span><span>CONCEPT</span></div>`;
  const cut = (f) => `${after(f ? behind(s.half, f) : "", f ? front(s.half, f) : "")}<div class="clip" style="width:540px">${ph(pic("before"))}<div class="w">${f && s.left ? behind(s.left, f, "#fff") : ""}</div></div><div class="low"></div><div class="line"></div><div class="k" style="margin-top:${-up}px">${arrows}</div><div class="tag" style="right:590px;margin-top:${-up}px">9bal</div><div class="tag" style="left:590px;margin-top:${-up}px">Ba3d</div>`
    + (s.cta ? `<div class="cta"><b>${s.cta[0]}</b><i>${s.cta[1]}</i></div><div class="sig" style="right:36px;bottom:208px">${sign}</div>` : `<div class="sig" style="left:36px">TASWIRA B TELIFOUN</div><div class="sig" style="right:36px">${sign}</div>`);
  if (choix) {
    for (const [k, f] of s.fonts.entries()) await shot(full(f) + `<div class="num">${k + 1}</div>`, s, `choix_${s.id}_${k + 1}`);
    await shot(cut(null), s, `coupe_${s.id}`);                             // the two halves without words, to judge the photo alone
    continue;
  }
  if (!want || !s.fonts[want[1] - 1]) throw new Error(`${s.id}: which font? Send the pictures of --choix first, then ${s.id}=1, 2 or 3`);
  const f = s.fonts[want[1] - 1];
  if (site) { await shot(`<div class="clip">${ph(pic("before"))}</div><canvas id="c" width="2160" height="2700" style="display:none"></canvas>`, s, `site_${s.id}_avant`); await shot(after(behind(s.full, f), front(s.full, f)), s, `site_${s.id}_apres`); continue; }
  await shot(cut(f), s, `slide_${i + 1}_${s.id}`); await shot(full(f), s, `post_${s.id}`);
}
await b.close();
