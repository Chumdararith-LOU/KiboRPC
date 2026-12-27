"""Generate the offline calculators, labs and quiz for Module 6.8 (each one HTML file)."""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.8'

CSS = ('*{box-sizing:border-box}html{color-scheme:light dark}'
 ':root{--t:#20252c;--bg:#fff;--line:#cad1da;--soft:#f5f6f8;--muted:#56616c;--g:#15803d;--o:#b45309;--r:#dc2626;--b:#2563eb}'
 '@media(prefers-color-scheme:dark){:root{--t:#f1f1f1;--bg:#1b1d21;--line:#454b56;--soft:#25272c;--muted:#b5bcc5;--g:#62c77f;--o:#e9ab51;--r:#f27373;--b:#7da5ff}}'
 'body{margin:0;font:16px/1.5 system-ui,sans-serif;color:var(--t);background:var(--bg)}'
 'main{border:1px solid var(--line);border-radius:12px;padding:14px}h2{font-size:1.1rem;margin:0 0 6px}p{margin:8px 0}'
 '.task,.caption{font-size:.92rem;color:var(--muted)}'
 'label{display:flex;justify-content:space-between;gap:8px;font-size:.92rem;margin-top:10px}label b{white-space:nowrap}'
 'input[type=range]{width:100%;accent-color:#2563eb;margin:4px 0}'
 'select{display:block;width:100%;font:inherit;padding:6px 8px;margin:4px 0;border:1px solid var(--line);border-radius:8px;background:var(--soft);color:var(--t)}'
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
const MASS=3.216,INERTIA=[.0136245,.0139967,.0130568],FMAX=.06,RAD=Math.PI/180;
function fans(F,T){const w=[F[0],F[1],F[2],T[0],T[1],T[2]];const x=ALLOC.map(r=>r.reduce((s,v,i)=>s+v*w[i],0));const lo=Math.min(...x);return x.map(v=>v-lo)}
const load=(F,T)=>Math.max(...fans(F,T))/FMAX;
const ZERO=[0,0,0];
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

# the toy of return_model.py, in the browser
LIB = r"""
const M=3.216,CAP={weakest:.071,y:.09955,z:.1222,x:.181},NAME={weakest:'weakest',y:'sideways',z:'up or down',x:'nose first'};
const capSpeed=(d,cap,eta=.4,vmax=.2)=>(eta<=0||d<=.03)?.06:Math.max(.06,Math.min(vmax,Math.sqrt(2*eta*cap/M*(d-.03))));
function command(d,v,cap,eta,vmax,share){let vc=1.44/2.16*d;const c=capSpeed(Math.abs(d),cap,eta,vmax);if(Math.abs(vc)>c)vc=Math.sign(vc)*c;const lim=share*cap/M;return Math.max(-lim,Math.min(lim,2.16*(vc-v)))}
function fly(d0,cap,eta,vmax,share,secs){const dt=.002;let d=d0,v=0,act=0,a=0,over=0,settle=0;const tr=[];
 for(let k=0;k<Math.round(secs/dt);k++){const t=k*dt;if(k%10===0){a=command(d,v,cap,eta,vmax,share);if(Math.abs(d)>.05)settle=t;if(k%250===0)tr.push([t,d])}
  act+=(a-act)*dt/.01;v+=act*dt;d-=v*dt;over=Math.max(over,-d)}return {over,settle,tr}}
function shove(cap,F,secs){const dt=.002;let x=0,v=0,act=0,a=0,peak=0,cross=null,end=null;const tr=[];
 for(let k=0;k<Math.round(90/dt);k++){const t=k*dt;if(k%10===0){a=command(x,-v,cap,.4,.2,.95);if(k%250===0)tr.push([t,x])}
  act+=(a-act)*dt/.01;if(end===null&&t>=secs)end=[x,v];v+=((t<secs?F/M:0)-act)*dt;x+=v*dt;if(cross===null&&x>=2)cross=t;peak=Math.max(peak,x)}return {end,peak,cross,tr}}
function lines(sets,xmax,ymin,ymax,unit,label,xunit){const X=t=>36+292*t/xmax,Y=y=>118-104*(y-ymin)/(ymax-ymin);
 let o='<path d="M36 14V120M36 '+Y(0).toFixed(1)+'H328" stroke="currentColor" opacity=".45" fill="none"/>'+tx(4,10,unit)+tx(32,Y(0)+4,'0','currentColor','end')+tx(32,Y(ymax)+11,ymax.toFixed(ymax<10?1:0),'currentColor','end')+tx(328,136,xmax+' '+xunit,'currentColor','end');
 sets.forEach(([pts,col])=>o+='<polyline fill="none" stroke="'+col+'" stroke-width="2" points="'+pts.filter(p=>p[0]<=xmax).map(([t,y])=>X(t).toFixed(1)+','+Y(y).toFixed(1)).join(' ')+'"/>');
 return pic(142,label,o)}
const cm=x=>(x*100).toFixed(1)+' cm',hbars=(rows,full,label)=>{let o='';rows.forEach(([name,v,c,t],i)=>{const y=4+20*i;o+=tx(4,y+11,name)+rect(108,y,152,13,'#9ca3af',.18)+rect(108,y,Math.max(v>0?1:0,152*Math.min(v,full)/full),13,c)+tx(336,y+11,t,'currentColor','end')});return pic(8+20*rows.length,label,o)};
"""

def select(i, label, options):
    return (f'<label for="{i}">{escape(label)}</label><select id="{i}">'
            + ''.join(f'<option value="{v}">{escape(t)}</option>' for v, t in options) + '</select>')

DIRS = (('y', 'sideways'), ('weakest', 'weakest'), ('z', 'up or down'), ('x', 'nose first'))

def curve():
    body = (select('dir', 'Direction', DIRS) + slider('d', 'Distance from the line', 56, 3, 200, 1) + slider('eta', 'RET_ETA (0 = switched off)', 0.4, 0, 0.8, 0.05)
            + slider('vm', 'RET_VMAX', 0.2, 0.1, 0.3, 0.01) + buttons(('b15', '15 cm'), ('b56', '56 cm'), ('b100', '1 m'), ('off', 'Old code'))
            + tiles(('ask', 'Speed asked'), ('cp', 'Cap'), ('used', 'Speed used')) + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const k=$('dir').value,d=num('d')/100,eta=num('eta'),vm=num('vm'),ask=2/3*d,c=capSpeed(d,CAP[k],eta,vm),used=Math.min(ask,c);
 put('ask',cm(ask)+'/s');put('cp',cm(c)+'/s');put('used',cm(used)+'/s');
 const zone=ask<=c+1e-9?'Spring':c<=.06+1e-9?'Floor':c>=vm-1e-9?'Ceiling':'Curve';put('verdict',zone+' decides.');tone('verdict','verdict '+(zone==='Curve'?'green':'orange'));
 const pts=[],ref=[];for(let i=0;i<=200;i++){pts.push([i,100*Math.min(2/3*i/100,capSpeed(i/100,CAP[k],eta,vm))]);ref.push([i,100*Math.min(2/3*i/100,.06)])}
 const top=Math.max(8,vm*100+2),X=36+292*num('d')/200,Y=118-104*used*100/top;
 $('chart').innerHTML=lines([[ref,'#9ca3af'],[pts,'#2563eb']],200,0,top,'cm/s','Speed used against distance','cm').replace('</svg>','<circle cx="'+X.toFixed(1)+'" cy="'+Y.toFixed(1)+'" r="4" fill="#dc2626"/></svg>')+key([['#2563eb','this setting'],['#9ca3af','old 6 cm/s cap']]);}
sliders([['d',' cm',0],['eta','',2],['vm',' m/s',2]],update);$('dir').addEventListener('change',update);
const to=v=>{$('dir').value='y';set(v,update)};
$('b15').onclick=()=>to({d:15,eta:.4,vm:.2});$('b56').onclick=()=>to({d:56,eta:.4,vm:.2});$('b100').onclick=()=>to({d:100,eta:.4,vm:.2});$('off').onclick=()=>to({d:100,eta:0,vm:.2});
"""
    page('curve', 'The stopping chart', 'Pick a distance. See who sets the speed.', body, js, 'Capacities from JAXA’s fan layout.')

def race():
    body = (select('dir', 'Direction', DIRS) + slider('d', 'Start distance', 56, 10, 190, 1) + buttons(('b15', '15 cm'), ('b42', '42 cm'), ('b56', '56 cm'), ('b100', '1 m'))
            + tiles(('t0', 'Old cap'), ('t1', 'With curve'), ('sv', 'Saved')) + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const k=$('dir').value,d=num('d')/100,a=fly(d,CAP[k],0,.2,.95,60),b=fly(d,CAP[k],.4,.2,.95,60),s=a.settle-b.settle;
 put('t0',a.settle.toFixed(1)+' s');put('t1',b.settle.toFixed(1)+' s');put('sv',s.toFixed(1)+' s');
 put('verdict',s<.05?'No gain at this distance.':'The curve is quicker.');tone('verdict','verdict '+(s<.05?'orange':'green'));
 const xmax=Math.max(5,Math.ceil(a.settle/5)*5+5),f=r=>r.tr.map(([t,y])=>[t,y*100]);
 $('chart').innerHTML=lines([[f(a),'#9ca3af'],[f(b),'#2563eb']],xmax,-5,num('d'),'cm to go','Distance to the line against time','s')+key([['#2563eb','with curve'],['#9ca3af','old cap']]);}
sliders([['d',' cm',0]],update);$('dir').addEventListener('change',update);
const to=d=>{$('dir').value='y';set({d},update)};
$('b15').onclick=()=>to(15);$('b42').onclick=()=>to(42);$('b56').onclick=()=>to(56);$('b100').onclick=()=>to(100);
"""
    page('race', 'Old cap against the curve', 'Start at rest off the line. Which gets back first?', body, js, 'Toy, quiet turn. Time until it stays within 5 cm.')

def budget():
    body = (slider('t', 'Turn’s share of a fan', 0.57, 0, 0.57, 0.01) + slider('eta', 'RET_ETA', 0.4, 0.2, 0.8, 0.05)
            + buttons(('quiet', 'Quiet turn'), ('full', 'Full turn'), ('bold', '0.65, full'))
            + tiles(('pl', 'Push share left'), ('r', 'R'), ('mn', 'Sideways push')) + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const t=num('t'),eta=num('eta'),p=.95-t,R=eta/p;
 put('pl',p.toFixed(2));put('r',R.toFixed(2));put('mn',(p*CAP.y*1000).toFixed(1)+' mN');
 put('verdict',R<=1?'The promise can be kept.':R<=1.1?'A little too bold.':'Far too bold.');tone('verdict','verdict '+(R<=1?'green':R<=1.1?'orange':'red'));
 $('chart').innerHTML=hbars([['turn',t,'#d97706',t.toFixed(2)],['push left',p,'#16a34a',p.toFixed(2)],['assumed',eta,'#2563eb',eta.toFixed(2)]],.95,'Turn share, push share left and assumed braking');}
sliders([['t','',2],['eta','',2]],update);
$('quiet').onclick=()=>set({t:0,eta:.4},update);$('full').onclick=()=>set({t:.57,eta:.4},update);$('bold').onclick=()=>set({t:.57,eta:.65},update);
"""
    page('budget', 'The brake budget', 'Give the turn its share. What is left for braking?', body, js, 'Sideways, where the two shares simply add.')

def overshoot():
    body = (slider('d', 'Start distance', 100, 20, 200, 1) + slider('eta', 'RET_ETA (0 = old cap)', 0.65, 0, 0.8, 0.05) + slider('vm', 'RET_VMAX', 0.25, 0.1, 0.3, 0.01)
            + check('hot', 'Turn takes its full share', True) + buttons(('b40', '0.40 / 0.20'), ('b65', '0.65 / 0.25'), ('old', 'Old cap'))
            + tiles(('R', 'R'), ('fs', 'Formula: at speed'), ('fr', 'Formula: from rest'), ('toy', 'Toy, from rest'))
            + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const d=num('d')/100,eta=num('eta'),vm=num('vm'),share=$('hot').checked?.38:.95,R=eta/share,at=(R-1)*d-R*.03,rest=((R-1)*d-2*R*.03)/(1+R);
 const x=fly(d,CAP.y,eta,vm,share,90);
 put('R',eta?R.toFixed(2):'off');put('fs',eta?cm(Math.max(0,at)):'—');put('fr',eta?cm(Math.max(0,rest)):'—');put('toy',cm(x.over));
 put('verdict',x.over<.005?'No overshoot.':x.over<=.05?'Past the line, inside 5 cm.':'Outside the 5 cm margin.');tone('verdict','verdict '+(x.over<=.05?'green':'red'));
 const low=Math.min(-10,...x.tr.map(p=>p[1]*100));
 $('chart').innerHTML=lines([[x.tr.map(([t,y])=>[t,y*100]),'#2563eb']],60,low,num('d'),'cm to go','Distance to the line against time','s');}
sliders([['d',' cm',0],['eta','',2],['vm',' m/s',2]],update);$('hot').addEventListener('change',update);
const to=v=>{$('hot').checked=true;set(v,update)};
$('b40').onclick=()=>to({d:100,eta:.4,vm:.2});$('b65').onclick=()=>to({d:100,eta:.65,vm:.25});$('old').onclick=()=>to({d:100,eta:0,vm:.2});
"""
    page('overshoot', 'When the chart lies', 'Return sideways with less braking than the curve assumed.', body, js, 'Toy. Formulas ignore the floor and ceiling.')

def pulse():
    body = (select('dir', 'Direction', DIRS[:3]) + slider('f', 'Pulse force', 140, 60, 160, 1) + slider('s', 'Pulse length', 16, 4, 20, 0.5)
            + buttons(('side', 'Sideways'), ('up', 'Up or down'), ('weak', 'Weakest'), ('short', '10 s'))
            + tiles(('tb', '½at² at pulse end'), ('end', 'Toy: at pulse end'), ('pk', 'Toy: farthest'), ('cr', 'Passes 2 m at'))
            + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const k=$('dir').value,F=num('f')/1000,s=num('s'),x=shove(CAP[k],F,s),tb=Math.max(0,.5*(F-.95*CAP[k])/M*s*s);
 put('tb',tb.toFixed(2)+' m');put('end',x.end[0].toFixed(2)+' m');put('pk',x.peak.toFixed(2)+' m');put('cr',x.cross===null?'never':x.cross.toFixed(1)+' s');
 put('verdict',x.cross===null?'Stays inside the abort line.':'Abort: past 2 m.');tone('verdict','verdict '+(x.cross===null?'green':'red'));
 $('chart').innerHTML=lines([[x.tr,'#dc2626'],[[[0,2],[40,2]],'#9ca3af']],40,0,Math.max(3,Math.ceil(x.peak)),'m','Distance from the line against time','s')+key([['#dc2626','robot'],['#9ca3af','2 m abort line']]);}
sliders([['f',' mN',0],['s',' s',1]],update);$('dir').addEventListener('change',update);
const to=(k,f,s)=>{$('dir').value=k;set({f,s},update)};
$('side').onclick=()=>to('y',140,16);$('up').onclick=()=>to('z',140,16);$('weak').onclick=()=>to('weakest',140,16);$('short').onclick=()=>to('y',140,10);
"""
    page('pulse', 'After the pulse', 'Shove the robot. Where does it really end up?', body, js, 'Toy, steady force, quiet turn, no walls.')

LABS = [
 ('Lab A — Read the chart', 'Sideways, 42 cm off. What speed may the robot use?',
  [('Assumed braking: 0.4 × 0.0996 ÷ 3.216 = 0.01239 m/s².', 'RET_ETA times capacity over mass.'), ('Curve: √(2 × 0.01239 × 0.39) = 9.8 cm/s.', 'Distance less the 3 cm reserve.'), ('Asked: 28 cm/s. Used: 9.8 cm/s.', 'The smaller one.')]),
 ('Lab B — Find a crossover', 'Up or down, where does the curve take over from the floor?',
  [('a = 0.4 × 0.1222 ÷ 3.216 = 0.0152 m/s².', 'The assumed braking.'), ('0.06² ÷ (2 × 0.0152) = 0.118 m.', 'Stopping distance from the floor speed.'), ('Add the reserve: 15 cm.', 'Inside that, the floor decides.')]),
 ('Lab C — A bolder setting', 'RET_ETA is 0.5 and the turn is full. Already at speed 1 m out, how far past?',
  [('R = 0.5 ÷ 0.38 = 1.32.', 'Assumed over real.'), ('(R − 1) × 1 = 0.316 m.', 'The growing part.'), ('Take off R × 0.03: about 28 cm.', 'The reserve.')]),
 ('Lab D — The floor’s overshoot', 'At 6 cm/s with a full turn, how far does the robot need to stop, sideways?',
  [('a = 0.38 × 0.0996 ÷ 3.216 = 0.0118 m/s².', 'The real braking.'), ('0.06² ÷ (2 × 0.0118) = 15 cm.', 'Speed squared over twice the braking.'), ('The spring starts slowing at 9 cm, so about 6 cm too late.', 'That is the overshoot.')]),
]

QUIZ = [
 ('The allowed speed on the curve is…', ['√(2a(d − m))', 'a × (d − m)', 'd ÷ (2a)'], 0, 'Stopping distance, turned around.'),
 ('Inside 9 cm the speed comes from…', ['The square root curve', 'The spring, 0.667 × distance', 'The 20 cm/s ceiling'], 1, 'It asks for less than the floor.'),
 ('In the weakest direction the ceiling…', ['Acts first', 'Never acts before the abort', 'Is 6 cm/s'], 1, 'It would start at 2.30 m.'),
 ('A straight-line rule needs braking that…', ['Grows with distance', 'Stays the same', 'Shrinks with distance'], 0, 'It is k² times d.'),
 ('With a full turn, the push keeps at least…', ['0.95', '0.57', '0.38'], 2, '0.95 less 0.57.'),
 ('R above 1 means…', ['Real braking beats the assumption', 'The assumption beats real braking', 'The turn is quiet'], 1, 'The chart promises too much.'),
 ('The formula (R − 1)d − Rm assumes the robot is…', ['At rest', 'Already at curve speed', 'On the floor speed'], 1, 'From rest it goes much less far.'),
 ('With a full turn, the old 6 cm/s code goes past by about…', ['0 cm', '7 cm', '66 cm'], 1, 'The floor is already too fast.'),
 ('The notes’ pulse distances are…', ['The farthest point', 'Where the robot is when the pulse ends', 'The abort distances'], 1, 'It keeps moving after.'),
 ('Setting RET_ETA to 0…', ['Gives the old fixed cap', 'Removes every cap', 'Doubles the braking'], 0, 'A kill switch.'),
]

# Put each right answer in a chosen place, so it is not always in the same one.
PLACES = [1, 0, 2, 1, 2, 0, 1, 2, 0, 2]
def _move(choices, answer, place):
    shift = (place - answer) % len(choices)
    return choices[-shift:] + choices[:-shift] if shift else choices
QUIZ = [(q, _move(c, a, place), place, w) for (q, c, a, w), place in zip(QUIZ, PLACES)]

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
    curve(); race(); budget(); overshoot(); pulse(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
