// Writes a transcript of seeded runs played with a fixed, deterministic policy.
// The UE5 commandlet (WRCheck -trace=...) writes the same transcript from the C++ port,
// so the two files can be compared byte for byte.
// Usage: node reference/trace.js [runs] [outfile] [opening]
'use strict';
const fs = require('fs'); const path = require('path');
const { Game, loadData } = require('./engine.js'); const { Profile } = require('./profile.js');
const data = loadData(path.join(__dirname, '..', 'data'));
const runs = +process.argv[2] || 300; const out = process.argv[3] || path.join(__dirname, 'trace_js.txt'); const openingId = process.argv[4] || 'wreck';

function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function describe(s) {
  let o = `#${s.type}|${s.title}|${s.stage}|${s.cine || ''}|${s.map ? 1 : 0}\n`;
  for (const p of s.paras || []) o += 'P:' + p + '\n';
  if (s.because) o += 'BC:' + s.because + '\n';
  for (const n of s.notes || []) o += 'N:' + n + '\n';
  for (const c of s.choices || []) o += `C:${c.id}|${c.label}|${c.locked ? 1 : 0}|${c.hint || ''}\n`;
  if (s.type === 'pick') { for (const x of s.options) o += `O:${x.id}|${x.label}\n`; o += `M:${s.min}|${s.max}|${s.confirm}|${s.none}\n`; }
  else if (s.type === 'ration') { for (const p of s.people) o += `R:${p.id}|${p.name}|${p.hunger}\n`; o += `K:${s.stock.food}|${s.stock.water}\n`; }
  else if (s.type === 'scavenge') { for (const p of s.pickups) o += `U:${p.kind}|${p.item || ''}|${p.label}|${p.reach}\n`; o += `T:${s.timeLimit}|${s.carryLimit}|${s.site}|${s.siteSeed}|${s.glow ? 1 : 0}|${s.scavengers.join(',')}\n`; }
  else if (s.type === 'watch') { const w = s.watch; o += `W:${w.mode}|${w.up || ''}|${w.stray ? 1 : 0}|${w.helper || ''}|${w.low.join(',')}|${w.sleepers.join(',')}|${w.wind}|${w.dog ? 1 : 0}|${w.seed}\n`; }
  else if (s.type === 'ending') {
    o += `E:${s.result}|${s.seed}\n`;
    for (const b of s.bad || []) o += 'B:' + b + '\n';
    o += 'LT:' + s.ledgerTitle + '\n'; o += 'LI:' + s.ledgerIntro + '\n';
    for (const l of s.ledger) o += `L:${l.name}|${l.line}\n`;
    for (const e of s.epilogues) o += `EP:${e.name}|${e.id}|${e.text}\n`;
    for (const m of s.road || []) o += `RD:${m.day}|${m.text}|${m.came}\n`;
    o += 'PL:' + (s.player || '') + '\n';
  }
  return o;
}
// every run also goes into one profile, so the unlock rules are compared too
const parts = []; const endings = {}; const profile = new Profile(data);
for (let i = 1; i <= runs; i++) {
  const seed = (i * 7919) >>> 0; const pr = mulberry32((seed ^ 0x9E3779B9) >>> 0);
  // every other run knows what came before it. Every eighth has everything locked, and a few pages of 1911, from none to all of them
  const kept = i % 8 ? profile.kept() : { locked: data.unlocks.pools.flatMap(x => x.items), pages: data.names1911.pages.slice(0, (i / 8) % (data.names1911.pages.length + 1)).map(x => x.id) };
  const g = new Game(data, seed, openingId, i % 2 ? null : profile.recent(), i % 2 ? null : kept); parts.push(`== seed ${seed}\n`); let guard = 0;
  for (;;) {
    const s = g.screen; parts.push(describe(s));
    if (s.type === 'ending') break;
    if (++guard > 500) throw new Error('stuck, seed ' + seed);
    let step;
    if (s.type === 'scene') {
      const open = s.choices.filter(c => !c.locked); const pick = open[Math.floor(pr() * open.length)];
      step = pick.id; g.act(pick.id);
    } else if (s.type === 'pick') {
      const ids = s.options.map(x => x.id); const n = Math.floor(pr() * (Math.min(s.max, ids.length) + 1));
      for (let k = 0; k < n; k++) { const j = k + Math.floor(pr() * (ids.length - k)); [ids[k], ids[j]] = [ids[j], ids[k]]; }
      const sel = ids.slice(0, n); step = sel.join(','); g.act(sel);
    } else if (s.type === 'scavenge') {
      const picked = [];
      for (let k = 0; k < s.pickups.length; k++) if (pr() < 0.7 && picked.length < s.carryLimit) picked.push(k);
      const late = pr() < 0.1;
      step = picked.join(',') + (late ? '|late' : '|in time'); g.act({ picked, late });
    } else if (s.type === 'watch') {
      const w = s.watch; const skip = pr() < 0.2, fire = Math.floor(pr() * 101), way = Math.floor(pr() * 4), sat = pr() < 0.5 && w.low.length ? w.low[Math.floor(pr() * w.low.length)] : '', froze = pr() < 0.1;
      const found = !w.up ? '' : w.stray ? (way ? 'back' : '') : ['back', 'late', 'lost', ''][way];
      step = skip ? 'sit' : `${fire}|${found}|${sat}|${froze ? 1 : 0}`; g.act(skip ? { skip } : { fire, found, sat, froze });
    } else {
      const lv = {}; const ids = s.people.map(p => p.id);
      for (const id of ids) lv[id] = s.levels[Math.floor(pr() * s.levels.length)].id;
      const c = g.rationCost(lv);
      if (c.food > s.stock.food || c.water > s.stock.water) for (const id of ids) lv[id] = 'none';
      step = ids.map(id => id + '=' + lv[id]).join(','); g.act(lv);
    }
    parts.push('> ' + step + '\n');
  }
  const sum = g.summary(); const won = profile.record(sum);
  parts.push(profile.describe(sum, won, mulberry32(seed)()));
  endings[g.screen.result] = (endings[g.screen.result] || 0) + 1;
}
fs.writeFileSync(out, parts.join(''), 'utf8');
console.log(`${runs} runs written to ${out}`); console.log('endings:', endings);
