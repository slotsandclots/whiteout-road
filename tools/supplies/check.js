// Checks data/supplies.json: for every car, both looks, and counts from 0 to past every cap, each object stays
// inside its area, no two objects overlap, and a unit keeps its place when the counts change.
// Usage: node tools/supplies/check.js [--svg out-folder]   (the SVGs are a top and a side view of each car, full)
'use strict';
const fs = require('fs'); const path = require('path');
const { areaOf, layout } = require('./layout.js');
const dir = path.join(__dirname, '..', '..', 'data');
const rd = n => JSON.parse(fs.readFileSync(path.join(dir, n), 'utf8').replace(/^\uFEFF/, ''));
const data = rd('supplies.json'); const config = rd('config.json');
const cars = new Set(config.cars.map(c => c.id));
for (const f of fs.readdirSync(dir).filter(f => /^opening_.*\.json$/.test(f))) for (const c of rd(f).cars || []) cars.add(c.id);
const problems = [];
for (const c of Object.keys(data.own)) if (!cars.has(c)) problems.push(`own: there is no car ${c}`);
const resources = config.resources.map(r => r.id);
for (const r of resources) if (!data.kinds[r]) problems.push(`resource ${r} has no kind`);
for (const k of Object.keys(data.kinds)) { if (!data.order.includes(k)) problems.push(`kind ${k} is not in order`); if (!resources.includes(k)) problems.push(`kind ${k} is not a resource`); }
const EPS = 0.01;
const inside = (o, a) => o.x - o.sx / 2 >= a.x[0] - EPS && o.x + o.sx / 2 <= a.x[1] + EPS && Math.abs(o.y) + o.sy / 2 <= a.y / 2 + EPS;
const overlap = (p, q) => Math.abs(p.x - q.x) < (p.sx + q.sx) / 2 - EPS && Math.abs(p.y - q.y) < (p.sy + q.sy) / 2 - EPS && p.z < q.z + q.sz - EPS && q.z < p.z + p.sz - EPS;
let checked = 0;
for (const car of cars) for (const look of data.own[car] ? ['real', 'low', 'own'] : ['real', 'low']) {
  const areas = areaOf(data, car, look); if (!areas) { problems.push(`${car}/${look}: no areas`); continue; }
  const full = {}; for (const k of data.order) full[k] = data.kinds[k].max;
  const place = {}; layout(data, areas, full).forEach(o => (place[o.kind + o.i] = o));
  for (let n = 0; n <= 40; n++) {
    const counts = {}; data.order.forEach((k, j) => (counts[k] = (n * (j + 3)) % 23)); if (n === 40) for (const k of data.order) counts[k] = 999;
    const objs = layout(data, areas, counts); checked++;
    for (const o of objs) {
      const a = areas[data.kinds[o.kind].area];
      if (!inside(o, a)) problems.push(`${car}/${look}: ${o.kind} ${o.i} sticks out of the ${data.kinds[o.kind].area} (x ${o.x - o.sx / 2}..${o.x + o.sx / 2}, area ${a.x})`);
      const p = place[o.kind + o.i]; if (!p || p.x !== o.x || p.y !== o.y || p.z !== o.z) problems.push(`${car}/${look}: ${o.kind} ${o.i} moves when the counts change`);
    }
    for (let i = 0; i < objs.length; i++) for (let j = i + 1; j < objs.length; j++) if (overlap(objs[i], objs[j])) problems.push(`${car}/${look}: ${objs[i].kind} ${objs[i].i} overlaps ${objs[j].kind} ${objs[j].i}`);
  }
}
const uniq = [...new Set(problems)];
console.log(`supplies: ${cars.size} cars, 2 or 3 looks each, ${checked} layouts checked, ${uniq.length} problems`);
uniq.slice(0, 30).forEach(p => console.log('  ' + p));

const svgAt = process.argv.indexOf('--svg');
if (svgAt > 0) {
  const out = process.argv[svgAt + 1]; fs.mkdirSync(out, { recursive: true });
  const col = c => `rgb(${c.map(v => Math.round(255 * Math.min(1, Math.pow(v, 1 / 2.2)))).join(',')})`;
  for (const car of ['minivan', 'pickup', 'cruiser', 'snowplow', 'ambulance', 'hearse', 'snowcat']) for (const look of ['real', 'low', 'own']) {
    const areas = areaOf(data, car, look); if (!areas) continue; const full = {}; for (const k of data.order) full[k] = data.kinds[k].max;
    const half = {}; for (const k of data.order) half[k] = Math.ceil(data.kinds[k].max / 3);
    const draw = (counts, oy) => {
      let s = ''; const S = 1.2; const X = x => 400 - x * S;
      for (const [name, a] of Object.entries(areas)) {
        s += `<rect x="${X(a.x[1])}" y="${oy + 60 - a.y / 2 * S}" width="${(a.x[1] - a.x[0]) * S}" height="${a.y * S}" fill="none" stroke="#999" stroke-dasharray="4"/><text x="${X(a.x[1])}" y="${oy + 52 - a.y / 2 * S}" font-size="10">${name} (top)</text>`;
        s += `<line x1="${X(a.x[1])}" x2="${X(a.x[0])}" y1="${oy + 260 - a.z * S * 0.5}" y2="${oy + 260 - a.z * S * 0.5}" stroke="#999"/>`;
      }
      for (const o of layout(data, areas, counts)) {
        const c = col(data.kinds[o.kind].color);
        s += `<rect x="${X(o.x + o.sx / 2)}" y="${oy + 60 + (o.y - o.sy / 2) * S}" width="${o.sx * S}" height="${o.sy * S}" fill="${c}" stroke="#333" stroke-width="0.5"/>`;
        s += `<rect x="${X(o.x + o.sx / 2)}" y="${oy + 260 - (o.z + o.sz) * S * 0.5}" width="${o.sx * S}" height="${o.sz * S * 0.5}" fill="${c}" stroke="#333" stroke-width="0.5"/>`;
      }
      return s;
    };
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="820" height="620" font-family="sans-serif"><rect width="820" height="620" fill="#f4f4f4"/>` +
      `<text x="10" y="18" font-size="13">${car} (${look}): full on the left half of the page, a third on the right. Front of the car to the left. Top view above, side view (z, half scale) below.</text>` +
      `<g>${draw(full, 20)}</g><g transform="translate(0,300)">${draw(half, 0)}</g></svg>`;
    fs.writeFileSync(path.join(out, `${car}_${look}.svg`), svg);
  }
  console.log('previews in ' + out);
}
process.exit(uniq.length ? 1 : 0);
