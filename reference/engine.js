// Whiteout Road: reference rules engine (headless).
// This file is the tested specification of the demo's rules. The UE5 C++ game logic
// (UWRGame) is a port of it: same data files, same phases, same formulas.
// It has no UI. It exposes one screen at a time (game.screen) and one input (game.act).
// Screen types: scene (act with a choice id), pick (array of ids), ration ({id: level}),
// scavenge ({picked: [pickup indexes], late: bool}), watch ({skip: true} or {fire: 0-100, sat: id, found: '', froze: bool}) and ending.
'use strict';

function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const OPENINGS = ['wreck', 'avalanche', 'checkpoint', 'hospital', 'iceroad', 'funeral'];
// An opening without a "crew" uses companions.json as it is. Otherwise each crew entry is laid over the
// companion of the same id (one level deep), or is a whole new companion.
function crewOf(data, opening) {
  if (!opening.crew) return data.companions;
  return opening.crew.map(c => ({ ...(data.companions.find(x => x.id === c.id) || {}), ...c }));
}

// The map of this run: every stop is one of the places that can stand there, and the roads between them are one of the
// shapes. Draws from its own numbers, never from the run's. Ids, days, fuel and positions stay those of the stop.
function mapOf(map, r, open) {
  const draw = list => list[Math.floor(r() * list.length)];
  if (map.gen) return madeMap({ ...map, places: map.places.filter(p => open('place', p.id)) }, r, draw);
  const edges = map.shapes ? draw([map.edges, ...map.shapes]) : map.edges;
  return { ...map, edges, nodes: map.nodes.map(n => (n.places ? { ...n, ...draw([{}, ...n.places]) } : n)) };
}

// A map made for this run: so many stops a day, each a place that can stand there, no place twice. Between two days the roads
// never cross each other: both rows are walked from the top, and every step adds a road. A stop with one way on may get a second.
function madeMap(map, r, draw) {
  const G = map.gen; const days = G.stops.length; const used = []; const edges = [];
  const start = map.nodes.find(n => n.id === map.start), goal = map.nodes.find(n => n.id === map.goal); const rows = [[start]];
  for (let d = 1; d <= days; d++) {
    const n = draw(G.stops[d - 1]); const row = [];
    while (row.length < n) {
      const free = map.places.filter(p => p.on.includes(d) && !used.includes(p.id)); const fresh = free.filter(p => !row.some(q => q.type === p.type));
      const p = draw(fresh.length ? fresh : free.filter(q => row.filter(x => x.type === q.type).length < 2)); used.push(p.id); // two of a kind at the most: the signs say north and south
      row.push({ ...p, day: d, x: Math.round(6 + 89 * d / (days + 1)), y: Math.round(100 * (row.length + 0.5) / n + (r() - 0.5) * G.jitter), fuel: G.fuel[p.type] });
    }
    rows.push(row);
  }
  rows.push([{ ...goal, day: days + 1 }]);
  for (let d = 0; d + 1 < rows.length; d++) {
    const a = rows[d], b = rows[d + 1]; let i = 0, j = 0; edges.push([a[0].id, b[0].id]);
    while (i < a.length - 1 || j < b.length - 1) {
      if (i === a.length - 1) j++; else if (j === b.length - 1) i++;
      else { const t = r(); if (t < 0.7) { if (t < 0.35) i++; else j++; } else { i++; j++; } }
      edges.push([a[i].id, b[j].id]);
    }
    if (b.length > 1) for (const [k, n] of a.entries()) {
      const out = edges.filter(e => e[0] === n.id); if (out.length > 1 || r() >= G.second) continue;
      const at = b.findIndex(x => x.id === out[0][1]); edges.push([n.id, b[at + 1 < b.length ? at + 1 : at - 1].id]);
    }
  }
  return { ...map, edges, nodes: rows.flat() };
}

// ---------- events the game builds (parts.json) ----------
// A stranger is who they are, what they want, what they are hiding, and how you see them again; a find at a stop is something good
// and what is wrong with it. Every part is written to follow every other, except the pairs in its "not".
const fill = (x, st) => typeof x === 'string' ? x.split('@st ').join(`@${st.speaker} `).split('{st}').join(st.name) : Array.isArray(x) ? x.map(y => fill(y, st))
  : x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([k, y]) => [k, fill(y, st)])) : x;
const fits = (...parts) => parts.every(p => !(p.not || []).some(id => parts.some(q => q.id === id)));
const backsOf = (P, secret, want, after) => P.back.filter(b => b.after === after && !(want.notBack || []).includes(b.id) && (!(secret.backs || {})[after] || secret.backs[after].includes(b.id)));
function stranger(P, who, want, secret, where, backs) {
  const id = `b_${who.id}_${want.id}_${secret.id}`; const out = [];
  const mark = (then, text) => (then ? [{ op: 'mark', id: `${id}_${then}`, text: `You ${text}.` }] : []);
  const paid = secret.after === null ? null : 'helped';
  const act = [{ id: 'give', label: want.label, hint: secret.hint || P.hint, ...(want.requires ? { requires: want.requires } : {}), outcomes: [{ text: [...want.yes, ...secret.paid], fx: [...want.fx, ...secret.paidFx, ...mark(paid, want.did)], w: 1, cine: 'scene' }] }];
  const x = secret.solve; if (x) act.push({ id: x.id, label: x.label, ...(x.hint ? { hint: x.hint } : {}), ...(x.requires ? { requires: x.requires } : {}), outcomes: x.outcomes.map(o => ({ text: o.text, fx: [...o.fx, ...mark(o.then, x.did)], w: o.w, cine: 'scene' })) });
  const no = { id: 'no', label: 'Say no', outcomes: [{ text: [...want.no, ...secret.refused], fx: [...secret.refusedFx, ...mark('refused', want.didnt)], w: 1, cine: 'scene' }] };
  const ask = { id: 'cold', label: 'Ask if they\'re cold', outcomes: [{ text: ['@you Are you cold?', ...(secret.cold || who.cold)], fx: [{ op: 'next', event: id + '_cold' }], w: 1, cine: 'vignette' }] };
  out.push({ id, deck: where.deck, title: 'Somebody on the road', stage: where.stage, if: want.port ? { dest: ['port'] } : {}, weight: P.weight[where.deck], actor: null, see: where.see, text: [...where.text, ...who.hello, '@you What do you need?', ...want.ask, ...secret.clue], choices: [...act, ask, no] });
  out.push({ id: id + '_cold', deck: 'special', title: 'Somebody on the road', stage: where.stage, if: {}, weight: 1, actor: null, see: where.see, text: ['@you All right. Give me a second.', '@st Take your time.'], choices: [...act, no] });
  for (const b of backs) out.push({ id: `${id}_${b.id}`, deck: b.deck, title: b.title, stage: b.stage, if: { ...(b.if || {}), markBefore: [`${id}_${b.after}`] }, weight: P.weight.back, actor: null, see: b.see, answers: [{ mark: `${id}_${b.after}`, met: who.name }], text: b.text, choices: b.choices });
  return out.map(e => fill(e, who));
}
function twistOf(P, good, bad) {
  const c = bad.careful;
  return { id: `t_${good.id}_${bad.id}`, deck: 'twist', title: 'Before you look around', stage: 'back_room', if: {}, weight: P.weight.twist, actor: null, see: 'Something useful, and something wrong with it.', text: [...good.find, ...bad.text], choices: [
    { id: 'take', label: good.take, hint: bad.hint, outcomes: bad.outcomes.map(o => ({ text: o.text, fx: [...good.fx, ...o.fx], w: o.w, cine: 'vignette' })) },
    { id: 'careful', label: c.label, ...(c.hint ? { hint: c.hint } : {}), ...(c.requires ? { requires: c.requires } : {}), outcomes: [{ text: c.text, fx: [...c.fx, ...(c.half ? good.half : good.fx)], w: 1, cine: 'vignette' }] },
    { id: 'leave', label: 'Leave it alone', outcomes: [{ text: P.leave[(good.id.length + bad.id.length) % P.leave.length], fx: [], w: 1, cine: 'vignette' }] }] };
}
// a whole stop: a place, what happened there, who is there now, what is hidden, and what is wrong. How you search comes from what happened,
// what it costs you from who is there, and what can go wrong from the last one. Whoever you help or rob there can come back like a stranger
const stopBacks = (P, here, after) => P.back.filter(b => b.after === after && ((here.backs || {})[after] || []).includes(b.id));
function builtStop(P, place, before, here, hidden, wrong, backs) {
  const id = `p_${place.id}_${before.id}_${here.id}_${hidden.id}_${wrong.id}`; const d = here.deal, c = here.caught || {}, a = wrong.answer;
  const mark = (then, did) => (did ? [{ op: 'mark', id: `${id}_${then}`, text: `You ${did}.` }] : []);
  const choice = (key, label, hint, requires, outcomes) => ({ id: key, label, ...(hint ? { hint } : {}), ...(requires ? { requires } : {}), outcomes });
  const choices = [];
  if (d) choices.push(choice('deal', d.label, d.hint, d.requires, [{ text: [...d.text, ...(here.name && !d.finds ? hidden.told : hidden.find)], fx: [...d.fx, ...hidden.fx, ...mark('helped', d.did)], w: 1, cine: 'scene' }]));
  choices.push(choice('search', before.search.label, c.hint ? `${c.hint} ${wrong.hint}` : wrong.hint, null, wrong.outcomes.map(o => ({ text: [...hidden.find, ...o.text, ...(c.text || [])], fx: [...before.search.fx, ...hidden.fx, ...o.fx, ...(c.fx || []), ...mark('refused', c.did)], w: o.w, cine: 'scene' }))));
  choices.push(choice('answer', a.label, a.hint, a.requires, a.outcomes.map(o => ({ text: o.text, fx: o.fx, w: o.w, cine: 'scene' }))));
  choices.push(choice('leave', 'Leave it, and go back to the car', '', null, [{ text: here.leave, fx: [], w: 1, cine: 'vignette' }]));
  const out = [{ id, deck: 'stop', title: place.title, stage: place.stage, if: { nodeType: [place.type], ...(wrong.from ? { dayMin: wrong.from } : {}), ...(hidden.noItem ? { noItem: hidden.noItem } : {}) }, weight: P.weight.stop, actor: null, see: place.see, glimpse: [...place.glimpse, ...here.sign], text: [...place.text, ...before.text, ...here.text, ...wrong.text], choices }];
  for (const b of backs) out.push({ id: `${id}_${b.id}`, deck: b.deck, title: b.title, stage: b.stage, if: { ...(b.if || {}), markBefore: [`${id}_${b.after}`] }, weight: P.weight.back, actor: null, see: b.see, answers: [{ mark: `${id}_${b.after}`, met: here.name }], text: b.text, choices: b.choices });
  return out.map(e => fill(e, here));
}
// every event the parts can make, for the checks. Of the stops, every part beside every other one, not every mix of five
function allBuilt(data) {
  const P = data.parts; const out = []; if (!P) return out;
  for (const who of P.who) for (const secret of P.secret.filter(x => fits(x, who))) P.want.filter(x => fits(x, secret, who)).forEach((want, i) => { const l = P.where.filter(x => fits(x, want, secret, who)); out.push(...stranger(P, who, want, secret, l[i % l.length], [...backsOf(P, secret, want, 'helped'), ...backsOf(P, secret, want, 'refused')])); });
  for (const g of P.goods) for (const c of P.catch) out.push(twistOf(P, g, c));
  // the draws in builtEvents go one part at a time: none of them may come up empty
  const some = (k, ...ps) => { const l = P[k].filter(x => fits(x, ...ps)); if (!l.length) throw new Error(`parts: no "${k}" goes with ${ps.map(x => x.id).join(', ')}`); return l; };
  for (const a of P.where) for (const b of some('who', a)) for (const c of some('secret', b, a)) some('want', c, b, a);
  for (const a of P.place) for (const b of some('here', a)) for (const c of some('wrong', a, b)) for (const d of some('before', a, b, c)) some('hidden', a, b, c, d);
  const cols = ['place', 'before', 'here', 'hidden', 'wrong'].map(k => P[k]); const met = new Set(), made = new Set(); // which two have been seen together
  for (let i = 0; i < 5; i++) for (let j = i + 1; j < 5; j++) for (const x of cols[i]) for (const y of cols[j]) {
    if (!fits(x, y) || met.has(x.id + '+' + y.id)) continue;
    const five = []; five[i] = x; five[j] = y; // the other three: the first ones that go with everything so far, starting at a different one each time
    for (let k = 0; k < 5; k++) if (!five[k]) five[k] = cols[k].slice(met.size % cols[k].length).concat(cols[k]).find(z => fits(z, ...five.filter(Boolean)));
    if (five.some(z => !z)) throw new Error(`parts: nothing goes with ${five.filter(Boolean).map(z => z.id).join(', ')}`);
    five.forEach(p => five.forEach(q => met.add(p.id + '+' + q.id))); const key = five.map(p => p.id).join();
    if (!made.has(key)) { made.add(key); out.push(...builtStop(P, ...five, [...stopBacks(P, five[2], 'helped'), ...stopBacks(P, five[2], 'refused')])); }
  }
  return out;
}
// the ones this run can meet. No part is used twice in a run while others are left
function builtEvents(data, r, open) {
  const P = data.parts; if (!P || !data.config.hold.on) return []; const out = []; const used = {};
  const draw = (k, ok) => { const u = used[k] = used[k] || []; let l = P[k].filter(x => open(k, x.id) && ok(x)); const f = l.filter(x => !u.includes(x.id)); if (f.length) l = f; const x = l[Math.floor(r() * l.length)]; u.push(x.id); return x; };
  for (const deck of ['road', 'night']) for (let i = 0; i < P.perRun[deck]; i++) {
    const where = draw('where', x => x.deck === deck); const who = draw('who', x => fits(x, where)); const secret = draw('secret', x => fits(x, who, where)); const want = draw('want', x => fits(x, secret, who, where));
    const back = after => { const l = backsOf(P, secret, want, after); return l[Math.floor(r() * l.length)]; };
    out.push(...stranger(P, who, want, secret, where, [back('helped'), back('refused')]));
  }
  for (let i = 0; i < P.perRun.twist; i++) { const g = draw('goods', () => true); const c = draw('catch', () => true); if (!out.some(e => e.id === `t_${g.id}_${c.id}`)) out.push(twistOf(P, g, c)); }
  // so many whole stops for each kind of road
  for (let i = 0; i < P.perRun.stop; i++) for (const type of ['highway', 'town', 'backroads', 'cabin']) {
    const place = draw('place', x => x.type === type); const here = draw('here', x => fits(x, place)); const wrong = draw('wrong', x => fits(x, place, here));
    const before = draw('before', x => fits(x, place, here, wrong)); const hidden = draw('hidden', x => fits(x, place, here, wrong, before));
    const backs = ['helped', 'refused'].map(after => { const l = stopBacks(P, here, after); return l.length ? l[Math.floor(r() * l.length)] : null; }).filter(Boolean);
    if (!out.some(e => e.id === `p_${[place, before, here, hidden, wrong].map(x => x.id).join('_')}`)) out.push(...builtStop(P, place, before, here, hidden, wrong, backs));
  }
  return out;
}

// what the profile has not opened yet (Profile.kept) stays out of this run: "place:harlow_farm_road", "find:book", "who:bride"
const openIn = kept => (kind, id) => !kept || !kept.locked.includes(`${kind}:${id}`);

class Game {
  // recent: what the profile knows of earlier runs (Profile.recent). Events seen lately come up less, and those that lead to an
  // ending not seen yet come up more. Without it every event keeps its own weight
  // kept: what the profile has opened, and the pages of 1911 it has (Profile.kept). Without it everything is open, and no page is known
  constructor(data, seed, openingId, recent, kept) {
    // the run plays with one opening and that opening's crew; everything below reads this.D
    const opening = data.openings[openingId || 'wreck'];
    if (!opening) throw new Error('unknown opening ' + openingId);
    this.all = data;
    this.seed = (seed >>> 0) || 1; this.recent = recent || null; this.known = kept ? kept.pages : []; const open = this.open = openIn(kept);
    this.D = { ...data, opening, crew: crewOf(data, opening), map: mapOf(data.map, mulberry32((this.seed ^ 0x2C7B91A3) >>> 0), open) };
    this.D.events = [...data.events.filter(e => open('event', e.id)), ...builtEvents(data, mulberry32((this.seed ^ 0x3F1D88E5) >>> 0), open)];
    // everybody this run knows: the crew of the opening, and one person from another one who can be met on the road
    this.guest = this.drawGuest(); this.D.companions = this.guest ? [...this.D.crew, this.guest] : this.D.crew;
    data = this.D;
    this.rand = mulberry32(this.seed);
    this.snow = mulberry32((this.seed ^ 0x5E3D1F07) >>> 0); // everything about "one over" draws from here, never from the run's own numbers
    const c = data.config;
    this.S = {
      day: 0, phase: 'opening', node: data.map.start, weather: 'whiteout',
      res: { ...c.start.res }, items: {}, flags: {}, morale: c.start.morale,
      car: null, carCond: c.car.maxCondition,
      party: [], people: {}, ledger: [], seen: [], recentDead: [], guards: [], watch: 0,
      camp: null, restNight: false, pendingCost: 0, over: null, fever: 0,
      side: null, sides: [], sideN: 0, hours: c.clock.hours, ice: 0, alarm: false, ahead: null, passed: false, looked: false, marks: [], behind: [], metBehind: null, heard: null, stayed: false, next: null,
      oneOver: null, overWhere: '', leftOver: null, signs: [], signDay: 0, asideDay: 0, counted: false, gateAt: 0, fates: {}, doubted: [],
      // hold, and the strange finds
      uses: {}, offered: {}, offer: [], said: {}, wear: null, book: [], monitor: null, rider: null, tape: 0, candle: false, grief: 0, checked: 0, fetched: 0, walked: [], frozen: [],
      gave: { food: false, blankets: false, told: '', kept: false }, closedDay: 0, closed: null, mealSaid: false, walk: null, talked: false, call: null, returned: [],
      pages: [], pageDays: this.drawPageDays(), pageDay: 0, woken: 0, // 1911: found in this run, the days with an old road, and the last day you took it
      // tonight: what is done for this one night, by you, a find or a person. The rest: the day something was last done
      tonight: {}, abed: false,
      // where the car is going: null is the port. ways: the other places in the order this run hears of them. wayDay: the last day you heard of one
      dest: null, ways: this.drawWays(), wayDay: 0, forked: false, shared: false, fed: false, charted: 0, vane: 0, album: 0, cb: 0, rallied: 0, secret: 0, lost: null, nextWeather: null
    };
    this.S.people.player = this.newPerson({ id: 'player', short: 'you', name: 'You', skill: null, flaw: null });
    for (const comp of data.companions) this.S.people[comp.id] = this.newPerson(comp);
    this.screen = null; this.handler = null;
    const st = data.opening.start || {};
    for (const [k, n] of Object.entries(st.res || {})) this.S.res[k] = n;
    if (st.morale !== undefined) this.S.morale = st.morale;
    for (const it of st.items || []) this.S.items[it] = true;
    for (const f of st.flags || []) this.S.flags[f] = true;
    this.salv = { left: 0, done: [], lurched: false, freed: [], lost: [], bonus: 0, load: true };
    this.opening();
  }
  // who of config.json's guests can be met this time: nobody the crew knows already or will not ride with. Whoever was met lately
  // comes up less. Draws from its own numbers, never from the run's
  drawGuest() {
    const crew = this.D.crew; const has = (c, id) => (c.refuses || []).includes(id); const F = this.D.config.fresh;
    const pool = this.D.config.guest.people.map(g => ({ ...this.all.openings[g.from].crew.find(c => c.id === g.id), ...g }))
      .filter(g => this.open('guest', g.id) && !crew.some(c => c.id === g.id || has(g, c.id) || has(c, g.id)));
    if (!pool.length) return null;
    const ago = id => (this.recent ? this.recent.ago['g_' + id] : 0);
    const ws = pool.map(g => (!this.recent ? 1 : ago(g.id) === undefined ? F.never : ago(g.id) < F.after.length ? F.after[ago(g.id)] : 1));
    let t = ws.reduce((a, b) => a + b, 0) * mulberry32((this.seed ^ 0x71A9C34D) >>> 0)();
    for (let i = 0; i < pool.length; i++) { t -= ws[i]; if (t < 0) return pool[i]; }
    return pool[pool.length - 1];
  }
  // the days on which there is an old road (names1911.json). Draws from its own numbers, never from the run's
  drawPageDays() {
    const N = this.D.names1911; const r = mulberry32((this.seed ^ 0x19110109) >>> 0); const left = N.days.slice(); const out = [];
    while (left.length && out.length < N.perRun) out.push(left.splice(Math.floor(r() * left.length), 1)[0]);
    return out;
  }
  newPerson(c) {
    const st = this.D.config.start;
    return { id: c.id, short: c.short, name: c.name, skill: c.skill, flaw: c.flaw, bond: st.bond, hunger: st.hunger,
      health: 0, kind: 'injured', tired: false, tiredNight: false, alive: true, flags: {}, hold: Math.min(this.D.config.hold.max, this.D.config.hold.start + (this.D.config.hold.startFor[c.id] || 0)) };
  }

