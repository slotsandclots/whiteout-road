// mk3.js dir : more picture runs. Lines 'x cmd'; 'shot name' becomes a numbered file with a map to its plain name
const fs=require('fs'),dir=process.argv[2];const out=(n,lines)=>{let k=0;const m=[],L=[];for(const l of lines){const q=/^(\S+) shot (.+)$/.exec(l);if(q){k++;L.push(`${q[1]} shot ${n}_${k}`);m.push(`${n}:${k}:${q[2]}`)}else L.push(l)}fs.writeFileSync(`${dir}/${n}.txt`,L.join('\n'));fs.writeFileSync(`${dir}/${n}.map`,m.join('\n'));console.log(n,k)};
const old={old_end:'tend',ta:'tka',tb:'tkb',tc:'tkc',td:'tkd',te:'tke',tf:'tkf'};
for(const o in old)out(old[o],fs.readFileSync(`${dir}/${o}.txt`,'utf8').split('\n').filter(Boolean));
let t=5;const L=[];const at=(d,c)=>L.push(`${(t+d).toFixed(1)} ${c}`);
const ev=(id,tag,times,then)=>{at(0,'event '+id);for(const x of times)at(x,`shot ${tag}_${String(x).padStart(2,'0')}s`);t+=Math.max(...times)+2;at(0,'skip');t+=4;at(0,`shot ${tag}_choices`);at(.3,'state');t+=1;
 if(then){at(0,'choose '+then[0]);for(const x of then[1])at(x,`shot ${tag}_${then[0]}_${String(x).padStart(2,'0')}s`);t+=Math.max(...then[1])+2;at(0,'skip');at(3,'state');t+=4}};
ev('n_meeting','meeting',[7,11,15,20,24,30],['answer',[3,7,12]]);
ev('n_boxes','boxes',[5,9,14]);
ev('r_diner','diner',[3,8,14],['coat',[3,6,10]]);
ev('r_kid','kid',[3,7,11],['stop',[5,6.5,8,12]]);
at(0,'go morning');t+=6;
ev('r_kid','kid_again',[4],['pass',[3,6]]);
ev('r_diner','diner_after_leaving_kid',[4,8,12]);
at(0,'quit');out('tev',L.slice());
L.length=0;t=5;
for(const c of ['snowplow','hearse','ambulance','snowcat']){at(0,'car '+c);at(1,'go road');at(9,`shot ${c}_road_1`);at(16,`shot ${c}_road_2`);at(17,'go night');at(26,`shot ${c}_camp`);at(26.5,'state');at(27,'go morning');at(35,`shot ${c}_morning`);t+=37}
at(0,'opening funeral x');at(8,'shot church_steps_1');at(9,'choose continue');at(18,'shot church_steps_2');at(18.5,'state');t+=20;
at(0,'opening hospital x');at(8,'shot ambulance_bay');t+=10;at(0,'go stop:farm');at(9,'shot farm_1');at(9.5,'state');t+=11;at(0,'quit');out('tve',L);
