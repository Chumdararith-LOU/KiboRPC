"""Generate the offline calculators, labs and quiz for Module 6.3 (each one HTML file)."""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.3'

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
const MASS=3.216,INERTIA=.0136,FMAX=.06,VMAX=.25,WMAX=.5,LIMIT=.8;
function load(F,T){const w=[F[0],F[1],F[2],T[0],T[1],T[2]];let lo=1e9,hi=-1e9;for(const r of ALLOC){let x=0;for(let i=0;i<6;i++)x+=r[i]*w[i];lo=Math.min(lo,x);hi=Math.max(hi,x)}return (hi-lo)/FMAX}
const bodyDir=th=>[Math.cos(th),-Math.sin(th),0];
function profile(d,v,a){if(d<=0)return [0,0,0,0];if(d>v*v/a){const ta=v/a,tc=(d-v*v/a)/v;return [ta,tc,v,2*ta+tc]}const ta=Math.sqrt(d/a);return [ta,0,a*ta,2*ta]}
function sample(t,a,p,stop=true){const [ta,tc,vp,T]=p;t=Math.min(Math.max(t,0),T);const S=vp*(ta+tc);if(stop&&t>=T)return [S,0,0,'arrived'];if(t<ta)return [.5*a*t*t,a*t,a,'speed up'];if(t<ta+tc)return [.5*a*ta*ta+vp*(t-ta),vp,0,'cruise'];const r=T-t;return [S-.5*a*r*r,a*r,-a,'brake']}
const need=(d,v,T)=>d<=0?0:T<=d/v?Infinity:2*d/T<=v?4*d/(T*T):v/(T-d/v);
function loadOf(ang,a,al){let worst=0;for(let j=0;j<9;j++){const dir=bodyDir(ang*j/8),F=dir.map(x=>x*MASS*a);for(const sf of [1,-1])for(const st of [1,-1])worst=Math.max(worst,load(F.map(x=>sf*x),[0,0,st*INERTIA*al]))}return worst}
function yawLeg(d,deg){const ang=deg*Math.PI/180;let cap=1e9;for(let j=0;j<9;j++)cap=Math.min(cap,1/load(bodyDir(ang*j/8),[0,0,0]));
 const tcap=1/load([0,0,0],[0,0,1]);let a=.6*cap/MASS,al=.35*tcap/INERTIA;const peak=loadOf(ang,a,al);let k=1;
 if(peak>LIMIT){let lo=0,hi=1;for(let i=0;i<14;i++){const mid=(lo+hi)/2;if(loadOf(ang,a*mid,al*mid)<=LIMIT)lo=mid;else hi=mid}k=Math.max(lo,.05)}
 a*=k;al*=k;const before={a,al,pp:profile(d,VMAX,a),pr:profile(ang,WMAX,al)};before.T=Math.max(before.pp[3],before.pr[3]);
 const fits=T=>{const x=need(d,VMAX,T),y=need(ang,WMAX,T);if(x>.8*cap/MASS||y>.8*tcap/INERTIA||loadOf(ang,x,y)>LIMIT)return null;return [x,y]};
 let after=before;if(fits(before.T)){let lo=0,hi=before.T;for(let i=0;i<24;i++){const mid=(lo+hi)/2;if(mid>0&&fits(mid))hi=mid;else lo=mid}const [x,y]=fits(hi);
  after={a:Math.max(x,1e-6),al:Math.max(y,1e-6)};after.pp=profile(d,VMAX,after.a);after.pr=profile(ang,WMAX,after.al);after.T=Math.max(after.pp[3],after.pr[3])}
 return {ang,cap,peak,k,before,after}}
