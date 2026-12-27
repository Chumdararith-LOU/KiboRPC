"""Generate the offline calculators, labs and quiz for Module 6.6 (each one HTML file)."""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.6'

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
const $=id=>document.getElementById(id);const put=(id,s)=>{$(id).textContent=s};const num=id=>Number($(id).value);
const tone=(id,c)=>{$(id).className=c};
function sliders(spec,fn){for(const [id,unit,dp] of spec){const show=()=>put(id+'o',Number($(id).value).toFixed(dp)+unit);$(id).addEventListener('input',()=>{show();fn()});$(id)._show=show;show()}fn()}
function set(values,fn){for(const k in values){$(k).value=String(values[k]);$(k)._show()}fn()}
const tx=(x,y,s,c='currentColor',a='start')=>'<text x="'+x+'" y="'+y+'" font-size="12" fill="'+c+'" text-anchor="'+a+'">'+s+'</text>';
const pic=(h,label,body)=>'<svg role="img" aria-label="'+label+'" viewBox="0 0 340 '+h+'" style="color:var(--t)" xmlns="http://www.w3.org/2000/svg">'+body+'</svg>';
const key=items=>'<p class="caption">'+items.map(([c,t])=>'<span style="color:'+c+'">■</span> '+t).join(' &nbsp; ')+'</p>';
const rect=(x,y,w,h,f,op=1)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" fill="'+f+'" fill-opacity="'+op+'"/>';
const TAU=.1,KP=1.44,KD=2.16,RAD=Math.PI/180;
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

# labelled horizontal bars: rows of [label, value, colour, text]
BARS = r"""
const hbars=(rows,full,label)=>{let o='';rows.forEach(([name,v,c,t],i)=>{const y=4+20*i;o+=tx(4,y+11,name)+rect(108,y,166,13,'#9ca3af',.18)+rect(108,y,Math.max(v>0?1:0,166*Math.min(v,full)/full),13,c)+tx(336,y+11,t,'currentColor','end')});return pic(8+20*rows.length,label,o)};
const lim=(x,c)=>Math.max(-c,Math.min(c,x));
"""

def delay():
    body = (slider('v', 'Speed', 0.25, 0, 0.25, 0.01) + slider('a', 'Acceleration', 0, 0, 0.056, 0.002) + slider('ms', 'Delay', 100, 0, 300, 10)
            + slider('w', 'Turn rate', 0.5, 0, 0.5, 0.01)
            + buttons(('cruise', 'Cruise'), ('speeding', 'Speeding up'), ('parked', 'Parked'), ('twice', 'Twice the delay'))
            + tiles(('mm', 'Position error'), ('pm', 'Share of 50 mm'), ('deg', 'Heading error'), ('pd', 'Share of 6°'), ('pp', 'Phase, position loop'), ('pt', 'Phase, turning loop'))
            + VERDICT + '<div id="chart"></div>')
    js = BARS + r"""
const cross=(kp,kd)=>Math.sqrt((kd*kd+Math.sqrt(kd**4+4*kp*kp))/2);
function update(){const v=num('v'),a=num('a'),t=num('ms')/1000,w=num('w'),mm=(v*t+.5*a*t*t)*1000,deg=w*t/RAD;
 put('mm',mm.toFixed(2)+' mm');put('pm',(mm/50*100).toFixed(0)+'%');put('deg',deg.toFixed(2)+'°');put('pd',(deg/6*100).toFixed(0)+'%');
 put('pp',(cross(KP,KD)*t/RAD).toFixed(1)+'°');put('pt',(cross(6.25,4.5)*t/RAD).toFixed(1)+'°');
 put('verdict',mm<.005&&deg<.005?'Nothing is moving: old news is still true.':Math.max(mm/50,deg/6)>=1?'The delay alone eats the whole margin.':Math.max(mm/50,deg/6)>=.4?'A big bite out of the margin.':'A small bite out of the margin.');
 tone('verdict','verdict '+(mm<.005&&deg<.005?'green':Math.max(mm/50,deg/6)>=1?'red':'orange'));
 $('chart').innerHTML=hbars([['position',mm,'#2563eb',mm.toFixed(1)+' of 50 mm'],['heading',deg*50/6,'#d97706',deg.toFixed(2)+' of 6°']],50,'Error as a share of the report margin');}
sliders([['v',' m/s',2],['a',' m/s²',3],['ms',' ms',0],['w',' rad/s',2]],update);
$('cruise').onclick=()=>set({v:.25,a:0,ms:100,w:.5},update);$('speeding').onclick=()=>set({v:.25,a:.034,ms:100,w:.5},update);$('parked').onclick=()=>set({v:0,a:0,ms:100,w:0},update);$('twice').onclick=()=>set({v:.25,a:0,ms:200,w:.5},update);
"""
    page('delay', 'What the delay costs', 'Move the delay and the speed.', body, js, 'Phase is measured at each loop’s crossover frequency.')

