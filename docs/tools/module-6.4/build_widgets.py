"""Generate the offline calculators, labs and quiz for Module 6.4 (each one HTML file)."""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.4'

CSS = ('*{box-sizing:border-box}html{color-scheme:light dark}'
 ':root{--t:#20252c;--bg:#fff;--line:#cad1da;--soft:#f5f6f8;--muted:#56616c;--g:#15803d;--o:#b45309;--r:#dc2626;--b:#2563eb}'
 '@media(prefers-color-scheme:dark){:root{--t:#f1f1f1;--bg:#1b1d21;--line:#454b56;--soft:#25272c;--muted:#b5bcc5;--g:#62c77f;--o:#e9ab51;--r:#f27373;--b:#7da5ff}}'
 'body{margin:0;font:16px/1.5 system-ui,sans-serif;color:var(--t);background:var(--bg)}'
 'main{border:1px solid var(--line);border-radius:12px;padding:14px}h2{font-size:1.1rem;margin:0 0 6px}p{margin:8px 0}'
 '.task,.caption{font-size:.92rem;color:var(--muted)}'
 'label{display:flex;justify-content:space-between;gap:8px;font-size:.92rem;margin-top:10px}label b{white-space:nowrap}'
 'input[type=range]{width:100%;accent-color:#2563eb;margin:4px 0}'
 'button{font:inherit;font-size:.92rem;font-weight:600;padding:8px 12px;margin:6px 6px 0 0;border:1px solid var(--line);border-radius:8px;background:var(--soft);color:var(--t);cursor:pointer}'
 'button:focus-visible,input:focus-visible{outline:3px solid #7fa5ff;outline-offset:1px}'
 '.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:8px;margin:12px 0}'
 '.tile{background:var(--soft);border-radius:10px;padding:10px;min-width:0}.tile span{display:block;font-size:.82rem;color:var(--muted)}'
 '.tile b{font-size:1.4rem;overflow-wrap:anywhere}.verdict{font-weight:700;margin:8px 0}'
 '.green{color:var(--g)}.orange{color:var(--o)}.red{color:var(--r)}.blue{color:var(--b)}'
 'svg{display:block;width:100%;max-width:480px;height:auto;margin:auto}'
 'table{width:100%;border-collapse:collapse;font-size:.9rem}th,td{border:1px solid var(--line);padding:5px;text-align:left}'
 '.step{background:var(--soft);border-radius:8px;padding:8px 10px;margin:6px 0}'
 '.choice{display:block;width:100%;text-align:left;font-weight:400}'
 'label.check{justify-content:flex-start;align-items:center}.check input{width:20px;height:20px;accent-color:#2563eb;flex:none}')

