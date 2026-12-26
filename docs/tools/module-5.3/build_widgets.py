import math
from pathlib import Path
from html import escape
D=Path(__file__).resolve().parents[1]/'docs/source/_static/interactive/module-5.3'
CSS="""*{box-sizing:border-box}html{color-scheme:light dark}body{font:16px/1.52 system-ui,sans-serif;margin:0;color:#192636;background:#fff}main{padding:18px;border:1px solid #cbd5e1;border-radius:14px}h2{font-size:20px;margin:0 0 12px}p{margin:8px 0}label{display:block;font-weight:600;margin:4px 0}input,select{width:100%;padding:8px;border:1px solid #cbd5e1;border-radius:6px;font:inherit;color:inherit;background:transparent}button{font:inherit;font-weight:600;padding:8px 12px;background:#3569d4;color:white;border:0;border-radius:8px;cursor:pointer;margin:4px 4px 4px 0}button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #7fa5ff}.fields,.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0}.metric{background:#f4f7fb;border:1px solid #d6e0ea;border-radius:10px;padding:12px;min-width:0}.metric b{display:block;font-size:21px;line-height:1.3;overflow-wrap:anywhere}.caption{font-size:14px;color:#607080}details{border:1px solid #d6e0ea;border-radius:8px;padding:10px;margin:10px 0}summary{font-weight:600;cursor:pointer}details p{margin:9px 0 0}input:invalid{border-color:#ca4550}svg{width:100%;height:auto;display:block;max-width:620px;margin:auto}#error{color:#b74343;font-weight:600}@media(prefers-color-scheme:dark){body{background:#1c2027;color:#eef1f6}main,details,input,select{border-color:#414954}.metric{background:#282f39;border-color:#414954}.caption{color:#bcc6d1}#error{color:#ff9f9f}}@media(max-width:480px){main{padding:12px}.metric b{font-size:17px}.fields,.grid{gap:7px}}"""
COMMON="""'use strict';const $=id=>document.getElementById(id);const read=id=>Number($(id).value);const put=(id,s)=>{$(id).textContent=s};const fmt=(x,n=2)=>Number(x).toFixed(n);const valid=ids=>ids.every(id=>$(id).value.trim()!==''&&$(id).checkValidity()&&Number.isFinite(read(id)));function bind(ids,fn){ids.forEach(id=>$(id).addEventListener('input',fn));fn()}function clear(ids,msg='Enter valid values within the stated ranges.'){ids.forEach(id=>put(id,'—'));put('error',msg)}function preset(obj,fn){for(const [k,v] of Object.entries(obj))$(k).value=String(v);fn()}function btn(id,fn){$(id).onclick=fn}"""
FIT="""function fit(){try{if(window.frameElement)window.frameElement.style.height=Math.ceil(document.body.getBoundingClientRect().height+8)+'px'}catch(_){}}if(typeof ResizeObserver!=='undefined')new ResizeObserver(fit).observe(document.body);window.addEventListener('load',fit);"""
def write(name,title,body,js=''):
 (D/(name+'.html')).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>{CSS}</style></head><body><main><h2>{escape(title)}</h2>{body}</main><script>{COMMON}{js}{FIT}</script></body></html>')
def num(id,label,val,lo=-1000,hi=1000):
 return f'<div><label for="{id}">{label}</label><input type="number" id="{id}" value="{val}" min="{lo}" max="{hi}" step="any" required></div>'
def fields(*items):return '<div class="fields">'+''.join(items)+'</div>'
def metrics(*pairs):return '<div class="grid">'+''.join(f'<div class="metric"><span class="caption">{label}</span><b id="{id}">—</b></div>' for id,label in pairs)+'</div><p id="error" role="status"></p>'
def select(id,label,opts):return f'<div><label for="{id}">{label}</label><select id="{id}">'+''.join(f'<option value="{v}">{t}</option>' for v,t in opts)+'</select></div>'
def buttons(*pairs):return '<p>'+''.join(f'<button id="{i}" type="button">{escape(t)}</button>' for i,t in pairs)+'</p>'
def note(t):return f'<p class="caption">{escape(t)}</p>'
def reveal(q,a):return '<details><summary>'+escape(q)+'</summary><p>'+escape(a)+'</p></details>'
def lab(name,title,question,answer):
 write(name,title,'<p>'+escape(question)+'</p>'+reveal('Show worked solution',answer))
COMMON += """const deg=x=>x*180/Math.PI;const rad=x=>x*Math.PI/180;const vec=(x,n=4)=>x.map(v=>fmt(Math.abs(v)<.5*10**(-n)?0:v,n)).join(', ');const safe=(ids,out)=>{if(!valid(ids)){clear(out);return false}put('error','');return true};"""
def calc(name,title,inputs,outs,code,presets=(),caption='',graph=False):
 ids=[x[0] for x in inputs];out=[x[0] for x in outs]
 import json
 js='const ids='+json.dumps(ids)+',out='+json.dumps(out)+';function update(){if(!safe(ids,out)){if($("chart"))$("chart").innerHTML="";return;}'+code+'}bind(ids,update);'
 for key,label,values in presets:js+="btn("+json.dumps(key)+",()=>preset("+json.dumps(values)+",update));"
 write(name,title,fields(*(num(*x) for x in inputs))+buttons(*[(p[0],p[1]) for p in presets])+metrics(*outs)+('<div id="chart"></div>' if graph else "")+note(caption),js)
