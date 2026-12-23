const fs=require('fs'),[,,src,out,n]=process.argv;let k=0;const m=[],L=[];
for(const l of fs.readFileSync(src,'utf8').split(/\r?\n/)){const q=/^(\S+) shot (.+)$/.exec(l);if(q){k++;L.push(`${q[1]} shot ${n}_${k}`);m.push(`${n}:${k}:${q[2].trim()}`)}else if(l&&l[0]!=='#')L.push(l)}
fs.writeFileSync(`${out}/${n}.txt`,L.join('\n')+'\n');fs.writeFileSync(`${out}/${n}.map`,m.join('\n')+'\n');console.log(n,k,'pictures')
