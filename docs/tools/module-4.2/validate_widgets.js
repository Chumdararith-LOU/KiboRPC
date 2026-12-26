const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-4.2');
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
const eq=(w,id,v)=>assert.equal(w.get(id).textContent,v,id);
let w=load('drift-calculator');near(w,'now',92);near(w,'last',118);eq(w,'grade','Lv2');eq(w,'safe','No');eq(w,'slow','No');w.click('guard');near(w,'last',64);eq(w,'slow','No');w.click('lab');near(w,'last',62.6);eq(w,'slow','Yes');w.set('v',-1);eq(w,'last','—');
w=load('grade-calculator');eq(w,'level','Lv2');w.click('betray');eq(w,'level','Lv3');eq(w,'guard','No');w.click('good');eq(w,'guard','Yes');w.click('outside');eq(w,'level','Lv2');
w=load('equivalence-calculator');eq(w,'disc','Yes');eq(w,'num','No');w.click('close');eq(w,'both','PASS');w.click('boundary');eq(w,'disc','No');eq(w,'num','Yes');
w=load('population-calculator');eq(w,'count','6,480');near(w,'small',4*Math.PI*.1**3/3/.7**3*100);near(w,'big',4*Math.PI*.3**3/3/.7**3*100);w.set('r1',.4);eq(w,'count','—');w.click('source');w.set('n',2.5);eq(w,'count','—');
w=load('timeline-calculator');eq(w,'normal','0.30 → 1.30');eq(w,'firstw','3.00 → 4.00');near(w,'nreply',1.5);near(w,'freply',4.2);eq(w,'samples','30.000 / 31');w.set('hz',0);eq(w,'samples','—');
w=load('hold-sampler');near(w,'count',31);near(w,'md',118);eq(w,'worst','Lv2');w.click('static');near(w,'md',30);eq(w,'worst','Lv3');w.click('pulse');near(w,'md',64+500*(.14-.95*.071)/3.216*.8**2,1e-5);
w=load('ledger-calculator');near(w,'tf',86.10790);near(w,'tu',106.66169);w.click('nose');near(w,'tf',64);w.click('typical');near(w,'tf',39.10790);w.set('tau',9);eq(w,'tf','—');
w=load('angular-calculator');near(w,'total',6+.02*180/Math.PI*1.4);w.click('first');near(w,'total',6+.02*180/Math.PI*4.1);w.set('w',-1);eq(w,'total','—');
w=load('stillness-calculator');eq(w,'send','READY');w.click('spin');eq(w,'send','WAIT');eq(w,'timer','Reset to 0');w.click('breakcase');eq(w,'send','WAIT');w.click('pend');eq(w,'ready','No');w.click('readycase');w.set('v',10);eq(w,'slow','No');w.set('fresh',.5);eq(w,'send','—');
w=load('overlap-calculator');near(w,'actual',107);eq(w,'gate','Yes');eq(w,'grade','Lv2');w.click('in');near(w,'actual',7);near(w,'upper',107);
w=load('flythrough-calculator');near(w,'first',-61);near(w,'last',19);near(w,'worst',61);near(w,'max',185/1.3);eq(w,'fit','Yes');w.click('firstcase');near(w,'last',235);eq(w,'fit','No');w.click('lateral');near(w,'width',80);eq(w,'max','Report outside');w.click('validlateral');near(w,'max',155/1.5);eq(w,'fit','Yes');w.set('b',101);eq(w,'fit','—');
w=load('risk-calculator');near(w,'cost',59);near(w,'extra',.295);near(w,'net',.24);near(w,'r0',100*(1-.995**10));near(w,'r1',100*(1-.99**10));w.click('grosscase');near(w,'net',-.055);near(w,'hole',5.9);w.set('b',201);eq(w,'net','—');
for(const c of 'abcdef')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,12);
w=load('hold-sampler');let seed=42;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
for(let i=0;i<1000;i++){let d=rng()*100,v=rng()*40,age=rng()*.3,lag=rng()*3,h=.01+rng()*2,acc=rng()*.05,ps=rng()*3;for(const [id,x] of Object.entries({d,v,age,lag,h,acc,ps}))w.set(id,x);let e=lag+h;near(w,'md',d+v*(age+e)+500*acc*Math.max(0,e-ps)**2,.00001);near(w,'count',Math.ceil(h*30-1e-10)+1);}
console.log('PASS: 12 calculators, nominal/preset/invalid inputs, six lab disclosures, 12 quiz disclosures, 1,000 seeded hold cases (simulated DOM).');
