import math
from pathlib import Path
from html import escape
D=Path(__file__).resolve().parents[1]/'docs/source/_static/interactive/module-5.4'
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
const yn=x=>x?'Yes':'No', integer=(...a)=>a.every(Number.isInteger), f=x=>Number.isFinite(x)?fmt(x,6):'∞', pscore=(k,n,t)=>Number.isFinite(t)&&t>=0&&t<=300?(10*(k+1)+(k===n?30:0))*(1+(300-t)/300):null;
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
COMMON += """
const exact=x=>Number.isFinite(x)?String(x):'∞', base=(m,N)=>10*m+(m===N?30:0);
const validCounts=(N,...ms)=>integer(N,...ms)&&N>=1&&ms.every(m=>m>=1&&m<=N);
const sscore=(m,N,t)=>base(m,N)*(1+(300-t)/300);
const chainCourse=()=>{let c=Array.from({length:9},(_,i)=>Array.from({length:9},(_,j)=>i===j?0:null));for(let i=0;i<6;i++)c[i][i+1]=5;for(let i=0;i<7;i++)c[i][8]=30;c[6][7]=210;c[7][8]=40;return c;};
const pairwise=(a,eps)=>a.reduce((b,x)=>x.score>b.score+eps||Math.abs(x.score-b.score)<=eps&&x.finish<b.finish?x:b);
function globalband(a,eps){let mx=Math.max(...a.map(x=>x.score));return a.filter(x=>mx-x.score<=eps).sort((x,y)=>x.finish-y.finish||x.name.localeCompare(y.name))[0]}
function tieDomain(t){return t<0?'No valid B time beats A':t>300?'B beats A for all valid times':'B wins strictly before tie';}
"""
calc('mission-score','Compute expected mission score',[
 ('n','Required ordinary checkpoints',7,0,25),('k','Passed ordinary checkpoints',6,0,25),('T','Expected finish (s)',200,0,300)],
 [('N','Required total incl. goal'),('m','Passed total incl. goal'),('bonus','Completion bonus'),('base','Base points'),('mult','Time multiplier'),('score','Expected score')],
 "let n=read('n'),k=read('k'),t=read('T');if(!integer(n,k)||k>n)return clear(out,'Use integer counts 0≤k≤n.');let N=n+1,m=k+1;put('N',N);put('m',m);put('bonus',m===N?30:0);put('base',base(m,N));put('mult',f(2-t/300));put('score',f(sscore(m,N,t)));",
 [('partial','7 passed of 8 total',dict(n=7,k=6,T=200)),('complete','All 8 at 240',dict(n=7,k=7,T=240)),('literal','9 total interpretation',dict(n=8,k=8,T=240)),('deadline','Finish at 300',dict(T=300))],
 'Assumes qualifying goal and Lv3 for all passes; valid model finish ≤300.')
calc('cliff-calculator','Explore reward unlocked by an additional pass',[
 ('N','Required total incl. goal',8,1,26),('m','Passed total incl. goal',7,1,26),('T','Same finish (s)',240,0,300)],
 [('base','Current base'),('score','Current score'),('nextbase','Next pass base'),('nextscore','Next pass score'),('delta','Extra score at same time')],
 "let N=read('N'),m=read('m'),t=read('T');if(!validCounts(N,m))return clear(out,'Use valid integer checkpoint totals.');put('base',base(m,N));put('score',f(sscore(m,N,t)));if(m===N){put('nextbase','Complete');put('nextscore','Complete');put('delta','No further pass');}else{put('nextbase',base(m+1,N));put('nextscore',f(sscore(m+1,N,t)));put('delta',f(sscore(m+1,N,t)-sscore(m,N,t)));}",
 [('before','Final missing pass',dict(N=8,m=7,T=240)),('earlier','Earlier missing pass',dict(m=6)),('done','Complete',dict(m=8))],
 'Fixed-time marginal completion value differs from cross-route score difference.')