COMMON += """
const yn=x=>x?'Yes':'No', integer=(...a)=>a.every(Number.isInteger), f=x=>Number.isFinite(x)?fmt(x,6):'∞', pscore=(k,n,t)=>Number.isFinite(t)&&t>=0&&t<=300?(10*(k+1)+(k===n?30:0))*(2-t/300):null;
const C0=[[0,80,140,120,100],[80,0,100,90,80],[140,100,0,70,60],[120,90,70,0,90],[100,80,60,90,0]];
const CS=[[0,10,null,null,40],[null,0,200,null,20],[null,null,0,null,50],[null,null,null,0,null],[null,null,null,null,0]];
const params=(limit=300,pad=1.05,gf=1,reserve=6,t0=0,mode='score')=>({limit,pad,gf:mode==='count'?1:gf,reserve,t0,mode});
const gate=(t,c,i,j,p)=>t+p.pad*(c[i][j]+p.gf*c[j][c.length-1])+p.reserve;
const whole=(t,p)=>p.t0+p.pad*(t-p.t0)+p.reserve;
const arr=c=>c.map(r=>r.map(x=>x===null?Infinity:x));
const route=q=>q?['S',...q,'G'].join(' → '):'No finite full route';
const bin=(m,n)=>m.toString(2).padStart(n,'0'), pop=m=>m.toString(2).split('1').length-1;
function better(k,t,bk,bt,n,p){
 if(p.mode==='count')return k>bk||k===bk&&t<bt;
 const a=pscore(k,n,t),b=pscore(bk,n,bt);
 return a>b+1e-9||Math.abs(a-b)<=1e-9&&t<bt;
}
function solve(c,p){
 let n=c.length-2,g=n+1,b=new Map(),attempts=0,rejected=0,updates=0;
 for(let k=0;k<n;k++){if(gate(p.t0,c,0,k+1,p)<=p.limit)b.set((1<<k)+':'+k,[p.t0+c[0][k+1],-1]);else rejected++}
 for(let m=1;m<1<<n;m++)for(let l=0;l<n;l++){let e=b.get(m+':'+l);if(!e)continue;
  for(let k=0;k<n;k++){if(m&(1<<k))continue;attempts++;if(gate(e[0],c,l+1,k+1,p)>p.limit){rejected++;continue}let key=(m|1<<k)+':'+k,v=e[0]+c[l+1][k+1];if(!b.has(key)||v<b.get(key)[0]){b.set(key,[v,l]);updates++}}}
 let t=p.t0+p.gf*c[0][g],ok=whole(t,p)<=p.limit,k=0,last=-1,mask=0;
 for(let [key,e] of b){let [m,l]=key.split(':').map(Number),v=e[0]+p.gf*c[l+1][g],cnt=pop(m);if(!Number.isFinite(v)||v>p.limit||p.mode==='score'&&whole(v,p)>p.limit)continue;
 if(!ok||better(cnt,v,k,t,n,p)){ok=true;t=v;k=cnt;last=l;mask=m}}
 let q=[],m=mask,l=last;while(l>=0){q.push(l+1);let prev=b.get(m+':'+l)[1];m^=1<<l;l=prev}q.reverse();
 return {q,t,ok,score:ok?pscore(k,n,t):null,b,attempts,rejected,updates,n};
}
function enumAll(c,p){
 let n=c.length-2,g=n+1,ans=null,f=Infinity,sc=null,tried=0;
 function rec(q,left){
  tried++;let t=p.t0,i=0,valid=true;
  for(let j of q){
   if(t+p.pad*c[i][j]+p.pad*p.gf*c[j][g]+p.reserve>p.limit){valid=false;break}
   t+=c[i][j];i=j;
  }
  if(valid){let v=t+p.gf*c[i][g];if(Number.isFinite(v)&&v<=p.limit&&((q.length>0&&p.mode==='count')||p.t0+p.pad*(v-p.t0)+p.reserve<=p.limit)){
   let val=(10*(q.length+1)+(q.length===n?30:0))*(2-v/300);
   if(ans===null||(p.mode==='count'?(q.length>ans.length||q.length===ans.length&&v<f):(val>sc+1e-9||Math.abs(val-sc)<=1e-9&&v<f))){ans=q.slice();f=v;sc=val;}
  }}
  for(let j of left)rec([...q,j],left.filter(k=>k!==j));
 }
 rec([],Array.from({length:n},(_,i)=>i+1));
 return {q:ans,t:ans===null?p.t0+p.gf*c[0][g]:f,score:sc,ok:ans!==null,tried};
}
function full(c){
 let n=c.length-2,g=n+1,best=Infinity,qbest=null;
 function rec(q,left,i,t){if(!left.length){let v=t+c[i][g];if(v<best){best=v;qbest=q.slice()}return}for(let j of left)rec([...q,j],left.filter(k=>k!==j),j,t+c[i][j])}
 rec([],Array.from({length:n},(_,i)=>i+1),0,0);return {q:qbest,t:best};
}
function live(c,q,p,policy='break'){
 let g=c.length-1,t=p.t0,i=0,rows=[],v=[];
 for(let j of q){let x=gate(t,c,i,j,p),pass=x<=p.limit;rows.push([i===0?'S':i,j,t,x,pass]);if(!pass){if(policy==='break')break;continue}v.push(j);t+=c[i][j];i=j}
 let fin=t+c[i][g],ok=Number.isFinite(fin)&&fin<=p.limit;
 return {q:v,t:fin,ok,score:ok?pscore(v.length,g-1,fin):null,rows};
}
const fact=n=>{let a=1n;for(let i=1;i<=n;i++)a*=BigInt(i);return a};
const choose=(n,k)=>Number(fact(n)/fact(k)/fact(n-k)), proxy=n=>n*2**n+(n>=2?n*(n-1)*2**(n-2):0);
const stat=(z)=>z.ok?'Model-feasible':'Infeasible fallback to G';
function table(headers,rows){return '<div class="scroll"><table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function dpTable(z){return table(['Mask','Last','Prefix','Parent'],Array.from(z.b.entries()).sort((a,b)=>Number(a[0].split(':')[0])-Number(b[0].split(':')[0])||Number(a[0].split(':')[1])-Number(b[0].split(':')[1])).map(([key,e])=>{let [m,l]=key.split(':').map(Number);return [bin(m,z.n),l+1,fmt(e[0],3),e[1]<0?'S':e[1]+1]}))}
"""
CSS += "table{width:100%;border-collapse:collapse;font-size:14px;margin:10px 0}th,td{border:1px solid #94a3b8;padding:7px;text-align:right}th{font-weight:700}textarea{width:100%;min-height:165px;resize:vertical;font:14px/1.45 monospace;color:inherit;background:transparent;border:1px solid #94a3b8;border-radius:7px;padding:8px}.scroll{overflow:auto}"
calc('score-calculator','Explore the checkpoint completion cliff',[
 ('n','Required ordinary stops',3,0,25),('k','Ordinary stops visited',2,0,25),('t','Finish time (s)',240,0,300)],
 [('total','Scored checkpoints incl. goal'),('bonus','Completion bonus'),('base','Base points'),('mult','Time multiplier'),('score','Modeled score'),('extra','Score if adding one stop at same finish')],
 "let n=read('n'),k=read('k'),t=read('t');if(!integer(n,k)||k>n)return clear(out,'Use integer counts with k≤n.');put('total',k+1);put('bonus',k===n?30:0);put('base',10*(k+1)+(k===n?30:0));put('mult',fmt(2-t/300,6));put('score',f(pscore(k,n,t)));put('extra',k<n?f(pscore(k+1,n,t)-pscore(k,n,t)):'All visited');",
 [('partial','Two ordinary + goal',{'n':3,'k':2,'t':240}),('all','Complete at same time',{'k':3}),('early','One ordinary + goal early',{'n':3,'k':1,'t':30})],
 'Assume all scored checkpoints Lv3 including goal, and valid finish ≤300. Fixed-time difference is not the cross-route score loss.')
