// Draws the shaders of WRStorm.cpp on a made-up night road, without Unreal: to judge shapes, sizes and speed of snow and fog
// and to notice mistakes in the shader text. Light and colour are only roughly those of the game.
//   NODE_PATH=$(npm root -g) node tools/storm/preview.js <out folder> [name=value ...]     values as in the list below; t=1,3,5 draws several moments
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const src = fs.readFileSync(path.join(__dirname, '../../WhiteoutRoad/Source/WhiteoutRoad/WRStorm.cpp'), 'utf8');
const cut = n => { const m = src.match(new RegExp(`//<${n}>([\\s\\S]*?)//</${n}>`)); if (!m) throw new Error('no ' + n); return m[1]; };
const gl = s => s.replace(/float([234])/g, 'vec$1').replace(/\blerp\b/g, 'mix').replace(/\bfrac\b/g, 'fract').replace(/\bW\./g, '');
const layers = [...src.matchAll(/\{ (\d+), FVector\((\d+), (\d+), (\d+)\), ([\d.]+)f, ([\d.]+)f, ([\d.]+)f, ([\d.]+)f \}/g)].map(m => m.slice(1).map(Number));
const V = { w: 1280, h: 720, t: '4', snow: 1, fog: 0.055, storm: 1, haze: 1, banks: 1, drift: 1, gust: 0.5, calm: 0, blow: 1, near: 1, flakes: 1, ride: 0, eye: '-700,-120,165', look: '900,60,110', fov: 60, expo: 1.87, moon: .05, lamps: 1, old: 0, layer: -1 };
const [, , out, ...args] = process.argv;
for (const a of args) { const [k, v] = a.split('='); if (!(k in V)) throw new Error('no value ' + k); V[k] = typeof V[k] === 'number' ? +v : v; }
const head = `#version 300 es
precision highp float; precision highp int;
#define saturate(x) clamp(x, 0.0, 1.0)
uniform vec3 Front, Eye, Blow, Dir, Fwd, Right, UpV, Air, Go; uniform float Fall, T, Gust, Pixel, Banks, Low, Base, Tan, Asp, Expo, Moon, SheetMuch, Lamps, Glow0;
${gl(cut('shared'))}
const float Floor = 0.0;
struct Light { vec3 P, D, C; float cone; };
Light lamp(int i) {
  if (i == 0) return Light(vec3(620., -65., 75.), normalize(vec3(1., 0.03, -.08)), vec3(1., .86, .66) * 60., .87);
  if (i == 1) return Light(vec3(620., 65., 75.), normalize(vec3(1., -.03, -.08)), vec3(1., .86, .66) * 60., .87);
  if (i == 2) return Light(vec3(3300., -260., 80.), normalize(vec3(-1., .02, -.03)), vec3(1., .88, .7) * 60., .87);
  if (i == 3) return Light(vec3(3300., -140., 80.), normalize(vec3(-1., .02, -.03)), vec3(1., .88, .7) * 60., .87);
  if (i == 4) return Light(vec3(500., -620., 430.), vec3(0., 0., -1.), vec3(1., .6, .25) * 26., .2);
  return Light(vec3(120., 0., 85.), vec3(-1., 0., 0.), vec3(1., .05, .03) * 1.2, .0);
}
vec3 lit(vec3 p, vec3 view, float g) { vec3 s = vec3(0.); for (int i = 0; i < 6; i++) { Light L = lamp(i); vec3 d = p - L.P; float r = length(d) + 1.; d /= r; float c = dot(d, L.D); float a = smoothstep(L.cone, mix(L.cone, 1., .45), c) / max(.02, r * r * 1e-4); float ph = g < 0. ? 1. : (1. - g * g) / pow(1. + g * g - 2. * g * dot(d, -view), 1.5); s += L.C * a * ph * Lamps; } return s; }
`;
const sceneF = head + `
in vec2 uv; out vec4 col;
float box(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
vec2 U(vec2 a, vec2 b) { return a.x < b.x ? a : b; }
vec2 tree(vec3 p, vec3 at, float s) { p = (p - at) / s; float r = length(p.xy); float k = 170. * (1. - p.z / 1050.) * (0.72 + 0.28 * fract(-p.z / 110.)) * (0.9 + .1 * sin(atan(p.y, p.x) * 9. + p.z * .05)); float cone = p.z < 120. ? r - 14. : max(r - max(k, 0.), p.z - 1050.); return vec2(max(cone * .55, -1e3) * s, 2.); }
vec2 map(vec3 p) {
  vec2 d = vec2(p.z - 6. * n(vec3(p.xy / 170., 1.)) - smoothstep(230., 420., abs(p.y)) * (26. + 30. * n(vec3(p.xy / 210., 4.))), 1.);
  d = U(d, vec2(min(box(p - vec3(370., 0., 70.), vec3(245., 92., 42.), 14.), box(p - vec3(330., 0., 130.), vec3(150., 80., 40.), 20.)), 3.));
  d = U(d, vec2(box(p - vec3(3500., -200., 90.), vec3(190., 95., 75.), 14.), 3.));
  d = U(d, vec2(box(p - vec3(500., -640., 215.), vec3(6., 6., 220.), 2.), 3.));
  vec3 q = p - vec3(-120., -230., 0.); // somebody beside the car
  d = U(d, vec2(min(min(box(q - vec3(0., 0., 105.), vec3(14., 24., 38.), 12.), length(q - vec3(0., 0., 162.)) - 12.), box(q - vec3(0., 0., 35.), vec3(9., 15., 36.), 6.)), 4.));
  d = U(d, vec2(box(p - vec3(1100., 620., 170.), vec3(200., 260., 170.), 4.), 3.)); d = U(d, vec2(max(abs(p.y - 620.) - 290., dot(vec2(abs(p.x - 1100.), p.z - 500.), vec2(.56, .83))) * .9, 1.)); // a house
  for (int i = 0; i < 7; i++) { float x = float(i) * 620. - 100.; d = U(d, tree(p, vec3(x + 90. * h(vec3(float(i), 1., 2.)), 760. + 260. * h(vec3(float(i), 5., 2.)), 0.), .8 + .5 * h(vec3(float(i), 3., 3.)))); d = U(d, tree(p, vec3(x + 250., -980. - 260. * h(vec3(float(i), 5., 9.)), 0.), .8 + .5 * h(vec3(float(i), 7., 3.)))); }
  return d; }
void main() {
  vec2 s = uv * 2. - 1.; vec3 rd = normalize(Fwd + Right * s.x * Tan * Asp + UpV * s.y * Tan);
  float t = 20.; vec2 m; float hit = 0.;
  for (int i = 0; i < 150; i++) { m = map(Eye + rd * t); if (m.x < .0008 * t) { hit = m.y; break; } t += m.x * .85; if (t > 9000.) break; }
  t = min(t, 9000.); vec3 p = Eye + rd * t, c = Air;
  if (hit > 0.) {
    vec2 e = vec2(max(1., t * .001), 0.); vec3 N = normalize(vec3(map(p + e.xyy).x - map(p - e.xyy).x, map(p + e.yxy).x - map(p - e.yxy).x, map(p + e.yyx).x - map(p - e.yyx).x));
    vec3 al = hit < 1.5 ? vec3(.78, .82, .9) : hit < 2.5 ? mix(vec3(.02, .035, .025), vec3(.6, .66, .74), smoothstep(.3, .8, N.z)) : hit < 3.5 ? mix(vec3(.05, .055, .07), vec3(.7, .74, .82), smoothstep(.7, .95, N.z)) : vec3(.4, .13, .03);
    vec3 l = vec3(.55, .68, 1.) * Moon * max(0., dot(N, normalize(vec3(-.45, -.64, .62)))) + vec3(.4, .5, .8) * .02;
    for (int i = 0; i < 6; i++) { Light L = lamp(i); vec3 d = L.P - p; float r = length(d) + 1.; d /= r; l += L.C * Lamps * max(0., dot(N, d)) * smoothstep(L.cone, mix(L.cone, 1., .45), dot(-d, L.D)) / max(.02, r * r * 1e-4) / 3.14; }
    c = al * l;
  }
  // the air
  vec3 R3; float tr = 1.; vec3 sum = vec3(0.); float jit = h(vec3(gl_FragCoord.xy, 3.)), n0 = 0.;
  const int S = 56; float last = 0.;
  for (int i = 0; i < S; i++) {
    float f = (float(i) + jit) / float(S), q = t * f * f, dt = q - last; last = q;
    vec3 At = Eye + rd * q, R = At - Eye;
${gl(cut('fog'))}
    float ext = (Base + thick * 0.01), k = exp(-ext * dt);
    vec3 src = Air * (Base * Glow0 + thick * .01) / max(ext, 1e-9) + vec3(.84, .89, .98) * lit(At, rd, .4) / 12.566;
    sum += tr * (1. - k) * src; tr *= k;
  }
  col = vec4(c * tr + sum, tr); gl_FragDepth = t / 10000.;
}`;
const flakeV = head + `
layout(location=0) in vec2 UV; layout(location=1) in vec4 seed; uniform vec3 Box, Edge; uniform float Size, Sway, Much, Shutter; uniform vec3 CamPart; out vec2 c; out float kk; out vec3 li; out float far1;
void main() { vec3 World = Eye; vec2 UV1 = seed.xy, UV2 = seed.zw; float air = 1.;
${gl(cut('flake')).replace('- Eye)', '- CamPart)')}
${gl(cut('flakeb'))}
  c = UV * 2. - 1.; kk = UV2.y; vec3 P = to2; li = lit(World + R, vec3(0.), -1.) / 3.14; far1 = d;
  float z = dot(P, Fwd); gl_Position = vec4(dot(P, Right) / (Tan * Asp), dot(P, UpV) / Tan, (2. * length(P) / 10000. - 1.) * z, z); if (size <= 0.) gl_Position = vec4(2., 2., 2., 1.); }`;
