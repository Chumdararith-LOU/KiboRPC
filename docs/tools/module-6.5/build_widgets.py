"""Generate the offline calculators, labs and quiz for Module 6.5 (each one HTML file)."""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.5'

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

# The planner for one leg, in JavaScript. sc 'z' = push along x, turn about z (leg A);
# sc 'x' = push along y, turn about x (leg B).
LEG = r"""
const need=(d,v,T)=>d<=1e-9?0:2*d/T<=v?4*d/(T*T):T<=d/v+1e-9?Infinity:v/(T-d/v);
function makeLeg(d,deg,sc,o){o=Object.assign({efm:.8,etm:.8,plan:.8},o||{});const ang=deg*RAD,i=sc==='z'?2:0,I=INERTIA[i],unit=sc==='z'?[0,0,1]:[1,0,0];
 const dirf=f=>sc==='z'?[Math.cos(ang*f),-Math.sin(ang*f),0]:[0,Math.cos(ang*f),-Math.sin(ang*f)];
 let cap=1e9;for(let j=0;j<9;j++)cap=Math.min(cap,1/load(dirf(j/8),ZERO));const tcap=1/load(ZERO,unit);
 const loadOf=(a,al)=>{let w=0;const T=unit.map(v=>v*I*al);for(let j=0;j<9;j++){const F=dirf(j/8).map(v=>v*MASS*a);for(const sf of [1,-1])for(const st of [1,-1])w=Math.max(w,load(F.map(v=>sf*v),T.map(v=>st*v)))}return w};
 const times=(a,al)=>[profile(d,VMAX,a)[3],profile(ang,WMAX,al)[3]];
 const a1=.6*cap/MASS,al1=.35*tcap/I;let k=1;if(loadOf(a1,al1)>o.plan){let lo=0,hi=1;for(let n=0;n<14;n++){const m=(lo+hi)/2;if(loadOf(a1*m,al1*m)<=o.plan)lo=m;else hi=m}k=Math.max(lo,.05)}
 const acap=o.efm*cap/MASS,alcap=o.etm*tcap/I,a0=a1*k,al0=al1*k,t0=times(a0,al0),T0=Math.max(...t0);
 const fits=T=>{const a=need(d,VMAX,T),al=need(ang,WMAX,T);if(a>acap||al>alcap||loadOf(a,al)>o.plan)return null;return [a,al]};
 const rows=[];let a=a0,al=al0,kept=!fits(T0);
 if(!kept){let lo=0,hi=T0;for(let n=0;n<24;n++){const m=(lo+hi)/2,ok=m>0&&fits(m)!==null;rows.push([lo,hi,m,ok]);if(ok)hi=m;else lo=m}const r=fits(hi);a=Math.max(r[0],1e-6);al=Math.max(r[1],1e-6)}
 const t1=times(a,al),T1=Math.max(...t1);let bind=[];if(!kept){const s=T1*(1-1e-5),x=need(d,VMAX,s),y=need(ang,WMAX,s);if(x>acap)bind.push('push cap');if(y>alcap)bind.push('turn cap');if(x!==Infinity&&y!==Infinity&&loadOf(x,y)>o.plan)bind.push('joint limit')}
 return {d,ang,cap,a1,al1,k,acap,alcap,a0,al0,t0,T0,a,al,t1,T1,rows,kept,bind,loadOf,peak:loadOf(a,al),rate:x=>profile(ang,WMAX,x)[2]/RAD}}
const twoBars=(groups,label)=>{const top=Math.max(...groups.flatMap(g=>g[1]));let o='',y=0;for(const [name,[p,r]] of groups){o+=tx(4,y+13,name);for(const [j,v,c,t] of [[0,p,'#2563eb','push'],[1,r,'#d97706','turn']]){const yy=y+20+19*j;o+=tx(4,yy+11,t)+rect(46,yy,230,13,'#9ca3af',.18)+rect(46,yy,230*v/top,13,c)+tx(336,yy+11,v.toFixed(2)+' s','currentColor','end')}y+=64}return pic(y,label,o)};
"""

