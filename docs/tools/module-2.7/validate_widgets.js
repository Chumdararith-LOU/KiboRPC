const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-2.7');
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
function near(w,id,expected,tol=1e-5){const got=parseFloat(w.get(id).textContent);assert(Math.abs(got-expected)<=tol,id+': '+got+' != '+expected)}
let w=load('fan-calculator');assert.equal(w.get('arm').textContent,'(-0.012023, -0.019519, 0.033716)');w.click('four');assert.equal(w.get('arm').textContent,'(0.011817, -0.018379, -0.032481)');w.set('i',1.2);assert.equal(w.get('arm').textContent,'—');
w=load('axis-calculator');near(w,'fan',16.574287,1e-6);near(w,'load',.276238,1e-6);near(w,'cap',181.00326,1e-5);assert.equal(w.get('selected').textContent,'4, 5, 6, 7');w.click('y');near(w,'fan',30.135077,1e-6);near(w,'load',.502251,1e-6);near(w,'cap',99.55176,1e-5);w.click('z');near(w,'fan',7.325650,1e-6);near(w,'cap',8.190399,1e-6);w.set('val',-1);assert.equal(w.get('selected').textContent,'1, 2, 4, 5');
w=load('column-calculator');assert.equal(w.get('set').textContent,'4, 5, 6, 7');near(w,'weight',.331485742,1e-9);w.set('sign',-1);assert.equal(w.get('set').textContent,'0, 1, 2, 3');w.set('axis',5);near(w,'weight',7.325650435,1e-9);w.set('sign',0);assert.equal(w.get('weight').textContent,'—');
w=load('allocation-calculator');near(w,'min',3.662825,1e-6);near(w,'peak0',.702801,1e-6);near(w,'peak',.641754,1e-6);near(w,'total0',207.959345,1e-6);near(w,'total',178.656744,1e-6);assert.equal(w.get('F').textContent,'(30.00000, 20.00000, 20.00000)');assert.equal(w.get('T').textContent,'(0.47772, 0.52231, 0.51111)');w.click('b');assert.equal(w.get('over').textContent,'4');assert.equal(w.get('Fp').textContent,'(0.00000, 99.55176, 0.00000)');w.click('pure');assert.equal(w.get('Fp').textContent,'(181.00326, 0.00000, 0.00000)');w.click('zero');near(w,'peak',0);
w=load('pwm-calculator');near(w,'fd',57.0375,1e-7);near(w,'percent',95.0625,1e-5);near(w,'df',.974679434,1e-9);w.click('half');near(w,'fd',15);w.set('d',1.001);assert.equal(w.get('threshold').textContent,'YES');
w=load('protector-calculator');assert.equal(w.get('regime').textContent,'CLIFF: top four');w.click('gentle');assert.equal(w.get('over').textContent,'3');assert.equal(w.get('regime').textContent,'Individual clipping');w.click('exact');assert.equal(w.get('over').textContent,'0');w.click('w6');assert.equal(w.get('force').textContent,'(181.003260, 0.000000, 0.000000)');
w=load('cliff-calculator');near(w,'lost',100);near(w,'cliff',.9955176,1e-7);w.click('before');assert.equal(w.get('over').textContent,'2');w.click('after');assert.equal(w.get('over').textContent,'4');near(w,'lost',100);w.click('safe');near(w,'load',.95,1e-6);near(w,'lost',0);
w=load('cg-calculator');assert.equal(w.get('bias').textContent,'(-0.022280, 0.022310, 0.011110)');assert.equal(w.get('real').textContent,'(0.500000, 0.500000, 0.500000)');w.click('x');assert.equal(w.get('bias').textContent,'(0.000000, -0.045070, 0.246707)');
w=load('envelope-calculator');near(w,'capacity',181.003260,1e-6);w.click('y');near(w,'capacity',99.55176,1e-6);w.click('diag');near(w,'capacity',90.830623,1e-6);w.click('weak');near(w,'capacity',70.992185,1e-6);w.set('x',0);w.set('y',0);w.set('z',0);assert.equal(w.get('capacity').textContent,'—');
w=load('limiter-calculator');near(w,'after',.95,2e-6);assert.equal(w.get('over').textContent,'0');near(w,'forceScale',.610156,2e-6);w.click('hot');assert(parseFloat(w.get('torqueScale').textContent)<1);assert(parseFloat(w.get('after').textContent)<=.95);w.click('safe');near(w,'forceScale',1);near(w,'torqueScale',1);
// Randomized property checks in the independent browser teaching implementation.
const properties=vm.runInContext(`let seed=27;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);let n=0;const close=(a,b,t=1e-11)=>a.every((x,j)=>Math.abs(x-b[j])<t);if(!close(wrench(Array(8).fill(1)),Array(6).fill(0)))throw Error('ones null');if(!close(wrench(SG.map(s=>s.reduce((p,x)=>p*x,1))),Array(6).fill(0)))throw Error('parity null');for(let k=0;k<1000;k++){let y=CAP.map(c=>c*(rng()*4-2)),r=raw(y),f=allocate(y),w=wrench(f),bias=cross(CG,y.slice(0,3)),expected=[...y.slice(0,3),...add(y.slice(3),bias,-1)],s=rng()*4;if(!close(wrench(r),w)||!close(w,expected)||!close(wrench(allocate(correct(y))),y))throw Error('neutral/reference');if(Math.abs(load(scale(y,s))-s*load(y))>1e-10)throw Error('homogeneity');let l=limit(y,.95),fl=allocate(l.y);if(load(l.y)>.95+1e-10||over(fl)!==0||Math.min(...fl)<-1e-12||!close(saturate(fl),fl))throw Error('runtime cap');n++}n`,w.ctx)
for(const name of ['lab-a','lab-b','lab-c','lab-d','lab-e','lab-f'])assert.equal((fs.readFileSync(path.join(dir,name+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,10);
console.log('PASS: 10 calculators, nominal/alternate/invalid inputs, 6 lab and 10 quiz disclosures, '+properties+' seeded null-space/CG/homogeneity/limiter property checks. Simulated DOM; not live browser/project tests.');
