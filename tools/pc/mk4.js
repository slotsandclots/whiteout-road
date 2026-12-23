// people and the last bridge
const fs=require('fs'),dir=process.argv[2];
const out=(n,L)=>{let k=0;const m=[],o=[];for(const l of L){const q=/^(\S+) shot (.+)$/.exec(l);if(q){k++;o.push(`${q[1]} shot ${n}_${k}`);m.push(`${n}:${k}:${q[2]}`)}else o.push(l)}fs.writeFileSync(`${dir}/${n}.txt`,o.join('\n')+'\n');fs.writeFileSync(`${dir}/${n}.map`,m.join('\n')+'\n');console.log(n,k,L[L.length-1])};
const len=JSON.parse(fs.readFileSync('tools/check/scene_lengths.json','utf8'));
let t,L;const at=(d,c)=>L.push(`${(t+d).toFixed(1)} ${c}`);
t=3;L=[];at(0,'opening wreck now');at(2,'join walt');at(2.2,'join mara');at(2.4,'join toby');at(2.6,'join irene');at(3,'go night');t=14;
for(let i=0;i<8;i++)at(i*3,`shot night_${i+1}`);at(24,'state');at(25,'go road');t=48;for(let i=0;i<6;i++)at(i*3,`shot car_${i+1}`);at(18,'state');
at(19,'leave walt');at(19.2,'leave mara');at(19.4,'join dale');at(19.6,'join vivian');at(20,'go night');t=76;for(let i=0;i<6;i++)at(i*3,`shot night_b_${i+1}`);at(18,'state');at(19,'quit');out('ppl',L);
t=3;L=[];at(0,'opening wreck now');at(2,'car minivan');at(2.2,'join mara');at(2.4,'join dale');t=8;
const show=(ev,ch,tag,intro)=>{at(0,'event '+ev);const D=32;if(intro){for(let x=2;x<D;x+=2.5)at(x,`shot ${tag}_${x.toFixed(1)}s`);t+=D+1}else t+=3;at(0,'skip');t+=3;at(0,'state');at(.2,`shot ${tag}_choices`);at(.5,'choose '+ch);
 const K=Object.keys(len).filter(k=>k.startsWith(`${ev}/${ch}/`)),E=30;for(let x=2;x<E;x+=2)at(x+.5,`shot ${tag}_${ch}_${x}s`);t+=E+2;at(0,'skip');at(1,'state');t+=3};
show('x_narrows','jump','van',true);at(0,'go night');t+=6;at(0,'join mara');at(.2,'join dale');at(.4,'car snowplow');t+=1;show('x_narrows','stay','plow',false);at(0,'quit');out('brg',L);
