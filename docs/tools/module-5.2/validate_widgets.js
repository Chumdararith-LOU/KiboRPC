const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-5.2');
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
let w=load('leg-calculator');near(w,'push',34.641016);near(w,'turn',9.104384);near(w,'serial',46.7454);near(w,'con',37.641016);w.click('noTurn');near(w,'turn',0);w.click('turnOnly');near(w,'push',0);w.set('a',0);eq(w,'serial','—');
w=load('greedy-calculator');near(w,'gcost',78.039350);near(w,'bcost',74.364833);near(w,'delta',3.674518);eq(w,'groute','S → A → B → G');eq(w,'best','S → B → A → G');w.click('four');near(w,'gcost',119.251581);near(w,'bcost',107.742614);near(w,'delta',11.508967);eq(w,'orders',24);w.set('n',3);eq(w,'best','—');
w=load('bitmask-calculator');eq(w,'bin','101');eq(w,'set','1, 3');eq(w,'present','No');eq(w,'bit',2);eq(w,'add','7 / 111');eq(w,'clear',5);eq(w,'toggle',7);w.click('eleven');eq(w,'present','Yes');w.click('zero');eq(w,'set','Empty');w.set('mask',8);eq(w,'bin','—');
w=load('transition-calculator');near(w,'best',33);eq(w,'parent','2');eq(w,'update','Yes');w.click('no');near(w,'candidate',45);near(w,'best',33);eq(w,'update','No');w.click('init');near(w,'best',45);eq(w,'update','Yes');w.set('next',2);eq(w,'best','—');
w=load('table-explorer');near(w,'value',33);eq(w,'parent','B');eq(w,'full','S → A → B → C → G');near(w,'total',49);assert(w.get('chart').innerHTML.includes('<table>'));w.click('pair');near(w,'value',22);w.click('single');near(w,'value',10);w.click('invalid');eq(w,'value','∞');eq(w,'parent','Invalid state');
w=load('matrix-solver');near(w,'cost',49);near(w,'oracle',49);eq(w,'match','Yes');eq(w,'attempt',12);eq(w,'orders',6);eq(w,'scans','21 / 36');w.click('directed');eq(w,'match','Yes');w.click('unreachable');eq(w,'cost','∞');eq(w,'match','Yes');eq(w,'route','No finite route');w.click('empty');near(w,'cost',7);eq(w,'route','S → G');w.set('matrix','x');eq(w,'cost','—');w.set('matrix','[[0,-1],[0,0]]');eq(w,'match','—');
let seed=52;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
function oracle(c){let best=Infinity,orders=0,n=c.length;function rec(last,unvisited,subtotal){if(!unvisited.length){orders++;const final=c[last][n-1];best=Math.min(best,subtotal+(final===null?Infinity:final));return;}for(const k of unvisited){const a=c[last][k];rec(k,unvisited.filter(j=>j!==k),subtotal+(a===null?Infinity:a));}}rec(0,Array.from({length:n-2},(_,i)=>i+1),0);return {best,orders};}
for(let i=0;i<180;i++){let n=2+Math.floor(rng()*6);let c=Array.from({length:n},(_,r)=>Array.from({length:n},(_,j)=>r===j?0:i%3===0&&rng()<.35?null:Math.floor(rng()*100)));if(i%3===1)for(let j=0;j<n;j++)for(let k=j+1;k<n;k++)c[k][j]=c[j][k];
 w.set('matrix',JSON.stringify(c));let o=oracle(c);eq(w,'orders',o.orders);eq(w,'match','Yes');if(Number.isFinite(o.best)){near(w,'cost',o.best);let route=w.get('route').textContent.split(' → '),ids=route.map(s=>s==='S'?0:s==='G'?n-1:s.charCodeAt(0)-64);assert.equal(ids.length,n);assert.equal(new Set(ids).size,n);assert.equal(ids[0],0);assert.equal(ids[n-1],n-1);let total=0;for(let j=1;j<n;j++){let x=c[ids[j-1]][ids[j]];assert(x!==null);total+=x;}assert.equal(total,o.best);}else eq(w,'cost','∞');
}
w=load('count-calculator');eq(w,'orders','39,916,800');eq(w,'edges','479,001,600');eq(w,'states','11,264');eq(w,'relax','56,320');eq(w,'cells','22,528');eq(w,'scans','22,517');eq(w,'checks','123,904');eq(w,'proxy','78,848');near(w,'ratio',6075);w.click('n7');near(w,'ratio',18);w.click('n9');near(w,'ratio',262.5);w.set('n',3.5);eq(w,'ratio','—');
w=load('memory-calculator');near(w,'mem',1342.17728);near(w,'gb',1.342177);eq(w,'first',25);w.click('n25');eq(w,'fit','No');w.click('n15');near(w,'work',28.051948);w.set('n',1.5);eq(w,'gb','—');
w=load('matrix-count-calculator');eq(w,'nodes',13);eq(w,'full',169);eq(w,'tri',91);eq(w,'off',78);eq(w,'need',132);w.click('none');eq(w,'nodes',2);eq(w,'need',1);w.set('n',1.5);eq(w,'nodes','—');
w=load('allocation-calculator');near(w,'C',.031341);near(w,'load',.52235);near(w,'reverse',.52235);near(w,'diff',0);near(w,'err',0);w.click('signed');near(w,'diff',0);near(w,'err',0);w.click('zero');near(w,'load',0);w.set('fmax',0);eq(w,'load','—');
w=load('workload-calculator');eq(w,'per','1,476');eq(w,'full','169');eq(w,'calls','249,444');eq(w,'mirror','134,316');eq(w,'required','194,832');w.click('base');eq(w,'per','36');w.set('att',1.5);eq(w,'per','—');
w=load('evidence-calculator');near(w,'diff',1.7);near(w,'rel',100*1.7/262.3);w.set('actual',0);eq(w,'rel','—');
for(const c of 'abcdefg')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,12);
console.log('PASS: 12 calculators, presets and invalid cases, 7 lab disclosures, 12 quiz disclosures, 180 independent symmetric/directed/sparse route-oracle and reconstruction checks (simulated DOM).');
