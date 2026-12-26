const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-2.1');
function load(name){
 const html=fs.readFileSync(path.join(dir,name+'.html'),'utf8'),map=new Map();
 for(const m of html.matchAll(/<(input|button|b|p|div|select)\b([^>]*)>/g)){
  const attrs={};for(const a of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g))attrs[a[1]]=a[2]??'';
  if(!attrs.id)continue;
  const el={value:attrs.value||(attrs.id==='axis'?'2':''),textContent:'',innerHTML:'',listeners:{},addEventListener(type,fn){this.listeners[type]=fn},checkValidity(){if(attrs.type!=='number')return true;const n=Number(this.value);return this.value!==''&&Number.isFinite(n)&&n>=Number(attrs.min)&&n<=Number(attrs.max)}};
  map.set(attrs.id,el);
 }
 const get=id=>{assert(map.has(id),'missing '+id);return map.get(id)};
 const document={getElementById:get,body:{getBoundingClientRect:()=>({height:100})}},window={addEventListener(){}};
 vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document,window});
 return {get,set(id,v,type='input'){get(id).value=String(v);get(id).listeners[type]()},click(id){get(id).onclick()}};
}
let w=load('braking-calculator');
assert.equal(w.get('accel').textContent,'0.0563 m/s²');
assert.equal(w.get('time').textContent,'4.44 s');
assert.equal(w.get('distance').textContent,'0.555 m');
w.click('weak');assert.equal(w.get('time').textContent,'11.32 s');
assert.equal(w.get('distance').textContent,'1.415 m');
w.click('w11');assert.equal(w.get('time').textContent,'8.50 s');assert.equal(w.get('distance').textContent,'0.723 m');
w.set('force',0);assert.equal(w.get('time').textContent,'—');w.click('nose');assert.equal(w.get('time').textContent,'4.44 s');
w=load('force-envelope-calculator');assert.equal(w.get('fx').textContent,'0.1810 N');assert.equal(w.get('fy').textContent,'0.0996 N');assert.equal(w.get('fz').textContent,'0.1222 N');assert.equal(w.get('installed').textContent,'0.48 N');
w.set('fan',.03);assert.equal(w.get('fx').textContent,'0.0905 N');w.click('reset');assert.equal(w.get('fx').textContent,'0.1810 N');
w=load('rotation-calculator');assert.equal(w.get('alpha').textContent,'0.627 rad/s²');assert.equal(w.get('duration').textContent,'3.16 s');w.click('v20');assert.equal(w.get('duration').textContent,'5.35 s');w.click('balanced');assert.equal(w.get('duration').textContent,'3.54 s');
w.set('share',0);assert.equal(w.get('duration').textContent,'—');w.click('full');w.set('axis',0,'change');assert.equal(w.get('duration').textContent,'5.32 s');
const quiz=fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8');assert.equal((quiz.match(/<details>/g)||[]).length,7);assert.equal((quiz.match(/<summary>/g)||[]).length,7);
console.log('PASS: three calculators; defaults, presets, changed and invalid inputs, resets, seven native quiz disclosures. Tests use a simulated DOM, not a browser.');
w=load('newton-calculator');assert.equal(w.get('accel').textContent,'0.0563 m/s²');w.set('force',.362);assert.equal(w.get('accel').textContent,'0.1126 m/s²');w.set('mass',0);assert.equal(w.get('accel').textContent,'—');
w=load('delay-calculator');assert.equal(w.get('metres').textContent,'2.50 cm');assert.equal(w.get('tolerance').textContent,'50.0%');w.set('delay',0);assert.equal(w.get('metres').textContent,'0.00 cm');w.set('delay',-1);assert.equal(w.get('metres').textContent,'—');
w=load('journey-calculator');assert.equal(w.get('profile').textContent,'Trapezoid');assert.equal(w.get('duration').textContent,'19.35 s');w.click('stock');assert.equal(w.get('profile').textContent,'Triangle');assert.equal(w.get('duration').textContent,'34.64 s');w.set('distance',0);assert.equal(w.get('profile').textContent,'At rest');assert.equal(w.get('duration').textContent,'0.00 s');w.set('speed',0);assert.equal(w.get('duration').textContent,'—');
for(const name of ['lab-a','lab-b','lab-c','lab-d']){const s=fs.readFileSync(path.join(dir,name+'.html'),'utf8');assert.equal((s.match(/<details>/g)||[]).length,1);}
console.log('PASS: all six calculators (including invalid inputs), four lab disclosures and seven quiz disclosures.');
