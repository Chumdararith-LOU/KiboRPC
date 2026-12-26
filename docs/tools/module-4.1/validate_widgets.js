const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-4.1');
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
let w=load('band-calculator');assert.equal(w.get('result').textContent,'Lv2');w.click('boundary');assert.equal(w.get('result').textContent,'Lv3');w.click('angle');assert.equal(w.get('result').textContent,'Lv1');w.set('x',-1);assert.equal(w.get('result').textContent,'—');
w=load('distance-calculator');near(w,'distance',.05);w.click('axes');near(w,'distance',Math.sqrt(3)*.06);assert.equal(w.get('grade').textContent,'Lv2');
w=load('centering-calculator');near(w,'angle',Math.atan2(.09,.5)*180/Math.PI);w.click('back');near(w,'angle',180);w.click('undefined');assert.equal(w.get('angle').textContent,'—');
w=load('lateral-calculator');near(w,'max',50*Math.tan(Math.PI/18));assert.equal(w.get('center').textContent,'Lv2');w.click('five');assert.equal(w.get('center').textContent,'Lv3');
w=load('twist-calculator');near(w,'roll',20);w.click('negative');near(w,'roll',20);w.click('singular');assert.equal(w.get('roll').textContent,'—');
w=load('wrap-calculator');near(w,'signed',-2);w.click('lab350');near(w,'signed',-10);w.click('lab190');near(w,'signed',170);w.click('edge');near(w,'signed',-180);
w=load('pose-calculator');near(w,'d',.09);near(w,'c',Math.atan2(.09,.5)*180/Math.PI);assert.equal(w.get('final').textContent,'Lv2');w.click('aim');near(w,'c',0,.00001);assert.equal(w.get('final').textContent,'Lv3');w.click('deg');assert.equal(w.get('final').textContent,'—');
w=load('grade-calculator');for(const [id,expected] of [['A','Lv3'],['B','Lv2'],['C','Lv2'],['D','Lv1'],['E','0 (Fail)'],['rubric','Lv3']]){w.click(id);assert.equal(w.get('final').textContent,expected)}w.set('d2',.01);assert.equal(w.get('final').textContent,'—');
w=load('aim-calculator');assert.equal(w.get('before').textContent,'Lv2');assert.equal(w.get('after').textContent,'Lv3');w.click('far');assert.equal(w.get('after').textContent,'Lv2');w.click('threeD');assert.equal(w.get('after').textContent,'Lv3');near(w,'afterC',0,.00001);near(w,'afterR',0,.00001);
w=load('parser-lab');assert.equal(w.get('source').textContent,'(0.1, 3); (0.2, 2); (0.3, 1)');assert(w.get('strict').textContent.startsWith('Accepted'));w.click('threshold');assert.equal(w.get('source').textContent,'[]');assert(w.get('strict').textContent.startsWith('Rejected'));w.set('metric','angle','change');w.click('threshold');assert.equal(w.get('source').textContent,'(0.3, 1)');w.click('good');assert(w.get('strict').textContent.startsWith('Accepted'));for(const id of ['null','conflict','bad','nonfinite','duplicate']){w.click(id);assert(w.get('strict').textContent.startsWith('Rejected'))}w.set('payload','{');assert.equal(w.get('strict').textContent,'—');
w=load('success-calculator');near(w,'deg',.5*180/Math.PI);assert.equal(w.get('grade').textContent,'Lv1');w.click('different');assert.equal(w.get('grade').textContent,'Lv2');w.click('alternate');assert.equal(w.get('grade').textContent,'Lv2');
for(const c of 'abc')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,12);
w=load('wrap-calculator');let seed=41;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
for(let i=0;i<1000;i++){let a=(rng()-.5)*10000,t=(rng()-.5)*10000;w.set('a',a);w.set('t',t);let z=((a-t+180)%360+360)%360-180;near(w,'signed',z,1e-5);near(w,'abs',Math.abs(z),1e-5)}
console.log('PASS: 11 calculators/parser labs, nominal/preset/invalid input behavior, three lab solutions, 12 quiz disclosures and 1,000 seeded wraps (simulated DOM).');