calc('time-value','Value of saving seconds at fixed base',[
 ('N','Required total',8,1,26),('m','Passed total',8,1,26),('T','Current expected finish',240,0,300),('save','Seconds saved',10,0,300)],
 [('base','Base points'),('slope','Points per second saved'),('before','Before score'),('afterT','New finish'),('after','After score'),('gain','Score gained')],
 "let N=read('N'),m=read('m'),t=read('T'),d=read('save');if(!validCounts(N,m)||d>t)return clear(out,'Use valid counts; saving cannot exceed finish.');let B=base(m,N);put('base',B);put('slope',f(B/300));put('before',f(sscore(m,N,t)));put('afterT',f(t-d));put('after',f(sscore(m,N,t-d)));put('gain',f(B*d/300));",
 [('all','Complete: save 10 s',dict(N=8,m=8,T=240,save=10)),('partial','Partial: save 10 s',dict(m=7))],
 'Same qualified checkpoints, not a guarantee about actual movement.')
compareInputs=[('N','Required total incl. goal',8,1,26),('a','A passed total',7,1,26),('ta','A finish',200,0,300),('b','B passed total',8,1,26),('tb','B finish',240,0,300)]
comparePresets=[('main','Eight total example',dict(N=8,a=7,ta=200,b=8,tb=240)),('literal','Nine total alternative',dict(N=9,a=8,ta=200,b=9,tb=240)),('counter','Fast partial wins',dict(N=8,a=7,ta=60,b=8,tb=280))]
calc('compare-routes','Compare expected score and count',compareInputs,
 [('ba','A base'),('bb','B base'),('sa','A score'),('sb','B score'),('delta','B − A'),('scorepick','Score choice'),('countpick','Count-first choice')],
 "let N=read('N'),a=read('a'),b=read('b'),ta=read('ta'),tb=read('tb');if(!validCounts(N,a,b))return clear(out,'Use integer counts no greater than N.');let A=sscore(a,N,ta),B=sscore(b,N,tb);put('ba',base(a,N));put('bb',base(b,N));put('sa',f(A));put('sb',f(B));put('delta',f(B-A));put('scorepick',A>B?'A':B>A?'B':ta<tb?'A':tb<ta?'B':'Tie');put('countpick',a>b?'A':b>a?'B':ta<tb?'A':tb<ta?'B':'Tie');",
 comparePresets,'Assumes both candidates admissible and goal qualifies; apply real gate first.')
calc('tie-calculator','Solve B finish at score equality',compareInputs[:-1],
 [('sa','Reference A score'),('bb','B base'),('tie','Hypothetical B tie time'),('valid','Within valid 0–300?'),('domain','Score interpretation')],
 "let N=read('N'),a=read('a'),b=read('b'),ta=read('ta');if(!validCounts(N,a,b))return clear(out,'Use valid integer counts.');let A=sscore(a,N,ta),B=base(b,N),tie=300*(2-A/B);put('sa',f(A));put('bb',B);put('tie',f(tie));put('valid',yn(tie>=0&&tie<=300));put('domain',tieDomain(tie));",
 [(i,t,{k:v for k,v in p.items() if k!='tb'}) for i,t,p in comparePresets],
 'Crossing outside 0–300 is extrapolation, not legal finish.')
calc('deadline-threshold','One-missing route versus complete at deadline',[
 ('N','Required total checkpoints',8,2,26),('T','Incomplete finish (s)',60,0,300)],
 [('full','Complete at deadline score'),('partial','One-missing score'),('tie','Partial tie finish'),('exists','Strict partial win possible?'),('winner','Higher score at input time')],
 "let N=read('N'),t=read('T');if(!integer(N))return clear(out,'Use integer total.');let x=10*N+30,y=10*(N-1)*(2-t/300),tie=300*(2-x/(10*(N-1)));put('full',f(x));put('partial',f(y));put('tie',f(tie));put('exists',yn(tie>0));put('winner',y>x?'Partial':y<x?'Complete':'Equal');",
 [('eight','8 total',dict(N=8,T=60)),('five','5 total',dict(N=5,T=0)),('four','4 total',dict(N=4,T=0))],
 'Under Lv3 formula only; actual eligibility includes margins and reports.')
