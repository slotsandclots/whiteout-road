const T=require('/home/claude/whiteout-road/reference/talk.js'),fs=require('fs');const R='/home/claude/whiteout-road/';
const L=JSON.parse(fs.readFileSync(R+'tools/check/scene_lengths.json')),E=JSON.parse(fs.readFileSync(R+'data/events.json'));
for(const id of process.argv.slice(2)){const e=E.find(x=>x.id===id);
 for(const c of e.choices)c.outcomes.forEach((o,i)=>{const s=L[`${id}/${c.id}/${i}`];if(!s)return;const r=T.place(id+'/'+c.id,{len:s[0],close:s[2],cuts:s[3]},[].concat(o.text).flatMap(t=>typeof t==="string"?[t]:[].concat(t.text)));
  console.log(`## ${c.id}/${i} len ${s[0]} -> ${r.len.toFixed(1)} cuts ${s[3].map((t,k)=>k+':'+t).join(' ')} ${r.lost&&r.lost.length?'LOST '+r.lost:''}`);
  for(const l of r.lines){let k=0;s[3].forEach((t,q)=>{if(l[0]>=t)k=q});console.log(`   ${l[0].toFixed(1)}-${l[1].toFixed(1)} c${k} ${l[2]}`)}})}