function graph(label,xmax,ymin,ymax,series,xunit,yunit){const X=x=>36+292*x/xmax,Y=y=>126-94*(Math.max(ymin,Math.min(ymax,y))-ymin)/(ymax-ymin);
 let o='<path d="M36 26V126M36 '+Y(0)+'H328" stroke="currentColor" opacity=".45" fill="none"/>'+tx(4,14,yunit)+tx(328,142,xmax.toFixed(0)+' '+xunit,'currentColor','end')+tx(36,142,'0')+tx(32,Y(ymax)+4,ymax.toFixed(ymax<10?1:0),'currentColor','end')+(ymin<0?tx(32,Y(ymin)+4,ymin.toFixed(ymin>-10?1:0),'currentColor','end'):'');
 for(const [pts,c,dash] of series){const step=Math.max(1,Math.floor(pts.length/200));o+='<polyline fill="none" stroke="'+c+'" stroke-width="2.5"'+(dash?' stroke-dasharray="'+dash+'"':'')+' points="'+pts.filter((_,i)=>i%step===0).map(p=>X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1)).join(' ')+'"/>'}
 return pic(148,label,o)}
const key=items=>'<p class="caption">'+items.map(([c,t])=>'<span style="color:'+c+'">■</span> '+t).join(' &nbsp; ')+'</p>';
const tone=(id,c)=>{$(id).className=c};
function sliders(spec,fn){for(const [id,unit,dp] of spec){const show=()=>put(id+'o',Number($(id).value).toFixed(dp)+unit);$(id).addEventListener('input',()=>{show();fn()});$(id)._show=show;show()}fn()}
function set(values,fn){for(const k in values){$(k).value=String(values[k]);$(k)._show()}fn()}
const tx=(x,y,s,c='currentColor',a='start')=>'<text x="'+x+'" y="'+y+'" font-size="12" fill="'+c+'" text-anchor="'+a+'">'+s+'</text>';
const cir=(x,y,r,f,s,d='')=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+f+'" stroke="'+s+'" stroke-width="2"'+(d?' stroke-dasharray="'+d+'"':'')+'/>';
const pic=(h,label,body)=>'<svg role="img" aria-label="'+label+'" viewBox="0 0 340 '+h+'" style="color:var(--t)" xmlns="http://www.w3.org/2000/svg">'+body+'</svg>';
"""
FIT = ("function fit(){try{if(window.frameElement)window.frameElement.style.height=Math.ceil(document.body.getBoundingClientRect().height+4)+'px'}catch(_){}}"
       "if(typeof ResizeObserver!=='undefined')new ResizeObserver(fit).observe(document.body);window.addEventListener('load',fit);window.addEventListener('resize',fit);")

def page(name, title, task, body, js, caption):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{name}.html').write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{escape(title)}</title><style>{CSS}</style></head><body><main><h2>{escape(title)}</h2><p class="task">{escape(task)}</p>'
        f'{body}<p class="caption">{escape(caption)}</p></main><script>{COMMON}{SHARED}{js}{FIT}</script></body></html>\n')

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

SHARED = r'''
const bars=(rows,full,label)=>{let o='';rows.forEach(([name,v,c,op],i)=>{const y=14+i*34;o+=tx(4,y,name)+'<rect x="4" y="'+(y+5)+'" width="'+Math.max(1,270*v/full)+'" height="14" fill="'+c+'" fill-opacity="'+op+'"/>'+tx(8+270*v/full,y+17,v.toFixed(1)+' s')});return pic(rows.length*34+8,label,o)};
'''

def player():
    body = (slider('d', 'Length of the leg', 6.39, 0.1, 7, 0.01) + slider('deg', 'Size of the turn (yaw)', 179, 5, 179, 1) + slider('pct', 'Time, share of the leg', 0, 0, 100, 1)
            + check('bal', 'Balanced (v2.4)', True) + buttons(('goal', 'The goal leg'), ('hop', 'A 10 cm hop'), ('mid', 'Half-way'))
            + tiles(('t', 'Time'), ('s', 'Distance along'), ('head', 'Turned so far'), ('v', 'Speed'), ('dur', 'Whole leg lasts'), ('phase', 'Sliding phase'))
            + VERDICT + '<div id="chart"></div>')
    js = r'''
let cacheKey='',cache=null;
function update(){const d=num('d'),deg=num('deg'),key=d+'/'+deg;if(key!==cacheKey){cache=yawLeg(d,deg);cacheKey=key}
 const p=$('bal').checked?cache.after:cache.before,t=p.T*num('pct')/100,[s,v,,phase]=sample(t,p.a,p.pp),[th]=sample(t,p.al,p.pr);
 put('t',t.toFixed(1)+' s');put('s',s.toFixed(2)+' m');put('head',(th*180/Math.PI).toFixed(0)+'°');put('v',(v*100).toFixed(1)+' cm/s');put('dur',p.T.toFixed(2)+' s');put('phase',phase);
 const gap=Math.abs(p.pp[3]-p.pr[3]);put('verdict',gap<.05?'Push and turn finish together.':p.pp[3]>p.pr[3]?'The turn ends '+gap.toFixed(1)+' s early.':'The slide ends '+gap.toFixed(1)+' s early.');tone('verdict','verdict '+(gap<.05?'green':'orange'));
 const x=30+280*s/d,c=Math.cos(th),n=Math.sin(th),P=[[16,0],[-11,12],[-11,-12]].map(([a,b])=>(x+a*c-b*n).toFixed(1)+','+(45-(a*n+b*c)).toFixed(1)).join(' ');
 $('chart').innerHTML=pic(90,'Robot on its line, seen from above','<path d="M30 45H310" stroke="currentColor" opacity=".4" stroke-dasharray="5 4"/>'+'<polygon points="'+P+'" fill="#2563eb"/>'+tx(30,84,'start')+tx(310,84,'finish','currentColor','end'));}
sliders([['d',' m',2],['deg','°',0],['pct','%',0]],update);$('bal').addEventListener('change',update);
$('goal').onclick=()=>set({d:6.39,deg:179},update);$('hop').onclick=()=>set({d:.1,deg:179},update);$('mid').onclick=()=>set({pct:50},update);
'''
    page('leg-player', 'Fly one leg', 'Drag the time. Watch where the robot is and which way it points.', body, js,
         'A yaw turn, line along the station’s x. Planned motion only: no feedback, no noise.')

def shortway():
    body = (slider('g', 'Turn asked, to the left', 270, 0, 359, 1) + buttons(('a', '90°'), ('b', '270°'), ('c', '181°'), ('d0', '179°'))
            + tiles(('w', 'dq’s last number'), ('flown', 'Turn flown'), ('dir', 'Direction')) + VERDICT + '<div id="chart"></div>')
    js = r'''
function update(){const g=num('g'),w=Math.cos(g*Math.PI/360),flip=w<-1e-12,flown=flip?360-g:g,dir=flown===0?'none':flown===180?'either':flip?'right':'left';
 put('w',w.toFixed(3));put('flown',flown.toFixed(0)+'°');put('dir',dir);
 put('verdict',flown===180?'A tie: both ways are 180°.':flip?'Negative: flip the signs and go the other way.':'Not negative: keep it.');tone('verdict','verdict '+(flown===180?'red':flip?'orange':'green'));
 const P=(a,r)=>[(170+r*Math.cos(a*Math.PI/180)).toFixed(1),(80-r*Math.sin(a*Math.PI/180)).toFixed(1)];
 const sweep=flip?-flown:flown,pts=[];for(let i=0;i<=60;i++)pts.push(P(sweep*i/60,62).join(','));
 $('chart').innerHTML=pic(170,'Dial showing the way flown',cir(170,80,55,'none','#9ca3af')+'<polyline fill="none" stroke="#16a34a" stroke-width="4" points="'+pts.join(' ')+'"/>'+'<path d="M170 80L'+P(0,55).join(' ')+'" stroke="currentColor" stroke-width="2"/>'+'<path d="M170 80L'+P(g,55).join(' ')+'" stroke="#2563eb" stroke-width="3"/>'+tx(240,84,'start')+tx(4,164,'blue: finish · green: way flown'));}
sliders([['g','°',0]],update);$('a').onclick=()=>set({g:90},update);$('b').onclick=()=>set({g:270},update);$('c').onclick=()=>set({g:181},update);$('d0').onclick=()=>set({g:179},update);
'''
    page('short-way', 'Which way round?', 'Find the turn where the answer changes side.', body, js, 'One turn about one axis.')

def brake():
    body = (slider('dist', 'Length of the line', 6.39, 0.1, 7, 0.01) + slider('a', 'Planned acceleration', 0.02182, 0.005, 0.03, 0.00001) + slider('t', 'Clock time', 30, 0, 80, 0.5)
            + check('stop', 'Return zeros once the leg is over', True) + buttons(('goal', 'Goal leg'), ('late', '30 s after the end'), ('short', 'Too short to cruise'))
            + tiles(('phase', 'Branch'), ('s', 'Distance'), ('v', 'Speed'), ('acc', 'Acceleration, m/s²'), ('left', 'Time left'), ('T', 'Leg lasts'))
            + VERDICT + '<div id="chart"></div>')
    js = r'''
function update(){const d=num('dist'),a=num('a'),t=num('t'),p=profile(d,VMAX,a),stop=$('stop').checked,[s,v,acc,phase]=sample(t,a,p,stop),over=t>=p[3];
 put('phase',phase);put('s',s.toFixed(2)+' m');put('v',(v*100).toFixed(1)+' cm/s');put('acc',(acc+0).toFixed(4));put('left',Math.max(0,p[3]-t).toFixed(1)+' s');put('T',p[3].toFixed(1)+' s');
 const bad=over&&acc!==0;put('verdict',bad?'Parked, but the plan still says brake!':over?'Parked. The plan asks for nothing.':p[1]===0?'No cruise: the line is too short.':'In flight.');tone('verdict','verdict '+(bad?'red':over?'green':'blue'));
 const n=200,xm=Math.max(p[3]*1.2,t);const pts=[];for(let i=0;i<=n;i++){const x=xm*i/n;pts.push([x,sample(x,a,p,stop)[1]*100])}
 $('chart').innerHTML=graph('Planned speed against time',xm,0,27,[[pts,'#2563eb'],[[[Math.min(t,xm),0],[Math.min(t,xm),27]],'#d97706','4 3']],'s','speed, cm/s')+key([['#2563eb','speed'],['#d97706','the clock']]);}
sliders([['dist',' m',2],['a',' m/s²',4],['t',' s',1]],update);$('stop').addEventListener('change',update);
$('goal').onclick=()=>set({dist:6.39,a:.02182,t:30},update);$('late').onclick=()=>{$('stop').checked=false;set({dist:6.39,a:.02182,t:67},update)};$('short').onclick=()=>set({dist:1,a:.02182,t:5},update);
'''
    page('count-from-end', 'Count from the end', 'Go past the end. Then untick the box.', body, js, 'The sliding part of one leg.')

def budget():
    body = (slider('a', 'Push asked, as acceleration', 0.01636, 0, 0.03, 0.00001) + slider('al', 'Twist asked', 0.2108, 0, 0.25, 0.0001) + slider('f', 'How far round the turn', 38, 0, 100, 1)
            + buttons(('first', 'First plan'), ('fixed', 'After scaling'), ('noturn', 'No twist'))
            + tiles(('c1', '+push +twist'), ('c2', '+push −twist'), ('c3', '−push +twist'), ('c4', '−push −twist'), ('worst', 'Worst of all 36'), ('k', 'Scale needed'))
            + VERDICT + '<div id="chart"></div>')
    js = r'''
const ANG=179*Math.PI/180;
function update(){const a=num('a'),al=num('al'),dir=bodyDir(ANG*num('f')/100),F=dir.map(x=>x*MASS*a),T=[0,0,INERTIA*al];
 const c=[[1,1],[1,-1],[-1,1],[-1,-1]].map(([x,y])=>load(F.map(v=>x*v),T.map(v=>y*v)));c.forEach((v,i)=>put('c'+(i+1),(v*100).toFixed(1)+'%'));
 const w=loadOf(ANG,a,al),k=w>LIMIT?LIMIT/w:1;put('worst',(w*100).toFixed(1)+'%');put('k',k.toFixed(3));
 put('verdict',w>1?'Over a fan’s limit: it cannot be flown.':w>LIMIT+1e-9?'Over the 80% budget: shrink both.':'Inside the budget.');tone('verdict','verdict '+(w>1?'red':w>LIMIT+1e-9?'orange':'green'));
 const full=Math.max(w,1),X=v=>6+326*v/full;
 $('chart').innerHTML=pic(70,'Worst fan load against the 80 percent budget',tx(6,14,'busiest fan, worst case')+'<rect x="6" y="22" width="'+(326*w/full)+'" height="20" fill="'+(w>1?'#dc2626':w>LIMIT+1e-9?'#d97706':'#16a34a')+'"/>'+'<path d="M'+X(.8)+' 18V48" stroke="currentColor" stroke-width="3" stroke-dasharray="4 3"/>'+tx(X(.8),62,'80%','currentColor','middle'));}
sliders([['a',' m/s²',4],['al',' rad/s²',3],['f','%',0]],update);
$('first').onclick=()=>set({a:.01636,al:.2108},update);$('fixed').onclick=()=>set({a:.01489,al:.1919},update);$('noturn').onclick=()=>set({al:0},update);
'''
    page('fan-budget', 'Spend the fan budget', 'Get the worst case under 80%. Watch the four sign tiles.', body, js,
         'The goal leg’s line and 179° yaw, with JAXA’s public fan layout.')

def balance():
    body = (slider('d', 'Length of the leg', 6.39, 0.1, 7, 0.01) + slider('deg', 'Size of the turn (yaw)', 179, 5, 179, 1)
            + buttons(('goal', 'The goal leg'), ('hop', 'A 10 cm hop'), ('short', '1 m and 90°'))
            + tiles(('before', 'Leg before'), ('after', 'Leg after'), ('saved', 'Saved'), ('push', 'Push acceleration'), ('turn', 'Turn acceleration'), ('k', 'First scale k'))
            + VERDICT + '<div id="chart"></div>')
    js = r'''
function update(){const L=yawLeg(num('d'),num('deg')),b=L.before,a=L.after;
 put('before',b.T.toFixed(2)+' s');put('after',a.T.toFixed(2)+' s');put('saved',(b.T-a.T).toFixed(2)+' s');put('push',b.a.toFixed(4)+' → '+a.a.toFixed(4));put('turn',b.al.toFixed(3)+' → '+a.al.toFixed(4));put('k',L.k.toFixed(3));
 const up=a.a>b.a*1.001,down=a.a<b.a*.999,hurry=a.al>b.al*1.001,ease=a.al<b.al*.999;put('verdict',up&&ease?'The push speeds up. The turn takes it easy.':down&&hurry?'The turn speeds up. The push takes it easy.':up&&hurry?'Both can go a little faster.':'Little to trade here.');tone('verdict','verdict '+(up&&ease||down&&hurry?'blue':'orange'));
 const full=Math.max(b.pp[3],b.pr[3])*1.02;
 $('chart').innerHTML=bars([['push, before',b.pp[3],'#2563eb',.45],['turn, before',b.pr[3],'#d97706',.45],['push, after',a.pp[3],'#2563eb',1],['turn, after',a.pr[3],'#d97706',1]],full,'Push and turn times before and after balancing');}
sliders([['d',' m',2],['deg','°',0]],update);
$('goal').onclick=()=>set({d:6.39,deg:179},update);$('hop').onclick=()=>set({d:.1,deg:179},update);$('short').onclick=()=>set({d:1,deg:90},update);
'''
    page('balance', 'Balance a leg', 'Find a leg where the turn has to hurry.', body, js, 'A yaw turn, line along the station’s x. JAXA’s public fan layout.')

LABS = [
 ('Lab A — Shrink to fit', 'The first plan puts 87.9% of a fan’s limit on the busiest fan. The budget is 80%. The plan pushes at 0.0164 m/s². What do you fly?',
  [('k = 0.8 / 0.879 = 0.91.', 'Load grows in step with the order.'), ('0.0164 × 0.91 = 0.0149 m/s².', 'The push.'), ('The twist is scaled by the same 0.91.', 'Both together, so the shape stays.')]),
 ('Lab B — Is there a cruise?', 'A 3 m leg. You accelerate at 0.02 m/s². Top speed is 0.25 m/s. How long does it take?',
  [('v² / a = 0.0625 / 0.02 = 3.125 m.', 'The length needed to reach top speed and stop.'), ('3 m is shorter: no cruise.', 'A triangle, not a trapezoid.'), ('T = 2 √(3 / 0.02) = 24.5 s.', 'Half speeding up, half braking.')]),
 ('Lab C — Run it backwards', 'You must cover 4 m in exactly 30 s, top speed 0.25 m/s. What acceleration is needed?',
  [('2d / T = 0.27 m/s, above 0.25.', 'So there must be a cruise.'), ('Time to spare: 30 − 4/0.25 = 14 s.', 'That is what accelerating costs.'), ('a = 0.25 / 14 = 0.0179 m/s².', 'This is _need.')]),
 ('Lab D — Which way?', 'You are asked to turn 300° to the left. What will the robot do?',
  [('dq’s last number is cos 150° = −0.87.', 'Half the angle.'), ('It is negative: flip all four numbers.', 'Same finish.'), ('It turns 60° to the right.', 'The short way.')]),
]

QUIZ = [
 ('What goes into a Leg?', ['A start pose and an end pose', 'A list of fan speeds', 'The judge’s score'], 0, 'Place and attitude, twice.'),
 ('When does a leg end?', ['When the slide ends', 'When the slower of the two ends', 'When the turn ends'], 1, 'They start together.'),
 ('During one single-axis turn, the axis stays fixed…', ['Only on the robot', 'Only in the room', 'On the robot and in the room'], 2, 'Points on the axis do not move.'),
 ('dq’s last number is negative. You…', ['Flip all four numbers', 'Flip only the last', 'Refuse the leg'], 0, 'Same attitude, shorter way.'),
 ('Why look at 9 attitudes?', ['The mass changes', 'The push the fans can give changes as you turn', 'The line bends'], 1, 'The line is fixed; the robot turns under it.'),
 ('With this fan layout, flipping the push alone…', ['Doubles the busiest fan’s load', 'Leaves the busiest fan’s load the same', 'Stops the twist'], 1, 'Each fan has a twin.'),
 ('Full order loads a fan to 120%. The budget is 80%. Scale by…', ['0.67', '0.80', '0.40'], 0, '0.8 / 1.2.'),
 ('On a long leg, balancing…', ['Eases the push and hurries the turn', 'Eases the turn so the push can go faster', 'Raises both to 100%'], 1, 'The idle part slows down.'),
 ('A trapezoid leg lasts…', ['2 √(d / a)', 'd / v', 'd / v + v / a'], 2, 'Cruise time plus the cost of speeding up.'),
 ('After the leg ends, the planned acceleration should be…', ['Zero', 'Minus a', 'Plus a'], 0, 'You are parked.'),
]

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
    player(); shortway(); brake(); budget(); balance(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