calc('detour-calculator','Value added versus extra travel time',[
 ('B','Reference base points',70,1,1000),('T','Reference finish (s)',200,0,300),('gain','Added base points',40,0,1000),('dt','Extra time (s)',40,0,1000)],
 [('reward','Reward at old multiplier'),('penalty','Extra time penalty'),('net','Algebraic net score change'),('tie','Additional time at equality'),('rawleft','Deadline time left'),('newT','Candidate finish'),('valid','Within raw deadline?')],
 "let B=read('B'),T=read('T'),b=read('gain'),d=read('dt'),M=2-T/300,reward=b*M,cost=(B+b)*d/300;put('reward',f(reward));put('penalty',f(cost));put('net',f(reward-cost));put('tie',f(300*reward/(B+b)));put('rawleft',f(300-T));put('newT',f(T+d));put('valid',yn(T+d<=300));",
 [('main','40 s detour',dict(B=70,T=200,gain=40,dt=40)),('long','220 s detour',dict(T=60,dt=220)),('invalid','Beyond deadline',dict(T=200,dt=145.454545))],
 'Net is algebraic; invalid candidates cannot be selected by score.')
calc('gate-score','Expected finish versus whole-plan gate',[
 ('N','Required total',8,1,26),('m','Passed total',8,1,26),('t0','Elapsed at plan start',12,0,300),('ordinary','Predicted remaining ordinary legs',210,0,10000),('home','Raw final goal leg',40,0,10000),('gf','Goal factor',1.15,1,10),('pad','Padding',1.03,1,10),('r','Reserve',6,0,1000),('L','Budget limit (s)',300,.001,300)],
 [('raw','Raw expected finish'),('goal','Adjusted goal leg'),('F','Expected adjusted finish'),('gate','Stage 2 gate'),('slack','Gate slack'),('passes','Stage 2 fits?'),('score','Expected score (if F valid)'),('wrong','Wrong gate-as-time score (if valid)')],
 "let N=read('N'),m=read('m');if(!validCounts(N,m))return clear(out,'Use valid integer totals.');let t=read('t0'),x=read('ordinary'),h=read('home'),g=read('gf')*h,F=t+x+g,gate=t+read('pad')*(x+g)+read('r');put('raw',f(t+x+h));put('goal',f(g));put('F',f(F));put('gate',f(gate));put('slack',f(read('L')-gate));put('passes',yn(gate<=read('L')));put('score',F<=read('L')?f(sscore(m,N,F)):'Outside domain');put('wrong',gate<=read('L')?f(sscore(m,N,gate)):'Outside domain');",
 [('worked','Worked expected and gate',dict(N=8,m=8,t0=12,ordinary=210,home=40,gf=1.15,pad=1.03,r=6,L=300)),('nomargins','No margins or goal inflation',dict(gf=1,pad=1,r=0))],
 'Stage 2 alone not proof of complete feasibility. Score uses expected F, not pad/reserve.')
calc('ranking-calculator','Show why ranking by gate time is different',compareInputs[:3]+[('b','B total passed',8,1,26),('tb','B expected finish',285,0,300),('t0','Planning start elapsed',0,0,300),('pad','Padding',1.03,1,10),('r','Reserve',6,0,1000)],
 [('ga','A Stage 2'),('gb','B Stage 2'),('sa','A expected score'),('sb','B expected score'),('wa','A gate-as-time score'),('wb','B gate-as-time score'),('correct','Expected-score choice among passing'),('wrong','Wrong padded-score choice among passing')],
 "let N=read('N'),a=read('a'),b=read('b'),ta=read('ta'),tb=read('tb'),t=read('t0'),p=read('pad'),r=read('r');if(!validCounts(N,a,b)||ta<t||tb<t)return clear(out,'Valid totals and F≥planning start required.');let ga=t+p*(ta-t)+r,gb=t+p*(tb-t)+r,sa=sscore(a,N,ta),sb=sscore(b,N,tb),wa=sscore(a,N,ga),wb=sscore(b,N,gb);let pick=(A,B)=>ga>300&&gb>300?'Neither passes':ga>300?'B':gb>300?'A':A>B?'A':B>A?'B':ta<tb?'A':tb<ta?'B':'Tie';put('ga',f(ga));put('gb',f(gb));put('sa',f(sa));put('sb',f(sb));put('wa',ga<=300?f(wa):'Rejected');put('wb',gb<=300?f(wb):'Rejected');put('correct',pick(sa,sb));put('wrong',pick(wa,wb));",
 [('flip','Ranking reversal',dict(N=8,a=7,ta=110,b=8,tb=285,t0=0,pad=1.03,r=6)),('nomargin','No pad/reserve',dict(pad=1,r=0))],
 'Stage 2 check only; earlier per-prefix eligibility is assumed for this comparison.')
