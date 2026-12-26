// Plays many random games through the reference engine and reports endings and text problems.
// Usage: node reference/simulate.js [runs] [policy: random|sensible] [opening]
'use strict';
const path = require('path');
const { Game, loadData } = require('./engine.js');
const data = loadData(path.join(__dirname, '..', 'data'));
const runs = +process.argv[2] || 2000; const policy = process.argv[3] || 'random'; const openingId = process.argv[4] || 'wreck';
const results = {}; let alive = 0, ledg = 0; const problems = new Set(); const seenEvents = {}; const epi = {}; let steps = 0; const scav = { sites: 0, found: 0, carried: 0 };
const check = (t, where) => { if (typeof t !== 'string' || /\{[a-zA-Z]+\}|undefined|NaN|\bnull\b/.test(t) || /(?<!of )\byou (is|was|comes|goes)\b/i.test(t)) problems.add(where + ': ' + t); };
for (let i = 1; i <= runs; i++) {
  const g = new Game(data, i * 7919, openingId); let r = g.rand; let guard = 0;
  const rnd = n => Math.floor(Math.random() * n);
  while (g.screen.type !== 'ending') {
    if (++guard > 500) throw new Error('stuck, seed ' + g.seed);
    const s = g.screen; steps++;
    (s.paras || []).forEach(p => check(p, s.title)); if (s.because) check(s.because, 'because'); (s.notes || []).forEach(p => check(p, s.title + ' note'));
    (s.choices || []).forEach(c => { check(c.label, s.title + ' choice'); if (c.hint) check(c.hint, 'hint'); });
    if (s.type === 'scene') {
      const open = s.choices.filter(c => !c.locked);
      if (!open.length) throw new Error('no open choice: ' + s.title + ' seed ' + g.seed);
      let pick = open[rnd(open.length)];
      if (policy === 'sensible') {
        const pref = open.find(c => /^treat_|^repair$/.test(c.id)) || open.find(c => c.id === 'board' || c.id === 'take');
        if (pref) pick = pref;
        const bad = ['walk', 'eat', 'rob', 'gun', 'evict', 'take', 'pass', 'fight'];
        const good = open.filter(c => !bad.includes(c.id) || c.id === 'take' && g.S.phase === 'opening');
        if (!pref && good.length) pick = good[rnd(good.length)];
      }
      g.act(pick.id);
    } else if (s.type === 'pick') {
      const o = s.options.slice().sort(() => Math.random() - 0.5);
      const n = policy === 'sensible' ? Math.min(o.length, s.title.includes('watch') ? 1 : 2) : rnd(Math.min(s.max, o.length) + 1);
      g.act(o.slice(0, n).map(x => x.id));
    } else if (s.type === 'scavenge') {
      // a simple walk: bring back a random 50 to 90 percent of what is there, up to the carry limit; late one time in ten
      s.pickups.forEach(p => check(p.label, 'pickup'));
      const idx = s.pickups.map((p, i) => i).sort(() => Math.random() - 0.5);
      const n = Math.min(s.carryLimit, Math.round(idx.length * (0.5 + Math.random() * 0.4)));
      scav.sites++; scav.found += idx.length; scav.carried += n;
      g.act({ picked: idx.slice(0, n), late: Math.random() < 0.1 });
    } else if (s.type === 'watch') {
      g.act(rnd(5) ? { fire: rnd(101), found: ['back', 'late', 'lost', ''][rnd(4)], sat: s.watch.low[0] || '', froze: !rnd(8) } : { skip: true });
    } else if (s.type === 'ration') {
      const lv = {}; const ids = s.people.map(p => p.id);
      if (policy === 'sensible') {
        ids.forEach(id => lv[id] = 'full');
        const order = ['full', 'half', 'none']; let k = 0;
        while ((() => { const c = g.rationCost(lv); return c.food > g.S.res.food || c.water > g.S.res.water; })() && k < 100) { const tgt = k < ids.length ? 'half' : 'none'; const id = ids[ids.length - 1 - (k++ % ids.length)]; lv[id] = tgt; }
      } else { ids.forEach(id => lv[id] = ['full', 'half', 'none'][rnd(3)]); }
      const c = g.rationCost(lv);
      if (c.food > g.S.res.food || c.water > g.S.res.water) ids.forEach(id => lv[id] = 'none');
      g.act(lv);
    }
  }
  const e = g.screen; results[e.result] = (results[e.result] || 0) + 1; if (e.result === 'arrived') { alive += g.comps().length; ledg += e.ledger.length; }
  e.paras.forEach(p => check(p, 'ending')); e.ledger.forEach(l => check(l.line, 'ledger ' + l.name)); (e.road || []).forEach(m => { check(m.text, 'mark'); check(m.came, 'came'); }); (e.bad || []).forEach(p => check(p, 'bad'));
  e.epilogues.forEach(x => { check(x.text, 'epilogue'); epi[x.id] = (epi[x.id] || 0) + 1; });
  g.S.seen.forEach(id => seenEvents[id] = (seenEvents[id] || 0) + 1);
}
console.log(`${runs} runs, opening ${openingId}, policy ${policy}, ${steps} screens`);
console.log('arrived', (100 * (results.arrived || 0) / runs).toFixed(1) + '%, or you held the bridge and the car got there', (100 * (results.you_stayed || 0) / runs).toFixed(1) + '%');
console.log('endings:', results, 'avg companions on arrival:', (alive / (results.arrived || 1)).toFixed(2), 'avg ledger:', (ledg / (results.arrived || 1)).toFixed(2));
console.log('events never seen:', data.events.filter(e => !seenEvents[e.id]).map(e => e.id));
console.log('special:', seenEvents.x_empty_tank, seenEvents.x_last_resort, '(empty tank in', (100 * (seenEvents.x_empty_tank || 0) / runs).toFixed(0) + '% of runs)');
console.log('scavenging: sites per run', (scav.sites / runs).toFixed(2), 'pickups per site', (scav.found / (scav.sites || 1)).toFixed(1), 'carried per site', (scav.carried / (scav.sites || 1)).toFixed(1));
console.log('epilogues never seen:', new Game(data, 1, openingId).D.crew.flatMap(c => c.epilogues.map(e => e.id)).filter(id => !epi[id]));
console.log('text problems:', problems.size); [...problems].slice(0, 25).forEach(p => console.log('  ', p));
