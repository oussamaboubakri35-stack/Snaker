// Photo set, step 6: the words. Makes the slides cut in two (before | after) and the full "after" posts.
// The big word stands in the picture: behind the product, painted on the wall. Each picture has its own font.
// usage: node slides.mjs WORK_DIR snaker.svg OUT_DIR [NAME...]     reads NAME_before.png, NAME_after.png and NAME_cut.png (white = the product)
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url)), [work, logo, out, ...only] = process.argv.slice(2), uri = (f, t) => `data:${t};base64,${fs.readFileSync(f).toString("base64")}`;
const face = fs.readdirSync(HERE + "/fonts").filter((f) => f.endsWith(".ttf")).map((f) => `@font-face{font-family:${f.slice(0, -4)};font-weight:100 1000;font-stretch:50% 150%;src:url(${uri(`${HERE}/fonts/${f}`, "font/ttf")})}`).join("");
const NIKE = "font-family:ArchivoItalic;font-weight:900;font-stretch:62%;letter-spacing:-.015em", UP = "font-family:Bowlby;transform:skewX(-8deg)", BULL = "font-family:Bebas;mix-blend-mode:multiply", NUT = "font-family:Caprasimo;mix-blend-mode:multiply", HEINZ = "font-family:AlfaSlab";

// move: size and place of the photo, so that the product stands on the line. half: words of the right half. left: words on the phone photo. full: words of the whole post.
export const SLIDES = [
  { id: "nike", move: [1.06, 0, 46], left: `<div style="${NIKE};left:36px;top:54px;font-size:122px;line-height:.94;color:#fff;text-shadow:0 2px 30px rgba(0,0,0,.35)">NAFS<br>ESSABBAT.</div>`, half: `<div style="${NIKE};left:574px;top:54px;font-size:122px;line-height:.94;color:#E8372B">DENYA<br>O5RA.</div>`,
    full: `<div class="c" style="${NIKE};top:74px;font-size:298px;line-height:1;color:#E8372B">3AL HWA.</div>` },
  { id: "7up", move: [1.05, 22, 60], half: `<div style="${UP};left:574px;top:64px;font-size:116px;line-height:1;color:#F1FFE4">BERDA.</div>`, full: `<div class="c" style="${UP};top:52px;font-size:236px;line-height:1;color:#F1FFE4">BERDA.</div>` },
  { id: "redbull", move: [1.1, -50, 0], half: `<div style="${BULL};left:580px;top:64px;font-size:232px;line-height:.95;color:#D3162B">TAYER.</div>`, full: `<div class="c" style="${BULL};top:40px;font-size:462px;line-height:.95;color:#D3162B">TAYER.</div>` },
  { id: "nutella", move: [1.05, 12, 40], half: `<div style="${NUT};left:580px;top:64px;font-size:142px;line-height:.98;color:#57270F">Sbe7<br>el 5ir.</div>`, full: `<div class="c" style="${NUT};top:88px;font-size:176px;line-height:1;color:#57270F">Sbe7 el 5ir.</div>` },
  { id: "heinz", move: [1.05, -8, 70], half: `<div style="${HEINZ};left:576px;top:60px;font-size:92px;line-height:1.02;color:#FFF4E0">BLA BIH?<br>LÉ.</div>`, full: `<div class="c" style="${HEINZ};top:66px;font-size:136px;line-height:1;color:#FFF4E0">BLA BIH? LÉ.</div>`, cta: ["W PRODUITEK ENTI?", "Ab3ath taswirtou fel DM."] },
];
const css = `${face}*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;position:relative;overflow:hidden;background:#0A0A0A}.ph,canvas{position:absolute;left:0;top:0;width:1080px;height:1350px;transform-origin:50% 0}.w div{position:absolute;white-space:nowrap;font-variant-numeric:lining-nums}.w .c{left:0;width:1080px;text-align:center}
.clip{position:absolute;inset:0;overflow:hidden}.line{position:absolute;left:538px;top:0;width:4px;height:1350px;background:#fff}.low{position:absolute;left:0;right:0;bottom:0;height:170px;background:linear-gradient(transparent,rgba(5,5,6,.62))}
.k{position:absolute;left:540px;top:1150px;width:60px;height:60px;border-radius:50%;background:#fff;transform:translate(-50%,-50%);box-shadow:0 3px 16px rgba(0,0,0,.35);display:grid;place-items:center}.tag{position:absolute;top:1150px;transform:translateY(-50%);font:700 34px/1 Archivo;font-stretch:108%;padding:14px 22px 15px;border-radius:99px;color:#fff;background:rgba(12,12,12,.58)}
.sig{position:absolute;bottom:36px;font:600 23px/1 Archivo;letter-spacing:.07em;color:#fff;white-space:nowrap;display:flex;align-items:center;gap:12px;height:36px}.sig img{width:36px;height:36px;border-radius:8px}.cta{position:absolute;left:0;right:0;bottom:0;height:190px;background:#0A0A0A;color:#fff;padding:34px 40px 0;text-align:center}.cta b{display:block;font:900 62px/1 Archivo;font-stretch:80%;color:#fff}.cta i{display:block;font:600 38px/1 Archivo;margin-top:16px;color:#2BFF9C}`;
const arrows = `<svg width="34" height="20" viewBox="0 0 40 24" fill="none" stroke="#0A0A0A" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4 3 12l8 8M29 4l8 8-8 8"/></svg>`, sign = `<img src="${uri(logo, "image/svg+xml")}">CONCEPT · DESIGN BY SNAKER`;

