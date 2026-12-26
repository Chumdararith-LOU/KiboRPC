const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-4.3');
function load(name){
 const html=fs.readFileSync(path.join(dir,name+'.html'),'utf8'),map=new Map();
 for(const m of html.matchAll(/<(input|button|b|p|div|select|textarea)\b([^>]*)>/g)){
  const attrs={};for(const a of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g))attrs[a[1]]=a[2]??'';
  if(!attrs.id)continue;
  let opt=m[1]==='select'? html.slice(m.index+m[0].length).match(/<option value="([^"]*)">/)[1]:'';let v=attrs.value??(m[1]==='textarea'?html.slice(m.index+m[0].length).split('</textarea>')[0]:opt);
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
const eq=(w,id,v)=>assert.equal(w.get(id).textContent,v,id);
let w=load('timeline-calculator');near(w,'span',4.2);near(w,'cspan',2.9);near(w,'gspan',1.3);eq(w,'prior','No');w.click('w2');eq(w,'prior','Yes');near(w,'span',10);w.set('g',-9);eq(w,'span','—');
w=load('timestamp-calculator');near(w,'delta',3.660);w.click('e7');near(w,'delta',5.339);w.set('a',50);eq(w,'order','Second event earlier');
w=load('bus-calculator');eq(w,'strict','Ready');w.click('dis');eq(w,'source','Ready');eq(w,'strict','Unconfirmed');w.click('incoming');eq(w,'source','Ready');eq(w,'strict','Unconfirmed');w.click('missing');eq(w,'source','Unconfirmed');w.click('failed');eq(w,'strict','Unconfirmed');w.set('dir',.5);eq(w,'strict','—');
w=load('adaptive-calculator');near(w,'time',20);near(w,'count',101);near(w,'seen',4);w.click('throws');near(w,'time',10);near(w,'limit',5);w.click('badcode');near(w,'time',20);near(w,'limit',45);w.click('late');near(w,'time',5);w.click('lateconn');near(w,'time',45);w.set('conn',1);eq(w,'time','—');
w=load('decision-calculator');near(w,'ev',78);w.click('costly');near(w,'ev',-60);w.set('p',1.1);eq(w,'ev','—');
w=load('clock-calculator');near(w,'wallneed',125);near(w,'simspan',64.8);near(w,'ratio',1/.36);w.click('five');near(w,'wallneed',5/.36);w.set('rtf',0);eq(w,'wallneed','—');
w=load('poll-calculator');near(w,'next',.4);near(w,'lag',.1125);w.click('late');near(w,'next',1.8);near(w,'lag',1.5125);w.set('hz',0);eq(w,'lag','—');
w=load('budget-calculator');near(w,'fraction',4);near(w,'old',288);near(w,'new',300);w.click('gatecase');near(w,'fraction',15);near(w,'old',255);w.set('budget',0);eq(w,'old','—');
w=load('hardstop-calculator');near(w,'lead',3.1);near(w,'hj',281.9);near(w,'gj',290.9);near(w,'hm',18.1);near(w,'gm',9.1);w.click('zero');near(w,'hj',285);w.click('behind');near(w,'hj',293);near(w,'gj',302);near(w,'gm',-2);w.set('goal',-1);eq(w,'gj','—');
w=load('startup-calculator');near(w,'entry',10);near(w,'wait',.8);near(w,'send',14);near(w,'margin',3.2);eq(w,'result','Toy event delivered');w.click('pre');near(w,'wait',0);w.click('late');eq(w,'evidence','Unconfirmed');eq(w,'result','Toy event lost');w.set('conn',-5);eq(w,'send','—');
w=load('race-calculator');near(w,'gret',3.8);eq(w,'regdel','Lost');eq(w,'gdel','Delivered');w.click('late60');near(w,'gret',45);eq(w,'gdel','Lost');w.click('lateReg');near(w,'gret',5);eq(w,'gdel','Lost');w.click('pre');near(w,'gret',4);eq(w,'gdel','Delivered');w.set('conn',-1);eq(w,'gret','—');
w=load('latch-calculator');eq(w,'unlatched','None');eq(w,'latched','A (replay)');w.click('overwrite');eq(w,'latched','B (replay)');w.click('live');eq(w,'latched','A, B');eq(w,'unlatched','A, B');w.set('second',0);eq(w,'latched','—');
w=load('score-calculator');near(w,'a',221.23);near(w,'b',226.2);near(w,'diff',4.97);near(w,'time',9.94);near(w,'frac',1000/28.5,.0001);w.click('e6');near(w,'a',103.11);w.set('ta',301);eq(w,'a','—');
for(const c of 'abcdef')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,14);
w=load('race-calculator');let seed=42;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
for(let i=0;i<1000;i++){
 let ri=Math.floor(rng()*80),ci=ri+Math.floor(rng()*400),ei=Math.floor(rng()*40),d=Math.floor(rng()*40)/5;
 // Each discrete index is exactly one fifth of a second.
 let expected=ri>ei+25?ei+25:Math.min(Math.max(ei,ci),ei+225);
 let ready=expected>=ci;
 for(const [id,x] of Object.entries({reg:ri/5,conn:ci/5,entry:ei/5,step:.2,relay:d}))w.set(id,x);
 near(w,'gret',expected/5);
 eq(w,'proof',ready?'Ready':'Unconfirmed');
 eq(w,'gdel',expected/5+d>=ci/5-1e-9?'Delivered':'Lost');
}
console.log('PASS: 13 calculators, nominal/preset/invalid inputs, six lab disclosures, 14 quiz disclosures, 1,000 seeded race cases (simulated DOM).');
