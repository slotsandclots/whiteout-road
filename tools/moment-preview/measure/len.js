const fs=require('fs');const R=require('/tmp/dump.json');const o=Object.keys(R).sort().map(k=>{const d=R[k];const f=d.fades.filter(f=>f[3]>.9&&f[1]>d.len-.1).map(f=>f[0])[0];return JSON.stringify(k)+': '+JSON.stringify([d.len,k==='n_meeting'?1:0,f===undefined?null:f,d.cuts])});
fs.writeFileSync('/home/claude/whiteout-road/tools/check/scene_lengths.json','{\n'+o.join(',\n')+'\n}\n');
