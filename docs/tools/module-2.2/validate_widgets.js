const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-2.2');
function load(name){
 const html=fs.readFileSync(path.join(dir,name+'.html'),'utf8'),map=new Map();
 for(const m of html.matchAll(/<(input|button|b|p|div|select)\b([^>]*)>/g)){
  const attrs={};for(const a of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g))attrs[a[1]]=a[2]??'';
  if(!attrs.id)continue;
  let v=attrs.value??(m[1]==='select'?'b':'');
  const el={value:v,textContent:'',innerHTML:'',listeners:{},addEventListener(type,fn){this.listeners[type]=fn},checkValidity(){if(attrs.type!=='number')return true;const n=Number(this.value);return this.value!==''&&Number.isFinite(n)&&n>=Number(attrs.min)&&n<=Number(attrs.max)}};
  map.set(attrs.id,el);
 }
 const get=id=>map.get(id)||null;
 const document={getElementById:get,body:{getBoundingClientRect:()=>({height:100})}},window={addEventListener(){}};
 const ctx=vm.createContext({document,window});
 vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
 return {ctx,get,set(id,v,type='input'){get(id).value=String(v);get(id).listeners[type]()},click(id){get(id).onclick()}};
}
let w=load('yaw-calculator');
assert.equal(w.get('world').textContent,'(0.0000, 0.0500)');w.click('inverse');assert.equal(w.get('body').textContent,'(0.0000, -0.0500)');w.click('diag');assert.equal(w.get('world').textContent,'(0.0283, 0.0566)');w.set('angle',1000);assert.equal(w.get('world').textContent,'—');w.click('nose');
w=load('quaternion-calculator');assert.equal(w.get('result').textContent,'(0.0000, 0.0500, 0.0000)');w.click('xaxis');assert.equal(w.get('result').textContent,'(0.0000, 0.0000, 1.0000)');w.set('ax',0);assert.equal(w.get('result').textContent,'—');w.click('z');w.set('direction','w','change');assert.equal(w.get('result').textContent,'(0.0000, -0.0500, 0.0000)');
// Evaluate independent 3D rotation functions in the widget, not actual project code.
vm.runInContext("let seed=22;function rng(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}for(let i=0;i<1000;i++){const q=quat([rng()-.5,rng()-.5,rng()-.5],720*rng()-360),v=[rng(),rng(),rng()],w=rot(q,v),back=rot(conj(q),w);if(norm(back.map((x,j)=>x-v[j]))>1e-10||Math.abs(norm(v)-norm(w))>1e-10)throw Error('round-trip or norm invariant failed')} ",w.ctx);
w=load('angular-brake');assert.equal(w.get('world').textContent,'(0.0000, 0.3000, 0.0000)');assert.equal(w.get('angle').textContent,'90.0°');w.set('heading',0);assert.equal(w.get('angle').textContent,'0.0°');w.set('wx',0);assert.equal(w.get('angle').textContent,'Undefined');
w=load('gravity-calculator');assert.equal(w.get('force').textContent,'(0.000000, 0.000000, -0.131213)');w.click('up');assert.equal(w.get('force').textContent,'(0.000000, 0.000000, 0.128640)');w.click('gxpos');assert.equal(w.get('force').textContent,'(0.000000, -0.141826, 0.000000)');w.click('gyneg');assert.equal(w.get('force').textContent,'(0.131213, 0.000000, 0.000000)');w.set('scale',0);assert.equal(w.get('dir').textContent,'Zero force');w.set('mass',0);assert.equal(w.get('force').textContent,'—');
w=load('pulse-calculator');assert.equal(w.get('distance').textContent,'-0.183600');assert.equal(w.get('comparison').textContent,'45.90× clearance');w.click('oppose');assert.equal(w.get('distance').textContent,'-0.012891');w.set('force',.2);assert.equal(w.get('comparison').textContent,'No downward motion');w.set('mass',0);assert.equal(w.get('distance').textContent,'—');
for(const name of ['lab-a','lab-b','lab-c','lab-d']){const s=fs.readFileSync(path.join(dir,name+'.html'),'utf8');assert.equal((s.match(/<details>/g)||[]).length,1)}
const quiz=fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8');assert.equal((quiz.match(/<details>/g)||[]).length,6);
console.log('PASS: five calculators, defaults, presets, inverse and invalid inputs; 1,000 quaternion norm and round-trip property tests; four lab and six quiz disclosures. Simulated DOM, not a browser.');