def ray():
    body = (slider('k', 'The one knob, k', 1, 0.1, 1, 0.001)
            + buttons(('v21', 'v2.1 (legal)'), ('slow', 'Turn it right down'), ('raw', 'First plan'))
            + tiles(('tp', 'Push takes'), ('tr', 'Turn takes'), ('ratio', 'Push ÷ twist ratio'), ('peak', 'Busiest fan'))
            + VERDICT + '<div id="chart"></div>')
    js = LEG + r"""
const L=makeLeg(3,90,'z');
function update(){const k=num('k'),a=k*L.a1,al=k*L.al1,tp=profile(3,VMAX,a)[3],tr=profile(L.ang,WMAX,al)[3],peak=L.loadOf(a,al);
 put('tp',tp.toFixed(1)+' s');put('tr',tr.toFixed(1)+' s');put('ratio',(a/al).toFixed(3));put('peak',(100*peak).toFixed(0)+'%');
 put('verdict',(peak>.8005?'Over the 80% limit. ':'Legal. ')+'The turn still waits '+(tp-tr).toFixed(1)+' s.');tone('verdict','verdict '+(peak>.8005?'red':'orange'));
 $('chart').innerHTML=twoBars([['With your knob',[tp,tr]],['Balanced (not reachable by k)',L.t1]],'Push and turn times with your knob, and balanced');}
sliders([['k','',3]],update);
$('v21').onclick=()=>set({k:L.k.toFixed(3)},update);$('slow').onclick=()=>set({k:.2},update);$('raw').onclick=()=>set({k:1},update);
"""
    page('ray', 'Turn the one knob', 'Leg A: 3 m along x, turn 90°. Try to make both finish together.', body, js, 'Planned motion only, from the lesson’s rebuild.')

def need_calc():
    body = (slider('d', 'Distance', 3, 0.1, 5, 0.1) + slider('v', 'Top speed', 0.25, 0.05, 0.5, 0.01) + slider('T', 'Deadline', 24, 2, 60, 0.1)
            + buttons(('join', 'At the join'), ('tight', 'Too tight'), ('a14', '14 s'))
            + tiles(('a', 'Needed acceleration'), ('shape', 'Shape'), ('cruise', 'Cruise-only time'), ('joint', 'The join, 2d/v'))
            + VERDICT + '<div id="chart"></div>')
    js = LEG + r"""
function update(){const d=num('d'),v=num('v'),T=num('T'),a=need(d,v,T),lim=d/v,j=2*d/v;
 put('a',a===Infinity?'none':a.toFixed(4)+' m/s²');put('shape',a===Infinity?'impossible':2*d/T<=v?'triangle':'trapezoid');put('cruise',lim.toFixed(1)+' s');put('joint',j.toFixed(1)+' s');
 put('verdict',a===Infinity?'No acceleration is big enough.':Math.abs(T-j)<.05?'The join: both formulas agree.':T>j?'Plenty of time. It never cruises.':'Tight. It speeds up, cruises, brakes.');tone('verdict','verdict '+(a===Infinity?'red':T>=j?'green':'orange'));
 const top=4*d/(j*j)*5,X=t=>40+288*t/60,Y=y=>126-104*Math.min(y,top)/top;let pts=[];for(let t=lim+.05;t<=60;t+=.1){const y=need(d,v,t);if(y<=top)pts.push(X(t).toFixed(1)+','+Y(y).toFixed(1))}
 let o='<path d="M40 18V126H328" stroke="currentColor" opacity=".45" fill="none"/>'+tx(4,12,'acceleration needed')+tx(40,142,'0')+tx(328,142,'deadline 60 s','currentColor','end')+'<path d="M'+X(lim)+' 22V126" stroke="#dc2626" stroke-dasharray="5 4"/>';
 if(pts.length)o+='<polyline fill="none" stroke="#2563eb" stroke-width="2.5" points="'+pts.join(' ')+'"/>';if(a!==Infinity)o+='<circle cx="'+X(T)+'" cy="'+Y(a)+'" r="4.5" fill="#16a34a"/>';
 $('chart').innerHTML=pic(148,'Needed acceleration against deadline',o)+key([['#2563eb','needed'],['#dc2626','cruise-only time'],['#16a34a','your deadline']]);}
sliders([['d',' m',1],['v',' m/s',2],['T',' s',1]],update);
$('join').onclick=()=>set({d:3,v:.25,T:24},update);$('tight').onclick=()=>set({d:3,v:.25,T:11},update);$('a14').onclick=()=>set({d:3,v:.25,T:14},update);
"""
    page('need', 'Try the backwards ruler', 'Pick a deadline. Read the acceleration it needs.', body, js, 'The same rule serves a turn: use the angle and the top turn rate.')

