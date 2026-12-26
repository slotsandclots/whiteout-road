// Checks data/events.json: known keys, conditions, effects and ids, that every flag tested is set somewhere,
// that no event names a companion, and that spoken lines will get the right voice.
// Usage: node reference/validate_events.js
'use strict';
const path = require('path'); const { Game, loadData, allBuilt } = require('./engine.js');
const data = loadData(path.join(__dirname, '..', 'data')); const errs = [];
const built = allBuilt(data); data.events = [...data.events, ...built]; // every part with every other part it can meet
const ids = list => data.config[list].map(x => x.id);
const allIds = new Set(data.events.map(e => e.id));
const DECKS = ['stop', 'road', 'night', 'twist', 'special'];
const CONDS = ['skill', 'flaw', 'noFlaw', 'scavSkill', 'scavFlaw', 'noScavFlaw', 'actorFlaw', 'noActorFlaw', 'noActorSkill', 'item', 'noItem', 'res', 'minScav', 'minCompanions', 'maxCompanions', 'minWatch', 'maxWatch', 'camp', 'weather', 'moraleMax', 'flag', 'noFlag', 'nodeType', 'notStop', 'ledgerMax',
  'actorBondMin', 'actorBondMax', 'anyBondMin', 'anyBondMax', 'noBondMin', 'resMax', 'dayMax', 'otherFlag', 'actorChild', 'actorAwake', 'asleepBeside', 'dayMin', 'anyHurt', 'markBefore', 'carMin', 'carMax', 'freeSeat', 'leftBehind', 'guest', 'left', 'notLeft', 'leftClash', 'leftOdd', 'leftRefuses', 'actorOver', 'putOutMin', 'putOutMax', 'helpedMin', 'overKept', 'aloneOrMorale', 'overAboard', 'secret', 'actorHoldMin', 'actorHoldMax', 'actorKnows', 'actorMatters', 'actorSaysCold', 'actorWears', 'actorInBook', 'coatFree', 'uses', 'anyHoldMax', 'walkedMin', 'iceMin', 'iceMax', 'allPages', 'dest', 'flagMin', 'flagMax', 'actorHurt'];