COMMON = r"""'use strict';
const ALLOC=[[-0.165742882578, -0.301350695524, -0.245545011058, -9.909888330601, -6.596731650391, 3.66282613481], [-0.165742882578, 0.301350695524, -0.245545011058, 9.909888330601, -6.596731650391, -3.66282613481], [-0.165742882578, 0.301350695524, 0.245545011058, -9.909888330601, 6.596731650391, -3.66282613481], [-0.165742882578, -0.301350695524, 0.245545011058, 9.909888330601, 6.596731650391, 3.66282613481], [0.165742882578, -0.301350695524, 0.245545011058, 9.909888330601, -6.596731650391, -3.66282613481], [0.165742882578, -0.301350695524, -0.245545011058, -9.909888330601, 6.596731650391, -3.66282613481], [0.165742882578, 0.301350695524, -0.245545011058, 9.909888330601, 6.596731650391, 3.66282613481], [0.165742882578, 0.301350695524, 0.245545011058, -9.909888330601, -6.596731650391, 3.66282613481]];

const $=id=>document.getElementById(id);const put=(id,s)=>{$(id).textContent=s};const num=id=>Number($(id).value);
const MASS=3.216,INERTIA=[.0136245,.0139967,.0130568],FMAX=.06,VMAX=.25,WMAX=.5,RAD=Math.PI/180;
function fans(F,T){const w=[F[0],F[1],F[2],T[0],T[1],T[2]];const x=ALLOC.map(r=>r.reduce((s,v,i)=>s+v*w[i],0));const lo=Math.min(...x);return x.map(v=>v-lo)}
const load=(F,T)=>Math.max(...fans(F,T))/FMAX;
const ZERO=[0,0,0],bodyDir=th=>[Math.cos(th),-Math.sin(th),0],capAt=th=>1/load(bodyDir(th),ZERO);
const snapCap=(turn,n)=>{let c=1e9;for(let j=0;j<n;j++)c=Math.min(c,capAt(turn*j/(n-1)));return c};
function profile(d,v,a){if(d<=0)return [0,0,0,0];if(d>v*v/a){const ta=v/a,tc=(d-v*v/a)/v;return [ta,tc,v,2*ta+tc]}const ta=Math.sqrt(d/a);return [ta,0,a*ta,2*ta]}
function sample(t,a,p){const [ta,tc,vp,T]=p;t=Math.min(Math.max(t,0),T);const S=vp*(ta+tc);if(t>=T)return [S,0,0];if(t<ta)return [.5*a*t*t,a*t,a];if(t<ta+tc)return [.5*a*ta*ta+vp*(t-ta),vp,0];const r=T-t;return [S-.5*a*r*r,a*r,-a]}
function peakLoad(turn,a,al){let worst=0;for(let j=0;j<9;j++){const F=bodyDir(turn*j/8).map(x=>x*MASS*a);for(const sf of [1,-1])for(const st of [1,-1])worst=Math.max(worst,load(F.map(x=>sf*x),[0,0,st*INERTIA[2]*al]))}return worst}
const tone=(id,c)=>{$(id).className=c};
function sliders(spec,fn){for(const [id,unit,dp] of spec){const show=()=>put(id+'o',Number($(id).value).toFixed(dp)+unit);$(id).addEventListener('input',()=>{show();fn()});$(id)._show=show;show()}fn()}
function set(values,fn){for(const k in values){$(k).value=String(values[k]);$(k)._show()}fn()}
const tx=(x,y,s,c='currentColor',a='start')=>'<text x="'+x+'" y="'+y+'" font-size="12" fill="'+c+'" text-anchor="'+a+'">'+s+'</text>';
const pic=(h,label,body)=>'<svg role="img" aria-label="'+label+'" viewBox="0 0 340 '+h+'" style="color:var(--t)" xmlns="http://www.w3.org/2000/svg">'+body+'</svg>';
const key=items=>'<p class="caption">'+items.map(([c,t])=>'<span style="color:'+c+'">■</span> '+t).join(' &nbsp; ')+'</p>';
const rect=(x,y,w,h,f,op=1)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" fill="'+f+'" fill-opacity="'+op+'"/>';
// eight fan bars: asked force in newtons. A bar past the dashed line asks for more than one fan has.
function fanBars(x,label){const top=Math.max(FMAX,...x),X=v=>46+230*v/top;let o='';x.forEach((v,i)=>{const y=6+19*i;o+=tx(4,y+11,'fan '+i)+rect(46,y,230,13,'#9ca3af',.18)+rect(46,y,X(v)-46,13,v>FMAX*1.0005?'#dc2626':v>FMAX*.8+1e-9?'#d97706':'#2563eb')+tx(336,y+11,(100*v/FMAX).toFixed(0)+'%','currentColor','end')});
 o+='<path d="M'+X(FMAX)+' 2V158" stroke="currentColor" stroke-width="1.5" stroke-dasharray="4 3"/>'+tx(X(FMAX),172,'fan limit','currentColor','end');return pic(178,label,o)}
"""
FIT = ("function fit(){try{if(window.frameElement)window.frameElement.style.height=Math.ceil(document.body.getBoundingClientRect().height+4)+'px'}catch(_){}}"
       "if(typeof ResizeObserver!=='undefined')new ResizeObserver(fit).observe(document.body);window.addEventListener('load',fit);window.addEventListener('resize',fit);")

