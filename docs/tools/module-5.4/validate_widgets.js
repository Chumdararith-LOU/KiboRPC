const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-5.4');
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
let w=load('mission-score');eq(w,'N',8);eq(w,'m',7);eq(w,'base',70);near(w,'score',93.333333);w.click('complete');near(w,'score',132);w.click('literal');near(w,'score',144);w.click('deadline');near(w,'score',120);w.set('k',9);eq(w,'score','—');
w=load('cliff-calculator');near(w,'score',84);near(w,'delta',48);w.click('earlier');near(w,'delta',12);w.click('done');eq(w,'delta','No further pass');w.set('m',9);eq(w,'score','—');
w=load('time-value');near(w,'gain',3.666667);w.click('partial');near(w,'gain',2.333333);w.set('save',241);eq(w,'gain','—');
w=load('compare-routes');near(w,'sa',93.333333);near(w,'sb',132);near(w,'delta',38.666667);eq(w,'scorepick','B');w.click('literal');near(w,'sa',106.666667);near(w,'sb',144);w.click('counter');near(w,'sa',126);near(w,'sb',117.333333);eq(w,'scorepick','A');eq(w,'countpick','B');w.set('a',9);eq(w,'sa','—');
w=load('tie-calculator');near(w,'tie',345.454545);eq(w,'valid','No');w.click('literal');near(w,'tie',333.333333);w.click('counter');near(w,'tie',256.363636);eq(w,'valid','Yes');w.set('b',0);eq(w,'tie','—');
w=load('deadline-threshold');near(w,'full',110);near(w,'partial',126);near(w,'tie',128.571429);eq(w,'winner','Partial');w.click('five');near(w,'tie',0);eq(w,'exists','No');w.click('four');assert(parseFloat(w.get('tie').textContent)<0);w.set('N',1);eq(w,'tie','—');
w=load('detour-calculator');near(w,'reward',53.333333);near(w,'penalty',14.666667);near(w,'net',38.666667);near(w,'tie',145.454545);w.click('long');near(w,'tie',196.363636);near(w,'net',-8.666667);w.click('invalid');eq(w,'valid','No');w.set('B',0);eq(w,'net','—');
w=load('gate-score');near(w,'raw',262);near(w,'goal',46);near(w,'F',268);near(w,'gate',281.68);near(w,'score',121.733333);near(w,'wrong',116.717333);eq(w,'passes','Yes');w.click('nomargins');near(w,'F',262);near(w,'gate',262);w.set('gf',0);eq(w,'gate','—');
w=load('ranking-calculator');near(w,'ga',119.3);near(w,'gb',299.55);near(w,'sa',114.333333);near(w,'sb',115.5);near(w,'wa',112.163333);near(w,'wb',110.165);eq(w,'correct','B');eq(w,'wrong','A');w.click('nomargin');eq(w,'wrong','B');w.set('t0',300);eq(w,'correct','—');
w=load('epsilon-calculator');eq(w,'sa','165');eq(w,'sb','164.99999999996334');eq(w,'equal','No');eq(w,'tie','Yes');eq(w,'winner','A');eq(w,'reverse','A');assert(parseFloat(w.get('gap').textContent)>0);w.click('literal');near(w,'sa',180);w.click('strict');eq(w,'tie','No');w.set('a',10);eq(w,'sa','—');
w=load('epsilon-chain');eq(w,'forward','C');eq(w,'reverse','A');eq(w,'global','B');w.click('wide');eq(w,'global','C');w.click('strict');eq(w,'global','A');w.set('eps',-1);eq(w,'global','—');
w=load('home-calculator');near(w,'score',16.666667);w.click('empty');near(w,'score',66.666667);w.click('late');near(w,'F',313);near(w,'gate',319.69);eq(w,'status','Infeasible goal fallback');eq(w,'score','No valid score');w.set('gf',0);eq(w,'score','—');
w=load('w4-ledger');near(w,'old',314.7);near(w,'clock',302.7);near(w,'clockSlack',-2.7);near(w,'newRaw',288.22);near(w,'F',280);near(w,'new',294.4);near(w,'actualS',87.313333);near(w,'expect',117.333333);near(w,'diff',30.02);near(w,'spare',74.2);near(w,'separate',62.2);w.click('noFactor');near(w,'new',288.22);w.set('goal',300);eq(w,'new','—');
w=load('edge-calculator');near(w,'margin',.04);near(w,'bound',.084);near(w,'radial',.084);eq(w,'worst','Yes');w.click('good');near(w,'radial',.08);w.click('bad');near(w,'radial',.11);eq(w,'case','No');w.click('inward');near(w,'radial',.01);eq(w,'case','Yes');eq(w,'worst','No');w.set('angle',181);eq(w,'radial','—');
w=load('matrix-solver');eq(w,'scoreRoute','S → 1 → 2 → G');near(w,'score',36);near(w,'finish',240);eq(w,'match','Yes');eq(w,'orders',16);w.click('zero');near(w,'score',70);w.click('chain');eq(w,'scoreRoute','S → 1 → 2 → 3 → 4 → 5 → 6 → G');eq(w,'countRoute','S → 1 → 2 → 3 → 4 → 5 → 6 → 7 → G');near(w,'finish',60);near(w,'countFinish',280);near(w,'score',126);near(w,'countScore',117.333333);near(w,'difference',8.666667);eq(w,'match','Yes');eq(w,'orders',13700);w.click('empty');near(w,'score',66.666667);w.click('blocked');eq(w,'status','Infeasible fallback to G');eq(w,'score','No valid score');eq(w,'match','Yes');w.click('late');near(w,'finish',313);eq(w,'status','Infeasible fallback to G');w.set('matrix','x');eq(w,'score','—');
let seed=54;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
function independent(c,L,pad,gf,res,t0,mode){if(mode==='count')gf=1;let qbest=null,bt=Infinity,bs=null,n=c.length-2,g=n+1,total=0;
 const edge=(i,j)=>c[i][j]===null?Infinity:c[i][j];
 function visit(q,left){total++;let t=t0,i=0,pass=true;for(const j of q){if(t+pad*edge(i,j)+pad*gf*edge(j,g)+res>L){pass=false;break}t+=edge(i,j);i=j;}if(pass){let f=t+gf*edge(i,g);if(Number.isFinite(f)&&f<=L&&(mode==='count'&&q.length>0||t0+pad*(f-t0)+res<=L)){
 let s=(10*(q.length+1)+(q.length===n?30:0))*(2-f/300);
 if(qbest===null||(mode==='count'?(q.length>qbest.length||q.length===qbest.length&&f<bt):s>bs+1e-9||Math.abs(s-bs)<=1e-9&&f<bt)){qbest=q.slice();bt=f;bs=s;}
 }}for(const j of left)visit(q.concat(j),left.filter(k=>k!==j));}
 visit([],Array.from({length:n},(_,i)=>i+1));return {q:qbest,finish:bt,score:bs,total};
}
for(let k=0;k<160;k++){let n=2+Math.floor(rng()*6),c=Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?0:k%3===0&&rng()<.25?null:Math.floor(rng()*106)));if(k%3===1)for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)c[j][i]=c[i][j];
 const p=[1,1.03,1.05,1.15][Math.floor(rng()*4)],gf=[1,1.15,1.2][Math.floor(rng()*3)],r=Math.floor(rng()*20),t0=Math.floor(rng()*45),L=40+Math.floor(rng()*261);
 for(const [id,v] of Object.entries({p,gf,r,t0,L}))w.set(id,v);
 w.set('matrix',JSON.stringify(c));eq(w,'match','Yes');
 for(const mode of ['score','count']){let o=independent(c,L,p,gf,r,t0,mode),status=mode==='score'?'status':'countStatus',fin=mode==='score'?'finish':'countFinish',s=mode==='score'?'score':'countScore',route=mode==='score'?'scoreRoute':'countRoute';
 eq(w,'orders',o.total);if(o.q===null)eq(w,status,'Infeasible fallback to G');else {near(w,fin,o.finish);near(w,s,o.score);eq(w,status,'Model-feasible');let q=w.get(route).textContent.split(' → ').slice(1,-1).map(Number),t=t0,i=0,last=n-1,eg=mode==='count'?1:gf;assert.equal(q.length,new Set(q).size);for(let j of q){assert(c[i][j]!==null&&c[j][last]!==null);assert(t+p*(c[i][j]+eg*c[j][last])+r<=L+1e-8);t+=c[i][j];i=j;}assert(c[i][last]!==null);let finish=t+eg*c[i][last];assert(Math.abs(finish-o.finish)<1e-7);if(mode==='score'||!q.length)assert(t0+p*(finish-t0)+r<=L+1e-8);}
 }
}
for(const c of 'abcdefg')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,14);
console.log('PASS: 15 calculators, presets, invalid inputs, 160 seeded matrices × 2 objectives with independent subset/order oracle and route verification, seven lab disclosures and 14 quiz disclosures (simulated DOM).');