# Override initial preset defaults in the ranking calculator's generated HTML by setting ta initial 110.
p=D/'ranking-calculator.html';html=p.read_text();html=html.replace('id="ta" value="200"','id="ta" value="110"');p.write_text(html)
calc('epsilon-calculator','Compare binary64 scores and source tolerance',[
 ('N','Required total',8,1,26),('a','A passed total',8,1,26),('ta','A finish',150,0,300),('b','B passed total',8,1,26),('tb','B finish',150.0000000001,0,300),('eps','Absolute epsilon',.000000001,0,1)],
 [('sa','A binary64 score'),('sb','B binary64 score'),('gap','Absolute score gap'),('equal','Exact equality?'),('tie','Within epsilon?'),('winner','Scan A then B'),('reverse','Scan B then A')],
 "let N=read('N'),a=read('a'),b=read('b'),ta=read('ta'),tb=read('tb'),e=read('eps');if(!validCounts(N,a,b))return clear(out,'Use valid integer totals.');let A={name:'A',score:sscore(a,N,ta),finish:ta},B={name:'B',score:sscore(b,N,tb),finish:tb};put('sa',exact(A.score));put('sb',exact(B.score));put('gap',exact(Math.abs(A.score-B.score)));put('equal',yn(A.score===B.score));put('tie',yn(Math.abs(A.score-B.score)<=e));put('winner',pairwise([A,B],e).name);put('reverse',pairwise([B,A],e).name);",
 [('source','Eight total',dict(N=8,a=8,b=8,ta=150,tb=150.0000000001,eps=1e-9)),('literal','Nine total',dict(N=9,a=9,b=9)),('strict','No epsilon',dict(eps=0))],
 'The values remain distinct; epsilon changes the selection rule. Printed values use binary64.')
calc('epsilon-chain','Explore tolerance chaining',[
 ('delta','Each score drop (units of 1e-9 pt)',.7,0,100),('eps','Absolute tolerance (units of 1e-9 pt)',1,0,100),('ta','A finish',100,0,300),('tb','B finish',90,0,300),('tc','C finish',80,0,300)],
 [('sa','A score'),('sb','B score'),('sc','C score'),('forward','Pairwise A→B→C'),('reverse','Pairwise C→B→A'),('global','Global band choice'),('gap','A minus C score')],
 "let d=read('delta')*1e-9,e=read('eps')*1e-9,A={name:'A',score:100,finish:read('ta')},B={name:'B',score:100-d,finish:read('tb')},C={name:'C',score:100-2*d,finish:read('tc')};put('sa',exact(A.score));put('sb',exact(B.score));put('sc',exact(C.score));put('forward',pairwise([A,B,C],e).name);put('reverse',pairwise([C,B,A],e).name);put('global',globalband([A,B,C],e).name);put('gap',exact(A.score-C.score));",
 [('source','Nontransitive example',dict(delta=.7,eps=1,ta=100,tb=90,tc=80)),('wide','All in one band',dict(eps=2)),('strict','No epsilon',dict(eps=0))],
 'Abstract comparator scores; global band is an educational alternative, not a production patch.')
calc('home-calculator','Check goal-only fallback',[
 ('n','Ordinary checkpoints required',7,0,25),('t0','Elapsed already',0,0,300),('home','Raw goal leg',100,0,10000),('gf','Goal factor',1,1,10),('pad','Padding',1.03,1,10),('r','Reserve',6,0,1000)],
 [('base','Assumed qualified goal base'),('F','Expected finish'),('gate','Guarded goal gate'),('status','Model status'),('score','Valid modeled score')],
 "let n=read('n');if(!integer(n))return clear(out,'Use integer n.');let t=read('t0'),h=read('gf')*read('home'),F=t+h,gate=t+read('pad')*h+read('r');put('base',n===0?40:10);put('F',f(F));put('gate',f(gate));put('status',gate<=300?'Model-feasible':'Infeasible goal fallback');put('score',gate<=300?f(pscore(0,n,F)):'No valid score');",
 [('homebase','Ordinary stops remain',dict(n=7,t0=0,home=100,gf=1,pad=1.03,r=6)),('empty','Zero ordinary',dict(n=0)),('late','Only 10 s remain',dict(n=7,t0=290,home=20,gf=1.15,pad=1.03,r=6))],
 'Assumes direct edge and goal qualification; no actual return guarantee.')
