// Draws the surfaces of WRRender.cpp on a box and a ball each, without Unreal: to judge how coarse and how rough they are, and to
// notice mistakes in the shader text. One lamp and an even sky, so the light is only roughly that of the game.
//   NODE_PATH=$(npm root -g) node tools/render/preview.js <out.png> [cm of the box, 60]      upper half: as it was, lower half: new
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const src = fs.readFileSync(path.join(__dirname, '../../WhiteoutRoad/Source/WhiteoutRoad/WRRender.cpp'), 'utf8');
const m = src.match(/\/\/<shared>([\s\S]*?)\/\/<\/shared>/); if (!m) throw new Error('no shared part');
const gl = m[1].replace(/float([234])/g, 'vec$1').replace(/\blerp\b/g, 'mix').replace(/\bfrac\b/g, 'fract').replace(/\bis\(/g, 'is_(');
const [, , out, cm] = process.argv;
const colors = [[.35, .08, .06], [.2, .2, .21], [.16, .09, .05], [.8, .84, .92], [.3, .31, .29], [.1, .13, .2], [.02, .02, .025], [.55, .35, .27], [.4, .43, .42], [.38, .3, .2]];
const frag = `#version 300 es
precision highp float;
#define saturate(x) clamp(x, 0.0, 1.0)
in vec2 uv; out vec4 col; uniform vec3 Tint[10]; const float Big = ${(+(cm || 60)).toFixed(1)};
${gl}
void main() {
  vec2 g = vec2(uv.x * 10.0, uv.y * 4.0); float kind = floor(g.x), row = floor(g.y); vec2 q = fract(g) * 2.0 - 1.0; q.y *= 540.0 / 384.0 * .5 * 1.42;
  bool isNew = row < 2.0, ball = mod(row, 2.0) < .5;
  vec3 ro = vec3(-Big * 2.6, 0., Big * .9), f = normalize(-ro), r = normalize(cross(f, vec3(0., 0., 1.))), u = cross(r, f), rd = normalize(f + (r * q.x + u * q.y) * .24);
  float a = .6; mat3 M = mat3(cos(a), sin(a), 0., -sin(a), cos(a), 0., 0., 0., 1.); vec3 o = M * ro, d = M * rd, size = vec3(Big, Big * .6, Big * .8), n = vec3(0.); float t = -1.;
  if (ball) { float R = Big * .45, b = dot(o, d), c = dot(o, o) - R * R, h2 = b * b - c; if (h2 > 0.) { t = -b - sqrt(h2); n = normalize(o + d * t); } size = vec3(R * 2.); }
  else { vec3 i = 1. / d, k = abs(i) * size * .5, a1 = -i * o - k, a2 = -i * o + k; float tn = max(a1.x, max(a1.y, a1.z)), tf = min(a2.x, min(a2.y, a2.z)); if (tn < tf) { t = tn; n = -sign(d) * step(a1.yzx, a1.xyz) * step(a1.zxy, a1.xyz); } }
  vec3 c = vec3(.012, .016, .026);
  if (t > 0.) {
    vec3 p = o + d * t; float px = t * .24 * 2.0 / 192.0; vec3 base = Tint[int(kind)]; float rough = .5;
    if (isNew) { vec4 D = detail(p, size, kind, px); rough = D.x; base *= tone(p, size, kind, px); n = normalize(n - (D.yzw - n * dot(D.yzw, n))); }
    vec3 L = normalize(M * vec3(-.55, -.8, .75)), V = -d, H = normalize(L + V); float nl = max(dot(n, L), 0.), nv = max(dot(n, V), .02), nh = max(dot(n, H), 0.), A = rough * rough, A2 = A * A, dd = nh * nh * (A2 - 1.) + 1.;
    float D1 = A2 / (3.14 * dd * dd), G = 1. / mix(2. * nl * nv, nl + nv, A) * .5, F = .04 + .96 * pow(1. - max(dot(V, H), 0.), 5.);
    c = (base / 3.14 + D1 * G * F) * nl * vec3(1., .74, .46) * 5. + base * vec3(.10, .13, .19) * (.6 + .4 * n.z);
    c += mix(vec3(.05, .065, .09), vec3(.012), rough) * (.04 + .5 * pow(1. - nv, 5.) * (1. - rough));
  }
  c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); col = vec4(pow(saturate(c), vec3(1. / 2.2)), 1.); }`;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 1920, height: 768 } });
  await p.setContent('<body style="margin:0"><canvas width=1920 height=768></canvas>');
  const bad = await p.evaluate(({ frag, colors }) => {
    const g = document.querySelector('canvas').getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }), P = g.createProgram(), bad = [];
    for (const [t, s] of [[g.VERTEX_SHADER, '#version 300 es\nin vec2 a; out vec2 uv; void main(){uv=a*.5+.5;gl_Position=vec4(a,0.,1.);}'], [g.FRAGMENT_SHADER, frag]]) { const S = g.createShader(t); g.shaderSource(S, s); g.compileShader(S); if (!g.getShaderParameter(S, g.COMPILE_STATUS)) bad.push(g.getShaderInfoLog(S)); g.attachShader(P, S); }
    g.linkProgram(P); g.useProgram(P); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW);
    g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0); g.uniform3fv(g.getUniformLocation(P, 'Tint'), colors.flat()); g.drawArrays(g.TRIANGLES, 0, 3); return bad;
  }, { frag, colors });
  if (bad.length) { console.error(bad.join('\n')); process.exitCode = 1; } else { await p.screenshot({ path: out }); console.log('paint, metal, wood, snow, plaster, cloth, rubber, skin, tile, card'); }
  await b.close();
})();
