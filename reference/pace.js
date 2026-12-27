// How long it takes from a choice to what came of it, and on to the next choice. Lists the slowest scenes.
// Usage: node reference/pace.js [runs] [how many to list] [silent]
// Adds up the acted scenes (tools/check/scene_lengths.json: seconds, whether it says its own page, when it starts to go dark, and
// the camera cuts) and the words, which are spoken over the scene (talk.js); with the word 'silent' they come after it, as with the debug switch off. Voices are taken at 2.6 words a second and the game's own pause; nobody is taken to skip or to hesitate.
// The walk to search a place is the player's own time and is not counted.
'use strict';
const fs = require('fs'); const path = require('path'); const { Game, loadData } = require('./engine.js');
const data = loadData(path.join(__dirname, '..', 'data')); const runs = +process.argv[2] || 600; const top = +process.argv[3] || 15;
const LEN = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'tools', 'check', 'scene_lengths.json'), 'utf8'));
const { place } = require('./talk.js'); const silent = process.argv[4] === 'silent';
const words = paras => (paras || []).flatMap(p => p.split('\n')).reduce((t, p) => t + (p.startsWith('@') ? p.replace(/^@\S+ /, '').split(/\s+/).length / 2.6 + 0.35 : 1.6 + p.replace(/^# /, '').length * 0.062), 0);
// which outcome is on screen: its text is the one the engine puts into words last
const outcomeOf = new Map(); for (const e of data.events) for (const c of e.choices) c.outcomes.forEach((o, i) => outcomeOf.set(o.text, `${e.id}/${c.id}/${i}`));
let last = null; const say = Game.prototype.say; Game.prototype.say = function (t, x) { if (outcomeOf.has(t)) last = outcomeOf.get(t); return say.call(this, t, x); };
const scene = (key, all, lead = 0) => {
  const l = LEN[key]; const way = all.slice(0, lead); const paras = all.slice(lead);
  return words(way) + (!l ? words(paras) : l[1] ? l[0] : silent ? l[0] + words(paras) : place(key.replace(/\/\d+$/, ''), { len: l[0], close: l[2], cuts: l[3] }, paras).len);
};
const begin = {}, result = {}, gap = []; const add = (t, k, v) => { const x = t[k] = t[k] || [0, 0]; x[0] += v; x[1]++; };
const openings = Object.keys(data.openings); let early = 0;
for (let i = 1; i <= runs; i++) {
  const g = new Game(data, i * 7919, openings[i % openings.length]); let wait = null; let guard = 0; let events = 0;
  while (g.screen.type !== 'ending' && guard++ < 500) {
    const s = g.screen; const open = (s.choices || []).filter(c => !c.locked); let t;
    if (last) { t = scene(last, s.paras); add(result, last.replace(/\/\d+$/, ''), t); last = null; }
    else if (g.S.seen.length > events) { const id = g.S.seen[g.S.seen.length - 1]; t = scene(id, s.paras, s.lead); add(begin, id, t); }
    else t = words(s.paras);
    events = g.S.seen.length; if (wait !== null) wait += t;
    const asks = s.type !== 'scene' || open.length > 1;
    if (asks) { if (wait !== null && g.S.day) gap.push(wait); wait = s.type === 'scavenge' || s.type === 'watch' ? null : 0; }
    const any = a => a[Math.floor(Math.random() * a.length)];
    if (s.type === 'scene') g.act(any(open).id); else if (s.type === 'pick') g.act(s.options.slice(0, 2).map(o => o.id));
    else if (s.type === 'scavenge') g.act({ picked: s.pickups.map((p, k) => k).slice(0, s.carryLimit), late: false });
    else if (s.type === 'watch') g.act({ fire: 80, found: 'back', sat: s.watch.low[0] || '' });
    else { const lv = {}; for (const l of ['full', 'half', 'none']) { s.people.forEach(p => lv[p.id] = l); const c = g.rationCost(lv); if (c.food <= g.S.res.food && c.water <= g.S.res.water) break; } g.act(lv); }
  }
  last = null;
}
gap.sort((a, b) => a - b); const at = q => gap[Math.floor(gap.length * q)].toFixed(0);
console.log(`from one choice to the next, ${runs} runs: half within ${at(0.5)} s, three quarters within ${at(0.75)} s, nine tenths within ${at(0.9)} s, longest ${at(0.999)} s; over 30 s: ${(100 * gap.filter(x => x > 30).length / gap.length).toFixed(0)}%`);
const list = (t, title) => { console.log('\n' + title); Object.entries(t).map(([k, [a, n]]) => [k, a / n]).sort((a, b) => b[1] - a[1]).slice(0, top).forEach(([k, v]) => console.log(`  ${v.toFixed(0).padStart(3)} s  ${k}${LEN[k] || LEN[k + '/0'] ? '' : '  (words only, no acted scene)'}`)); };
list(begin, 'slowest beginnings, until you can choose'); list(result, 'slowest results, after you have chosen');