def replay():
    body = (slider('v0', 'Speed in the old report', 0.2, 0, 0.25, 0.01) + slider('a1', 'Orders 1 and 2', 0.034, -0.056, 0.056, 0.002)
            + slider('a2', 'Orders 3, 4 and 5', 0.034, -0.056, 0.056, 0.002) + check('quad', 'Keep the ½aΔt² term', True)
            + buttons(('notes', 'Speeding up'), ('brake', 'Brake halfway'), ('coast', 'Coast'))
            + tiles(('moved', 'Moved since the report'), ('speed', 'Speed now'), ('raw', 'Error without replay'), ('lost', 'Lost by dropping ½aΔt²'))
            + VERDICT + '<div id="chart"></div>')
    js = r"""
function run(v,acc,quad){let p=0;const pts=[[0,0]];for(let i=0;i<5;i++){const a=acc[i],dt=.02;p+=v*dt+(quad?.5*a*dt*dt:0);v+=a*dt;pts.push([20*(i+1),p*1000])}return {p:p*1000,v,pts}}
function update(){const v0=num('v0'),a1=num('a1'),a2=num('a2'),acc=[a1,a1,a2,a2,a2],q=$('quad').checked,r=run(v0,acc,q),full=run(v0,acc,true),cut=run(v0,acc,false);
 put('moved',r.p.toFixed(3)+' mm');put('speed',r.v.toFixed(4)+' m/s');put('raw',Math.abs(full.p).toFixed(2)+' mm');put('lost',Math.abs(full.p-cut.p).toFixed(3)+' mm');
 put('verdict',Math.abs(full.p)<.005?'Nothing moved, so there is nothing to rebuild.':'The replay recovers '+Math.abs(full.p).toFixed(1)+' mm that the report does not show.');tone('verdict','verdict green');
 const top=Math.max(14,...r.pts.map(x=>x[1])),bot=Math.min(0,...r.pts.map(x=>x[1])),X=t=>40+2.8*t,Y=m=>120-100*(m-bot)/(top-bot);
 let o='<path d="M40 14V124M40 '+Y(0)+'H328" stroke="currentColor" opacity=".45" fill="none"/>'+tx(4,10,'mm moved')+tx(34,Y(0)+4,'0','currentColor','end')+tx(34,Y(top)+4,top.toFixed(0),'currentColor','end')+tx(328,140,'100 ms','currentColor','end')+tx(40,140,'old report');
 o+='<polyline fill="none" stroke="#2563eb" stroke-width="2.5" points="'+r.pts.map(([t,m])=>X(t)+','+Y(m).toFixed(1)).join(' ')+'"/>';r.pts.forEach(([t,m])=>o+='<circle cx="'+X(t)+'" cy="'+Y(m).toFixed(1)+'" r="3.5" fill="#2563eb"/>');
 $('chart').innerHTML=pic(146,'Distance rebuilt, order by order',o);}
sliders([['v0',' m/s',2],['a1',' m/s²',3],['a2',' m/s²',3]],update);$('quad').addEventListener('change',update);
$('notes').onclick=()=>set({v0:.2,a1:.034,a2:.034},update);$('brake').onclick=()=>set({v0:.2,a1:.034,a2:-.034},update);$('coast').onclick=()=>set({v0:.2,a1:0,a2:0},update);
"""
    page('replay', 'Replay the diary', 'Five orders of 20 ms each, since the old report.', body, js, 'One direction only.')