calc('count-calculator','Compare one pass with repeated subsets',[
 ('n','Ordinary stops',11,1,25)],
 [('subsets','Subsets incl. empty'),('states','Valid states'),('trans','Valid transitions'),('cells','Dense cells / table'),('one','One-pass proxy'),('repeat','Repeated subset proxy'),('ratio','Consistent proxy ratio'),('scale','Repeated loose scale'),('scaleRatio','Consistent loose-scale ratio')],
 "let n=read('n');if(!integer(n))return clear(out,'Use integer n.');let v=proxy(n),rep=0,sc=0;for(let k=0;k<=n;k++){rep+=choose(n,k)*proxy(k);sc+=choose(n,k)*k*k*2**k}for(let [id,x] of Object.entries({subsets:2**n,states:n*2**(n-1),trans:n<2?0:n*(n-1)*2**(n-2),cells:n*2**n,one:v,repeat:rep,scale:sc}))put(id,x.toLocaleString('en-US'));put('ratio',fmt(rep/v,6));put('scaleRatio',fmt(sc/(n*n*2**n),6));",
 [(f'n{n}',f'n={n}',{'n':n}) for n in [3,7,11,15,20]],
 'Full finite input; proxy counts dense cells plus valid transitions. Never divide different operation definitions or infer measured CPU time.')
