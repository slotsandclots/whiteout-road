const {place}=require('/home/claude/whiteout-road/reference/talk.js');const cp=require('child_process'),fs=require('fs');
const R=require('/tmp/dump.json'),T=require('/tmp/table.json');let n=0,bad=0;const lost={};
for(const [k,,,,ps] of T){const d=R[k];if(!d){console.log('no dump',k);continue}fs.writeFileSync('/tmp/say.txt',ps.join('\n'));const a=k.split('/');
 const env={...process.env,SAY:'/tmp/say.txt'};if(/^g_/.test(k)&&/take|squeeze|relieve|truth.[01]/.test(k))env.PARTY='walt,mara,dale,'+k.split('/')[0].slice(2);if(['n_above','n_chair','n_chimney'].includes(a[0]))env.CAMP='back_room';if(['n_buried','n_keys','n_exhaust'].includes(a[0]))env.CAMP='night_car';
 const r=cp.spawnSync('./moprev',[a[0],a[1]||'-',a[2]||'0','0','real'],{cwd:'/tmp/mp',env,encoding:'utf8'});const m=(r.stderr.match(/SAY (.*)/)||[])[1];if(!m){console.log('no say',k);continue}
 const v=m.split(' ').map(Number);const f=d.fades.filter(f=>f[3]>.9&&f[1]>d.len-.1).map(f=>f[0])[0];const j=place(k.replace(/\/\d+$/,''),{len:d.len,close:f,cuts:d.cuts},ps);n++;
 const t=[j.len,...j.lines.map(l=>l[0])],c=[v[1],...v.slice(3)];if(k==='n_meeting')continue;if(t.length!==c.length||t.some((x,i)=>Math.abs(x-c[i])>.06)){bad++;if(bad<8)console.log(k,t.map(x=>x.toFixed(2)).join(' '),'|',c.join(' '))}}
console.log(n,'compared',bad,'differ')
