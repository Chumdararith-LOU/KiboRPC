const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-3.5');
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
let w=load('nav-calculator');near(w,'motion',25);near(w,'offset',-27.1);w.click('ideal');near(w,'offset',-25);w.set('delay',-1);assert.equal(w.get('offset').textContent,'—');
w=load('budget-calculator');near(w,'steps',110000);near(w,'control',11000);near(w,'checks',22000);near(w,'hist',75);near(w,'ratio',10);w.click('slow');near(w,'steps',2200);w.set('n',2.5);assert.equal(w.get('steps').textContent,'—');
w=load('fan-calculator');near(w,'k',.18126925);near(w,'state',43.23324);w.click('one');near(w,'state',9.06346);w.click('five');near(w,'state',31.60603);w.click('noise');near(w,'realized',56.20321);w.set('tau',0);assert.equal(w.get('state').textContent,'—');
w=load('saturation-calculator');near(w,'count',4);assert.equal(w.get('cliff').textContent,'Triggered');near(w,'events',28);w.click('three');near(w,'count',3);assert.equal(w.get('cliff').textContent,'Not triggered');w.click('safe');near(w,'count',0);w.set('cap',0);assert.equal(w.get('count').textContent,'—');
w=load('mass-calculator');near(w,'total',.04);w.click('nominal');near(w,'total',.05);w.click('heavy');near(w,'thrust',.01);w.set('mk',0);assert.equal(w.get('total').textContent,'—');
w=load('euler-calculator');near(w,'lead',1.12);near(w,'percent',1.12);w.click('coarse');near(w,'lead',56);w.click('negative');near(w,'lead',-56);w.set('h',0);assert.equal(w.get('lead').textContent,'—');
w=load('contact-calculator');near(w,'Jt',.03216);near(w,'dv',.01);near(w,'dw',.1*.03216/.013559333333);w.click('hard');near(w,'Jt',.1/(1/3.216+.01/.013559333333));w.click('zero');near(w,'Jt',0);w.set('m',0);assert.equal(w.get('Jt').textContent,'—');
w=load('spin-calculator');near(w,'J',.013559333333*.75/.1);assert.equal(w.get('result').textContent,'No');w.click('enough');assert.equal(w.get('result').textContent,'Yes in scalar model');w.click('no');assert.equal(w.get('vmin').textContent,'Impossible at μ = 0');w.set('I',0);assert.equal(w.get('J').textContent,'—');
w=load('grid-calculator');near(w,'margin',80-20*Math.sqrt(3));w.click('bad');assert.equal(w.get('result').textContent,'Insufficient bound');w.set('side',0);assert.equal(w.get('margin').textContent,'—');
w=load('cache-calculator');near(w,'per',2.5);near(w,'first',2);assert.equal(w.get('result').textContent,'Yes');w.click('first');assert.equal(w.get('result').textContent,'No (if valid cache)');w.click('stationary');assert.equal(w.get('first').textContent,'Never at zero speed');w.set('n',1.5);assert.equal(w.get('per').textContent,'—');
w=load('gravity-calculator');near(w,'idx',100);near(w,'norm',11.886155);w.click('stress');near(w,'norm',6*11.886155,.00001);w.set('n',0);assert.equal(w.get('idx').textContent,'—');
w=load('junction-calculator');near(w,'any',99.545455);near(w,'one',6.636364);w.click('long');near(w,'any',100);w.set('runs',1.2);assert.equal(w.get('any').textContent,'—');
w=load('pd-calculator');near(w,'abs',10.59675);w.click('corrected');near(w,'abs',0);w.click('position');near(w,'e',2.1);w.set('kp',0);assert.equal(w.get('e').textContent,'—');
for(const c of 'abcdef')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,12);
w=load('contact-calculator');let seed=35;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
for(let i=0;i<1000;i++){
 let m=.5+rng()*9.5,r=.05+.15*rng(),I=.005+.045*rng(),mu=rng(),vn=rng(),slip=rng();
 for(let [id,val] of Object.entries({m,r,I,mu,vn,slip}))w.set(id,val);
 let me=1/(1/m+r*r/I),j=Math.min(mu*m*vn,me*slip);near(w,'Jt',j,.000001);near(w,'dw',r*j/I,.000001);
}
console.log('PASS: 13 calculators, nominal/preset/invalid inputs, 6 labs, 12 quiz disclosures, 1,000 seeded contact checks (simulated DOM).');
