const fs=require('fs');const R='/home/claude/whiteout-road/';const {Game,loadData}=require(R+'reference/engine.js');const data=loadData(R+'data');
const LEN=JSON.parse(fs.readFileSync(R+'tools/check/scene_lengths.json'));
const w1=p=>p.startsWith('@')?p.replace(/^@\S+ /,'').split(/\s+/).length/2.6+0.35:1.6+p.replace(/^# /,'').length*0.062;
const words=ps=>ps.reduce((t,p)=>t+w1(p),0);
const outcomeOf=new Map();for(const e of data.events)for(const c of e.choices)c.outcomes.forEach((o,i)=>outcomeOf.set(o.text,`${e.id}/${c.id}/${i}`));
let last=null;const say=Game.prototype.say;Game.prototype.say=function(t,x){if(outcomeOf.has(t))last=outcomeOf.get(t);return say.call(this,t,x)};
const T={};const ops=Object.keys(data.openings);
for(let i=1;i<=4000;i++){const g=new Game(data,i*7919,ops[i%ops.length]);let guard=0,ev=0;
 while(g.screen.type!=='ending'&&guard++<500){const s=g.screen;const open=(s.choices||[]).filter(c=>!c.locked);let k=null;
  if(last){k=last;last=null}else if(g.S.seen.length>ev)k=g.S.seen[g.S.seen.length-1];ev=g.S.seen.length;
  if(k&&LEN[k]){const ps=(s.paras||[]).slice(s.lead||0).flatMap(p=>p.split('\n')).filter(x=>x);const x=T[k]=T[k]||{n:0,w:0,max:0,ps};x.n++;const w=words(ps);x.w+=w;if(w>x.max){x.max=w;x.ps=ps}}
  const any=a=>a[Math.floor(Math.random()*a.length)];
  if(s.type==='scene')g.act(any(open).id);else if(s.type==='pick')g.act(s.options.slice(0,2).map(o=>o.id));else if(s.type==='scavenge')g.act({picked:s.pickups.map((p,k)=>k).slice(0,s.carryLimit),late:false});
  else{const lv={};for(const l of['full','half','none']){s.people.forEach(p=>lv[p.id]=l);const c=g.rationCost(lv);if(c.food<=g.S.res.food&&c.water<=g.S.res.water)break}g.act(lv)}}last=null}
const rows=Object.entries(T).map(([k,x])=>[k,LEN[k][0],x.w/x.n,x.n,x.ps]).sort((a,b)=>b[1]+b[2]-a[1]-a[2]);
fs.writeFileSync('/tmp/table.json',JSON.stringify(rows));
let old=0,neu=0,n=0,o30=0,n30=0;for(const[k,L,W,c]of rows){n+=c;old+=c*(L+W);const e=Math.max(L,1.2+W);neu+=c*e;if(L+W>30)o30+=c;if(e>30)n30+=c}
console.log(rows.length,n,'avg before',(old/n).toFixed(1),'after',(neu/n).toFixed(1),'over30 scenes',(100*o30/n).toFixed(1),(100*n30/n).toFixed(1));
for(const[k,L,W,c,ps]of rows.slice(0,75))console.log(k,'L',L,'W',W.toFixed(1),'x',c,'\n    '+ps.join('\n    '));