const flakeF = head + `in vec2 c; in float kk; in vec3 li; in float far1; uniform float Opacity; out vec4 col; void main() { float a = saturate(1. - dot(c, c)); float f = exp(-Base * 2. * far1); col = vec4((vec3(.8, .86, .96) * li + Air * 3.6) * f + Air * (1. - f), a * a * (.55 + .45 * kk) * Opacity * mix(.4, 1., f)); }`;
const sheetV = head + `layout(location=0) in vec2 UV; uniform float UpK; out vec3 R; void main() { R = vec3((UV - .5) * 7000., -Eye.z + 3. + UpK * UpK * 44.); float z = dot(R, Fwd); gl_Position = vec4(dot(R, Right) / (Tan * Asp), dot(R, UpV) / Tan, 0., z); }`;
const sheetF = head + `in vec3 R; uniform float UpK; uniform sampler2D Dep; uniform vec2 Res; out vec4 col; const float Wide = 7000.;
void main() { vec2 UV1 = vec2(UpK, 0.);
${gl(cut('sheet'))}
  float z = texture(Dep, gl_FragCoord.xy / Res).r * 10000., me = length(R); float fade = saturate((z - me) * abs(dot(normalize(R), Fwd)) / 14.);
  float f = exp(-Base * 2. * me); vec3 c = vec3(.8, .86, .96) * lit(Eye + R, vec3(0.), -1.) / 3.14 + Air * 3.6; col = vec4(c * f + Air * (1. - f), min(dens * SheetMuch, .55) * fade); }`;