def wish():
    body = (slider('w', 'Wished, in the diary window', 0.05, -0.45, 0.45, 0.001) + slider('c', 'Fan limit', 0.03, 0.011, 0.056, 0.001)
            + slider('base', 'What the loop wants, before the diary', 0.02, -0.45, 0.45, 0.001)
            + buttons(('notes', 'The notes’ 60% case'), ('deep', 'Deep in the limit'), ('brake', 'Braking'), ('free', 'Within the limit'))
            + tiles(('sent', 'Sent in the window'), ('dv', 'Speed error of a wished diary'), ('o1', 'Next order, sent diary'), ('o2', 'Next order, wished diary'))
            + VERDICT + '<div id="chart"></div>')
    js = BARS + r"""
function update(){const w=num('w'),c=num('c'),base=num('base'),real=lim(w,c),dv=(w-real)*TAU,o1=lim(base-KD*TAU*real,c),o2=lim(base-KD*TAU*w,c),d=Math.abs(o1-o2);
 put('sent',real.toFixed(3)+' m/s²');put('dv',(Math.abs(dv)*1000).toFixed(1)+' mm/s');put('o1',o1.toFixed(4));put('o2',o2.toFixed(4));
 put('verdict',Math.abs(w-real)<1e-9?'Nothing was cut, so both diaries agree.':d<.00005?'The diaries differ, but the next order is the same.':'The next order changes by '+d.toFixed(4)+' m/s².');
 tone('verdict','verdict '+(d<.00005?'green':'orange'));
 const full=Math.max(c,.0001);$('chart').innerHTML=hbars([['sent diary',Math.abs(o1),'#16a34a',o1.toFixed(4)],['wished diary',Math.abs(o2),'#d97706',o2.toFixed(4)]],full,'Size of the next order with each diary')+'<p class="caption">A full bar is the fan limit. A minus sign means braking.</p>';}
sliders([['w',' m/s²',3],['c',' m/s²',3],['base',' m/s²',3]],update);
$('notes').onclick=()=>set({w:.05,c:.03,base:.02},update);$('deep').onclick=()=>set({w:.43,c:.022,base:.43},update);$('brake').onclick=()=>set({w:.05,c:.03,base:-.005},update);$('free').onclick=()=>set({w:.02,c:.03,base:.02},update);
"""
    page('wish', 'Wish or command?', 'When does a diary of wishes change the next order?', body, js, 'Position loop, kd = 2.16, delay 0.1 s, the diary window held at one value.')

def ledger():
    body = (slider('v', 'Speed', 0.25, 0, 0.25, 0.01) + slider('a', 'Order size', 0.034, 0, 0.056, 0.002) + slider('f', 'Unseen push', 140, 0, 200, 10)
            + slider('gap', 'Gap between reports', 50, 5, 100, 5) + check('stamp', 'Replay from the pose’s own time stamp')
            + buttons(('notes', 'The notes’ case'), ('jaxa', 'JAXA’s 200 Hz'), ('rest', 'Parked'))
            + tiles(('lag', 'Fan lag'), ('push', 'Push'), ('wait', 'Waiting pose, worst'), ('ratio', 'Correction to largest'))
            + VERDICT + '<div id="chart"></div>')
    js = BARS + r"""
function update(){const v=num('v'),a=num('a'),f=num('f')/1000,gap=num('gap')/1000,lag=a*.01*TAU*1000,push=.5*(f/3.216)*TAU*TAU*1000,wait=$('stamp').checked?0:v*gap*1000,corr=(v*TAU+.5*a*TAU*TAU)*1000,big=Math.max(lag,push,wait);
 put('lag',lag.toFixed(3)+' mm');put('push',push.toFixed(3)+' mm');put('wait',wait.toFixed(2)+' mm');put('ratio',big>0?(corr/big).toFixed(0)+' to 1':'nothing left');
 put('verdict',big===0?'Nothing left over.':'Largest: '+(big===wait?'the waiting pose.':big===push?'the unseen push.':'fan lag.'));tone('verdict','verdict '+(big<1?'green':big<5?'orange':'red'));
 $('chart').innerHTML=hbars([['fan lag',lag,'#d97706',lag.toFixed(2)+' mm'],['push',push,'#d97706',push.toFixed(2)+' mm'],['waiting pose',wait,'#dc2626',wait.toFixed(2)+' mm']],Math.max(big,1),'Errors left after the replay');}
sliders([['v',' m/s',2],['a',' m/s²',3],['f',' mN',0],['gap',' ms',0]],update);$('stamp').addEventListener('change',update);
$('notes').onclick=()=>{$('stamp').checked=false;set({v:.25,a:.034,f:140,gap:50},update)};$('jaxa').onclick=()=>{$('stamp').checked=false;set({v:.25,a:.034,f:140,gap:5},update)};$('rest').onclick=()=>set({v:0,a:0,f:0},update);
"""
    page('ledger', 'The blind spots', 'Which error is the biggest?', body, js, 'Sizes over one 0.1 s window. The push size assumes it lasts the whole window.')

