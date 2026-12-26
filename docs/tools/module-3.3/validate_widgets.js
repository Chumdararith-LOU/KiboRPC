const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-3.3');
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
let w=load('bias-calculator');near(w,'v',7.06453);near(w,'p',2.76675);w.click('zero');near(w,'v',0);w.set('vx',101);assert.equal(w.get('v').textContent,'—');
w=load('delay-calculator');near(w,'p',25.17);near(w,'angle',2.86479);w.click('still');near(w,'p',0);w.set('t',-1);assert.equal(w.get('p').textContent,'—');
w=load('age-calculator');near(w,'total',141);near(w,'extra',10.25);w.click('lost');assert.equal(w.get('stale').textContent,'Stale');w.set('reuse',-1);assert.equal(w.get('total').textContent,'—');
w=load('average-calculator');near(w,'se',.15);near(w,'span',4.95);w.click('ten');near(w,'se',.474342);w.click('twohundred');near(w,'se',.106066);w.set('n',1.5);assert.equal(w.get('se').textContent,'—');
w=load('frame-calculator');assert.equal(w.get('body').textContent,'-4.30000, 5.60000, 0.24000');w.click('yaw0');assert.equal(w.get('body').textContent,'-5.60000, -4.30000, 0.24000');w.set('yaw',361);assert.equal(w.get('body').textContent,'—');
w=load('window-calculator');near(w,'sd',2.40416);near(w,'mean',3.83649);w.click('short');near(w,'sd',24.04163);w.set('window',0);assert.equal(w.get('sd').textContent,'—');
w=load('stillness-calculator');near(w,'v',.660);assert.equal(w.get('fan').textContent,'Passes both norms');w.click('glide');near(w,'v',20);assert.equal(w.get('fan').textContent,'Fails at least one');assert.equal(w.get('jaxa').textContent,'Linear passes');w.set('dt',.1);assert.equal(w.get('jaxa').textContent,'Window too short');w.set('dt',0);assert.equal(w.get('v').textContent,'—');
w=load('predictor-calculator');near(w,'p1',10.0272);near(w,'p2',25.0728);near(w,'v2',250.16);w.click('constant');near(w,'p2',25.17);w.set('t1',-1);assert.equal(w.get('p2').textContent,'—');
w=load('residual-calculator');near(w,'lagApprox',.034);near(w,'lagExact',.030600);near(w,'dp',.217662);w.click('none');near(w,'dp',0);w.set('tau',0);assert.equal(w.get('lagExact').textContent,'—');
w=load('control-price');near(w,'a',.0152594);near(w,'f',49.0741,.001);near(w,'e',10.59680);near(w,'time',3.6);w.click('corrected');near(w,'e',0);w.set('kp',0);assert.equal(w.get('e').textContent,'—');
w=load('judge-calculator');assert.equal(w.get('truecheck').textContent,'Inside / at limit');assert.equal(w.get('judge').textContent,'Outside');w.click('centre');assert.equal(w.get('judge').textContent,'Inside / at limit');w.set('limit',0);assert.equal(w.get('reported').textContent,'—');
w=load('stale-calculator');near(w,'travel',125);near(w,'total',.6);w.click('usrlimit');assert.equal(w.get('fan').textContent,'Over 0.5 s');w.set('stale',-1);assert.equal(w.get('travel').textContent,'—');
w=load('clock-calculator');near(w,'a',10.8);near(w,'b',30);near(w,'c',83.3333,.0001);w.click('real');near(w,'c',30);w.set('rtf',0);assert.equal(w.get('a').textContent,'—');
for(const c of 'abcdef')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,10);
w=load('predictor-calculator');let seed=333;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
for(let i=0;i<1000;i++){
 let v=(rng()-.5)*1000,a=(rng()-.5)*200,t=rng(),u=rng();
 w.set('v',v);w.set('a1',a);w.set('a2',a);w.set('t1',t*1000);w.set('t2',u*1000);
 near(w,'p2',v*(t+u)+.5*a*(t+u)**2,.000002);near(w,'v2',v+a*(t+u),.000002);
}
console.log('PASS: 13 calculators, nominal/alternate/invalid inputs, 6 lab and 10 quiz disclosures, 1,000 randomized replay checks. Simulated DOM, not a live browser.');
