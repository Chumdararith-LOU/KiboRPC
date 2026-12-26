const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-3.4');
function load(name){
 const html=fs.readFileSync(path.join(dir,name+'.html'),'utf8'),map=new Map();
 for(const m of html.matchAll(/<(input|button|b|p|div|select)\b([^>]*)>/g)){
  const attrs={};for(const a of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g))attrs[a[1]]=a[2]??'';
  if(!attrs.id)continue;
  let opt=m[1]==='select'? html.slice(m.index+m[0].length).match(/<option value="([^"]*)">/)[1]:'';let v=attrs.value??opt;
  const el={value:v,textContent:'',innerHTML:'',listeners:{},addEventListener(type,fn){this.listeners[type]=fn},checkValidity(){if(attrs.type!=='number')return true;const n=Number(this.value);return this.value!==''&&Number.isFinite(n)&&n>=Number(attrs.min)&&n<=Number(attrs.max)}};
  map.set(attrs.id,el);
 }
 const get=id=>map.get(id)||null;
 const document={getElementById:get,body:{getBoundingClientRect:()=>({height:100})}},window={addEventListener(){}};
 const ctx=vm.createContext({document,window});
 vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
 return {ctx,get,set(id,v,type='input'){get(id).value=String(v);get(id).listeners[type]()},click(id){get(id).onclick()}};
}
function near(w,id,expected,tol=1e-5){const got=parseFloat(w.get(id).textContent);assert(Math.abs(got-expected)<=tol,id+': '+got+' != '+expected)}
let w=load('hold-calculator');near(w,'wallSim',10.8);near(w,'simWall',83.3333,.0001);assert.equal(w.get('inferred').textContent,'0.7333 – 0.9000');w.click('hypothesis');near(w,'wallSim',24);w.set('low',28);assert.equal(w.get('wallSim').textContent,'—');
w=load('force-calculator');assert.equal(w.get('force').textContent,'-6.75360, 127.02235, -6.75360');w.click('down');assert.equal(w.get('force').textContent,'0.00000, 0.00000, -131.21280');w.click('baseline');near(w,'norm',11.88616);w.set('m',0);assert.equal(w.get('norm').textContent,'—');
w=load('occupancy-calculator');near(w,'fraction',12);w.click('low');near(w,'fraction',8);w.click('high');near(w,'fraction',22);w.set('n',1.5);assert.equal(w.get('fraction').textContent,'—');
w=load('capacity-calculator');near(w,'net',45.38);near(w,'acc',.0141107);w.click('nose');near(w,'net',0);assert.equal(w.get('holding').textContent,'Enough ideal scalar authority');w.click('weak');near(w,'net',72.55);w.set('load',101);assert.equal(w.get('net').textContent,'—');
w=load('pulse-calculator');near(w,'d',1.806169);near(w,'cross',16.836653);w.click('old');near(w,'cross',11.905312);w.click('weak');near(w,'d',2.887562);w.click('nose');near(w,'d',0);assert.equal(w.get('cross').textContent,'No crossing from rest');w.set('m',0);assert.equal(w.get('d').textContent,'—');
w=load('braking-calculator');near(w,'total',2.672413);near(w,'dist',.866243);w.click('none');assert.equal(w.get('time').textContent,'No stop');w.set('m',0);assert.equal(w.get('d').textContent,'—');
w=load('kpr-calculator');near(w,'period',20);near(w,'fraction',40);near(w,'retrytime',.508);w.click('none');assert.equal(w.get('retrytime').textContent,'No retry');w.set('tries',1.1);assert.equal(w.get('total').textContent,'—');
w=load('drag-calculator');near(w,'drag',1.394628);near(w,'tau',.139463);w.click('reference');near(w,'drag',27);w.click('zero');near(w,'drag',0);w.set('speed',0);assert.equal(w.get('drag').textContent,'—');
w=load('watchdog-calculator');near(w,'slack',96);near(w,'total',10.4);w.click('default');near(w,'slack',-24);w.click('web');near(w,'total',14.44444);w.set('rtf',0);assert.equal(w.get('slack').textContent,'—');
w=load('clock-ratio');near(w,'rtf',.36);near(w,'ratio',2.77778);near(w,'wallhz',18);w.click('local');near(w,'wallhz',25);w.set('wall',0);assert.equal(w.get('rtf').textContent,'—');
w=load('trace-calculator');near(w,'force',127.02235);near(w,'un',.493713);near(w,'fight',.125942);w.click('peak');near(w,'force',-141.8256);w.set('m',0);assert.equal(w.get('force').textContent,'—');
w=load('clearance-calculator');near(w,'gap',4);near(w,'force',131.2128);assert.equal(w.get('result').textContent,'Deck reached in model');w.click('clear');assert.equal(w.get('result').textContent,'No deck contact within window');w.set('mass',0);assert.equal(w.get('t').textContent,'—');
w=load('phase-calculator');near(w,'idx',0);near(w,'wraps',1);near(w,'force',-131.2128);w.click('stress');near(w,'force',-787.2768);w.set('n',0);assert.equal(w.get('idx').textContent,'—');
for(const c of 'abcdef')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,10);
assert.equal((fs.readFileSync(path.join(dir,'fidelity-quiz.html'),'utf8').match(/<details>/g)||[]).length,5);
w=load('pulse-calculator');let seed=334;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
for(let i=0;i<1000;i++){
 let f=rng()*.2,c=rng()*.3,h=rng()*20,m=.1+rng()*10,cap=rng()*100;
 w.set('f',f);w.set('cap',c);w.set('h',h);w.set('m',m);w.set('load',cap);
 let a=Math.max(0,f-c*cap/100)/m;near(w,'d',.5*a*h*h,.000002);near(w,'v',a*h,.000002);
}
console.log('PASS: 13 calculators, nominal/alternate/invalid inputs, 6 labs, 5 fidelity questions, 10 quiz disclosures, 1,000 randomized excursion checks. Simulated DOM, not live browser.');
