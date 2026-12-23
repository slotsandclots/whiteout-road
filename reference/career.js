// Plays many players from their first run until every opening is unlocked, and reports how long each one takes.
// Usage: node reference/career.js [players]
'use strict';
const path = require('path');
const { Game, loadData } = require('./engine.js'); const { Profile } = require('./profile.js');
const data = loadData(path.join(__dirname, '..', 'data')); const players = +process.argv[2] || 300;
const rnd = n => Math.floor(Math.random() * n); const at = {}; const how = {};

// a careful player: boards people, treats wounds, shares out the food, sets one guard
function play(g) {
  while (g.screen.type !== 'ending') {
    const s = g.screen;
    if (s.type === 'scene') {
      const open = s.choices.filter(c => !c.locked);
      const pref = open.find(c => /^treat_|^repair$/.test(c.id)) || open.find(c => ['board', 'take'].includes(c.id));
      g.act((pref || open[rnd(open.length)]).id);
    } else if (s.type === 'pick') g.act(s.options.map(x => x.id).slice(0, s.title.includes('watch') ? 1 : 2));
    else if (s.type === 'scavenge') g.act({ picked: s.pickups.map((p, i) => i).slice(0, s.carryLimit), late: false });
    else {
      const all = l => Object.fromEntries(s.people.map(p => [p.id, l]));
      const can = l => { const c = g.rationCost(all(l)); return c.food <= s.stock.food && c.water <= s.stock.water; };
      g.act(all(['full', 'half', 'none'].find(can)));
    }
  }
  return g.summary();
}
for (let i = 0; i < players; i++) {
  const p = new Profile(data);
  for (let run = 1; p.unlocked.length < p.rules().length; run++) {
    if (run > 100) throw new Error('an opening never unlocks: ' + p.rules().filter(x => !p.unlocked.includes(x.id)).map(x => x.id));
    for (const id of p.record(play(new Game(data, 1 + rnd(1e6), p.pickRandom(Math.random()))))) {
      (at[id] = at[id] || []).push(run);
      const x = p.R.openings.find(q => q.id === id); const earned = Object.entries(x.when).every(([k, n]) => p.totals[k] >= n);
      how[id] = (how[id] || 0) + (earned ? 1 : 0);
    }
  }
}
console.log(`${players} players, runs finished when each opening unlocks`);
for (const [id, a] of Object.entries(at)) { a.sort((x, y) => x - y); console.log(`  ${id.padEnd(11)} typical ${a[a.length >> 1]}, earliest ${a[0]}, latest ${a[a.length - 1]}, earned by playing ${(100 * how[id] / players).toFixed(0)}%`); }
