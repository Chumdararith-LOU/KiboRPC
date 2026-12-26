const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-2.6');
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
function near(w,id,expected,tol=1e-5){const got=parseFloat(w.get(id).textContent); assert(Math.abs(got-expected)<=tol,id+': '+got+' != '+expected)}
let w=load('newton-calculator');near(w,'a',.05/3.216,1e-6);near(w,'p',500*.05/3.216,1e-4);w.click('heavy');near(w,'mass',3.6984);w.click('side');assert.equal(w.get('vec').textContent,'(0.000000, 0.015547, 0.000000)');w.set('mk',0);assert.equal(w.get('mass').textContent,'—');
w=load('gyro-calculator');assert.equal(w.get('gyro').textContent,'(0.000000, 0.085155, 0.000000)');assert.equal(w.get('free').textContent,'(0.000000, -0.006084, 0.000000)');w.set('ay',.01);assert.equal(w.get('torque').textContent,'(0.000000, 0.225122, 0.000000)');assert.equal(w.get('check').textContent,'(0.000000, 0.010000, 0.000000)');w.click('max');assert.equal(w.get('gyro').textContent,'(-0.234975, 0.000000, 0.000000)');w.click('pure');assert.equal(w.get('gyro').textContent,'(0.000000, 0.000000, 0.000000)');w.click('sphere');assert.equal(w.get('free').textContent,'(0.000000, 0.000000, 0.000000)');
w=load('spin-experiment');near(w,'efold',58.82,.01);assert(parseFloat(w.get('peak').textContent)>.49);assert(Math.abs(parseFloat(w.get('energy').textContent))<1e-7);assert(Math.abs(parseFloat(w.get('momentum').textContent))<1e-7);w.click('exact');assert.equal(w.get('final').textContent,'(0.500000, 0.000000, 0.000000)');near(w,'peak',0);
w=load('integration-calculator');near(w,'semi',.008551,1e-6);near(w,'exact',.007774,1e-6);near(w,'explicit',.006996,1e-6);near(w,'lead',.7774,.0001);w.click('fine');near(w,'lead',1.12);w.click('coarse');near(w,'lead',56);w.set('a',-.056);near(w,'lead',-56);w.set('n',1.5);assert.equal(w.get('lead').textContent,'—');
w=load('lag-calculator');near(w,'k',.181269);near(w,'fraction',63.212,.001);w.set('n',25);near(w,'fraction',99.326,.001);w.set('n',0);near(w,'f',0);w.set('tau',0);assert.equal(w.get('k').textContent,'—');
w=load('phase-calculator');near(w,'fan',1.432096,1e-6);near(w,'nav',14.323945,1e-6);near(w,'drift',2.5);w.set('omega',0);assert.equal(w.get('ratio').textContent,'Undefined at zero frequency');
w=load('noise-calculator');near(w,'sigma',16.97056,1e-5);near(w,'noise',.408748,1e-6);near(w,'dv',130.597015,1e-6);near(w,'ratio',319.505,.001);w.set('T',0);assert.equal(w.get('ratio').textContent,'Undefined (zero RMS)');
w=load('brake-calculator');near(w,'a',.020973,1e-6);near(w,'t',8.1056,.0001);near(w,'d',.688973,1e-6);near(w,'one',12.4915,.0001);near(w,'two',17.6657,.0001);w.click('nose');near(w,'d',.584472,1e-6);w.click('weak');near(w,'d',1.489993,1e-6);w.set('v',0);near(w,'d',0);w.set('f',0);assert.equal(w.get('d').textContent,'—');
w=load('contact-calculator');near(w,'normal',.06432);near(w,'applied',.03216);near(w,'spin',.237186,1e-6);assert.equal(w.get('regime').textContent,'Friction-limited');w.click('w10');assert(parseFloat(w.get('spin').textContent)>.75);w.set('vt',0);near(w,'spin',0);assert.equal(w.get('regime').textContent,'Slip can stop');
// Randomized independent algebra checks: compensation, torque-free energy derivative, angular momentum magnitude derivative.
let g=load('gyro-calculator');const properties=vm.runInContext(`let seed=26;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);let n=0;for(let k=0;k<1000;k++){const w=Array.from({length:3},()=>2*rng()-1),a=Array.from({length:3},()=>2*rng()-1),i=Array.from({length:3},()=>.01+.01*rng()),gg=gyro(w,i),tt=gg.map((z,j)=>z+i[j]*a[j]),real=acc(w,tt,i),free=acc(w,[0,0,0],i);if(real.some((v,j)=>Math.abs(v-a[j])>1e-12))throw Error('Compensation');const ed=w.reduce((s,x,j)=>s+i[j]*x*free[j],0),ld=w.reduce((s,x,j)=>s+i[j]**2*x*free[j],0);if(Math.abs(ed)>1e-12||Math.abs(ld)>1e-12)throw Error('Invariants derivative');n++}n`,g.ctx);
for(const name of ['lab-a','lab-b','lab-c','lab-d','lab-e','lab-f']){const s=fs.readFileSync(path.join(dir,name+'.html'),'utf8');assert.equal((s.match(/<details>/g)||[]).length,1)}
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,10);
console.log('PASS: 9 calculators, input guards, 6 lab and 10 quiz disclosures, '+properties+' seeded compensation/invariant property samples. Simulated DOM, not live browser or project tests.');