calc('w4-ledger','W4 clock offset, margin and score comparison',[
 ('start','Old elapsed offset',12,0,300),('raw','Raw all-route future',274,0,10000),('goal','Raw goal portion',40,0,10000),('op','Old pad',1.05,1,10),('orr','Old reserve',15,0,1000),('np','New pad',1.03,1,10),('nr','New reserve',6,0,1000),('gf','New goal factor',1.15,1,10),('actual','Reported partial finish',225.8,0,300)],
 [('old','Old gate'),('clock','Clock-only corrected gate'),('clockSlack','Clock-only slack'),('newRaw','New raw-only gate'),('F','Expected adjusted finish'),('new','New adjusted gate'),('newSlack','New slack'),('actualS','Reported partial recomputed (7/8)'),('expect','Expected full score (8/8)'),('diff','Expected − recomputed partial'),('spare','300 − actual'),('separate','Spare less old offset')],
 "let t=read('start'),q=read('raw'),g=read('goal'),a=read('actual');if(g>q)return clear(out,'Goal portion cannot exceed total.');let op=read('op'),orr=read('orr'),np=read('np'),nr=read('nr'),F=q+(read('gf')-1)*g,old=t+op*q+orr,clock=op*q+orr,newRaw=np*q+nr,newg=np*F+nr,sA=sscore(7,8,a),sB=sscore(8,8,F);put('old',f(old));put('clock',f(clock));put('clockSlack',f(300-clock));put('newRaw',f(newRaw));put('F',f(F));put('new',f(newg));put('newSlack',f(300-newg));put('actualS',f(sA));put('expect',F<=300?f(sB):'Outside domain');put('diff',F<=300?f(sB-sA):'Not comparable');put('spare',f(300-a));put('separate',f(300-a-t));",
 [('source','Source and illustrative inputs',dict(start=12,raw=274,goal=40,op=1.05,orr=15,np=1.03,nr=6,gf=1.15,actual=225.8)),('noFactor','No goal factor',dict(gf=1))],
 'Clock-only calculation is 302.7, not 299.7. Modeled replay, not measured gain.')
calc('edge-calculator','Preview tolerance geometry for next module',[
 ('limit','Distance band (m)',.10,.00001,100),('target','Commanded radial offset (m)',.06,0,100),('errmag','Error magnitude (m)',.024,0,100),('angle','Error angle relative to outward radial (degrees)',0,0,180)],
 [('margin','Commanded remaining margin'),('bound','Worst-case radial distance'),('radial','Vector-sum distance at input angle'),('worst','Worst-case within distance band?'),('case','Input-angle within band?')],
 "let L=read('limit'),x=read('target'),e=read('errmag'),a=read('angle')*Math.PI/180,d=Math.sqrt(Math.max(0,x*x+e*e+2*x*e*Math.cos(a)));put('margin',f(L-x));put('bound',f(x+e));put('radial',f(d));put('worst',yn(x+e<=L+1e-12));put('case',yn(d<=L+1e-12));",
 [('boundcase','Reported 0.024m bound',dict(limit=.1,target=.06,errmag=.024,angle=0)),('good','0.02 m outward',dict(errmag=.02,angle=0)),('bad','0.05 m outward',dict(errmag=.05,angle=0)),('inward','Same magnitude inward',dict(angle=180))],
 'Distance only; no guarantee of qualifying attitude/hold or validated error bounds. Numerical tolerance is for toy floating comparisons.')
