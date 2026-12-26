const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-3.1');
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
let w=load('primitive-picker');w.click('check');assert.equal(w.get('answer').textContent,'Topic');assert.equal(w.get('status').textContent,'Correct');w.set('job','grade');w.set('guess','Action');w.click('check');assert.equal(w.get('status').textContent,'Correct');
w=load('loop-budget');near(w,'period',20);near(w,'cycles',50);near(w,'share',5);near(w,'left',19);w.click('first');near(w,'cycles',185);w.set('rate',0);assert.equal(w.get('period').textContent,'—');
w=load('gate-simulator');near(w,'budget',45);near(w,'send',3.66);assert.equal(w.get('early').textContent,'Lost');assert.equal(w.get('delivery').textContent,'Delivered in model');w.click('late');near(w,'send',45);assert.equal(w.get('delivery').textContent,'Lost at fallback');w.click('none');near(w,'send',5);w.set('connect',0);assert.equal(w.get('early').textContent,'Delivered');w.set('connect',-1);assert.equal(w.get('send').textContent,'—');
const gateProps=vm.runInContext("let seed=31;const rand=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);let n=0;for(let i=0;i<1000;i++){let reg=rand()<.5,d=rand()*180,a=rand()*180,b=rand()*180,g=gate(reg,d,a,b),cap=reg?a:b;if(g.cap!==cap||g.send!==Math.min(d,cap)||g.delivered!==(d<=cap))throw Error('gate');n++}n",w.ctx);
w=load('publisher-simulator');assert.equal(w.get('counts').textContent,'50 / 200');assert.equal(w.get('reads').textContent,'50 / 0 / 0');near(w,'ideal',20);near(w,'actual',100);w.click('other');assert.equal(w.get('reads').textContent,'0 / 50 / 0');near(w,'actual',0);w.click('equal');near(w,'ideal',50);w.set('a',0);assert.equal(w.get('counts').textContent,'—');
w=load('queue-simulator');assert.equal(w.get('kept').textContent,'5');near(w,'discard',4);w.click('three');assert.equal(w.get('kept').textContent,'3, 4, 5');near(w,'discard',2);w.set('capacity',2.5);assert.equal(w.get('next').textContent,'—');
const queueProps=vm.runInContext("let nchecks=0;for(let n=1;n<=100;n++)for(let c=1;c<=20;c++){let q=queue(n,c);if(q.length!==Math.min(n,c)||q[0]!==Math.max(1,n-c+1)||q[q.length-1]!==n)throw Error('queue');nchecks++}nchecks",w.ctx);
w=load('bag-counter');near(w,'total',250);near(w,'keys',2);w.set('filter','all');near(w,'total',270);w.click('fan');near(w,'total',50);near(w,'keys',1);w.set('unknown',3);near(w,'total',53);near(w,'keys',2);w.set('user',-1);assert.equal(w.get('total').textContent,'—');
w=load('clock-calculator');near(w,'wall',277.78);near(w,'ratio',2.778);near(w,'wallhz',10.8);near(w,'samples',10.8);w.click('local');near(w,'wall',200);near(w,'samples',15);w.set('rtf',0);assert.equal(w.get('wall').textContent,'—');
w=load('fake-clock-simulator');near(w,'time',2);w.click('extra');near(w,'time',2);w.click('main');near(w,'time',3);w.click('reset');near(w,'time',0);w.set('steps',.1);assert.equal(w.get('time').textContent,'—');
w=load('mini-ros');w.click('register');w.click('publish');near(w,'received',0);w.click('connect');near(w,'received',0);w.click('gated');near(w,'received',1);w.click('disconnect');w.click('gated');near(w,'received',1);w.set('latch','yes');w.click('register');w.click('publish');w.click('connect');near(w,'received',1);w.click('connect');near(w,'received',1);w.click('reset');near(w,'received',0);
for(const name of ['lab-a','lab-b','lab-c','lab-d','lab-e','lab-f'])assert.equal((fs.readFileSync(path.join(dir,name+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,10);
console.log('PASS: 9 interactive learning tools; nominal, alternate and invalid inputs; 6 lab and 10 quiz disclosures; '+gateProps+' seeded gate model checks and '+queueProps+' queue capacity cases. Simulated DOM, not live browser tests.');