const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 }); fs.mkdirSync(out, { recursive: true });
for (const [i, s] of SLIDES.entries()) {
  if (only.length && !only.includes(s.id)) continue;
  const pic = (k) => uri(`${work}/${s.id}_${k}.png`, "image/png"), t = `transform:translate(${s.move[1]}px,${s.move[2]}px) scale(${s.move[0]})`, up = s.cta ? 160 : 0;
  // the photo is moved down: the empty band at the top is the first rows of the photo, mirrored
  const ph = (src) => `<img class="ph" style="${t} scaleY(-1);transform-origin:50% 0;clip-path:inset(0 0 80% 0)" src="${src}"><img class="ph" style="${t}" src="${src}">`;
  const after = (w) => `<div class="clip">${ph(pic("after"))}<div class="w">${w}</div><canvas id="c" width="2160" height="2700" style="${t}"></canvas></div>`;
  const cut = `${after(s.half)}<div class="clip" style="width:540px">${ph(pic("before"))}<div class="w">${s.left || ""}</div></div><div class="low"></div><div class="line"></div><div class="k" style="margin-top:${-up}px">${arrows}</div><div class="tag" style="right:590px;margin-top:${-up}px">9bal</div><div class="tag" style="left:590px;margin-top:${-up}px">Ba3d</div>`
    + (s.cta ? `<div class="cta"><b>${s.cta[0]}</b><i>${s.cta[1]}</i></div><div class="sig" style="right:36px;bottom:208px">${sign}</div>` : `<div class="sig" style="left:36px">TASWIRA B TELIFOUN</div><div class="sig" style="right:36px">${sign}</div>`);
  const full = `${after(s.full)}<div class="low"></div><div class="sig" style="left:0;width:1080px;justify-content:center">${sign}</div>`;
  for (const [n, h] of [[`slide_${i + 1}_${s.id}`, cut], [`post_${s.id}`, full]]) {
    await p.setContent(`<style>${css}</style>${h}`);
    await p.evaluate(async ([a, m]) => { const l = (u) => new Promise((r) => { const q = new Image(); q.onload = () => r(q); q.src = u; }), A = await l(a), M = await l(m), x = document.getElementById("c").getContext("2d", { willReadFrequently: true }); x.drawImage(M, 0, 0, 2160, 2700); const k = x.getImageData(0, 0, 2160, 2700).data; x.drawImage(A, 0, 0, 2160, 2700); const d = x.getImageData(0, 0, 2160, 2700); for (let j = 0; j < k.length; j += 4) d.data[j + 3] = k[j]; x.putImageData(d, 0, 0); await document.fonts.ready; await Promise.all([...document.images].map((q) => q.decode())); }, [pic("after"), pic("cut")]);
    await p.screenshot({ path: `${out}/${n}.png` });
  }
}
await b.close();
