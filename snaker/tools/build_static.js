// Build a static copy of the site for GitHub Pages (no server, no admin panel).
//
//   node tools/build_static.js [outDir] [basePath]
//
// The API answers become plain files (api/profile, api/projects), media paths become
// relative, and the page is marked data-static so the contact form opens an email.
'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const PUBLIC = path.join(ROOT, 'public');
const OUT = path.resolve(process.argv[2] || path.join(ROOT, '_site'));
const BASE = (process.argv[3] || '/').replace(/\/?$/, '/'); // e.g. /Snaker/

fs.rmSync(OUT, { recursive: true, force: true });
fs.cpSync(PUBLIC, OUT, {
  recursive: true,
  filter: (src) => !src.startsWith(path.join(PUBLIC, 'admin')),
});

const db = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'db.json'), 'utf8'));
const rel = (v) => (typeof v === 'string' && /^\/(work|uploads)\//.test(v) ? v.slice(1) : v);
const projects = [...db.projects]
  .sort((a, b) => (a.createdAt < b.createdAt ? 1 : -1))
  .map((p) => ({ ...p, cover: rel(p.cover), video: rel(p.video), gallery: (p.gallery || []).map(rel) }));

fs.mkdirSync(path.join(OUT, 'api'), { recursive: true });
fs.writeFileSync(path.join(OUT, 'api', 'profile'), JSON.stringify(db.profile));
fs.writeFileSync(path.join(OUT, 'api', 'projects'), JSON.stringify(projects));

const index = path.join(OUT, 'index.html');
fs.writeFileSync(index, fs.readFileSync(index, 'utf8').replace('<html lang="en">', '<html lang="en" data-static>'));

// 404.html is served from any missing path, so its links must be absolute.
const nf = path.join(OUT, '404.html');
fs.writeFileSync(nf, fs.readFileSync(nf, 'utf8').replace(/(href|src)="\//g, `$1="${BASE}`));

fs.writeFileSync(path.join(OUT, '.nojekyll'), '');
console.log(`Static site written to ${OUT} (${projects.length} projects, base ${BASE})`);