def caps_calc():
    body = (slider('efm', 'ETA_F_MAX: most push for one job', 0.8, 0.4, 1, 0.01) + slider('etm', 'ETA_T_MAX: most twist for one job', 0.8, 0.02, 1, 0.01)
            + slider('plan', 'PLAN_LOAD: both together', 0.8, 0.5, 1, 0.01)
            + buttons(('def', 'Defaults'), ('loose', 'No per-job caps'), ('low', 'Push cap 0.4'), ('swap', 'Leg A / leg B'))
            + tiles(('leg', 'Leg'), ('t', 'Leg lasts'), ('a', 'Push, m/s²'), ('al', 'Twist, rad/s²'), ('peak', 'Busiest fan'), ('bind', 'What stops it'))
            + VERDICT + '<div id="chart"></div>')
    js = LEG + r"""
let which='A';
function update(){const o={efm:num('efm'),etm:num('etm'),plan:num('plan')},L=which==='A'?makeLeg(3,90,'z',o):makeLeg(.5,170,'x',o);
 put('leg',which);put('t',L.T1.toFixed(2)+' s');put('a',L.a.toFixed(4));put('al',L.al.toFixed(4));put('peak',(100*L.peak).toFixed(0)+'%');put('bind',L.kept?'kept v2.1':L.bind.join(' + '));
 put('verdict',L.kept?'The old plan is over a cap, so the planner keeps it.':'Balanced. '+(L.T0-L.T1).toFixed(2)+' s sooner than v2.1.');tone('verdict','verdict '+(L.kept?'orange':'green'));
 $('chart').innerHTML=twoBars([['v2.1',L.t0],['With your settings',L.t1]],'Push and turn times before and after');}
sliders([['efm','',2],['etm','',2],['plan','',2]],update);
$('def').onclick=()=>set({efm:.8,etm:.8,plan:.8},update);$('loose').onclick=()=>set({efm:1,etm:1,plan:.8},update);$('low').onclick=()=>set({efm:.4,etm:.8,plan:.8},update);$('swap').onclick=()=>{which=which==='A'?'B':'A';update()};
"""
    page('caps', 'Move the limits', 'Which limit really stops the leg?', body, js, 'Leg A: 3 m along x, turn 90°. Leg B: 0.5 m along y, turn 170° about x.')

