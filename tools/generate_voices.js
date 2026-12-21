// Whiteout Road: makes the voice files with the offline voice tool in tools/tts (see tools/README.md).
//   node tools/generate_voices.js [--jobs 3] [--force] [--limit N] [--only <speaker>] [--all-wordings] [--list]
// Reads data/voice_lines.csv, data/voice_variants.csv and data/voices.json.
// Writes WhiteoutRoad/Content/Audio/VO/<speaker>/<id>[_<variant>].wav (mono, 24 kHz, IMA ADPCM), skipping files that exist.
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const ROOT = path.resolve(__dirname, '..'), TTS = path.join(ROOT, 'tools', 'tts');
const OUT = path.join(ROOT, 'WhiteoutRoad', 'Content', 'Audio', 'VO'), TMP = path.join(TTS, 'tmp');
const args = process.argv.slice(2), flag = n => args.includes('--' + n), opt = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : d; };
const VOICES = ['af', 'af_bella', 'af_nicole', 'af_sarah', 'af_sky', 'am_adam', 'am_michael', 'bf_emma', 'bf_isabella', 'bm_george', 'bm_lewis'];
const COMPANIONS = ['walt', 'mara', 'dale', 'irene', 'toby', 'vivian'];

function csv(file) {
  return fs.readFileSync(file, 'utf8').trim().split(/\r?\n/).slice(1).map(l => {
    const o = []; let c = '', q = false;
    for (let i = 0; i < l.length; i++) { const ch = l[i]; if (q) { if (ch === '"') { if (l[i + 1] === '"') { c += '"'; i++; } else q = false; } else c += ch; } else if (ch === '"') q = true; else if (ch === ',') { o.push(c); c = ''; } else c += ch; }
    o.push(c); return o;
  });
}
const ONES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
const TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
function words(n) {
  if (n < 20) return ONES[n];
  if (n < 100) return TENS[Math.floor(n / 10)] + (n % 10 ? ' ' + ONES[n % 10] : '');
  if (n < 1000) return ONES[Math.floor(n / 100)] + ' hundred' + (n % 100 ? ' and ' + words(n % 100) : '');
  return words(Math.floor(n / 1000)) + ' thousand' + (n % 1000 ? ' ' + words(n % 1000) : '');
}
// what is said, as opposed to what is shown: plain quotes, numbers as words, no symbols the tool would drop
function spoken(text) {
  let t = text.replace(/[\u2018\u2019]/g, "'").replace(/[\u201C\u201D"]/g, '').replace(/[\u2013\u2014]/g, ', ').replace(/\u2026/g, '...');
  t = t.replace(/(\d+)\s*\/\s*(\d+)/g, (m, a, b) => words(+a) + ' of ' + words(+b)).replace(/\d+/g, m => words(+m));
  t = t.replace(/&/g, ' and ').replace(/-/g, ' ').replace(/[()\[\]*_]/g, ' ').replace(/\s+/g, ' ').replace(/ ,/g, ',').trim();
  if (!/[.!?]$/.test(t)) t += '.';
  return t;
}
function loadLexicon() {
  const set = new Set();
  for (const f of [path.join(ROOT, 'tools', 'lexicon-extra.txt'), path.join(TTS, 'model', 'lexicon-en-us.txt')])
    for (const l of fs.readFileSync(f, 'utf8').split('\n')) { if (l[0] === '#') continue; const i = l.indexOf('||'); if (i > 0) set.add(l.slice(0, i).trim().toLowerCase()); }
  return set;
}

// ---- sound: read 16-bit WAV, trim, level, write IMA ADPCM WAV
function readWav(file) {
  const b = fs.readFileSync(file); let at = 12, rate = 0, data = null;
  while (at + 8 <= b.length) { const id = b.toString('ascii', at, at + 4), size = b.readUInt32LE(at + 4); if (id === 'fmt ') rate = b.readUInt32LE(at + 12); if (id === 'data') { data = b.subarray(at + 8, Math.min(b.length, at + 8 + size)); break; } at += 8 + size + (size & 1); }
  if (!data) throw new Error('no audio in ' + file);
  const s = new Float32Array(data.length >> 1); for (let i = 0; i < s.length; i++) s[i] = data.readInt16LE(i * 2) / 32768;
  return { rate, s };
}
function tidy(w) {
  const { rate, s } = w, thr = 0.012, pad = Math.round(rate * 0.06);
  let a = 0, z = s.length - 1; while (a < s.length && Math.abs(s[a]) < thr) a++; while (z > a && Math.abs(s[z]) < thr) z--;
  a = Math.max(0, a - pad); z = Math.min(s.length - 1, z + pad * 2);
  let out = s.subarray(a, z + 1); if (out.length < 8) return { rate, s: new Float32Array(0), clipped: 0 };
  // level: loudness of the loud half of the file to about -17 dBFS, never letting a peak past -1.5 dBFS
  const win = Math.round(rate * 0.05), e = []; for (let i = 0; i + win <= out.length; i += win) { let q = 0; for (let j = 0; j < win; j++) q += out[i + j] * out[i + j]; e.push(q / win); }
  e.sort((x, y) => y - x); const top = e.slice(0, Math.max(1, e.length >> 1)); const rms = Math.sqrt(top.reduce((x, y) => x + y, 0) / top.length) || 1e-6;
  let peak = 0; for (const v of out) peak = Math.max(peak, Math.abs(v));
  const gain = Math.min(0.14 / rms, 0.84 / peak);
  const res = new Float32Array(out.length); let clipped = 0; const fade = Math.round(rate * 0.008);
  for (let i = 0; i < out.length; i++) { let v = out[i] * gain; if (i < fade) v *= i / fade; if (out.length - 1 - i < fade) v *= (out.length - 1 - i) / fade; if (Math.abs(v) >= 0.999) clipped++; res[i] = v; }
  return { rate, s: res, clipped };
}
const STEP = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767];
const IDX = [-1, -1, -1, -1, 2, 4, 6, 8];
function adpcmWav(w) {
  const BLOCK = 1024, PER = (BLOCK - 4) * 2 + 1, n = w.s.length, blocks = Math.ceil(n / PER);
  const pcm = i => i < n ? Math.max(-32768, Math.min(32767, Math.round(w.s[i] * 32767))) : 0;
  const body = Buffer.alloc(blocks * BLOCK); let index = 0;
  for (let b = 0; b < blocks; b++) {
    let at = b * BLOCK, pred = pcm(b * PER); index = Math.max(0, Math.min(88, index));
    body.writeInt16LE(pred, at); body[at + 2] = index; body[at + 3] = 0; at += 4;
    for (let k = 1; k < PER; k++) {
      const step = STEP[index]; let diff = pcm(b * PER + k) - pred, code = 0;
      if (diff < 0) { code = 8; diff = -diff; }
      let d = step >> 3; if (diff >= step) { code |= 4; diff -= step; d += step; } if (diff >= step >> 1) { code |= 2; diff -= step >> 1; d += step >> 1; } if (diff >= step >> 2) { code |= 1; d += step >> 2; }
      pred = Math.max(-32768, Math.min(32767, pred + (code & 8 ? -d : d))); index = Math.max(0, Math.min(88, index + IDX[code & 7]));
      const pos = at + ((k - 1) >> 1); if ((k - 1) & 1) body[pos] |= code << 4; else body[pos] = code;
    }
  }
  const h = Buffer.alloc(60); h.write('RIFF', 0); h.writeUInt32LE(52 + body.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(20, 16);
  h.writeUInt16LE(0x11, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(w.rate, 24); h.writeUInt32LE(Math.round(w.rate * BLOCK / PER), 28); h.writeUInt16LE(BLOCK, 32); h.writeUInt16LE(4, 34); h.writeUInt16LE(2, 36); h.writeUInt16LE(PER, 38);
  h.write('fact', 40); h.writeUInt32LE(4, 44); h.writeUInt32LE(n, 48); h.write('data', 52); h.writeUInt32LE(body.length, 56);
  return Buffer.concat([h, body]);
}

// ---- the list of files to make
const cfg = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'voices.json'), 'utf8'));
const lines = csv(path.join(ROOT, 'data', 'voice_lines.csv')), variants = csv(path.join(ROOT, 'data', 'voice_variants.csv'));
const cap = flag('all-wordings') ? 1e9 : (cfg.maxWordings || 30);
const jobs = [], skippedWordings = [];
const castFor = (speaker, id) => speaker === 'unknown' ? (cfg.unknownSpeakers[id] || cfg.unknownSpeakers.default) : speaker;
const add = (folder, name, text, id) => { const who = castFor(folder, id), c = cfg.cast[who]; if (!c) { console.log('no voice cast for', folder, id); return; } jobs.push({ file: path.join(OUT, folder, name + '.wav'), text: spoken(text), sid: VOICES.indexOf(c.voice), pace: c.pace, who: folder }); };
const wordings = {};
for (const [id, speaker, kind, filled, n, context, text] of lines) {
  wordings[id] = { n: +n, context, text };
  if (filled === 'yes') continue;
  if (speaker === 'varies') { for (const c of COMPANIONS) add(c, id, text, id); } else add(speaker, id, text, id);
}
for (const [id, variant, speaker, text] of variants) {
  const w = wordings[id]; if (!w) continue;
  if (w.n > cap) { if (!skippedWordings.includes(id)) skippedWordings.push(id); continue; }
  if (speaker === 'varies') { for (const c of COMPANIONS) add(c, id + '_' + variant, text, id); } else add(speaker, id + '_' + variant, text, id);
}
const only = opt('only', '');
let todo = jobs.filter(j => (!only || j.who === only) && (flag('force') || !fs.existsSync(j.file)));
const lex = loadLexicon(), oov = new Map();
for (const j of jobs) for (const w of j.text.toLowerCase().match(/[a-z]+(?:'[a-z]+)*/g) || []) if (!lex.has(w)) oov.set(w, (oov.get(w) || 0) + 1);
console.log(`${jobs.length} voice files in the plan (${lines.length} lines; ${skippedWordings.length} lines with more than ${cap} wordings left as text), ${jobs.length - todo.length} already there, ${todo.length} to make.`);
if (oov.size) console.log('Words the tool cannot say (add them to tools/lexicon-extra.txt): ' + [...oov.keys()].join(' '));
if (flag('list')) { for (const id of skippedWordings) console.log('  left as text:', wordings[id].n, 'wordings |', wordings[id].context, '|', wordings[id].text.slice(0, 80)); process.exit(0); }
if (opt('limit', '')) todo = todo.slice(0, +opt('limit'));

// ---- run
const exe = path.join(TTS, 'tool', 'bin', 'sherpa-onnx-offline-tts.exe');
if (!fs.existsSync(exe)) { console.log('The voice tool is not in tools/tts. See tools/README.md.'); process.exit(1); }
fs.mkdirSync(TMP, { recursive: true });
let done = 0, secs = 0, bytes = 0; const bad = []; const t0 = Date.now();
function one(j, slot) {
  return new Promise(res => {
    const tmp = path.join(TMP, `w${slot}.wav`);
    const p = spawn(exe, ['--kokoro-model=' + path.join(TTS, 'model', 'model.int8.onnx'), '--kokoro-voices=' + path.join(TTS, 'model', 'voices.bin'), '--kokoro-tokens=' + path.join(TTS, 'model', 'tokens.txt'),
      '--kokoro-lexicon=' + path.join(ROOT, 'tools', 'lexicon-extra.txt') + ',' + path.join(TTS, 'model', 'lexicon-en-us.txt'), '--num-threads=2', '--sid=' + j.sid, '--kokoro-length-scale=' + j.pace, '--tts-silence-scale=0.35', '--output-filename=' + tmp, j.text], { stdio: 'ignore', windowsHide: true });
    p.on('error', e => { bad.push(j.file + ': ' + e.message); res(); });
    p.on('close', code => {
      try {
        if (code !== 0) throw new Error('tool exit ' + code);
        const w = tidy(readWav(tmp)), dur = w.s.length / w.rate;
        if (dur < 0.2) throw new Error('empty');
        if (dur < j.text.length / 40) throw new Error('too short for its words (' + dur.toFixed(1) + ' s)');
        if (w.clipped) throw new Error('clipped');
        const out = adpcmWav(w); fs.mkdirSync(path.dirname(j.file), { recursive: true }); fs.writeFileSync(j.file, out); secs += dur; bytes += out.length;
      } catch (e) { bad.push(path.relative(OUT, j.file) + ': ' + e.message + ' | ' + j.text.slice(0, 60)); }
      if (++done % 50 === 0) console.log(`  ${done}/${todo.length}  ${(secs / 60).toFixed(1)} min of speech  ${(bytes / 1048576).toFixed(1)} MB  ${Math.round((Date.now() - t0) / 1000)} s`);
      res();
    });
  });
}
(async () => {
  let next = 0; const n = Math.max(1, +opt('jobs', 3));
  await Promise.all(Array.from({ length: n }, async (_, slot) => { while (next < todo.length) await one(todo[next++], slot); }));
  fs.rmSync(TMP, { recursive: true, force: true });
  console.log(`Made ${done - bad.length} files, ${(secs / 60).toFixed(1)} minutes of speech, ${(bytes / 1048576).toFixed(1)} MB, in ${Math.round((Date.now() - t0) / 1000)} s. Problems: ${bad.length}`);
  for (const b of bad) console.log('  PROBLEM', b);
})();
