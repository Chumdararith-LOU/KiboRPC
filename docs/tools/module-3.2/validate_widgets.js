const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-3.2');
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
let w=load('straight-calculator');near(w,'acc',.0155473);near(w,'time',30.008);w.click('zero');assert.equal(w.get('time').textContent,'No crossing');w.set('mass',0);assert.equal(w.get('time').textContent,'—');
w=load('spin-calculator');near(w,'dist',3.23972);near(w,'radius',.17275);near(w,'mean',.05182);near(w,'approx',3.10945);w.click('reverse');assert(w.get('pos').textContent.includes('-3.23918'));w.click('straight');near(w,'dist',27.98507,1e-5);w.set('mass',0);assert.equal(w.get('dist').textContent,'—');
w=load('zero-retry');near(w,'all',.1);w.click('one');near(w,'all',10);w.set('n',1.5);assert.equal(w.get('all').textContent,'—');
w=load('pwm-protection');assert.equal(w.get('mode').textContent,'No protection change');w.click('clip');assert.equal(w.get('mode').textContent,'Individual clip');w.click('cliff');assert.equal(w.get('mode').textContent,'Top four full, rest off');w.click('exact');near(w,'over',0);w.set('f0',-1);assert.equal(w.get('mode').textContent,'—');
w=load('lag-calculator');near(w,'k',18.12692);near(w,'f',51.87988);w.click('next');near(w,'f',58.90106);w.click('fall');near(w,'f',8.12012);w.set('tau',0);assert.equal(w.get('f').textContent,'—');
w=load('noise-calculator');near(w,'sd',8);near(w,'mean',1.6);w.click('one');near(w,'mean',8);w.set('n',0);assert.equal(w.get('mean').textContent,'—');
w=load('phase-calculator');near(w,'total',17.18844);near(w,'difference',.7162);w.click('hundred');near(w,'total',16.47224);w.set('rate',1);w.set('omega',10);assert.equal(w.get('total').textContent,'—');
w=load('predictor-calculator');near(w,'p1',.016);near(w,'v1',.8);near(w,'p2',.046);near(w,'v2',.2);w.click('same');near(w,'v2',2);near(w,'p2',.1);w.set('t2',-1);assert.equal(w.get('p2').textContent,'—');
w=load('success-calculator');assert.equal(w.get('stock').textContent,'Inside example thresholds');assert.equal(w.get('lv').textContent,'Angle fails');w.click('inside');assert.equal(w.get('lv').textContent,'Angle passes');w.click('outside');assert.equal(w.get('stock').textContent,'Outside example thresholds');w.set('angle',181);assert.equal(w.get('stock').textContent,'—');
w=load('acceleration-calculator');near(w,'anose',.0225124,1e-7);near(w,'atyp',.0101990,1e-7);w.click('full');near(w,'anose',.0562811,1e-7);w.set('mass',0);assert.equal(w.get('anose').textContent,'—');
w=load('trace-calculator');near(w,'load',.453580);assert.equal(w.get('force').textContent,'60.000000, 0.000000, 0.000000');assert.equal(w.get('torque').textContent,'0.000000, -0.014940, 1.081780');assert.equal(w.get('acc').textContent,'0.0000000, 0.0186567, 0.0000000');assert.equal(w.get('transf').textContent,'51.879883, 0.000000, 0.000000');w.click('mixed');assert.equal(w.get('force').textContent,'0.000000, 99.551760, 0.000000');w.click('zero');near(w,'load',0);
const props=vm.runInContext("let seed=32;const rand=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);let n=0;for(let i=0;i<1000;i++){let y=[.2,.2,.2,.005,.005,.005].map(v=>v*(rand()*2-1)),r=trace(y,rand()*360,20);if(r.d.some(d=>d<0||d>1+1e-12)||r.p.some((p,j)=>Math.abs(p-60*r.d[j]**2)>1e-10)||r.trans.some((v,j)=>Math.abs(v-r.r[j]*(1-Math.exp(-2)))>1e-10))throw Error('protection or step');if(r.load<=1){let centre=wrench(r.f,BG);if(centre.some((v,j)=>Math.abs(v-1000*y[j])>1e-9))throw Error('allocator');}n++}n",w.ctx);
w=load('handover-calculator');near(w,'engage',10);near(w,'samples',5);near(w,'rate',2);near(w,'retryspan',3.5);w.set('attempts',2);near(w,'engage',5);w.set('budget',1.1);assert.equal(w.get('retryspan').textContent,'—');
for(const c of 'abcdef')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,10);
console.log('PASS: 12 calculators, nominal/alternate/invalid inputs, 6 lab and 10 quiz disclosures, '+props+' seeded fan allocation/protection/lag cases. Simulated DOM, not a live browser.');