  // ---------- small helpers ----------
  pick(arr) { return arr[Math.floor(this.rand() * arr.length)]; }
  weighted(arr, wf) {
    const ws = arr.map(wf); let t = ws.reduce((a, b) => a + b, 0) * this.rand();
    for (let i = 0; i < arr.length; i++) { t -= ws[i]; if (t < 0) return arr[i]; }
    return arr[arr.length - 1];
  }
  shuffle(arr) { const a = arr.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  P(id) { return this.S.people[id]; }
  aboard() { return this.S.party.filter(id => this.P(id).alive); }
  comps() { const S = this.S; return this.aboard().filter(id => !S.abed || (S.tonight.dose !== id && S.tonight.cuffs !== id)); } // what happens in the night happens without whoever sleeps through it or is locked in
  everyone() { return ['player', ...this.comps()]; }
  able(id) { const p = this.P(id); return p.alive && p.health < 2 && p.hunger < this.D.config.rations.weakAt; }
  // where you are: the second stop of the day while you are there, otherwise the place on the map
  node(id) { return !id && this.S.side ? this.S.side : this.D.map.nodes.find(n => n.id === (id || this.S.node)); }
  cfg(list, id) { return this.D.config[list].find(x => x.id === id); }
  hasSkill(skill, ids) { return (ids || this.comps()).find(id => id !== 'player' && this.P(id).skill === skill && this.able(id)) || null; }
  hasFlaw(flaw, ids) { return (ids || this.comps()).find(id => id !== 'player' && this.P(id).flaw === flaw) || null; }
  cargoCap() { return this.S.car.cargo - (this.S.items.case ? 6 : 0); }
  cargoUsed() { return Object.values(this.S.res).reduce((a, b) => a + b, 0); }
  names(ids) { const n = ids.map(id => this.P(id).short); return n.length <= 1 ? (n[0] || '') : n.slice(0, -1).join(', ') + ' and ' + n[n.length - 1]; }
  show(screen, handler) { this.screen = screen; this.handler = handler; }
  act(input) { const h = this.handler; this.handler = null; h.call(this, input); }
  cont(screen, then, label) { screen.type = 'scene'; screen.choices = [{ id: 'continue', label: label || 'Continue' }]; this.show(screen, () => then.call(this)); }

  // ---------- conditions ----------
  test(cond, ctx, solo) {
    if (!cond) return true; ctx = ctx || {}; const S = this.S; const scav = ctx.scav || [];
    for (const [k, v] of Object.entries(cond)) {
      let ok = true;
      switch (k) {
        case 'skill': ok = !!this.hasSkill(v); break;
        case 'flaw': ok = !!this.hasFlaw(v); break;
        case 'noFlaw': ok = !this.hasFlaw(v); break;
        case 'scavSkill': ok = !!this.hasSkill(v, scav); break;
        case 'scavFlaw': ok = !!this.hasFlaw(v, scav); break;
        case 'noScavFlaw': ok = !this.hasFlaw(v, scav); break;
        case 'actorFlaw': ok = !!ctx.actor && this.P(ctx.actor).flaw === v; break;
        case 'noActorFlaw': ok = !ctx.actor || this.P(ctx.actor).flaw !== v; break;
        case 'noActorSkill': ok = !ctx.actor || this.P(ctx.actor).skill !== v; break; // nobody is woken to treat themselves
        case 'dest': ok = v.includes(S.dest || 'port'); break; // where the car is going
        case 'flagMin': ok = v.of.filter(f => S.flags[f]).length >= v.n; break;
        case 'flagMax': ok = v.of.filter(f => S.flags[f]).length <= v.n; break;
        case 'item': ok = !!S.items[v]; break;
        case 'noItem': ok = !S.items[v]; break;
        case 'res': ok = Object.entries(v).every(([r, n]) => S.res[r] >= n); break;
        case 'resMax': ok = Object.entries(v).every(([r, n]) => S.res[r] <= n); break;
        case 'minScav': ok = scav.length >= v; break;
        case 'minCompanions': ok = (solo ? 0 : this.comps().length) >= v; break;
        case 'maxCompanions': ok = (solo ? 0 : this.comps().length) <= v; break;
        case 'minWatch': ok = S.watch >= v; break;
        case 'maxWatch': ok = S.watch <= v; break;
        case 'camp': ok = v.includes(S.camp); break;
        case 'weather': ok = v.includes(S.weather); break;
        case 'moraleMax': ok = S.morale <= v; break;
        case 'flag': ok = !!S.flags[v]; break;
        case 'noFlag': ok = !S.flags[v]; break;
        case 'notStop': ok = !v.includes(S.lastStopEvent); break; // not in the place where this has just happened
        case 'nodeType': ok = v.includes(this.node().type); break;
        case 'ledgerMax': ok = S.ledger.length <= v; break;
        case 'bondMin': ok = !!ctx.person && ctx.person.bond >= v; break;
        case 'bondMax': ok = !!ctx.person && ctx.person.bond <= v; break;
        // trust: how the people in the car feel about you decides what they do when it counts
        case 'actorBondMin': ok = !!ctx.actor && ctx.actor !== 'player' && this.P(ctx.actor).bond >= v; break;
        case 'actorBondMax': ok = !!ctx.actor && ctx.actor !== 'player' && this.P(ctx.actor).bond <= v; break;
        case 'actorChild': ok = (!!ctx.actor && ctx.actor !== 'player' && this.comp(ctx.actor).age < 18) === v; break;
        case 'actorAwake': ok = (!!ctx.actor && !!this.P(ctx.actor).awake) === v; break;
        case 'asleepBeside': { const a = this.resolve(v, {})[0]; ok = this.comps().some(id => id !== a && !this.P(id).awake); break; }
        case 'anyBondMin': ok = this.comps().some(id => this.P(id).bond >= v); break;
        case 'anyBondMax': ok = this.comps().some(id => this.P(id).bond <= v); break;
        case 'noBondMin': ok = !this.comps().some(id => this.P(id).bond >= v); break;
        case 'anyHurt': ok = this.everyone().some(id => this.P(id).health > 0) === v; break;
        case 'markBefore': ok = S.marks.some(m => v.includes(m.id) && m.day < S.day); break; // one of these was done on an earlier day
        case 'dayMax': ok = S.day <= v; break;
        case 'otherFlag': ok = !!ctx.other && !!this.P(ctx.other).flags[v]; break;
        case 'dayMin': ok = S.day >= v; break;
        case 'carMin': ok = S.carCond >= v; break;
        case 'carMax': ok = S.carCond <= v; break;
        case 'freeSeat': ok = (this.aboard().length < this.seatsIn()) === v; break;
        case 'guest': ok = !!this.guest && this.guest.id === v && !this.P(v).flags.met; break; // the one who can be met this time, and has not been
        case 'leftBehind': ok = (this.canReturn().length > 0) === v; break;
        case 'left': ok = ctx.left === v; break; // it is this one who has come
        case 'notLeft': ok = ctx.left !== v; break;
        case 'leftOdd': ok = !!ctx.odd === v; break;
        // one over: somebody in the car who is not who they were. Never shown before the last page
        case 'actorHurt': ok = (!!ctx.actor && ctx.actor !== 'player' && this.P(ctx.actor).health > 0) === v; break;
        case 'actorOver': ok = (!!ctx.actor && ctx.actor === S.oneOver) === v; break;
        case 'overAboard': ok = this.overAboard() === v; break;
        // endings: how many you put out or named, taken back or not; how many you helped can still come; one over you doubted, kept, and who trusts you
        case 'putOutMin': ok = this.outs() >= v; break;
        case 'putOutMax': ok = this.outs() <= v; break;
        case 'helpedMin': ok = this.helped().length >= v; break;
        case 'overKept': ok = this.overAboard() && this.kept().includes(S.oneOver) === v; break;
        case 'aloneOrMorale': ok = !this.comps().length || S.morale <= v; break;
        case 'leftClash': ok = !!this.clash(ctx.left) === v; break;
        case 'leftRefuses': ok = !!ctx.left && (this.comp(ctx.left).refuses || []).includes(this.clash(ctx.left)) === v; break; // which of the two says no
        case 'secret': ok = (this.hidden().length > 0) === v; break;
        // hold: how firmly somebody is still themselves. 0: the Sleeper has them
        case 'actorHoldMin': ok = !!ctx.actor && ctx.actor !== 'player' && this.P(ctx.actor).hold >= v; break;
        case 'actorHoldMax': ok = !!ctx.actor && ctx.actor !== 'player' && this.P(ctx.actor).hold <= v; break;
        case 'actorMatters': ok = (!!ctx.actor && ctx.actor !== 'player' && !!this.comp(ctx.actor).matters) === v; break; // there is something that would bring them back
        case 'actorKnows': ok = (!!ctx.actor && !!this.P(ctx.actor).flags.knows) === v; break; // they have told you what matters to them
        case 'actorSaysCold': ok = !!ctx.actor && this.saysCold(ctx.actor) === v; break;
        case 'actorWears': ok = (!!ctx.actor && this.S.wear === ctx.actor) === v; break;
        case 'actorInBook': ok = (!!ctx.actor && this.S.book.includes(ctx.actor)) === v; break;
        case 'coatFree': ok = (!!S.items.coat && !S.wear) === v; break;
        case 'uses': ok = Object.entries(v).every(([it, n]) => S.items[it] && (S.uses[it] || 0) >= n); break;
        case 'anyHoldMax': ok = this.comps().some(id => this.P(id).hold <= v); break;
        case 'iceMin': ok = this.onIce().length >= v; break; // people of yours who are out on the ice at the end
        case 'iceMax': ok = this.onIce().length <= v; break;
        case 'walkedMin': ok = S.walked.length >= v; break;
        case 'allPages': ok = (this.pagesKnown().length === this.D.names1911.pages.length) === v; break; // every name of 1911, from this run and the ones before it
        case 'pflagMin': ok = !!ctx.person && Object.entries(v).every(([f, n]) => (ctx.person.flags[f] || 0) >= n); break;
        default: throw new Error('unknown condition ' + k);
      }
      if (!ok) return false;
    }
    return true;
  }

  comp(id) { return this.D.companions.find(c => c.id === id); }
  // people in the car whose secret you have not found yet; people you left behind alive who could still find you
  hidden() { return this.comps().filter(id => this.comp(id).secret && !this.P(id).flags.known); }
  // somebody in the car who will not ride with this person, or whom this person will not ride with
  clash(id) { return id ? this.comps().find(x => (this.comp(id).refuses || []).includes(x) || (this.comp(x).refuses || []).includes(id)) || null : null; }
  canReturn() { return this.S.behind.filter(id => !this.comp(id).noReturn && this.P(id).flags.putOut !== this.S.day); } // not the night you put them out

  // ---------- selectors: return a list of person ids ----------
  resolve(sel, ctx) {
    for (const part of String(sel).split('|')) {
      const r = this.resolve1(part, ctx);
      if (r.length) return r;
    }
    return [];
  }
  resolve1(sel, ctx) {
    const comps = this.comps(); const one = x => (x ? [x] : []);
    const [kind, arg] = sel.split(':');
    switch (kind) {
      case 'actor': return one(ctx.actor);
      case 'other': return one(ctx.other);
      case 'random': return one(ctx.random);
      case 'player': return ['player'];
      case 'all': return comps;
      case 'others': return comps.filter(id => id !== ctx.actor);
      case 'everyone': return this.everyone();
      case 'guard': return one(this.S.guards.find(id => id !== 'player' && this.P(id).alive && this.P(id).awake));
      case 'watcher': return one(this.S.guards.find(id => this.P(id).alive && this.P(id).awake));
      case 'lowBond': return one(comps.slice().sort((a, b) => this.P(a).bond - this.P(b).bond)[0]);
      case 'highBond': return one(comps.slice().sort((a, b) => this.P(b).bond - this.P(a).bond)[0]);
      case 'hurt': return one(comps.slice().sort((a, b) => this.P(b).health - this.P(a).health).find(id => this.P(id).health > 0));
      case 'lowHold': return one(comps.slice().sort((a, b) => this.P(a).hold - this.P(b).hold)[0]);
      case 'secret': { const h = this.hidden(); return h.length ? [this.pick(h)] : []; }
      case 'left': return one(ctx.left);
      case 'clash': return one(this.clash(ctx.left));
      case 'flaw': return one(this.hasFlaw(arg));
      case 'skill': return one(this.hasSkill(arg));
      case 'scavFlaw': return one(this.hasFlaw(arg, ctx.scav || []));
      case 'id': return one(comps.includes(arg) ? arg : null);
      default: throw new Error('unknown selector ' + sel);
    }
  }

  // ---------- text ----------
  fmt(text, ctx) {
    ctx = ctx || {}; const S = this.S;
    const you = ctx.actor === 'player';
    const nm = id => (id ? this.P(id).short : 'someone');
    const medic = this.hasSkill('medic'); const part = k => (ctx.secret && typeof ctx.secret[k] === 'string' ? ctx.secret[k] : '');
    const map = {
      actor: nm(ctx.actor), other: nm(ctx.other), random: nm(ctx.random), medic: nm(medic), dead: ctx.dead || 'someone',
      place: this.placeName(), day: String(S.day), names: ctx.names || '', line: ctx.line || '',
      left: nm(ctx.left), find: part('find'), truth: part('truth'), expose: part('expose'),
      met: ctx.met || '', leftName: ctx.left ? this.P(ctx.left).name : '', clash: nm(this.clash(ctx.left)),
      inside: ctx.inside || '', outside: ctx.outside || '', carDesc: S.car ? S.car.desc : '',
      s: you ? '' : 's', es: you ? '' : 'es', ies: you ? 'y' : 'ies', is: you ? 'are' : 'is', has: you ? 'have' : 'has',
      they: you ? 'you' : 'they', their: you ? 'your' : 'their', them: you ? 'you' : 'them'
    };
    for (const k of ['stays', 'ride', 'cross', 'lost']) map[k] = ctx.friend && typeof ctx.friend[k] === 'string' ? ctx.friend[k].replace('{left}', nm(ctx.left)) : '';
    map.lostName = (ctx.friend && ctx.friend.lostName) || map.met; Object.assign(map, ctx.vars);
    let t = text;
    if (you) t = t.replace(/\{actor\}'s/g, 'your');
    t = t.replace(/\{([a-zA-Z]+)\}/g, (m, k) => (k in map ? map[k] : m));
    return t.replace(/(^|[.!?]["']?\s+|^["'])(you)\b/g, (m, a) => a + 'You');
  }

  // ---------- speech ----------
  // A text is a string, or an array of lines. A line that starts with "@walt " or "@other|you " is spoken: the first of those
  // who can say it says it, and nobody can, the line is left out. "# " is silent text on the screen. Both marks stay on the
  // paragraph. Choosing a speaker never uses the run's random numbers. Returns the paragraphs.
  say(text, ctx) {
    ctx = ctx || {}; if (!text) return [];
    if (Array.isArray(text)) return text.flatMap(t => this.say(t, ctx));
    if (typeof text === 'object') return this.test(text.if, ctx, this.solo(ctx)) ? this.say(text.text, ctx) : []; // said only when the condition holds
    const whole = /^\{([a-zA-Z]+)\}$/.exec(text); const from = whole && [ctx.secret, ctx.friend].find(x => x && Array.isArray(x[whole[1]]));
    if (whole && whole[1] === 'recalls') return this.say((ctx.actor && ctx.actor !== 'player' && this.comp(ctx.actor).recalls) || this.D.config.lines.recalls, ctx); // what they say about the first night
    if (whole && whole[1] === 'home') return this.say(((ctx.actor && ctx.actor !== 'player' && this.comp(ctx.actor).matters) || this.D.config.hold.matters).tell, ctx); // what they would come back for
    if (whole && whole[1] === 'answers') return [...this.helped().flatMap(h => this.say(h.says, ctx)), ...this.comps().map(id => `@${id} ${this.P(id).name}.`)]; // whoever you helped, then everybody in the car, say their own names
    if (whole && whole[1] === 'arrivals') return this.say(this.arrivals(), ctx); // who has come up the road: some you helped, some you did not
    if (whole && whole[1] === 'roll') return this.S.ledger.map(l => (this.D.companions.some(c => c.name === l.name) ? l.name : (this.D.ending.helpers.find(h => h.ledger === l.name || h.lost === l.name) || {}).person)).filter(Boolean).map(n => `# ${n}.`); // everybody in the ledger who has a name, as silent text
    if (whole && whole[1] === 'letter') { const l = this.D.names1911.pages.find(q => q.event === this.S.seen[this.S.seen.length - 1]); return [...l.letter, l.names.join('. ') + '.'].map(t => '# ' + t); } // the page this event is about
    if (whole) { const d = this.dawnLines(whole[1], ctx); if (d) return d; }
    if (from) return this.say(from[whole[1]], { ...ctx, own: from === ctx.secret ? ctx.actor : ctx.left });
    if (text.startsWith('# ')) return ['# ' + this.fmt(text.slice(2), ctx)];
    if (text[0] !== '@') return [this.fmt(text, ctx)];
    const cut = text.indexOf(' '); const who = text.slice(1, cut).split('|').map(n => this.speaker(n, ctx)).find(Boolean);
    return who ? [`@${who} ${this.fmt(text.slice(cut + 1), ctx)}`] : [];
  }
  // several lines in one place: an epilogue, the last word
  sayText(text, ctx) { return this.say(text, ctx).join('\n'); }
  // you went in by yourself and the others are waiting in the car: the words are the ones for a player with nobody left
  solo(ctx) { return ctx.actor === 'player' && !!ctx.scav && ctx.scav.includes('player'); }
  speaker(name, ctx) {
    const S = this.S; const mate = id => (id && id !== 'player' && this.P(id).alive ? id : null);
    switch (name) {
      case 'you': return 'player';
      case 'alone': return this.comps().length && !this.solo(ctx) ? null : 'player';
      case 'us': return this.comps().length && ctx.actor !== 'player' ? 'player' : null; // said to somebody: never by a player on their own
      case 'met': return ctx.voice ? this.speaker(ctx.voice, ctx) : mate(ctx.left);
      case 'own': return ctx.own && S.people[ctx.own] ? ctx.own : null; // whoever it is about, wherever they are
      case 'self': return ctx.actor === 'player' ? 'player' : null;
      case 'other': case 'random': return this.solo(ctx) ? null : mate(ctx[name]);
      case 'actor': case 'left': return mate(ctx[name]);
      case 'clash': return mate(this.clash(ctx.left));
      case 'medic': return this.hasSkill('medic');
      default:
        if (S.people[name]) return S.day === 0 || ctx.own === name || this.comps().includes(name) ? name : null;
        if (this.D.config.speakers[name]) return name;
        // somebody from another opening: not here to say it. Anything else is a slip in the data
        if (![this.all.companions, ...Object.values(this.all.openings).map(o => o.crew || [])].some(l => l.some(c => c.id === name))) throw new Error('unknown speaker ' + name);
        return null;
    }
  }
  // a sentence of the game's own, from config.json "lines"
  line(key, ctx) { return this.say(this.D.config.lines[key], ctx); }
  // about one person, or nobody: "other" is somebody else in the car who can remark on it, a different one each day
  about(id, vars) { const rest = this.comps().filter(x => x !== id); return { actor: id, other: rest.length ? rest[this.S.day % rest.length] : null, vars }; }
  // two texts that share a paragraph while both are plain
  sayBoth(a, b, ctx) { const plain = t => typeof t === 'string' && t && !/^[@#]/.test(t); return plain(a) && plain(b) ? [this.fmt(a, ctx) + ' ' + this.fmt(b, ctx)] : [...this.say(a, ctx), ...this.say(b, ctx)]; }

  // ---------- effects ----------
  applyFx(fx, ctx) {
    const S = this.S; const notes = []; const c = this.D.config; const c1911 = this.D.names1911;
    const label = r => this.cfg('resources', r).label.toLowerCase();
    for (const f of fx || []) {
      const who = f.who ? this.resolve(f.who, ctx).filter(id => this.P(id).alive || f.op === 'join') : [];
      switch (f.op) {
        case 'res': {
          let n = f.n;
          if (n > 0) { const free = Math.max(0, this.cargoCap() - this.cargoUsed()); if (n > free) { notes.push(`Trunk full: ${n - free} ${label(f.res)} left behind`); n = free; } }
          else n = -Math.min(S.res[f.res], -n);
          S.res[f.res] += n; if (n) notes.push(`${n > 0 ? '+' : ''}${n} ${label(f.res)}`); break;
        }
        case 'hours': S.hours -= f.n; if (this.clockOn()) notes.push((f.n < 0 ? '+' : '-') + this.hoursText(Math.abs(f.n))); break; // off the time before the harbor freezes
        case 'loseHalf': for (const r of f.res) { const n = Math.ceil(S.res[r] / 2); S.res[r] -= n; if (n) notes.push(`-${n} ${label(r)}`); } break;
        case 'fuelToCost': if (S.res.fuel < S.pendingCost) { S.res.fuel = S.pendingCost; notes.push('Enough fuel for this leg'); } break;
        case 'loseItem': if (S.items[f.item]) { this.drop(f.item); notes.push('Gone: ' + this.cfg('items', f.item).label); } break;
        case 'item': if (!S.items[f.item]) {
          const it = this.cfg('items', f.item); if (it.strange) S.offered[f.item] = 1;
          if (it.strange && this.strange().length >= c.hold.keep) { S.offer.push(f.item); notes.push('Found: ' + it.label); break; } // no room: tonight you choose
          S.items[f.item] = true; if (it.uses) S.uses[f.item] = it.uses; notes.push('Got: ' + it.label);
        } break;
        case 'hold': for (const id of who) if (id !== 'player') { const p = this.P(id); p.hold = Math.max(0, Math.min(c.hold.max, p.hold + f.n)); } break; // never said: you hear it in how they talk
        case 'wear': for (const id of who) S.wear = id; break;
        case 'write': for (const id of who) if (!S.book.includes(id)) { S.book.push(id); S.uses.book -= 1; this.P(id).hold = Math.max(1, this.P(id).hold); } break;
        case 'use': S.uses[f.item] = Math.max(0, (S.uses[f.item] || 0) - 1); if (!S.uses[f.item]) this.drop(f.item); break;
        case 'bond': for (const id of who) if (id !== 'player') { const p = this.P(id); const b = Math.max(c.bond.min, Math.min(c.bond.max, p.bond + f.n)); if (b !== p.bond) notes.push(`${p.short}: bond ${f.n > 0 ? 'up' : 'down'}`); p.bond = b; } break;
        case 'morale': { const m = Math.max(c.morale.min, Math.min(c.morale.max, S.morale + f.n)); if (m !== S.morale) notes.push(`Morale ${f.n > 0 ? 'up' : 'down'}`); S.morale = m; break; }
        case 'hurt': for (const id of who) { const p = this.P(id); p.health = Math.min(2, p.health + 1); p.kind = f.kind || 'injured'; notes.push(`${id === 'player' ? 'You are' : p.short + ' is'} ${p.health === 2 ? 'in a critical state' : (p.kind === 'sick' ? 'sick' : 'hurt')}`); } break;
        case 'heal': for (const id of who) this.P(id).health = 0; break;
        case 'tired': for (const id of who) { const p = this.P(id); p.tired = true; if (S.phase === 'night') p.tiredNight = true; } if (who.length) notes.push(`${this.names(who)}: worn out`.replace(/^you/, 'You')); break;
        case 'hunger': for (const id of who) { const p = this.P(id); p.hunger = Math.max(0, p.hunger + f.n); } break;
        case 'kill': for (const id of who) this.kill(id, this.fmt(f.line, ctx), notes); break;
        case 'ledger': { // one entry a person: somebody already in it gets another line
          const name = this.fmt(f.name, ctx), line = this.fmt(f.line, ctx); const e = S.ledger.find(l => l.name === name);
          if (e) e.line += ' ' + line; else S.ledger.push({ name, line }); notes.push('Added to the ledger'); break; }
        case 'ledgerAmend': { const e = S.ledger.find(l => l.name === ctx.deadName); if (e) e.line += f.text; break; }
        case 'flag': S.flags[f.flag] = true; break;
        case 'unflag': delete S.flags[f.flag || ctx.mark]; break; // without a flag: the mark this event answers
        case 'fate': S.fates[f.ending] = this.fmt(f.line, ctx); break; // your own last line, if the run ends that way
        case 'pflag': for (const id of who) { const p = this.P(id); p.flags[f.flag] = (p.flags[f.flag] || 0) + 1; } break;
        case 'car': { const v = Math.max(0, Math.min(c.car.maxCondition, S.carCond + f.n)); if (v !== S.carCond) notes.push(f.n < 0 ? 'The car is damaged' : 'The car is repaired'); S.carCond = v; break; }
        // the road behind you: a mark is written when you do something that can come back, and closed when it does
        case 'mark': S.flags[f.id] = true; if (!S.marks.some(m => m.id === f.id)) S.marks.push({ id: f.id, day: S.day, text: this.fmt(f.text, ctx), came: null }); break;
        case 'came': { const m = S.marks.find(x => x.id === (f.id || ctx.mark)); if (m) m.came = this.fmt(f.text, ctx); break; }
        case 'gone': for (const id of who) { this.gone(id, this.fmt(f.line, ctx), notes); if (f.sea) S.walked.push(id); } break; // sea: they went the way the called go
        case 'putOut': for (const id of who) this.putOut(id, this.fmt(f.line, ctx), notes); break;
        case 'join': for (const id of who) this.join(id, notes); break;
        case 'leave': for (const id of who) if (!S.party.includes(id)) { if (!S.behind.includes(id)) S.behind.push(id); S.heard = id; if (!S.ledger.some(l => l.name === this.P(id).name)) S.ledger.push({ name: this.P(id).name, line: this.fmt(this.comp(id).ledgerLeft, ctx) }); } break; // met on the road, and not taken along: they can still find you
        case 'lost': for (const id of who) { S.behind = S.behind.filter(x => x !== id); this.P(id).alive = false; if (S.heard === id) S.heard = null; } break; // left behind, and found dead: they cannot come back
        case 'stay': S.stayed = true; break;
        case 'camp': S.camp = f.camp; break; // you moved in the night, and wake up there
        case 'offLedger': { const name = this.fmt(f.name, ctx); S.ledger = S.ledger.filter(l => l.name !== name); break; }
        case 'next': S.next = f.event; break; // another event follows this one at once
        case 'page': if (!this.pagesKnown().includes(f.page)) { S.pages.push(f.page); notes.push(`Page ${this.pagesKnown().length} of ${c1911.pages.length}. You keep it between runs`); } break;
        case 'fail': S.over = f.ending; break;
        default: throw new Error('unknown op ' + f.op);
      }
    }
    return notes;
  }
  kill(id, line, notes) {
    const S = this.S; const p = this.P(id); if (!p.alive) return;
    if (id === 'player') { S.over = S.over || 'killed'; return; }
    p.alive = false; S.party = S.party.filter(x => x !== id); S.grief = S.day;
    S.ledger.push({ name: p.name, line }); S.recentDead.push(p.name);
    if (notes) notes.push(`${p.short} is dead`);
  }

  // out of the car and out of the story, but not dead
  gone(id, line, notes) {
    const S = this.S; const p = this.P(id); if (id === 'player' || !p.alive) return;
    p.alive = false; p.fate = 'gone'; S.party = S.party.filter(x => x !== id); S.grief = S.day;
    S.ledger.push({ name: p.name, line });
    if (notes) notes.push(`${p.short} is gone`);
  }
  // somebody you left behind gets in after all: their name comes off the ledger
  // sent out into the snow. A person can find you again; one who was over does not come back
  putOut(id, line, notes) {
    const S = this.S; if (id === 'player' || !S.party.includes(id)) return;
    this.gone(id, line, notes); S.doubted.push(id);
    if (this.H.on) this.P(id).flags.putHold = this.P(id).hold;
    if (id !== S.oneOver) { S.behind.push(id); this.P(id).flags.putOut = S.day; }
  }

  // ================= HOLD (config.json, hold) =================
  // How firmly everybody is still themselves, 0 to 5. Wind, night, being alone, worn out, grieving or badly treated take it away;
  // warmth, food and trust give it back. At 0 they get up in the night and walk to the sea. The number is never shown.
  // Everything here draws from this.snow, so the rest of a run stays as it is.
  get H() { return this.D.config.hold; }
  pw(what) { const id = this.H.power[what]; return this.H.on && this.comps().includes(id) && this.able(id) ? id : null; } // somebody's power, while they can use it
  stormy() { return ['storm', 'whiteout'].includes(this.S.weather); }
  proof() { return this.S.car.weatherProof || this.through(); }
  through() { return !!this.pw('drive') || (this.H.on && this.S.charted === this.S.day); } // Walt, or the old chart, today: no road is too bad
  strange() { return this.D.config.items.filter(i => i.strange && this.S.items[i.id]).map(i => i.id); }
  seatsIn() { return this.S.car.seats + (this.S.items.sled ? 1 : 0); }
  // said again as the run goes on, but never the same way twice until the last one
  turn(key, list) { const n = this.S.said[key] || 0; this.S.said[key] = n + 1; return list[Math.min(n, list.length - 1)]; }
  drawFind() { const pool = this.D.config.items.filter(i => i.strange && this.open('find', i.id) && !this.S.offered[i.id] && !(i.openingOnly && this.S.day)); return pool.length ? pool[Math.floor(this.snow() * pool.length)].id : null; }
  drop(it) {
    const S = this.S; delete S.items[it]; delete S.uses[it];
    if (it === 'coat') S.wear = null; if (it === 'monitor') S.monitor = null; if (it === 'book') S.book = []; if (it === 'sled') S.rider = null;
  }
  // too many strange things: one of them stays by the road
  offerFind(then) {
    const S = this.S; const it = this.cfg('items', S.offer[0]); const full = this.comps().length > S.car.seats;
    const choices = this.strange().map(id => ({ id: 'drop_' + id, label: `Leave behind: ${this.cfg('items', id).label}`, hint: this.cfg('items', id).desc, ...(id === 'sled' && full ? { locked: true } : {}) }));
    choices.push({ id: 'drop_new', label: `Leave behind: ${it.label}`, hint: it.desc });
    this.show({ type: 'scene', title: 'One too many', stage: 'car_interior', paras: this.say(this.H.offer, this.about()), choices }, id => {
      const x = S.offer.shift(); if (id !== 'drop_new') { this.drop(id.slice(5)); this.applyFx([{ op: 'item', item: x }], {}); } then();
    });
  }
  // what the finds and the people can do in the morning and at night
  finds(when, choices) {
    const S = this.S; const L = this.H.labels; const add = (id, k, vars) => choices.push({ id, label: this.fmt(L[k].label, { vars }), hint: L[k].hint });
    if (when === 'morning') {
      if (S.items.tape && S.tape !== S.day) add('tape', 'tape', { n: S.uses.tape });
      if (S.items.sled && this.comps().length > S.car.seats) add('rider', 'rider', {});
      if (S.items.monitor && S.monitor) add('monitor_off', 'monitorOff', {});
      if (S.items.album && S.album !== S.day && this.canReturn().length) add('album', 'album', {});
      if (this.pw('dig') && S.lost && S.lost.day === S.day - 1) add('dig', 'dig', { who: this.P(S.lost.id).short, n: this.hoursText(this.H.dig.hours) });
    } else {
      if (S.items.candle && !S.candle) add('candle', 'candle', {});
      if (this.pw('check') && S.checked !== S.day && this.comps().length > 1) add('check', 'check', { who: this.P(this.H.power.check).short });
      const T = S.tonight; const some = this.comps().length > 0; const hours = k => ({ n: this.hoursText(this.H[k].hours) });
      if (this.pw('fix') && !T.fix) add('fix', 'fix', hours('fix'));
      if (this.clockOn() && this.pw('wheel') && !S.alarm && !T.wheel && ![T.dose, T.cuffs].includes(this.pw('wheel')) && S.res.med >= this.H.wheel.med) add('wheel', 'wheel', hours('wheel'));
      if (this.pw('talk') && !T.talk && this.canReturn().length) add('talk', S.items.cb ? 'talkFree' : 'talk', {});
      if (this.pw('dose') && !T.dose && S.res.med >= this.H.dose.med && this.comps().some(x => x !== this.pw('dose') && x !== T.wheel)) add('dose', 'dose', {});
      if (this.pw('rally') && this.comps().length > 1 && (!S.rallied || S.day >= S.rallied + this.H.rally.every)) add('rally', this.P(this.H.power.rally).bond >= 1 ? 'rallyYours' : 'rally', {});
      if (S.items.heater && !T.heat && S.res.fuel >= this.H.heat.fuel) add('heat', 'heat', {});
      if (S.items.rope && !T.rope && some) add('rope', 'rope', {});
      if (S.items.cuffs && !T.cuffs && this.comps().some(x => x !== T.wheel)) add('cuffs', 'cuffs', {});
      if (S.items.plank && !T.plank && !T.flare) add('plank', 'plank', {});
      if (S.items.flare && !T.flare && !T.plank && S.day >= 2 && this.canReturn().length) add('flare', 'flare', { n: S.uses.flare });
      if (S.items.cb && S.cb !== S.day && this.cbLeft().length) add('cb', 'cb', {});
      if (S.items.wallets && !T.names) add('names', 'names', { n: S.uses.wallets });
    }
  }
  cbLeft() { return this.H.cb.calls.filter(c => !this.S.signs.includes('cb_' + c.id)); } // every voice once
  useFind(id, back) {
    const S = this.S; const H = this.H; if (!H.on) return false;
    const who = (title, lines, ids, then) => this.show({ type: 'scene', title, stage: S.phase === 'night' ? 'campfire' : 'car_interior', paras: lines, choices: [...ids.map(x => ({ id: 'who_' + x, label: this.P(x).short })), { id: 'back', label: 'Nobody' }] }, x => (x === 'back' ? back([]) : then(x.slice(4))));
    if (id === 'tape') { S.tape = S.day; S.uses.tape -= 1; const last = S.uses.tape <= 0; if (last) this.drop('tape'); back(this.say(last ? H.tape.last : H.tape.text, this.about())); return true; }
    if (id === 'monitor_off') { const x = S.monitor; this.drop('monitor'); back(this.say(H.monitor.off, { ...this.about(), left: x })); return true; }
    if (id === 'candle') { S.candle = true; this.drop('candle'); back(this.say(H.candle, this.about())); return true; }
    if (id === 'rider') { who('The sled', this.say(H.sled.who, this.about()), this.comps(), x => { S.rider = x; back(this.say(this.turn('sled', H.sled.text), this.about(x))); }); return true; }
    if (id === 'check') {
      const m = H.power.check;
      who('A warm hand', this.say(H.check.who, this.about(m)), this.comps().filter(x => x !== m), x => {
        S.checked = S.day; const h = this.P(x).hold; back(this.say(H.check[h >= 3 ? 'fine' : h >= 1 ? 'slipping' : 'gone'], { ...this.about(x), other: m }));
      });
      return true;
    }
    const T = S.tonight; const pay = (res, n) => { S.res[res] -= n; }; const wear = x => { const p = this.P(x); p.tired = true; p.tiredNight = true; }; const m = H.power[id];
    const said = (lines, notes) => back([...lines, ...(notes.length ? ['[' + notes.join(' · ') + ']'] : [])]);
    if (id === 'fix') { T.fix = m; S.hours -= H.fix.hours; wear(m); back(this.say(this.turn('fix', H.fix.text), this.about(m))); return true; }
    if (id === 'wheel') { T.wheel = m; pay('med', H.wheel.med); back(this.say(this.turn('wheel', H.wheel.text), this.about(m))); return true; }
    if (id === 'talk') { // his voice, all over the map. It costs him, unless the CB carries it for him
      T.talk = m; const p = this.P(m); const out = this.say(this.turn('talk', H.talk.text), this.about(m)); const notes = [];
      if (!S.items.cb) { if (p.tired) { notes.push(...this.applyFx([{ op: 'hurt', who: 'actor', kind: 'sick' }], { actor: m })); out.push(...this.say(H.talk.sick, this.about(m))); } wear(m); }
      said(out, notes); return true;
    }
    if (id === 'dose') { who('Something to sleep', this.say(H.dose.who, this.about(m)), this.comps().filter(x => x !== m && x !== T.wheel), x => { T.dose = x; pay('med', H.dose.med); back(this.say(this.turn('dose', H.dose.text), { ...this.about(x), other: m })); }); return true; }
    if (id === 'rally') { // everybody holds on. If he does not trust you, they end up trusting him and not you
      S.rallied = S.day; const yours = this.P(m).bond >= 1; const notes = []; const rest = this.comps().filter(x => x !== m);
      for (const x of rest) notes.push(...this.applyFx([{ op: 'hold', who: 'actor', n: 1 }, ...(yours ? [] : [{ op: 'bond', who: 'actor', n: -1 }])], { actor: x }));
      said(this.say(yours ? H.rally.yours : this.turn('rally', H.rally.his), this.about(m)), notes); return true;
    }
    if (id === 'dig') { // out after somebody who walked off last night
      const x = S.lost.id; S.lost = null; S.hours -= H.dig.hours; wear(m); const about = { ...this.about(m), left: x }; const notes = [];
      if (this.snow() >= H.dig.chance) { notes.push(...this.applyFx([{ op: 'hold', who: 'actor', n: -1 }], { actor: m })); said(this.say(H.dig.nothing, about), notes); return true; }
      this.bringBack(x, notes); said(this.say(H.dig.found, about), notes); return true;
    }
    if (id === 'heat') { T.heat = 1; pay('fuel', H.heat.fuel); back(this.say(this.turn('heat', H.heat.text), this.about())); return true; }
    if (id === 'rope') { T.rope = 1; back(this.say(this.turn('rope', H.rope.text), this.about())); return true; }
    if (id === 'plank') { T.plank = 1; back(this.say(this.turn('plank', H.plank.text), this.about())); return true; }
    if (id === 'cuffs') { who('The handcuffs', this.say(H.cuffs.who, this.about()), this.comps().filter(x => x !== T.wheel), x => { T.cuffs = x; said(this.say(this.turn('cuffs', H.cuffs.text), this.about(x)), this.applyFx([{ op: 'bond', who: 'actor', n: -1 }], { actor: x })); }); return true; }
    if (id === 'flare') { T.flare = 1; S.flags.marked = true; this.applyFx([{ op: 'use', item: 'flare' }], {}); back(this.say(H.flare.text, this.about())); return true; }
    if (id === 'cb') {
      S.cb = S.day; const l = this.cbLeft(); let t = l.reduce((a, c) => a + c.w, 0) * this.snow(); const c = l.find(q => (t -= q.w) < 0) || l[l.length - 1]; S.signs.push('cb_' + c.id);
      const cs = this.comps(); const ctx = this.about(cs.length ? cs[Math.floor(this.snow() * cs.length)] : null); const out = this.say(c.text, ctx); said(out, this.applyFx(c.fx, ctx)); return true;
    }
    if (id === 'names') { // a name read out loud in the dark. The last one is somebody you know
      T.names = 1; S.flags.marked = true; const c = this.turn('names', H.names.calls); const ctx = { ...this.about(), left: this.canReturn()[0] || null }; const out = this.say(c.text, ctx);
      said(out, this.applyFx([...c.fx, { op: 'use', item: 'wallets' }], ctx)); return true;
    }
    if (id === 'album') { // the last page: whoever you left, and where they are
      S.album = S.day; const out = this.say(this.turn('album', H.album.open), this.about());
      const page = {}; for (const x of this.canReturn()) { const h = this.P(x).hold; const k = h >= 3 ? 'well' : h >= 1 ? 'low' : 'gone'; const l = H.album[k]; const n = page[k] = (page[k] || 0) + 1; out.push(...this.say(l[(S.day + n) % l.length], // a different sentence for each, up to four in the same state
        { ...this.about(), left: x })); }
      said(out, this.applyFx([{ op: 'morale', n: -1 }], {})); return true;
    }
    if (id === 'vane') { S.vane = S.day; back(this.say(this.turn('vane', H.vane.text), this.about())); return true; }
    if (id === 'chart') { who('The harbor chart', this.say(H.chart.who, this.about()), this.comps(), x => { S.charted = S.day; this.applyFx([{ op: 'hold', who: 'actor', n: -1 }], { actor: x }); back(this.say(this.turn('chart', H.chart.text), this.about(x))); }); return true; }
    return false;
  }
  // found again after walking off: back in the car, and off the ledger
  bringBack(id, notes) {
    const S = this.S; const p = this.P(id); p.alive = true; delete p.fate; S.party.push(id); S.walked = S.walked.filter(x => x !== id); S.ledger = S.ledger.filter(l => l.name !== p.name);
    p.hold = 1; p.tired = true; p.tiredNight = true; notes.push(`${p.short} is in the car`, ...this.applyFx([{ op: 'bond', who: 'actor', n: 1 }, { op: 'morale', n: 1 }], { actor: id }));
  }
  // asked if they are cold. Somebody who is still themselves is. Two people cannot be asked: one lies, and one wears the coat
  saysCold(id) { return this.S.wear !== id && (id === this.H.power.calm || this.P(id).hold >= 2); }
  // ---------- who you leave: what they get, and what you tell them
  openLeave() {
    const S = this.S; if (!this.H.on || !this.left.length) return this.openLastLook();
    const L = this.H.left; const stage = this.D.opening.stage; const one = this.left[Math.floor(this.snow() * this.left.length)];
    const about = () => ({ ...this.about(), left: one, names: this.names(this.left) });
    for (const id of this.left) this.P(id).hold = L.start;
    const free = this.S.party.length < this.seatsIn(); // you had room for one more
    const line = k => L[free && L[k + 'Free'] ? k + 'Free' : this.left.length === 1 && L[k + 'One'] ? k + 'One' : k];
    const give = paras => {
      const choices = [];
      if (!S.gave.food) choices.push({ id: 'food', label: `Leave them food: ${L.food} tins`, hint: 'They will have the strength to keep moving.', locked: S.res.food < L.food });
      if (S.items.blankets) choices.push({ id: 'blankets', label: 'Leave them the blankets', hint: this.left.length === 1 ? 'Without them, they may not see the morning.' : 'Without them, not all of them will see the morning.' });
      if (S.items.monitor && !S.monitor) choices.push({ id: 'monitor', label: 'Leave them half of the baby monitor', hint: 'You will hear them on the road, and they will hear you.' });
      const some = S.gave.food || S.gave.blankets || S.monitor;
      choices.push({ id: 'done', label: some ? 'That\'s all you can leave' : 'Leave them nothing' });
      this.show({ type: 'scene', title: 'What you leave them', stage, paras, choices }, id => {
        if (id === 'food') { S.res.food -= L.food; S.gave.food = true; for (const x of this.left) this.P(x).hold += 1; return give(this.say(L.foodText, about())); }
        if (id === 'blankets') { this.drop('blankets'); S.gave.blankets = true; for (const x of this.left) this.P(x).hold += 1; return give(this.say(L.blanketsText, about())); }
        if (id === 'monitor') {
          const set = x => { S.monitor = x; this.P(x).hold += 1; give(this.say(L.monitorText, { ...about(), left: x })); };
          if (this.left.length === 1) return set(this.left[0]);
          return this.show({ type: 'scene', title: 'What you leave them', stage, paras: this.say(L.monitorWho, about()), choices: this.left.map(x => ({ id: 'who_' + x, label: this.P(x).short })) }, x => set(x.slice(4)));
        }
        if (!some) for (const x of this.left) this.P(x).hold -= 1;
        tell(some ? [] : this.say(line('nothingText'), about()));
      });
    };
    const tell = paras => this.show({ type: 'scene', title: 'What you tell them', stage, paras: [...paras, ...this.say(L.ask, about())], choices: [
      { id: 'truth', label: free ? '"I\'m not taking you. I\'m sorry."' : '"There\'s no room. I\'m sorry."', hint: 'They will hold on longer. Somebody in your car may not forgive you.' },
      { id: 'lie', label: '"We\'ll come back for you."', hint: 'They will let you go. They will wait here, and they will count the days.' },
      { id: 'silent', label: 'Say nothing', hint: '' }] }, id => {
      S.gave.told = id; S.gave.heard = this.comps(); S.gave.kept = !!S.items.blankets; const add = id === 'truth' ? L.truth : id === 'lie' ? L.lie : 0; const calm = this.pw('calm');
      for (const x of this.left) this.P(x).hold = Math.min(this.H.max, this.P(x).hold + add + (calm ? 1 : 0));
      const out = this.say(line(id + 'Text'), about()); const notes = [];
      if (id === 'truth' && this.comps().length && this.snow() < L.blame) { const x = this.comps()[Math.floor(this.snow() * this.comps().length)]; out.push(...this.say(L.blameText, this.about(x))); notes.push(...this.applyFx([{ op: 'bond', who: 'actor', n: -1 }], { actor: x })); }
      if (calm) out.push(...this.say(L.calmText, { ...about(), actor: calm }));
      this.cont({ title: 'What you tell them', stage, paras: out, ...(notes.length ? { notes } : {}) }, this.openLastLook, 'Drive');
    });
    give(this.say(line('intro'), about()));
  }
  // ---------- every dawn: what the night did to everybody, in the car and behind you
  holdDawn() {
    const S = this.S; const H = this.H; const D = H.dawn; const T = S.tonight; const out = []; const loud = this.stormy() ? 1 : 0; const last = S.day - 1; const at = l => l[Math.min(last, l.length) - 1];
    const warm = !!S.camp && this.cfg('camps', S.camp).warm; const snug = !!(T.fix || T.heat); const comps = this.comps(); const taped = S.tape === last; const was = Object.fromEntries(comps.map(id => [id, this.P(id).hold]));
    if (S.items.dog) { if (S.res.food > 0) S.res.food -= 1; else { this.drop('dog'); for (const id of comps) this.P(id).hold = Math.max(0, this.P(id).hold - 1); out.push(...this.say(H.dog.gone, this.about())); } }
    const spare = comps.filter(id => !S.book.includes(id)); const weakest = spare.length ? spare.reduce((a, b) => (this.P(b).hold < this.P(a).hold ? b : a)) : null; const beside = S.book.some(id => comps.includes(id)) ? weakest : null;
    const bad = S.monitor && this.P(S.monitor).hold <= 0; const near = loud + (S.vane === last ? 1 : 0); const wet = S.items.jar && loud && !taped ? weakest : null; const priest = this.pw('grief'); const kept = id => T.dose === id || T.cuffs === id || !!T.rope;
    if (S.grief === last && priest) out.push(...this.say(this.turn('grief', H.grief), this.about(priest)));
    if (loud && !S.candle && !taped) { // the storm calls, and two of them cannot stay in the car
      const digger = this.pw('dig'); if (digger && !kept(digger)) { this.P(digger).tired = true; out.push(...this.say(this.turn('out', H.dig.out), this.about(digger))); }
      const runner = this.pw('dark'); if (runner && !kept(runner) && !S.watch) { S.hours -= H.dark.hours; out.push(...this.say(this.turn('ran', H.dark.ran), this.about(runner))); }
    }
    for (const id of comps) {
      const p = this.P(id); let d = 0; const ears = taped && S.rider !== id ? 0 : 1;
      if (!S.candle) {
        d -= at(S.dest ? this.D.places.nightly : D.nightly) + near * ears * D.loud * (id === H.power.early ? 2 : 1);
        if (S.guards.length === 1 && S.guards[0] === id) d -= D.alone;
        if (p.tired && p.hunger >= 2) d -= D.worn;
        if (S.grief === last) d -= !priest ? D.grief : id === priest ? D.grief * 2 : 0;
        if (p.bond <= -1) d -= D.bad;
        if (S.rider === id) d -= D.outside;
        if (beside === id) d -= D.beside;
        if (p.flags.stormDrive === last) d -= D.drink;
        if (bad) d -= D.voice;
        if (wet === id) d -= D.jar;
        if (T.plank) d -= D.plank;
        if (T.wheel === id) d -= D.pills;
      }
      if (!T.out && (snug || ((warm || T.kept) && p.hunger <= 1))) d += D.warm;
      if (T.sat === id) d += H.watch.tended;
      if (p.bond >= 1) d += D.trust;
      if (p.flags.meal === last) d += D.meal;
      if (S.wear === id) d += D.coat;
      d = Math.max(D.most, Math.min(1, d)); if (S.book.includes(id) || T.dose === id || p.flags.joined === last) d = Math.max(0, d); // two names in the book, and the first night of somebody you let in
      p.hold = Math.max(was[id] >= 2 ? 1 : 0, Math.min(H.max, p.hold + d)); // nobody is gone without one evening to notice it
      if (T.dose === id || T.wheel === id) p.tired = true;
    }
    if (T.heat && !S.alarm && !T.rope) for (const id of this.everyone()) if (!S.guards.includes(id) && T.dose !== id && T.wheel !== id) this.P(id).tired = false;
    if (T.rope) for (const id of this.everyone()) this.P(id).tired = true;
    for (const id of S.behind.slice()) {
      const p = this.P(id); if (p.flags.putOut === last) continue; const mine = S.monitor === id;
      if (S.day === 2 && this.left.includes(id) && !S.gave.blankets && this.snow() < H.left.freeze) { S.frozen.push(id); S.behind = S.behind.filter(x => x !== id); if (S.heard === id) S.heard = null; if (mine) { S.monitor = null; out.push(...this.say(H.monitor.quiet, this.about())); this.drop('monitor'); } continue; }
      const d = at(H.left.nightly) + loud * (mine && taped ? 0 : 1) + (S.gave.told === 'lie' && this.left.includes(id) && S.day >= H.left.lieDay ? 1 : 0) - (mine ? 1 : 0);
      p.hold = Math.max(0, Math.min(H.max, T.talk ? p.hold + 1 : p.hold - Math.max(0, d)));
      if (mine) out.push(...this.say(this.turn(p.hold >= 3 ? 'well' : p.hold >= 1 ? 'low' : 'gone', H.monitor[p.hold >= 3 ? 'well' : p.hold >= 1 ? 'low' : 'gone']), { ...this.about(), left: id }));
    }
    const heard = comps.filter(id => (S.gave.heard || []).includes(id)); // only somebody who was in the car when you said it
    if (S.gave.told === 'lie' && S.day === H.left.lieDay && heard.length && S.behind.some(id => this.left.includes(id))) { const x = heard[Math.floor(this.snow() * heard.length)]; out.push(...this.say(H.left.lieLater, this.about(x))); S.morale = Math.max(this.D.config.morale.min, S.morale - 1); }
    if (S.rider && !comps.includes(S.rider)) S.rider = null;
    if (!S.items.sled || comps.length <= S.car.seats) S.rider = null;
    else if (!S.rider) { S.rider = this.resolve('lowBond', {})[0]; out.push(...this.say(this.turn('sled', H.sled.text), this.about(S.rider))); }
    if (S.wear && !comps.includes(S.wear)) this.drop('coat'); // gone, and the coat with them
    S.candle = false; S.tonight = {}; return out;
  }
  // what you hear at camp: the same order every time, first the tune, then the slow words, then the cold that is not there
  holdSigns() {
    const S = this.S; const H = this.H; const out = []; let n = 0; const early = this.pw('early'); const comps = this.comps().slice().sort((a, b) => this.P(a).hold - this.P(b).hold);
    if (S.items.dog && comps.some(id => this.P(id).hold <= 1 || S.wear === id)) out.push(...this.say(this.turn('bark', H.dog.bark), this.about()));
    const rings = comps.filter(id => this.P(id).hold <= 1).length; if (S.items.jar && rings) out.push(...this.say(H.jar[Math.min(rings, H.jar.length) - 1], this.about())); // how many, and never who
    if (S.items.globe) { // tomorrow's weather, and somebody hums who has nothing wrong with them
      if (!S.nextWeather) { let t = this.D.config.weather.reduce((a, w) => a + w.w, 0) * this.snow(); S.nextWeather = (this.D.config.weather.find(w => (t -= w.w) < 0) || this.D.config.weather[0]).id; }
      out.push(...this.say(H.globe[S.nextWeather], this.about())); const fine = comps.filter(id => this.P(id).hold > 2); if (fine.length) out.push(...this.say(this.turn('hum', H.globe.hum), this.about(fine[Math.floor(this.snow() * fine.length)])));
    }
    const next = comps.find(id => id !== early); if (early && next && this.P(next).hold <= 3 && !S.book.includes(next)) out.push(...this.say(this.turn('early', H.early), { ...this.about(next), other: early }));
    const here = [];
    for (const id of comps) {
      const h = this.P(id).hold; if (h > 2 || n >= H.signsPerNight) continue;
      const all = H.signs[h]; const fresh = all.map((t, i) => i).filter(i => !here.includes(h + '_' + i)); const unsaid = fresh.filter(i => !S.signs.includes(h + '_' + i)); const free = unsaid.length ? unsaid : fresh; if (!free.length) continue; // never the same words from two people on one screen
      const i = free[Math.floor(this.snow() * free.length)]; here.push(h + '_' + i); S.signs.push(h + '_' + i); n += 1; out.push(...this.say(all[i], this.about(id)));
    }
    return out;
  }
  // ---------- somebody gets up in the night
  walker() { const S = this.S; if (!this.H.on || S.candle) return null; return this.comps().find(id => this.P(id).hold <= 0 && !S.book.includes(id) && S.tonight.dose !== id && S.tonight.cuffs !== id) || null; }
  // reached: how you got to them on your own watch, 'back' in good time or 'late'. dozed: you sat still and may have missed it
  walkOff(id, lead, then, reached, dozed) {
    const S = this.S; const W = this.H.walk; const awake = S.guards.some(x => x !== id && this.P(x).awake) && !(dozed && this.snow() < this.H.watch.doze);
    if (!reached && !awake && !S.items.dog && !S.tonight.rope && this.snow() < W.missed) { this.lose(id, []); return this.cont({ title: this.fmt(W.title, { actor: id }), stage: 'campfire', cine: 'vignette', paras: [...lead, ...this.say(W.missedText, this.about(id))] }, then); }
    // what would bring them back is one of these; the others are what somebody else would come back for
    let say = []; const mine = this.comp(id).matters;
    if (mine) {
      const rest = this.D.companions.filter(c => c.matters && c.id !== id).map(c => c.id); say = [id];
      while (say.length < 3 && rest.length) say.push(rest.splice(Math.floor(this.snow() * rest.length), 1)[0]);
      for (let i = say.length - 1; i > 0; i--) { const j = Math.floor(this.snow() * (i + 1)); [say[i], say[j]] = [say[j], say[i]]; }
    }
    const tries = W.tries + (reached === 'back' ? 1 : reached === 'late' ? -1 : 0); S.walk = { id, say, tries, left: tries }; this.walkScreen([...lead, ...this.say(reached === 'late' ? this.H.watch.late : W.text, this.about(id))], then);
  }
  lose(id, notes) { const S = this.S; this.gone(id, this.fmt(this.H.walk.line, { actor: id }), notes); S.walked.push(id); S.lost = { id, day: S.day }; S.morale = Math.max(this.D.config.morale.min, S.morale - 1); }
  walkScreen(paras, then) {
    const S = this.S; const W = this.H.walk; const w = S.walk; const id = w.id; const p = this.P(id); const choices = [];
    for (const x of w.say) choices.push({ id: 'say_' + x, label: this.comp(x).matters.label, hint: x === id && p.flags.knows ? this.fmt(W.told, { actor: id }) : '' });
    if (!this.comp(id).matters) choices.push({ id: 'name', label: this.fmt(W.name, { actor: id }), hint: 'It only helps if they trust you.' });
    if (S.items.bell) choices.push({ id: 'bell', label: this.fmt(W.bell.label, { vars: { n: S.uses.bell } }), hint: W.bell.hint });
    choices.push({ id: 'grab', label: W.grab.label, hint: W.grab.hint }, { id: 'let', label: W.let.label });
    this.show({ type: 'scene', title: this.fmt(W.title, { actor: id }), stage: 'campfire', cine: 'scene', paras, choices }, ch => {
      const about = this.about(id); const end = (lines, notes) => { S.walk = null; this.cont({ title: this.fmt(W.title, { actor: id }), stage: 'campfire', cine: 'scene', paras: lines, ...(notes && notes.length ? { notes } : {}) }, then); };
      const back = (hold, bond, lines) => { p.hold = hold; p.tired = true; p.tiredNight = true; S.woken += 1; end(lines, this.applyFx([{ op: 'bond', who: 'actor', n: bond }], { actor: id })); };
      if (ch === 'let') { const n = []; this.lose(id, n); return end(this.say(W.let.text, about), n); }
      if (ch === 'bell') { S.flags.marked = true; this.applyFx([{ op: 'use', item: 'bell' }], {}); return back(2, 0, this.say(W.bell.text, about)); }
      if (ch === 'grab') { if (this.snow() < (S.tonight.rope ? 1 : W.grab.chance)) return back(1, -1, this.say(W.grab.text, about)); const n = []; this.lose(id, n); return end(this.say(W.grab.lost, about), n); }
      if (ch === 'name' ? p.bond >= 1 || this.snow() < W.nameChance : ch === 'say_' + id && (p.bond >= 0 || this.snow() < W.doubt)) return back(3, 1, this.say(ch === 'name' ? W.nameBack : this.comp(id).matters.back, { ...about, own: id }));
      w.left -= 1; if (ch !== 'say_' + id) w.say = w.say.filter(x => 'say_' + x !== ch); const lines = this.say((ch === 'say_' + id || ch === 'name' ? W.notYou : W.wrong)[Math.min(w.tries - w.left, W.wrong.length) - 1], about);
      if (w.left > 0) return this.walkScreen(lines, then);
      const n = []; this.lose(id, n); end([...lines, ...this.say(W.lost, about)], n);
    });
  }
  // ---------- your own watch, on foot (config.json, hold.watch). What you do there comes back as numbers: how well the camp was kept warm (0 to 100),
  // whom you sat with, whether whoever got up was reached (found: 'back', 'late', 'lost' if you went after them, '' if you never saw it; for somebody who only strays 'back' or ''), and whether you froze.
  // Sitting still (skip) is the night as it was before there was a watch to play, except that you may doze off.
  nightWatch(lead, next) {
    const S = this.S; const W = this.H.watch; const T = S.tonight; const comps = this.comps();
    if (!this.H.on || !W.on || !comps.length || T.rope || !S.guards.includes('player') || !this.P('player').awake) return next(lead);
    const up = this.walker(); const low = comps.filter(id => this.P(id).hold <= 2).sort((a, b) => this.P(a).hold - this.P(b).hold);
    const roams = low.find(id => !S.book.includes(id) && T.dose !== id && T.cuffs !== id && !S.guards.includes(id));
    const stray = !up && !S.candle && roams && this.snow() < W.stray ? roams : null; const helper = S.guards.find(id => id !== 'player' && id !== up && this.P(id).awake) || null;
    const mode = T.fix || T.heat ? 'none' : S.camp === 'car_heater' ? 'pipe' : S.camp === 'car' ? 'none' : 'fire'; const seed = Math.floor(this.snow() * 1e6);
    const watch = { mode, up: up || stray, stray: !!stray, helper, low, sleepers: comps.filter(id => id !== helper), wind: this.stormy() ? 2 : S.weather === 'clear' ? 0 : 1, dog: !!S.items.dog, seed };
    this.show({ type: 'watch', title: `Night ${S.day}: your watch`, stage: 'campfire', paras: [...lead, ...this.say(this.turn('watch', W.intro), this.about())], watch,
      choices: [{ id: 'go', label: W.go, hint: W.goHint }, { id: 'sit', label: W.sit, hint: W.sitHint }] }, input => {
      if (input.skip) return next([], null, true);
      const out = []; const notes = []; const you = this.P('player'); const min = this.D.config.morale.min; const found = watch.up ? input.found || '' : '';
      const here = this.about(watch.up); const alone = here.other ? '' : 'Alone'; // whoever is out there says nothing about the camp
      if (low.includes(input.sat) && !(input.sat === up && found !== 'back')) { T.sat = input.sat; out.push(...this.say(this.turn('sat', W.sat), this.about(input.sat))); }
      if (mode !== 'none' && input.fire < W.fireLow) { T.out = 1; S.morale = Math.max(min, S.morale - 1); out.push(...this.say(W.out[mode + alone], here)); }
      else if (mode === 'fire' && input.fire >= W.fireGood) T.kept = 1;
      if (input.froze) { you.tired = true; you.tiredNight = true; if (you.health < 1) { you.health = 1; you.kind = 'sick'; } out.push(...this.say(W['froze' + alone], here)); }
      if (up && found !== 'back' && found !== 'late') { // somebody else will say whose watch it was
        this.lose(up, notes); const far = this.resolve('lowBond', {})[0]; if (far) notes.push(...this.applyFx([{ op: 'bond', who: 'other', n: -1 }], { other: far }));
        return this.cont({ title: this.fmt(this.H.walk.title, { actor: up }), stage: 'campfire', cine: 'vignette', paras: [...out, ...this.say(found === 'lost' ? W.lost : W.unseen, { ...this.about(up), other: far })], notes }, () => next([], 'lost'));
      }
      if (stray) {
        const p = this.P(stray); if (found === 'back') { p.hold = Math.min(this.H.max, p.hold + 1); out.push(...this.say(this.turn('strayBack', W.strayBack), this.about(stray))); }
        else { p.hold = Math.max(1, p.hold - 1); p.tired = true; p.tiredNight = true; out.push(...this.say(this.turn('strayGone', W.strayGone), this.about(stray))); }
      }
      return next(out, up ? found : null);
    });
  }
  // ---------- going back for somebody: a tracker finds anybody, the baby monitor tells you where one of them is
  fetchable(choices) {
    const S = this.S; const F = this.H.fetch; if (S.fetched === S.day || S.day < 2 || S.stayed || this.comps().length >= this.seatsIn()) return; const can = this.canReturn();
    const ids = this.pw('track') || S.album === S.day ? can : can.filter(id => id === S.monitor);
    for (const id of ids.slice(0, 2)) choices.push({ id: 'fetch_' + id, label: `Go back for ${this.P(id).short}: ${F.fuel} fuel${this.clockOn() ? ', ' + this.hoursText(F.hours) : ''}`, hint: S.monitor === id ? F.heard : S.album === S.day ? F.seen : F.tracks, ...(S.res.fuel < F.fuel ? { locked: true } : {}) });
  }
  fetch(id) {
    const S = this.S; const F = this.H.fetch; S.fetched = S.day; S.res.fuel -= F.fuel; S.hours -= F.hours; S.heard = id;
    if (S.monitor !== id && S.album !== S.day) { const p = this.P(this.H.power.track); p.tired = true; p.tiredNight = true; }
    this.runEvent(this.event('x_found'), {}, () => (S.over ? this.endFail() : this.road([])), []);
  }
  // ---------- 1911: some days there is an old road, with one of Cora Dahl's pages at the end of it (names1911.json, events_1911.json).
  // The pages come in order, one a day at the most, and stay with the profile when the run is over
  pagesKnown() { return this.D.names1911.pages.map(p => p.id).filter(id => this.known.includes(id) || this.S.pages.includes(id)); }
  oldRoad(choices) {
    const S = this.S; const N = this.D.names1911; const n = this.pagesKnown().length;
    if (!N.on || n === N.pages.length || S.pageDay === S.day || !S.pageDays.includes(S.day)) return;
    choices.push({ id: 'old_road', label: `${N.label}: ${N.fuel} fuel${this.clockOn() ? ', ' + this.hoursText(N.hours) : ''}`, hint: n ? N.more : N.first, ...(S.res.fuel < N.fuel ? { locked: true } : {}) });
  }
  takeOldRoad() {
    const S = this.S; const N = this.D.names1911; const known = this.pagesKnown(); S.pageDay = S.day; S.res.fuel -= N.fuel; S.hours -= N.hours;
    this.runEvent(this.event(N.pages.find(p => !known.includes(p.id)).event), {}, () => (S.over ? this.endFail() : this.road([])), []);
  }
  // ---------- something about the place itself, now and then, before anybody starts to search it
  twist(ids) {
    const S = this.S; const live = ids.filter(id => id === 'player' || S.party.includes(id)); if (!this.H.on || !live.length || this.snow() >= this.H.twist) return this.scavenge(ids);
    const ev = this.drawEvent('twist'); if (!ev) return this.scavenge(ids);
    this.runEvent(ev, { scav: live }, () => (S.over ? this.endFail() : this.scavenge(ids)), []);
  }
  // the last page: what became of everybody you left, lost or put out. `there`: somebody was at the harbor to see it
  holdTruth(ledger, there, aboard) {
    const S = this.S; const E = this.H.end; const add = (id, line) => { const e = ledger.find(l => l.name === this.P(id).name); if (e) e.line += ' ' + line; else ledger.push({ name: this.P(id).name, line }); };
    for (const id of S.frozen) { add(id, E.frozen); if (S.gave.kept) add(id, E.kept); }
    for (const id of S.doubted) if (this.P(id).flags.putHold !== undefined && !S.party.includes(id)) add(id, this.P(id).flags.putHold > 0 ? E.wronged : E.right);
    if (there) for (const id of S.behind) add(id, this.P(id).hold > 0 ? E.ferry : E.ice);
    if (there) for (const id of S.walked) add(id, E.ice);
    if (aboard && S.oneOver && !ledger.some(l => l.name === this.P(S.oneOver).name)) add(S.oneOver, E.aboard);
    if (aboard) for (const id of this.comps()) if (id !== S.oneOver && this.isOver(id)) add(id, E.aboard);
    return ledger;
  }
  // the Sleeper has them, and they are in your car
  isOver(id) { return id === this.S.oneOver || (!!this.H.on && this.P(id).hold <= 0); }

  // ---------- one over ----------
  // is whoever you left still themselves? Drawn once for each of them, the first time you hear or meet them
  returnOdds(id) {
    const S = this.S; const O = this.D.config.over; const p = this.P(id); if (this.H.on || p.flags.drawn) return;
    p.flags.drawn = 1;
    if (!S.oneOver && this.snow() < (p.flags.putOut ? O.returnedPutOut : O.returned)) S.leftOver = id;
  }
  overAboard() { return !!this.S.oneOver && this.S.party.includes(this.S.oneOver); }
  // once everybody is in the car: is one of them not who they were?
  chooseOver() {
    const S = this.S; const comps = this.comps(); S.boarded = comps.length > 0; if (this.H.on) return;
    if (comps.length && this.snow() < this.D.config.over.chance) { S.oneOver = comps[Math.floor(this.snow() * comps.length)]; S.overWhere = 'opening'; }
  }
  // each evening somebody may say something that is not quite right. One who is over does it often, a person now and then
  signs() {
    const S = this.S; const O = this.D.config.over; const out = []; let n = 0;
    if (S.signDay === S.day) return out;
    S.signDay = S.day; if (this.H.on) return this.holdSigns();
    for (const id of this.comps()) {
      const p = this.P(id); const chance = (p.flags.asked ? O.asked : O)[id === S.oneOver ? 'sign' : 'humanSign']; // somebody you asked watches what they say, if they can
      if (this.snow() >= chance || n >= O.signsPerNight) continue;
      const free = O.signs.filter(s => !S.signs.includes(s.id) && !(s.not || []).includes(id) && !(s.slept && (S.day < 2 || this.P(s.slept === 'you' ? 'player' : id).flags.watchedOn === S.day - 1)) && !((s.slept || s.knew) && p.flags.met === S.day) && !(s.ate && p.flags.ateOn !== S.day) && (!s.only || s.only.includes(id))).flatMap(s => Array(s.w || 1).fill(s)); // in the hat once for every point of weight
      const fresh = free.filter(s => !p.flags['sign_' + s.group]); const pool = fresh.length ? fresh : free;
      if (!pool.length) continue;
      const s = pool[Math.floor(this.snow() * pool.length)];
      S.signs.push(s.id); p.flags['sign_' + s.group] = 1; p.flags.signs = (p.flags.signs || 0) + 1; n += 1;
      out.push(...this.say(s.text, this.about(id)));
    }
    return out;
  }
  // the last rows of the last page: whoever you doubted for nothing, and the one who was over, with where it happened. The only proof there is
  // the people you helped on the road who can still come
  helped() { return this.D.ending.helpers.filter(h => this.S.flags[h.flag]); }
  arrivals() {
    const L = this.D.ending.lights; const some = (list, n) => list.slice(0, n).map((h, i) => list[(this.seed + i) % list.length]); // a few of them, others in another run
    const later = (this.S.dest || 'port') === 'port' ? this.event('x_narrows').answers.map(a => a.mark) : []; // they are waiting at the last bridge: not here as well
    const here = list => list.filter(p => this.S.flags[p.flag] && !later.includes(p.flag) && this.test(p.if, {}));
    const come = [...some(here(this.D.ending.helpers), L.helped).map(h => h.brings), ...some(here(L.people), L.wronged).map(p => p.says)];
    return come.length ? [L.known, ...come] : L.nobody;
  }
  outs() { return this.D.companions.filter(c => this.S.doubted.includes(c.id) || this.P(c.id).flags.putOut).length; }
  // whoever you took aside at some point, kept, and who trusts you, the closest first
  kept() { return this.comps().filter(id => this.P(id).flags.aside && this.P(id).bond >= 1).sort((a, b) => this.P(b).bond - this.P(a).bond); }
  // whoever of these is really there to answer: not somebody the Sleeper has
  clear(ctx) { return this.H.on ? { ...ctx, other: this.comps().find(id => id !== ctx.actor && !this.isOver(id)) || null } : ctx; }
  // a real person who was put out or named, and never taken back
  wronged() { const S = this.S; return S.doubted.filter(id => (this.H.on ? this.P(id).hold > 0 && this.P(id).flags.putHold !== 0 : id !== S.oneOver)); }
  truth(ledger, there, aboard = there) {
    if (this.H.on) return this.holdTruth(ledger, there, aboard);
    const S = this.S; const O = this.D.ending.over;
    for (const id of S.doubted) if (id !== S.oneOver) ledger.push({ name: this.P(id).name, line: this.fmt(O.real, { actor: id }) });
    const over = S.oneOver || S.leftOver; // or somebody who came back like that and was turned away
    if (!over) { if (S.boarded) ledger.push({ name: O.count, line: O.nobody }); return ledger; }
    ledger.push({ name: this.P(over).name, line: over === S.leftOver ? O.left : O.found[this.guest && over === this.guest.id ? this.guest.from : this.D.opening.id] });
    return ledger;
  }

  // somebody you met just now: nothing to forgive. They may already not be who they were
  welcome(id, notes) {
    const S = this.S; const p = this.P(id); S.party.push(id); p.flags.joined = S.day; p.tired = true; p.tiredNight = true; S.boarded = true;
    if (!this.H.on && !S.oneOver && !S.leftOver && this.snow() < this.D.config.guest.over) { S.oneOver = id; S.overWhere = 'road'; }
    if (notes) notes.push(`${p.short} is in the car`);
  }
  join(id, notes) {
    const S = this.S; const p = this.P(id); if (S.party.includes(id)) return;
    if (p.flags.met === S.day && !S.ledger.some(l => l.name === p.name)) return this.welcome(id, notes);
    S.party.push(id); S.behind = S.behind.filter(x => x !== id); S.ledger = S.ledger.filter(l => l.name !== p.name);
    p.flags.joined = S.day; p.bond = -1; p.hunger = 3; p.tired = true; p.tiredNight = true;
    if (S.monitor === id) S.monitor = null;
    S.doubted = S.doubted.filter(x => x !== id);
    if (id === S.leftOver) { S.oneOver = id; S.overWhere = 'left'; }
    if (notes) notes.push(`${p.short} is off the ledger`);
  }

  // ================= OPENING =================
  opening() {
    const o = this.D.opening;
    this.cont({ title: o.title, stage: o.stage, cine: 'scene', paras: this.say(o.cinematic) }, this.openSurvivors, o.firstClick);
  }
  openSurvivors() {
    const o = this.D.opening;
    const paras = [...this.say(o.survivors.intro), ...this.D.crew.flatMap(c => this.say(c.look, { actor: c.id, own: c.id })), ...this.say(o.survivors.after)];
    this.cont({ title: o.survivors.title || "Who's alive", stage: o.stage, cine: 'scene', paras }, o.dilemma ? this.openDilemma : this.openCar, o.survivors.next || 'Go down to it');
  }
  openCars() { const o = this.D.opening; return o.cars || this.D.config.cars; }
  takeCar(car) {
    const S = this.S; S.car = car; S.res.fuel += car.fuel;
    for (const it of car.items) S.items[it] = true;
  }
  // The opening's signature choice, on a clock. It is made before the car is loaded and can pick the car,
  // free or lose people, give or cost salvage actions, and throw away the random load.
  openDilemma() {
    const d = this.D.opening.dilemma;
    const choices = d.choices.map(x => ({ id: x.id, label: x.label, ...(x.hint ? { hint: x.hint } : {}) }));
    this.show({ type: 'scene', title: d.title, stage: this.D.opening.stage, cine: 'scene', paras: this.say(d.text), choices }, id => {
      const x = d.choices.find(q => q.id === id); const sv = this.salv;
      this.takeCar(x.car ? this.openCars().find(c => c.id === x.car) : this.pick(this.openCars()));
      sv.freed.push(...(x.frees || [])); sv.lost = x.lost || []; sv.bonus = x.actions || 0;
      if (x.load === false) sv.load = false;
      for (const l of sv.lost) { const c = this.D.crew.find(q => q.id === l.id); this.S.ledger.push({ name: c.name, line: l.line }); }
      const notes = this.applyFx(x.fx, {});
      this.cont({ title: d.title, stage: this.D.opening.stage, cine: x.cine || 'vignette', paras: this.say(x.text), notes }, this.openCar);
    });
  }
  openCar() {
    const S = this.S; const o = this.D.opening; const sv = this.salv;
    if (!S.car) this.takeCar(this.pick(this.openCars()));
    const paras = this.say(o.carReveal); let notes = [];
    if (o.loads && sv.load) { const l = this.pick(o.loads); paras.push(...this.say(l.text)); notes = this.applyFx(l.fx, {}); }
    if (this.H.on) { const it = this.drawFind(); if (it) { paras.push(...this.say(this.cfg('items', it).found)); notes = [...notes, ...this.applyFx([{ op: 'item', item: it }], {})]; } } // everybody starts with one strange thing
    paras.push(...this.say(o.salvage.intro));
    sv.total = o.salvage.actions + sv.bonus; sv.left = sv.total;
    this.cont({ title: 'The car', stage: o.stage, paras, ...(notes.length ? { notes } : {}) }, () => this.openSalvage([]));
  }
  openSalvage(paras) {
    const o = this.D.opening.salvage; const sv = this.salv; const stage = this.D.opening.stage;
    const title = o.title || 'Salvage';
    const spent = sv.total - sv.left;
    if (!sv.lurched && spent >= o.lurchAfter && sv.left === 1) { sv.lurched = true; paras = [...paras, ...this.say(o.lurch)]; }
    const opts = o.options.filter(x => !sv.done.includes(x.id) && x.cost <= sv.left && !sv.lost.some(l => l.id === x.frees));
    if (!opts.length) return this.cont({ title, stage, paras: [...paras, ...(o.timeUp ? this.say(o.timeUp) : this.line('salvageOver'))] }, this.openBoarding, 'Get to the car');
    const choices = opts.map(x => ({ id: x.id, label: `${x.label} (${x.cost} ${x.cost > 1 ? 'actions' : 'action'})` }));
    choices.push({ id: 'done', label: 'Enough. Get to the car.' });
    this.show({ type: 'scene', title, stage, paras: [...paras, ...this.line(sv.left > 1 ? 'salvageTime' : 'salvageTimeOne', { vars: { n: sv.left } })], choices }, id => {
      if (id === 'done') return this.openBoarding();
      const x = o.options.find(q => q.id === id); sv.left -= x.cost; sv.done.push(id);
      if (x.frees) sv.freed.push(x.frees);
      const notes = this.applyFx(x.fx, {});
      this.openSalvage([...this.say(x.text), ...(notes.length ? ['[' + notes.join(' · ') + ']'] : [])]);
    });
  }
  openBoarding() {
    const S = this.S;
    this.left = [];
    const queue = []; const pinned = [];
    for (const c of this.D.crew) {
      if (this.salv.lost.some(l => l.id === c.id)) continue;
      if (c.needsFreed && !this.salv.freed.includes(c.id)) { S.ledger.push({ name: c.name, line: c.ledgerPinned }); pinned.push(...this.say(c.pinned)); }
      else queue.push(c.id);
    }
    this.queue = this.shuffle(queue);
    const board = () => this.boardNext(this.say(this.D.opening.boarding.intro));
    // the last words of whoever is still trapped get a screen of their own
    if (!pinned.length) return board();
    this.cont({ title: 'No time', stage: this.D.opening.stage, cine: 'scene', paras: pinned }, board);
  }
  boardNext(paras) {
    const S = this.S; const b = this.D.opening.boarding;
    const comp = id => this.D.crew.find(c => c.id === id);
    if (!this.queue.length || S.party.length >= this.seatsIn()) {
      if (this.queue.length) paras = [...paras, ...this.say(b.full)];
      this.left.push(...this.queue); this.queue = [];
      if (!paras.length) return this.openLeave(); // nothing left to say here
      return this.cont({ title: 'Who comes', stage: this.D.opening.stage, paras }, this.openLeave, this.H.on && this.left.length ? 'Continue' : 'Drive');
    }
    const id = this.queue.shift(); const c = comp(id);
    const seats = this.seatsIn() - S.party.length;
    const info = this.line(this.queue.length ? 'seatsLeft' : 'seatsLeftLast', { names: this.names(this.queue), vars: { n: seats, waiting: b.waiting || 'Still on the slope' } });
    const clash = S.party.find(x => (c.refuses || []).includes(x) || (comp(x).refuses || []).includes(id));
    const screen = { type: 'scene', title: c.name, stage: this.D.opening.stage, paras: [...paras, ...this.say(c.ask, { actor: id, own: id })] };
    if (!clash) screen.paras.push(...info);
    if (clash) {
      const hot = (c.refuses || []).length ? c : comp(clash);
      screen.paras.push(...this.say(hot.refuseText), ...info);
      const tctx = { inside: this.P(clash).short, outside: c.short };
      screen.choices = [{ id: 'keep', label: this.fmt(b.swapKeep, tctx) }, { id: 'swap', label: this.fmt(b.swapOut, tctx) }];
      return this.show(screen, ch => {
        if (ch === 'swap') { S.party = S.party.filter(x => x !== clash); this.left.push(clash); return this.boardNext([...this.refused(clash), ...this.seat(id)]); }
        this.left.push(id);
        this.boardNext(this.refused(id));
      });
    }
    if (c.hasCase) {
      screen.choices = [{ id: 'take', label: b.caseChoice.take }, { id: 'leave', label: b.caseChoice.leave }, { id: 'refuse', label: b.caseChoice.refuse }];
      return this.show(screen, ch => {
        if (ch === 'refuse') { this.left.push(id); return this.boardNext(this.refused(id)); }
        this.seat(id);
        if (ch === 'take') { S.items.case = true; S.flags.case = true; return this.boardNext(this.say(b.caseChoice.takeText)); }
        S.flags.caseLeft = true; this.P(id).bond -= 1; this.boardNext(this.say(b.caseChoice.leaveText));
      });
    }
    screen.choices = [{ id: 'board', label: b.board }, { id: 'refuse', label: b.refuse }];
    this.show(screen, ch => { if (ch === 'board') return this.boardNext(this.seat(id)); this.left.push(id); this.boardNext(this.refused(id)); });
  }
  // what somebody says when you tell them there is no room; other is the first one who got in
  refused(id) { const c = this.D.crew.find(x => x.id === id); return c.refused ? this.say(c.refused, { actor: id, own: id, other: this.S.party[0] || null }) : []; }
  // somebody gets in: some of them bring trouble with them (a fever, an old grudge)
  seat(id) {
    this.S.party.push(id);
    const c = this.D.crew.find(x => x.id === id);
    if (!c.boardFx) return [];
    const notes = this.applyFx(c.boardFx, { actor: id });
    return [...this.say(c.boardText, { actor: id, own: id }), ...(notes.length ? ['[' + notes.join(' · ') + ']'] : [])];
  }
  openLastLook() {
    const S = this.S; const l = this.D.opening.lastLook;
    for (const id of this.left) { const c = this.D.crew.find(x => x.id === id); S.ledger.push({ name: c.name, line: c.ledgerLeft }); }
    S.behind = this.left.slice();
    const names = this.names(this.left);
    const text = !this.left.length ? l.noone : (S.party.length ? l.someone : l.alone);
    this.cont({ title: 'The last look', stage: this.D.opening.stage, cine: 'scene', paras: this.say(text, { names }) }, () => { S.day = 1; this.chooseOver(); this.dawn(); });
  }

  // ================= DAWN =================
  dawn() {
    const S = this.S; const c = this.D.config; const R = c.rules; const report = [];
    S.phase = 'dawn'; const said = {}; let dead = 0; // the first death of a morning is a scene; the others are a few words
    if (S.day > 1) {
      // 1. starvation
      for (const id of this.everyone()) {
        const p = this.P(id);
        if (p.hunger >= c.rations.deathAt) {
          if (id === 'player') {
            const kind = S.fed ? null : this.comps().filter(x => this.P(x).bond >= 0 && this.P(x).hunger + 2 < c.rations.deathAt)[0]; // once: whoever still likes you gives you theirs
            if (!kind) { S.over = 'starved'; return this.endFail(); }
            S.fed = true; p.hunger = c.rations.weakAt - 1; this.P(kind).hunger += 2; report.push(...this.line('fed', this.about(kind))); continue;
          }
          report.push(...this.line(dead++ ? 'alsoDead' : 'starved', this.about(id)));
          this.kill(id, `${S.res.water > 0 ? 'Starved' : 'Died of thirst'} at ${this.placeName()}, day ${S.day}.` + (p.flags.fedLess ? ' Others ate that morning.' : ''));
        }
      }
      // 2. untreated injuries and sickness get worse (not after a night of real rest)
      if (!S.restNight) {
        const hurt = this.everyone().filter(id => this.P(id).health >= 1).sort((a, b) => this.P(b).health - this.P(a).health);
        const medic = this.hasSkill('medic');
        let saved = medic ? hurt.find(id => id !== medic) : null;
        for (const id of hurt) {
          const p = this.P(id);
          if (id === saved) { report.push(...(said[id] = this.say(id === 'player' ? R.medicNight.textPlayer : R.medicNight.text, this.about(id)))); continue; }
          p.health += 1;
          if (p.health >= 3) {
            if (id === 'player') { S.over = 'killed'; return this.endFail(); }
            report.push(...this.line(dead++ ? 'alsoDead' : p.kind === 'sick' ? 'diedFever' : 'diedWound', this.about(id)));
            if (p.kind === 'sick') S.fever += 1;
            this.kill(id, `Died of ${p.kind === 'sick' ? 'fever' : 'an untreated wound'} at ${this.placeName()}, day ${S.day}.`);
          } else report.push(...(said[id] = this.line(id === 'player' ? 'worseYou' : 'worse', this.about(id))));
        }
      }
      // 3. tiredness: cleared by sleep, kept by anyone who stood watch or lost the night
      for (const id of this.everyone()) { const p = this.P(id); p.tired = p.tiredNight || S.alarm || S.guards.includes(id); p.tiredNight = false; p.awake = false; }
      // 4. mutiny, then desertion
      if (this.mutinous()) {
        // never without a warning, and a whole day to do something about it
        if (S.mutinyDay && S.day > S.mutinyDay) { S.over = 'abandoned'; return this.endFail(); }
        if (!S.mutinyDay) { S.mutinyDay = S.day; report.push(...this.say(R.mutinyWarning, this.about())); }
      }
      if (S.morale <= c.morale.desertAt) {
        const id = this.resolve('lowBond', {})[0];
        if (id && !S.book.includes(id) && this.P(id).bond <= c.bond.desertAt) {
          const p = this.P(id);
          for (const l of said[id] || []) report.splice(report.indexOf(l), 1); // nobody is worse this morning and gone in the next line
          report.push(...this.say(R.desertion.text, this.about(id)));
          this.gone(id, this.fmt(R.desertion.line, {}));
          S.res.food = Math.max(0, S.res.food - 2); S.res.water = Math.max(0, S.res.water - 1);
        }
      }
    }
    if (S.day > 1 && this.H.on) report.push(...this.holdDawn());
    S.guards = []; S.watch = 0; S.restNight = false; S.camp = null; delete S.flags.hosted; S.lastStopEvent = null; S.sideN = 0; S.alarm = false; S.ahead = null; S.passed = false; S.looked = false;
    // 5. weather for the day
    S.weather = this.weighted(c.weather, w => w.w).id; if (S.nextWeather) { S.weather = S.nextWeather; S.nextWeather = null; } // the snow globe has shown it
    const after = said => { S.recentDead = []; if (S.over) return this.endFail(); S.day > c.days ? this.finalLeg(said) : this.morning(said); };
    // 6. the last resort
    if (S.recentDead.length && S.res.food === 0 && this.comps().length >= 1) {
      const dead = S.recentDead[S.recentDead.length - 1];
      return this.runEvent(this.event('x_last_resort'), { dead: dead.split(' ')[0], deadName: dead }, () => after([]), report); // the report was read before it
    }
    after(report);
  }

  // ================= MORNING =================
  status() {
    const S = this.S; const c = this.D.config;
    return this.everyone().map(id => {
      const p = this.P(id); const bits = [];
      if (p.health) bits.push(p.health === 2 ? 'critical' : (p.kind === 'sick' ? 'sick' : 'hurt'));
      if (p.hunger >= c.rations.weakAt) bits.push('weak with hunger'); else if (p.hunger >= 2) bits.push('hungry');
      if (p.tired) bits.push('worn out');
      return `${id === 'player' ? 'You' : p.short}: ${bits.join(', ') || 'fine'}`;
    }).join(' · ');
  }
  morning(report) {
    if (this.S.offer.length) return this.offerFind(() => this.morning(report));
    const S = this.S; const c = this.D.config; S.phase = 'morning';
    const w = this.cfg('weather', S.weather);
    const paras = [...report, ...this.line('weather', this.about(null, { what: w.label })), this.status()];
    const choices = [];
    if (S.res.med > 0) for (const id of this.everyone()) if (this.P(id).health >= 1) choices.push({ id: 'treat_' + id, label: `Treat ${id === 'player' ? 'yourself' : this.P(id).short} (1 medicine)` });
    const cost = this.hasSkill('mechanic') ? c.car.mechanicRepairScrap : c.car.repairScrap;
    if (S.carCond < c.car.maxCondition && S.res.scrap >= cost) choices.push({ id: 'repair', label: `Repair the car (${cost} scrap)` });
    if (this.H.on) this.finds('morning', choices);
    choices.push({ id: 'rations', label: 'Hand out the rations' });
    this.show({ type: 'scene', title: `Day ${S.day}: morning`, stage: 'car_interior', paras, choices }, id => {
      if (id === 'rations') return this.rations(null);
      if (this.useFind(id, p => this.morning(p))) return;
      if (id === 'repair') { S.res.scrap -= cost; S.carCond += 1; return this.morning(this.line('repaired', this.about())); }
      this.treat(id.slice(6)); this.morning([]);
    });
  }
  treat(id) {
    const S = this.S; const p = this.P(id); S.res.med -= 1;
    p.health = this.hasSkill('medic') ? 0 : p.health - 1;
    if (id !== 'player') p.bond = Math.min(this.D.config.bond.max, p.bond + 1);
  }
  rationCost(levels) {
    const c = this.D.config.rations; let food = 0, water = 0;
    for (const id of this.everyone()) {
      const l = c.levels.find(x => x.id === levels[id]); food += l.food; water += l.water;
      if (l.id !== 'none' && this.P(id).flaw === 'glutton') food += 1;
    }
    if (this.hasSkill('cook')) food = Math.max(0, food - 2);
    return { food, water };
  }
  // nobody starves without a warning on the morning it is decided
  starving() {
    const c = this.D.config.rations; const T = c.warn; const S = this.S; const out = []; const asked = {};
    for (const id of this.everyone()) {
      const h = this.P(id).hunger; const need = c.levels.filter(l => h + l.hunger < c.deathAt).pop();
      if (need.id === 'none') continue;
      // the first says it in full, whoever needs the same answers in a few words
      const n = asked[need.id] = (asked[need.id] || 0) + 1;
      out.push(...this.say(n > 1 ? T.too[Math.min(n - 2, T.too.length - 1)] : id === 'player' ? T[need.id + 'Player'] : T[need.id], this.about(id)));
    }
    // a share takes water as well as food
    if (S.res.food > 0 && S.res.water < this.everyone().length) out.push(...this.say(this.turn('waterShort', this.D.config.lines.waterShort), this.about()));
    return out;
  }
  rations(error) {
    const S = this.S; const c = this.D.config.rations;
    const people = this.everyone().map(id => ({ id, name: id === 'player' ? 'You' : this.P(id).short, hunger: this.P(id).hunger }));
    this.show({ type: 'ration', title: `Day ${S.day}: rations`, stage: 'car_interior', paras: [...this.say(c.notes, this.about()), ...this.starving(), ...(error || [])], people, levels: c.levels, stock: { food: S.res.food, water: S.res.water } }, levels => {
      const cost = this.rationCost(levels);
      if (cost.food > S.res.food || cost.water > S.res.water) return this.rations(this.line('tooMuch', this.about(null, { food: cost.food, water: cost.water, haveFood: S.res.food, haveWater: S.res.water })));
      S.res.food -= cost.food; S.res.water -= cost.water;
      const rank = l => c.levels.length - c.levels.findIndex(x => x.id === l);
      const ids = this.everyone(); const best = Math.max(...ids.map(id => rank(levels[id])));
      const notes = []; const less = [];
      for (const id of ids) {
        const p = this.P(id); const l = c.levels.find(x => x.id === levels[id]);
        p.hunger = Math.max(0, p.hunger + l.hunger + (this.H.on && id === this.H.power.meal && l.id === 'half' && ids.length > 2 ? 1 : 0)); if (l.id !== 'none') p.flags.ateOn = S.day; // she gives some of hers away, and does not say so
        if (id === 'player') continue;
        if (rank(l.id) < best) { p.bond = Math.max(this.D.config.bond.min, p.bond - 1); p.flags.fedLess = (p.flags.fedLess || 0) + 1; less.push(id); }
        if (l.id === 'none') p.flags.wentHungry = (p.flags.wentHungry || 0) + 1;
        if (p.flags.promised) {
          delete p.flags.promised;
          if (l.id === 'full') { p.flags.keptPromise = 1; p.bond = Math.min(this.D.config.bond.max, p.bond + 1); notes.push(...this.line('promiseKept', this.about(id))); }
          else { p.flags.brokenPromise = 1; p.bond = Math.max(this.D.config.bond.min, p.bond - 2); notes.push(...this.line('promiseBroken', this.about(id))); }
        }
      }
      if (this.H.on && this.pw('meal') && this.comps().length > 1 && levels.player !== 'none' && ids.every(id => levels[id] === levels.player)) { // the same for everybody, and hot
        for (const id of this.comps()) this.P(id).flags.meal = S.day;
        if (!S.mealSaid) { S.mealSaid = true; notes.push(...this.say(this.H.meal, this.about(this.H.power.meal))); }
      }
      if (less.length) notes.unshift(...(less.length > 1 ? this.say(this.turn('fedLessMore', this.D.config.lines.fedLessMore), this.about(less[0])) : this.line('fedLess', this.about(less[0])))); // one of them says it
      const comps = this.comps();
      if (comps.length && comps.every(id => rank(levels[id]) > rank(levels.player))) { S.morale = Math.min(this.D.config.morale.max, S.morale + 1); notes.push(...this.line('leastShare', this.about())); }
      if (this.hasSkill('cook') && cost.food > 0) notes.push(...this.say(this.turn('cook', this.D.config.rules.cook.text), this.about(this.hasSkill('cook'))));
      this.road(notes);
    });
  }

  // ================= ROAD =================
  legCost(n) {
    const S = this.S; const c = this.D.config; const w = this.cfg('weather', S.weather);
    return n.fuel + S.car.fuelMod + (this.proof() ? 0 : w.fuel) + (S.carCond <= c.car.limpAt ? c.car.limpFuel : 0);
  }
  // ---------- hours until the harbor freezes (config.json, clock) and stops you see before you know what they are (unknown)
  placeName() { return (this.S.passed && !this.S.side ? 'the roadside past ' : '') + this.node().name; }
  legHours(n) { const c = this.D.config.clock; const h = (n.type === 'goal' ? c.last : c.drive + n.fuel) + (this.through() ? 0 : c.weather[this.S.weather] || 0); return this.H.on && this.S.vane === this.S.day ? Math.max(1, h - this.H.vane.hours) : h; }
  // what is taken off tonight: the alarm, or somebody who drives while you sleep
  early() { const c = this.D.config.clock; return (this.S.alarm ? c.alarm : 0) + (this.aboard().includes(this.S.tonight.wheel) ? this.H.wheel.hours : 0); }
  // what the rest of the way takes at the least: today's road unless it is behind you, tonight, the days after, and the last leg
  needHours() {
    const S = this.S; const c = this.D.config.clock; const left = this.D.config.days - S.day + 1;
    if (left <= 0) return S.node === this.D.map.goal ? 0 : this.legHours(this.node(this.D.map.goal));
    const driven = this.node().day === S.day;
    return left * c.night + (left - (driven ? 1 : 0)) * (c.drive + 2) + (driven ? 0 : c.weather[S.weather] || 0) + c.last - this.early();
  }
  hoursLine() {
    const S = this.S; if (!this.clockOn()) return [];
    const need = this.needHours(); return this.line(this.hoursKey(S.hours <= 0 ? 'hoursLate' : need > S.hours ? 'hoursShort' : 'hours'), this.about(null, { hours: S.hours, need }));
  }
  // the harbor on the radio: how far the ice has come, each report once
  iceReport() {
    const S = this.S; const c = this.D.config.clock; if (!this.clockOn() || S.dest) return [];
    let n = S.ice; while (n < c.ice.length && S.hours < c.ice[n].under) n++;
    if (n === S.ice) return []; S.ice = n; return this.say(c.ice[n - 1].text, this.about());
  }
  clockOn() { return !!this.D.config.clock.on; }
  hoursKey(k) { return k + (this.S.dest ? 'In' : ''); } // away from the port it is the storm that closes the road
  hoursText(n) { return n + (n === 1 ? ' hour' : ' hours'); }
  // you see which kind of road it is, not what stands on it
  roadLabel(n, all) {
    const U = this.D.config.unknown; if (!U.on) return `${n.name} (${n.type})`;
    const twin = all.find(x => x !== n && x.type === n.type); return U.roads[n.type] + (twin ? (n.y < twin.y ? U.north : U.south) : '');
  }
  nextNodes() { return this.D.map.edges.filter(e => e[0] === this.S.node).map(e => this.node(e[1])); }
  // ---------- places to end up (places.json): the road starts for the port, you hear of other places on the way, and one morning it splits
  drawWays() {
    const r = mulberry32((this.seed ^ 0x2B1D00F5) >>> 0); const left = this.D.places.places.map(p => p.id); const out = [];
    while (left.length) { const id = left.splice(Math.floor(r() * left.length), 1)[0]; out.push({ id, hear: Math.floor(r() * this.way(id).hear.length) }); }
    return out;
  }
  way(id) { return this.D.places.places.find(p => p.id === id); }
  // the first of them every run; one more from somebody you helped
  waysKnown() { return this.S.ways.slice(0, this.D.places.known + (this.S.shared ? 1 : 0)).map(w => w.id); }
  hearOf() {
    const S = this.S; const X = this.D.places; const w = S.ways[S.day - 1]; if (S.day >= X.day || S.day > X.known || S.wayDay === S.day || !w) return [];
    S.wayDay = S.day; return this.say(this.way(w.id).hear[w.hear], this.about());
  }
  // everybody in the car says where they would go. Whoever gets their way trusts you more, whoever does not trusts you less, and somebody who had stopped trusting you may take their bag
  fork(paras) {
    const S = this.S; const X = this.D.places; S.forked = true; S.shared = this.helped().length > 0 && S.ways.length > X.known; const known = this.waysKnown(); const comps = this.comps();
    const lines = [...paras, ...this.say(X.text, this.about())]; if (S.shared) lines.push(...this.say(this.way(known[known.length - 1]).tip, this.about()));
    const wish = Object.fromEntries(comps.map(id => [id, X.wants[id].to]).filter(([, to]) => to === 'port' || known.includes(to)));
    for (const id of comps) if (wish[id]) lines.push(...this.say(X.wants[id].text, { ...this.about(id), own: id }));
    const fans = to => { const l = comps.filter(id => wish[id] === to); return l.length ? ' ' + this.fmt(l.length > 1 ? X.fans : X.fan, { names: this.names(l) }) : ''; };
    const quits = (id, to) => wish[id] && wish[id] !== to && this.P(id).bond <= X.leaveAt && !S.book.includes(id) && !(this.comp(id).age < 18); // a child does not get out by the road
    const lose = to => { const l = comps.filter(id => quits(id, to)); return l.length ? ' ' + this.fmt(X.loses, { names: this.names(l) }) : ''; };
    const choices = ['port', ...known].map(id => { const w = id === 'port' ? X.port : this.way(id); return { id: 'go_' + id, label: w.label, hint: w.hint + fans(id) + lose(id) }; });
    this.show({ type: 'scene', title: X.title, stage: 'car_interior', paras: lines, choices, map: true }, ch => {
      const to = ch.slice(3); const w = to === 'port' ? X.port : this.way(to); const said = this.say(w.go, this.about()); const notes = []; let out = 0;
      for (const id of comps) {
        if (!wish[id] || wish[id] === to) { if (wish[id]) notes.push(...this.applyFx([{ op: 'bond', who: 'actor', n: 1 }], { actor: id })); continue; }
        if (quits(id, to)) { said.push(...this.say(X.leaves[(this.seed % X.leaves.length + out++) % X.leaves.length], this.about(id))); this.gone(id, this.fmt(X.leaveLine, { actor: id }), notes); continue; }
        notes.push(...this.applyFx([{ op: 'bond', who: 'actor', n: -1 }], { actor: id }));
      }
      if (to !== 'port') this.turnInland(w);
      this.cont({ title: X.title, stage: 'car_interior', paras: said, ...(notes.length ? { notes } : {}) }, () => this.road([]), 'Drive');
    });
  }
  // the stops by the sea become others of the same kind, and the road ends somewhere else. Ids, roads and fuel stay
  turnInland(w) {
    const S = this.S; const X = this.D.places; const used = {}; S.dest = w.id;
    this.D.map = { ...this.D.map, nodes: this.D.map.nodes.map(n => {
      if (n.id === this.D.map.goal) return { ...n, ...w.goal };
      if (!n.coast || n.day < S.day) return n;
      const i = used[n.type] = (used[n.type] || 0) + 1; return { ...n, ...X.inland[n.type][i - 1] };
    }) };
  }
  // the end of a road that does not go to the port
  endPlace() {
    const S = this.S; const E = this.D.ending; const w = this.way(S.dest); S.phase = 'ending'; const comps = this.comps(); const said = { ...this.about(), names: this.names(comps) }; said.random = comps.find(id => id !== said.other) || null;
    const e = w.ends.find(x => this.test(x.if, {})); let low = 0;
    const epilogues = e.noAfter ? [] : e.after ? comps.map((id, i) => ({ name: this.P(id).name, id: `${id}_${e.id}`, text: this.sayText(e.after[i % e.after.length], { ...this.about(id), own: id }) })) : comps.map(id => (this.P(id).bond >= 0 ? { name: this.P(id).name, id: `${id}_${w.id}`, text: this.sayText(w.people[id], { ...this.about(id), own: id }) } : { name: this.P(id).name, id: `${id}_${w.id}_low`, text: this.sayText(w.low[low++ % w.low.length], { ...this.about(id), own: id }) }));
    const ledger = this.truth(this.ledgerOut(), false);
    this.show({ type: 'ending', result: e.id, title: e.title, stage: e.stage, paras: this.say(e.text, said), bad: null,
      ledgerTitle: E.ledger.title, ledgerIntro: this.sayText(ledger.length ? this.D.places.ledger.intro : E.ledger.empty), ledger, epilogues, player: null, road: this.roadOut(e.why), seed: this.seed, choices: [] }, null);
  }
  road(paras) {
    const S = this.S; S.phase = 'road';
    if (!S.forked && S.day === this.D.places.day) return this.fork(paras);
    paras = [...paras, ...this.hearOf(), ...this.iceReport()];
    if (this.H.on && S.closedDay !== S.day) { // the storm sits on one of today's roads. It never moves toward you, and there is always another way
      S.closedDay = S.day; const next = this.nextNodes(); const storm = this.stormy();
      S.closed = next.length > 1 && this.snow() < (storm ? this.H.closed.storm : this.H.closed.calm) ? next[Math.floor(this.snow() * next.length)].id : null;
      if (S.closed) paras.push(...this.say(this.turn('closed', this.H.closed.text), this.about()));
    }
    const choices = this.nextNodes().map((n, i, all) => {
      const cost = this.legCost(n); const shut = S.closed === n.id;
      return { id: n.id, label: `${this.roadLabel(n, all)}: ${cost} fuel${this.clockOn() ? ', ' + this.hoursText(this.legHours(n)) : ''}`, hint: ((S.flags.radio ? n.hint : '') + (cost > S.res.fuel ? ' You do not have the fuel to get there.' : '') + (shut ? ' The storm is sitting on it.' + (this.pw('drive') ? ' ' + this.fmt(this.H.closed.through, { actor: this.H.power.drive }) : this.through() ? ' ' + this.H.chart.through : '') : '')).trim(), ...(shut && !this.through() ? { locked: true } : {}) };
    });
    if (this.H.on) { this.byways(choices); this.fetchable(choices); this.oldRoad(choices); }
    this.show({ type: 'scene', title: `Day ${S.day}: the road`, stage: 'car_interior', paras: [...paras, ...this.line('whereNext', this.about(null, { fuel: S.res.fuel })), ...this.hoursLine()], choices, map: true }, id => {
      if (id === 'old_road') return this.takeOldRoad();
      if (id.startsWith('fetch_')) return this.fetch(id.slice(6));
      if (id.startsWith('army_') || id.startsWith('ice_')) return this.byway(id);
      if (!this.useFind(id, p => this.road(p))) this.travel(this.node(id));
    });
  }
  // ways that are not on the map of the roads: the army's, for somebody who knows the codes, and over the ice, for somebody who can read it
  armyRoad() { const S = this.S; const n = this.pw('codes') && this.D.map.nodes.find(q => q.day === S.day && !this.nextNodes().some(x => x.id === q.id)); return n ? { n, cost: n.fuel + S.car.fuelMod + (S.carCond <= this.D.config.car.limpAt ? this.D.config.car.limpFuel : 0), hours: this.D.config.clock.drive + n.fuel } : null; }
  iceRoad() {
    const I = this.H.ice; if (!this.pw('ice') || this.S.weather === 'whiteout') return null;
    const n = this.nextNodes().reduce((a, b) => (a && this.legHours(a) >= this.legHours(b) ? a : b), null); return n ? { n, cost: Math.max(1, this.legCost(n) - I.fuel), hours: Math.max(1, this.legHours(n) - I.hours) } : null;
  }
  byways(choices) {
    const S = this.S; const L = this.H.labels; const on = this.clockOn(); const add = (id, x, k, to) => choices.push({ id, label: `${L[k].label}: ${x.cost} fuel${on ? ', ' + this.hoursText(x.hours) : ''}`, hint: (to + ' ' + L[k].hint).trim(), ...(x.cost > S.res.fuel ? { locked: true } : {}) });
    const a = this.armyRoad(); if (a) add('army_' + a.n.id, a, 'army', this.H.army.to[a.n.type]);
    const i = this.iceRoad(); if (i) add('ice_' + i.n.id, i, 'ice', this.H.army.to[i.n.type]);
    const plain = (id, k) => choices.push({ id, label: L[k].label, hint: L[k].hint });
    if (S.items.chart && !this.proof() && this.comps().length && (S.closed || this.stormy())) plain('chart', 'chart');
    if (S.items.vane && S.vane !== S.day && on) plain('vane', 'vane');
  }
  byway(id) {
    const S = this.S; const H = this.H; const army = id.startsWith('army_'); const x = army ? this.armyRoad() : this.iceRoad(); const m = H.power[army ? 'codes' : 'ice']; const lines = []; const notes = [];
    if (army) { lines.push(...this.say(this.turn('army', H.army.text), this.about(m))); notes.push(...this.applyFx([{ op: 'hold', who: 'actor', n: -1 }], { actor: m })); }
    else {
      const rest = this.comps().filter(q => q !== m); const o = rest.length ? rest[Math.floor(this.snow() * rest.length)] : null;
      lines.push(...this.say(this.turn('ice', H.ice.text), { ...this.about(m), other: o })); if (o) notes.push(...this.applyFx([{ op: 'bond', who: 'actor', n: -1 }], { actor: o }));
      if (this.snow() < H.ice.crack) { lines.push(...this.say(H.ice.cracks, this.about(m))); notes.push(...this.applyFx([{ op: 'car', n: -1 }], {})); }
    }
    this.cont({ title: army ? 'The army road' : 'Over the ice', stage: 'car_interior', paras: lines, ...(notes.length ? { notes } : {}) }, () => this.travel(x.n, x.cost, x.hours), 'Drive');
  }
  // shown, took: what was said it would cost, when that is not what the road itself costs
  travel(n, shown, took) {
    const S = this.S; const cost = shown === undefined ? this.legCost(n) : shown; const hours = took === undefined ? this.legHours(n) : took;
    const go = () => {
      if (S.over) return this.endFail();
      S.res.fuel = Math.max(0, S.res.fuel - cost); S.hours -= hours;
      const paras = this.say(this.turn('weather_' + S.weather, this.cfg('weather', S.weather).drive), this.about());
      if (this.H.on && took === undefined && S.charted !== S.day && this.stormy() && !S.car.weatherProof && this.pw('drive')) { const p = this.P(this.H.power.drive); p.tired = true; p.tiredNight = true; p.flags.stormDrive = S.day; paras.push(...this.say(this.H.drive, this.about(p.id))); }
      if (this.P('player').tired && this.rand() < 0.25) { S.carCond = Math.max(0, S.carCond - 1); paras.push(...this.line('drift', this.about())); }
      S.node = n.id;
      if (n.type === 'goal' && this.clockOn() && S.hours < 0) {
        if (!S.dest) { S.over = 'too_late'; return this.endFail(); }
        const late = this.D.places.late; paras.push(...this.say(late.text, this.about())); this.applyFx(late.fx, {}); // the road is shut: you get there, and it costs you
      }
      if (n.type === 'goal') return this.runEvent(this.event(S.dest ? this.way(S.dest).start : 'x_narrows'), {}, () => (S.over ? this.endFail() : S.dest ? this.endPlace() : this.endArrival()), paras);
      const ev = this.drawEvent('road');
      const then = () => (S.over ? this.endFail() : this.approach());
      ev ? this.runEvent(ev, {}, then, paras) : this.cont({ title: 'The road', stage: 'car_interior', paras }, then);
    };
    if (S.res.fuel < cost) { S.pendingCost = cost; return this.runEvent(this.event('x_empty_tank'), {}, go, []); }
    go();
  }
  finalLeg(report) {
    const S = this.S; S.phase = 'road';
    const n = this.node(this.D.map.goal);
    const paras = [...report, ...(S.dest ? this.say(this.way(S.dest).lastLeg, this.about()) : this.line(S.res.food > 0 ? 'lastLeg' : 'lastLegEmpty', this.about(null, { goal: n.name }))), ...this.line('lastLegFuel', this.about(null, { fuel: S.res.fuel, cost: this.legCost(n) }))];
    const c = this.D.config.clock; const need = this.legHours(n); const cost = this.legCost(n);
    const lost = S.hours + c.push.hours < need; // not even flat out
    if (this.clockOn()) paras.push(...this.line(this.hoursKey(lost ? 'hoursLate' : 'lastLegHours'), this.about(null, { hours: S.hours, need })));
    if (!this.clockOn() || S.hours >= need) return this.cont({ title: 'The last leg', stage: 'car_interior', paras }, () => this.travel(n), 'Drive');
    // too slow by an hour or two: the car can still pay for it
    const choices = [{ id: 'push', label: `Drive it flat out: saves ${this.hoursText(c.push.hours)}`, hint: lost ? 'Even flat out, you would be too late.' : S.carCond >= c.push.car ? (S.dest ? 'The car takes damage.' : 'The car takes damage, and there is a bridge ahead.') : 'The car would not survive it.', locked: lost || S.carCond < c.push.car }, { id: 'drive', label: 'Drive', hint: S.dest ? 'The road will be shut. You would have to dig your way through.' : 'You will be too late.' }];
    this.show({ type: 'scene', title: 'The last leg', stage: 'car_interior', paras, choices }, id => {
      if (id === 'push') { S.hours += c.push.hours; S.carCond -= c.push.car; }
      this.travel(n, cost); // the damage comes on the way: the fuel is what was said
    });
  }

  // ================= EVENTS =================
  event(id) { return this.D.events.find(e => e.id === id); }
  // how much of its weight an event keeps after recent runs showed it, and more if it leads to an ending nobody has seen yet. What answers something you did in this run is never held back
  fresh(e) {
    const F = this.D.config.fresh; if (!this.recent || e.if && (e.if.flag || e.if.leftBehind)) return 1;
    const ago = this.recent.ago[e.id]; const lead = (F.leads[e.id] || []).some(id => !this.recent.found.includes(id)) ? F.leadBoost : 1;
    if (ago === undefined) return F.never * lead;
    const k = ago < F.after.length ? F.after[ago] : 1; return (F.core.includes(e.id) ? Math.max(k, F.coreAtLeast) : k) * lead;
  }
  // some scenes play with the same idea: only so many of them in one run (config.json, alike)
  tooAlike(e) { return this.D.config.alike.some(g => g.events.includes(e.id) && g.events.filter(x => this.S.seen.includes(x)).length >= g.most); }
  drawEvent(deck) {
    const S = this.S;
    let pool = this.D.events.filter(e => e.deck === deck && this.test(e.if, {}));
    const late = deck === 'night' && S.day >= this.D.config.rules.lateNights ? pool.filter(e => e.late && !S.seen.includes(e.id)) : []; if (late.length && this.rand() < this.D.config.rules.lateChance) pool = late; // the last nights are mostly for their own scenes, and for whatever answers something you did
    const fresh = pool.filter(e => !S.seen.includes(e.id) && !this.tooAlike(e)); if (fresh.length) pool = fresh;
    if (!pool.length) return null;
    const exposure = S.camp ? Math.max(0, Math.min(3, this.cfg('camps', S.camp).exposure + (S.candle ? 1 : 0)) - (this.pw('dark') ? 1 : 0)) : 0; // a candle in the window; somebody who sees in the dark picks the spot
    return this.weighted(pool, e => {
      if (e.meets === 'guest') return this.D.config.guest.weight; // who it is was drawn at the start, with the last runs in mind
      let w = e.weight;
      if (e.weightIfFlag && S.flags[e.weightIfFlag[0]]) w = e.weightIfFlag[1];
      if (e.weightByExposure) w *= e.weightByExposure[exposure] || 0;
      if (e.markedBonus && S.flags.marked) w += e.markedBonus;
      if (e.weightIfMoraleMax && S.morale <= e.weightIfMoraleMax[0]) w = e.weightIfMoraleMax[1];
      return w * this.fresh(e);
    });
  }
  because(m) { return this.fmt(this.D.config.rules.because, { line: m.text }).replace('{n}', m.day); }
  runEvent(ev, extra, then, lead) {
    const S = this.S; S.seen.push(ev.id);
    const comps = this.comps();
    const ctx = { scav: [], ...extra };
    // who turns up depends on the newest mark this event answers; "because" reminds the player what it was
    let because = null, opener = null;
    if (ev.meets === 'left') { const far = this.canReturn(); S.metBehind = far.includes(S.heard) ? S.heard : this.pick(far); } // whoever you heard is the one who comes
    if (ev.answers) {
      const m = S.marks.slice().reverse().find(x => { const a = !x.came && ev.answers.find(q => q.mark === x.id); return a && (!a.guest || this.guest && S.metBehind === this.guest.id) && (!a.chance || this.rand() < a.chance); }); // some of them only sometimes
      if (m) { const a = ev.answers.find(q => q.mark === m.id); ctx.mark = m.id; because = this.because(m); opener = a.text || null; if (ctx.mark.startsWith('left')) ctx.met = this.P(S.metBehind).name; else ctx.met = a.met || ''; ctx.friend = a.friend; ctx.voice = a.voice; for (const f of a.flags || []) S.flags[f] = true; }
    }
    if (ev.hears === 'left') { // one of them is heard, from wherever they are: they can speak and be named, but they are not here
      const far = this.canReturn(); ctx.left = far.includes(S.heard) ? S.heard : far.length ? this.pick(far) : null; S.heard = ctx.left; // always the same voice
      if (ctx.left) { this.P(ctx.left).alive = true; this.returnOdds(ctx.left); ctx.odd = this.H.on && this.P(ctx.left).hold <= 0; }
    } else if (ev.meets === 'left') { ctx.left = S.metBehind;
      S.behind = S.behind.filter(id => id !== ctx.left); const x = this.clash(ctx.left);
      const p = this.P(ctx.left); const O = this.D.config.over; p.alive = true; this.returnOdds(ctx.left);
      ctx.odd = this.H.on ? p.hold <= 0 : this.snow() < (S.leftOver === ctx.left ? O.returnedOdd : O.humanSign); if (ctx.odd) p.flags.signs = (p.flags.signs || 0) + 1;
      if (x) opener = this.comp((this.comp(x).refuses || []).includes(ctx.left) ? x : ctx.left).refuseText; }
    else if (ev.meets === 'guest') { ctx.left = ctx.own = this.guest.id; this.P(ctx.left).flags.met = S.day; }
    else ctx.left = S.metBehind;
    // at a stop, the ones who got out do the talking; whoever stayed in the car only if there is nobody else
    const onSite = l => { const r = ['stop', 'twist'].includes(ev.deck) ? l.filter(id => ctx.scav.includes(id)) : []; return r.length ? r : l; };
    ctx.random = comps.length ? this.pick(onSite(comps)) : 'player';
    if (!ctx.actor) ctx.actor = (ev.actor ? this.resolve(ev.actor, ctx)[0] : null) || ctx.scav[0] || ctx.random;
    if (ev.actor === 'secret') { ctx.secret = this.comp(ctx.actor).secret; this.P(ctx.actor).flags.known = 1; }
    const others = comps.filter(id => id !== ctx.actor); const asleep = ev.other === 'asleep' ? others.filter(id => !this.P(id).awake) : [];
    ctx.other = others.length ? this.pick(asleep.length ? asleep : onSite(others)) : null;
    const skillLabel = r => { const s = r && (r.scavSkill || r.skill); return s ? `[${this.cfg('skills', s).label}] ` : ''; };
    const choices = [];
    for (const ch of ev.choices) {
      const ok = this.test(ch.requires, ctx);
      if (!ok && ch.hideIfLocked) continue;
      const lctx = ch.actor ? { ...ctx, actor: this.resolve(ch.actor, ctx)[0] || ctx.actor } : ctx;
      let hint = !ok || !ch.hint ? '' : (typeof ch.hint === 'string' ? ch.hint : this.sayText(ch.hint, lctx));
      if (!ok) {
        const r = ch.requires;
        if (r.scavSkill) hint = `Needs a ${this.cfg('skills', r.scavSkill).label} among the scavengers.`;
        else if (r.skill) hint = `Needs a ${this.cfg('skills', r.skill).label}.`;
        else if (r.item) hint = `Needs: ${this.cfg('items', r.item).label}.`;
        else if (r.minWatch) hint = 'Nobody was awake on watch.';
        else if (r.minCompanions) hint = 'There is nobody to send.';
        else if (r.freeSeat) hint = 'Every seat is taken.';
        if (r.res && !this.test({ res: r.res }, ctx)) hint = (hint + ' Needs ' + Object.entries(r.res).map(([k, n]) => `${n} ${this.cfg('resources', k).label.toLowerCase()}`).join(' and ') + '.').trim();
      }
      choices.push({ id: ch.id, label: skillLabel(ch.requires) + (typeof ch.label === 'string' ? this.fmt(ch.label, lctx) : this.sayText(ch.label, lctx)), locked: !ok, hint });
    }
    this.show({ type: 'scene', title: ev.title, stage: ev.stage, lead: (lead || []).length, paras: [...(lead || []), ...this.say(ev.text, ctx), ...this.say(opener, ctx)], ...(because ? { because } : {}), choices }, id => {
      const ch = ev.choices.find(c => c.id === id);
      const cctx = { ...ctx }; const r = ch.requires || {};
      if (ch.actor) cctx.actor = this.resolve(ch.actor, ctx)[0] || ctx.actor;
      else if (r.scavSkill) cctx.actor = this.hasSkill(r.scavSkill, ctx.scav);
      else if (r.skill && !ch.keepActor) cctx.actor = this.hasSkill(r.skill);
      let pool = ch.outcomes.filter(o => this.test(o.if, cctx)); if (!pool.length) pool = [ch.outcomes[0]];
      // with one over in the car, the nights go wrong a little more often
      const worse = ev.deck === 'night' && this.overAboard();
      const o = this.weighted(pool, x => (worse && (x.fx || []).some(f => ['kill', 'gone', 'fail'].includes(f.op)) ? x.w * this.D.config.over.nights : x.w));
      if (o.actor) cctx.actor = this.resolve(o.actor, cctx)[0] || cctx.actor;
      // whoever the scene is about cannot also be the other person in it
      if (ch.actor || o.actor) { const rest = comps.filter(id => id !== cctx.actor && this.P(id).alive); for (const k of ['random', 'other']) if (cctx[k] === cctx.actor && rest.length) cctx[k] = this.pick(rest); }
      const why = (o.fx || []).find(f => f.op === 'came'); const wm = why && !because && S.marks.find(m => m.id === why.id && !m.came);
      const tag = wm ? { because: this.because(wm) } : {};
      const text = this.say(o.text, cctx);
      const notes = this.applyFx(o.fx, cctx);
      this.cont({ title: ev.title, stage: ev.stage, cine: o.cine, paras: text, notes, ...tag }, () => {
        if (!S.next || S.over) return then.call(this);
        let n = this.event(S.next); S.next = null; while (n && !this.test(n.if, {})) n = n.skip ? this.event(n.skip) : null; // it does not fit: the one after it, if there is one
        if (n) this.runEvent(n, {}, then, []); else then.call(this);
      });
    });
  }

  // ================= STOP =================
  drawStop() {
    const S = this.S; const pool0 = this.D.events.filter(e => e.deck === 'stop' && !(e.notAt || []).includes(this.node().name) && this.test(e.if, {}));
    const fresh = pool0.filter(e => !S.seen.includes(e.id) && !this.tooAlike(e));
    return this.weighted(fresh.length ? fresh : pool0, e => e.weight * this.fresh(e));
  }
  // something at the roadside, before anybody knows what it is: stop, or drive on and sleep in the car
  approach() {
    const S = this.S; const c = this.D.config.clock; const U = this.D.config.unknown; if (!U.on) return this.stop();
    const scout = this.pw('dark'); const look = scout ? 0 : c.look; // somebody who sees in the dark has seen it already
    S.phase = 'road'; const n = this.node(); const ev = this.drawStop(); S.ahead = ev.id;
    const choices = [{ id: 'pull_over', label: 'Stop' + (this.clockOn() && look ? `: ${this.hoursText(look)}` : ''), hint: this.clockOn() ? (scout ? this.H.dark.look + ' ' : '') + `${this.hoursText(c.inside)}${look ? ' more' : ''} if anybody goes in.` : '' },
      { id: 'drive_on', label: 'Drive on', hint: 'You won\'t find out what it was. Tonight you sleep by the road.' }];
    this.show({ type: 'scene', title: 'Something ahead', stage: 'car_interior', paras: this.say(S.weather === 'whiteout' && !U.heard.includes(ev.id) ? U.blind : ev.glimpse || U.glimpse[n.type], this.about()), choices }, id => {
      if (id === 'pull_over') { S.hours -= look; S.looked = true; return this.stop(); }
      S.passed = true; S.ahead = null;
      this.cont({ title: 'The road', stage: 'car_interior', paras: this.line('drivenPast', this.about()) }, () => this.beforeDark());
    });
  }
  stop() {
    const S = this.S; S.phase = 'stop'; const n = this.node(); const c = this.D.config.clock;
    const able = this.comps().filter(id => this.able(id));
    const options = able.length ? able.map(id => ({ id, label: `${this.P(id).short} (${this.cfg('skills', this.P(id).skill).label}, ${this.cfg('flaws', this.P(id).flaw).label})${this.P(id).tired ? ', worn out' : ''}` }))
      : [{ id: 'player', label: 'Go yourself' }];
    this.show({ type: 'pick', title: n.name, stage: n.type === 'town' ? 'town_street' : (n.type === 'cabin' ? 'cabin' : 'roadside'), paras: [...this.say(n.desc, this.about()), ...this.line('whoGoes', this.about())], options, min: 0, max: 2, confirm: 'Send them', none: 'Nobody goes. Stay with the car.' }, ids => {
      if (!ids.length && !S.side && S.ahead) S.lastStopEvent = S.ahead; // whoever lives there still has not let you in
      if (!ids.length) return this.cont({ title: n.name, stage: 'car_interior', paras: this.line('nobodyGoes', this.about()) }, this.beforeDark);
      const ev = S.ahead ? this.event(S.ahead) : this.drawStop(); S.ahead = null;
      if (!S.side) S.hours -= c.inside + (S.looked ? 0 : c.look);
      if (!S.side) S.lastStopEvent = ev.id; // it decides whether you can sleep there
      // a place that is one building cannot have another one inside it: then this is next door
      const whole = ev.id.startsWith('p_'); const nextDoor = n.own && !whole && !n.own.includes(ev.id) ? this.say(this.D.config.lines.nextDoor[n.type], this.about()) : [];
      this.runEvent(ev, { scav: ids }, () => (S.over ? this.endFail() : whole ? this.scavenge(ids) : this.twist(ids)), nextDoor); // a built stop has its surprise already
    });
  }
  // once a day there may be light left for a second place. It costs fuel, and whoever goes in is worn out by the night
  beforeDark(late) {
    const S = this.S; const c = this.D.config.side; const clock = this.D.config.clock; const U = this.D.config.unknown; S.side = null; S.ahead = null;
    const left = this.D.map.sides.filter(n => !S.sides.includes(n.name));
    if (late || S.sideN >= c.perDay || S.res.fuel < c.fuel || !left.length) return this.night();
    const two = [this.pick(left)]; const other = left.filter(n => n.type !== two[0].type); if (other.length) two.push(this.pick(other));
    const choices = two.map((n, i) => ({ id: 'side_' + i, label: `${U.on ? n.shape : `${n.name} (${n.type})`}: ${c.fuel} fuel${this.clockOn() ? ', ' + this.hoursText(clock.side) : ''}`, hint: U.on ? '' : n.hint }));
    if (this.pw('secret') && S.secret < this.H.secret.most) choices.push({ id: 'secret', label: `${this.H.labels.secret.label}: ${c.fuel} fuel${this.clockOn() ? ', ' + this.hoursText(clock.side) : ''}`, hint: this.H.labels.secret[this.P(this.H.power.secret).bond >= 1 ? 'sure' : 'hint'] });
    choices.push({ id: 'camp', label: 'Stop for the night' });
    this.show({ type: 'scene', title: `Day ${S.day}: before dark`, stage: 'car_interior', paras: [...this.line('beforeDark', this.about(null, { fuel: S.res.fuel })), this.status()], choices }, id => {
      if (id === 'camp') return this.night();
      if (id === 'secret') { // a place that is on no map, if it is there at all
        const X = this.H.secret; const m = this.H.power.secret; S.secret += 1; S.sideN += 1; S.res.fuel -= c.fuel; S.hours -= clock.side;
        const it = this.snow() < (this.P(m).bond >= 1 ? X.trusted : X.chance) ? this.drawFind() : null; const notes = it ? this.applyFx([{ op: 'item', item: it }], {}) : [];
        const lines = [...this.say(it ? this.turn('secret', X.found) : this.turn('noSecret', X.nothing), this.about(m)), ...(it ? this.say(this.cfg('items', it).later, this.about(m)) : [])];
        return this.cont({ title: 'Off the map', stage: 'roadside', paras: lines, ...(notes.length ? { notes } : {}) }, () => this.night());
      }
      S.side = two[+id.slice(5)]; S.sides.push(S.side.name); S.sideN += 1; S.res.fuel -= c.fuel; S.hours -= clock.side; this.stop();
    });
  }
  // ---------- hands-on scavenging: the site is generated here, walked in the game, and the haul comes back as input
  scavenge(ids) {
    const S = this.S; const V = this.D.scavenge; const n = this.node();
    const siteId = V.sites[n.type] ? n.type : V.defaultSite; const site = V.sites[siteId];
    const live = ids.filter(id => this.P(id).alive);
    const kinds = Object.keys(site.loot);
    let count = site.pickups[0] + Math.floor(this.rand() * (site.pickups[1] - site.pickups[0] + 1));
    for (const [sk, mod] of Object.entries(V.skills)) if (mod.pickups && this.hasSkill(sk, live)) count += mod.pickups;
    const pickups = [];
    for (let i = 0; i < count; i++) pickups.push({ kind: this.weighted(kinds, k => site.loot[k]), item: null });
    for (const [sk, mod] of Object.entries(V.skills)) if (mod.extra && this.hasSkill(sk, live)) for (const [k, c] of Object.entries(mod.extra)) for (let i = 0; i < c; i++) pickups.push({ kind: k, item: null });
    for (const r of V.rare) {
      if (S.items[r.item] || S.flags['spawned_' + r.item]) continue;
      if (r.sites && !r.sites.includes(siteId)) continue;
      if (this.rand() < r.chance) { pickups.push({ kind: 'item', item: r.item }); if (r.once) S.flags['spawned_' + r.item] = true; }
    }
    if (this.H.on && this.snow() < this.H.findChance) { const it = this.drawFind(); if (it) { pickups.push({ kind: 'item', item: it }); S.offered[it] = 1; } }
    // the better finds sit further from the car: 0 near, 1 middle, 2 far or inside
    const score = pickups.map(p => V.value[p.kind] + this.rand() * V.valueJitter);
    const order = pickups.map((p, i) => i).sort((a, b) => score[b] - score[a]);
    const far = Math.round(pickups.length * V.farShare); const mid = Math.round(pickups.length * V.midShare);
    order.forEach((i, rank) => { pickups[i].reach = rank < far ? 2 : (rank < far + mid ? 1 : 0); });
    for (const p of pickups) p.label = p.kind === 'item' ? this.cfg('items', p.item).label : V.visuals[p.kind].label;
    const scout = !!this.hasSkill(V.glowSkill, live);
    const timeLimit = V.timer.base + (S.side ? this.D.config.side.light : 0) + (V.timer.weather[S.weather] || 0) + (scout ? V.timer.scoutBonus : 0);
    const carryLimit = V.carryPerScavenger * Math.max(1, live.length);
    const siteSeed = Math.floor(this.rand() * 2147483647);
    const stage = n.type === 'town' ? 'town_street' : (n.type === 'cabin' ? 'cabin' : 'roadside'); const seen = this.about(live[0]);
    this.show({ type: 'scavenge', title: n.name, stage, paras: [...this.say(this.turn('scavIntro', V.text.intro), seen), ...this.say(V.text.hint, seen)], pickups, timeLimit, carryLimit, site: siteId, siteSeed, glow: scout, scavengers: live, choices: [] }, input => {
      let picked = [...new Set(input.picked || [])].filter(i => Number.isInteger(i) && i >= 0 && i < pickups.length).slice(0, carryLimit);
      const paras = []; const notes = [];
      if (input.late) {
        const drop = Math.ceil(picked.length * V.late.dropFraction);
        picked = this.shuffle(picked).slice(drop);
        paras.push(...this.say(V.late.text, seen));
        if (drop) notes.push(`Dropped in the dark: ${drop}`);
        for (const id of ids) if (this.P(id).alive) this.P(id).tired = true;
        notes.push(...this.applyFx([{ op: 'morale', n: V.late.morale }], {}));
      }
      const got = {}; const items = [];
      for (const i of picked) { const p = pickups[i]; if (p.kind === 'item') items.push(p.item); else got[p.kind] = (got[p.kind] || 0) + 1; }
      for (const r of this.D.config.resources) if (got[r.id]) notes.push(...this.applyFx([{ op: 'res', res: r.id, n: got[r.id] }], {}));
      for (const it of items) { notes.push(...this.applyFx([{ op: 'item', item: it }], {})); if (this.cfg('items', it).later) paras.push(...this.say(this.cfg('items', it).later, seen)); }
      paras.unshift(...this.say(picked.length ? this.turn('scavBack', V.text.back) : V.text.backEmpty, seen));
      this.afterScavenge(ids, paras, notes, !!input.late);
    });
  }
  afterScavenge(ids, lead, leadNotes, late) {
    const S = this.S; const R = this.D.config.rules; const paras = [...(lead || [])]; const notes = [...(leadNotes || [])];
    for (const id of ids) {
      if (id === 'player' || !this.P(id).alive) continue;
      const p = this.P(id); const ctx = { actor: id, scav: ids };
      const hook = this.cfg('flaws', p.flaw).hook;
      if (hook && hook.when === 'afterScavenge' && this.test(hook.if, ctx) && this.rand() < hook.chance) {
        if (hook.text) paras.push(...this.say(this.turn('flaw_' + p.flaw, hook.text), { ...this.about(id), ...ctx }));
        const n = this.applyFx(hook.fx, ctx); if (hook.text) notes.push(...n);
      }
    }
    if (['storm', 'whiteout'].includes(S.weather)) {
      const live = ids.filter(id => this.P(id).alive);
      if (live.length) { paras.push(...this.say(this.turn('stormScavenge', R.stormScavenge.text), this.about(live[0]))); for (const id of live) this.P(id).tired = true; }
    }
    if (S.side) for (const id of ids) if (this.P(id).alive) this.P(id).tired = true;
    if (!paras.length) return this.beforeDark(late);
    this.cont({ title: 'Back at the car', stage: 'car_interior', paras, notes }, () => this.beforeDark(late));
  }

  // ================= NIGHT =================
  night(lead) {
    if (this.S.offer.length) return this.offerFind(() => this.night(lead));
    const S = this.S; const c = this.D.config; S.phase = 'night'; S.side = null; const n = this.node();
    const choices = [];
    for (const id of n.camps) {
      if (S.passed && !c.unknown.camps.includes(id)) continue; // you drove past the roof
      const camp = this.cfg('camps', id);
      if (id === 'cabin' && S.lastStopEvent === 's_host' && !S.flags.hosted) continue; // she did not let you in
      const ok = Object.entries(camp.cost).every(([r, k]) => S.res[r] >= k);
      choices.push({ id, label: camp.label, hint: camp.desc, locked: !ok });
    }
    if (S.res.med > 0) for (const id of this.everyone()) if (this.P(id).health >= 1) choices.push({ id: 'treat_' + id, label: `Treat ${id === 'player' ? 'yourself' : this.P(id).short} (1 medicine)` });
    if (S.day >= 2 && this.comps().some(x => x !== S.tonight.dose) && S.asideDay !== S.day) choices.push({ id: 'aside', label: 'Take somebody aside' });
    if (this.clockOn() && !S.alarm && !S.tonight.wheel) choices.push({ id: 'alarm', label: `Set the alarm: saves ${this.hoursText(c.clock.alarm)}`, hint: 'Everybody is worn out tomorrow, and morale drops.' });
    if (this.H.on) this.finds('night', choices);
    const odd = this.signs();
    this.show({ type: 'scene', title: `Night ${S.day}: camp`, stage: 'campfire', paras: [...(lead || []), ...this.line(S.passed ? 'whereSleepRoad' : 'whereSleep', this.about()), ...this.hoursLine(), this.status(), ...(lead ? [] : this.seats()), ...odd], choices }, id => {
      if (id === 'aside') return this.aside();
      if (this.useFind(id, p => this.night(p))) return;
      if (id === 'alarm') { S.alarm = true; S.morale = Math.max(c.morale.min, S.morale - c.clock.alarmMorale); return this.night(this.line('alarmSet', this.about())); }
      if (id.startsWith('treat_')) { this.treat(id.slice(6)); return this.night([]); }
      const camp = this.cfg('camps', id); S.camp = id; const paras = [];
      for (const [r, k] of Object.entries(camp.cost)) S.res[r] -= k;
      S.morale = Math.max(c.morale.min, Math.min(c.morale.max, S.morale + camp.morale));
      const snug = !!(S.tonight.fix || S.tonight.heat); S.restNight = camp.rest || snug;
      if (!camp.warm && !snug && !S.items.blankets) {
        paras.push(...this.say(this.turn('coldNight', c.rules.coldNight.text), this.about())); S.morale = Math.max(c.morale.min, S.morale - 1);
        const frail = this.hasFlaw('frail');
        if (frail && this.rand() < 0.5) { const p = this.P(frail); p.health = Math.min(2, p.health + 1); p.kind = 'sick'; paras.push(...this.line('frailSick', this.about(frail))); }
      }
      this.watchPick(paras);
    });
  }
  // once a night, from the second: ask one of them, or put them out
  aside() {
    const S = this.S;
    const choices = this.comps().filter(x => x !== S.tonight.dose).map(id => ({ id: 'aside_' + id, label: this.P(id).short }));
    choices.push({ id: 'back', label: 'Nobody' });
    this.show({ type: 'scene', title: `Night ${S.day}: aside`, stage: 'campfire', paras: this.line('aside', this.about()), choices }, id => {
      if (id === 'back') return this.night([]);
      S.asideDay = S.day; this.P(id.slice(6)).flags.aside = 1;
      this.runEvent(this.event('x_aside'), { actor: id.slice(6) }, () => (S.over ? this.endFail() : this.night([])), []);
    });
  }
  mutinous() { const S = this.S; const comps = this.comps(); return S.morale <= this.D.config.morale.mutinyAt && comps.length >= 2 && comps.every(id => this.P(id).bond <= -1); }
  // the only trust meter in the game: who sits near you at camp, and who does not
  seats() {
    const T = this.D.config.rules.trust; const near = this.resolve('highBond', {})[0]; const far = this.resolve('lowBond', {})[0]; const out = [];
    if (this.mutinous()) { this.S.mutinyDay = this.S.mutinyDay || this.S.day + 1; return this.say(this.D.config.rules.mutinyWarning, this.about()); }
    if (near && this.P(near).bond >= T.nearAt) out.push(...this.say(this.turn('near', T.near), this.about(near)));
    if (far && this.P(far).bond <= T.apartAt) out.push(...this.say(this.turn('apart', T.apart), this.about(far)));
    return out;
  }
  watchPick(paras) {
    this.S.abed = true; // whoever is asleep or locked in is out of it until morning
    const S = this.S; const R = this.D.config.rules;
    const options = this.everyone().filter(id => this.able(id) && this.P(id).flaw !== 'coward' && id !== S.tonight.wheel)
      .map(id => ({ id, label: (id === 'player' ? 'You' : this.P(id).short) + (this.P(id).tired ? ' (worn out: may fall asleep)' : '') }));
    this.show({ type: 'pick', title: `Night ${S.day}: the watch`, stage: 'campfire', paras: [...paras, ...this.line('whoWatches', this.about())], options, min: 0, max: 2, confirm: 'Set the watch', none: 'Nobody. Everyone sleeps.' }, ids => {
      S.guards = ids; S.watch = 0; const lead = [];
      for (const id of ids) {
        const p = this.P(id); p.flags.stoodWatch = (p.flags.stoodWatch || 0) + 1; p.flags.watchedOn = S.day;
        if (p.tired && this.rand() < 0.5) { p.awake = false; if (id !== 'player') p.bond = Math.max(this.D.config.bond.min, p.bond - 1); lead.push(...this.say(id === 'player' ? R.asleepOnWatch.textPlayer : R.asleepOnWatch.text, this.about(id))); }
        else { p.awake = true; S.watch += 1; }
      }
      const then = () => { S.abed = false; if (S.over) return this.endFail(); S.hours -= this.D.config.clock.night - this.early(); S.day += 1; this.dawn(); };
      const saw = () => (S.tonight.flare && this.canReturn().length ? this.event('n_left') : null); // whoever saw the flare
      this.nightWatch(lead, (lead, reached, dozed) => {
      const after = () => (!S.over && saw() ? this.runEvent(saw(), {}, then, []) : then()); if (reached === 'lost') return after();
      const w = this.walker(); if (w) return this.walkOff(w, lead, after, reached, dozed); // somebody is already on their feet
      if (S.tonight.plank) return this.cont({ title: `Night ${S.day}`, stage: 'campfire', paras: [...lead, ...this.say(this.turn('unseen', this.H.plank.night), this.about())] }, then); // nobody finds the car, good or bad
      this.runEvent(saw() || this.drawEvent('night'), {}, then, lead);
      });
    });
  }

  // ================= ENDINGS =================
  // What the profile keeps of a finished run (reference/profile.js). Only valid on the ending screen.
  summary() {
    const S = this.S;
    return { opening: this.D.opening.id, seed: this.seed, result: this.screen.result, day: S.day, place: this.node().name,
      alive: this.comps().map(id => this.P(id).short), ledger: S.ledger.length, fever: S.fever, emptyTank: S.seen.includes('x_empty_tank'), events: S.seen.slice(),
      walked: S.walked.length, woken: S.woken, pages: S.pages.slice() };
  }
  ledgerOut() { return this.S.ledger.map(l => ({ name: l.name, line: l.line })); }
  comeIn(said) { const S = this.S; const a = this.D.ending.arrival; return [...this.say(a.open, said), ...this.sayBoth(S.car.arrival || a.car[S.car.id], a.condition[S.carCond], said)]; }
  // the last count: how many are you? Whoever you name stays on the dock, and says the same whoever they are
  // First what somebody already has you down for (gate.first), one question at a time; then the count, with what you have earned (gate.more)
  gate(lead, again) {
    const S = this.S; const a = this.D.ending.arrival; const g = a.gate; const said = { ...this.about(), names: this.names(this.comps()) };
    if (!S.counted) { S.counted = true; S.gateAt = 0; lead = this.comeIn(said); }
    const show = (paras, choices, then) => this.show({ type: 'scene', title: 'Port Ansel', stage: a.stage, paras, choices }, then);
    const asChoice = c => ({ id: c.id, label: c.label, hint: this.sayText(c.hint, {}) }); // a hint can be a list with conditions
    while (S.gateAt < g.first.length) {
      const q = g.first[S.gateAt++]; if (!this.test(q.if, {})) continue;
      return show([...lead, ...this.say(q.ask, said)], q.choices.map(asChoice), id => {
        const c = q.choices.find(x => x.id === id); this.applyFx(c.fx, {}); if (S.over) return this.endFail();
        this.gate(this.say(c.text, this.about()));
      });
    }
    const more = g.more.filter(c => this.test(c.if, {})); const comps = this.comps(); const alone = !comps.length;
    const talk = this.H.on && !S.talked ? comps.filter(id => !this.saysCold(id)) : []; // whoever does not say yes
    show([...lead, ...this.say(again ? g.again : alone ? g.askAlone : g.ask, this.about())], [{ id: 'gate_all', label: alone ? g.allAlone : g.all, hint: alone ? undefined : g.allHint },
      ...comps.map(id => ({ id: 'gate_' + id, label: this.fmt(g.one, { actor: id }), hint: this.test(g.twice.if, {}) ? g.twice.hint : g.oneHint })), ...talk.map(id => ({ id: 'talk_' + id, label: this.fmt(g.talk.label, { actor: id }), hint: g.talk.hint })), ...more.map(asChoice)], id => {
      if (id.startsWith('talk_')) return this.gateTalk(id.slice(5));
      const c = more.find(x => x.id === id); if (c) this.applyFx(c.fx, {});
      if (S.over) return this.endFail();
      if (S.flags.callThem) return this.callIce();
      if (id === 'gate_all') S.flags.saidAll = true;
      if (c || id === 'gate_all') return this.endArrival();
      const who = id.slice(5); const paras = this.say(g.wait, this.about(who)); this.gone(who, this.fmt(g.line, { actor: who })); S.doubted.push(who); if (this.H.on) this.P(who).flags.putHold = this.P(who).hold; if (!this.isOver(who)) S.flags.leftAtGate = true;
      if (this.H.on) S.oneOver = this.comps().find(x => this.P(x).hold <= 0) || S.oneOver; // you may have named one of two
      if (this.test(a.refused.if, {})) return this.endArrival(); // nobody waits to hear them out
      this.cont({ title: 'Port Ansel', stage: a.stage, cine: 'scene', paras }, this.endArrival);
    });
  }
  // one last try to reach somebody before the ferry leaves. If it does not work, they walk
  gateTalk(id) {
    const S = this.S; const T = this.D.ending.arrival.gate.talk; const p = this.P(id); const title = T.title; S.talked = true;
    if (p.hold >= 2) return this.gate(this.say(S.wear === id ? T.coat : T.fine, this.about(id)), true); // there was nothing wrong with them
    this.callOne(id, title, T.tries, this.say(T.text, this.about(id)), (back, paras) => {
      if (back) { p.hold = 3; this.applyFx([{ op: 'bond', who: 'actor', n: 1 }], { actor: id }); } else { this.gone(id, T.line); S.walked.push(id); }
      S.oneOver = this.comps().find(x => this.P(x).hold <= 0) || null;
      this.cont({ title, stage: this.D.ending.arrival.stage, cine: 'scene', paras }, () => this.gate([], true));
    });
  }

  // ---------- the dawn (ending.json, dawn and call): every ending meets it, from another place
  // people of yours who are out on the ice, and those you left who got to the ferry by themselves
  onIce() {
    const S = this.S; if (!this.H.on) return [];
    return [...new Set([...S.walked, ...S.behind.filter(id => this.P(id).hold <= 0), ...S.doubted.filter(id => !S.party.includes(id) && this.P(id).flags.putHold <= 0)])];
  }
  onBoat() { return this.H.on ? this.S.behind.filter(id => this.P(id).hold > 0) : []; }
  // did you leave them with something, or with the truth? It is what they remember
  leftWell(id) { const g = this.S.gave; return this.left.includes(id) && g.told !== 'lie' && (g.food || g.blankets || this.S.monitor === id || g.told === 'truth'); }
  // a token that stands for lines of the dawn; null if it is not one
  dawnLines(key, ctx) {
    const S = this.S; const E = this.D.ending; const W = E.dawn; const each = (ids, f) => ids.flatMap((id, i) => this.say(f(W.people[id] || {}, id, i), { ...this.about(id), own: id }));
    switch (key) {
      case 'iceSeen': return each(this.onIce().slice(0, W.seen), q => q.seen);
      case 'iceMet': return each(this.onIce().slice(0, W.met), q => q.ice);
      case 'boat': return each(this.onBoat().slice(0, W.boat), (q, id, i) => (this.P(id).flags.putOut ? W.putOut[i % W.putOut.length] : this.left.includes(id) && S.gave.told === 'lie' ? W.lied[i % W.lied.length] : this.leftWell(id) ? q.kind : q.cold));
      case 'riseFar': return this.say(W.far[this.seed % W.far.length], ctx);
      case 'riseNear': return this.say(W.near[this.seed % W.near.length], ctx);
      case 'cold': { // what each of them says when the marshal asks
        const C = E.arrival.gate.cold; const n = {};
        return this.comps().flatMap(id => { const k = this.saysCold(id) ? 'cold' : S.wear === id ? 'coat' : this.P(id).hold > 0 ? 'unsure' : 'no'; n[k] = (n[k] || 0) + 1; return this.say(C[k][(this.seed + n[k]) % C[k].length], this.about(id)); });
      }
      case 'callers': return this.helped().slice(0, 2).flatMap(h => this.say(h.says, ctx));
      default: return W.views[key] ? this.say(W.views[key], ctx) : null;
    }
  }
  // you call one person: with what matters to them, by name, or with the bell. then(did they turn around, what was said)
  callOne(id, title, tries, lead, then) {
    const S = this.S; let say = [];
    if (this.comp(id).matters) { // one of these is theirs
      const rest = this.D.companions.filter(c => c.matters && c.id !== id).map(c => c.id); say = [id];
      while (say.length < 3 && rest.length) say.push(rest.splice(Math.floor(this.snow() * rest.length), 1)[0]);
      for (let i = say.length - 1; i > 0; i--) { const j = Math.floor(this.snow() * (i + 1)); [say[i], say[j]] = [say[j], say[i]]; }
    }
    S.walk = { id, say, left: tries, tries }; this.callScreen(title, lead, then);
  }
  callScreen(title, paras, then) {
    const S = this.S; const E = this.D.ending; const C = E.call; const W = this.H.walk; const w = S.walk; const id = w.id; const p = this.P(id); const own = { ...this.about(id), own: id }; const mine = this.comp(id).matters;
    const choices = w.say.map(x => ({ id: 'say_' + x, label: this.comp(x).matters.label, hint: x === id && p.flags.knows ? this.fmt(W.told, { actor: id }) : '' }));
    if (!mine) choices.push({ id: 'name', label: this.fmt(W.name, { actor: id }), hint: 'It only helps if they trust you.' });
    if (S.items.bell) choices.push({ id: 'bell', label: this.fmt(W.bell.label, { vars: { n: S.uses.bell } }), hint: C.bellHint });
    this.show({ type: 'scene', title, stage: E.arrival.stage, cine: 'scene', paras, choices }, ch => {
      const back = lines => { S.walk = null; then(true, this.say(lines, own)); };
      if (ch === 'bell') { this.applyFx([{ op: 'use', item: 'bell' }], {}); return back(this.turn('callBell', C.bell)); }
      const right = ch === 'say_' + id; const trust = p.bond >= 1 || (right && p.bond >= 0 && (S.party.includes(id) || S.walked.includes(id) || this.leftWell(id)));
      if ((right || ch === 'name') && (trust || this.snow() < (right ? W.doubt : W.nameChance))) return back(right && (E.dawn.people[id] || {}).back ? E.dawn.people[id].back : this.turn('callBack', C.back));
      w.left -= 1; if (!right) w.say = w.say.filter(x => 'say_' + x !== ch);
      const said = this.say(this.turn(right || ch === 'name' ? 'callNotYou' : 'callWrong', right || ch === 'name' ? C.notYou : C.wrong), own);
      if (w.left > 0) return this.callScreen(title, said, then);
      S.walk = null; then(false, [...said, ...this.say(C.lost, own)]);
    });
  }
  // whoever the Sleeper has in your car does not take the ferry. Said before they are gone; the last ones are the first you call
  followOut() {
    const S = this.S; const E = this.D.ending; const L = E.call.leave; const over = this.H.on ? this.comps().filter(id => this.P(id).hold <= 0) : [];
    return over.flatMap((id, i) => { const said = this.say(L[i % L.length], this.about(id)); this.gone(id, E.arrival.gate.talk.line); S.walked.unshift(id); S.oneOver = null; return said; });
  }
  // you let the ferry go and call the people you lost, one by one. Whoever trusts you in the car stays and helps
  callIce() {
    const S = this.S; const C = this.D.ending.call; const lead = this.followOut(); const best = this.resolve('highBond', {})[0]; const friend = best && this.P(best).bond >= 2 && !this.isOver(best) ? best : null;
    S.call = { ids: this.onIce().slice(0, C.most), at: 0, friend }; this.callNext([...lead, ...this.say(C.open, this.about(friend || undefined))]);
  }
  callNext(lead) {
    const S = this.S; const C = this.D.ending.call; const c = S.call; const id = c.ids[c.at];
    if (!id) return this.callEnd(lead);
    this.callOne(id, C.title, C.tries + (c.friend ? C.friendTries : 0) + (this.P(id).flags.knows ? 1 : 0), [...lead, ...this.say(C.hail, this.about(id)), ...this.say((this.D.ending.dawn.people[id] || {}).ice, { ...this.about(id), own: id })], (back, lines) => {
      if (back) {
        S.returned.push(id); S.walked = S.walked.filter(x => x !== id); S.behind = S.behind.filter(x => x !== id); S.doubted = S.doubted.filter(x => x !== id);
        const e = S.ledger.find(l => l.name === this.P(id).name); if (e) e.line += ' ' + C.line; else S.ledger.push({ name: this.P(id).name, line: C.line });
      }
      c.at += 1; this.callNext(lines);
    });
  }
  // whoever knows every name of 1911 goes on with those. If not: it needs them there. Half of yours have to turn, and there have to be enough of you shouting for the rest to hear
  callEnd(lead) {
    const S = this.S; const C = this.D.ending.call; const c = S.call; const n = S.returned.length;
    S.over = this.test({ allPages: true }, {}) ? 'the_names' : !n ? 'the_ice' : n * 2 >= c.ids.length && n + this.helped().length + (c.friend ? 1 : 0) >= C.voices ? 'it_sleeps' : 'by_name';
    this.cont({ title: C.title, stage: this.D.ending.arrival.stage, cine: 'scene', paras: lead }, this.endFail);
  }

  endArrival() {
    const S = this.S; const E = this.D.ending; const a = E.arrival; S.phase = 'ending';
    if (this.H.on && !S.counted) S.oneOver = this.comps().find(id => this.P(id).hold <= 0) || null; // the Sleeper has somebody in your car
    if (S.stayed) return this.endStayed();
    if (this.test(a.refused.if, {})) { S.over = a.refused.ending; return this.endFail(); } // the car speaks for itself
    const gate = S.counted; if (!gate && (this.comps().length || [...a.gate.first, ...a.gate.more].some(c => this.test(c.if, {})))) return this.gate();
    const comps = this.comps(); const names = this.names(comps);
    const seat = !comps.length ? a.seats.alone : (comps.length >= this.seatsIn() ? a.seats.full : a.seats.few);
    const said = { ...this.about(), names };
    const paras = [...(gate ? [] : this.comeIn(said)), ...(S.flags.askedThem ? [] : this.say(seat, said))];
    if (S.flags.promisedDriver && !S.flags.askedThem) paras.push(...this.say(a.promisedDriver, said));
    if (S.flags.askedThem) { // they came down the hill: they are not missing any more
      const came = this.helped(); S.ledger = S.ledger.filter(l => !came.some(h => h.ledger === l.name));
      for (const h of came) { const m = S.marks.find(x => x.id === h.flag); if (m && !m.came) m.came = E.helpersCame; }
    } else paras.push(...this.say(a.close, said));
    if (this.wronged().length) S.flags.oneShort = true;
    const bad = E.bad.find(b => this.test(b.if, {}));
    const kept = this.kept(); if (!bad && kept.length) paras.push(...this.say(a.glove, { ...said, ...this.about(kept[0]), names }));
    if (!bad) paras.push(...this.say(a.dawn, said));
    const epilogues = bad && bad.replacesEpilogues ? [] : comps.filter(id => !this.isOver(id)).map(id => {
      const c = this.D.companions.find(x => x.id === id);
      const ep = c.epilogues.find(e => this.test(e.if, { person: this.P(id) }));
      return { name: c.name, id: ep.id, text: this.sayBoth(ep.text, this.secretEnd(id), { ...this.about(id), own: id }).join('\n') };
    });
    const ledger = this.truth(this.ledgerOut(), true);
    const player = bad && bad.replacesPlayer ? null : this.sayText(E.player.find(p => this.test(p.if, {})).text, said);
    this.show({ type: 'ending', result: bad ? bad.id : 'arrived', title: bad ? bad.title : 'Port Ansel', stage: a.stage, paras, bad: bad ? this.say(bad.text, this.clear({ ...(['save_a_seat', 'one_over'].includes(bad.id) ? { ...this.about(S.oneOver), names } : said), own: bad.id === 'one_short' ? this.wronged()[0] : undefined })) : null,
      ledgerTitle: E.ledger.title, ledgerIntro: this.sayText(S.ledger.length || S.oneOver ? E.ledger.intro : E.ledger.empty), ledger, epilogues, player, road: this.roadOut(bad && bad.why, bad && bad.id === 'save_a_seat' ? S.oneOver : null), seed: this.seed, choices: [] }, null);
  }
  secretEnd(id) { const f = this.P(id).flags; const s = this.comp(id).secret; const b = this.P(id).bond; return s && f.kept && b >= 0 ? s.kept : (s && f.told && b <= 0 ? s.told : ''); }
  // "What it came to": every mark of the run, with what it led to, or that nothing came of it
  // `why`: what brought an ending about, when no mark says it
  roadOut(why, who) { return [...this.S.marks.filter(m => m.came), ...(why ? [{ day: 0, text: this.fmt(why.text, { actor: who }), came: why.came }] : [])].map(m => ({ day: m.day, text: m.text, came: m.came })); }
  // you held the bridge and the car went on without you: they arrive, you do not
  endStayed() {
    const S = this.S; const E = this.D.ending; const x = E.stayed; const comps = this.comps(); const names = this.names(comps);
    const ledger = this.ledgerOut(); ledger.push({ name: 'You', line: this.fmt(x.line, { names }) }); this.truth(ledger, true, false); // you were not on the ferry to see who left it
    // each has their own line; those who had stopped trusting you share a list, and no line is used twice
    let low = 0; const epilogues = comps.map(id => { const c = this.comp(id);
      if (this.isOver(id)) return { name: c.name, id: id + '_over', text: this.sayText(x.over, this.about(id)) };
      return this.P(id).bond >= 0 ? { name: c.name, id: id + '_stayed', text: this.sayText(c.stayed, { ...this.about(id), own: id, names }) } : { name: c.name, id: id + '_stayed_low', text: this.sayText(x.low[low++], { ...this.about(id), own: id, names }) };
    });
    this.show({ type: 'ending', result: 'you_stayed', title: x.title, stage: x.stage, paras: this.say(x.text, { ...this.about(), names }), bad: null,
      ledgerTitle: E.ledger.title, ledgerIntro: this.sayText(E.ledger.intro), ledger, epilogues, player: null, road: this.roadOut(), seed: this.seed, choices: [] }, null);
  }
  endFail() {
    const S = this.S; const E = this.D.ending; const f = { ...E.fail[S.over], ...(S.dest ? this.D.places.fail[S.over] : {}) }; S.phase = 'ending'; // away from the sea some of them end in other words
    const best = this.resolve('highBond', {})[0];
    const back = S.returned[0]; const ctx = { names: best ? this.P(best).short : 'nobody', ...(back ? { own: back, vars: { returned: this.P(back).short } } : {}) };
    const paras = this.say(f.text, { ...this.about(best), ...ctx }); if (f.ferry) this.followOut();
    const ledger = this.ledgerOut();
    if (f.others) for (const id of this.comps()) ledger.push({ name: this.P(id).name, line: this.fmt(f.others, ctx) }); // they were in the car
    ledger.push({ name: 'You', line: S.fates[S.over] || this.fmt(f.line, ctx) }); this.truth(ledger, !!f.there, false);
    if (f.wakes && this.H.on) for (const id of this.onIce()) { const e = ledger.find(l => l.name === this.P(id).name); if (e) e.line += ' ' + f.wakes; } // it lets go of them
    if (f.after) ledger.push({ name: 'You', line: f.after });
    this.show({ type: 'ending', result: S.over, title: f.title, stage: f.stage, paras, bad: null,
      ledgerTitle: E.ledger.title, ledgerIntro: this.sayText(S.dest ? this.D.places.ledger.intro : E.ledger.intro), ledger, epilogues: f.ferry ? this.comps().map(id => ({ name: this.P(id).name, id: id + '_ferry', text: this.sayText(S.call && S.call.friend === id ? E.call.stayed : f.ferry, {}) })) : [], player: null, road: this.roadOut(f.why), seed: this.seed, choices: [] }, null);
  }
}

function loadData(dir) {
  const fs = require('fs'); const rd = n => JSON.parse(fs.readFileSync(`${dir}/${n}.json`, 'utf8'));
  return { config: rd('config'), companions: rd('companions'), openings: Object.fromEntries(OPENINGS.filter(id => fs.existsSync(`${dir}/opening_${id}.json`)).map(id => [id, rd('opening_' + id)])), map: rd('map'), events: [...rd('events'), ...['events_more', 'events_call', 'events_stops', 'events_1911', 'events_ends', 'events_last'].flatMap(n => (fs.existsSync(`${dir}/${n}.json`) ? rd(n) : []))], parts: fs.existsSync(`${dir}/parts.json`) ? rd('parts') : null, ending: rd('ending'), scavenge: rd('scavenge'), unlocks: rd('unlocks'), names1911: rd('names1911'), places: rd('places') };
}
module.exports = { Game, loadData, allBuilt };
