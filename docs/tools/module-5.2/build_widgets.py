import math
from pathlib import Path
from html import escape
D=Path(__file__).resolve().parents[1]/'docs/source/_static/interactive/module-5.2'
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
const yn=b=>b?'Yes':'No', integer=(...xs)=>xs.every(Number.isInteger);
const T=(d,v,a)=>d<=v*v/a?2*Math.sqrt(d/a):d/v+v/a;
const C0=[[0,10,15,20,30],[10,0,12,18,25],[15,12,0,11,14],[20,18,11,0,16],[30,25,14,16,0]];
const N=i=>i===-1?'S':String.fromCharCode(65+i);
const binary=(m,n)=>m.toString(2).padStart(n,'0');
const pop=m=>m.toString(2).split('1').length-1;
const routeNames=(q,n)=>q?['S',...q.map(N),'G'].join(' → '):'No finite route';
function held(c){
 let n=c.length-2,rows=1<<n,b=Array.from({length:rows},()=>Array(n).fill(Infinity)),p=Array.from({length:rows},()=>Array(n).fill(-1)),attempt=0,scan=0,checks=0,updates=0;
 if(!n)return {n,b,p,attempt,scan,checks,updates,total:c[0][1],q:Number.isFinite(c[0][1])?[]:null,last:-1};
 for(let k=0;k<n;k++)b[1<<k][k]=c[0][k+1];
 for(let m=1;m<rows;m++)for(let l=0;l<n;l++){scan++;let base=b[m][l];if(!Number.isFinite(base))continue;
  for(let k=0;k<n;k++){checks++;let bit=1<<k;if(m&bit)continue;attempt++;let m2=m|bit,val=base+c[l+1][k+1];if(val<b[m2][k]){b[m2][k]=val;p[m2][k]=l;updates++}}
 }
 let full=rows-1,total=Infinity,last=-1;
 for(let k=0;k<n;k++){let val=b[full][k]+c[k+1][n+1];if(val<total){total=val;last=k}}
 let q=null;
 if(Number.isFinite(total)){q=[];let m=full,l=last;while(l>=0){q.push(l);let prev=p[m][l];m^=1<<l;l=prev}q.reverse()}
 return {n,b,p,total,last,q,attempt,scan,checks,updates};
}
function cost(c,q){if(!q)return Infinity;let x=0,v=0;for(let k of q){v+=c[x][k+1];x=k+1}return v+c[x][c.length-1]}
function brute(c){let n=c.length-2,best=Infinity,bq=null,orders=0;
 function rec(q,used){if(q.length===n){orders++;let v=cost(c,q);if(v<best){best=v;bq=q.slice()}return}
 for(let i=0;i<n;i++)if(!(used&(1<<i)))rec([...q,i],used|(1<<i))}
 rec([],0);return {best,bq,orders};
}
function greedy(c){let n=c.length-2,used=0,q=[],last=0;while(q.length<n){let k=-1,val=Infinity;for(let i=0;i<n;i++)if(!(used&(1<<i))&&c[last][i+1]<val){k=i;val=c[last][i+1]}if(k<0)return null;q.push(k);used|=1<<k;last=k+1}return Number.isFinite(cost(c,q))?q:null}
const wcount=n=>{let cells=n*2**n,states=n===0?0:n*2**(n-1),trans=n<2?0:n*(n-1)*2**(n-2);return {cells,states,trans,proxy:cells+trans,scans:n*(2**n-1),checks:n*states}};
const fact=n=>{let r=1n;for(let i=1n;i<=BigInt(n);i++)r*=i;return r};
const fmtInf=x=>Number.isFinite(x)?fmt(x,6):'∞';
const W=[.3315,.6027,.4911,19.8198,13.1935,7.3257], POS=[[4,5,6,7],[1,2,6,7],[2,3,4,7],[1,3,4,6],[2,3,5,6],[0,3,6,7]];
function raw(y){return Array.from({length:8},(_,i)=>y.reduce((s,x,k)=>s+(x!==0&&POS[k].includes(i)===(x>0)?W[k]*Math.abs(x):0),0))}
function load(y,f){let a=raw(y);return (Math.max(...a)-Math.min(...a))/f}
function table(c,dp){let names=['S',...Array.from({length:dp.n},(_,i)=>N(i)),'G'],h='<table><thead><tr><th>Mask</th>'+names.slice(1,-1).map(k=>'<th>'+k+'</th>').join('')+'</tr></thead><tbody>';for(let m=1;m<dp.b.length;m++){h+='<tr><th>'+binary(m,dp.n)+'</th>'+dp.b[m].map((x,i)=>'<td>'+ (Number.isFinite(x)?fmt(x,3)+' ('+(dp.p[m][i]===-1?'S':N(dp.p[m][i]))+')':'—')+'</td>').join('')+'</tr>'}return h+'</tbody></table>'}
"""
# Add legible responsive local data tables.
CSS += "table{width:100%;border-collapse:collapse;font-size:14px;margin:10px 0}th,td{border:1px solid #94a3b8;padding:7px;text-align:right}th{font-weight:700}textarea{width:100%;min-height:180px;resize:vertical;font:14px/1.45 monospace;color:inherit;background:transparent;border:1px solid #94a3b8;border-radius:7px;padding:8px}.scroll{overflow:auto}.prompt{font-size:14px;color:inherit}"
calc('leg-calculator','Build a leg price from translation and turn',[
 ('d','Distance (m)',3,0,1000),('theta','Turn (degrees)',167,0,360),('a','Translation acceleration (m/s²)',.01,.00001,100),('v','Speed cap (m/s)',.2,.00001,100),('alpha','Angular acceleration (rad/s²)',.18,.00001,100),('W','Angular rate cap (rad/s)',.4363,.00001,100),('settle','Per-leg settle (s)',3,0,100)],
 [('push','Translation (s)'),('turn','Turn (s)'),('serial','Serial price (s)'),('con','Concurrent price (s)')],
 "let p=T(read('d'),read('v'),read('a')),r=T(rad(read('theta')),read('W'),read('alpha')),s=read('settle');put('push',fmt(p,6));put('turn',fmt(r,6));put('serial',fmt(p+r+s,6));put('con',fmt(Math.max(p,r)+s,6));",
 [('source','Baseline 3 m + 167°',{'d':3,'theta':167,'a':.01,'v':.2,'alpha':.18,'W':.4363,'settle':3}),('noTurn','Same distance, no rotation',{'theta':0}),('turnOnly','Turn at same location',{'d':0,'theta':90})],
 'The concurrent price is a hypothetical feasible overlap of the same profile times, not a prediction of actual FanModel.')
calc('greedy-calculator','Greedy versus global optimum on a line',[
 ('n','Ordinary stops (2 or 4)',2,2,4),('A','A coordinate (m)',.4,-100,100),('B','B coordinate (m)',-.5,-100,100),('C','C coordinate (m; four-stop case)',.2,-100,100),('D','D coordinate (m; four-stop case)',1.2,-100,100),('G','Goal (m), S is 0',3,-100,100),('a','Acceleration (m/s²)',.01,.00001,100),('v','Speed cap (m/s)',.2,.00001,100),('s','Settle per leg (s)',3,0,100)],
 [('groute','Greedy route'),('gcost','Greedy total (s)'),('best','Optimal route'),('bcost','Optimal total (s)'),('delta','Time lost (s)'),('distg','Greedy distance (m)'),('distb','Optimal distance (m)'),('orders','Brute orders')],
 "let n=read('n');if(n!==2&&n!==4)return clear(out,'Choose 2 or 4 stops.');let pts=[0,...['A','B','C','D'].slice(0,n).map(read),read('G')],c=pts.map((x,i)=>pts.map((y,j)=>i===j?0:T(Math.abs(x-y),read('v'),read('a'))+read('s'))),m=pts.map(x=>pts.map(y=>Math.abs(x-y))),g=greedy(c),b=brute(c);put('groute',routeNames(g,n));put('gcost',fmt(cost(c,g),6));put('best',routeNames(b.bq,n));put('bcost',fmt(b.best,6));put('delta',fmt(cost(c,g)-b.best,6));put('distg',fmt(cost(m,g),6));put('distb',fmt(cost(m,b.bq),6));put('orders',b.orders);",
 [('two','Two-stop example',{'n':2,'A':.4,'B':-.5,'G':3,'a':.01,'v':.2,'s':3}),('four','Four stops: loses >10 s',{'n':4,'A':-1,'B':-.9,'C':.2,'D':1.2,'G':3,'a':.01,'v':.2,'s':3})],
 'All attitudes identical. Uses the full piecewise profile, including long edges beyond the switch. Ties choose first input node.')
calc('bitmask-calculator','Translate the checklist into bits',[
 ('n','Number of ordinary stops',3,1,11),('mask','Current mask integer',5,0,2047),('k','Stop number (1-based)',2,1,11)],
 [('bin','Current binary'),('set','Visited stops'),('present','Selected stop present?'),('bit','Bit value'),('add','OR result (decimal / binary)'),('clear','Clear (AND NOT)'),('toggle','XOR toggles'),('full','All-visited mask')],
 "let n=read('n'),m=read('mask'),k=read('k');if(!integer(n,m,k)||m>=2**n||k>n)return clear(out,'Require valid integers in this n-bit mask.');let b=1<<(k-1),s=Array.from({length:n},(_,i)=>i+1).filter(x=>m&(1<<(x-1)));put('bin',binary(m,n));put('set',s.length?s.join(', '):'Empty');put('present',yn(Boolean(m&b)));put('bit',b);put('add',(m|b)+' / '+binary(m|b,n));put('clear',m&~b);put('toggle',m^b);put('full',(1<<n)-1);",
 [('source','101: add stop 2',{'n':3,'mask':5,'k':2}),('eleven','11 bits: stops 1,3',{'n':11,'mask':5,'k':3}),('zero','Empty checklist',{'n':3,'mask':0,'k':1})],
 'XOR toggles a bit, so use it to clear only a known set bit.')
calc('transition-calculator','Try a forward relaxation',[
 ('n','Ordinary stops',3,1,11),('m','Current mask',3,1,2047),('last','Current last stop (1-based)',2,1,11),('next','Next stop (1-based)',3,1,11),('base','Current prefix cost',22,0,10000),('edge','Directed next edge cost',11,0,10000),('inc','Existing destination cost (-1 = infinity)',45,-1,10000)],
 [('from','From mask'),('to','Destination mask'),('candidate','Candidate cost'),('update','Update destination?'),('best','New best value'),('parent','New parent if updated')],
 "let n=read('n'),m=read('m'),l=read('last'),k=read('next'),b=1<<(k-1),old=read('inc');if(!integer(n,m,l,k)||m>=2**n||l>n||k>n||!(m&(1<<(l-1)))||m&b||old<0&&old!==-1)return clear(out,'Last must be visited; next must be absent; valid mask required.');let val=read('base')+read('edge'),im=old<0||val<old;put('from',binary(m,n));put('to',binary(m|b,n));put('candidate',fmt(val,6));put('update',yn(im));put('best',fmt(im?val:old,6));put('parent',im?String(l):'Preserve prior parent');",
 [('improve','22+11 beats 45',{'n':3,'m':3,'last':2,'next':3,'base':22,'edge':11,'inc':45}),('no','45 loses to 33',{'n':3,'m':3,'last':1,'next':3,'base':27,'edge':18,'inc':33}),('init','Unreached destination',{'inc':-1})],
 'Valid forward relaxation strictly increases mask; strict less-than keeps first minimum on ties.')
calc('table-explorer','Inspect any cell of the three-stop notebook',[
 ('m','Mask (1..7)',7,1,7),('k','Last (A=1,B=2,C=3)',3,1,3)],
 [('set','Visited subset'),('value','D(mask,last)'),('parent','Selected predecessor'),('candidates','All predecessor candidates'),('full','Complete best route'),('total','Optimal cost')],
 "let m=read('m'),k=read('k')-1,z=held(C0);if(!integer(m,k))return clear(out,'Use integer mask and stop index.');put('set',Array.from({length:3},(_,i)=>i).filter(i=>m&(1<<i)).map(N).join(', '));let val=z.b[m][k],valid=Boolean(m&(1<<k));put('value',fmtInf(val));put('parent',!valid?'Invalid state':z.p[m][k]===-1?'S':N(z.p[m][k]));let rem=m^(1<<k),a=[];if(valid){if(!rem)a.push('S → '+N(k)+': '+C0[0][k+1]);else for(let j=0;j<3;j++)if(rem&(1<<j))a.push(N(j)+': '+fmtInf(z.b[rem][j]+C0[j+1][k+1]));}put('candidates',a.length?a.join(' | '):'Last absent');put('full',routeNames(z.q,3));put('total',fmt(z.total,6));$('chart').innerHTML=table(C0,z);",
 [('full','111, C',{'m':7,'k':3}),('pair','011, B',{'m':3,'k':2}),('single','001, A',{'m':1,'k':1}),('invalid','101, B invalid',{'m':5,'k':2})],
 'Table cells display minimum cost (predecessor). Dash means infinity or invalid. Labels are A/B/C, not original checkpoint IDs.',True)
# Editable square numeric JSON matrix; null marks infinity.
title='Editable exact route solver — symmetric or directed'
initial='[[0,10,15,20,30],[10,0,12,18,25],[15,12,0,11,14],[20,18,11,0,16],[30,25,14,16,0]]'
body='<label for="matrix">Square JSON cost matrix (2–9 nodes: S, ordinary stops, G)</label><textarea id="matrix" spellcheck="false">'+initial+'</textarea>'+buttons(('example','Three-stop example'),('directed','Directed example'),('unreachable','Blocked goal'),('empty','No ordinary stops'))+metrics(('route','Optimal route'),('cost','Held–Karp cost'),('oracle','Brute-force cost'),('match','DP and oracle agree?'),('attempt','Attempted relaxations'),('orders','Brute-force orders'),('scans','Scans / membership checks'),('updates','Successful improvements'))+'<div id="chart" class="scroll"></div>'+note('JSON null = unavailable directed edge. Reject invalid/nonfinite/negative values. At most seven ordinary nodes, so independent brute force stays practical. Table shown for up to five ordinary nodes.')
js="""
const out=['route','cost','oracle','match','attempt','orders','scans','updates'];
function run(){
 let src;try{src=JSON.parse($('matrix').value)}catch(e){clear(out,'Enter valid JSON square matrix.');$('chart').innerHTML='';return}
 if(!Array.isArray(src)||src.length<2||src.length>9||!src.every(r=>Array.isArray(r)&&r.length===src.length&&r.every(v=>v===null||typeof v==='number'&&Number.isFinite(v)&&v>=0&&v<=1e9))){clear(out,'Require a square 2–9 node matrix, numbers 0..1e9 or null.');$('chart').innerHTML='';return}
 let c=src.map(r=>r.map(x=>x===null?Infinity:x)),z=held(c),o=brute(c);put('error','');put('route',routeNames(z.q,z.n));put('cost',fmtInf(z.total));put('oracle',fmtInf(o.best));put('match',yn(z.total===o.best||Math.abs(z.total-o.best)<=1e-8*Math.max(1,Math.abs(o.best))&&Number.isFinite(z.total)&&Number.isFinite(o.best)));put('attempt',z.attempt);put('orders',o.orders);put('scans',z.scan+' / '+z.checks);put('updates',z.updates);$('chart').innerHTML=z.n>0&&z.n<=5?table(c,z):'';
}
$('matrix').addEventListener('input',run);
const setmatrix=m=>{$('matrix').value=JSON.stringify(m);run()};
btn('example',()=>setmatrix(C0));
btn('directed',()=>{let c=C0.map(r=>r.slice());c[1][2]=50;c[3][2]=2;c[3][4]=100;setmatrix(c)});
btn('unreachable',()=>{let c=C0.map(r=>r.slice());for(let i=1;i<4;i++)c[i][4]=null;setmatrix(c)});
btn('empty',()=>setmatrix([[0,7],[9,0]]));run();
"""
write('matrix-solver',title,body,js)
calc('count-calculator','Operation counts, not a measured speedup',[
 ('n','Ordinary stops n',11,1,25)],
 [('orders','Complete orders n!'),('edges','Brute edge lookups'),('states','Valid states'),('relax','Valid attempted relaxations'),('cells','Dense cells / table'),('scans','Mask-loop scans'),('checks','Inner membership checks'),('proxy','Dense cells + relaxations'),('ratio','Brute/DP proxy ratio'),('bound','Scale expression n²2ⁿ')],
 "let n=read('n');if(!integer(n))return clear(out,'Use integer n.');let z=wcount(n),f=fact(n),e=f*BigInt(n+1);put('orders',f.toLocaleString('en-US'));put('edges',e.toLocaleString('en-US'));for(let [id,x] of Object.entries({states:z.states,relax:z.trans,cells:z.cells,scans:z.scans,checks:z.checks,proxy:z.proxy,bound:n*n*2**n}))put(id,x.toLocaleString('en-US'));let ratio=Number(e)/z.proxy;put('ratio',ratio>=1e9?ratio.toExponential(6):fmt(ratio,6));",
 [(f'n{n}',f'n={n}',{'n':n}) for n in [4,7,9,11,15,20]],
 'Full finite directed graph. Proxy mixes units of work and excludes initialization, failed membership checks and matrix construction. Exact factorial uses integers.')
calc('memory-calculator','Estimate the memory and work cliff',[
 ('n','Ordinary stops n',20,1,30),('bytes','Assumed bytes per cell per table',32,1,256),('tables','Number of dense tables',2,1,16),('ram','Available RAM (decimal GB)',32,.001,1024)],
 [('cells','Cells per table'),('mem','Estimated MB (decimal)'),('gb','Estimated GB (decimal)'),('fit','Fits stated memory proxy?'),('first','First n > RAM (proxy, ≤30)'),('work','Relative work to n=11')],
 "let n=read('n'),b=read('bytes'),t=read('tables'),ram=read('ram');if(!integer(n,b,t))return clear(out,'Use integer n, bytes and tables.');let z=wcount(n),mem=z.cells*b*t,first=0;for(let k=1;k<=30;k++)if(wcount(k).cells*b*t>ram*1e9){first=k;break}put('cells',z.cells.toLocaleString('en-US'));put('mem',fmt(mem/1e6,6));put('gb',fmt(mem/1e9,6));put('fit',yn(mem<=ram*1e9));put('first',first||'>30');put('work',fmt(z.proxy/wcount(11).proxy,6));",
 [(f'n{n}',f'n={n}',{'n':n,'bytes':32,'tables':2,'ram':32}) for n in [11,15,18,20,24,25]],
 'Arithmetic only. Real CPython overhead, OS and other workloads vary; time may dominate. No memory is allocated by this calculator.')
calc('matrix-count-calculator','Compare matrix storage/evaluation counts',[
 ('n','Ordinary stops',11,0,1000)],
 [('nodes','Total nodes incl. start/goal'),('full','Full square entries'),('tri','Independent incl. diagonal if symmetric'),('off','Independent off-diagonal pairs'),('need','Directed required edges for fixed-end all-stop problem')],
 "let n=read('n');if(!integer(n))return clear(out,'Use integer n.');let m=n+2;put('nodes',m);put('full',m*m);put('tri',m*(m+1)/2);put('off',m*(m-1)/2);put('need',n===0?1:n*(n-1)+2*n);",
 [('source','11 ordinary stops',{'n':11}),('none','No ordinary stops',{'n':0}),('three','3 ordinary stops',{'n':3})],
 'For n>0, required directed edges: n start→ordinary + n(n−1) ordinary→ordinary + n ordinary→goal. Mirroring assumes verified symmetry.')
calc('allocation-calculator','Verify complement reflection using the rounded fixture',[
 ('fx','Fx (N)',.04,-10,10),('fy','Fy (N)',.03,-10,10),('fz','Fz (N)',0,-10,10),('tx','Tx (N·m)',0,-1,1),('ty','Ty (N·m)',0,-1,1),('tz','Tz (N·m)',0,-1,1),('fmax','Normalization force (N)',.06,.000001,10)],
 [('C','C = Σ w|y| (N)'),('raw','a(y) raw (N)'),('rev','a(−y) raw (N)'),('range','Raw range (N)'),('load','Load(y)'),('reverse','Load(−y)'),('diff','Absolute load difference'),('err','Max complement residual (N)')],
 "let y=['fx','fy','fz','tx','ty','tz'].map(read),a=raw(y),r=raw(y.map(x=>-x)),C=y.reduce((s,x,k)=>s+W[k]*Math.abs(x),0),F=read('fmax');put('C',fmt(C,8));put('raw',vec(a,6));put('rev',vec(r,6));put('range',fmt(Math.max(...a)-Math.min(...a),8));put('load',fmt(load(y,F),8));put('reverse',fmt(load(y.map(x=>-x),F),8));put('diff',fmt(Math.abs(load(y,F)-load(y.map(x=>-x),F)),12));put('err',fmt(Math.max(...a.map((x,i)=>Math.abs(x+r[i]-C))),12));$('chart').innerHTML='<table><thead><tr><th>Fan</th><th>Forward raw</th><th>Reverse raw</th><th>Sum</th></tr></thead><tbody>'+a.map((x,i)=>'<tr><th>'+i+'</th><td>'+fmt(x,6)+'</td><td>'+fmt(r[i],6)+'</td><td>'+fmt(x+r[i],6)+'</td></tr>').join('')+'</tbody></table>';",
 [('small','Mixed force example',{'fx':.04,'fy':.03,'fz':0,'tx':0,'ty':0,'tz':0,'fmax':.06}),('signed','Mixed signs and torque',{'fx':-.03,'fy':.02,'fz':-.01,'tx':.0002,'ty':-.0001,'tz':.0003}),('zero','Zero wrench',{'fx':0,'fy':0,'fz':0,'tx':0,'ty':0,'tz':0})],
 'Rounded toy weight sets only. This tests scalar normalization and complement identity before clipping, not actual load/force feasibility or real Leg duration.',True)
calc('workload-calculator','Estimate matrix-construction calls',[
 ('n','Ordinary stops',11,0,1000),('att','Attitudes per sweep',9,1,1000),('sgn','Sign combinations per sweep',4,1,100),('sweeps','Assumed sweeps per leg',41,1,10000)],
 [('per','Calls per leg'),('full','Full square evaluations'),('calls','Calls for full square'),('mirror','Calls for mirrored triangle'),('required','Calls for fixed-end directed edges')],
 "let n=read('n'),a=read('att'),s=read('sgn'),r=read('sweeps');if(!integer(n,a,s,r))return clear(out,'Use integer counts.');let m=n+2,per=a*s*r;put('per',per.toLocaleString('en-US'));put('full',(m*m).toLocaleString('en-US'));put('calls',(m*m*per).toLocaleString('en-US'));put('mirror',(m*(m+1)/2*per).toLocaleString('en-US'));put('required',((n===0?1:n*(n-1)+2*n)*per).toLocaleString('en-US'));",
 [('example','41 illustrative sweeps',{'n':11,'att':9,'sgn':4,'sweeps':41}),('base','Single sweep',{'sweeps':1})],
 'Illustrative workload only, not a verified upper bound or wall-time benchmark. Mirror only if production symmetry is demonstrated.')
calc('evidence-calculator','Compare a reported modeled and actual time',[
 ('pred','Model estimate (s)',264,0,10000),('actual','Reported actual time (s)',262.3,.001,10000)],
 [('diff','Predicted minus actual (s)'),('rel','Signed relative error (%)'),('abs','Absolute relative error (%)')],
 "let p=read('pred'),a=read('actual');put('diff',fmt(p-a,6));put('rel',fmt(100*(p-a)/a,6));put('abs',fmt(100*Math.abs(p-a)/a,6));",
 [('w1','Reported W1 comparison',{'pred':264,'actual':262.3})],
 'One observation does not validate a whole physical model or establish opponent methodology; verify source data separately.')
lab('lab-a','Lab A — Fill the notebook','Reconstruct all rows, full min, parent sequence and six order costs.',
 'Singleton A10/B15/C20. Pairs AB: A27 B22; AC: A38 C28; BC: B31 C26. Full ABC: A43 B39 C33. Goal edges 25,14,16 give 68,53,49. Parent walk C←B←A←S, so S,A,B,C,G. ABC/ACB/BAC/BCA/CAB/CBA cost 49/53/61/69/64/68.')
lab('lab-b','Lab B — Greedy counterexamples','Reproduce both cases with a=.010, v=.20, settle=3.',
 '2 stops: S=0,A=.4,B=−.5,G=3. Greedy A,B gives 78.039350; B,A 74.364833, saving 3.674518 s. 4 stops: A=−1,B=−.9,C=.2,D=1.2,G=3. Greedy C,D,B,A=119.251581; optimal C,B,A,D=107.742614 s; difference 11.508967 s. Each edge includes settle.')
lab('lab-c','Lab C — Dependency order','Explain the bit order and why one decreasing scan is incorrect.',
 '5|2=7 because bit 1 was absent. In general add 2^b >0. Smaller predecessors have finalized before larger masks. Descending scans larger cells before needed values are written; singleton values are finite and can write some size-2 cells too late, rather than every cell staying infinity.')
lab('lab-d','Lab D — Exact counts','Calculate valid state count, valid relaxations, table cells, proxy ratio and membership checks.',
 'n=7: 448, 1344, 896, ratio 18, membership 3136. n=9: 2304, 9216, 4608, ratio 262.5, membership 20736. n=11: 11264, 56320, 22528, ratio 6075, membership 123904. Scan cells excluding empty mask = n(2^n−1). Proxy is not measured runtime.')
lab('lab-e','Lab E — Complement symmetry','Verify rounded six-column data, global sign inversion and a conditional leg symmetry example.',
 'Every fan is in one sign group for each column; WP+WM=w. a(−y)=C−a(y), range(a(−y))=range(a(y)), so load equal. Numeric sample both .52235. Exact-sign load may remain equal for global inversion, so no automatic asymmetry. Python tests synthetic table only, not production fans or fanctl.Leg.')
lab('lab-f','Lab F — Test exact planning','Compare against all permutations on random symmetric/directed matrices; verify returned route independently.',
 'Run tools/routing_labs.py. Complete finite graph attempted transitions equal n(n−1)2^(n−2). Test reconstruction and exact costs, random orientation cost separately, n=0, ties and infeasible directed inputs. Actual project tests are separate.')
lab('lab-g','Lab G — Memory and benchmark','Estimate storage at multiple n; optionally benchmark n=11 and extrapolate.',
 '32 bytes×2×n2^n gives 31.457 MB for 15, 301.990 MB for 18, 1.342 GB for 20. n=24 ≈25.770 GB, n=25 ≈53.687 GB. The first crossing of 32 decimal GB is 25. Relative proxy n15/n11=28.052, n20/n11=1529.351. Real timing and memory can differ.')
qs=[
 ('Why is this a fixed-end path?','The dock and goal are distinct and fixed; ordinary stops are reordered, goal is last.'),
 ('What does best[mask][last] store?','Minimum prefix cost visiting exactly mask and ending at last; last must be in mask.'),
 ('What can make this state insufficient?','Time-dependent cost, residual velocity, battery, path-dependent constraints or other omitted state.'),
 ('What is the base and final answer?','Singleton cost S→stop. Final min over last of full-mask prefix plus last→goal.'),
 ('Why does increasing mask order work?','Adding an unset bit adds positive 2^b. Every predecessor mask is smaller.'),
 ('How is a route reconstructed?','Follow parent of current state, clear that known set bit, repeat to start sentinel; reverse and append G.'),
 ('Give the n=11 valid state and transition counts.','11,264 states and 56,320 attempted relaxations on a complete finite graph.'),
 ('Why is 6,075× not measured speedup?','It divides brute edge lookups by a proxy of cells plus valid transitions. It omits other work and compares different operations.'),
 ('When may the cost matrix be mirrored?','If reversal invariance of the actual cost model is demonstrated; the algorithm itself supports directed costs.'),
 ('Why does load inversion preserve the range?','Column complement gives a(−y)=C−a(y), swapping extrema; max−min unchanged.'),
 ('Does exact-sign check necessarily break symmetry?','No. Global inversion still has equal load. Different phase/relative signs or directional constraints may break it; verify actual Leg.'),
 ('What do the two validations show?','Proof/oracle comparisons test the static matrix problem; reported real-course agreement tests model plausibility, not total correctness or causation.')
]
write('checkpoint-quiz','Checkpoint quiz — answer before revealing',''.join(reveal(q,a) for q,a in qs))
print('Generated',len(list(D.glob('*.html'))),'widgets.')
