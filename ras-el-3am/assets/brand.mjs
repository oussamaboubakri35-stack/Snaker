// The Snaker brand, taken from the owner's site (repo personel-web-site). Do not redraw the mark: use mark().
export const NEON = '#2BFF9C', DEEP = '#00B85C', INK = '#0A0A0A', BONE = '#eceee8', RED = '#ff4545';
export const CENTRE = 'M150,40 C60,30 50,95 100,100 C150,105 145,170 50,160';
let n = 0;
// body: colour or 'grad' (default). eye: the surface behind the mark. dia: the keyframe diamond.
export function mark({ body = 'grad', eye = INK, dia = '#fff', style = '' } = {}) {
  const id = `snk${n++}`, c = body === 'grad' ? `url(#${id})` : body;
  return `<svg viewBox="40 22 160 150" style="display:block;${style}"><defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="50" y1="30" x2="180" y2="170"><stop offset="0" stop-color="${NEON}"/><stop offset="1" stop-color="${DEEP}"/></linearGradient></defs>
    <path d="${CENTRE}" fill="none" stroke="${c}" stroke-width="16" stroke-linecap="round"/><path d="M134,32 C150,27 170,31 179,40 C170,49 150,53 134,48 Z" fill="${c}"/>
    <rect x="158.5" y="34.5" width="5.5" height="5.5" fill="${eye}" transform="rotate(45 161.25 37.25)"/><path d="M179,40 L188,40 L194,35.5 M188,40 L194,44.5" fill="none" stroke="${c}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="94" y="94" width="12" height="12" fill="${dia}" transform="rotate(45 100 100)"/></svg>`;
}
export const lockup = (h, o = {}) => `<span style="display:inline-flex;align-items:center;gap:${h * .22}px">${mark({ ...o, style: `height:${h}px` })}<b style="font:900 ${h * .92}px/1 'Big Shoulders';letter-spacing:0">SNAKER</b></span>`;