LOOP = r"""
const DT=.001,TICK=20,AMAX=.181/3.216;
function reference(t){const d=3,vmax=.25,acc=.034,ta=vmax/acc,tc=(d-vmax*vmax/acc)/vmax,T=2*ta+tc;if(t<=0)return [0,0,0];if(t>=T)return [d,0,0];if(t<ta)return [.5*acc*t*t,acc*t,acc];if(t<ta+tc)return [.5*acc*ta*ta+vmax*(t-ta),vmax,0];const r=T-t;return [d-.5*acc*r*r,acc*r,-acc]}
const legTime=3/.25+.25/.034;
function replayHist(hist,from,now,p,v){for(let i=0;i<hist.length;i++){const [tc,a]=hist[i],end=i+1<hist.length?hist[i+1][0]:now,beg=Math.max(tc,from);if(end<=beg)continue;const dt=end-beg;const p2=p+v*dt+.5*a*dt*dt;v=v+a*dt;p=p2}return [p,v]}
function fly(mode,navMs,delayMs,scale){const n=Math.round((legTime+6)/DT),xs=new Float64Array(n+1),vs=new Float64Array(n+1);let p=0,v=0,act=0,cmd=0,sample=[0,0,-delayMs*DT];const hist=[];let track=0,est=0,atEnd=null;const trace=[];
 for(let k=0;k<n;k++){const t=k*DT;xs[k]=p;vs[k]=v;
  if(k%navMs===0){const j=Math.max(0,k-delayMs);sample=[xs[j],vs[j],(k-delayMs)*DT]}
  if(k%TICK===0){const [pn,vn,stamp]=sample,[pr,vr,ar]=reference(t),from=mode==='now'?t-.1:stamp;while(hist.length&&hist[0][0]<from-.2)hist.shift();
   const [pe,ve]=mode==='none'?[pn,vn]:replayHist(hist,from,t,pn,vn),e=pr-pe;let vmax=.06;if(Math.abs(e)>.03)vmax=Math.max(.06,Math.min(.2,Math.sqrt(2*.4*AMAX*(Math.abs(e)-.03))));
   const vc=Math.max(-vmax,Math.min(vmax,KP/KD*e)),want=ar+KD*(vr+vc-ve);cmd=Math.max(-AMAX,Math.min(AMAX,want));hist.push([t,cmd]);
   est=Math.max(est,Math.abs(pe-p));if(t<=legTime)track=Math.max(track,Math.abs(p-pr));if(k%100===0)trace.push([t,p-pr])}
  act+=(cmd-act)*DT/.01;v+=scale*act*DT;p+=v*DT;
  if(atEnd===null&&t>=legTime+3)atEnd=Math.abs(p-3)}
 return {track:track*1000,est:est*1000,atEnd:atEnd*1000,trace}}
"""

def loop():
    body = (slider('nav', 'Gap between reports', 50, 5, 100, 5) + slider('dl', 'True delay', 100, 0, 300, 20) + slider('sc', 'True push ÷ computed push', 1, 0.6, 1.2, 0.001)
            + buttons(('hz20', '20 Hz'), ('hz200', 'JAXA 200 Hz'), ('lies', 'Three lies'), ('true', 'All true'))
            + tiles(('t0', 'No prediction'), ('t1', 'Replay from now'), ('t2', 'Replay from stamp'), ('e1', 'Position estimate error, from now'), ('end', '3 s after the leg, from now'))
            + VERDICT + '<div id="chart"></div>')
    js = LOOP + r"""
function update(){const nav=num('nav'),dl=num('dl'),sc=num('sc'),r=['none','now','stamp'].map(m=>fly(m,nav,dl,sc));
 r.forEach((x,i)=>put('t'+i,x.track.toFixed(1)+' mm'));put('e1',r[1].est.toFixed(2)+' mm');put('end',r[1].atEnd.toFixed(2)+' mm');
 const gain=r[1].track-r[2].track;put('verdict',gain>1?'The stamp saves '+gain.toFixed(1)+' mm over “now − 0.1”.':gain<-1?'Here the stamp does worse than “now − 0.1”.':'Stamp and “now − 0.1” do about the same.');tone('verdict','verdict '+(gain>1?'orange':'green'));
 const all=r.flatMap(x=>x.trace.map(q=>q[1]*1000)),top=Math.max(10,...all),bot=Math.min(-2,...all),X=t=>40+288*t/(legTime+6),Y=m=>130-112*(m-bot)/(top-bot);
 let o='<path d="M40 16V132M40 '+Y(0).toFixed(1)+'H328" stroke="currentColor" opacity=".45" fill="none"/>'+tx(4,11,'ahead of the plan, mm')+tx(34,Y(0)+4,'0','currentColor','end')+tx(34,Y(top)+4,top.toFixed(0),'currentColor','end')+tx(328,148,(legTime+6).toFixed(0)+' s','currentColor','end');
 ['#dc2626','#d97706','#16a34a'].forEach((c,i)=>o+='<polyline fill="none" stroke="'+c+'" stroke-width="2" points="'+r[i].trace.map(([t,m])=>X(t).toFixed(1)+','+Y(m*1000).toFixed(1)).join(' ')+'"/>');
 $('chart').innerHTML=pic(154,'Distance from the plan over the leg, three controllers',o)+key([['#dc2626','no prediction'],['#d97706','from now − 0.1'],['#16a34a','from the stamp']]);}
sliders([['nav',' ms',0],['dl',' ms',0],['sc','',3]],update);
$('hz20').onclick=()=>set({nav:50},update);$('hz200').onclick=()=>set({nav:5},update);$('lies').onclick=()=>set({nav:50,dl:200,sc:.739},update);$('true').onclick=()=>set({nav:50,dl:100,sc:1},update);
"""
    page('loop', 'Fly the toy loop', 'Three controllers fly the same 3 m leg.', body, js, 'A toy in one direction, not your simulator. Largest distance from the plan during the leg.')

