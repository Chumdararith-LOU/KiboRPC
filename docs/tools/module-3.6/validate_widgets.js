const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-3.6');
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
let w=load('clearance-calculator');near(w,'gap',4);w.click('report3');near(w,'gap',110);w.click('penetrate');near(w,'depth',5);w.set('d',-1);assert.equal(w.get('gap').textContent,'—');
w=load('transform-calculator');assert.equal(w.get('original').textContent,'-3.3116902, 1.0858002, 1.3359338');assert.equal(w.get('original').textContent,w.get('composite').textContent);w.click('origin');assert.equal(w.get('composite').textContent,'-1.1400902, 0.0000002, 0.7930338');w.click('axis');near(w,'diff',0);w.set('scale',0);assert.equal(w.get('composite').textContent,'—');
w=load('grid-budget');assert.equal(w.get('nodes').textContent,'206, 66, 71');assert.equal(w.get('n').textContent,'965,316');assert.equal(w.get('raw').textContent,'3,861,264');near(w,'mib',3.682388);near(w,'batches',49);near(w,'last',5316);w.click('fine');assert.equal(w.get('nodes').textContent,'411, 131, 141');w.set('step',3);assert.equal(w.get('n').textContent,'—');
w=load('gate-calculator');near(w,'gap',80-20*Math.sqrt(3));w.click('clearance');near(w,'gap',120-20*Math.sqrt(3));w.click('short');assert.equal(w.get('result').textContent,'Insufficient bound');w.set('step',0);assert.equal(w.get('gap').textContent,'—');
w=load('plane-calculator');near(w,'gap',1);near(w,'sag',100-Math.sqrt(10000-16));w.click('along');near(w,'gap',4);w.click('tight');near(w,'sag',10-Math.sqrt(100-16));w.set('lateral',11);assert.equal(w.get('gap').textContent,'—');
w=load('cache-calculator');near(w,'per',2.5);near(w,'first',2);assert.equal(w.get('result').textContent,'Yes');w.click('one');assert.equal(w.get('result').textContent,'No, if cache valid');w.click('stationary');assert.equal(w.get('first').textContent,'Never if stationary');w.set('n',1.5);assert.equal(w.get('per').textContent,'—');
w=load('impact-calculator');near(w,'dw',.7034223);near(w,'remain',0);w.click('light');near(w,'J',.03216);near(w,'dw',.2371798);near(w,'remain',.066282);w.click('frictionless');near(w,'dw',0);w.set('m',0);assert.equal(w.get('J').textContent,'—');
w=load('friction-calculator');near(w,'aSpin',.7034223);near(w,'bSpin',.2371798);w.click('low');near(w,'aSpin',.5929495);assert.equal(w.get('aRegime').textContent,'Friction-limited');w.click('high');near(w,'bSpin',.3557697);w.set('mu',-1);assert.equal(w.get('aSpin').textContent,'—');
w=load('spin-target');assert.equal(w.get('result').textContent,'No');near(w,'actual',.7034223);w.click('enough');assert.equal(w.get('result').textContent,'Yes');w.set('mu',0);assert.equal(w.get('vnMin').textContent,'Impossible at μ = 0');w.set('slip',-1);assert.equal(w.get('actual').textContent,'—');
w=load('brake-calculator');near(w,'reqx',20.43675);near(w,'bx',.0136245*.75/.00303);near(w,'bz',.0130568*.75/.00819);w.click('none');assert.equal(w.get('bx').textContent,'No stop');w.set('ix',0);assert.equal(w.get('reqx').textContent,'—');
w=load('pulse-calculator');near(w,'sink',21.128731);near(w,'hit',1.305313);near(w,'speed',.0061288);near(w,'unopposed',183.302239);w.click('large');assert.equal(w.get('speed').textContent,'Not reached during pulse');near(w,'unhit',2.323987);w.click('un');near(w,'sink',183.302239);w.set('mass',0);assert.equal(w.get('sink').textContent,'—');
w=load('index-calculator');near(w,'index',11);near(w,'node',.04);near(w,'error',13);w.click('edge');near(w,'index',205);w.click('outside');assert.equal(w.get('status').textContent,'Out of bounds');assert.equal(w.get('index').textContent,'—');
for(const c of 'abcdef')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,12);
w=load('impact-calculator');let seed=36;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
for(let i=0;i<1000;i++){
 let m=.5+rng()*9.5,r=.05+.15*rng(),I=.005+.045*rng(),mu=rng(),vn=rng(),slip=rng();
 for(let [id,val] of Object.entries({m,r,I,mu,vn,slip}))w.set(id,val);
 let me=1/(1/m+r*r/I),j=Math.min(mu*m*vn,me*slip);near(w,'J',j,.000001);near(w,'dw',r*j/I,.000001);near(w,'remain',Math.max(0,slip-j/me),.000001);
}
console.log('PASS: 12 calculators, nominal/preset/invalid inputs, 6 labs, 12 quiz disclosures, 1,000 seeded contact checks (simulated DOM).');
