// Wording changes from the second text review, for data/events.json, config.json and ending.json (made against 313a300).
// Usage, from the repository root: node /mnt/project-files/wording/apply-wording.js
// Works on lines, not line numbers, so it can run after other edits. It prints MISS for a line it cannot find.
'use strict';
const fs = require('fs'); const dir = 'data/';
const load = f => JSON.parse(fs.readFileSync(dir + f, 'utf8')); const save = (f, o) => fs.writeFileSync(dir + f, JSON.stringify(o, null, 2) + '\n');
const D = load('events.json'), C = load('config.json'), N = load('ending.json'); const evs = Array.isArray(D) ? D : D.events;
let miss = 0; const missed = m => { miss++; console.log('MISS', m); };
// replaces a whole line ("…" at the end: a line that starts like this) wherever it stands inside x, also inside { if, text }
function sub(x, from, to, where) {
  let n = 0; const is = v => typeof v === 'string' && (from.endsWith('…') ? v.startsWith(from.slice(0, -1)) : v === from);
  const go = a => {
    if (Array.isArray(a)) for (let i = 0; i < a.length; i++) { if (is(a[i])) { const t = to === null ? [] : [].concat(to); a.splice(i, 1, ...t); i += t.length - 1; n++; } else go(a[i]); }
    else if (a && typeof a === 'object') for (const k in a) { if (k === 'see') continue; if (is(a[k])) { a[k] = to; n++; } else go(a[k]); }
  };
  go(x); if (!n) missed(where + ': ' + from);
}
const ev = id => evs.find(e => e.id === id);
const r = (id, from, to) => sub(ev(id), from, to, id);
const o = (id, ch, n, from, to) => sub(ev(id).choices.find(c => c.id === ch).outcomes[n - 1], from, to, `${id}/${ch} ${n}`);

// 1. alone, the player no longer speaks for a group
r('s_farm', "@you We're not here for trouble. There's smoke, we saw the smoke.", "@you I'm not here for trouble. I saw the smoke.");
r('s_open_door', "@you Somebody wants us to see it.", "@you Somebody wants it to be seen.");
r('s_open_door', "@you We didn't know it was anybody's.", "@you I didn't know it was anybody's.");
r('s_open_door', "@you No. We go out the way we came in…", "@you No. Leave it, all of it. There's a woodpile by the track. That'll do.");
r('r_same_car', "@you That's our car.", "@you That's this car.");
r('r_same_car', "@you It's got our crack in the windshield…", "@you It's got the same crack in the windshield. Look at the seat. That's how I have my seat.");
r('r_checkpoint', "@you All right! We're turning round! We're going!", "@you All right! I'm turning around! I'm going!");
r('r_grey_coats', "@you We've seen nobody.", "@you I've seen nobody.");
r('r_grey_coats', "@you We hid him. He got out at our last camp and went into the trees.", "@you I hid him. He got out at the last camp and went into the trees.");
r('r_grey_coats', "@you He went into the trees, by our last camp.", "@you He went into the trees, by the last camp.");
r('r_ice', "@you Gravel. That's gravel! We're over!", "@you Gravel. That's gravel! That's the shore!");
r('r_pileup', "@you Breathe in. That's the mirror. Just the mirror. We're through.", "@you Breathe in. That's only the mirror. There. Through.");
r('n_frequency', "@you It's stopped. It's waiting for us to say something.", "@you It's stopped. It's waiting for somebody to answer.");
r('n_frequency', "@you Pack up. No lights. We'll stop behind that grain silo.", "@you Pack up. No lights. There's a grain silo up the road. Get behind that.");
r('n_frequency', "@other|random|you Listen. That's a lot of engines. They're going where we were.", "@other|random|you Listen. That's a lot of engines. They're going to the old camp.");
r('n_walker', "@you Go on! Get away from us!", "@you Go on! Get away from here!");
r('n_window', "@you And now everybody for five miles knows where we are.", "@you And now everybody for five miles heard that.");
r('n_left', "@you {left}. How did you find us?", ["@us {left}. How did you find us?", "@alone {left}. How did you find me?"]);
r('r_walker', "@other|random|you It's fuel. He's left us a full can. He's gone.", ["@other|random It's fuel. He's left us a full can. He's gone.", "@alone It's fuel. A full can. And he's gone."]);
r('r_standing', "@you Take this one. Where did you go? Where...", "@you Take this one. Where did you go?");
r('r_standing', "@other|you Out in the field. Look. They're standing in the row.", "@you What are you doing out there? Don't stand with them.");
r('r_standing', "@you Come on. Walk. That's it, walk. What were you looking at?", "@you Come on. Walk. What were you looking at?");
sub(C, "@you You're covered in ice. Sit down, all of you, before you fall down.", ["@us You're covered in ice. Sit down before you fall down.", "@alone I'm covered in ice. Sit down. Just for a minute."], 'stormScavenge');
sub(C, "@you It's got into the car, the cold. I don't think anybody's sleeping.", ["@us It's got into the car, the cold. I don't think anybody's sleeping.", "@alone It's got into the car, the cold. I can't feel my feet."], 'coldNight');
sub(C, "@you Nobody's going in. Lock the doors. We'll watch it from here until the light goes.", ["@us Nobody's going in. Lock the doors. We'll watch it from here until the light goes.", "@alone I'm not going in. I'll lock the doors and watch it until the light goes."], 'nobodyGoes');
C.rules.desertion.text = [
  { if: { minCompanions: 2 }, text: C.rules.desertion.text },
  { if: { maxCompanions: 1 }, text: "@you Two tins gone, and a bottle. Those are {actor}'s tracks. They go back the way we came." }];
