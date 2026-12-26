// data/stop_sets.json: does every event exist, is none of them acted already, are all names known? node tools/stopsets/check.js
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '..', '..'), read = f => JSON.parse(fs.readFileSync(path.join(R, f), 'utf8').replace(/^\uFEFF/, ''));
const bad = [], sets = read('data/stop_sets.json').sets, houses = read('data/own_buildings.json'), scenes = read('data/scenes.json').scenes, src = path.join(R, 'WhiteoutRoad/Source/WhiteoutRoad');
const ids = new Set(), walk = o => { if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === 'object') { if (typeof o.id === 'string') ids.add(o.id); Object.values(o).forEach(walk); } };
for (const f of fs.readdirSync(path.join(R, 'data')).filter(f => /^events.*\.json$/.test(f))) walk(read('data/' + f));
const pl = read('data/parts.json').place, places = Array.isArray(pl) ? pl.map(p => p.id) : Object.keys(pl);
const acted = new Set(); // the events whose stop is acted in WRStops*.inl
for (const f of fs.readdirSync(src).filter(f => /^WRStops.*\.inl$/.test(f))) { const t = fs.readFileSync(path.join(src, f), 'utf8'); for (const m of t.matchAll(/for \(const TCHAR\* X : \{([^}]*)\}\) \{ if \(Id == X\)/g)) for (const q of m[1].matchAll(/"(\w+)"/g)) acted.add(q[1]); }
const props = (list, name, known) => { for (const p of list || []) { if (p.in && !known.has(p.in)) bad.push(`${name}: "in": "${p.in}" is not there yet`); if (p.id) known.add(p.id); if (p.shape === 'model' && !/^\/Game\//.test(p.mesh || '')) bad.push(`${name}: a model without a mesh`); if (p.shape && !['box', 'sphere', 'cylinder', 'group', 'model', 'art', 'strokes'].includes(p.shape)) bad.push(`${name}: shape "${p.shape}"`); } };
const own = (list, name, known) => { for (const o of list || []) { if (!houses[o.of]) { bad.push(`${name}: no building "${o.of}" in own_buildings.json`); continue; } if (o.in && !known.has(o.in)) bad.push(`${name}: "in": "${o.in}" is not there yet`); if (o.id) known.add(o.id); const has = houses[o.of].place.flatMap(m => [m.id, m.model]); for (const k of [...(o.leave || []), ...Object.keys(o.open || {})]) if (!has.includes(k)) bad.push(`${name}: ${o.of} has no part "${k}"`); } };
for (const [name, s] of Object.entries(sets)) {
  if (!/^\w+$/.test(name)) bad.push(`${name}: letters, digits and _ only`);
  for (const e of s.events || []) {
    if (e.endsWith('*')) { const p = e.slice(2, -1).replace(/_$/, ''); if (!places.includes(p) && ![...ids].some(i => i.startsWith(e.slice(0, -1)))) bad.push(`${name}: no event begins with ${e}`); }
    else if (!ids.has(e)) bad.push(`${name}: no event ${e}`);
    if (acted.has(e)) bad.push(`${name}: ${e} is acted in WRStops*.inl on its old stage, which this would move`);
  }
  if (!(s.events || []).length) bad.push(`${name}: for no event`);
  if (s.like && !scenes[s.like]) bad.push(`${name}: like "${s.like}"`);
  const base = scenes[s.like] || {}, has = k => s[k] || (s.plus && s.plus[k]) || (base[k] && !(s.without || []).includes(k)), known = new Set();
  for (const k of ['car', 'player', 'spots', 'shots']) if (!has(k)) bad.push(`${name}: no ${k}`);
  if ((s.shots || base.shots || []).length < 4) bad.push(`${name}: four shots are needed`);
  const first = s.set || ((s.without || []).includes('set') ? null : base.set);
  props(first && first.props, name, known); props(s.plus && s.plus.set && s.plus.set.props, name, known); own(s.own, name, known);
  for (const m of s.maybe || []) { props(m.set && m.set.props, name, known); own(m.own, name, known); }
  for (const m of s.moves || []) if (!known.has(m.id)) bad.push(`${name}: moves "${m.id}", which is not there`);
}
bad.forEach(b => console.log(b)); console.log(`${Object.keys(sets).length} places, ${bad.length} faults`); process.exit(bad.length ? 1 : 0);
