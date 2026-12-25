// Film finish for 3D and type scenes: real motion blur (several instants averaged per frame), bloom, lens bulge, colour fringe, vignette, grain.
//   const post = new Post(renderer, 1080, 1920);
//   post.frame({ times: [t0, t1, ...], draw: (t, jx, jy) => {...render into the current target...}, look: { bloom, lens, fringe, vig, grain, flash } });
import * as THREE from '../assets/three.module.min.js';
const V = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export class Post {
  constructor(r, w, h, samples = 4) {
    Object.assign(this, { r, w, h });
    const T = (a, b, o = {}) => new THREE.WebGLRenderTarget(a, b, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...o });
    this.sceneRT = T(w, h, { samples, depthBuffer: true }); this.acc = T(w, h, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.sum = T(w, h);
    this.mips = []; for (let i = 1; i <= 6; i++) this.mips.push([T(w >> i, h >> i), T(w >> i, h >> i)]);
    this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.q);
    const m = (f, un, o = {}) => new THREE.ShaderMaterial({ vertexShader: V, fragmentShader: 'varying vec2 u; precision highp float;' + f, uniforms: Object.fromEntries(Object.entries(un).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false, toneMapped: false, ...o });
    this.add = m('uniform sampler2D a; uniform float k; void main(){ gl_FragColor = vec4(min(texture2D(a,u).rgb, vec3(24.)) * k, 1.); }', { a: null, k: 1 }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, transparent: true });
    this.copy = m('uniform sampler2D a; void main(){ gl_FragColor = vec4(texture2D(a,u).rgb,1.); }', { a: null });
    this.down = m('uniform sampler2D a; uniform vec2 p; uniform float th; void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec2 o=vec2(i<2?-1.:1., (i==0||i==2)?-1.:1.); c+=texture2D(a,u+o*p).rgb; } c*=.25; if(th>0.){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(th*.6,th*1.5,l); } gl_FragColor=vec4(c,1.); }', { a: null, p: new THREE.Vector2(), th: 0 });
    this.up = m('uniform sampler2D a,b; uniform vec2 p; uniform float k; void main(){ vec3 c=vec3(0.); float w=0.; for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++){ float g=(x==0?2.:1.)*(y==0?2.:1.); c+=g*texture2D(b,u+vec2(x,y)*p).rgb; w+=g; } gl_FragColor=vec4(texture2D(a,u).rgb + c/w*k, 1.); }', { a: null, b: null, p: new THREE.Vector2(), k: 1 });
    this.out = m(`uniform sampler2D a,b; uniform float bloom,lens,fringe,vig,grain,seed,bar,asp; uniform vec4 flash; uniform vec3 frame;
      vec2 bend(vec2 v, float k){ vec2 d=v-.5; d.x*=asp; float r=dot(d,d); d*=1.+k*(r-.18); d.x/=asp; return d+.5; }
      float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233))+seed*7.13)*43758.5453); }
      vec3 one(vec2 v){ return texture2D(a,v).rgb + texture2D(b,v).rgb*bloom; }
      vec3 neutral(vec3 c){ float pk=max(c.r,max(c.g,c.b)); const float s=.80; if(pk<s) return c; float d=1.-s; float n=1.-d*d/(pk+d-s); c*=n/pk; float g=1.-1./(.12*(pk-n)+1.); return mix(c,vec3(n),g); }
      void main(){ vec2 e=u-.5; vec3 c;
        c.r=one(bend(u,lens+fringe)).r; c.g=one(bend(u,lens)).g; c.b=one(bend(u,lens-fringe)).b;
        float r=length(vec2(e.x*asp,e.y)); c*=1.-vig*smoothstep(.12,.62,r);
        if(bar>.0){ vec2 q=bend(u,lens); float y=abs(q.y-.568)+ (q.x-.474)*(q.x-.474)*bar*.13; float edge=mix(.72,.082,bar); c=mix(c,frame,smoothstep(edge-.0012,edge+.0012,y)); }
        c=neutral(max(c,0.)); c=mix(c,flash.rgb,flash.a);
        c=mix(c*12.92, 1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055, step(.0031308,c));
        c+=(h(gl_FragCoord.xy)+h(gl_FragCoord.xy+17.)-1.)*grain; gl_FragColor=vec4(c,1.); }`,
      { a: null, b: null, bloom: 0, lens: 0, fringe: 0, vig: 0, grain: 0, seed: 0, bar: 0, asp: w / h, flash: new THREE.Vector4(0, 0, 0, 0), frame: new THREE.Vector3(0, 0, 0) });
  }
  pass(mat, to, set = {}, clear = false) { for (const k in set) mat.uniforms[k].value = set[k]; this.q.material = mat; this.r.setRenderTarget(to); this.r.autoClear = clear; this.r.render(this.sc, cam); }
  frame({ times, draw, look = {} }) {
    const { r } = this, n = times.length; r.setRenderTarget(this.acc); r.setClearColor(0, 0); r.clear();
    times.forEach((t, i) => {
      r.setRenderTarget(this.sceneRT); r.autoClear = true; draw(t, ((i * .618034) % 1) - .5, ((i + .5) / n) - .5, this.sceneRT);
      this.pass(this.add, this.acc, { a: this.sceneRT.texture, k: 1 / n });
    });
    this.pass(this.copy, this.sum, { a: this.acc.texture });
    const L = { bloom: 0, lens: 0, fringe: 0, vig: 0, grain: .016, bar: 0, flash: [0, 0, 0, 0], frame: [0, 0, 0], threshold: .8, ...look }; let b = null;
    if (L.bloom > 0) {
      let src = this.sum; this.mips.forEach(([m], i) => { this.pass(this.down, m, { a: src.texture, p: new THREE.Vector2(.5 / src.width, .5 / src.height), th: i ? 0 : L.threshold }); src = m; });
      let low = this.mips.at(-1)[0]; for (let i = this.mips.length - 2; i >= 0; i--) { const [m, o] = this.mips[i]; this.pass(this.up, o, { a: m.texture, b: low.texture, p: new THREE.Vector2(1 / low.width, 1 / low.height), k: .95 }); low = o; } b = low.texture;
    }
    this.pass(this.out, null, { a: this.sum.texture, b, bloom: L.bloom / 5, lens: L.lens, fringe: L.fringe, vig: L.vig, grain: L.grain, bar: L.bar, seed: Math.round(times[0] * 30) % 97, flash: new THREE.Vector4(...L.flash), frame: new THREE.Vector3(...L.frame) });
  }
}
// a small photo studio for reflections: dark room, soft boxes, one coloured rim
export function studio(r, { tint = 0x2bff9c, k = 1 } = {}) {
  const s = new THREE.Scene(); s.background = new THREE.Color(0x020403);
  const box = (w, h, x, y, z, c, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i * k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  box(9, 4, 0, 9, 3, 0xffffff, 9); box(2.2, 12, -9, 1, 4, 0xffffff, 6); box(1.6, 12, 9, 0, -2, tint, 7); box(5, 1.2, 4, -7, 5, tint, 2.5); box(3, 9, 6, 3, 9, 0xdfe9ff, 2.2); box(12, 3, 0, 3, -10, tint, 2);
  const g = new THREE.PMREMGenerator(r), t = g.fromScene(s, .025).texture; g.dispose(); return t;
}
