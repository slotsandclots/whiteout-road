const {place}=require('/home/claude/whiteout-road/reference/talk.js');const R=require('/tmp/dump.json'),T=require('/tmp/table.json');let near=0,tail=0;const long=[];
for(const [k,,,,ps] of T){const d=R[k];if(k==='n_meeting')continue;const f=d.fades.filter(f=>f[3]>.9&&f[1]>d.len-.1).map(f=>f[0])[0];const r=place(k.replace(/\/\d+$/,''),{len:d.len,close:f,cuts:d.cuts},ps);const l=r.lines;
for(let i=1;i<l.length;i++)if(l[i][0]-l[i-1][1]<.39)near++;const end=r.len-(f===undefined?0:d.len-f);if(l.length&&end-l[l.length-1][1]<.79)tail++;const hold=end-d.cuts[d.cuts.length-1];if(hold>13)long.push(k+' '+hold.toFixed(0));
if(l.length&&end-l[l.length-1][1]>6)long.push('quiet '+k+' '+(end-l[l.length-1][1]).toFixed(1))}
console.log({near,tail});console.log(long.join('\n'))
