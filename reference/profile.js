// Whiteout Road: what is kept between runs. Which openings are unlocked, totals, and the last runs.
// The rules are in data/unlocks.json. The C++ (WRProfile) is a port of this file; reading and writing the
// save file itself is only in the C++.
'use strict';

// Everything an unlock rule can count. runs: finished runs. arrived: runs that reached the coast. alone: arrived with
// nobody else in the car. fever: companions lost to sickness. emptyTank: runs in which the tank ran dry.
// saved: companions brought to the coast. ledger: names left behind.
const COUNTERS = ['runs', 'arrived', 'alone', 'fever', 'emptyTank', 'saved', 'ledger'];
const ARRIVED = ['arrived', 'what_you_ate', 'one_over', 'one_short', 'save_a_seat', 'everybody_answers'];
const NO_PLACE = ['you_stayed', 'the_gap', 'too_late', 'everyone_but_you', 'all_home', 'mr_pell', 'the_lamplight', 'the_names', 'it_sleeps', 'by_name', 'the_ice']; // they say themselves where it was

class Profile {
  constructor(data) {
    this.D = data; this.R = data.unlocks;
    this.unlocked = []; this.totals = Object.fromEntries(COUNTERS.map(k => [k, 0]));
    this.openings = {}; this.history = []; this.found = [];
    this.refresh();
  }
  // the openings that are really there, in the order of unlocks.json
  rules() { return this.R.openings.filter(x => this.D.openings[x.id]); }
  met(x) {
    if (x.id === this.R.first) return true;
    if (x.after && this.totals.runs >= x.after) return true;
    return !!x.when && Object.entries(x.when).every(([k, n]) => this.totals[k] >= n);
  }
  // Opens what the totals have earned. Nothing is ever locked again. Returns the ids that are new.
  refresh() {
    const won = this.rules().filter(x => !this.unlocked.includes(x.id) && this.met(x)).map(x => x.id);
    this.unlocked.push(...won);
    return won;
  }
  stats(id) { return this.openings[id] || { plays: 0, arrived: 0, best: 0 }; }
  record(s) {
    const t = this.totals; const home = ARRIVED.includes(s.result);
    t.runs += 1; t.ledger += s.ledger; t.fever += s.fever;
    if (s.emptyTank) t.emptyTank += 1;
    if (home) { t.arrived += 1; t.saved += s.alive.length; if (!s.alive.length) t.alone += 1; }
    const o = { ...this.stats(s.opening) };
    o.plays += 1; if (home) { o.arrived += 1; o.best = Math.max(o.best, s.alive.length); }
    this.openings[s.opening] = o;
    if (!this.found.includes(s.result)) this.found.push(s.result);
    this.history.push(s);
    while (this.history.length > this.R.historyMax) this.history.shift();
    return this.refresh();
  }
  // The ways a run can end that have happened, and how many there are
  endings() { const all = Object.keys(this.R.results); return { found: all.filter(id => this.found.includes(id)).length, of: all.length }; }
  // What the next run is weighed by (Game, "recent"). ago: how many runs ago each event was last seen, 0 for the last run.
  // found: the endings that have happened. Null before the first run
  recent() {
    if (!this.history.length) return null;
    const ago = {}; this.history.slice().reverse().forEach((s, i) => (s.events || []).forEach(id => { if (!(id in ago)) ago[id] = i; }));
    return { ago, found: this.found };
  }
  // A random unlocked opening, roll in [0, 1): never the one just played (unless it is the only one), and the less
  // often one has been played the likelier it is.
  pickRandom(roll) {
    let ids = this.rules().map(x => x.id).filter(id => this.unlocked.includes(id));
    const last = this.history.length ? this.history[this.history.length - 1].opening : '';
    if (ids.length > 1) ids = ids.filter(id => id !== last);
    const ws = ids.map(id => 1 / (1 + this.stats(id).plays));
    let t = ws.reduce((a, b) => a + b, 0) * roll;
    for (let i = 0; i < ids.length; i++) { t -= ws[i]; if (t < 0) return ids[i]; }
    return ids[ids.length - 1];
  }
  // How a locked opening is opened.
  hint(id) {
    const x = this.R.openings.find(q => q.id === id); const text = this.D.openings[id].unlock || '';
    return x.after ? `${text}, or finish ${x.after} runs (${Math.min(this.totals.runs, x.after)} so far)` : text;
  }
  // One line of the run history.
  line(s) {
    const home = ARRIVED.includes(s.result);
    const what = (this.R.results[s.result] || s.result) + (home ? '' : (NO_PLACE.includes(s.result) ? '' : ` at ${s.place}`) + `, day ${s.day}`);
    const who = home ? (s.alive.length ? `With ${s.alive.join(', ')}` : 'Alone') + '. ' : '';
    return `${what}. ${who}${s.ledger} in the ledger.`;
  }
  // For the comparison with the C++: the run, what it unlocked, the state after it, one random pick.
  describe(s, won, roll) {
    const t = this.totals; const e = this.endings();
    return `Y:${s.opening}|${s.seed}|${s.result}|${s.day}|${s.place}|${s.alive.join(',')}|${s.ledger}|${s.fever}|${s.emptyTank ? 1 : 0}\n`
      + `YH:${this.line(s)}\n` + `YW:${won.join(',')}\n` + `YT:${COUNTERS.map(k => t[k]).join(',')}|${this.unlocked.join(',')}|${this.history.length}|${e.found}/${e.of}\n`
      + `YR:${this.pickRandom(roll)}\n` + this.rules().filter(x => !this.unlocked.includes(x.id)).map(x => `YL:${x.id}|${this.hint(x.id)}\n`).join('');
  }
}
module.exports = { Profile, COUNTERS };