def page(name, title, task, body, js, caption):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{name}.html').write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{escape(title)}</title><style>{CSS}</style></head><body><main><h2>{escape(title)}</h2><p class="task">{escape(task)}</p>'
        f'{body}<p class="caption">{escape(caption)}</p></main><script>{COMMON}{js}{FIT}</script></body></html>\n')

def slider(i, label, value, lo, hi, step):
    return (f'<label for="{i}"><span>{label}</span><b id="{i}o"></b></label>'
            f'<input type="range" id="{i}" min="{lo}" max="{hi}" step="{step}" value="{value}">')
def buttons(*items):
    return '<div>' + ''.join(f'<button id="{i}" type="button">{t}</button>' for i, t in items) + '</div>'
def tiles(*items):
    return '<div class="tiles">' + ''.join(f'<div class="tile"><span>{t}</span><b id="{i}"></b></div>' for i, t in items) + '</div>'
VERDICT = '<p class="verdict" id="verdict" role="status"></p>'

def check(i, label, on=False):
    return f'<label class="check"><input type="checkbox" id="{i}"{" checked" if on else ""}><span>{label}</span></label>'

def cap_explorer():
    body = (slider('az', 'Direction: round, from the nose', 0, -180, 180, 0.1) + slider('el', 'Direction: up', 0, -90, 90, 0.1) + slider('f', 'Push asked', 90, 0, 200, 0.5)
            + buttons(('nose', 'Nose'), ('side', 'Side (y)'), ('weak', 'Weakest'), ('full', 'Push = capacity'))
            + tiles(('cap', 'Capacity this way'), ('u', 'Direction x, y, z'), ('load', 'Busiest fan'))
            + VERDICT + '<div id="chart"></div>')
    js = r"""
const dir=()=>{const a=num('az')*RAD,e=num('el')*RAD;return [Math.cos(e)*Math.cos(a),Math.cos(e)*Math.sin(a),Math.sin(e)]};
function update(){const u=dir(),f=num('f')/1000,x=fans(u.map(v=>v*f),ZERO),peak=Math.max(...x)/FMAX,cap=1/load(u,ZERO);
 put('cap',(cap*1000).toFixed(1)+' mN');put('u',u.map(v=>(Math.abs(v)<.0005?0:v).toFixed(2)).join(', '));put('load',(peak*100).toFixed(0)+'%');
 put('verdict',peak>1.0005?'Too much: a fan is asked past its limit.':peak>.999?'Full. This is the capacity.':'The fans can do it.');tone('verdict','verdict '+(peak>1.0005?'red':peak>.999?'orange':'green'));
 $('chart').innerHTML=fanBars(x,'Force asked of each of the eight fans');}
sliders([['az','°',1],['el','°',1],['f',' mN',1]],update);
const full=()=>set({f:Math.round(2000/load(dir(),ZERO))/2},update);
$('nose').onclick=()=>{set({az:0,el:0},update);full()};$('side').onclick=()=>{set({az:90,el:0},update);full()};$('weak').onclick=()=>{set({az:61.2,el:35.5},update);full()};$('full').onclick=full;
"""
    page('cap-explorer', 'Find the weakest push', 'Turn the push direction. Find where the capacity is smallest.', body, js,
         'Push only, no twist. JAXA’s public fan layout, 60 mN per fan.')