ginputs=[('t','Elapsed or modeled prefix (s)',180,0,10000),('next','Next leg (s)',40,0,10000),('home','Raw direct goal leg (s)',45,0,10000),('p','Future padding',1.03,1,10),('gf','Goal factor',1.15,1,10),('r','Reserve (s)',6,0,10000),('lim','Time limit (s)',300,.001,300)]
calc('gate-calculator','Compute the next-leg plus return gate',ginputs,
 [('adjust','Adjusted home'),('future','Predicted future'),('padded','Padded future'),('sum','Gate total'),('slack','Limit minus gate'),('pass','Departure allowed by model?')],
 "let h=read('gf')*read('home'),fut=read('next')+h,pa=read('p')*fut,v=read('t')+pa+read('r');put('adjust',f(h));put('future',f(fut));put('padded',f(pa));put('sum',f(v));put('slack',f(read('lim')-v));put('pass',yn(v<=read('lim')));",
 [('worked','Worked gate',dict(t=180,next=40,home=45,p=1.03,gf=1.15,r=6,lim=300)),('reject','Disturbance gate',dict(t=190,next=60,home=45,p=1.05,gf=1,r=6,lim=300))],
 'The estimate is not a guarantee of reaching the real goal.')
calc('padding-calculator','Pad the future, not the pre-plan elapsed',[
 ('t','Pre-plan elapsed (s)',12,0,300),('future','Raw future estimate (s)',274,0,10000),('p','Padding',1.05,1,10),('r','Reserve',15,0,1000),('L','Limit',300,.001,300)],
 [('right','Correct gate'),('wrong','Pad everything'),('delta','Extra inflation on past'),('fits','Correct gate fits?')],
 "let a=read('t'),b=read('future'),p=read('p'),r=read('r'),x=a+p*b+r,y=p*(a+b)+r;put('right',f(x));put('wrong',f(y));put('delta',f(y-x));put('fits',yn(x<=read('L')));",
 [('old','W4 old',{'t':12,'future':274,'p':1.05,'r':15,'L':300}),('new','Revised raw future',{'t':0,'future':274,'p':1.03,'r':6,'L':300})],
 'During planning the stored prefix is modeled, not a measurement.')
calc('relax-calculator','Try one gated DP transition',[
 ('t','Existing raw prefix (s)',170,0,10000),('edge','Next leg',70,0,10000),('home','Raw goal leg after next',60,0,10000),('pad','Pad',1.05,1,10),('gf','Goal factor',1,1,10),('r','Reserve',6,0,1000),('L','Limit',300,.001,300),('old','Existing same-state time (-1 = absent)',-1,-1,10000)],
 [('gate','Gate'),('candidate','New raw prefix'),('insert','Insert/update?'),('new','Stored time'),('slack','Gate slack')],
 "let t=read('t'),v=t+read('edge'),g=t+read('pad')*(read('edge')+read('gf')*read('home'))+read('r'),old=read('old');if(old<0&&old!==-1)return clear(out,'Use -1 or nonnegative incumbent.');let pass=g<=read('L'),im=pass&&(old===-1||v<old);put('gate',f(g));put('candidate',f(v));put('insert',yn(im));put('new',im?f(v):old===-1?'Absent':f(old));put('slack',f(read('L')-g));",
 [('reject','Triple rejected',{'t':170,'edge':70,'home':60,'old':-1}),('pair','Pair accepted',{'t':80,'edge':100,'home':60,'old':-1}),('dom','Better incumbent',{'t':80,'edge':100,'home':60,'old':170})],
 'Only compare candidates of an identical (mask,last) state. Never store gate total as raw elapsed.')
calc('stage-calculator','Compare final Stage 1 with whole-plan Stage 2',[
 ('t0','Planning began at',0,0,300),('prev','Prefix before final ordinary stop',200,0,10000),('S','Final next + adjusted goal',85,0,10000),('pad','Pad',1.05,1,10),('r','Reserve',6,0,1000),('L','Limit',300,.001,300)],
 [('fin','Expected finish'),('A','Stage 1'),('B','Stage 2'),('difference','Difference (pad−1)(prev−t0)'),('aok','Stage 1 fits?'),('bok','Stage 2 fits?')],
 "let a=read('t0'),t=read('prev'),s=read('S'),p=read('pad'),r=read('r');if(t<a)return clear(out,'Prefix cannot precede planning start.');let fin=t+s,A=t+p*s+r,B=a+p*(fin-a)+r;put('fin',f(fin));put('A',f(A));put('B',f(B));put('difference',f(B-A));put('aok',yn(A<=read('L')));put('bok',yn(B<=read('L')));",
 [('source','Zero startup',{'t0':0,'prev':200,'S':85,'pad':1.05,'r':6}),('offset','Nonzero start',{'t0':40}),('equal','Pad = 1',{'pad':1})],
 'Extra Stage 2 margin is on modeled remaining prefix after planning start.')