LABS = [
 ('Lab A — Cost of the delay', 'The robot moves at 0.15 m/s and turns at 0.3 rad/s. The report is 0.1 s old. How wrong is it?',
  [('Position: 0.15 × 0.1 = 15 mm.', 'Speed times delay.'), ('Heading: 0.3 × 0.1 = 0.03 rad = 1.72°.', 'Turn rate times delay.'), ('That is 30% of 50 mm and 29% of 6°.', 'Share of each margin.')]),
 ('Lab B — Replay one order', 'Old report: speed 0.10 m/s. One order of −0.02 m/s² held for 0.1 s. Where is the robot now?',
  [('0.10 × 0.1 = 10 mm.', 'Coasting.'), ('½ × (−0.02) × 0.1² = −0.1 mm.', 'The braking term.'), ('9.9 mm further on, at 0.098 m/s.', 'Add them; then update the speed.')]),
 ('Lab C — Wish against sent', 'The diary window holds wishes of 0.080 m/s². The fans sent 0.056. How big is the speed error?',
  [('0.080 − 0.056 = 0.024 m/s².', 'The part that never happened.'), ('0.024 × 0.1 = 2.4 mm/s.', 'Over the window.'), ('2.16 × 0.0024 = 0.0052 m/s².', 'Its pull on the next order, if that order is under the limit.')]),
 ('Lab D — The waiting pose', 'Speed 0.2 m/s. The delay is 0.1 s. The pose arrived 30 ms ago. What is left over?',
  [('True age: 100 + 30 = 130 ms.', 'Delay plus waiting.'), ('The code replays 100 ms: 20 mm.', 'It assumes 0.1 s.'), ('Left over: 0.2 × 0.030 = 6 mm.', 'The waiting part.')]),
]

QUIZ = [
 ('At 0.25 m/s, a report 0.1 s old is behind by…', ['25 mm', '2.5 mm', '250 mm'], 0, 'Speed times delay.'),
 ('Why can the controller rebuild the gap?', ['It reads the sensor faster', 'It wrote every order in that gap', 'It predicts the pushes'], 1, 'It replays its own record.'),
 ('The diary stores…', ['The order after the fan limit', 'The order before the limit', 'The old reports'], 0, 'What was sent.'),
 ('Why keep orders older than t_nav?', ['To average out noise', 'Because reports are 0.2 s late', 'The first order needed began before it'], 2, 'It was still being held.'),
 ('The speed bias is removed…', ['After the replay', 'Before the replay', 'Only when parked'], 1, 'Or it leaks into position.'),
 ('Why take the gyro part out?', ['It does not change the turn rate', 'It is sensor noise', 'The fans cannot make it'], 0, 'It only cancels the spinning-top effect.'),
 ('With reports at 20 Hz, the biggest leftover is…', ['Fan lag', 'A small push', 'The waiting pose'], 2, 'Up to 12.5 mm.'),
 ('The abort check reads…', ['The replayed pose', 'The raw pose', 'The plan only'], 1, 'So a wrong replay cannot hide drift.'),
 ('A parked robot’s delay error is…', ['25 mm', 'Zero', 'Half the margin'], 1, 'Old news is still true.'),
 ('In the toy at 200 Hz, using the stamp…', ['Changes almost nothing', 'Makes it 16 times better', 'Makes it worse'], 0, 'The pose barely waits.'),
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
    delay(); replay(); wish(); ledger(); loop(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
