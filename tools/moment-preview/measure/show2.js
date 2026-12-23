const {place}=require('/home/claude/whiteout-road/reference/talk.js');
const R=require('/tmp/dump.json'),T=require('/tmp/table.json');const pat=new RegExp(process.argv[2]);const brief=process.argv[3];
for(const [k,L,W,c,ps] of T){if(!pat.test(k))continue;const d=R[k];if(!d){console.log('?? '+k);continue}const f=d.fades.filter(f=>f[3]>.9&&f[1]>d.len-.1).map(f=>f[0])[0];
 const r=place(k.replace(/\/\d+$/,''),{len:d.len,close:f,cuts:d.cuts},ps);const ev=[];
 d.cuts.forEach((t,i)=>{const s=d.see.filter(x=>x[1]===i);const m=s[1]||s[0];ev.push([t-.001,`  -- c${i} ${t}: `+(m?m[2].slice(0,8).map(y=>y[0]+'@'+y[1]).join(' '):'')])});
 r.lines.forEach(l=>ev.push([l[0],`     ${l[0].toFixed(1)}-${l[1].toFixed(1)} ${l[2].slice(0,95)}`]));ev.sort((a,b)=>a[0]-b[0]);
 console.log(`== ${k} L${d.len} ${f?'fade '+f:''} -> ${r.len.toFixed(1)} ${r.lost.length?'LOST '+r.lost:''}`);if(!brief)console.log(ev.map(e=>e[1]).join('\n'))}
