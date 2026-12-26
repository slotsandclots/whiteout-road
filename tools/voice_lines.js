// Whiteout Road: lists every line the game can say, for the voice generator. Needs only Node.js, not Unreal.
//   node tools/voice_lines.js [--runs 3000] [--out data] [--check <folder>]
// Plays seeded runs of every opening through reference/engine.js and cuts what is shown into lines exactly as WRLines.cpp does,
// so the ids are the ones the game looks for. Writes voice_lines.csv and voice_variants.csv.
// The Unreal commandlet (WRVoiceCommandlet.cpp) writes down what the C++ rules say; --check makes sure all of that is in the list.
'use strict';
const fs = require('fs'), path = require('path');
const { Worker, isMainThread, parentPort, workerData } = require('worker_threads');
const { Game, loadData } = require('../reference/engine.js');

// ---- WRLines.cpp
const isAlpha = c => /[A-Za-z]/.test(c || ''), isDigit = c => /[0-9]/.test(c || ''), isWord = c => /[A-Za-z0-9_]/.test(c || '');
function hash(text) { let h = 2166136261; for (const b of Buffer.from(text, 'utf8')) h = Math.imul(h ^ b, 16777619); return (h >>> 0).toString(16).padStart(8, '0'); }
function eachWord(text, word, fn) { // whole-word matches, in order; fn may return a replacement text
  for (let from = 0; ;) {
    const at = text.indexOf(word, from); if (at < 0) return text;
    if (!isWord(text[at - 1]) && !isWord(text[at + word.length])) { const next = fn(text, at); if (next === true) return text; text = next; }
    from = at + 1;
  }
}
function hasWord(lower, word) { let hit = false; eachWord(lower, word, () => (hit = true)); return hit; }
function mentioned(text, names) { const l = text.toLowerCase(), out = []; for (const [n, id] of names) if (hasWord(l, n) && !out.includes(id)) out.push(id); return out; }
function pattern(line, names, places) {
  let p = line, changed = false;
  const swap = (word, token) => { p = eachWord(p, word, (t, at) => { changed = true; return t.slice(0, at) + token + t.slice(at + word.length); }); };
  for (const x of places) swap(x, '{place}');
  for (const [n] of names) swap(n[0].toUpperCase() + n.slice(1), '{name}');
  let out = '';
  for (let i = 0; i < p.length; i++) {
    if (isDigit(p[i]) && (i === 0 || !isAlpha(p[i - 1]))) { while (isDigit(p[i + 1])) i++; out += '{n}'; changed = true; } else out += p[i];
  }
  return { source: out, changed };
}
function isReadout(line) {
  if (line[0] === '[') return true;
  if (line.includes(' \u00B7 ')) return true;
  const colon = line.indexOf(': '); if (colon < 0 || colon > 22) return false;
  let spaces = 0; for (let i = 0; i < colon; i++) { if (line[i] === ' ') spaces++; else if (!isAlpha(line[i])) return false; }
  return spaces <= 2;
}
const YOU_SAY = ['you say', 'you tell', 'you ask', 'you call', 'you shout', 'you whisper', 'you answer'];
const playerSpeaks = pieces => pieces.some(p => !p.quoted && YOU_SAY.some(v => p.text.toLowerCase().includes(v)));
const playerTag = next => !!next && !next.quoted && YOU_SAY.some(v => next.text.startsWith(v)); // "All right," you say. {actor} nods.
function cutSentences(text, max, out) {
  const parts = []; let start = 0;
  for (let i = 0; i < text.length; i++) {
    if ('.!?'.includes(text[i]) && (i + 1 >= text.length || (text[i + 1] === ' ' && (i + 2 >= text.length || !/[a-z]/.test(text[i + 2]))))) { parts.push(text.slice(start, i + 1).trim()); start = i + 1; }
  }
  if (start < text.length) parts.push(text.slice(start).trim());
  let cur = '';
  for (const s of parts) { if (!s) continue; if (cur && cur.length + 1 + s.length > max) { out.push(cur); cur = ''; } cur = cur ? cur + ' ' + s : s; }
  if (cur) out.push(cur);
}
function cut(para) {
  const out = []; let start = 0, inside = false;
  const flush = (end, quoted) => {
    const piece = para.slice(start, end).trim(); if (!piece) return;
    if (quoted) out.push({ text: '"' + piece + '"', quoted: true });
    else { const parts = []; cutSentences(piece, 150, parts); for (const text of parts) out.push({ text, quoted: false }); }
  };
  for (let i = 0; i < para.length; i++) if (para[i] === '"') { flush(i, inside); start = i + 1; inside = !inside; }
  flush(para.length, false);
  return out;
}
// "@walt Words.": one line, one file, said by walt. "# Words.": on-screen text, never said.
const TAG = /^@(\w+) /;
// said by whoever has that part in the scene, so only the test runs can tell who
const ROLE = /^@(actor|other|random|left|clash|medic|met|self|alone|us|[^ ]*\|)/;
const untag = text => text.replace(TAG, '');
function split(final, template, names, places) {
  if (final.startsWith('# ')) return [{ text: final.slice(2), dialogue: false, speaker: '', readout: true }];
  const tag = final.match(TAG);
  if (tag) {
    const text = untag(final), pat = { source: template ? untag(template) : text, changed: template.includes('{') }; // no template: nothing was filled in, it is said as written
    const l = { text, dialogue: true, speaker: tag[1] === 'you' ? 'player' : tag[1], readout: false, source: pat.source, tokens: pat.changed, id: hash('D|' + pat.source) };
    if (l.tokens) l.variant = hash(text);
    return [l];
  }
  const pieces = cut(final), tp = template ? cut(template) : [], aligned = tp.length === pieces.length;
  const who = mentioned(final, names), quoteSpeaker = who.length === 1 ? who[0] : !who.length && playerSpeaks(pieces) ? 'player' : 'unknown';
  return pieces.map((p, i) => {
    const l = { text: p.text, dialogue: p.quoted, speaker: !p.quoted ? 'narrator' : playerTag(pieces[i + 1]) ? 'player' : quoteSpeaker, readout: !p.quoted && isReadout(p.text) };
    if (l.readout) return l;
    const pat = aligned ? { source: tp[i].text, changed: tp[i].text.includes('{') } : pattern(p.text, names, places);
    l.source = pat.source; l.tokens = pat.changed; l.id = hash((p.quoted ? 'D|' : 'N|') + pat.source);
    if (l.tokens) l.variant = hash(l.text);
    return l;
  });
}
function endingParas(s) { // in the order the ending is read
  const out = [...s.paras, ...(s.bad || [])]; // the ledger is read, never spoken
  out.push(...s.epilogues.map(e => e.text)); if (s.player) out.push(s.player);
  return out.flatMap(p => p.split('\n'));
}

