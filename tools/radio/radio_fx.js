// Whiteout Road: turns clean voice files into broken-up emergency radio. No dependencies; see README.md here.
//   node tools/radio/radio_fx.js --in <folder> [--out <folder>] [--scene wreck] [--say] [--pcm]
// Reads data/radio_lines.json and <in>/<line id>.wav (mono, 16-bit PCM or IMA ADPCM).
// Writes <out>/<line id>.wav: mono, IMA ADPCM like the other voice files. The hiss between lines is made by the game itself (WRAudio.cpp).
'use strict';
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process');
const ROOT = path.resolve(__dirname, '..', '..');
const args = process.argv.slice(2), flag = n => args.includes('--' + n), opt = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : d; };
const cfg = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'data', 'radio_lines.json'), 'utf8'));
const IN = opt('in', path.join(ROOT, 'tools', 'tts', 'radio_clean')), OUT = opt('out', path.join(ROOT, 'WhiteoutRoad', 'Content', 'Audio', 'Radio'));
const scene = cfg.scenes[opt('scene', 'wreck')];
if (!scene) { console.log('No such scene in radio_lines.json. There are: ' + Object.keys(cfg.scenes).join(', ')); process.exit(1); }

// Loudness of the loud half of a clip, in dBFS. Narration is levelled to about -17 by generate_voices.js.
const VOICE_DB = -25, BED_DB = -42, BURST_DB = -28, HISS_DB = -40, PEAK = 0.7;
const lin = db => Math.pow(10, db / 20), dB = v => 20 * Math.log10(Math.max(v, 1e-9));