const plumeV = head + `layout(location=0) in vec2 UV; uniform vec3 CA, CU, CV; out vec3 At; out vec2 uv; void main() { uv = UV; At = CA + CU * (UV.x - .5) + CV * (UV.y - .5); vec3 R = At - Eye; float z = dot(R, Fwd); gl_Position = vec4(dot(R, Right) / (Tan * Asp), dot(R, UpV) / Tan, 0., z); }`;
const plumeF = head + `in vec3 At; in vec2 uv; uniform float UpK; uniform sampler2D Dep; uniform vec2 Res; out vec4 col;
void main() { vec2 UV = uv, UV1 = vec2(UpK, 0.);
${gl(cut('plume'))}
  float zz = texture(Dep, gl_FragCoord.xy / Res).r * 10000., me = length(At - Eye), fade = saturate((zz - me) / 20.), f = exp(-Base * 2. * me); vec3 c = vec3(.8, .86, .96) * lit(At, vec3(0.), -1.) / 3.14 + Air * 3.6; col = vec4(c * f + Air * (1. - f), saturate(dens * SheetMuch * 1.3) * fade); }`;
const quadV = `#version 300 es
layout(location=0) in vec2 UV; out vec2 uv; void main() { uv = UV; gl_Position = vec4(UV * 2. - 1., 0., 1.); }`;
const showF = `#version 300 es
precision highp float; in vec2 uv; uniform sampler2D Tex; uniform float Expo; out vec4 col;
void main() { vec3 x = texture(Tex, uv).rgb * Expo * .8; x = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); col = vec4(pow(clamp(x, 0., 1.), vec3(1. / 2.2)), 1.); }`;
async function draw(A) {
  const { V, S, layers } = A; const c = document.createElement('canvas'); c.width = V.w; c.height = V.h; const g = c.getContext('webgl2', { preserveDrawingBuffer: true });
  g.getExtension('EXT_color_buffer_float'); g.getExtension('EXT_float_blend');
  const prog = (v, f, n) => { const p = g.createProgram(); for (const [t, s] of [[g.VERTEX_SHADER, v], [g.FRAGMENT_SHADER, f]]) { const x = g.createShader(t); g.shaderSource(x, s); g.compileShader(x); if (!g.getShaderParameter(x, g.COMPILE_STATUS)) throw new Error(n + ': ' + g.getShaderInfoLog(x)); g.attachShader(p, x); } g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(n + ' link ' + g.getProgramInfoLog(p)); return p; };
  const pS = prog(S.quadV, S.sceneF, 'scene'), pF = prog(S.flakeV, S.flakeF, 'flake'), pG = prog(S.sheetV, S.sheetF, 'sheet'), pO = prog(S.quadV, S.showF, 'show'), pP = prog(S.plumeV, S.plumeF, 'plume');
  const tex = (i, f, t) => { const x = g.createTexture(); g.bindTexture(g.TEXTURE_2D, x); g.texImage2D(g.TEXTURE_2D, 0, i, V.w, V.h, 0, f, t, null); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.NEAREST); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, g.NEAREST); return x; };
  const cT = tex(g.RGBA16F, g.RGBA, g.HALF_FLOAT), dT = tex(g.DEPTH_COMPONENT32F, g.DEPTH_COMPONENT, g.FLOAT);
  const fb = g.createFramebuffer(), fb2 = g.createFramebuffer(); g.bindFramebuffer(g.FRAMEBUFFER, fb); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, cT, 0); g.framebufferTexture2D(g.FRAMEBUFFER, g.DEPTH_ATTACHMENT, g.TEXTURE_2D, dT, 0);
  g.bindFramebuffer(g.FRAMEBUFFER, fb2); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, cT, 0);
  const quad = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, quad); g.bufferData(g.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), g.STATIC_DRAW);
  const norm = a => { const l = Math.hypot(...a); return a.map(x => x / l); }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const eye = V.eye.split(',').map(Number), look = V.look.split(',').map(Number), fwd = norm(look.map((x, i) => x - eye[i])), right = norm(cross([0, 0, 1], fwd)).map(x => x), up = cross(fwd, right);
  const res = [];
  for (const t of String(V.t).split(',').map(Number)) {
    const dir = [-.88, .475, 0], sp = (110 + 330 * V.snow) * (1 + 1.5 * V.gust) * (1 - .94 * V.calm) * V.blow, go = [dir[0] * sp - V.ride, dir[1] * sp, 0], sink = (105 + 30 * V.snow) * (1 - .55 * V.calm);
    const air = [.018, .026, .05].map(x => x * (V.old ? 2.2 : .4 * (1 - .3 * V.calm)) * V.haze), base = V.fog * 4.8 * V.storm * (1 + .9 * V.calm) * .5 / 1000, power = V.snow * Math.min(1.6, Math.max(.2, V.fog / .055)), thick = V.old ? 0 : power * V.storm * V.banks, past = [go[0], go[1], -sink];
    const set = p => { g.useProgram(p); const f = (n, v) => { const l = g.getUniformLocation(p, n); if (l) Array.isArray(v) ? g.uniform3fv(l, v) : g.uniform1f(l, v); };
      f('Eye', eye); f('Front', eye.map((x, k) => x - go[k] * (t + 20))); f('Blow', go.map(x => x * (t + 20))); f('Dir', dir); f('Fwd', fwd); f('Right', right); f('UpV', up); f('Air', air); f('Go', past); f('Fall', sink * (t + 20)); f('T', t); f('Gust', V.gust); f('Tan', Math.tan(V.fov * Math.PI / 360) * V.h / V.w); f('Asp', V.w / V.h); f('Pixel', 1.1 * Math.tan(V.fov * Math.PI / 360) / V.w); f('Banks', .11 * thick * (1 + .4 * V.gust + .9 * V.calm)); f('Low', .05 * thick * (1 + .8 * V.gust)); f('Base', base); f('Glow0', V.old ? 0 : V.near); f('Lamps', V.lamps); f('Expo', V.expo); f('Moon', V.moon); return f; };
    g.viewport(0, 0, V.w, V.h); g.bindFramebuffer(g.FRAMEBUFFER, fb); g.disable(g.BLEND); g.enable(g.DEPTH_TEST); g.depthFunc(g.ALWAYS); g.depthMask(true);
    set(pS); g.bindBuffer(g.ARRAY_BUFFER, quad); g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0); g.disableVertexAttribArray(1); g.drawArrays(g.TRIANGLE_STRIP, 0, 4);
    g.enable(g.BLEND); g.blendFuncSeparate(g.SRC_ALPHA, g.ONE_MINUS_SRC_ALPHA, g.ZERO, g.ONE);
    if (!V.old) {
      g.bindFramebuffer(g.FRAMEBUFFER, fb2); g.disable(g.DEPTH_TEST); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, dT);
      for (let i = 0; i < 4; i++) { const f = set(pG); f('UpK', i / 3); f('SheetMuch', .42 * V.snow * (.35 + .65 * Math.min(1.5, V.gust)) * (1 - .95 * V.calm) * V.drift); g.uniform2f(g.getUniformLocation(pG, 'Res'), V.w, V.h); g.uniform1i(g.getUniformLocation(pG, 'Dep'), 0); g.drawArrays(g.TRIANGLE_STRIP, 0, 4); }
      for (let i = 0; i < 6; i++) { const f = set(pP), top = [1100, 620, 534], side = [-dir[1], dir[0], 0], wide = (Math.abs(dir[0]) * 520 + Math.abs(dir[1]) * 60) * .88, off = i < 3 ? 0 : (i - 4) * .34 * wide, up = i < 3 ? i * 14 - 38 : 4; f('UpK', i < 3 ? 0 : 1); f('SheetMuch', .42 * V.snow * (.35 + .65 * Math.min(1.5, V.gust)) * (1 - .95 * V.calm) * V.drift);
        f('CA', top.map((x, k) => x + dir[k] * 240 + side[k] * off + (k === 2 ? up : 0))); f('CU', [dir[0] * 480, dir[1] * 480, -90]); f('CV', i < 3 ? side.map(x => x * wide) : [0, 0, 130]); g.uniform2f(g.getUniformLocation(pP, 'Res'), V.w, V.h); g.uniform1i(g.getUniformLocation(pP, 'Dep'), 0); g.drawArrays(g.TRIANGLE_STRIP, 0, 4); }
      g.bindTexture(g.TEXTURE_2D, null); g.bindFramebuffer(g.FRAMEBUFFER, fb); g.enable(g.DEPTH_TEST); g.depthFunc(g.LESS); g.depthMask(false);
      let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
      layers.forEach((L, i) => { const s = new Float32Array(L[0] * 4).map(rnd); if (V.layer >= 0 && V.layer !== i) return; const b = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, b); g.bufferData(g.ARRAY_BUFFER, s, g.STATIC_DRAW); g.enableVertexAttribArray(1); g.vertexAttribPointer(1, 4, g.FLOAT, false, 0, 0); g.vertexAttribDivisor(1, 1);
        const f = set(pF), box = L.slice(1, 4), sz = L[4] * (i ? 1 + .35 * V.calm : V.flakes); f('Box', box); f('CamPart', eye.map((x, k) => { const q = x / box[k]; return q - Math.floor(q); })); f('Edge', [L[6], L[7], 0]); f('Size', sz); f('Sway', 5 + 9 * V.calm); f('Much', Math.min(1, V.snow * .5 * (.75 + 1.1 * V.gust) * (1 - .45 * V.calm))); f('Shutter', .017); f('Opacity', L[5] / Math.sqrt(1 + Math.min(Math.hypot(...past) * .017 / (L[4] * 2), 28) * .06)); g.drawArraysInstanced(g.TRIANGLE_STRIP, 0, 4, L[0]); g.vertexAttribDivisor(1, 0); });
    }
    g.bindFramebuffer(g.FRAMEBUFFER, null); g.disable(g.BLEND); g.disable(g.DEPTH_TEST); set(pO); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, cT); g.bindBuffer(g.ARRAY_BUFFER, quad); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0); g.disableVertexAttribArray(1); g.drawArrays(g.TRIANGLE_STRIP, 0, 4); g.bindTexture(g.TEXTURE_2D, null);
    res.push(c.toDataURL('image/jpeg', .9).split(',')[1]);
  }
  return { res, err: g.getError() };
}
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage(); const t0 = Date.now();
  const r = await p.evaluate(`(${draw})(${JSON.stringify({ V, layers, S: { sceneF, flakeV, flakeF, sheetV, sheetF, plumeV, plumeF, quadV, showF } })})`);
  r.res.forEach((d, i) => fs.writeFileSync(r.res.length > 1 ? `${out}_${i}.jpg` : `${out}.jpg`, Buffer.from(d, 'base64')));
  console.log(out, r.res.length, 'pictures', Date.now() - t0, 'ms', r.err ? 'GL error ' + r.err : ''); await b.close();
})().catch(e => { console.error(String(e).slice(0, 1500)); process.exit(1); });