def sweep():
    body = (slider('turn', 'Size of the turn (yaw)', 180, 10, 180, 1) + slider('n', 'Number of looks', 9, 3, 17, 1)
            + buttons(('five', '5 looks'), ('nine', '9 looks'), ('ex', 'The 180° leg'))
            + tiles(('seen', 'Lowest seen'), ('true', 'True lowest'), ('over', 'Promised too much'), ('at', 'True low point, turned'))
            + VERDICT + '<div id="chart"></div>')
    js = r"""
function update(){const turn=num('turn')*RAD,n=num('n');let lo=1e9,at=0;const pts=[];for(let i=0;i<=720;i++){const th=turn*i/720,c=capAt(th);if(c<lo){lo=c;at=th}pts.push(c)}
 const seen=snapCap(turn,n),over=Math.max(0,seen/lo-1);put('seen',(seen*1000).toFixed(1)+' mN');put('true',(lo*1000).toFixed(1)+' mN');put('over',(over*100).toFixed(1)+'%');put('at',(at/RAD).toFixed(0)+'°');
 put('verdict',over<.001?'The looks hit the low point.':over<.01?'A small miss, under 1%.':'A real miss: the low point fell between looks.');tone('verdict','verdict '+(over<.001?'green':over<.01?'orange':'red'));
 const X=i=>36+292*i/720,Y=c=>126-104*(c*1000-60)/140;let o='<path d="M36 18V126H328" stroke="currentColor" opacity=".45" fill="none"/>'+tx(4,12,'capacity, mN')+tx(32,Y(.2)+4,'200','currentColor','end')+tx(32,Y(.06)+4,'60','currentColor','end')+tx(36,142,'0°')+tx(328,142,(turn/RAD).toFixed(0)+'° turned','currentColor','end');
 o+='<polyline fill="none" stroke="#2563eb" stroke-width="2.5" points="'+pts.map((c,i)=>X(i).toFixed(1)+','+Y(c).toFixed(1)).filter((_,i)=>i%4===0).join(' ')+'"/>'+'<path d="M36 '+Y(lo)+'H328" stroke="#dc2626" stroke-dasharray="5 4"/>';
 for(let j=0;j<n;j++)o+='<circle cx="'+X(720*j/(n-1))+'" cy="'+Y(capAt(turn*j/(n-1)))+'" r="3.5" fill="#d97706"/>';
 $('chart').innerHTML=pic(148,'Capacity along the turn with the sampled looks',o)+key([['#2563eb','capacity'],['#d97706','looks'],['#dc2626','true lowest']]);}
sliders([['turn','°',0],['n','',0]],update);$('five').onclick=()=>set({n:5},update);$('nine').onclick=()=>set({n:9},update);$('ex').onclick=()=>set({turn:180,n:9},update);
"""
    page('sweep', 'Look along the turn', 'Change the number of looks. Watch what they miss.', body, js, 'Push along x, yaw turn about z.')

def four_signs():
    body = (slider('f', 'Push along x', 90.5, 0, 181, 0.5) + slider('tq', 'Twist about z', 4.095, 0, 8.19, 0.005) + slider('th', 'Robot has turned', 0, 0, 180, 1)
            + buttons(('half', 'Half and half'), ('twist', 'Twist alone'), ('push', 'Push alone'))
            + tiles(('c1', '+push +twist'), ('c2', '+push −twist'), ('c3', '−push +twist'), ('c4', '−push −twist'))
            + VERDICT + '<p class="task">Fans for +push +twist:</p><div id="chart"></div><p class="task">Fans for −push +twist:</p><div id="chart2"></div>')
    js = r"""
function update(){const f=num('f')/1000,t=num('tq')/1000,F=bodyDir(num('th')*RAD).map(v=>v*f),N=F.map(v=>-v),T=[0,0,t],M=[0,0,-t];
 const c=[load(F,T),load(F,M),load(N,T),load(N,M)];c.forEach((v,i)=>put('c'+(i+1),(v*100).toFixed(1)+'%'));
 const same=Math.max(...c)-Math.min(...c)<1e-6,w=Math.max(...c);
 put('verdict',(same?'All four are equal. ':'The four differ. ')+(w>1.0005?'Too much for a fan.':w>.8005?'Over the 80% budget.':'Inside the budget.'));tone('verdict','verdict '+(w>1.0005?'red':w>.8005?'orange':'green'));
 $('chart').innerHTML=fanBars(fans(F,T),'Fan forces for plus push plus twist');$('chart2').innerHTML=fanBars(fans(N,T),'Fan forces for minus push plus twist');}
sliders([['f',' mN',1],['tq',' mN·m',3],['th','°',0]],update);
$('half').onclick=()=>set({f:90.5,tq:4.095,th:0},update);$('twist').onclick=()=>set({f:0,tq:4.095},update);$('push').onclick=()=>set({f:90.5,tq:0},update);
"""
    page('four-signs', 'Four signs, one number', 'Flip the signs. The busiest fan changes. Does the number?', body, js,
         'JAXA’s public fan layout. Check your own fans.load before you drop three of the four.')