const FX = { res: ['res', 'n'], hours: ['n'], loseHalf: ['res'], fuelToCost: [], item: ['item'], loseItem: ['item'], bond: ['who', 'n'], morale: ['n'], hurt: ['who'], heal: ['who'], tired: ['who'], hunger: ['who', 'n'], kill: ['who', 'line'], ledger: ['name', 'line'], ledgerAmend: ['text'], flag: ['flag'], pflag: ['who', 'flag'], car: ['n'], fail: ['ending'], unflag: [], fate: ['ending', 'line'], mark: ['id', 'text'], came: ['text'], gone: ['who', 'line'], putOut: ['who', 'line'], join: ['who'], leave: ['who'], lost: ['who'], stay: [], camp: ['camp'], next: ['event'], offLedger: ['name'], hold: ['who', 'n'], wear: ['who'], write: ['who'], use: ['item'], page: ['page'] };
const WHO = /^(actor|others|other|random|player|all|everyone|guard|watcher|lowBond|highBond|lowHold|hurt|secret|left|clash|(flaw|skill|scavFlaw|id):\w+)$/;
const TOKENS = ['actor', 'other', 'random', 'medic', 'dead', 'place', 'day', 'names', 'left', 'find', 'truth', 'expose', 'recalls', 'home', 'answers', 'arrivals', 'roll', 'letter', 'met', 'leftName', 'stays', 'ride', 'cross', 'lost', 'lostName', 'clash', 's', 'es', 'ies', 'is', 'has', 'they', 'their', 'them'];
const keys = (o, allowed, where) => { for (const k of Object.keys(o)) if (!allowed.includes(k)) errs.push(`${where}: unknown key "${k}"`); };
// flags set by the engine itself, by an event, or by an opening
const setFlags = new Set(['oneShort', 'leftAtGate', 'saidAll', 'hosted', 'case', 'caseLeft']); const marks = new Set(); // a mark sets the flag of the same name
const collect = o => { if (o && typeof o === 'object') { if (o.op === 'flag') setFlags.add(o.flag); if (o.op === 'mark') { marks.add(o.id); setFlags.add(o.id); } if (o.mark) (o.flags || []).forEach(f => setFlags.add(f)); Object.values(o).forEach(collect); } };
collect(data.events); collect(data.openings); collect(data.ending);
for (const o of Object.values(data.openings)) for (const f of (o.start || {}).flags || []) setFlags.add(f);
const names = new Set();
for (const id of Object.keys(data.openings)) for (const c of new Game(data, 1, id).D.crew) names.add(c.short.toLowerCase());
const who = (v, w) => { for (const p of String(v).split('|')) if (!WHO.test(p)) errs.push(`${w}: who "${p}"`); };
const cond = (c, w) => { for (const [k, v] of Object.entries(c || {})) {
  if (!CONDS.includes(k)) errs.push(`${w}: unknown condition "${k}"`);
  if (/skill/i.test(k) && !ids('skills').includes(v)) errs.push(`${w}: skill ${v}`);
  if (/flaw/i.test(k) && !ids('flaws').includes(v)) errs.push(`${w}: flaw ${v}`);
  if (k === 'markBefore') for (const x of v) if (!marks.has(x)) errs.push(`${w}: nothing marks "${x}"`);
  if ((k === 'item' || k === 'noItem') && !ids('items').includes(v)) errs.push(`${w}: item ${v}`);
  if (k === 'res' || k === 'resMax') for (const r of Object.keys(v)) if (!ids('resources').includes(r)) errs.push(`${w}: resource ${r}`);
  if (k === 'uses') for (const x of Object.keys(v)) if (!ids('items').includes(x)) errs.push(`${w}: item ${x}`);
  if (k === 'camp') for (const x of v) if (!ids('camps').includes(x)) errs.push(`${w}: camp ${x}`);
  if (k === 'weather') for (const x of v) if (!ids('weather').includes(x)) errs.push(`${w}: weather ${x}`);
  if (k === 'dest') for (const x of [].concat(v)) if (x !== 'port' && !data.places.places.some(p => p.id === x)) errs.push(`${w}: there is no place "${x}" to go to`);
  if (k === 'flagMin' || k === 'flagMax') { keys(v, ['n', 'of'], w); for (const f of v.of) if (!setFlags.has(f)) errs.push(`${w}: flag "${f}" is never set`); }
  if ((k === 'flag' || k === 'noFlag') && !setFlags.has(v)) errs.push(`${w}: flag "${v}" is never set`);
} };
// spoken text is a list of lines, each starting with who says it: "@you ...", "@actor ...", "@other|you ...", "@coat ..."
const ROLES = ['you', 'us', 'self', 'alone', 'actor', 'other', 'random', 'left', 'clash', 'medic', 'met', 'own'];
const cast = JSON.parse(require('fs').readFileSync(path.join(__dirname, '..', 'data', 'voices.json'), 'utf8')).cast;
const strangers = data.config.speakers || {};
for (const s of Object.keys(strangers)) if (!cast[s]) errs.push(`speaker "${s}" has no voice in voices.json`);
const said = (list, w, people) => {
  if (!Array.isArray(list)) return errs.push(`${w}: must be a list of spoken lines; there is no narrator`);
  for (const l of list) {
    if (l && typeof l === 'object') { keys(l, ['if', 'text'], w); cond(l.if, w); said([].concat(l.text), w, people); continue; }
    if (/^\{\w+\}$/.test(l) || l.startsWith('# ')) continue;
    const m = l.match(/^@([\w|]+) (.+)$/); if (!m) { errs.push(`${w}: nobody says "${l}"`); continue; }
    for (const s of m[1].split('|')) if (!ROLES.includes(s) && !strangers[s] && !(people || []).includes(s) && s !== guest) errs.push(`${w}: unknown speaker @${s}`);
    if (/"[^"]*$/.test(m[2].replace(/"[^"]*"/g, ''))) errs.push(`${w}: unbalanced quotes`);
  }
};
let guest = null; // the person an event is about, who may be named and may speak in it
const text = (t, w, silent) => {
  if (Array.isArray(t)) { if (!silent) said(t, w); return t.forEach(l => text(l, w, silent)); }
  if (t && typeof t === 'object') { keys(t, ['if', 'text'], w); cond(t.if, w); return text(t.text, w, silent); } // only when the condition holds
  if (typeof t !== 'string' || !t) return errs.push(`${w}: missing text`);
  for (const m of t.matchAll(/\{(\w*)\}/g)) if (!TOKENS.includes(m[1])) errs.push(`${w}: token {${m[1]}}`);
  for (const m of t.toLowerCase().matchAll(/[a-z]+/g)) if (names.has(m[0]) && m[0] !== guest) errs.push(`${w}: names a companion ("${m[0]}"); crews differ by opening, use {actor}`);
  if ((t.match(/"/g) || []).length % 2) errs.push(`${w}: unbalanced quotes`);
};
{
  const names = [...data.map.nodes, ...data.map.places].map(n => n.name);
  for (const p of data.map.places) if (data.map.places.filter(q => q.id === p.id).length > 1 || !data.map.gen.fuel[p.type]) errs.push(`place ${p.id}: used twice, or no fuel for its type`);
  for (const n of [...data.map.places, ...data.map.sides]) for (const x of n.own || []) { const e = data.events.find(q => q.id === x); if (!e || e.deck !== 'stop' || !e.if.nodeType.includes(n.type)) errs.push(`${n.name}: "own" names ${x}, which is not a stop on a ${n.type}`); }
  for (const t of Object.keys(data.map.gen.fuel)) text(data.config.lines.nextDoor[t], 'nextDoor ' + t);
  for (const n of data.map.sides) {
    const w = 'side ' + n.name; keys(n, ['name', 'type', 'shape', 'desc', 'hint', 'own'], w); text(n.desc, w); if (!n.hint) errs.push(`${w}: no hint`); if (!n.shape) errs.push(`${w}: no shape`);
    if (names.includes(n.name)) errs.push(`${w}: used twice`); names.push(n.name);
    if (!data.scavenge.sites[n.type]) errs.push(`${w}: type ${n.type}`);
  }
}
for (const g of data.config.alike) for (const x of g.events) if (!data.events.some(e => e.id === x)) errs.push(`alike ${g.id}: no event ${x}`);
const seen = new Set();
for (const e of data.events) {
  guest = e.meets === 'guest' ? e.if.guest : e.id.startsWith('y_') ? 'irene' : null; // Cora Dahl was Irene's grandmother
  const w = e.id; if (seen.has(w)) errs.push(`${w}: used twice`); seen.add(w);
  keys(e, ['id', 'deck', 'title', 'stage', 'if', 'weight', 'actor', 'text', 'choices', 'weightByExposure', 'markedBonus', 'weightIfMoraleMax', 'weightIfFlag', 'answers', 'meets', 'hears', 'other', 'see', 'glimpse', 'notAt', 'skip', 'late'], w); if (e.skip && (!e.if || !allIds.has(e.skip))) errs.push(`${w}: skip ${e.skip}`); for (const x of e.notAt || []) if (![...data.map.places, ...data.map.sides].some(p => p.name === x)) errs.push(`${w}: no place called "${x}"`); if ((e.deck === 'stop') !== !!e.glimpse) errs.push(`${w}: every stop, and nothing else, has a glimpse`); if (e.glimpse) text(e.glimpse, w + ' glimpse'); if (e.other && e.other !== 'asleep') errs.push(`${w}: other ${e.other}`);
  for (const a of e.answers || []) { keys(a, ['mark', 'flags', 'text', 'met', 'friend', 'see', 'voice', 'chance', 'guest'], w + ' answers'); if (!marks.has(a.mark)) errs.push(`${w}: answers "${a.mark}", which nothing marks`); if (a.text) text(a.text, w); }
  if (e.meets && !['left', 'guest'].includes(e.meets)) errs.push(`${w}: meets ${e.meets}`);
  if (e.weightIfFlag && (!setFlags.has(e.weightIfFlag[0]) || !(e.weightIfFlag[1] > 0))) errs.push(`${w}: weightIfFlag ${e.weightIfFlag}`);
  if (e.hears && e.hears !== 'left') errs.push(`${w}: hears ${e.hears}`);
  if (!DECKS.includes(e.deck)) errs.push(`${w}: deck ${e.deck}`);
  if (!ids('stages').includes(e.stage)) errs.push(`${w}: stage ${e.stage}`);
  if (!(e.weight > 0)) errs.push(`${w}: weight`);
  if (e.actor) who(e.actor, w);
  cond(e.if, w); text(e.title, w); said(e.text, w); text(e.text, w);
  if (!e.answers && !e.choices.some(c => !c.requires)) errs.push(`${w}: no choice is always open`);
  if (new Set(e.choices.map(c => c.id)).size !== e.choices.length) errs.push(`${w}: two choices share an id`);
  for (const c of e.choices) {
    const cw = `${w}/${c.id}`; keys(c, ['id', 'label', 'requires', 'outcomes', 'actor', 'hideIfLocked', 'keepActor', 'hint'], cw); if (c.hint) text(c.hint, cw, true);
    text(c.label, cw, true); cond(c.requires, cw); if (c.actor) who(c.actor, cw);
    if (!c.outcomes.length) errs.push(`${cw}: no outcomes`);
    for (const [i, o] of c.outcomes.entries()) {
      const ow = `${cw}#${i + 1}`; keys(o, ['text', 'fx', 'w', 'cine', 'if', 'actor', 'see'], ow); if (o.actor) who(o.actor, ow); said(o.text, ow); text(o.text, ow); cond(o.if, ow);
      if (!['vignette', 'scene', 'death'].includes(o.cine)) errs.push(`${ow}: cine ${o.cine}`);
      if (!(o.w > 0)) errs.push(`${ow}: w`);
      for (const f of o.fx) {
        if (!FX[f.op]) { errs.push(`${ow}: op "${f.op}"`); continue; }
        for (const k of FX[f.op]) if (f[k] === undefined) errs.push(`${ow}: ${f.op} needs "${k}"`);
        if (f.who) who(f.who, ow); if (f.line) text(f.line, ow);
        if (f.op === 'mark' || f.op === 'came') text(f.text, ow); if (f.op === 'came' && f.id && !marks.has(f.id)) errs.push(`${ow}: came "${f.id}", which nothing marks`);
        if (f.op === 'page' && !data.names1911.pages.some(q => q.id === f.page && q.event === e.id)) errs.push(`${ow}: page ${f.page} does not belong to this event`);
        if (f.res) for (const r of [].concat(f.res)) if (!ids('resources').includes(r)) errs.push(`${ow}: resource ${r}`);
        if (f.item && !ids('items').includes(f.item)) errs.push(`${ow}: item ${f.item}`);
        if (f.op === 'next' && !allIds.has(f.event)) errs.push(`${ow}: next ${f.event}`);
        if (f.camp && !ids('camps').includes(f.camp)) errs.push(`${ow}: camp ${f.camp}`);
        if (f.ending && !data.ending.fail[f.ending]) errs.push(`${ow}: ending ${f.ending}`);
      }
    }
  }
}
// somebody who is alone still has to hear something: the new stops and events, and all that is built
{
  const g = new Game(data, 1, 'wreck'); const ctx = { scav: ['player'], actor: 'player', random: 'player', other: null };
  const mine = new Set([...built.map(e => e.id), ...['events_stops', 'events_ends', 'events_last'].flatMap(f => JSON.parse(require('fs').readFileSync(path.join(__dirname, '..', 'data', f + '.json'), 'utf8'))).map(e => e.id)]);
  for (const e of data.events) if (mine.has(e.id) && !(e.if || {}).minCompanions) {
    if (!g.say(e.text, ctx).length) errs.push(`${e.id}: nothing is said when the player is alone`);
    for (const c of e.choices) if (!(c.requires || {}).minCompanions) for (const [i, o] of c.outcomes.entries()) if (!g.say(o.text, ctx).length) errs.push(`${e.id}/${c.id}#${i + 1}: nothing is said when the player is alone`);
  }
}
guest = null;
{ // places.json: where a run can end. Everybody has a place they want and words in each of them, and every road there ends
  const X = data.places, crew = Object.keys(data.openings).flatMap(id => new Game(data, 1, id).D.crew), people = [...new Set([...data.companions, ...crew].map(c => c.id))], to = ['port', ...X.places.map(p => p.id)];
  text(X.title, 'places'); for (const [k, v] of [['text', X.text], ['port', X.port.go], ...X.leaves.map(l => ['leaves', l]), ['ledger', X.ledger.intro]]) (Array.isArray(v) ? said : text)(v, 'places ' + k);
  for (const id of people) { const v = X.wants[id]; if (!v || !to.includes(v.to)) errs.push(`places: ${id} wants to go nowhere we know`); else said(v.text, `places wants ${id}`, people); }
  for (const id of Object.keys(X.wants)) if (!people.includes(id)) errs.push(`places wants: there is no "${id}"`);
  for (const t of new Set(data.map.places.filter(p => p.coast).map(p => p.type))) { if (!(X.inland[t] || []).length) errs.push(`places inland: nothing to put in place of a ${t} by the sea`); }
  for (const [t, list] of Object.entries(X.inland)) for (const n of list) { said(n.desc, `inland ${n.name}`); if (!n.hint) errs.push(`inland ${n.name}: no hint`); if ([...data.map.nodes, ...data.map.places, ...data.map.sides].some(q => q.name === n.name)) errs.push(`inland ${n.name}: used twice`); }
  // what the words of the place itself can count on: the events that lead to one another from its start
  for (const p of X.places) {
    const w = `place ${p.id}`, from = new Set([p.start]);
    for (const id of from) { const e = data.events.find(q => q.id === id); if (!e) { errs.push(`${w}: no event ${id}`); continue; } if (e.skip) from.add(e.skip); for (const c of e.choices) for (const o of c.outcomes) for (const f of o.fx) if (f.op === 'next') from.add(f.event); }
    for (const [k, v] of [['go', p.go], ['tip', p.tip], ['lastLeg', p.lastLeg], ...p.hear.map(h => ['hear', h]), ...p.low.map(l => ['low', l])]) said(v, `${w} ${k}`);
    for (const id of people) if (!p.people[id]) errs.push(`${w}: nothing for ${id}`); else said(p.people[id], `${w} ${id}`, people);
    for (const id of Object.keys(p.people)) if (!people.includes(id)) errs.push(`${w}: there is no "${id}"`);
    if (Object.keys(p.ends[p.ends.length - 1].if || {}).length || p.ends.slice(0, -1).some(e => !Object.keys(e.if || {}).length)) errs.push(`${w}: the last ending, and only the last, must be open to everybody`);
    for (const e of p.ends) { const ew = `${w} ${e.id}`; keys(e, ['id', 'if', 'title', 'stage', 'noAfter', 'after', 'see', 'text', 'why'], ew); if (e.after) e.after.forEach(l => said([].concat(l), ew)); cond(e.if, ew); text(e.title, ew); said(e.text, ew); if (!ids('stages').includes(e.stage)) errs.push(`${ew}: stage ${e.stage}`); if (!data.unlocks.results[e.id]) errs.push(`${ew}: no words for it in unlocks.json`); }
  }
  for (const [k, f] of Object.entries(X.fail)) { if (!data.ending.fail[k]) errs.push(`places fail: there is no "${k}"`); said(f.text, `places fail ${k}`); }
}
{ // 1911: every page has its event and is found there, every name is there once, and all of them are read at the end
  const N = data.names1911; const all = N.pages.flatMap(p => p.names); const end = data.ending.fail.the_names.text.filter(l => /^@(you|marshal) /.test(l)).join(' ');
  for (const p of N.pages) { const w = `page ${p.id}`; keys(p, ['id', 'event', 'title', 'letter', 'names'], w); const e = data.events.find(q => q.id === p.event);
    if (!e) { errs.push(`${w}: no event ${p.event}`); continue; }
    if (!e.choices.some(c => !c.requires && c.outcomes.every(o => o.fx.some(f => f.op === 'page')))) errs.push(`${w}: no choice in ${p.event} is always open and always gives the page`);
    for (const c of e.choices) for (const o of c.outcomes) if (o.text.includes('{letter}') !== o.fx.some(f => f.op === 'page')) errs.push(`${w}: ${c.id} must have both the letter and the page, or neither`); }
  for (const e of data.events) if (e.id.startsWith('y_') && !N.pages.some(p => p.event === e.id)) errs.push(`${e.id}: no page belongs to it`);
  for (const n of all) if (all.filter(x => x === n).length > 1 || !end.includes(n + '.')) errs.push(`1911: ${n} is there twice, or is not read at the end`);
  const crews = new Set([...data.companions, ...Object.values(data.openings).flatMap(o => o.crew || [])].flatMap(c => [c.short, c.name].filter(Boolean)));
  for (const n of all) if (crews.has(n)) errs.push(`1911: ${n} is somebody you can travel with`);
  for (const d of N.days) if (!(d >= 1 && d <= data.map.gen.stops.length)) errs.push(`1911: there is no road on day ${d}`);
}
for (const g of data.config.guest.people) {
  const w = `guest ${g.id}`; keys(g, ['id', 'from', 'ledgerLeft', 'recalls'], w); text(g.ledgerLeft, w, true); if (g.recalls) said(g.recalls, w, [g.id]);
  if (!((data.openings[g.from] || {}).crew || []).some(c => c.id === g.id && c.name && c.stayed && c.epilogues)) errs.push(`${w}: not somebody new in the opening "${g.from}"`);
  if (!data.events.some(e => e.id === 'g_' + g.id && e.meets === 'guest' && e.if.guest === g.id)) errs.push(`${w}: no event g_${g.id}`);
}
for (const id of Object.keys(data.openings)) if (!new Game(data, 1, id).guest) errs.push(`${id}: nobody to meet on the road`);
for (const id of Object.keys(data.openings)) { const o = data.openings[id], crew = new Game(data, 1, id).D.crew, all = crew.map(c => c.id);
  for (const c of crew) { for (const k of ['look', 'ask', 'stayed', ...(c.refuses && c.refuses.length ? ['refuseText'] : []), ...(c.boardText ? ['boardText'] : [])]) said(c[k], `${id} ${c.id} ${k}`, all);
    for (const e of c.epilogues) said(e.text, `${id} ${c.id} ${e.id}`, all); for (const k of c.secret ? ['find', 'truth', 'expose', 'kept', 'told'] : []) said(c.secret[k], `${id} ${c.id} secret ${k}`, all); }
  for (const [k, v] of [['survivors.intro', o.survivors.intro], ['survivors.after', o.survivors.after], ['carReveal', o.carReveal], ['salvage.intro', o.salvage.intro], ['salvage.lurch', o.salvage.lurch], ['boarding.intro', o.boarding.intro], ['boarding.full', o.boarding.full],
    ...(o.dilemma ? [['dilemma', o.dilemma.text], ...o.dilemma.choices.map(x => ['dilemma ' + x.id, x.text])] : []), ...(o.loads || []).map(x => ['load ' + x.id, x.text]), ...o.salvage.options.map(x => ['salvage ' + x.id, x.text]), ...Object.entries(o.lastLook).map(([q, x]) => ['lastLook ' + q, x])]) said(v, `${id} ${k}`, all); }
{ // hold (config.json): every spoken text in it, the finds, and what each companion would come back for
  const H = data.config.hold; const everybody = Object.keys(data.openings).flatMap(id => new Game(data, 1, id).D.crew); const people = [...new Set(everybody.map(c => c.id))]; const isLine = x => typeof x === 'string' && /^[@#{]/.test(x);
  const walk = (x, w) => { if (Array.isArray(x)) { if (x.some(isLine) || x.some(y => y && y.text && !y.fx)) said(x, w, people); else x.forEach((y, i) => walk(y, `${w} ${i}`)); } else if (x && typeof x === 'object') for (const [k, y] of Object.entries(x)) walk(y, `${w} ${k}`); };
  walk(H, 'hold'); for (const id of Object.values(H.power)) if (!people.includes(id)) errs.push(`hold power: no "${id}"`);
  for (const x of [...H.cb.calls, ...H.names.calls]) for (const f of x.fx) { if (!FX[f.op]) errs.push(`hold calls: op "${f.op}"`); else for (const k of FX[f.op]) if (f[k] === undefined) errs.push(`hold calls: ${f.op} needs "${k}"`); if (f.who) who(f.who, 'hold calls'); if (f.res && !ids('resources').includes(f.res)) errs.push(`hold calls: resource ${f.res}`); }
  if (new Set(H.cb.calls.map(x => x.id)).size !== H.cb.calls.length || H.cb.calls.some(x => !(x.w > 0))) errs.push('hold cb: two calls share an id, or one has no weight');
  if (H.names.calls.length !== data.config.items.find(i => i.id === 'wallets').uses) errs.push('hold names: not one call for every wallet');
  for (const i of data.config.items) if (i.strange) { said(i.found, `item ${i.id}`); if (!i.openingOnly) said(i.later, `item ${i.id} later`); }
  for (const c of [...data.companions, ...everybody]) { const M = c.matters; if (!M || !M.label) { errs.push(`${c.id}: no "matters"`); continue; } said(M.tell, `${c.id} matters`, people); said(M.back, `${c.id} back`, people); if (M.label.includes(c.short)) errs.push(`${c.id}: the label gives away whose it is`); }
}
for (const s of data.config.over.signs) { text(s.text, `sign ${s.id}`); for (const n of [...(s.not || []), ...(s.only || [])]) if (!data.companions.some(c => c.id === n) && !Object.values(data.openings).some(o => (o.crew || []).some(c => c.id === n))) errs.push(`sign ${s.id}: not "${n}"`); }
for (const o of Object.keys(data.openings)) if (!data.ending.over.found[o]) errs.push(`ending.json over.found: nothing for ${o}`);
for (const p of [...data.ending.player, ...data.ending.bad]) cond(p.if, 'ending.json');
{ // ending.json: every spoken text in it, every token on a line of its own, and lines at the dawn for everybody who can be lost
  const E = data.ending, W = E.dawn, isLine = x => typeof x === 'string' && /^[@#{]/.test(x), all = new Set([...data.companions, ...Object.values(data.openings).flatMap(o => o.crew || [])].map(c => c.id));
  const own = ['iceSeen', 'iceMet', 'boat', 'riseFar', 'riseNear', 'cold', 'callers', 'answers', 'roll', ...Object.keys(W.views)], used = new Set();
  const lines = (x, w) => { if (Array.isArray(x)) { if (x.some(isLine)) said(x, w, [...all]); x.forEach((y, i) => lines(y, `${w} ${i}`)); }
    else if (x && typeof x === 'object') { if (x.if) cond(x.if, w); for (const [k, y] of Object.entries(x)) if (!['if', 'fx', 'rules', 'see'].includes(k)) lines(y, `${w} ${k}`); }
    else if (typeof x === 'string') { const t = /^\{(\w+)\}$/.exec(x); if (t) { used.add(t[1]); if (!own.includes(t[1])) errs.push(`${w}: token {${t[1]}}`); } } };
  lines(E, 'ending.json');
  for (const v of Object.keys(W.views)) if (!used.has(v)) errs.push(`ending.json: nobody sees the dawn as "${v}"`);
  for (const id of all) for (const k of ['seen', 'ice', 'kind', 'cold', 'back']) if (!(W.people[id] || {})[k]) errs.push(`ending.json dawn: no "${k}" for ${id}`);
  for (const id of Object.keys(W.people)) if (!all.has(id)) errs.push(`ending.json dawn: there is no "${id}"`);
}
for (const c of data.companions) if (c.secret) for (const k of ['find', 'truth', 'expose', 'kept', 'told']) if (!c.secret[k]) errs.push(`companion ${c.id}: secret without "${k}"`);
for (const id of Object.keys(data.openings)) for (const c of new Game(data, 1, id).D.crew) if (!c.stayed) errs.push(`${id} ${c.id}: no "stayed" line`);
for (const h of data.ending.helpers) if (!(h.brings || []).length) errs.push(`ending.json helpers: ${h.flag} brings nothing to the lights on the road`);
for (const p of data.ending.lights.people) if (!setFlags.has(p.flag)) errs.push(`ending.json lights: nothing sets "${p.flag}"`);
for (const h of data.ending.helpers) if (!setFlags.has(h.flag)) errs.push(`ending.json helpers: nothing sets "${h.flag}"`);
const answered = new Set(data.ending.helpers.map(h => h.flag));
for (const e of data.events) { for (const a of e.answers || []) answered.add(a.mark); for (const c of e.choices) for (const o of c.outcomes) for (const f of o.fx) if (f.op === 'came' && f.id) answered.add(f.id); }
for (const m of marks) if (!answered.has(m)) errs.push(`mark "${m}" is never answered`);
errs.forEach(e => console.log('  ' + e)); console.log(errs.length ? `${errs.length} problems` : `events OK (${data.events.length - built.length}, and ${built.length} built from parts)`); process.exit(errs.length ? 1 : 0);