# Editable matrix, two planners and exhaustive oracles.
import json
paramfields=[('p','Pad',1.05,1,10),('gf','Goal factor (score mode)',1,1,10),('r','Reserve (s)',6,0,1000),('t0','Plan start elapsed (s)',0,0,300),('L','Budget limit (s)',300,.001,300)]
body='<label for="matrix">Square JSON matrix: S, ordinary 1..n, G (2–9 nodes)</label><textarea id="matrix" spellcheck="false">'+json.dumps([[0,80,140,120,100],[80,0,100,90,80],[140,100,0,70,60],[120,90,70,0,90],[100,80,60,90,0]])+'</textarea>'+fields(*(num(*x) for x in paramfields))+buttons(('boundary','Module 5.3 boundary'),('zero','Boundary no margins'),('chain','Score/count counterexample'),('empty','No ordinary checkpoints'),('blocked','Blocked goal'),('late','Goal late at startup'))+metrics(('scoreRoute','Score-first route'),('status','Score route status'),('finish','Score expected finish'),('score','Score-first points'),('gate','Score Stage 2 gate'),('countRoute','Count-first route'),('countStatus','Count route status'),('countFinish','Count raw finish'),('countScore','Count route modeled score'),('difference','Score-first minus count score'),('states','Score reachable states'),('attempts','Score forward attempts'),('oracle','Score oracle finish'),('countOracle','Count oracle finish'),('match','Both match exhaustive oracle?'),('orders','Subset-order sequences / oracle'))+'<div id="chart"></div>'+note('Count mode uses gf=1 and Stage 1 (source variant); scores are evaluated algebraically only for valid candidates. For pure objective comparison choose gf=1 and ensure same eligibility. Empty fallback flagged if over budget. Local toy solver, not actual controller.')
js="""
const ids=['p','gf','r','t0','L'],out=['scoreRoute','status','finish','score','gate','countRoute','countStatus','countFinish','countScore','difference','states','attempts','oracle','countOracle','match','orders'];
function matches(z,o,p){return z.ok===o.ok&&(!z.ok||Math.abs(z.t-o.t)<1e-7&&Math.abs(z.score-o.score)<1e-7&&(p.mode!=='count'||z.q.length===o.q.length))}
function run(){
 if(!safe(ids,out)){$('chart').innerHTML='';return}
 let x;try{x=JSON.parse($('matrix').value)}catch(_){clear(out,'Invalid JSON.');$('chart').innerHTML='';return}
 if(!Array.isArray(x)||x.length<2||x.length>9||!x.every(a=>Array.isArray(a)&&a.length===x.length&&a.every(v=>v===null||typeof v==='number'&&Number.isFinite(v)&&v>=0&&v<=1e9))){clear(out,'Require square matrix 2–9 nodes with nonnegative numbers or null.');$('chart').innerHTML='';return}
 let c=arr(x),p=params(read('L'),read('p'),read('gf'),read('r'),read('t0'),'score'),q=params(read('L'),read('p'),1,read('r'),read('t0'),'count'),z=solve(c,p),b=solve(c,q),o=enumAll(c,p),ob=enumAll(c,q);
 put('scoreRoute',route(z.q));put('status',stat(z));put('finish',f(z.t));put('score',z.ok?f(z.score):'No valid score');put('gate',f(whole(z.t,p)));put('countRoute',route(b.q));put('countStatus',stat(b));put('countFinish',f(b.t));put('countScore',b.ok?f(b.score):'No valid score');put('difference',z.ok&&b.ok?f(z.score-b.score):'Not comparable');put('states',z.b.size);put('attempts',z.attempts);put('oracle',f(o.t));put('countOracle',f(ob.t));put('match',yn(matches(z,o,p)&&matches(b,ob,q)));put('orders',o.tried);$('chart').innerHTML=z.n<=5?dpTable(z):'';
}
function set(c,p=1.05,gf=1,r=6,t0=0){$('matrix').value=JSON.stringify(c);preset({p,gf,r,t0,L:300},run)}
for(let id of [...ids,'matrix'])$(id).addEventListener('input',run);
btn('boundary',()=>set(C0));btn('zero',()=>set(C0,1,1,0));btn('chain',()=>set(chainCourse(),1.03,1,6));btn('empty',()=>set([[0,100],[100,0]]));btn('blocked',()=>set([[0,10,null],[10,0,null],[null,null,0]]));btn('late',()=>set([[0,20],[20,0]],1.03,1.15,6,290));run();
"""
write('matrix-solver','Editable score-first versus count-first solver',body,js)
lab('lab-a','Lab A — Count convention and threshold','Calculate both eight-total and literal nine-total interpretations.',
 'Eight total: A 70×4/3=93.333333; B110×1.2=132; delta38.666667; tie B345.454545 (outside limit). Nine total: A80×4/3=106.666667; B120×1.2=144; delta37.333333; tie333.333333 (outside limit). Goal counted once.')
lab('lab-b','Lab B — Epsilon and precision','Compute source formula for 150 vs 150.0000000001 at base 110.',
 'Binary64 165.0 vs164.99999999996334, gap3.666400516522117e−11; exact equality false, within1e−9 true. At165 ULP≈2.84217e−14. Earlier A wins. Literal nine total base120 gives180 vs179.99999999996. Epsilon is policy, not floating-point equality.')