def dimmer():
    body = (slider('turn', 'Size of the turn (yaw)', 180, 10, 180, 1) + slider('ef', 'First push, share of capacity (ETA_F)', 0.6, 0.1, 1, 0.01)
            + slider('et', 'First twist, share of its limit (ETA_T)', 0.35, 0.05, 0.8, 0.01) + slider('b', 'Budget (PLAN_LOAD)', 0.8, 0.4, 1, 0.01)
            + buttons(('notes', 'The notes’ values'), ('greedy', 'A greedy first plan'))
            + tiles(('peak', 'First plan’s peak'), ('k1', 'k by one division'), ('k14', 'k by 14 halvings'), ('a', 'Push flown, m/s²'), ('al', 'Twist flown, rad/s²'), ('after', 'Peak after'))
            + VERDICT + '<div id="chart"></div>')
    js = r"""
function update(){const turn=num('turn')*RAD,b=num('b'),a=num('ef')*snapCap(turn,9)/MASS,al=num('et')/load(ZERO,[0,0,1])/INERTIA[2],peak=peakLoad(turn,a,al);
 const k1=Math.min(1,b/peak);let k14=1;if(peak>b){let lo=0,hi=1;for(let i=0;i<14;i++){const m=(lo+hi)/2;if(peakLoad(turn,a*m,al*m)<=b)lo=m;else hi=m}k14=Math.max(lo,.05)}
 put('peak',(peak*100).toFixed(1)+'%');put('k1',k1.toFixed(4));put('k14',k14.toFixed(4));put('a',(a*k14).toFixed(4));put('al',(al*k14).toFixed(4));put('after',(peakLoad(turn,a*k14,al*k14)*100).toFixed(1)+'%');
 put('verdict',peak<=b?'Already inside the budget: k stays 1.':'Over budget: push and twist both shrink by k.');tone('verdict','verdict '+(peak<=b?'green':'orange'));
 const top=Math.max(peak,1),X=k=>36+292*k,Y=v=>126-100*v/top;
 let o='<path d="M36 22V126H328" stroke="currentColor" opacity=".45" fill="none"/>'+tx(4,12,'busiest fan')+tx(32,Y(1)+4,'100%','currentColor','end')+tx(36,142,'0')+tx(328,142,'1 = scale k','currentColor','end');
 o+='<path d="M36 126L'+X(1)+' '+Y(peak)+'" stroke="#2563eb" stroke-width="2.5"/><path d="M36 '+Y(b)+'H328" stroke="#dc2626" stroke-dasharray="5 4"/>';
 o+='<circle cx="'+X(k14)+'" cy="'+Y(k14*peak)+'" r="4.5" fill="#16a34a"/>';
 $('chart').innerHTML=pic(148,'Load grows in a straight line with the scale',o)+key([['#2563eb','load'],['#dc2626','budget'],['#16a34a','chosen k']]);}
sliders([['turn','°',0],['ef','',2],['et','',2],['b','',2]],update);
$('notes').onclick=()=>set({turn:180,ef:.6,et:.35,b:.8},update);$('greedy').onclick=()=>set({turn:180,ef:1,et:.8,b:.8},update);
"""
    page('dimmer', 'Turn the dimmer', 'Make the first plan too greedy. Watch k.', body, js, 'Push along x, yaw turn about z, 9 attitudes, 4 signs.')

