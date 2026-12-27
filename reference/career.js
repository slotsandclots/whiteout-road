// Plays many players from their first run until every opening, everything in the pools and all eight pages of 1911 are
// there, and reports how long each one takes. Usage: node reference/career.js [players] [old: take the old roads, the default; or past: never]
'use strict';
const path = require('path');
const { Game, loadData } = require('./engine.js'); const { Profile } = require('./profile.js');
const data = loadData(path.join(__dirname, '..', 'data')); const players = +process.argv[2] || 300;
const past = process.argv[3] === 'past'; const rnd = n => Math.floor(Math.random() * n); const at = {}; const how = {}; let runs = 0, home = 0;

// a careful player: boards people, treats wounds, shares out the food, sets one guard
function play(g) {
  while (g.screen.type !== 'ending') {
    const s = g.screen;
    if (s.type === 'scene') {
      const open = s.choices.filter(c => !c.locked && !(past && c.id === 'old_road'));
      const pref = (/^Day/.test(s.title) && open.find(c => c.id === 'old_road')) || open.find(c => /^treat_|^repair$/.test(c.id)) || open.find(c => ['board', 'take'].includes(c.id));
      g.act((pref || open[rnd(open.length)]).id);
    } else if (s.type === 'pick') g.act(s.options.map(x => x.id).slice(0, s.title.includes('watch') ? 1 : 2));
    else if (s.type === 'scavenge') g.act({ picked: s.pickups.map((p, i) => i).slice(0, s.carryLimit), late: false });
    else if (s.type === 'watch') g.act({ fire: 80, found: 'back', sat: s.watch.low[0] || '' });
    else {
      const all = l => Object.fromEntries(s.people.map(p => [p.id, l]));
      const can = l => { const c = g.rationCost(all(l)); return c.food <= s.stock.food && c.water <= s.stock.water; };
      g.act(all(['full', 'half', 'none'].find(can)));
    }
  }
  return g.summary();
}
const note = (id, run, x, p) => { (at[id] = at[id] || []).push(run); how[id] = (how[id] || 0) + (x && Object.entries(x.when).every(([k, n]) => p.totals[k] >= n) ? 1 : 0); };
for (let i = 0; i < players; i++) {
  const p = new Profile(data); const pages = data.names1911.pages.length;
  for (let run = 1; p.unlocked.length < p.rules().length || p.opened.length < p.R.pools.length || (!past && p.pages.length < pages); run++) {
    if (run > 100) throw new Error('something never unlocks');
    const had = p.pages.length; const s = play(new Game(data, 1 + rnd(1e6), p.pickRandom(Math.random()), p.recent(), p.kept())); runs++; if (p.reached(s) || ['the_names', 'you_stayed'].includes(s.result)) home++;
    for (const id of p.record(s)) note(id, run, p.R.openings.find(q => q.id === id), p);
    for (const id of p.news) note('+ ' + id, run, p.R.pools.find(q => q.id === id), p);
    if (had < 4 && p.pages.length >= 4) note('4 pages', run); if (had < pages && p.pages.length === pages) note('all pages', run);
  }
}
console.log(`${players} players, ${(100 * home / runs).toFixed(0)}% of their runs reach the coast. Runs finished when each thing opens (+: in the pools)`);
for (const [id, a] of Object.entries(at)) { a.sort((x, y) => x - y); console.log(`  ${id.padEnd(12)} typical ${a[a.length >> 1]}, earliest ${a[0]}, latest ${a[a.length - 1]}${id.includes('pages') ? '' : `, earned by playing ${(100 * how[id] / players).toFixed(0)}%`}`); }