lab('lab-c','Lab C — Feasibility and score','Compute example t0=12, ordinary210, raw goal40, gf1.15, p1.03/reserve6; then ranking flip.',
 'Raw F262; adjusted goal46, F268, gate281.68, slack18.32. Complete score121.733333, gate-as-time116.717333. A base70 F110, B base110 F285: expected114.3333 vs115.5; padded112.1633 vs110.165 flips rank. Both Stage2 pass; prefix checks assumed.')
lab('lab-d','Lab D — A full route can lose','Use chain preset, verify both Stage 2 gates and objective choices.',
 'S→1→...→6→G: 60s, 7 total, 126pt, gate67.8. Full including 7: 280s, 117.3333pt, gate294.4. Final insertion Stage1=293.5. Same eligibility at p1.03, gf1, reserve6. Count chooses full, score chooses partial.')
lab('lab-e','Lab E — Straight home','Compare direct goal n=7/n=0 at F100 and late fallback t0=290.',
 'With required ordinary n>0, base10, modeled score16.666667; with n=0 base40, score66.666667. Late t0=290, raw20, gf1.15 has F313 and gate319.69; modeled infeasible. No valid score; actual fallback must follow safety/report rules.')
lab('lab-f','Lab F — Correct W4 arithmetic','Compute all four arithmetic scenarios, reconcile spare time and compare reported versus expected.',
 'Old 314.7; clock-only 302.7 (still over2.7; source299.7 is wrong); new raw288.22; adjusted F280 gate294.4. Reported 225.8 finish ⇒74.2 slack, separate startup gives62.2. Recomputed 87.313333, expected full117.333333, delta30.02; not a measured rerun or causal attribution.')
lab('lab-g','Lab G — Pairwise epsilon policy','Use epsilon-chain preset, then run python tools/score_labs.py.',
 'A→B→C choice C, reverse choice A, global band B. Pairwise tolerance can drift. Synthetic 400 seeded enumeration comparisons in Python and separate JS checks; no physical verification. Document any future objective or tie policy change.')
qs=[
 ('Why is count-first not the same as score-first?','Count is a proxy. Score includes completion bonus and time multiplier; feasible fewer passes can win. Count-first never skips a feasible greater count for speed alone.'),
 ('What does cnt+1 mean?','Ordinary count plus assumed qualifying goal. In W4 the arithmetic implies 8 total, 7 ordinary.'),
 ('When is the extra 40 base points applicable?','Only last required qualifying checkpoint that unlocks 30 completion bonus; at identical finish.'),
 ('What is the multiplier at valid finish300?','1.0, not zero. Beyond deadline is invalid even if formula positive.'),
 ('Eight-total example A seven at200 and B complete240?','93.3333 and132; B +38.6667. Tie ~345.45 outside valid domain.'),
 ('Can a feasible full route lose?','Yes. Synthetic partial7 total at60=126 vs full8 total at280=117.3333; both gates pass under stated parameters.'),
 ('Why does score use expected F not gated finish?','Pad/reserve are conservative eligibility margins. Expected F includes goal factor, but not those extra margins.'),
 ('What if Stage2 fails?','Reject that candidate for score selection; no valid score just because raw F is within limit.'),
 ('What does 1e−9 mean?','Absolute tolerance in points for pairwise tie-break, not binary64 machine spacing.'),
 ('Why is pairwise epsilon not a total order?','A sequence of near ties may drift beyond global max−ε; comparison order matters.'),
 ('Does direct goal always mean viable?','No; blocked or late goal is infeasible fallback. Actual abort, hard stop, qualification and hold still govern.'),
 ('What is corrected W4 clock-only value?','302.7 =1.05×274+15, still 2.7 over. Old offset yields314.7; changed margins also matter.'),
 ('What is revised W4 adjusted example?','F280, gate294.4, model score117.3333 at 8/8. Difference ≈30 points from reported actual is not a verified rerun.'),
 ('Can a better controller invalidate the DP state assumption?','Yes; changed dynamics, residual velocity, costs or history require revalidation of static matrix and feasibility.'),
]
write('checkpoint-quiz','Checkpoint quiz — answer before revealing',''.join(reveal(q,a) for q,a in qs))
print('Generated',len(list(D.glob('*.html'))),'widgets.')
