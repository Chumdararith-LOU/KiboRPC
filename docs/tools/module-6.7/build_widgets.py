"""Generate the offline calculators, labs and quiz for Module 6.7 (each one HTML file)."""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.7'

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

# the notes' listings, in the browser
LIB = r"""
const KP=1.44,KD=2.16,KPA=6.25,KDA=4.5,KI=.4,IMAX=.02,CAPY=1/load([0,1,0],ZERO),CAPTZ=1/load(ZERO,[0,0,1]);
const hbars=(rows,full,label)=>{let o='';rows.forEach(([name,v,c,t],i)=>{const y=4+20*i;o+=tx(4,y+11,name)+rect(108,y,152,13,'#9ca3af',.18)+rect(108,y,Math.max(v>0?1:0,152*Math.min(v,full)/full),13,c)+tx(336,y+11,t,'currentColor','end')});return pic(8+20*rows.length,label,o)};
const retSpeed=(d,eta,vmax)=>d<=.03?.06:Math.max(.06,Math.min(vmax,Math.sqrt(2*eta*CAPY/MASS*(d-.03))));
function limit(F,T,order){if(load(F,T)<=.95)return [F,T];let first=order==='turn'?T:F,second=order==='turn'?F:T;const cap=.95*(order==='push-all'?1:.6),alone=a=>order==='turn'?load(ZERO,a):load(a,ZERO);
 if(alone(first)>cap){const k=cap/alone(first);first=first.map(x=>x*k)}
 let lo=0,hi=1;for(let n=0;n<20;n++){const mid=(lo+hi)/2,s=second.map(x=>x*mid),got=order==='turn'?load(s,first):load(first,s);if(got<=.95)lo=mid;else hi=mid}
 const s=second.map(x=>x*lo);return order==='turn'?[s,first]:[first,s]}
"""