params_fields=[('p','Pad',1.05,1,10),('gf','Goal factor (score mode)',1,1,10),('r','Reserve (s)',6,0,1000),('t0','Planning start elapsed (s)',0,0,300),('L','Time limit (s)',300,.001,300)]
pcall="params(read('L'),read('p'),read('gf'),read('r'),read('t0'))"
calc('notebook-explorer','Recompute the pruned three-stop DP table',params_fields,
 [('states','Reachable nonempty states'),('attempts','Forward attempts'),('reject','Rejected incl. singleton attempts'),('route','Score choice'),('finish','Expected finish'),('score','Valid modeled score')],
 f"let p={pcall},z=solve(C0,p);put('states',z.b.size);put('attempts',z.attempts);put('reject',z.rejected);put('route',route(z.q));put('finish',f(z.t));put('score',z.ok?f(z.score):'Infeasible fallback');$('chart').innerHTML=dpTable(z);",
 [('source','Boundary course',dict(p=1.05,gf=1,r=6,t0=0,L=300)),('tight','Tight deadline',dict(L=220)),('zero','No margin',dict(p=1,r=0,L=300))],
 'Parent column uses displayed one-based IDs. No row for empty subset; it is evaluated separately.',True)
calc('route-simulator','Compare planned choice and full order with live gate',params_fields,
 [('full','Unbudgeted best full route'),('fullt','Unbudgeted raw finish (incl. t0)'),('planned','Score planner route'),('planT','Expected adjusted finish'),('actual','Full route as enforced'),('actualT','Raw enforced finish'),('actualS','Modeled live score'),('planS','Modeled planned score'),('delta','Planned score minus enforced score')],
 f"let p={pcall},u=full(C0),z=solve(C0,p),v=live(C0,u.q,p,'break');put('full',route(u.q));put('fullt',f(u.t+p.t0));put('planned',route(z.q));put('planT',f(z.t));put('planS',z.ok?f(z.score):'Infeasible fallback');put('actual',route(v.q));put('actualT',f(v.t));put('actualS',v.ok?f(v.score):'Outside limit');put('delta',z.ok&&v.ok?f(z.score-v.score):'Not comparable');$('chart').innerHTML=table(['From','Candidate','Raw prefix','Gate','Pass?'],v.rows.map(x=>[x[0],x[1],f(x[2]),f(x[3]),yn(x[4])]));",
 [('source','Boundary',dict(p=1.05,gf=1,r=6,t0=0,L=300)),('zero','No margin',dict(p=1,r=0,gf=1,t0=0,L=300)),('shift','12 s already elapsed',dict(t0=12))],
 'Static costs as both predictions and realized raw times. Planned score uses gf; live toy arrival uses raw goal time. Neither is flight evidence.',True)
calc('margin-explorer','Find the selected route at different reserves',params_fields,
 [('route','Score choice'),('finish','Expected adjusted finish'),('stage2','Whole-plan gate'),('result','Modeled status'),('score','Valid score'),('states','Reachable states')],
 f"let p={pcall},z=solve(C0,p);put('route',route(z.q));put('finish',f(z.t));put('stage2',f(whole(z.t,p)));put('result',stat(z));put('score',z.ok?f(z.score):'No valid score');put('states',z.b.size);",
 [('r6','Reserve 6',dict(p=1.05,gf=1,r=6,t0=0,L=300)),('r48','Threshold 48',dict(r=48)),('r49','Just past threshold 49',dict(r=49)),('r133','Past singleton threshold',dict(r=133)),('r196','No model-feasible route',dict(r=196))],
 'Reserve changes decisions, not physical waiting. Change one parameter at a time to see why.')
calc('calibration-calculator','Compare goal factors and sample error',[
 ('goal','Raw goal prediction (s)',50,0,10000),('pad','General pad',1.03,1,10),('gf','Goal factor',1.15,1,10),('obs','Observed/model ratio',1.2,.001,10),('r','Reserve (s)',6,0,1000),('l1p','L1 planned (s)',40.1,.001,10000),('l1a','L1 actual (s)',40.2,0,10000)],
 [('factor','Combined factor'),('goalonly','Adjusted goal only'),('combined','Padded adjusted goal'),('observed','At given observed ratio'),('short','Positive remaining shortfall'),('remain','Reserve after this shortfall only'),('l1','L1 actual / plan')],
 "let g=read('goal'),gf=read('gf'),p=read('pad'),v=g*read('obs'),x=p*gf*g,short=Math.max(0,v-x);put('factor',f(p*gf));put('goalonly',f(g*gf));put('combined',f(x));put('observed',f(v));put('short',f(short));put('remain',f(read('r')-short));put('l1',f(read('l1a')/read('l1p')));",
 [('source','Source example',dict(goal=50,pad=1.03,gf=1.15,obs=1.2,r=6,l1p=40.1,l1a=40.2)),('goalonlypreset','Goal factor alone',dict(pad=1))],
 'Source observations are few; remaining reserve has other obligations. No calibrated confidence interval or safety guarantee.')