def hunt_calc():
    body = (buttons(('next', 'Next try'), ('all', 'All 24'), ('reset', 'Start again'), ('swap', 'Leg A / leg B'))
            + tiles(('n', 'Tries'), ('lo', 'lo (does not fit)'), ('hi', 'hi (fits)'), ('gap', 'Gap'))
            + VERDICT + '<div id="chart"></div><table><thead><tr><th>Try</th><th>Middle</th><th>Fits?</th></tr></thead><tbody id="rows"></tbody></table>')
    js = LEG + r"""
let which='A',n=0,L;
function start(){L=which==='A'?makeLeg(3,90,'z'):makeLeg(.5,170,'x');n=0;show()}
function show(){const lo=n?(L.rows[n-1][3]?L.rows[n-1][0]:L.rows[n-1][2]):0,hi=n?(L.rows[n-1][3]?L.rows[n-1][2]:L.rows[n-1][1]):L.T0,gap=hi-lo;
 put('n',String(n));put('lo',lo.toFixed(3)+' s');put('hi',hi.toFixed(3)+' s');put('gap',gap>=.001?gap.toFixed(3)+' s':(gap*1e6).toFixed(1)+' µs');
 put('verdict','Leg '+which+': '+(n===0?'starts at '+L.T0.toFixed(2)+' s.':n===24?'the answer is '+hi.toFixed(2)+' s.':'keep halving.'));tone('verdict','verdict '+(n===24?'green':'blue'));
 $('rows').innerHTML=L.rows.slice(Math.max(0,n-6),n).map((r,j)=>'<tr><td>'+(Math.max(0,n-6)+j+1)+'</td><td>'+r[2].toFixed(3)+' s</td><td class="'+(r[3]?'green':'red')+'">'+(r[3]?'Yes':'No')+'</td></tr>').join('');
 const X=t=>20+300*t/L.T0;$('chart').innerHTML=pic(58,'The range that is left',rect(20,16,300,14,'#9ca3af',.2)+rect(X(lo),16,Math.max(2,X(hi)-X(lo)),14,'#2563eb')+tx(20,48,'0 s')+tx(320,48,L.T0.toFixed(1)+' s','currentColor','end'));}
$('next').onclick=()=>{if(n<24){n++;show()}};$('all').onclick=()=>{n=24;show()};$('reset').onclick=start;$('swap').onclick=()=>{which=which==='A'?'B':'A';start()};start();
"""
    page('hunt', 'Play higher or lower', 'Halve the range, one try at a time.', body, js, 'The table shows the last six tries.')

def swap_calc():
    body = (slider('d', 'Distance', 3, 0.1, 4, 0.1) + slider('deg', 'Size of the turn', 90, 5, 180, 1) + check('b', 'Leg B shape: push along y, turn about x')
            + buttons(('A', 'Leg A'), ('B', 'Leg B'), ('spin', 'Big turn, short slide'))
            + tiles(('t0', 'v2.1 lasts'), ('t1', 'Balanced lasts'), ('da', 'Push acceleration'), ('dal', 'Twist acceleration'), ('rate', 'Top turn rate'), ('late', 'Late in v2.1'))
            + VERDICT + '<div id="chart"></div>')
    js = LEG + r"""
const pct=x=>(x>0?'+':'')+x.toFixed(0)+'%';
function update(){const L=makeLeg(num('d'),num('deg'),$('b').checked?'x':'z'),late=L.t0[0]>L.t0[1]?'push':'turn';
 put('t0',L.T0.toFixed(2)+' s');put('t1',L.T1.toFixed(2)+' s');put('da',pct(100*(L.a/L.a0-1)));put('dal',pct(100*(L.al/L.al0-1)));put('rate',L.rate(L.al0).toFixed(1)+' → '+L.rate(L.al).toFixed(1)+' °/s');put('late',late);
 const s=L.T0-L.T1;put('verdict',(s<.005?'Already balanced. ':'Saves '+s.toFixed(2)+' s. ')+(L.a>L.a0*1.001&&L.al>L.al0*1.001?'Both jobs speed up.':late==='push'?'The push was late, so it gets more.':'The turn was late, so it gets more.'));tone('verdict','verdict green');
 $('chart').innerHTML=twoBars([['v2.1',L.t0],['Balanced',L.t1]],'Push and turn times before and after balancing');}
sliders([['d',' m',1],['deg','°',0]],update);$('b').addEventListener('change',update);
const pick=(d,deg,b)=>{$('b').checked=b;set({d,deg},update)};$('A').onclick=()=>pick(3,90,false);$('B').onclick=()=>pick(.5,170,true);$('spin').onclick=()=>pick(.2,180,false);
"""
    page('swap', 'Balance a leg', 'Change the slide and the turn. See who was late.', body, js, 'From rest to rest. Planned motion only: no feedback, no noise.')