def cap():
    body = (slider('d', 'Sideways error', 50, 3, 170, 1) + slider('eta', 'RET_ETA', 0.4, 0.2, 0.8, 0.05) + slider('vm', 'RET_VMAX', 0.2, 0.1, 0.3, 0.01)
            + buttons(('b3', '3 cm'), ('b9', '9 cm'), ('b50', '50 cm'), ('b165', '165 cm'))
            + tiles(('ask', 'Speed asked'), ('cp', 'Cap'), ('used', 'Speed used'), ('o1', 'Overshoot, with cap'), ('o0', 'Overshoot, without'), ('t1', 'Within 5 cm after'))
            + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function home(d,eta,vmax,capped){const dt=.002,amax=.95*CAPY/MASS;let p=d,v=0,act=0,a=0,over=0,last=0;const tr=[];
 for(let k=0;k<15000;k++){const t=k*dt;if(k%10===0){const e=-p;let vc=KP/KD*e;const c=capped?retSpeed(Math.abs(e),eta,vmax):1e9;if(Math.abs(vc)>c)vc=Math.sign(vc)*c;a=Math.max(-amax,Math.min(amax,KD*(vc-v)));if(Math.abs(p)>.05)last=t;if(k%100===0)tr.push([t,p])}
  act+=(a-act)*dt/.01;v+=act*dt;p+=v*dt;over=Math.max(over,-p)}return {over:over*1000,settle:last,tr}}
function update(){const d=num('d')/100,eta=num('eta'),vm=num('vm'),ask=KP/KD*d,c=retSpeed(d,eta,vm),used=Math.min(ask,c),a=home(d,eta,vm,true),b=home(d,eta,vm,false);
 put('ask',(ask*100).toFixed(1)+' cm/s');put('cp',(c*100).toFixed(1)+' cm/s');put('used',(used*100).toFixed(1)+' cm/s');put('o1',a.over.toFixed(1)+' mm');put('o0',b.over.toFixed(1)+' mm');put('t1',a.settle.toFixed(1)+' s');
 put('verdict',ask<=c+1e-9?'The cap does nothing here.':c>=vm-1e-9?'Capped at the top speed, RET_VMAX.':c<=.06+1e-9?'Capped at the floor, 6 cm/s.':'Capped by the braking curve.');tone('verdict','verdict '+(ask<=c+1e-9?'green':'orange'));
 const top=num('d'),bot=Math.min(-2,...b.tr.map(x=>x[1]*100),...a.tr.map(x=>x[1]*100)),X=t=>36+292*t/30,Y=m=>118-104*(m-bot)/(top-bot);
 let o='<path d="M36 14V120M36 '+Y(0).toFixed(1)+'H328" stroke="currentColor" opacity=".45" fill="none"/>'+tx(4,10,'error, cm')+tx(32,Y(0)+4,'0','currentColor','end')+tx(32,Y(top)+11,top.toFixed(0),'currentColor','end')+tx(328,136,'30 s','currentColor','end');
 [[b,'#dc2626'],[a,'#2563eb']].forEach(([r,col])=>o+='<polyline fill="none" stroke="'+col+'" stroke-width="2" points="'+r.tr.map(([t,m])=>X(t).toFixed(1)+','+Y(m*100).toFixed(1)).join(' ')+'"/>');
 $('chart').innerHTML=pic(142,'Error while returning, with and without the cap',o)+key([['#2563eb','with cap'],['#dc2626','without']]);}
sliders([['d',' cm',0],['eta','',2],['vm',' m/s',2]],update);
$('b3').onclick=()=>set({d:3,eta:.4,vm:.2},update);$('b9').onclick=()=>set({d:9,eta:.4,vm:.2},update);$('b50').onclick=()=>set({d:50,eta:.4,vm:.2},update);$('b165').onclick=()=>set({d:165,eta:.4,vm:.2},update);
"""
    page('cap', 'The speed cap', 'Start off the line, at rest. Watch the return.', body, js, 'Toy: sideways only, 10 ms fan lag, no delay, no trim.')

def trim():
    body = (slider('e', 'Position error', 1, 0, 8, 0.5) + slider('t', 'Time spent like that', 0.9, 0, 10, 0.1) + check('sat', 'Fans maxed out')
            + buttons(('b1', 'Learn the hum'), ('b5', 'Long wait'), ('far', 'Far off course'), ('max', 'Maxed out'))
            + tiles(('corr', 'Stored trim'), ('mn', 'As a force'), ('full', 'Time to the ceiling'), ('need', 'Time to learn 0.0037'))
            + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const e=num('e')/100,t=num('t'),off=$('sat').checked||e>=.05,corr=off?0:Math.min(IMAX,KI*e*t),rate=KI*e;
 put('corr',corr.toFixed(4)+' m/s²');put('mn',(corr*MASS*1000).toFixed(1)+' mN');put('full',off||rate===0?'never':(IMAX/rate).toFixed(1)+' s');put('need',off||rate===0?'never':(.0037/rate).toFixed(2)+' s');
 put('verdict',$('sat').checked?'Frozen: the fans are maxed out.':e>=.05?'Frozen: farther than 5 cm.':e===0?'No error, nothing to learn.':corr>=IMAX-1e-12?'At the ceiling.':'Filling.');tone('verdict','verdict '+(off?'orange':'green'));
 $('chart').innerHTML=hbars([['stored',corr,'#2563eb',corr.toFixed(4)],['disturbance',.0037,'#16a34a','0.0037'],['ceiling',IMAX,'#dc2626','0.0200']],IMAX,'Stored trim against the need and the ceiling');}
sliders([['e',' cm',1],['t',' s',1]],update);$('sat').addEventListener('change',update);
$('b1').onclick=()=>{$('sat').checked=false;set({e:1,t:.9},update)};$('b5').onclick=()=>{$('sat').checked=false;set({e:1,t:8},update)};$('far').onclick=()=>{$('sat').checked=false;set({e:6,t:5},update)};$('max').onclick=()=>{$('sat').checked=true;set({e:1,t:5},update)};
"""
    page('trim', 'The trim knob', 'Hold an error for a while. What does the integral store?', body, js, 'Assumes the error stays constant and starts from an empty integral.')

def frames():
    body = (slider('th', 'Attitude error', 30, 0, 90, 1) + slider('phi', 'Angle between error axis and turn axis', 90, 0, 90, 5)
            + slider('wr', 'Target turn rate', 0.5, 0, 0.5, 0.01) + slider('al', 'Target turn acceleration', 0.5, 0, 0.5, 0.01)
            + buttons(('across', '30° across'), ('along', '30° along'), ('small', '1° across'))
            + tiles(('r', 'Skip wr conversion: rate error'), ('a1', '…as a false order'), ('a2', 'alr left unconverted'), ('sh', 'Share of 0.5, wr skip'))
            + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const k=2*Math.sin(num('th')*RAD/2)*Math.sin(num('phi')*RAD),r=k*num('wr'),a1=KDA*r,a2=k*num('al');
 put('r',r.toFixed(3)+' rad/s');put('a1',a1.toFixed(3)+' rad/s²');put('a2',a2.toFixed(3)+' rad/s²');put('sh',(a1/.5*100).toFixed(0)+'%');
 put('verdict',a1<.0005&&a2<.0005?'No false order here.':a1>.5?'Skipping wr would swamp the plan.':'A small false order.');tone('verdict','verdict '+(a1>.5?'red':a1<.0005?'green':'orange'));
 $('chart').innerHTML=hbars([['skip wr',a1,'#dc2626',a1.toFixed(3)],['alr as is',a2,'#d97706',a2.toFixed(3)],['planned max',.5,'#2563eb','0.500']],Math.max(a1,.5),'False turn orders against the largest planned one, in rad/s²');}
sliders([['th','°',0],['phi','°',0],['wr',' rad/s',2],['al',' rad/s²',2]],update);
$('across').onclick=()=>set({th:30,phi:90,wr:.5,al:.5},update);$('along').onclick=()=>set({th:30,phi:0,wr:.5,al:.5},update);$('small').onclick=()=>set({th:1,phi:90,wr:.5,al:.5},update);
"""
    page('frames', 'Whose frame?', 'Tilt the robot and see what a skipped conversion orders.', body, js, 'The wr conversion is in the code. The alr conversion is the one missing from the listing.')

def limiter():
    body = (slider('f', 'Push asked (sideways)', 749, 0, 750, 1) + slider('tq', 'Turn asked (about z)', 11.75, 0, 16, 0.01)
            + buttons(('ca', 'Cycle A'), ('cb', 'Cycle B'), ('cc', 'Cycle C'), ('both', 'Both hot'), ('under', 'Just under'), ('over', 'Just over'))
            + tiles(('ld', 'Load asked'), ('sf', 'Push sent'), ('st', 'Turn sent'), ('sl', 'Load sent'))
            + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const F=[0,num('f')/1000,0],T=[0,0,num('tq')/1000],asked=load(F,T),[f,t]=limit(F,T,'turn');
 put('ld',asked.toFixed(2));put('sf',(f[1]*1000).toFixed(1)+' mN');put('st',(t[2]*1000).toFixed(2)+' mN·m');put('sl',load(f,t).toFixed(2));
 put('verdict',asked<=.95?'It all fits. Nothing is changed.':load(ZERO,T)>.57?'The turn is cut to its 0.57 share, then the push is fitted.':'The turn is kept. The push is cut.');tone('verdict','verdict '+(asked<=.95?'green':'orange'));
 const rows=[['turn first','turn','#16a34a'],['mirrored','push','#d97706'],['push takes all','push-all','#dc2626']].map(([n,o,c])=>{const [a,b]=limit(F,T,o);return [n,b[2]*1000,c,(a[1]*1000).toFixed(0)+' | '+(b[2]*1000).toFixed(2)]});
 $('chart').innerHTML='<p class="caption">Bars show torque sent. Numbers show push (mN) | torque (mN·m).</p>'+hbars(rows,CAPTZ*1000,'Torque sent by three limiter orders');}
sliders([['f',' mN',0],['tq',' mN·m',2]],update);
$('ca').onclick=()=>set({f:139,tq:0},update);$('cb').onclick=()=>set({f:749,tq:0},update);$('cc').onclick=()=>set({f:0,tq:11.75},update);$('both').onclick=()=>set({f:749,tq:11.75},update);$('under').onclick=()=>set({f:0,tq:7.77},update);$('over').onclick=()=>set({f:0,tq:7.8},update);
"""
    page('limiter', 'The master limiter', 'Ask for too much. See who is cut.', body, js, 'Uses JAXA’s fan layout. Your fans.load may differ.')

def cycle():
    body = (slider('y', 'Sideways offset', 3, 0, 100, 0.5) + slider('h', 'Heading error', 0, 0, 90, 1)
            + buttons(('ca', 'Cycle A'), ('cb', 'Cycle B'), ('cc', 'Cycle C'))
            + tiles(('vc', 'Approach speed used'), ('fa', 'Push asked'), ('wc', 'Turn speed used'), ('ta', 'Torque asked'), ('ld', 'Load asked'), ('sf', 'Push sent'), ('st', 'Torque sent'))
            + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const y=num('y')/100,h=num('h')*RAD,vc=Math.min(KP/KD*y,retSpeed(y,.4,.2)),Fw=MASS*KD*vc,wc=Math.min(KPA/KDA*h,.2),Tq=INERTIA[2]*KDA*wc;
 const F=[-Fw*Math.sin(h),-Fw*Math.cos(h),0],T=[0,0,Tq],ld=load(F,T),[f,t]=limit(F,T,'turn'),sent=Math.hypot(f[0],f[1]);
 put('vc',(vc*100).toFixed(1)+' cm/s');put('fa',(Fw*1000).toFixed(1)+' mN');put('wc',wc.toFixed(3)+' rad/s');put('ta',(Tq*1000).toFixed(2)+' mN·m');put('ld',ld.toFixed(2));put('sf',(sent*1000).toFixed(1)+' mN');put('st',(t[2]*1000).toFixed(2)+' mN·m');
 put('verdict',ld<=.95?'It fits.':'The limiter acts.');tone('verdict','verdict '+(ld<=.95?'green':'orange'));
 $('chart').innerHTML=fanBars(fans(f,t),'Force asked of each fan after the limit');}
sliders([['y',' cm',1],['h','°',0]],update);
$('ca').onclick=()=>set({y:3,h:0},update);$('cb').onclick=()=>set({y:50,h:0},update);$('cc').onclick=()=>set({y:0,h:90},update);
"""
    page('cycle', 'One cycle by machine', 'From an error to eight fans, at rest.', body, js, 'Robot at rest, target level, sideways offset in the world. No trim. Bars show what is sent.')

LABS = [
 ('Lab A — Cap and limit', 'The robot is at rest, 12 cm off sideways. What speed does it use, and what force is sent?',
  [('Asked: 0.667 × 0.12 = 8 cm/s. Cap: 6 cm/s.', 'The cap acts.'), ('Force asked: 3.216 × 2.16 × 0.06 = 417 mN.', 'Still far more than the fans have.'), ('Sent: 0.95 × 99.6 = 94.6 mN.', 'The limiter has the last word.')]),
 ('Lab B — A small turn', 'At rest, 5° off in heading about z. What torque is sent?',
  [('5° = 0.0873 rad. Turn speed: 1.389 × 0.0873 = 0.121 rad/s.', 'Under the 0.2 cap.'), ('Torque: 0.01306 × 4.5 × 0.121 = 7.12 mN·m.', 'Order, then torque.'), ('Load 7.12 ÷ 8.19 = 0.87, so all 7.12 is sent.', 'No limiter.')]),
 ('Lab C — Learning the hum', 'The error is a steady 2 cm. How long until the trim reaches 0.0037 m/s²?',
  [('Fill rate: 0.4 × 0.02 = 0.008 m/s² per second.', 'KI times error.'), ('0.0037 ÷ 0.008 = 0.46 s.', 'Need over rate.'), ('The ceiling 0.02 would take 2.5 s.', 'Over five times longer.')]),
 ('Lab D — Skipping a conversion', 'The error is 10°, across the turn axis. The target turns at 0.5 rad/s. You use wr as it is. What false order results?',
  [('2 × 0.5 × sin 5° = 0.087 rad/s.', 'Difference of two arrows.'), ('× 4.5 = 0.39 rad/s².', 'The turn gain.'), ('That is 78% of the largest planned order, 0.5.', 'Far from harmless.')]),
]

QUIZ = [
 ('The first two stations…', ['Remove the bias, then predict', 'Predict, then remove the bias', 'Limit, then record'], 0, 'An honest speed goes into the replay.'),
 ('With no cap, the velocity form is…', ['Stronger than PD', 'The same as PD with feedforward', 'Free of position error'], 1, 'It is algebra.'),
 ('The 6 cm/s floor means the cap acts only beyond…', ['3.75 cm', '9 cm', '1.64 m'], 1, 'Below that, 0.667 × error is under 6 cm/s.'),
 ('Without the cap, a 50 cm return…', ['Overshoots by about 11 cm', 'Is faster and clean', 'Is unchanged'], 0, 'In the toy.'),
 ('The integral clamp changes…', ['Only the output', 'The stored value too', 'The gains'], 1, 'So it can turn back at once.'),
 ('Which quantity is used without conversion?', ['wr', 'the force', 'alr'], 2, 'As written in the listing.'),
 ('When the fans are full, which is fitted first?', ['The turn', 'The push', 'The trim'], 0, 'Up to 0.57 of a fan.'),
 ('Asked turn load goes from 0.949 to 0.951. Torque sent…', ['Rises a little', 'Drops to 4.67 mN·m', 'Stays the same'], 1, 'The share rule starts.'),
 ('The diary records…', ['The order before the limit', 'The order after the limit', 'The report'], 1, 'What the robot actually got.'),
 ('"Fans at limit 0%" means…', ['Never limited', 'Under 1% of cycles', 'The fans are off'], 1, 'Whole-number division.'),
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
    cap(); trim(); frames(); limiter(); cycle(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