calc('live-calculator','Recompute after changed elapsed time and position',[
 ('tp','Planned elapsed',175,0,10000),('np','Planned next leg',40,0,10000),('hp','Planned raw home',45,0,10000),('tl','Measured elapsed',190,0,10000),('nl','Re-estimated next leg',60,0,10000),('hl','Re-estimated raw home',45,0,10000),('pad','Live/planned pad',1.05,1,10),('gf','Live/planned goal factor',1,1,10),('r','Reserve',6,0,1000),('L','Limit',300,.001,300)],
 [('plan','Planned gate'),('live','Recomputed gate'),('diff','Gate change'),('pfit','Plan passes?'),('lfit','Live passes?')],
 "let p=read('pad'),gf=read('gf'),r=read('r'),a=read('tp')+p*(read('np')+gf*read('hp'))+r,b=read('tl')+p*(read('nl')+gf*read('hl'))+r;put('plan',f(a));put('live',f(b));put('diff',f(b-a));put('pfit',yn(a<=read('L')));put('lfit',yn(b<=read('L')));",
 [('dist','Disturbance example',dict(tp=175,np=40,hp=45,tl=190,nl=60,hl=45,pad=1.05,gf=1,r=6,L=300)),('same','No difference',dict(tl=175,nl=40)),('jaxa','Change both modeled rule factors',dict(pad=1.03,gf=1.15))],
 'Illustrates same rule shape using changed inputs. After real hand-back, re-estimate legs using new controller model.')
calc('break-calculator','What if a later checkpoint could fit?',[
 ('t','Elapsed at A',200,0,10000),('ab','A→B',55,0,10000),('bg','B→G',45,0,10000),('ac','A→C',20,0,10000),('cg','C→G',40,0,10000),('ag','A→G',60,0,10000),('pad','Pad',1.05,1,10),('gf','Goal factor',1,1,10),('r','Reserve',6,0,1000),('L','Limit',300,.001,300)],
 [('bgate','Gate for B'),('cgate','Gate for C from A'),('break','Break if B fails: raw home finish'),('cont','Continue if B fails: modeled decision'),('contT','Raw finish from this toy branch')],
 "let t=read('t'),p=read('pad'),g=read('gf'),r=read('r'),B=t+p*(read('ab')+g*read('bg'))+r,C=t+p*(read('ac')+g*read('cg'))+r,L=read('L');put('bgate',f(B));put('cgate',f(C));put('break',B>L?f(t+read('ag')):'B passes; not this case');put('cont',B<=L?'B passes; not this case':C<=L?'C fits from A':'C also fails');put('contT',B<=L?'Not applicable':f(t+(C<=L?read('ac')+read('cg'):read('ag'))));",
 [('source','Later stop fits',dict(t=200,ab=55,bg=45,ac=20,cg=40,ag=60,pad=1.05,gf=1,r=6,L=300)),('fail','Later stop too expensive',dict(ac=60))],
 'A later stop passing the model is not proof of acceptable real risk. No actual robot commands.')
calc('w4-calculator','Reconstruct old and revised W4 ledgers',[
 ('startup','Old startup offset',12,0,300),('raw','Raw remaining estimate',274,0,10000),('goal','Raw goal portion',40,0,10000),('oldp','Old pad',1.05,1,10),('oldr','Old reserve',15,0,1000),('newp','New pad',1.03,1,10),('newgf','New goal factor',1.15,1,10),('newr','New reserve',6,0,1000),('actual','Reported actual finish',225.8,0,300),('counter','Counterfactual all-eight finish',266,0,300)],
 [('old','Old gate'),('padall','Old pad everything'),('newraw','New raw-only gate'),('fin','New adjusted F'),('new','New gate with gf'),('fits','New whole-plan gate fits?'),('spare','300 minus reported finish'),('actualS','7-checkpoint modeled score'),('expected','All-8 adjusted replay score'),('counterS','Counterfactual all-8 score')],
 "let st=read('startup'),raw=read('raw'),g=read('goal'),op=read('oldp'),orr=read('oldr'),np=read('newp'),gf=read('newgf'),nr=read('newr'),a=read('actual');if(g>raw)return clear(out,'Raw goal portion cannot exceed total.');let F=raw+(gf-1)*g,v=np*F+nr;put('old',f(st+op*raw+orr));put('padall',f(op*(st+raw)+orr));put('newraw',f(np*raw+nr));put('fin',f(F));put('new',f(v));put('fits',yn(v<=300));put('spare',f(300-a));put('actualS',f(pscore(6,7,a)));put('expected',F<=300?f(pscore(7,7,F)):'Outside modeled domain');put('counterS',f(pscore(7,7,read('counter'))));",
 [('source','Reported/example inputs',dict(startup=12,raw=274,goal=40,oldp=1.05,oldr=15,newp=1.03,newgf=1.15,newr=6,actual=225.8,counter=266)),('rawonly','No extra goal factor',dict(newgf=1))],
 '274 and 40 s are rounded source/illustrative inputs. No raw log verification. 62 s reported spare likely uses a different clock; check timestamps.')