sub(N, "@you One headlight and no mirrors. We made it, though. Look at the state of you.", ["@us One headlight and no mirrors. We made it, though. Look at the state of you.", "@alone One headlight and no mirrors. It got me here."], 'arrival');

// 2. the bridge
r('x_narrows', "@you We could jump it. If the car's…", "@you Or jump it. I wouldn't bet on that, not even in a good car. If it falls short, it's the water.");
const X = 'x_narrows';
for (const [n, from] of [[1, "@you It's jammed! Get in, get in!"], [2, "@you It's jammed! Get in, get in!"], [3, "@you It's jammed. Go!"], [4, "@you It's jammed! Go, go!"], [5, "@you It's jammed! Go, go!"]]) o(X, 'jam', n, from, "@you The tire iron fits where the pin goes. It's down! Go!");
o(X, 'jam', 1, "@you We're over. Nobody's shouting. Why's nobody shouting?", "@you That's the other side. Nobody's shouting. Why's nobody shouting?");
for (const n of [2, 4]) o(X, 'together', n, '{lost}', ['{lost}', "@you I can't see them any more."]);
o(X, 'jam', 2, "@you We're over. {actor}? Somebody look at {actor}. Will somebody please look.", "@you We're over. {actor}? Say something. {actor}, please.");
for (const [id, ch] of [[X, 'leap'], [X, 'jump'], ['x_narrows_hold', 'jump']]) {
  o(id, ch, 3, "@you We're over. We hit the rail, but we're over. Is everybody all right?", "@you We're over. We hit the rail, but we're over. Are you all right back there?");
  o(id, ch, 3, "@you {actor}? Somebody look at {actor}. Will somebody please look.", "@you {actor}? Say something. {actor}, please.");
}
for (const [id, ch] of [[X, 'jump'], ['x_narrows_hold', 'jump']]) { o(id, ch, 1, "@you We're over. Listen to that…", "@you That's solid ground. Listen to that. It's still running."); o(id, ch, 5, "@you We touched it…", "@you It touched. No. No, no."); }
for (const id of [X, 'x_narrows_hold']) o(id, 'order', 1, "@actor Is anybody going to say anything? No? All right.", "@actor You could say something. No? All right.");

// 3. hints: they warn, and give nothing away
r('n_voice', "It knows how to sound like somebody you trust.", "Whoever goes out there goes alone.");
for (const id of [X, 'x_narrows_hold']) r(id, "Think about why they would keep hold of it.", "They haven't looked at you all day.");

// 4. smaller things
sub(D, 'The lorry driver', 'The truck driver', 'ledger name');
r('n_headlights', "@raider Stay down. He won't stay down. Fine.", "@raider Stay down. No? Fine.");
sub(C, "@you This is the last of it. {goal} is two hours away.", "@you This is the last stretch. {goal} is two hours away.", 'lastLeg');
sub(N, "Never woke up in the driver's seat on day {day}, with the keys in your hand.", "Died in the driver's seat on the morning of day {day}.", 'starved');

// 5. American words in everything people say or read
const words = [[/\bcaretaker's\b/g, "janitor's"], [/\bplug lead\b/g, 'plug wire'], [/\bchanging down\b/g, 'shifting down'], [/\bcivilised\b/g, 'civilized'], [/\b(there's men all|go|Go|going|cans|Pass that jar|[Tt]urn(?:ed|ing)?|What's) round\b/g, '$1 around'], [/\bout the back\b/g, 'out back'], [/\bround the front\b/g, 'around front'], [/\bmiles round\b/g, 'miles around'], [/\bget away in\b/g, 'get away in'], [/\bWave, love\b/g, 'Wave, honey'], [/\bsomebody's knee, love\b/g, "somebody's lap, honey"], [/\bSlowly, love\b/g, 'Slowly, honey'], [/\bHold on tight, love\b/g, 'Hold on tight, honey'], [/\btravelling\b/g, 'traveling'], [/\blicence\b/g, 'license'], [/\bharbour\b/g, 'harbor']];
const walk = (x, k) => { if (typeof x === 'string') { if (/^[@#]/.test(x) || ['label', 'hint', 'desc', 'line'].includes(k) || (k === 'text' && /[ .]/.test(x))) for (const [a, b] of words) x = x.replace(a, b); return x.replace(/^@harbor /, '@harbour '); } if (Array.isArray(x)) return x.map(v => walk(v, k)); if (x && typeof x === 'object') for (const q in x) if (q !== 'see' && q !== 'cinematic') x[q] = walk(x[q], q); return x; };
if (!miss || process.argv.includes('--force')) { save('events.json', walk(D)); save('config.json', walk(C)); save('ending.json', walk(N)); console.log('written, lines not found:', miss); } else console.log('nothing written; run again with --force to write the rest');
