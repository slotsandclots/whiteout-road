// Checks every data/opening_*.json: known keys, known ids, and that every crew member can be used by the game.
// Usage: node reference/validate.js [opening]
'use strict';
const path = require('path'); const { Game, loadData } = require('./engine.js');
const data = loadData(path.join(__dirname, '..', 'data')); const errs = [];
const OPS = ['res', 'loseHalf', 'item', 'bond', 'morale', 'hurt', 'heal', 'tired', 'hunger', 'flag', 'pflag', 'car'];
const ids = (list) => data.config[list].map(x => x.id);
const keys = (o, allowed, where) => { for (const k of Object.keys(o)) if (!allowed.includes(k)) errs.push(`${where}: unknown key "${k}"`); };
const need = (o, req, where) => { for (const k of req) if (o[k] === undefined) errs.push(`${where}: missing "${k}"`); };
const fxOk = (fx, where) => { for (const f of fx || []) {
  if (!OPS.includes(f.op)) errs.push(`${where}: op "${f.op}" not allowed in an opening`);
  if (f.op === 'res' && !ids('resources').includes(f.res)) errs.push(`${where}: resource ${f.res}`);
  if (f.op === 'item' && !ids('items').includes(f.item)) errs.push(`${where}: item ${f.item}`);
} };
for (const [id, o] of Object.entries(data.openings)) {
  if (process.argv[2] && process.argv[2] !== id) continue;
  const w = 'opening_' + id;
  keys(o, ['id', 'title', 'stage', 'unlock', 'cinematic', 'firstClick', 'survivors', 'start', 'crew', 'cars', 'dilemma', 'carReveal', 'loads', 'salvage', 'boarding', 'lastLook', 'radio'], w);
  need(o, ['id', 'title', 'stage', 'cinematic', 'firstClick', 'survivors', 'carReveal', 'salvage', 'boarding', 'lastLook'], w);
  if (o.id !== id) errs.push(w + ': id does not match the file name');
  if (!ids('stages').includes(o.stage)) errs.push(`${w}: stage ${o.stage} is not in config.json`);
  const crew = new Game(data, 1, id).D.crew; const crewIds = crew.map(c => c.id);
  const freed = [...o.salvage.options.map(x => x.frees), ...(o.dilemma ? o.dilemma.choices.flatMap(x => x.frees || []) : [])].filter(Boolean);
  if (crew.length < 5 || crew.length > 7) errs.push(`${w}: crew should be 5 to 7 people`);
  for (const c of crew) {
    const cw = `${w} crew ${c.id}`;
    need(c, ['id', 'name', 'short', 'age', 'role', 'skill', 'flaw', 'look', 'ask', 'needsFreed', 'refuses', 'ledgerLeft', 'epilogues'], cw);
    if (!ids('skills').includes(c.skill)) errs.push(`${cw}: skill ${c.skill}`);
    if (!ids('flaws').includes(c.flaw)) errs.push(`${cw}: flaw ${c.flaw}`);
    for (const r of c.refuses || []) if (!crewIds.includes(r)) errs.push(`${cw}: refuses ${r}, who is not in this crew`);
    if ((c.refuses || []).length && !c.refuseText) errs.push(`${cw}: refuses without refuseText`);
    // somebody who can be left trapped says so; a dilemma that settles it for everybody has its own words
    const settled = o.dilemma && o.dilemma.choices.every(x => [...(x.frees || []), ...(x.lost || []).map(l => l.id)].includes(c.id));
    if (c.needsFreed && !settled) need(c, ['pinned'], cw);
    if (c.needsFreed) { need(c, ['ledgerPinned'], cw); if (!freed.includes(c.id)) errs.push(`${cw}: needsFreed but nothing frees them`); }
    const last = (c.epilogues || [])[c.epilogues.length - 1];
    if (!last || Object.keys(last.if).length) errs.push(`${cw}: the last epilogue must have an empty "if"`);
    fxOk(c.boardFx, cw);
    if (id !== 'wreck' && /\bbus\b/i.test([c.look, c.ask, c.ledgerLeft, c.ledgerPinned, c.refuseText, ...(c.epilogues || []).map(e => e.text)].flat().join(' '))) errs.push(`${cw}: still mentions the bus`);
  }
  for (const f of freed) if (!crewIds.includes(f)) errs.push(`${w}: frees ${f}, who is not in this crew`);
  const cars = o.cars || data.config.cars;
  for (const c of cars) need(c, ['id', 'label', 'seats', 'cargo', 'fuel', 'fuelMod', 'weatherProof', 'items', 'desc'], `${w} car ${c.id}`);
  for (const c of cars) if (!c.arrival && !data.ending.arrival.car[c.id]) errs.push(`${w} car ${c.id}: no arrival line here or in ending.json`);
  for (const x of o.dilemma ? o.dilemma.choices : []) {
    const xw = `${w} dilemma ${x.id}`;
    keys(x, ['id', 'label', 'hint', 'text', 'fx', 'car', 'frees', 'lost', 'actions', 'load', 'cine'], xw); need(x, ['id', 'label', 'text', 'fx'], xw);
    if (x.car && !cars.some(c => c.id === x.car)) errs.push(`${xw}: car ${x.car}`);
    for (const l of x.lost || []) if (!crewIds.includes(l.id) || !l.line) errs.push(`${xw}: lost ${l.id}`);
    fxOk(x.fx, xw);
  }
  for (const l of o.loads || []) fxOk(l.fx, `${w} load ${l.id}`);
  for (const x of o.salvage.options) { need(x, ['id', 'label', 'cost', 'text', 'fx'], `${w} salvage ${x.id}`); fxOk(x.fx, `${w} salvage ${x.id}`); }
  if (id !== 'wreck') { need(o.salvage, ['timeUp', 'intro', 'lurch', 'lurchAfter', 'actions'], w + ' salvage'); need(o.boarding, ['waiting'], w + ' boarding'); }
}
// config.json, fresh: real events, and endings that have a name
{
  const F = data.config.fresh;
  for (const [id, to] of Object.entries(F.leads)) {
    if (!data.events.some(e => e.id === id)) errs.push(`fresh.leads: there is no event ${id}`);
    for (const x of to) if (!data.unlocks.results[x]) errs.push(`fresh.leads ${id}: there is no ending ${x}`);
  }
}
// unlocks.json: every opening is there once, can be reached, and every way a run can end has a name
{
  const { COUNTERS } = require('./profile.js'); const u = data.unlocks; const listed = u.openings.map(x => x.id);
  if (new Set(listed).size !== listed.length) errs.push('unlocks: an opening is listed twice');
  for (const id of Object.keys(data.openings)) if (!listed.includes(id)) errs.push(`unlocks: ${id} is missing`);
  for (const id of listed) if (!data.openings[id]) errs.push(`unlocks: there is no opening_${id}.json`);
  for (const x of u.openings) {
    keys(x, ['id', 'card', 'when', 'after'], 'unlocks ' + x.id); need(x, ['card'], 'unlocks ' + x.id);
    if (x.id === u.first) { if (x.when || x.after) errs.push(`unlocks ${x.id}: the first opening cannot be locked`); continue; }
    if (!x.when || !Object.keys(x.when).length) errs.push(`unlocks ${x.id}: missing "when"`);
    for (const k of Object.keys(x.when || {})) if (!COUNTERS.includes(k)) errs.push(`unlocks ${x.id}: unknown counter "${k}"`);
    if (data.openings[x.id] && !data.openings[x.id].unlock) errs.push(`opening_${x.id}: missing "unlock", the text shown while it is locked`);
  }
  // what widens the pools: real things, each in one unlock, and always enough left to make a run
  const kinds = { event: data.events, place: data.map.places, guest: data.config.guest.people, find: data.config.items.filter(x => x.strange), ...Object.fromEntries(['who', 'want', 'secret', 'where', 'goods', 'catch'].map(k => [k, data.parts[k]])) }; const seen = new Set(), pools = new Set();
  for (const x of u.pools) { const w = 'unlocks pool ' + x.id;
    keys(x, ['id', 'title', 'card', 'items', 'when', 'after'], w); need(x, ['title', 'card', 'items', 'when', 'after'], w); if (pools.has(x.id)) errs.push(`${w}: there twice`); pools.add(x.id);
    for (const k of Object.keys(x.when || {})) if (!COUNTERS.includes(k)) errs.push(`${w}: unknown counter "${k}"`);
    for (const i of x.items || []) { const [k, id] = i.split(':'); if (!kinds[k] || !kinds[k].some(q => q.id === id)) errs.push(`${w}: there is no ${i}`); if (seen.has(i)) errs.push(`${w}: ${i} is in two unlocks`); seen.add(i);
      const e = k === 'event' && data.events.find(q => q.id === id); if (e && e.deck === 'special') errs.push(`${w}: ${i} is not drawn from a deck`); } }
  const locked = [...seen]; for (const id of Object.keys(data.openings)) for (let s = 1; s <= 2000; s++) new Game(data, s, id, null, { locked, pages: [] });
  if (!listed.includes(u.first)) errs.push('unlocks: "first" is not one of the openings');
  for (const r of ['arrived', ...data.ending.bad.map(b => b.id), ...Object.keys(data.ending.fail)]) if (!u.results[r]) errs.push(`unlocks: no text for the result ${r}`);
}
// scenes.json: every movement somebody holds there is in a file that RealMove (WRWreck.cpp) reads
{
  const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..'), read = f => JSON.parse(fs.readFileSync(path.join(root, f), 'utf8').replace(/^\uFEFF/, ''));
  const wreckPath = path.join(root, 'WhiteoutRoad/Source/WhiteoutRoad/WRWreck.cpp');
  if (fs.existsSync(wreckPath)) {
    const cpp = fs.readFileSync(wreckPath, 'utf8');
    const files = [...cpp.slice(cpp.indexOf('::RealMove(')).split('\n').find(l => l.includes('moves.json')).matchAll(/"(moves[a-z_]*\.json)"/g)].map(m => m[1]);
    const known = new Set(files.flatMap(f => Object.keys(read('data/' + f)))), scenes = read('data/scenes.json').scenes;
    for (const [id, s] of Object.entries(scenes)) {
      for (const x of [...(s.spots || []), ...(s.crowd || [])]) if (x.move && !known.has(x.move)) errs.push(`scenes ${id}: no movement "${x.move}" in ${files.join(', ')}`);
      if (s.then && !scenes[s.then]) errs.push(`scenes ${id}: "then" names ${s.then}, which is not there`);
    }
  }
}
// talk.json: every scene, every line that waits for a picture and every camera cut it names is there
{
  const fs = require('fs'), path = require('path'), read = f => JSON.parse(fs.readFileSync(path.join(__dirname, '..', f), 'utf8'));
  const t = read('data/talk.json'), cuts = read('tools/check/scene_lengths.json'), looks = read('data/crew_people.json').people, who = read('data/config.json').speakers, events = [...read('data/events.json'), ...read('data/events_more.json'), ...read('data/events_call.json'), ...read('data/events_stops.json'), ...read('data/events_1911.json'), ...read('data/events_ends.json'), ...read('data/events_last.json')];
  { const w = read('data/config.json').hold.walk; events.push({ id: 'h_walk', ...w, choices: [{ id: 'lost', outcomes: [{ text: w.lost }] }, { id: 'torn', outcomes: [{ text: w.grab.lost }] }] }); }        // somebody gets up in the night: staged like an event, written in the rules
  for (const [k, list] of Object.entries(t.faces)) { if (!who[k]) errs.push(`talk faces: there is no speaker "${k}"`); for (const l of list) if (!looks[l]) errs.push(`talk faces ${k}: there is no look "${l}"`); }
  for (const [key, marks] of Object.entries(t.scenes)) {
    const [id, choice] = key.split('/'), ev = events.find(e => e.id === id), from = ev && (choice ? ev.choices.find(c => c.id === choice) : ev), most = Math.max(0, ...Object.keys(cuts).filter(k => k === key || (choice && k.startsWith(key + '/'))).map(k => cuts[k][3].length));
    if (!from) { errs.push(`talk: there is no scene ${key}`); continue; }
    const said = JSON.stringify(choice ? from.outcomes.map(o => o.text) : { ...from, choices: 0 });
    for (const [words, cut] of marks) { if (!said.includes(JSON.stringify(words).slice(1, -1)) && !said.includes('"@' + words + ' ')) errs.push(`talk ${key}: nobody says "${words}"`); if (cut >= most) errs.push(`talk ${key}: the scene has no cut ${cut}`); }
  }
}
// sound.json: every sound, event, choice and spoken line it names is there
{
  const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..'), read = f => JSON.parse(fs.readFileSync(path.join(root, f), 'utf8').replace(/^\uFEFF/, ''));
  const s = read('data/sound.json'), sfx = 'WhiteoutRoad/Content/Audio/Sfx/', files = new Set(Object.keys(read(sfx + 'index.json'))), events = [...read('data/events.json'), ...read('data/events_more.json'), ...read('data/events_call.json'), ...read('data/events_stops.json'), ...read('data/events_1911.json'), ...read('data/events_ends.json'), ...read('data/events_last.json')], LOOPS = ['wind', 'bed', 'extra', 'music'];
  for (const f of files) if (!fs.existsSync(path.join(root, sfx, f + '.wav'))) errs.push(`Sfx/index.json: ${f}.wav is missing`);
  const sound = (n, w) => { if (n && !files.has(n)) errs.push(`sound ${w}: there is no sound "${n}"`); };
  const loops = (o, w) => LOOPS.forEach(l => o[l] && sound(o[l].sound, w));
  // the lines somebody who is alone never hears: those of a companion, and those that need one
  const lines = (t, solo) => Array.isArray(t) ? t.flatMap(x => lines(x, solo)) : typeof t === 'string' ? (solo && /^@(us|other|random|other\|random) /.test(t) ? [] : [t]) : solo && t.if && t.if.minCompanions ? [] : lines(t.text, solo);
  const heard = (c, texts, w) => {
    if (c.on && !lines(texts).some(x => x.includes(c.on))) errs.push(`sound ${w}: nobody says "${c.on}"`);
    if (c.alone && !lines(texts, true).some(x => x.includes(c.alone))) errs.push(`sound ${w}: nobody who is alone hears "${c.alone}"`);
    if (c.on && !c.alone && !lines(texts, true).some(x => x.includes(c.on))) errs.push(`sound ${w}: "${c.on}" is not said when the player is alone; add "alone"`);
  };
  const cues = (list, texts, w) => (list || []).forEach(c => { sound(c.sound, w); if (c.loop && !LOOPS.includes(c.loop)) errs.push(`sound ${w}: unknown loop "${c.loop}"`); heard(c, texts, w); });
  // names played by the code: a file, or made in the code itself
  const src = path.join(root, 'WhiteoutRoad/Source/WhiteoutRoad'), code = fs.readdirSync(src).filter(f => /\.(cpp|inl)$/.test(f)).map(f => fs.readFileSync(path.join(src, f), 'utf8')).join('\n');
  const made = new Set([...code.matchAll(/Add\(TEXT\("([a-z_0-9]+)"\), B/g)].map(m => m[1]));
  for (const m of code.matchAll(/(?:PlayOnce\(|\bSound\([^;"]*?, |SetLoop\([^;"]*?, )TEXT\("([a-z_0-9]+)"\)/g)) if (!made.has(m[1])) sound(m[1], 'in the code');
  for (const [id, p] of Object.entries(s.places)) { loops(p, id); (p.singles || []).forEach(n => sound(n, id)); if (p.singles && !(p.every && p.every.length === 2)) errs.push(`sound ${id}: "singles" without "every"`); }
  // the acted endings: each moment is called by the scene, and each call has its sounds
  const endingsPath = path.join(src, 'WREndings.inl');
  if (fs.existsSync(endingsPath)) {
    const scenes = fs.readFileSync(endingsPath, 'utf8'), called = new Set([...scenes.matchAll(/\bCues\(\w+, TEXT\("(\w+)"\)/g)].map(m => m[1])), used = new Set();
    for (const [id, marks] of Object.entries(s.endings || {})) {
      if (!scenes.includes(`Result == TEXT("${id}")`)) errs.push(`sound: ${id} is not an acted ending`);
      for (const [m, list] of Object.entries(marks)) { used.add(m); if (!called.has(m)) errs.push(`sound ${id}: no scene calls "${m}"`); cues(list, [], id + '/' + m); }
    }
    for (const m of called) if (!used.has(m)) errs.push(`sound: a scene calls "${m}", which has no sounds`);
  }
  // the stops the game builds: one list for all, on the words of parts.json
  if (s.built) {
    const parts = fs.readFileSync(path.join(root, 'data/parts.json'), 'utf8');
    if (!s.places[s.built.place]) errs.push(`sound built: there is no place ${s.built.place}`);
    for (const c of s.built.cues) { sound(c.sound, 'built'); if (c.loop && !LOOPS.includes(c.loop)) errs.push(`sound built: unknown loop "${c.loop}"`); if (c.on && !parts.includes(JSON.stringify(c.on).slice(1, -1))) errs.push(`sound built: no part says "${c.on}"`); }
  }
  // the dawn: one list for all endings, on the words of ending.json
  const end = read('data/ending.json'), all = JSON.stringify(end), ends = new Set(['arrived', ...end.bad.map(b => b.id), ...Object.keys(end.fail)]);
  for (const c of s.dawn || []) {
    sound(c.sound, 'dawn'); if (c.loop && !LOOPS.includes(c.loop)) errs.push(`sound dawn: unknown loop "${c.loop}"`);
    if (c.on && !all.includes(JSON.stringify(c.on).slice(1, -1))) errs.push(`sound dawn: no ending says "${c.on}"`);
    for (const id of c.only || []) if (!ends.has(id)) errs.push(`sound dawn: there is no ending ${id}`);
  }
  for (const [id, e] of Object.entries(s.events)) {
    const ev = events.find(x => x.id === id); if (!ev) { errs.push(`sound: there is no event ${id}`); continue; }
    if (e.place && !s.places[e.place]) errs.push(`sound ${id}: there is no place ${e.place}`);
    loops(e, id); cues(e.cues, ev.text, id);
    if (e.quiet) { heard(e.quiet, ev.text, id + '/quiet'); const d = e.quiet.depth; if (d !== undefined && !(d >= 0 && d <= 1)) errs.push(`sound ${id}: "depth" goes from 0 to 1`); if (d !== 0 && !e.quiet.on) errs.push(`sound ${id}: the quiet has no line to begin on`); }
    for (const [c, p] of Object.entries(e.after || {})) if (!s.places[p] || !ev.choices.some(x => x.id === c)) errs.push(`sound ${id}: "after" names ${c}/${p}, which is not there`);
    for (const [c, list] of Object.entries(e.choices || {})) { const ch = ev.choices.find(x => x.id === c); if (!ch) errs.push(`sound ${id}: there is no choice ${c}`); else cues(list, ch.outcomes.map(o => o.text), id + '/' + c); }
  }
}
errs.forEach(e => console.log('  ' + e)); console.log(errs.length ? `${errs.length} problems` : 'openings OK'); process.exit(errs.length ? 1 : 0);