calc('teaser-calculator','Compare partial and complete score',[
 ('a','A scored checkpoints incl. goal',7,1,24),('b','B all scored checkpoints incl. goal',8,2,25),('ta','A finish',200,0,300),('tb','B finish',240,0,300)],
 [('sa','A modeled score'),('sb','B modeled score'),('difference','B minus A'),('winner','Higher score'),('tie','Hypothetical B tie finish'),('valid','Tie within 300 s?')],
 "let a=read('a'),b=read('b'),ta=read('ta'),tb=read('tb');if(!integer(a,b)||a>=b)return clear(out,'A must be partial, B complete; use integer counts.');let A=10*a*(2-ta/300),B=(10*b+30)*(2-tb/300),tie=300*(2-A/(10*b+30));put('sa',f(A));put('sb',f(B));put('difference',f(B-A));put('winner',A===B?'Tie':A>B?'A':'B');put('tie',f(tie));put('valid',yn(tie>=0&&tie<=300));",
 [('source','Next module teaser',dict(a=7,b=8,ta=200,tb=240)),('early','Earlier incomplete A',dict(ta=0))],
 'Tie outside valid finish domain is a mathematical extrapolation, not a permissible finish.')
# Editable matrix is bounded to seven ordinary stops to keep brute-force oracle quick.
import json
name='matrix-solver';title='Editable subset planner — score versus count'
body='<label for="matrix">Square JSON: S, ordinary 1..n, G (2–9 nodes)</label><textarea id="matrix" spellcheck="false">'+json.dumps([[0,80,140,120,100],[80,0,100,90,80],[140,100,0,70,60],[120,90,70,0,90],[100,80,60,90,0]])+'</textarea>'+fields(*(num(*x) for x in params_fields),select('mode','Objective',[('score','Score + Stage 2'),('count','Count, then finish (gf=1)')]))+buttons(('boundary','Boundary course'),('zero','Boundary without margins'),('trade','Count vs score'),('tradecount','Same matrix count first'),('offset','Nonzero start'),('blocked','Unavailable goal'),('empty','No ordinary stops'))+metrics(('route','DP route (or fallback)'),('status','Feasibility status'),('finish','Modeled finish'),('score','Valid modeled score'),('count','Ordinary count'),('states','Reachable DP states'),('attempts','Forward attempts'),('reject','Rejected incl. singleton'),('oracle','Oracle finish'),('oracleScore','Oracle score'),('match','DP and exhaustive oracle agree?'),('orders','Subset-order sequences tried'),('full','Unconstrained full order'),('fullt','Unconstrained raw finish'))+'<div id="chart"></div>'+note('JSON null is unavailable directed edge. Goal factor forced to 1 for count mode, reflecting source budget planner. Unreachable/over-budget direct goal is explicitly an infeasible fallback if no candidate passes. A valid modeled finish is not a real safety guarantee.')
js="""
const ids=['p','gf','r','t0','L'],out=['route','status','finish','score','count','states','attempts','reject','oracle','oracleScore','match','orders','full','fullt'];
function run(){
 if(!safe(ids,out)){$('chart').innerHTML='';return}
 let x;try{x=JSON.parse($('matrix').value)}catch(_){clear(out,'Invalid JSON');$('chart').innerHTML='';return}
 if(!Array.isArray(x)||x.length<2||x.length>9||!x.every(a=>Array.isArray(a)&&a.length===x.length&&a.every(v=>v===null||typeof v==='number'&&Number.isFinite(v)&&v>=0&&v<=1e9))){clear(out,'Use square 2–9 node JSON matrix, 0..1e9 or null.');$('chart').innerHTML='';return}
 let c=arr(x),p=params(read('L'),read('p'),read('gf'),read('r'),read('t0'),$('mode').value),z=solve(c,p),o=enumAll(c,p),u=full(c);
 put('route',route(z.q));put('status',stat(z));put('finish',f(z.t));put('score',z.ok?f(z.score):'No valid score');put('count',z.q.length);put('states',z.b.size);put('attempts',z.attempts);put('reject',z.rejected);put('oracle',f(o.t));put('oracleScore',o.ok?f(o.score):'No valid score');
 put('match',yn(z.ok===o.ok&&(!z.ok||Math.abs(z.t-o.t)<1e-7&&Math.abs(z.score-o.score)<1e-7&&(p.mode!=='count'||z.q.length===o.q.length))));put('orders',o.tried);put('full',route(u.q));put('fullt',f(u.t+p.t0));$('chart').innerHTML=z.n<=5?dpTable(z):'';
}
function set(x,p=1.05,gf=1,r=6,t0=0,mode='score'){ $('matrix').value=JSON.stringify(x);$('mode').value=mode;preset({p,gf,r,t0,L:300},run) }
for(let id of [...ids,'matrix','mode'])$(id).addEventListener('input',run);
btn('boundary',()=>set(C0));btn('zero',()=>set(C0,1,1,0));btn('trade',()=>set(CS));btn('tradecount',()=>set(CS,1.05,1,6,0,'count'));btn('offset',()=>set(C0,1.03,1.15,6,12));btn('blocked',()=>set([[0,8,null],[8,0,null],[null,null,0]]));btn('empty',()=>set([[0,7],[9,0]]));run();
"""
write(name,title,body,js)
lab('lab-a','Lab A — Boundary course','Fill the notebook, choose a feasible route, compare live rejection and remove margin.',
 'Raw full 1,3,2 = 300. Stage 1 singletons 174,216,226.5. Pairs surviving 1,2 (254), 1,3 (275), 3,2 (262.5). Triple gates 354,312.5,385 all fail. Select 1,2→G at 240, score 36. Full order breaks before 2; 1,3→G 260, score 34. With pad 1 reserve 0, all 3 + G at 300 gives 70 model points; no safety guarantee.')
