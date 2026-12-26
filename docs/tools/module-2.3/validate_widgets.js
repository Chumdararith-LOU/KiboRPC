const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-2.3');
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
let w=load('basic-calculator');assert.equal(w.get('sum').textContent,'(3.0000, 4.0000, 0.0000)');assert.equal(w.get('difference').textContent,'(3.0000, -4.0000, 0.0000)');w.set('s',-1);assert.equal(w.get('scaled').textContent,'(-3.0000, 0.0000, 0.0000)');w.set('s',101);assert.equal(w.get('scaled').textContent,'—');w.click('preset');
w=load('norm-calculator');assert.equal(w.get('length').textContent,'5.000000');assert.equal(w.get('unit').textContent,'(0.600000, 0.800000, 0.000000)');assert.equal(w.get('velocity').textContent,'(0.150000, 0.200000, 0.000000)');w.click('zero');assert.equal(w.get('unit').textContent,'Undefined');w.click('example');w.set('speed',0);assert.equal(w.get('check').textContent,'0.000000');
w=load('dot-calculator');assert.equal(w.get('dot').textContent,'5.000000');assert.equal(w.get('angle').textContent,'45.0000°');w.click('orthogonal');assert.equal(w.get('angle').textContent,'90.0000°');w.click('opposite');assert.equal(w.get('angle').textContent,'180.0000°');w.set('bx',0);assert.equal(w.get('angle').textContent,'Undefined');
w=load('centering-calculator');assert.equal(w.get('distance').textContent,'0.508035');assert.equal(w.get('angle').textContent,'10.2040°');w.set('fy',0);assert.equal(w.get('angle').textContent,'Undefined');w.click('example');w.set('mx',3.09);assert.equal(w.get('angle').textContent,'0.0000°');
w=load('progress-calculator');assert.equal(w.get('progress').textContent,'1.581139');assert.equal(w.get('cross').textContent,'0.050000');assert.equal(w.get('fraction').textContent,'50.00%');assert.equal(w.get('limited').textContent,'1.681139');w.set('py',.5);assert.equal(w.get('progress').textContent,'1.581139');assert.equal(w.get('cross').textContent,'0.500000');w.set('bx',.2);w.set('bz',0);assert.equal(w.get('progress').textContent,'Undefined');
w=load('cross-calculator');assert.equal(w.get('axb').textContent,'(0.0000, 0.0000, 1.0000)');w.click('swap');assert.equal(w.get('axb').textContent,'(0.0000, 0.0000, -1.0000)');w.click('parallel');assert.equal(w.get('area').textContent,'0.000000');w.click('xy');
// Deterministic randomized properties of the standalone widget math.
vm.runInContext("let seed=23;function rng(){seed=(1664525*seed+1013904223)>>>0;return 2*seed/4294967296-1}for(let i=0;i<1000;i++){const a=[rng(),rng(),rng()],b=[rng(),rng(),rng()],c=cross(a,b),d=cross(b,a),ab=dot(a,b);if(Math.abs(ab-dot(b,a))>1e-12||norm(add(c,d))>1e-12||norm(cross(a,a))>1e-12||Math.abs(dot(c,c)+ab*ab-dot(a,a)*dot(b,b))>1e-12)throw Error('vector identity failed')}",w.ctx);
w=load('fan-calculator');assert.equal(w.get('r').textContent,'(0.043511, 0.068637, 0.055251)');assert.equal(w.get('arm').textContent,'(-0.012023, -0.019519, 0.033716)');assert.equal(w.get('torque').textContent,'(-0.721, -1.171, 2.023)');w.click('fan4');assert.equal(w.get('arm').textContent,'(0.011817, -0.018379, -0.032481)');w.set('force',.07);assert.equal(w.get('torque').textContent,'—');w.click('fan0');w.set('force',0);assert.equal(w.get('mag').textContent,'0.000');
w=load('contact-calculator');assert.equal(w.get('normal').textContent,'(-0.060000, 0.000000, 0.000000)');assert.equal(w.get('tangent').textContent,'(0.000000, 0.120000, 0.020000)');assert.equal(w.get('check').textContent,'0.000000000');w.set('nx',2);assert.equal(w.get('tangent').textContent,'(0.000000, 0.120000, 0.020000)');w.set('nx',0);assert.equal(w.get('tangent').textContent,'—');w.click('example');
for(const name of ['lab-a','lab-b','lab-c','lab-d']){const s=fs.readFileSync(path.join(dir,name+'.html'),'utf8');assert.equal((s.match(/<details>/g)||[]).length,1)}
const quiz=fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8');assert.equal((quiz.match(/<details>/g)||[]).length,6);
console.log('PASS: eight calculators, defaults, presets, invalid/zero inputs, 1,000 deterministic vector identity tests, four lab and six quiz disclosures. Simulated DOM, not browser or project tests.');
