const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const dir=path.join(__dirname,'../docs/source/_static/interactive/module-5.3');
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
let w=load('score-calculator');near(w,'score',36);near(w,'extra',48);eq(w,'bonus',0);w.click('all');near(w,'score',84);eq(w,'bonus',30);w.set('k',4);eq(w,'score','—');
w=load('count-calculator');eq(w,'subsets','2,048');eq(w,'states','11,264');eq(w,'trans','56,320');eq(w,'cells','22,528');eq(w,'one','78,848');eq(w,'repeat','3,464,208');near(w,'ratio',43.935268);eq(w,'scale','9,959,598');near(w,'scaleRatio',40.190785);w.click('n3');eq(w,'one','36');w.set('n',3.5);eq(w,'one','—');
w=load('gate-calculator');near(w,'sum',280.5025);near(w,'adjust',51.75);near(w,'slack',19.4975);eq(w,'pass','Yes');w.click('reject');near(w,'sum',306.25);eq(w,'pass','No');w.set('gf',0);eq(w,'sum','—');
w=load('padding-calculator');near(w,'right',314.7);near(w,'wrong',315.3);near(w,'delta',.6);w.click('new');near(w,'right',288.22);eq(w,'fits','Yes');w.set('p',.9);eq(w,'right','—');
w=load('relax-calculator');near(w,'gate',312.5);eq(w,'insert','No');eq(w,'new','Absent');w.click('pair');near(w,'gate',254);near(w,'new',180);w.click('dom');eq(w,'insert','No');near(w,'new',170);w.set('old',-.5);eq(w,'new','—');
w=load('stage-calculator');near(w,'A',295.25);near(w,'B',305.25);near(w,'difference',10);eq(w,'aok','Yes');eq(w,'bok','No');w.click('offset');near(w,'B',303.25);near(w,'difference',8);w.click('equal');near(w,'A',291);near(w,'B',291);w.set('prev',1);eq(w,'B','—');
w=load('notebook-explorer');eq(w,'states',6);eq(w,'attempts',9);eq(w,'reject',6);eq(w,'route','S → 1 → 2 → G');near(w,'finish',240);near(w,'score',36);assert(w.get('chart').innerHTML.includes('<table>'));w.click('zero');near(w,'score',70);w.set('L',0);eq(w,'route','—');
w=load('route-simulator');eq(w,'full','S → 1 → 3 → 2 → G');near(w,'fullt',300);near(w,'planS',36);eq(w,'actual','S → 1 → 3 → G');near(w,'actualT',260);near(w,'actualS',34);near(w,'delta',2);w.click('zero');near(w,'actualS',70);near(w,'planS',70);w.set('p',0);eq(w,'planS','—');
w=load('margin-explorer');w.click('r48');eq(w,'route','S → 1 → 2 → G');near(w,'stage2',300);w.click('r49');eq(w,'route','S → 1 → G');w.click('r133');eq(w,'route','S → G');w.click('r196');eq(w,'result','Infeasible fallback to G');eq(w,'score','No valid score');w.set('r',-1);eq(w,'score','—');
w=load('calibration-calculator');near(w,'factor',1.1845);near(w,'goalonly',57.5);near(w,'combined',59.225);near(w,'short',.775);near(w,'remain',5.225);near(w,'l1',40.2/40.1);w.click('goalonlypreset');near(w,'short',2.5);w.set('l1p',0);eq(w,'l1','—');
w=load('live-calculator');near(w,'plan',270.25);near(w,'live',306.25);near(w,'diff',36);eq(w,'pfit','Yes');eq(w,'lfit','No');w.click('same');near(w,'diff',0);w.set('r',-1);eq(w,'live','—');
w=load('break-calculator');near(w,'bgate',311);near(w,'cgate',269);near(w,'break',260);near(w,'contT',260);eq(w,'cont','C fits from A');w.click('fail');eq(w,'cont','C also fails');w.set('ab',-1);eq(w,'bgate','—');
w=load('w4-calculator');near(w,'old',314.7);near(w,'padall',315.3);near(w,'newraw',288.22);near(w,'fin',280);near(w,'new',294.4);near(w,'spare',74.2);near(w,'actualS',87.313333);near(w,'expected',117.333333);near(w,'counterS',122.466667);w.click('rawonly');near(w,'new',288.22);w.set('goal',300);eq(w,'new','—');
w=load('teaser-calculator');near(w,'sa',93.333333);near(w,'sb',132);near(w,'difference',38.666667);near(w,'tie',345.454545);eq(w,'valid','No');w.set('a',8);eq(w,'sa','—');
w=load('matrix-solver');eq(w,'route','S → 1 → 2 → G');near(w,'finish',240);near(w,'score',36);eq(w,'orders',16);eq(w,'states',6);eq(w,'match','Yes');w.click('zero');near(w,'score',70);eq(w,'match','Yes');w.click('trade');eq(w,'route','S → 1 → G');near(w,'score',38);w.click('tradecount');eq(w,'route','S → 1 → 2 → G');near(w,'score',34);w.click('offset');eq(w,'match','Yes');w.click('empty');near(w,'score',40*(2-7/300));eq(w,'match','Yes');w.click('blocked');eq(w,'status','Infeasible fallback to G');eq(w,'score','No valid score');eq(w,'match','Yes');w.set('matrix','invalid');eq(w,'match','—');
let seed=53;const rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
function independent(c,L,pad,gf,res,t0,mode){if(mode==='count')gf=1;let qbest=null,bt=Infinity,bs=null,n=c.length-2,g=n+1,total=0;
 const edge=(i,j)=>c[i][j]===null?Infinity:c[i][j];
 function visit(q,left){total++;let t=t0,i=0,pass=true;for(const j of q){if(t+pad*edge(i,j)+pad*gf*edge(j,g)+res>L){pass=false;break}t+=edge(i,j);i=j;}if(pass){let f=t+gf*edge(i,g);if(Number.isFinite(f)&&f<=L&&(mode==='count'&&q.length>0||t0+pad*(f-t0)+res<=L)){
 let s=(10*(q.length+1)+(q.length===n?30:0))*(2-f/300);
 if(qbest===null||(mode==='count'?(q.length>qbest.length||q.length===qbest.length&&f<bt):s>bs+1e-9||Math.abs(s-bs)<=1e-9&&f<bt)){qbest=q.slice();bt=f;bs=s;}
 }}for(const j of left)visit(q.concat(j),left.filter(k=>k!==j));}
 visit([],Array.from({length:n},(_,i)=>i+1));return {q:qbest,finish:bt,score:bs,total};
}
for(let k=0;k<180;k++){let n=2+Math.floor(rng()*6),c=Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>i===j?0:k%3===0&&rng()<.25?null:Math.floor(rng()*106)));if(k%3===1)for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)c[j][i]=c[i][j];
 const p=[1,1.03,1.05,1.15][Math.floor(rng()*4)],gf=[1,1.15,1.2][Math.floor(rng()*3)],r=Math.floor(rng()*20),t0=Math.floor(rng()*45),L=40+Math.floor(rng()*261),mode=k%2?'count':'score';
 for(const [id,v] of Object.entries({p,gf,r,t0,L,mode}))w.set(id,v);
 w.set('matrix',JSON.stringify(c));let o=independent(c,L,p,gf,r,t0,mode);eq(w,'orders',o.total);eq(w,'match','Yes');
 if(o.q===null)eq(w,'status','Infeasible fallback to G');else {near(w,'finish',o.finish);near(w,'score',o.score);eq(w,'status','Model-feasible');let q=w.get('route').textContent.split(' → ').slice(1,-1).map(Number),t=t0,i=0,last=n-1,eg=mode==='count'?1:gf;assert.equal(q.length,new Set(q).size);for(let j of q){assert(c[i][j]!==null&&c[j][last]!==null);assert(t+p*(c[i][j]+eg*c[j][last])+r<=L+1e-8);t+=c[i][j];i=j;}assert(c[i][last]!==null);let finish=t+eg*c[i][last];assert(Math.abs(finish-o.finish)<1e-7);if(mode==='score'||!q.length)assert(t0+p*(finish-t0)+r<=L+1e-8);}
}
for(const c of 'abcdefg')assert.equal((fs.readFileSync(path.join(dir,'lab-'+c+'.html'),'utf8').match(/<details>/g)||[]).length,1);
assert.equal((fs.readFileSync(path.join(dir,'checkpoint-quiz.html'),'utf8').match(/<details>/g)||[]).length,14);
console.log('PASS: all 15 calculators, presets, invalid inputs, 180 independent subset/order oracle and parent-route checks, 7 lab disclosures and 14 quiz disclosures (simulated DOM).');