// ---- playing: the policy of UWRGame::AutoStep and reference/trace.js
function stream(a) { return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const HARSH = ['walk', 'eat', 'rob', 'gun', 'evict', 'pass', 'fight', 'refuse'];
function step(g, r, careful) {
  const s = g.screen;
  if (s.type === 'scene') {
    let open = s.choices.filter(c => !c.locked);
    if (careful) { // treat, repair, let people in, avoid the harsh choices: reaches the late days and arrivals with a full car
      const kind = open.filter(c => /^treat_|^repair$|^board$/.test(c.id)), mild = open.filter(c => !HARSH.includes(c.id));
      open = kind.length ? kind : mild.length ? mild : open;
    }
    return g.act(open[Math.floor(r() * open.length)].id);
  }
  if (s.type === 'pick') {
    const ids = s.options.map(x => x.id), n = Math.floor(r() * (Math.min(s.max, ids.length) + 1));
    for (let k = 0; k < n; k++) { const j = k + Math.floor(r() * (ids.length - k)); [ids[k], ids[j]] = [ids[j], ids[k]]; }
    return g.act(ids.slice(0, n));
  }
  if (s.type === 'scavenge') { const picked = []; for (let k = 0; k < s.pickups.length; k++) if (r() < 0.7 && picked.length < s.carryLimit) picked.push(k); return g.act({ picked, late: r() < 0.1 }); }
  if (s.type === 'watch') return g.act(r() < 0.8 ? { fire: Math.floor(r() * 101), found: ['back', 'late', 'lost', ''][Math.floor(r() * 4)], sat: r() < 0.6 ? s.watch.low[0] : '', froze: r() < 0.15 } : { skip: true });
  const ids = s.people.map(p => p.id), lv = {}; for (const id of ids) lv[id] = s.levels[Math.floor(r() * s.levels.length)].id;
  if (careful) for (const l of ['full', 'half', 'none']) { for (const id of ids) lv[id] = l; const c = g.rationCost(lv); if (c.food <= s.stock.food && c.water <= s.stock.water) break; }
  const c = g.rationCost(lv); if (c.food > s.stock.food || c.water > s.stock.water) for (const id of ids) lv[id] = 'none';
  g.act(lv);
}
const namesOf = people => people.map(c => [c.short.toLowerCase(), c.id]);
/** Plays one run and calls say(line, title, templateOrEmpty, paragraph) for every line shown. */
function play(data, opening, seed, places, say, careful) {
  const templates = new Map(), names = [];
  class Listening extends Game { fmt(text, ctx) { const done = super.fmt(text, ctx); if (untag(done) !== untag(text)) templates.set(untag(done), untag(text)); return done; } }
  const g = new Listening(data, seed, opening), r = stream((seed ^ 0x9E3779B9) >>> 0);
  names.push(...namesOf(g.D.companions));
  for (let guard = 0; guard < 500; guard++) {
    const s = g.screen, end = s.type === 'ending', title = (end ? 'Ending: ' : '') + s.title;
    for (const p of end ? endingParas(s) : s.paras) { const t = templates.get(untag(p)) || ''; for (const l of split(p, t, names, places)) say(l, title, t, p); }
    if (end) return;
    step(g, r, careful);
  }
}
const placesOf = data => [...data.map.nodes.flatMap(n => [n, ...(n.places || [])]), ...data.map.sides].map(n => n.name).sort((a, b) => b.length - a.length);

// text a person reads or hears, as opposed to labels, buttons, hints and rule descriptions
const SKIP = ['label', 'hint', 'desc', 'notes', 'role', 'name', 'id', 'short', 'stage', 'cine', 'unlock', 'take', 'leave', 'refuse', 'see', 'board', 'swapKeep', 'swapOut', 'waiting', 'firstClick', 'title', 'line', 'ledgerLeft', 'ledgerPinned', 'came', 'answers', 'voice'];
function walk(v, key, out) {
  if (typeof v === 'string') { if (!SKIP.includes(key) && v.length > 24 && v.includes(' ')) out.push(v); }
  else if (Array.isArray(v)) for (const x of v) walk(x, key, out);
  else if (v && typeof v === 'object') for (const k of Object.keys(v)) walk(v[k], k === 'text' && SKIP.includes(key) ? key : k, out); // { if, text } inside a label or hint is still a label
  return out;
}

function adder(rows) {
  return (l, context, met) => {
    if (l.readout) return;
    let r = rows.get(l.id); if (!r) rows.set(l.id, r = { id: l.id, text: l.source, context, dialogue: l.dialogue, tokens: false, met, speakers: new Set(), variants: new Map() });
    r.tokens = r.tokens || l.tokens; r.speakers.add(l.speaker);
    if (l.tokens && !r.variants.has(l.variant + l.speaker)) r.variants.set(l.variant + l.speaker, { variant: l.variant, speaker: l.speaker, text: l.text });
  };
}
/** Every line of one opening. It knows only its own people, as the game does. */
function collectOne(data, o, runs, first = 1) {
  const rows = new Map(), places = placesOf(data), take = adder(rows);
  // 1. what is shown in play: the random player of the C++ check, then a careful one
  for (const careful of [false, true]) for (let i = first; i < first + runs; i++) play(data, o, (i * 7919) >>> 0, places, (l, title) => take(l, title, true), careful);
  // 2. lines in the data that those runs never reached, with the id the game would look for. Text with {tokens} is left out: its words are not known here
  const people = new Game(data, 1, o).D.companions, names = namesOf(people), { crew, ...opening } = data.openings[o];
  for (const [name, json] of [['opening_' + o, opening], ['crew of ' + o, people], ['events', data.events], ['scavenge', data.scavenge], ['ending', { ...data.ending, rules: null }], ['guests', data.config.guest.people], ['places', data.places]])
    for (const t of walk(json, '', []).flatMap(t => (t.startsWith('@own ') ? people.map(c => `@${c.id} ${t.slice(5)}`) : [t]))) if (t[0] === '@' && !t.includes('{') && !ROLE.test(t)) for (const l of split(t, '', names, places)) if (!rows.has(l.id)) take(l, name + ' (not met in the test runs)', false);
  return rows;
}
/** What people say in the acted intros: "talk" in data/intro_*.json. Same ids as WRIntro.cpp: quoted speech, whoever it names. */
function introLines(dir, rows) {
  const take = adder(rows), voices = JSON.parse(fs.readFileSync(path.join(dir, 'voices.json'), 'utf8')).cast;
  for (const f of fs.readdirSync(dir).filter(f => /^intro_.*\.json$/.test(f))) for (const shot of JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')).shots || []) for (const e of [...(shot.talk || []), ...(shot.then || [])]) {
    if (e.line) continue;
    const speaker = e.voice || e.who, text = '"' + e.text + '"';
    if (!voices[speaker]) throw new Error(`${f}, shot ${shot.id}: "${speaker}" has no voice in voices.json. Give the line a "voice".`);
    take({ text, dialogue: true, speaker, source: text, tokens: false, id: hash('D|' + text) }, `${f.slice(0, -5)}, shot ${shot.id}`, true);
  }
}
/** All openings, one thread each. The wreck first, so its lines keep their place in the list. */
async function collect(data, runs, first) {
  const parts = await Promise.all(Object.keys(data.openings).map(o => new Promise((ok, bad) => { const w = new Worker(__filename, { workerData: { data, o, runs, first } }); w.on('message', ok); w.on('error', bad); })));
  const rows = new Map();
  for (const part of parts) for (const r of part.values()) {
    const have = rows.get(r.id); if (!have) { rows.set(r.id, r); continue; }
    if (r.met && !have.met) { have.met = true; have.context = r.context; }
    have.tokens = have.tokens || r.tokens; for (const x of r.speakers) have.speakers.add(x); for (const [k, v] of r.variants) if (!have.variants.has(k)) have.variants.set(k, v);
  }
  return rows;
}
const q = s => '"' + s.replace(/"/g, '""') + '"';
function write(rows) {
  let lines = 'id,speaker,kind,names_filled_in,wordings,context,text\r\n', variants = 'id,variant,speaker,text\r\n';
  for (const r of rows.values()) {
    lines += [r.id, [...r.speakers].sort().join('+'), r.dialogue ? 'speech' : 'narration', r.tokens ? 'yes' : 'no', r.tokens ? r.variants.size : 1, q(r.context), q(r.text)].join(',') + '\r\n';
    for (const v of r.variants.values()) variants += [r.id, v.variant, v.speaker, q(v.text)].join(',') + '\r\n';
  }
  return { 'voice_lines.csv': lines, 'voice_variants.csv': variants };
}
module.exports = { split, cut, hash, play, collect, write, placesOf, namesOf };

if (!isMainThread && workerData && workerData.o) parentPort.postMessage(collectOne(workerData.data, workerData.o, workerData.runs, workerData.first));
else if (require.main === module) (async () => {
  const args = process.argv.slice(2), opt = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : d; };
  const root = path.join(__dirname, '..'), out = path.resolve(opt('out', path.join(root, 'data')));
  const rows = await collect(loadData(path.join(root, 'data')), +opt('runs', 3000)); introLines(path.join(root, 'data'), rows);
  const files = write(rows), check = opt('check', '');
  if (check) { // what Unreal really said must all be in the list, said by the same people
    const read = (dir, name) => fs.readFileSync(path.join(dir, name), 'utf8').trim().split(/\r?\n/).slice(1);
    const have = new Map([...rows.values()].map(r => [r.id, r])), missing = []; let n = 0;
    for (const l of read(check, 'voice_lines.csv')) { n++; const [id, who] = l.split(','), r = have.get(id); if (!r || !who.split('+').every(w => r.speakers.has(w))) missing.push(l); }
    for (const l of read(check, 'voice_variants.csv')) { n++; const [id, v, who] = l.split(','), r = have.get(id); if (!r || !r.variants.has(v + who)) missing.push(l); }
    for (const l of missing.slice(0, 20)) console.log('  not in the list: ' + l);
    console.log(missing.length ? `NOT OK: ${missing.length} of ${n} lines the game said are missing from the list.` : `MATCH: all ${n} lines and wordings the game said are in the list.`);
    process.exit(missing.length ? 1 : 0);
  }
  for (const [name, text] of Object.entries(files)) fs.writeFileSync(path.join(out, name), text);
  const per = {}; let wordings = 0; for (const r of rows.values()) { wordings += r.variants.size; for (const s of r.speakers) per[s] = (per[s] || 0) + 1; }
  console.log(`${rows.size} different lines, ${wordings} wordings of the ones with names in them, ${[...rows.values()].filter(r => !r.met).length} only in the data files.`);
  console.log('Lines by speaker: ' + Object.keys(per).sort().map(k => `${k} ${per[k]}`).join(', '));
})();