LABS = [
 ('Lab A — One line for leg A', 'The push sits at its cap, 0.02178 m/s². The slide is 3 m and the top speed 0.25 m/s. How long is the leg?',
  [('Cruise-only time: 3 / 0.25 = 12 s.', 'The trapezoid rule, turned round.'), ('Extra for speeding up and braking: 0.25 / 0.02178 = 11.48 s.', 'One ramp up and one down cost v / a in total.'), ('T = 12 + 11.48 = 23.48 s.', 'The balanced time.')]),
 ('Lab B — Pick the formula', 'The 90° turn (1.571 rad) must also take 23.48 s. Top turn rate 0.5 rad/s. What α does it need?',
  [('2 × 1.571 / 0.5 = 6.3 s.', 'The join for this turn.'), ('23.48 s is longer, so it is a triangle.', 'It never reaches 0.5 rad/s.'), ('α = 4 × 1.571 / 23.48² = 0.0114 rad/s².', 'A very gentle turn.')]),
 ('Lab C — One try of the hunt', 'lo = 21.29 s and hi = 28.39 s. The push cap is 0.02178 m/s². Leg A. What happens next?',
  [('Middle = 24.84 s.', 'Half way.'), ('24.84 s is past the join at 24 s: a = 4 × 3 / 24.84² = 0.0194.', 'Triangle.'), ('Under the cap, and the fans allow it: hi = 24.84.', 'It fits, so keep this half.')]),
 ('Lab D — Check the score sum', 'A run is 24.37 s faster. One second is worth 0.5 points. The notes report +12.18 pt.',
  [('24.37 × 0.5 = 12.19 pt.', 'It matches, within rounding.'), ('Any 24.37 s gain would score the same.', 'The rule makes the match.'), ('It does not show what saved the time.', 'For that, change one thing at a time.')]),
]

QUIZ = [
 ('A leg’s time is…', ['The longer of push and turn', 'Push plus turn', 'Always the push time'], 0, 'Both jobs run side by side.'),
 ('Push needs 28.4 s and turn 5.6 s. Balancing…', ['Raises the top speed', 'Slows the turn and gives the push more', 'Speeds up the turn'], 1, 'Spare fan room moves to the late job.'),
 ('Why can the dimmer not balance a leg?', ['It has too few steps', 'It only shrinks the twist', 'It keeps the push to twist ratio'], 2, 'One number scales both.'),
 ('need(d, v, T) returns…', ['The smallest acceleration that makes T', 'The largest safe acceleration', 'The busiest fan’s load'], 0, 'It is the ruler read backwards.'),
 ('If T is at least 2d/v, the motion is…', ['A trapezoid', 'A triangle', 'Impossible'], 1, 'It never reaches top speed.'),
 ('fits(mid) says no. The hunt then…', ['Stops', 'Tries a shorter time', 'Tries a longer time'], 2, 'lo moves up to mid.'),
 ('At the end, the planner uses…', ['hi, the last time that fitted', 'lo, the last time that failed', 'The first middle'], 0, 'hi always passed the check.'),
 ('On 1,000 random legs, removing the per-job caps…', ['Overloaded the fans', 'Changed no duration', 'Made most legs faster'], 1, 'The joint check already says no.'),
 ('Why is 181 mN wrong for leg A?', ['The robot is heavier', 'The inertia changes', 'The turn brings weaker headings, down to 87.6 mN'], 2, 'Use the weakest along the turn.'),
 ('A leg where the turn was late usually…', ['Gives the turn more, the push less', 'Gives the push more', 'Keeps both'], 0, 'Usual, not certain.'),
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
    ray(); need_calc(); caps_calc(); hunt_calc(); swap_calc(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
