// Measures how much the player's choices change a run: who lives, who leaves, which ending.
// Usage: node reference/impact.js [runs] [opening|all] [forks]
// 1. Styles: the same seeds played by a careful, a sensible, a skilled, a kind, a cold and a random player, and by one who has learned the game:
//    "learned" has played thousands of runs, remembers how often each answer in each scene ended well, and takes the best one. It shows safe answers.
//    "thoughtful" reads every hint, weighs the odd things people say and acts on them; "unaware" does the same but never notices them.
// 2. Losses: what each companion lost after the opening died of, and whether the player had any say in who it was.
// 3. Forks: at a choice, the same run is continued many times from every open option. The choice "matters" if one
//    companion's chance of reaching the coast, or the player's own, differs by at least 25 points between two
//    options. Splitting ONE option's continuations in two and comparing the halves gives the false-alarm rate.
'use strict';
const path = require('path'); const { Game, loadData } = require('./engine.js');
const data = loadData(path.join(__dirname, '..', 'data'));
const runs = +process.argv[2] || 1000; const which = process.argv[3] || 'wreck'; const forks = +process.argv[4] || 0;
const openings = which === 'all' ? Object.keys(data.openings) : [which];
function rng(a) { return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// Choice ids by manner. Anything not listed counts as neutral.
const KIND = ['share', 'sit', 'treat', 'help', 'ask', 'pay', 'med', 'medic', 'quiet', 'promise', 'listen', 'bury', 'hide', 'hold', 'wake', 'deal', 'cook', 'leave', 'wood', 'talk', 'trade', 'send',
  'take_in', 'squeeze', 'feed', 'keep', 'own', 'together', 'offer', 'stay', 'stay_with', 'stop', 'turn', 'search', 'own', 'count', 'out'];
const COLD = ['take', 'rob', 'gun', 'evict', 'pass', 'away', 'trailer', 'kitchen', 'confront', 'ration', 'honest', 'excuse', 'tell', 'woodshed', 'ram', 'rope', 'barn', 'ignore', 'fight', 'eat',
  'shut_out', 'expose', 'go', 'order', 'force', 'jump', 'jam', 'thank', 'leap', 'strike', 'sign', 'off', 'onward', 'slip'];
const BAD = ['walk', 'eat', 'rob', 'gun', 'evict', 'take', 'pass', 'fight', 'strike', 'off', 'coat', 'name_yes', 'pen_yes', 'gate_names']; // the last four end the run for you
// what somebody careful leaves alone while there is another way: giving themselves up, chasing, opening the window, thin ice
const RISKY = ['stay', 'stay_with', 'chase', 'crack', 'cross', 'push', 'ram', 'rope', 'jam', 'barn', 'let', 'go', 'search', 'warm'];
// "skilled" knows what each night asks for and what the last bridge costs (a sound car may jump, a trusted friend may hold it); first one that is open wins, anything else as "kind"
const SKILLED = ['slip', 'listen', 'keep', 'medic', 'med', 'trade', 'fire', 'shot', 'wake', 'watch', 'drive', 'horn', 'take_in', 'send', 'wait', 'thank', 'own'];
// "careful" is the policy "sensible" of simulate.js, kept as the balance yardstick
function decide(g, style, r) {
  const s = g.screen; const any = a => a[Math.floor(r() * a.length)]; const mix = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  if (s.type === 'scene') {
    const open = s.choices.filter(c => !c.locked); if (open.length === 1) return open[0].id;
    if (style === 'random') return any(open).id;
    const chore = open.find(c => /^treat_|^repair$/.test(c.id)) || open.find(c => c.id === 'board' || (c.id === 'take' && g.S.phase === 'opening')); if (chore) return chore.id;
    // the hours: everybody but the random player keeps enough of them for the road and the nights
    const C = g.D.config.clock; const spare = g.clockOn() ? g.S.hours - g.needHours() : 99; const has = id => open.some(c => c.id === id); const drop = id => { const i = open.findIndex(c => c.id === id); if (i >= 0) open.splice(i, 1); };
    if (has('push') && s.title === 'The last leg') return 'push';
    if (has('pull_over')) return spare >= C.look + C.inside - C.alarm * (g.S.day < 3 ? 1 : 0) ? 'pull_over' : 'drive_on';
    if (has('side_0') && spare < C.side + (C.look + C.inside) * (g.D.config.days - g.S.day)) return 'camp';
    if (has('alarm')) { if (spare < 0) return 'alarm'; drop('alarm'); if (open.length === 1) return open[0].id; }
    if (g.H.on && style !== 'learned') { const x = holding(g, style, open, r); if (x) return x; if (style === 'unaware') style = 'thoughtful'; if (style === 'thoughtful') { const id = reads(g, open, r); if (id) return id; } }
    else if (style !== 'learned') { // somebody in the car may not be who they were: count what each of them has let slip
      const seen = g.watched = g.watched || {}; const O = g.D.config.over; const slips = id => g.P(id).flags.signs || 0;
      if (/^Night \d+: camp$/.test(s.title) && seen.day !== g.S.day) { // what a quiet evening or a slip says about each of them
        seen.day = g.S.day; seen.odds = seen.odds || {}; seen.slips = seen.slips || {};
        for (const id of g.comps()) { const hit = slips(id) > (seen.slips[id] || 0); const [a, b] = g.P(id).flags.asked ? [O.asked.sign, O.asked.humanSign] : [O.sign, O.humanSign]; seen.odds[id] = (seen.odds[id] || 1) * (hit ? a / b : (1 - a) / (1 - b)); seen.slips[id] = slips(id); }
      }
      const odds = id => (style === 'unaware' ? 0 : ((seen.odds || {})[id] || 1)); const top = g.comps().reduce((a, b) => (a && odds(a) >= odds(b) ? a : b), null);
      const all = g.comps().reduce((t, id) => t + odds(id), 0); const p = top ? O.chance * odds(top) / (O.chance * all + (1 - O.chance) * g.comps().length) : 0; // how likely it is them
      if (style === 'unaware') style = 'thoughtful';
      const gate = open.find(c => c.id === 'gate_all');
      if (gate) return style === 'kind' || !top || p < (style === 'cold' ? 0.25 : 0.5) ? (open.find(c => c.id === 'gate_ask') || gate).id : 'gate_' + top;
      const no = open.find(c => c.id === 'name_no' || c.id === 'pen_no'); if (no) return no.id;
      if (s.title.endsWith(': aside')) return top ? 'aside_' + top : 'back';
      if (s.title === 'A word') return p >= 0.8 ? 'out' : open.some(c => c.id === 'remember') ? 'remember' : 'nothing';
      const aside = open.find(c => c.id === 'aside');
      if (aside) { if (style === 'thoughtful' && (p >= 0.8 || (p >= 0.3 && g.S.day < g.D.config.days && !g.P(top).flags.asked))) return 'aside'; open.splice(open.indexOf(aside), 1); }
      if (style === 'thoughtful') { // reads every hint and weighs it; at the bridge a trusted friend, if nothing seems wrong with them
        const bridge = g.S.node === g.D.map.goal; const hold = g.resolve('highBond', {})[0];
        const list = bridge ? ['together', ...(hold && !(hold === top && p >= 0.3) ? ['offer'] : []), 'thank', 'order', 'own', 'jam', ...(g.S.carCond >= 2 ? ['jump'] : []), 'offer'] : SKILLED;
        const best = list.map(id => open.find(c => c.id === id)).find(Boolean); if (best) return best.id;
        const calm = open.filter(c => !BAD.includes(c.id) && !RISKY.includes(c.id)); if (calm.length) return any(calm).id;
      }
    }
    if (style === 'learned') { if (s.title.endsWith(': aside') || ['The sled', 'A warm hand', 'The harbor chart'].includes(s.title)) open.pop(); // no way back: it would go round for ever
      drop('rider'); if (open.length === 1) return open[0].id; // changing the rider is free: it would go round for ever
      const table = learned[g.D.opening.id]; const key = c => s.title + '/' + c.id + '/' + Math.min(2, g.S.carCond); const score = c => { const t = table[key(c)]; return t ? t[0] / t[1] : 1; };
      const x = learning && r() < 0.2 ? any(open) : open.reduce((a, b) => (score(b) > score(a) ? b : a)); if (learning) learning.push(key(x)); return x.id;
    }
    if (style === 'sensible') { // reads the scene: nothing cruel, nothing reckless while there is another way
      const calm = open.filter(c => !BAD.includes(c.id) && !RISKY.includes(c.id)); if (calm.length) return any(calm).id;
    }
    if (style === 'skilled') {
      const best = g.S.node === g.D.map.goal ? null : SKILLED.map(id => open.find(c => c.id === id)).find(Boolean); if (best) return best.id;
      const last = ['thank', 'own', ...(g.S.carCond >= 2 && r() < 0.5 ? ['jump'] : ['offer', 'jump'])].map(id => open.find(c => c.id === id)).find(Boolean); if (last) return last.id;
    }
    let pool = open.filter(c => !BAD.includes(c.id));
    if (style === 'kind' || style === 'skilled') pool = open.filter(c => KIND.includes(c.id)); else if (style === 'cold') pool = open.filter(c => COLD.includes(c.id) && c.id !== 'walk');
    if (!pool.length) pool = open.filter(c => c.id !== 'walk' && !(style === 'kind' && COLD.includes(c.id)) && !(style === 'cold' && KIND.includes(c.id)));
    return any(pool.length ? pool : open).id;
  }
  if (s.type === 'pick') { const o = mix(s.options); const n = style === 'random' ? Math.floor(r() * (Math.min(s.max, o.length) + 1)) : Math.min(o.length, s.title.includes('watch') ? 1 : 2); return o.slice(0, n).map(x => x.id); }
  if (s.type === 'scavenge') { const idx = mix(s.pickups.map((p, i) => i)); return { picked: idx.slice(0, Math.min(s.carryLimit, Math.round(idx.length * (0.5 + r() * 0.4)))), late: r() < 0.1 }; }
  if (s.type === 'watch') { // how well the watch goes: tools/watch/sim measures it for the played part. WATCH=sit: nobody plays it
    if (process.env.WATCH === 'sit') return { skip: true };
    const w = s.watch; const [good, late, stray, fire] = style === 'random' ? [0.35, 0.2, 0.35, 0.4] : [0.65, 0.17, 0.7, 0.8];
    const x = r(); const found = !w.up ? '' : w.stray ? (x < stray ? 'back' : '') : x < good ? 'back' : x < good + late ? 'late' : 'lost';
    return { fire: r() < fire ? 80 : r() < 0.6 ? 50 : 20, found, sat: style === 'cold' || style === 'random' ? '' : w.low[0] || '', froze: found === 'lost' && r() < 0.3 };
  }
  const ids = s.people.map(p => p.id); const lv = {}; const over = () => { const c = g.rationCost(lv); return c.food > g.S.res.food || c.water > g.S.res.water; };
  if (style === 'random') { ids.forEach(id => lv[id] = any(['full', 'half', 'none'])); if (over()) ids.forEach(id => lv[id] = 'none'); return lv; }
  ids.forEach(id => lv[id] = 'full');
  // kind: the player goes short first, but not to the point of dying; cold and careful: everyone in turn, the player last
  const order = style === 'kind' && g.P('player').hunger < 3 ? ids : ids.slice().reverse();
  for (let k = 0; over() && k < 100; k++) lv[order[k % order.length]] = k < order.length ? 'half' : 'none';
  return lv;
}
// what somebody who thinks about it picks once nobody has slipped: a trusted friend at the bridge, nothing cruel, nothing reckless
function reads(g, open, r) {
  const bridge = g.S.node === g.D.map.goal; const list = bridge ? ['together', 'offer', 'thank', 'order', 'own', 'jam', ...(g.S.carCond >= 2 ? ['jump'] : [])] : SKILLED;
  const best = list.map(id => open.find(c => c.id === id)).find(Boolean); if (best) return best.id;
  const calm = open.filter(c => !BAD.includes(c.id) && !RISKY.includes(c.id)); return calm.length ? calm[Math.floor(r() * calm.length)].id : null;
}
// hold: how each manner looks after people. "thoughtful" acts on what it hears (two of the signs are always about somebody at 2 or less);
// "unaware" never does; "cold" leaves people nothing; everybody else asks a companion about home now and then, and guesses at night
function holding(g, style, open, r) {
  const s = g.screen; const S = g.S; const has = id => open.some(c => c.id === id); const any = a => a[Math.floor(r() * a.length)]; const T = style === 'thoughtful'; const low = g.comps().filter(id => g.P(id).hold <= 2).sort((a, b) => g.P(a).hold - g.P(b).hold);
  const cold = style === 'cold';
  if (s.title === 'What you leave them') { if (has('who_' + g.left[0])) return any(open).id; if (!cold && has('food') && S.res.food >= 5) return 'food'; if (!cold && has('blankets') && style !== 'careful') return 'blankets'; if (!cold && has('monitor')) return 'monitor'; return 'done'; }
  if (s.title === 'What you tell them') return cold ? 'silent' : style === 'kind' ? 'lie' : 'truth';
  if (s.title === 'One too many') return any(open).id;
  if (S.walk) { const known = open.find(c => c.hint && c.id.startsWith('say_')); if (cold) return 'let'; if (known) return known.id; if (has('bell')) return 'bell'; const right = 'say_' + S.walk.id; if (T && has(right) && r() < 0.6) return right; return any(open.filter(c => c.id !== 'let')).id; }
  if (has('gate_all') && T && low.length && g.P(low[0]).hold <= 0 && has('talk_' + low[0])) return 'talk_' + low[0]; // one last try
  if (has('gate_call') && style === 'kind' && r() < 0.5) return 'gate_call'; // lets the ferry go
  if (has('gate_all')) return T && low.length && g.P(low[0]).hold <= 0 ? 'gate_' + low[0] : has('gate_ask') ? 'gate_ask' : 'gate_all';
  const no = open.find(c => c.id === 'name_no' || c.id === 'pen_no'); if (no) return no.id;
  if (s.title.endsWith(': aside')) { const ids = g.comps().filter(id => has('aside_' + id)); const w = low.find(id => ids.includes(id) && (!g.P(id).flags.knows || S.items.coat && !S.wear || S.items.book)) || ids.find(id => !g.P(id).flags.knows); return w ? 'aside_' + w : has('back') ? 'back' : any(open).id; }
  if (s.title === 'A word') return has('home') ? 'home' : has('coat') ? 'coat' : has('book') ? 'book' : 'nothing';
  if (s.title === 'A warm hand') return any(open.filter(c => c.id !== 'back')).id;
  if (s.title === 'The sled') return any(open.filter(c => c.id !== 'back')).id;
  if (has('aside')) { if (style !== 'unaware' && !cold && S.asideDay !== S.day && (T || r() < 0.4) && g.comps().some(id => !g.P(id).flags.knows)) return 'aside'; open.splice(open.findIndex(c => c.id === 'aside'), 1); }
  if (has('candle')) { if (T && low.length && g.P(low[0]).hold <= 1) return 'candle'; open.splice(open.findIndex(c => c.id === 'candle'), 1); }
  if (has('check')) open.splice(open.findIndex(c => c.id === 'check'), 1);
  if (has('tape')) { if (T && g.stormy()) return 'tape'; open.splice(open.findIndex(c => c.id === 'tape'), 1); }
  for (const id of ['rider', 'monitor_off']) if (has(id)) open.splice(open.findIndex(c => c.id === id), 1);
  const back = open.find(c => c.id.startsWith('fetch_')); if (back) { if (!cold && style !== 'unaware' && S.res.fuel >= 8 && S.hours - g.needHours() >= 8) return back.id; for (let i = open.length - 1; i >= 0; i--) if (open[i].id.startsWith('fetch_')) open.splice(i, 1); }
  if (open.length === 1) return open[0].id;
  return null;
}
const learned = {}; let learning = null;
function learn(op, n) {
  const t = learned[op] = {};
  for (let i = 1; i <= n; i++) { learning = []; const seed = (i * 15485863) >>> 0; const g = play(op, seed, 'learned', rng(seed ^ 0x1EA2)); const won = home(g) ? 1 : 0; for (const k of learning) { const x = t[k] = t[k] || [0, 0]; x[0] += won; x[1]++; } }
  learning = null;
}
const isPick = s => s.type === 'scene' && s.choices.filter(c => !c.locked).length > 1;
function play(opening, seed, style, r, script, spy) {
  const g = new Game(data, seed, opening); const log = []; let i = 0;
  while (g.screen.type !== 'ending') {
    if (i > 600) throw new Error('stuck, seed ' + seed);
    if (script && i === script.length) { g.rand = script.rand; script = null; }
    const x = script ? script[i] : decide(g, style, r);
    if (spy) spy(g, i, x); log.push(x); g.act(x); i++;
  }
  g.log = log; return g;
}
const crewOf = g => g.D.companions.map(c => c.id);
const PLACES = data.places.places.flatMap(p => p.ends.map(e => e.id)).filter(id => !['what_you_ate', 'train_pin', 'forest_chair'].includes(id)); // inland: you are alive at the end of it
const home = g => ['arrived', 'what_you_ate', 'save_a_seat', 'everybody_answers', ...PLACES].includes(g.screen.result); // you got there with nothing extra in the car, and nobody real was put out for good
const carHome = g => home(g) || ['you_stayed', 'train_pin', 'forest_chair'].includes(g.screen.result); // the people in the car got there
function cause(line) { if (/^Put out|^Left on the dock/.test(line)) return 'you sent them away'; if (/Starved/.test(line)) return 'hunger'; if (/^Died of/.test(line)) return 'untreated wound or fever'; if (/walked to the sea/.test(line)) return 'the call'; if (/Walked off/.test(line)) return 'deserted'; return 'an event'; }

if (!forks) for (const op of openings) {
  console.log(`\n== ${op}, ${runs} runs of each style`);
  if (!process.env.QUICK) learn(op, 6000);
  for (const style of ['careful', 'sensible', 'thoughtful', 'unaware', 'skilled', 'learned', 'kind', 'cold', 'random'].filter(x => !process.env.QUICK || x !== 'learned')) {
    const res = {}; const how = {}; let took = 0, back = 0, lossless = 0, all = 0, arrived = 0; const endings = {};
    for (let i = 1; i <= runs; i++) {
      let aboard = null; const seed = (i * 7919) >>> 0;
      const g = play(op, seed, style, rng(seed ^ 0x51ED), null, q => { if (!aboard && q.S.day === 1) aboard = new Set(q.S.party); });
      res[g.screen.result] = (res[g.screen.result] || 0) + 1; aboard = aboard || new Set(); took += aboard.size;
      if (g.S.oneOver) aboard.delete(g.S.oneOver); // nobody could have brought that one home
      const h = carHome(g); arrived += h; if (h) back += g.comps().length;
      if (h && [...aboard].every(id => g.P(id).alive)) { lossless++; if (home(g)) all++; }
      for (const id of aboard) if (!g.P(id).alive) { const l = g.S.ledger.find(x => x.name === g.P(id).name); const c = l ? cause(l.line) : 'other'; how[c] = (how[c] || 0) + 1; }
      if (h) { const k = g.screen.epilogues.map(e => e.id).join(',') + '|' + (g.screen.player || '').slice(0, 24); endings[k] = 1; }
    }
    const pc = n => (100 * n / runs).toFixed(0) + '%';
    console.log(`${style.padEnd(10)} car reached the coast ${pc(arrived)}, with everyone who got in ${pc(lossless)}, you as well ${pc(all)}; of ${(took / runs).toFixed(2)} taken, ${(back / runs).toFixed(2)} got there. endings: ${Object.entries(res).sort((a, b) => b[1] - a[1]).map(([k, n]) => k + ' ' + pc(n)).join(', ')}`);
    console.log(`         companions lost on the way, per 100 runs: ${Object.entries(how).sort((a, b) => b[1] - a[1]).map(([k, n]) => k + ' ' + (100 * n / runs).toFixed(0)).join(', ') || 'none'}`);
  }
}
if (forks) for (const op of openings) {
  const tot = {}; const per = {}; let base = 0, moved = 0, falseAlarm = 0, n = 0, direct = 0; const late = [0, 0]; const nMove = [];
  for (let i = 1; i <= runs; i++) {
    const seed = (i * 104729) >>> 0; const marks = []; let before = 0;
    const g0 = play(op, seed, 'careful', rng(seed ^ 0x77), null, (g, k) => { if (g.S.day >= 1 && isPick(g.screen) && !/camp$|morning$|the road$/.test(g.screen.title)) marks.push([k, g.screen.title, g.S.day, g.screen.choices.filter(c => !c.locked).map(c => c.id), g.S.party.slice()]); });
    base++; let here = 0;
    for (const [k, title, day, opts, party] of marks) {
      const prob = {}; // option -> person -> [half A, half B]
      const now = new Set();
      for (const o of opts) {
        const p = prob[o] = {}; for (const id of [...party, 'player']) p[id] = [0, 0];
        for (let f = 0; f < forks; f++) {
          const script = [...g0.log.slice(0, k), o]; const s2 = (seed + 977 * f + 31 * k) >>> 0; script.rand = rng(s2 ^ 0xABCD);
          let alive1 = null;
          const g = play(op, seed, 'careful', rng(s2), script, (q, j) => { if (j === k + 1 && !alive1) alive1 = new Set(q.S.party); });
          const h = carHome(g); if (home(g)) p.player[f % 2]++; for (const id of party) if (h && g.S.party.includes(id)) p[id][f % 2]++;
          if (alive1 && party.some(id => !alive1.has(id))) now.add(o);
        }
      }
      let big = 0; const all = [...party, 'player'];
      for (const id of all) { const v = opts.map(o => (prob[o][id][0] + prob[o][id][1]) / forks); big = Math.max(big, Math.max(...v) - Math.min(...v)); }
      // the same comparison between halves of one option, scaled to the same sample size
      let nul = 0; for (const id of all) { const a = prob[opts[0]][id]; nul = Math.max(nul, Math.abs(a[0] - a[1]) / (forks / 2)); }
      n++; const t = per[title] = per[title] || [0, 0, 0]; t[0]++; t[1] += big; if (big >= 0.25) { moved++; here++; t[2]++; late[now.size ? 1 : 0]++; } if (nul / Math.SQRT2 >= 0.25) falseAlarm++;
    }
    nMove.push(here);
  }
  console.log(`\n== ${op}: ${base} runs, ${n} choices, ${forks} continuations per option`);
  console.log(`choices that move somebody's chance by 25 points or more: ${(100 * moved / n).toFixed(0)}% (false alarms ${(100 * falseAlarm / n).toFixed(0)}%), ${(moved / base).toFixed(1)} of ${(n / base).toFixed(1)} per run`);
  console.log(`of those, somebody can die or leave on the spot in ${late[1]}, the effect only comes later in ${late[0]}`);
  console.log(`runs with none ${nMove.filter(x => !x).length}, one ${nMove.filter(x => x === 1).length}, two ${nMove.filter(x => x === 2).length}, three or more ${nMove.filter(x => x > 2).length}`);
  console.log(Object.entries(per).filter(([, t]) => t[0] >= 4).sort((a, b) => b[1][1] / b[1][0] - a[1][1] / a[1][0]).slice(0, 14).map(([k, t]) => `  ${k}: average swing ${(100 * t[1] / t[0]).toFixed(0)} points (${t[0]} seen)`).join('\n'));
}