def naive_flight():
    body = (check('smart', 'Plan with nine snapshots (untick: plan with the nose strength)') + slider('pct', 'Time, share of the leg', 33, 0, 100, 0.5)
            + buttons(('naive', 'Naive, at its worst'), ('nine', 'Nine snapshots'), ('end', 'Near the end'))
            + tiles(('t', 'Time'), ('dur', 'Leg lasts'), ('head', 'Turned so far'), ('load', 'Busiest fan asked'), ('over', 'Fans over the limit'))
            + VERDICT + '<p class="task">Asked of each fan:</p><div id="chart"></div><p class="task">What JAXA’s simulator would give:</p><div id="chart2"></div>')
    js = r"""
function update(){const acc=($('smart').checked?.6*snapCap(Math.PI,9):.6*capAt(0))/MASS,al=.35/load(ZERO,[0,0,1])/INERTIA[2],pp=profile(1,VMAX,acc),pr=profile(Math.PI,WMAX,al),T=Math.max(pp[3],pr[3]),t=T*num('pct')/100;
 const a=sample(t,acc,pp)[2],[th,,thdd]=sample(t,al,pr),x=fans(bodyDir(th).map(v=>v*a*MASS),[0,0,INERTIA[2]*thdd]),n=x.filter(v=>v>FMAX+1e-12).length;
 let got=x.map(v=>Math.min(v,FMAX));if(n>=4){const order=x.map((v,i)=>[v,i]).sort((p,q)=>q[0]-p[0]).slice(0,4).map(p=>p[1]);got=x.map((_,i)=>order.includes(i)?FMAX:0)}
 put('t',t.toFixed(1)+' s');put('dur',T.toFixed(1)+' s');put('head',(th/RAD).toFixed(0)+'°');put('load',(100*Math.max(...x)/FMAX).toFixed(0)+'%');put('over',String(n));
 put('verdict',n>=4?'The cliff: four fans full, four switched off.':n>0?'Clipped: the robot gets less than it asked for.':'Every fan can do its part.');tone('verdict','verdict '+(n>=4?'red':n>0?'orange':'green'));
 $('chart').innerHTML=fanBars(x,'Force asked of each fan now');$('chart2').innerHTML=fanBars(got,'Force each fan would give in the simulator');}
sliders([['pct','%',1]],update);$('smart').addEventListener('change',update);
$('naive').onclick=()=>{$('smart').checked=false;set({pct:33},update)};$('nine').onclick=()=>{$('smart').checked=true;set({pct:33},update)};$('end').onclick=()=>set({pct:90},update);
"""
    page('naive-flight', 'Fly the naive plan', 'Drag the time. Find the moment the fans fall off the cliff.', body, js,
         'A 1 m leg with a 180° yaw, not yet balanced. Planned motion only: no feedback, no noise.')

LABS = [
 ('Lab A — The weakest push', 'Fan 7 needs 0.3315, 0.6027 and 0.4911 newtons per newton of push along x, y and z. Its limit is 0.06 N. What is the weakest capacity?',
  [('Square, add, root: the total is 0.845.', 'Point the push the same way as the three numbers.'), ('0.06 / 0.845 = 0.071 N.', '71 mN.'), ('Compare the nose: 181 mN.', 'The nose is about 2.5 times stronger.')]),
 ('Lab B — Shrink to fit', 'The first plan has a peak load of 96%. The budget is 80%. The push is 0.018 m/s². What do you fly?',
  [('k = 0.80 / 0.96 = 0.833.', 'Load is a straight line in k.'), ('0.018 × 0.833 = 0.015 m/s².', 'The push.'), ('The twist shrinks by the same 0.833.', 'Both together.')]),
 ('Lab C — Clip or cliff?', 'Eight fans are asked for 70, 65, 62, 61, 40, 0, 0, 0 mN. The limit is 60. What does JAXA’s simulator give?',
  [('Four fans are over 60.', 'That is the cliff, not clipping.'), ('The top four get 60.', 'The first four.'), ('All others get 0, even the fan that asked 40.', 'The push and twist are not what you asked.')]),
 ('Lab D — Count the looks', 'A leg needs scaling. How many calls do the snapshots, one twist, the first check and 14 halvings use?',
  [('Snapshots 9, twist 1.', '10 calls.'), ('One check is 9 attitudes × 4 signs = 36.', 'The first look.'), ('10 + 36 + 14 × 36 = 550.', 'The balancer comes on top.')]),
]