function mulberry(a) { return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function seedOf(s) { let h = 0x811C9DC5; for (const c of Buffer.from(s)) h = Math.imul(h ^ c, 16777619); return h >>> 0; }

// ---- WAV in and out
const STEP = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767];
const IDX = [-1, -1, -1, -1, 2, 4, 6, 8], BLOCK = 1024, PER = (BLOCK - 4) * 2 + 1;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
function nibble(st, code) {
  const step = STEP[st.i]; let d = step >> 3; if (code & 4) d += step; if (code & 2) d += step >> 1; if (code & 1) d += step >> 2;
  st.p = clamp(st.p + (code & 8 ? -d : d), -32768, 32767); st.i = clamp(st.i + IDX[code & 7], 0, 88); return st.p / 32768;
}
function readWav(file) {
  const b = fs.readFileSync(file); if (b.toString('ascii', 0, 4) !== 'RIFF') throw new Error('not a WAV file: ' + file);
  let at = 12, f = null, data = null, count = 0;
  while (at + 8 <= b.length) {
    const id = b.toString('ascii', at, at + 4), size = b.readUInt32LE(at + 4), p = at + 8;
    if (id === 'fmt ') f = { tag: b.readUInt16LE(p), ch: b.readUInt16LE(p + 2), rate: b.readUInt32LE(p + 4), block: b.readUInt16LE(p + 12), bits: b.readUInt16LE(p + 14) };
    if (id === 'fact') count = b.readUInt32LE(p);
    if (id === 'data') { data = b.subarray(p, Math.min(b.length, p + size)); break; }
    at = p + size + (size & 1);
  }
  if (!f || !data || f.ch !== 1) throw new Error('need a mono WAV file: ' + file);
  if (f.tag === 1 && f.bits === 16) { const s = new Float32Array(data.length >> 1); for (let i = 0; i < s.length; i++) s[i] = data.readInt16LE(i * 2) / 32768; return { rate: f.rate, s }; }
  if (f.tag !== 0x11 || f.bits !== 4) throw new Error('need 16-bit PCM or IMA ADPCM: ' + file);
  const out = [];
  for (let o = 0; o + 4 <= data.length; o += f.block) {
    const st = { p: data.readInt16LE(o), i: clamp(data[o + 2], 0, 88) }; out.push(st.p / 32768);
    for (let k = o + 4; k < Math.min(o + f.block, data.length); k++) { out.push(nibble(st, data[k] & 15)); out.push(nibble(st, data[k] >> 4)); }
  }
  return { rate: f.rate, s: Float32Array.from(count ? out.slice(0, count) : out) };
}
function pcmWav(w) {
  const h = Buffer.alloc(44 + w.s.length * 2); h.write('RIFF', 0); h.writeUInt32LE(h.length - 8, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16);
  h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(w.rate, 24); h.writeUInt32LE(w.rate * 2, 28); h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(w.s.length * 2, 40);
  w.s.forEach((v, i) => h.writeInt16LE(clamp(Math.round(v * 32767), -32768, 32767), 44 + i * 2)); return h;
}
function adpcmWav(w) { // same layout as generate_voices.js
  const n = w.s.length, blocks = Math.ceil(n / PER), pcm = i => i < n ? clamp(Math.round(w.s[i] * 32767), -32768, 32767) : 0;
  const body = Buffer.alloc(blocks * BLOCK), st = { p: 0, i: 0 };
  for (let b = 0; b < blocks; b++) {
    const at = b * BLOCK; st.p = pcm(b * PER); body.writeInt16LE(st.p, at); body[at + 2] = st.i;
    for (let k = 1; k < PER; k++) {
      const step = STEP[st.i]; let diff = pcm(b * PER + k) - st.p, code = 0;
      if (diff < 0) { code = 8; diff = -diff; }
      if (diff >= step) { code |= 4; diff -= step; } if (diff >= step >> 1) { code |= 2; diff -= step >> 1; } if (diff >= step >> 2) code |= 1;
      nibble(st, code); const pos = at + 4 + ((k - 1) >> 1); body[pos] |= (k - 1) & 1 ? code << 4 : code;
    }
  }
  const h = Buffer.alloc(60); h.write('RIFF', 0); h.writeUInt32LE(52 + body.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(20, 16);
  h.writeUInt16LE(0x11, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(w.rate, 24); h.writeUInt32LE(Math.round(w.rate * BLOCK / PER), 28); h.writeUInt16LE(BLOCK, 32); h.writeUInt16LE(4, 34); h.writeUInt16LE(2, 36); h.writeUInt16LE(PER, 38);
  h.write('fact', 40); h.writeUInt32LE(4, 44); h.writeUInt32LE(n, 48); h.write('data', 52); h.writeUInt32LE(body.length, 56);
  return Buffer.concat([h, body]);
}

// ---- sound tools
function biquad(s, rate, type, hz, q) {
  const w = 2 * Math.PI * hz / rate, c = Math.cos(w), a = Math.sin(w) / (2 * q), k = type === 'hp' ? (1 + c) / 2 : (1 - c) / 2, a0 = 1 + a;
  const b0 = k / a0, b1 = (type === 'hp' ? -2 : 2) * k / a0, a1 = -2 * c / a0, a2 = (1 - a) / a0; let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  const o = new Float32Array(s.length);
  for (let i = 0; i < s.length; i++) { const y = b0 * s[i] + b1 * x1 + b0 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = s[i]; y2 = y1; y1 = y; o[i] = y; }
  return o;
}
function band(s, rate) { let o = s; for (const q of [0.54, 1.31]) { o = biquad(o, rate, 'hp', 350, q); o = biquad(o, rate, 'lp', 2800, q); } return o; }
function loudness(s, rate) { // rms of the louder half, in 50 ms windows
  const win = Math.round(rate * 0.05), e = []; for (let i = 0; i + win <= s.length; i += win) { let q = 0; for (let j = 0; j < win; j++) q += s[i + j] * s[i + j]; e.push(q / win); }
  e.sort((x, y) => y - x); const top = e.slice(0, Math.max(1, e.length >> 1)); return Math.sqrt(top.reduce((x, y) => x + y, 0) / top.length) || 1e-6;
}
function level(s, rate, db) { const g = lin(db) / loudness(s, rate); return s.map(v => v * g); }
// hiss with crackle on top, already in the radio's band
function noise(n, rate, rnd, crackle) {
  const o = new Float32Array(n); let c = 0;
  for (let i = 0; i < n; i++) { if (rnd() < crackle / rate) c = (rnd() < 0.5 ? -1 : 1) * (3 + rnd() * 6); o[i] = rnd() * 2 - 1 + c; c *= 0.93; }
  return band(o, rate);
}

// Where each word starts, as a fraction of the time somebody is speaking: longer words take longer.
function wordStarts(text) {
  const list = text.match(/[A-Za-z0-9']+/g) || [], w = list.map(x => x.length + 1.5), sum = w.reduce((a, b) => a + b, 0); let at = 0;
  return list.map((x, i) => { const f = at / sum; at += w[i]; return { word: x.toLowerCase(), f }; });
}
// Turns that fraction into a sample index, stepping over the pauses in the recording.
function speechClock(s, rate) {
  const win = Math.round(rate * 0.02), th = loudness(s, rate) * 0.12, on = [];
  for (let i = 0; i + win <= s.length; i += win) { let q = 0; for (let j = 0; j < win; j++) q += s[i + j] * s[i + j]; if (Math.sqrt(q / win) > th) on.push(i); }
  // the estimate can miss by a syllable, so a word near a pause is taken to start right after that pause
  const near = Math.round(0.15 / 0.02), gap = k => k > 0 && k < on.length && on[k] - on[k - 1] > rate * 0.1;
  return (f, isWord) => {
    if (!on.length) return Math.floor(f * s.length);
    const k = Math.min(on.length - 1, Math.floor(f * on.length));
    if (isWord) for (let d = 0; d <= near; d++) { if (gap(k + d)) return on[k + d]; if (gap(k - d)) return on[k - d]; }
    return on[k];
  };
}

// Somebody in the same place as the listener: the clean voice, only levelled ("dry"). "ears": the same voice heard through ringing ears.
const TALK_DB = -18;
function talk(line, w) {
  let v = w.s; const ears = line.fx === 'ears';
  if (ears) { const a = 1 - Math.exp(-2 * Math.PI * 1100 / w.rate); for (let pass = 0; pass < 2; pass++) { let y = 0; v = v.map(x => (y += a * (x - y))); } }
  v = level(v, w.rate, (ears ? TALK_DB - 5 : TALK_DB) + (scene.talkDb || 0)); let peak = 0; for (const x of v) peak = Math.max(peak, Math.abs(x));
  const g = peak > 0.9 ? 0.9 / peak : 1, edge = Math.round(w.rate * 0.01);
  return { rate: w.rate, s: v.map((x, i) => x * g * Math.min(1, i / edge, (v.length - 1 - i) / edge)), log: [ears ? 'through ringing ears' : 'clean'], cut: null };
}

// Somebody talking on the other side of a car window: only the low part of the voice comes through. No radio noise.
function glass(line, w) {
  const a = 1 - Math.exp(-2 * Math.PI * 650 / w.rate); let v = w.s;
  for (let pass = 0; pass < 3; pass++) { let y = 0; v = v.map(x => (y += a * (x - y))); }
  v = level(v, w.rate, VOICE_DB); let peak = 0; for (const x of v) peak = Math.max(peak, Math.abs(x));
  const g = peak > PEAK ? PEAK / peak : 1, edge = Math.round(w.rate * 0.01); return { rate: w.rate, s: v.map((x, i) => x * g * Math.min(1, i / edge, (v.length - 1 - i) / edge)), log: ['through glass'], cut: null };
}

// Somebody reading aloud at the far end of a stone hall: dulled, and the walls answer for a second and a half. No radio noise.
function hall(line, w) {
  const tail = Math.round(w.rate * 1.5), n = w.s.length + tail, a = 1 - Math.exp(-2 * Math.PI * 2100 / w.rate), dry = new Float32Array(n); let y = 0;
  for (let i = 0; i < w.s.length; i++) dry[i] = (y += a * (w.s[i] - y));
  const wet = new Float32Array(n); // four echoes that feed themselves, none a multiple of another, each darker than the last
  for (const [ms, back] of [[43.7, 0.80], [57.1, 0.77], [71.9, 0.74], [89.3, 0.70]]) { const d = Math.round(w.rate * ms / 1000), e = new Float32Array(n); let z = 0; for (let i = d; i < n; i++) { z += 0.45 * (e[i - d] - z); e[i] = dry[i - d] + back * z; wet[i] += e[i] / 4; } }
  const v = level(dry.map((x, i) => x * 0.6 + wet[i] * 0.75), w.rate, VOICE_DB + 2); let peak = 0; for (const x of v) peak = Math.max(peak, Math.abs(x));
  const g = peak > PEAK ? PEAK / peak : 1, edge = Math.round(w.rate * 0.01), out = Math.round(w.rate * 0.4); return { rate: w.rate, s: v.map((x, i) => x * g * Math.min(1, i / edge, (n - 1 - i) / out)), log: ['in a hall'], cut: null };
}

function treat(line, w) {
  if (line.fx === 'tannoy') return tannoy(line, w);
  if (line.fx === 'dry' || line.fx === 'ears') return talk(line, w);
  if (line.fx === 'glass') return glass(line, w);
  if (line.fx === 'hall') return hall(line, w);
  const rate = w.rate, rnd = mulberry(seedOf(line.id)), sec = t => Math.round(t * rate), clock = speechClock(w.s, rate);
  const pre = sec(0.16), endDead = line.end === 'dead', endStatic = line.end === 'static';
  // a line that dies is cut while the last word is still sounding
  const voiceLen = endDead ? Math.min(w.s.length, clock(1) - sec(0.05)) : w.s.length;
  const post = endDead ? sec(0.35) : endStatic ? sec(0.9) : sec(0.32), n = pre + voiceLen + post;

  // voice: narrow band, compressed, clipped a little, narrowed again
  let v = band(w.s, rate); { const g = 0.25 / loudness(v, rate); let env = 0; const up = 1 - Math.exp(-1 / (rate * 0.004)), dn = 1 - Math.exp(-1 / (rate * 0.12));
    v = v.map(x => { x *= g; const a = Math.abs(x); env += (a - env) * (a > env ? up : dn); return Math.tanh(x * Math.pow(Math.max(env, 0.03) / 0.2, -0.65) * 2.2) * 0.6; }); }
  v = level(band(v, rate), rate, VOICE_DB);

  const hiss = level(noise(n, rate, rnd, 14), rate, HISS_DB), roar = level(noise(n, rate, rnd, 90), rate, VOICE_DB - 1);
  const voiceGain = new Float32Array(n).fill(1), hissGain = new Float32Array(n).fill(1), roarGain = new Float32Array(n);
  const p1 = rnd() * 6.28, p2 = rnd() * 6.28; // slow fading, about 5 dB deep, with the hiss rising as the voice sinks
  for (let i = 0; i < n; i++) { const t = i / rate, f = 0.5 + 0.3 * Math.sin(6.28 * 0.31 * t + p1) + 0.2 * Math.sin(6.28 * 0.83 * t + p2); voiceGain[i] = 0.58 + 0.42 * f; hissGain[i] = 1.6 - 0.8 * f; }
  const edge = sec(0.006), log = [], starts = wordStarts(line.text);
  for (const d of line.drop || []) {
    let f = d.at;
    if (d.word) { const hits = starts.filter(x => x.word === d.word.toLowerCase()); const hit = hits[(d.nth || 1) - 1]; if (!hit) throw new Error(`${line.id}: the word "${d.word}" is not in the line`); f = hit.f; }
    const a = pre + clock(f, !!d.word), z = Math.min(n, a + sec(d.len)); log.push(`${d.kind} ${(a / rate).toFixed(2)}-${(z / rate).toFixed(2)}`);
    for (let i = a; i < z; i++) {
      const k = Math.min(1, (i - a) / edge, (z - i) / edge);
      const chop = d.kind === 'flutter' ? (Math.floor((i - a) / sec(0.028)) % 2 ? 0 : 0.9) : 1;
      voiceGain[i] *= 1 - k * chop; if (d.kind === 'static') roarGain[i] = Math.max(roarGain[i], k); if (d.kind === 'dead') hissGain[i] *= 1 - 0.9 * k;
    }
  }
  const voiceEnd = pre + voiceLen;
  for (let i = voiceEnd; i < n; i++) {
    const t = (i - voiceEnd) / rate, left = (n - i) / rate;
    if (endStatic) roarGain[i] = Math.min(1, t / 0.02, left / 0.25);
    else if (endDead) { hissGain[i] = t < 0.03 ? 1 - t / 0.03 : 0; } // the carrier goes with the voice; what follows is silence
    else roarGain[i] = t > 0.06 ? 0.8 * Math.exp(-(t - 0.06) / 0.05) : 0; // squelch tail
  }
  const o = new Float32Array(n), click = sec(0.012);
  for (let i = 0; i < n; i++) {
    let x = hiss[i] * hissGain[i] + roar[i] * roarGain[i];
    if (i >= pre && i < voiceEnd) { const k = Math.min(1, (i - pre) / edge, endDead ? (voiceEnd - i) / sec(0.002) : (voiceEnd - i) / edge); x += v[i - pre] * voiceGain[i] * k; }
    for (const c of endDead || endStatic ? [sec(0.02)] : [sec(0.02), voiceEnd + sec(0.02)]) if (i >= c && i < c + click) { const t = (i - c) / rate; x += lin(VOICE_DB) * 1.6 * Math.sin(6.28 * 900 * t) * Math.exp(-t / 0.003); }
    o[i] = x * Math.min(1, i / edge, (n - 1 - i) / edge);
  }
  let g = lin(VOICE_DB) / loudness(o.subarray(pre, voiceEnd), rate), peak = 0; for (const x of o) peak = Math.max(peak, Math.abs(x) * g); if (peak > PEAK) g *= PEAK / peak;
  return { rate, s: o.map(x => x * g), log, cut: endDead ? (voiceEnd / rate).toFixed(2) : null };
}

function bed(rate) { // whole ADPCM blocks, so no padding falls into the loop; the end is blended into the start
  const n = Math.ceil(6 * rate / PER) * PER, x = Math.round(rate * 0.4), a = noise(n + x + rate, rate, mulberry(seedOf('bed')), 9).subarray(rate), o = new Float32Array(n);
  for (let i = 0; i < n; i++) { const k = i / x; o[i] = i < x ? a[i] * Math.sin(k * Math.PI / 2) + a[n + i] * Math.cos(k * Math.PI / 2) : a[i]; o[i] *= 1 + 0.25 * Math.sin(2 * Math.PI * 2 * i / n) + 0.15 * Math.sin(2 * Math.PI * 5 * i / n); }
  return { rate, s: level(o, rate, BED_DB) };
}
function burst(k, rate) {
  const len = [0.18, 0.35, 0.6][k - 1], n = Math.round(len * rate), rnd = mulberry(seedOf('burst' + k)), a = noise(n, rate, rnd, 120), hold = Math.round(rate * 0.03); let g = 1;
  for (let i = 0; i < n; i++) { if (i % hold === 0) g = 0.35 + 0.65 * rnd(); a[i] *= g * Math.min(1, i / (rate * 0.004), (n - i) / (rate * 0.05)); }
  return { rate, s: level(a, rate, BURST_DB) };
}

// A loudspeaker on a pole across an open road: narrow and a little overdriven, then two late echoes off the bridge. No radio noise.
function tannoy(line, w) {
  const n = w.s.length + Math.round(w.rate * 0.9), v = level(band(w.s, w.rate), w.rate, -14).map(x => Math.tanh(x * 3) / 3), o = new Float32Array(n);
  for (const [ms, g] of [[0, 1], [230, 0.38], [610, 0.16]]) { const d = Math.round(w.rate * ms / 1000), a = 1 - Math.exp(-2 * Math.PI * (ms ? 1400 : 9000) / w.rate); let y = 0; for (let i = d; i < n; i++) { y += a * ((v[i - d] || 0) - y); o[i] += g * y; } }
  const s = level(o, w.rate, VOICE_DB); let peak = 0; for (const x of s) peak = Math.max(peak, Math.abs(x));
  const g = peak > PEAK ? PEAK / peak : 1, edge = Math.round(w.rate * 0.01); return { rate: w.rate, s: s.map((x, i) => x * g * Math.min(1, i / edge, (n - 1 - i) / edge)), log: ['loudspeaker'], cut: null };
}

// ---- --say: make the clean voices first, with the offline voice tool in tools/tts
function say() {
  const VOICES = ['af', 'af_bella', 'af_nicole', 'af_sarah', 'af_sky', 'am_adam', 'am_michael', 'bf_emma', 'bf_isabella', 'bm_george', 'bm_lewis'], T = path.join(ROOT, 'tools', 'tts'), M = path.join(T, 'model');
  const exe = path.join(T, 'tool', 'bin', 'sherpa-onnx-offline-tts.exe'); if (!fs.existsSync(exe)) { console.log('The voice tool is not in tools/tts. See tools/README.md.'); process.exit(1); }
  fs.mkdirSync(IN, { recursive: true });
  // --only <id>: one line. "gap": the line is said in pieces, split at "...", with that many seconds of quiet between them
  for (const l of scene.lines.filter(l => !opt('only') || l.id === opt('only'))) {
   const pieces = l.gap ? l.text.split('...') : [l.text], made = [];
   for (const piece of pieces) {
    const text = piece.replace(/\.\.\./g, ' ').replace(/\b9\b/g, 'nine').replace(/\s+/g, ' ').trim().replace(/([^.!?])$/, '$1.');
    const r = spawnSync(exe, ['--kokoro-model=' + path.join(M, 'model.int8.onnx'), '--kokoro-voices=' + path.join(M, 'voices.bin'), '--kokoro-tokens=' + path.join(M, 'tokens.txt'), '--kokoro-lexicon=' + path.join(ROOT, 'tools', 'lexicon-extra.txt') + ',' + path.join(M, 'lexicon-en-us.txt'),
      '--num-threads=2', '--sid=' + VOICES.indexOf(l.voice || cfg.voice.voice), '--kokoro-length-scale=' + (l.pace || cfg.voice.pace), '--tts-silence-scale=0.35', '--output-filename=' + path.join(IN, l.id + '.wav'), text], { stdio: 'ignore', windowsHide: true });
    if (r.status !== 0) { console.log('The voice tool failed on ' + l.id); process.exit(1); }
    if (l.gap) { // without the tool's own quiet before and after the word
      const w = readWav(path.join(IN, l.id + '.wav')), loud = v => Math.abs(v) > 0.012; let i0 = 0, i1 = w.s.length;
      while (i0 < i1 && !loud(w.s[i0])) i0++; while (i1 > i0 && !loud(w.s[i1 - 1])) i1--;
      const pad = Math.round(w.rate * 0.03); made.push({ rate: w.rate, s: Array.from(w.s).slice(Math.max(0, i0 - pad), i1 + pad) });
    }
   }
   if (l.gap) {
     const s = []; made.forEach((w, i) => { if (i) for (let k = 0; k < w.rate * l.gap; k++) s.push(0); for (const v of w.s) s.push(v); });
     fs.writeFileSync(path.join(IN, l.id + '.wav'), pcmWav({ rate: made[0].rate, s: Float64Array.from(s) }));
   }
  }
}

if (opt('only')) scene.lines = scene.lines.filter(l => l.id === opt('only'));
if (flag('say')) say();
const missing = scene.lines.filter(l => !fs.existsSync(path.join(IN, l.id + '.wav')));
if (missing.length) { console.log('Missing in ' + IN + ': ' + missing.map(l => l.id + '.wav').join(', ')); process.exit(1); }
fs.mkdirSync(OUT, { recursive: true });
const save = (name, w) => { const b = flag('pcm') ? pcmWav(w) : adpcmWav(w); fs.writeFileSync(path.join(OUT, name + '.wav'), b); return b.length; };
let rate = 24000, bytes = 0;
scene.lines.forEach((l, i) => {
  const w = treat(l, readWav(path.join(IN, l.id + '.wav'))); rate = w.rate; bytes += save(l.id, w);
  const len = w.s.length / w.rate, next = scene.lines[i + 1], end = l.start + len;
  console.log(`${l.id}  ${len.toFixed(2)} s  plays ${l.start.toFixed(1)}-${end.toFixed(1)}  ${dB(loudness(w.s, w.rate)).toFixed(1)} dBFS  ${w.log.join(', ')}${w.cut ? `, dies at ${w.cut}` : ''}`);
  if (next && end + l.pauseAfter > next.start + 0.05) console.log(`  the pause before ${next.id} is only ${(next.start - end).toFixed(1)} s (wanted ${l.pauseAfter}); move its start to ${(end + l.pauseAfter).toFixed(1)}`);
});
console.log(`Written to ${OUT}: ${scene.lines.length} files, ${Math.round(bytes / 1024)} KB`);
