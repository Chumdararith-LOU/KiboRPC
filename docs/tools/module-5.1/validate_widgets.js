const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-5.1');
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
let w=load('profile-calculator');near(w,'T',19.352941);near(w,'sw',1.838235);eq(w,'regime','Trapezoid');eq(w,'ok','No');assert(w.get('chart').innerHTML.includes('polyline'));w.click('short');near(w,'T',10.846523);eq(w,'regime','Triangle');eq(w,'ok','Yes');w.click('switch');near(w,'T',14.705882);w.click('zero');near(w,'T',0);w.set('a',0);eq(w,'T','—');assert.equal(w.get('chart').innerHTML,'');
w=load('turn-calculator');near(w,'time',3.938659);eq(w,'fits','No');w.click('x');near(w,'time',5.389794);w.click('bal');near(w,'time',4.138006);w.set('W',0);eq(w,'time','—');
w=load('phase-calculator');near(w,'ta',7.352941);near(w,'tc',4.647059);near(w,'sa',.919118);near(w,'brakestart',12);near(w,'brakepos',2.080882);w.click('short');near(w,'sa',.5);near(w,'tc',0);w.click('zero');near(w,'T',0);w.set('d',-1);eq(w,'T','—');
w=load('switch-calculator');near(w,'Tstar',14.70588235);near(w,'left',14.70588235);near(w,'right',14.70588235);near(w,'slope',4);near(w,'fdl',4,1e-5);near(w,'fdr',4);assert(parseFloat(w.get('gap').textContent)>0);w.click('wide');assert(parseFloat(w.get('fdl').textContent)>4);w.set('eps',0);eq(w,'Tstar','—');
w=load('sampler-calculator');near(w,'s',2.80888235);near(w,'speed',.114);near(w,'acc',-.034);w.click('initial');near(w,'s',0);near(w,'acc',.034);w.click('join1');near(w,'s',.919118);near(w,'speed',.25);w.click('join2');near(w,'s',2.080882);near(w,'speed',.25);w.click('after');near(w,'s',3);near(w,'speed',0);eq(w,'phase','Endpoint');w.set('a',0);eq(w,'s','—');
w=load('overlap-calculator');near(w,'serial',40.2);near(w,'con',29.7);near(w,'save',10.5);eq(w,'dom','Translation');w.click('turn');near(w,'con',8);eq(w,'dom','Rotation');w.set('p',-1);eq(w,'con','—');
w=load('inverse-calculator');near(w,'a',.034);near(w,'roundtrip',19.352941);w.click('tri');near(w,'a',12/900);eq(w,'branch','Triangle');w.click('bound');eq(w,'a','No finite value');w.click('zero');near(w,'a',0);w.set('v',0);eq(w,'a','—');
w=load('calibration-calculator');near(w,'a',.4*.082/3.216);w.click('nom');near(w,'a',.4*.181/3.216);near(w,'alpha',.4*.0081904/.0136);w.click('typ');near(w,'a',.4*.082/3.216);w.click('fan');near(w,'a',.6*.082/3.216);w.set('mass',0);eq(w,'a','—');
w=load('cap-calculator');near(w,'t1',22.941573);near(w,'t2',22.941573);near(w,'ratio',1.44);w.click('long');assert(parseFloat(w.get('save').textContent)>0);w.set('v2',0);eq(w,'t2','—');
w=load('notebook-calculator');near(w,'full',64.534419);near(w,'timeout',100);w.click('cp1');near(w,'full',35.429893);w.click('cp5');near(w,'full',40.486550);w.set('angle',-1);eq(w,'turn','—');
w=load('saving-calculator');near(w,'old',46.7454);near(w,'a',.015197376);near(w,'F',.081457935);near(w,'total',17.0454);w.set('fanT',13);eq(w,'a','—');
w=load('reserve-calculator');near(w,'total',297.4);near(w,'margin',2.6);eq(w,'result','Fits model inequality');w.click('baseline');near(w,'total',303.7);eq(w,'result','Does not fit');w.set('p',0);eq(w,'total','—');
w=load('timeout-calculator');near(w,'raw',107.301629);near(w,'timeout',100);eq(w,'branch','Ceiling');w.click('short');near(w,'timeout',25);eq(w,'branch','Floor');w.click('normal');near(w,'timeout',60);w.click('exceeds');near(w,'margin',-20);w.set('hi',1);eq(w,'timeout','—');
for(const c of 'abcdefg')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,12);
w=load('profile-calculator');let seed=51;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
let inv=load('inverse-calculator'),sam=load('sampler-calculator');
for(let i=0;i<500;i++){let d=.01+10*rng(),a=.01+.9*rng(),v=.1+1.9*rng();let sw=v*v/a,tri=d<=sw,T=tri?2*Math.sqrt(d/a):d/v+v/a,peak=tri?Math.sqrt(a*d):v;
 for(const [id,x] of Object.entries({d,a,v}))w.set(id,x);
 near(w,'T',T,1e-5);near(w,'peak',peak);eq(w,'regime',tri?'Triangle':'Trapezoid');
 for(const [id,x] of Object.entries({d,v,t:T}))inv.set(id,x);
 near(inv,'a',a,1e-6);
 for(const [id,x] of Object.entries({d,a,v,t:T+1}))sam.set(id,x);
 near(sam,'s',d);near(sam,'speed',0);eq(sam,'phase','Endpoint');
}
console.log('PASS: 13 calculators, graph output, presets and invalid cases, 7 lab disclosures, 12 quiz disclosures, 500 seeded forward/inverse/endpoint cases (simulated DOM).');