QUIZ = [
 ('You double every order. The busiest fan’s load…', ['Doubles', 'Goes up four times', 'Stays the same'], 0, 'Load is homogeneous.'),
 ('load(u, 0) is 5 for a 1 N order. The capacity is…', ['5 N', '0.2 N', '0.06 N'], 1, 'One divided by the load.'),
 ('Where is the fans’ weakest push?', ['Straight along the nose', 'Toward a corner: x, y and z together', 'Straight along z'], 1, 'One fan must serve all three.'),
 ('Why take 9 snapshots?', ['The mass changes in flight', 'The fans turn under a fixed push line', 'To save calls'], 1, 'The body direction changes as it turns.'),
 ('Nine looks give a capacity that is…', ['Never above the true low', 'At or above the true low', 'Exactly the true low'], 1, 'A low point can fall between looks.'),
 ('The inertia used for a turn about axis a is…', ['The largest of the three', 'Each inertia weighted by a squared', 'Always 0.0136'], 1, 'It is the number for this axis.'),
 ('Push alone is 50% and twist alone is 50%. Together…', ['Always 50%', 'They can reach 100%', 'They cancel'], 1, 'They use the same eight fans.'),
 ('With JAXA’s fan layout, flipping the push…', ['Leaves the busiest load the same', 'Halves it', 'Doubles it'], 0, 'Each fan has a twin.'),
 ('The first plan loads a fan to 100%. The budget is 80%. k is…', ['0.2', '0.8', '1.25'], 1, '0.80 / 1.00.'),
 ('Four fans are asked past 60 mN. JAXA’s simulator…', ['Clips only those four', 'Sets the top four full and the rest to zero', 'Stops the robot'], 1, 'That is the cliff.'),
]

# Move each right answer around so it is not always in the same place.
QUIZ = [(q, c[-(i % 3):] + c[:-(i % 3)] if i % 3 else c, (a + i % 3) % len(c), w) for i, (q, c, a, w) in enumerate(QUIZ)]

def labs():
    body = ''.join(f'<h2>{escape(t)}</h2><p>{escape(q)}</p><div id="l{i}"></div><button type="button" id="b{i}">Show step 1</button>'
                   for i, (t, q, _) in enumerate(LABS))
    js = 'const LABS=' + json.dumps([s for _, _, s in LABS]) + r""";
LABS.forEach((steps,i)=>{let n=0;$('b'+i).onclick=()=>{if(n>=steps.length){n=0;$('l'+i).innerHTML='';put('b'+i,'Show step 1');return}
 const [a,why]=steps[n++];$('l'+i).insertAdjacentHTML('beforeend','<div class="step"><b>'+a+'</b><br><span class="caption">'+why+'</span></div>');
 put('b'+i,n<steps.length?'Show step '+(n+1):'Hide the steps')}});
"""
    page('labs', 'Four short labs', 'Answer first. Then open one step at a time.', body, js, 'Teaching numbers, not flight data.')

def quiz():
    body = ''.join(f'<p><b>{i+1}. {escape(q)}</b></p>' + ''.join(f'<button type="button" class="choice" id="q{i}c{j}">{escape(c)}</button>' for j, c in enumerate(ch))
                   + f'<p id="f{i}" role="status"></p>' for i, (q, ch, _, _) in enumerate(QUIZ)) + '<p class="verdict" id="verdict"></p>'
    js = 'const KEY=' + json.dumps([[a, w, len(c)] for _, c, a, w in QUIZ]) + r""";
const got={};KEY.forEach(([ans,why,n],i)=>{for(let j=0;j<n;j++)$('q'+i+'c'+j).onclick=()=>{got[i]=j===ans;
 put('f'+i,(j===ans?'Correct. ':'Not yet. ')+(j===ans?why:'Try again.'));tone('f'+i,j===ans?'green':'red');
 put('verdict',Object.values(got).filter(Boolean).length+' of '+KEY.length+' correct.')}});
"""
    page('checkpoint-quiz', 'Checkpoint quiz', 'Pick one answer for each question.', body, js, 'Retry any question as often as you like.')

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for p in OUT.glob('*.html'):
        p.unlink()
    cap_explorer(); sweep(); four_signs(); dimmer(); naive_flight(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