lab('lab-b','Lab B — W4 ledger','Compare two clock/pad interpretations; use gf=1.15 on illustrative 40 s goal.',
 '12+1.05×274+15=314.7. Pad all 286×1.05+15=315.3. New raw-only 288.22; adjusted F=280, Stage 2 294.4. Score 110×(2−280/300)=117.3333; reported ≈118 rounded. 300−225.8=74.2, or 62.2 subtracting separate 12 startup; verify clocks.')
lab('lab-c','Lab C — Dominance','Show why earlier prefix dominates, and construct a failure case.',
 'Gate left side increases by one per second of t. Earlier feasible entry passes every continuation a later one passes, all future increments fixed. Same count/base and adjusted home, so score nonincreasing in finish. A reward maximizing flight hours, a time window, or a battery/history constraint could invalidate dominance.')
lab('lab-d','Lab D — Stage gap','Compute both stages at t0=40, prev=200, final next+home=85, p=1.05, reserve=6.',
 'F=285, Stage 1=200+1.05×85+6=295.25. Stage 2=40+1.05×(285−40)+6=303.25. Difference 8 = .05×160. At t0=0 difference is 10; p=1 or prev=t0 gives equality.')
lab('lab-e','Lab E — Pruning and oracle','Use the included Python script with --experiments and compare against brute force.',
 'python tools/budget_labs.py --experiments. Boundary has 6/12 reachable states, 9/12 valid unvisited forward attempts, 6 rejected forward attempts. Seeded toy finite/directed/sparse matrices compare all subsets; generated examples are not actual Hard/Very hard routes. Inspect counts and iterate only under authorized simulator conditions.')
lab('lab-f','Lab F — Break vs continue','Use later-stop-fits preset; compare paired synthetic trials.',
 'B gate=311, C gate=269 from A. Break returns raw 260, continue through C raw 260, one extra ordinary stop in toy example. Script reports paired model experiments; no inferred true missed-goal probability. Keep existing risk policy unless independently validated.')
lab('lab-g','Lab G — Counting and objectives','Reproduce consistent proxy ratio and demonstrate why count-first can lose.',
 'n=11: P=78,848. Repeated sum=2×11×3^10+11×10×3^9=3,464,208; ratio 43.935268. Loose scale compared with itself gives 40.190785. Directed example A at 30 scores 38; A,B at 260 scores 34. Count chooses A,B; score chooses A.')
qs=[
 ('Why does one Held–Karp pass cover all subsets?','The states already index all masks and possible last nodes. Select eligible terminal states; empty is separate.'),
 ('Give the consistent n=11 repeated solve ratio.','3,464,208 / 78,848 = 43.9353× under the same proxy, not measured speed.'),
 ('Write the go-home gate.','t + pad × (next + gf × raw goal) + reserve ≤ limit.'),
 ('Why is measured past unpadded?','Already measured elapsed is not uncertain future; offline prefix is raw predicted time. Stage 2 pads entire remaining plan.'),
 ('What dominance assumptions matter?','Same sufficient state, static costs and fixed gate parameters; earlier time feasible whenever later is, and objective nonincreasing in finish.'),
 ('Stage 2 minus Stage 1 at nonzero planning start?','(pad−1)(tprev−t0). Equality when pad=1 or no post-plan-start prefix.'),
 ('Why count k+1 and check k=n?','Goal counts under this model; bonus occurs only if every ordinary stop and goal qualify.'),
 ('Why is FAN_GOAL_FACTOR=1.0 not proof?','Source L1 actual/plan ≈1.002494. One close observation supports policy but cannot establish a universal bound.'),
 ('What is margin’s conditional score cost?','No direct physical wait; may change selected route. Final missing checkpoint costs 40 base only when completing gate at same finish.'),
 ('What do E4 and W4 show?','Reported E4 optimistic mismatch; W4 pessimistic rejection. Actual raw evidence and clock definitions must be verified.'),
 ('Why recompute after hand-back?','Current nav/elapsed and remaining controller affect estimated next and goal legs; old plan may no longer fit.'),
 ('What is the risk of changing break to continue?','Later candidate may fit in model but extra visit/retry uncertainty can threaten goal conditions. Evaluate paired authorized tests; modeled success is not proof.'),
 ('What if direct home fails the margin gate?','No valid model-feasible route may exist. Flag urgent infeasible goal fallback; follow actual hard-stop and abort rules, not a guaranteed score.'),
 ('In the next-module teaser, is the tie valid?','A=93.3333, B=132 at 240. Tie B≈345.4545 s, outside 300 s modeled deadline.')
]
write('checkpoint-quiz','Checkpoint quiz — reveal after answering',''.join(reveal(q,a) for q,a in qs))
print('Generated',len(list(D.glob('*.html'))),'widgets.')
