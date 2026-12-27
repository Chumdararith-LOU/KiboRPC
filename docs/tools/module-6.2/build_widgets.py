"""Generate the offline calculators, labs and quiz for Module 6.2 (each one HTML file)."""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.2'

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
const clamp=(x,l)=>Math.max(-l,Math.min(l,x));
const KP=1.44,KD=2.16,MASS=3.216,IMAX=.02,HZ=50,DT=1/HZ,LAG=.01;
const retCap=(d,cap,eta)=>d<=.03+1e-6?.06:Math.max(.06,Math.min(.2,Math.sqrt(2*(eta*cap/MASS)*(d-.03))));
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

def spring():
    body = (slider('wn', 'Stiffness number ωn', 1.2, 0.4, 3, 0.01) + slider('z', 'Damping ζ', 0.9, 0, 2, 0.01) + slider('lag', 'Fan lag', 10, 0, 600, 10)
            + buttons(('notes', 'This course'), ('jaxa', 'JAXA’s gains'), ('ring', 'Spring alone'))
            + tiles(('past', 'Goes past by'), ('rise', 'Rise, 10–90%'), ('settle', 'Settled within 2%'), ('gains', 'kp and kd'))
            + VERDICT + '<div id="chart"></div>')
    js = r'''
function run(kp,kd,lag){let x=0,v=0,a=0,t=0,t10=null,t90=null,peak=0,settle=0;const dt=.001,pts=[[0,10]];
 while(t<20){const cmd=kp*(1-x)-kd*v;a=lag===0?cmd:a+(cmd-a)*Math.min(1,dt/lag);v+=a*dt;x+=v*dt;t+=dt;if(t10===null&&x>=.1)t10=t;if(t90===null&&x>=.9)t90=t;peak=Math.max(peak,x);if(Math.abs(1-x)>.02)settle=t;if(t<=10)pts.push([t,(1-x)*10])}
 return {rise:t90===null?null:t90-t10,settle,over:Math.max(0,peak-1),pts}}
function update(){const wn=num('wn'),z=num('z'),lag=num('lag')/1000,kp=wn*wn,kd=2*z*wn,r=run(kp,kd,lag),ringing=r.settle>19.9;
 put('past',(r.over*10).toFixed(2)+' cm');put('rise',r.rise===null?'over 20 s':r.rise.toFixed(2)+' s');put('settle',ringing?'not in 20 s':r.settle.toFixed(2)+' s');put('gains',kp.toFixed(2)+' and '+kd.toFixed(2));
 const bad=ringing,wob=r.over>.02,slow=r.settle>6;
 put('verdict',bad?'It does not settle.':wob?'It settles, but swings past the mark.':slow?'Calm, but slow.':'Quick and calm.');tone('verdict','verdict '+(bad?'red':wob||slow?'orange':'green'));
 $('chart').innerHTML=graph('Distance from the mark over 10 seconds',10,-10,10,[[r.pts,'#2563eb']],'s','cm from the mark');}
sliders([['wn','',2],['z','',2],['lag',' ms',0]],update);
$('notes').onclick=()=>set({wn:1.2,z:.9,lag:10},update);$('jaxa').onclick=()=>set({wn:.79,z:.71,lag:10},update);$('ring').onclick=()=>set({wn:1.2,z:0,lag:0},update);
'''
    page('spring-damper', 'Tune the spring and the shock absorber', 'Start 10 cm off. Find a setting that never settles.', body, js,
         'One axis, no fan limit, no lids. A model.')

def tick():
    body = (slider('e', 'How far the line is from you', 10, -100, 100, 1) + slider('v', 'Your speed toward the line', 2, -20, 20, 1)
            + slider('ar', 'Plan’s acceleration (the map)', 0, -0.03, 0.03, 0.001) + slider('cap', 'Most force the fans give that way', 0.181, 0.077, 0.181, 0.001)
            + buttons(('trace', 'Lesson trace'), ('small', '1 cm, at rest'), ('jump', '1 m jump'))
            + tiles(('asked', 'Speed asked'), ('lid', 'After the lid'), ('a', 'Acceleration, m/s²'), ('f', 'Force'), ('sent', 'Share sent'))
            + VERDICT + '<div id="chart"></div>')
    js = r'''
function update(){const e=num('e')/100,v=num('v')/100,ar=num('ar'),cap=num('cap'),lid=retCap(Math.abs(e),cap,.4),asked=KP/KD*e,vc=clamp(asked,lid),a=ar+KD*(vc-v),F=MASS*a,s=Math.abs(F)<=cap?1:cap/Math.abs(F);
 put('asked',(asked*100).toFixed(1)+' cm/s');put('lid',(vc*100).toFixed(1)+' cm/s');put('a',a.toFixed(3));put('f',(F*1000).toFixed(0)+' mN');put('sent',(s*100).toFixed(0)+'%');
 put('verdict',s>=1?'The fans can send this order.':'Too big: the order is shrunk to fit.');tone('verdict','verdict '+(s>=1?'green':'orange'));
 const k=300/Math.max(Math.abs(F),cap),bar=(y,val,c)=>'<rect x="10" y="'+y+'" width="'+(val*k)+'" height="18" fill="'+c+'"/>';
 $('chart').innerHTML=pic(100,'Force asked against force the fans can give',tx(10,14,'asked')+bar(20,Math.abs(F),s>=1?'#16a34a':'#d97706')+tx(10,60,'fans can give')+bar(68,cap,'#2563eb'));}
sliders([['e',' cm',0],['v',' cm/s',0],['ar',' m/s²',3],['cap',' N',3]],update);
$('trace').onclick=()=>set({e:10,v:2,ar:0,cap:.181},update);$('small').onclick=()=>set({e:1,v:0,ar:0,cap:.181},update);$('jump').onclick=()=>set({e:100,v:0,ar:0,cap:.181},update);
'''
    page('one-tick', 'Give one order', 'Make the order small enough to send whole.', body, js,
         'One axis, one tick, plan speed zero, no bucket. The lid uses the example η = 0.4.')

def follow():
    body = (slider('ar', 'Plan’s acceleration', 0.03, 0.005, 0.03, 0.001) + check('usea', 'The map sends acceleration', True) + check('usev', 'The map sends speed', True)
            + buttons(('full', 'Full map'), ('noa', 'No acceleration'), ('none', 'No map at all'))
            + tiles(('behind', 'Farthest behind'), ('past', 'Farthest past the end')) + VERDICT + '<div id="chart"></div>')
    js = r'''
function run(ar,useA,useV){const D=1.5,peak=Math.min(.2,Math.sqrt(ar*D)),ta=peak/ar,tc=(D-ar*ta*ta)/peak,total=2*ta+tc,n=Math.floor((total+8)/DT);let x=0,v=0,behind=0,past=0;const pts=[];
 for(let i=0;i<n;i++){const t=i*DT;let pr,vr,a0;if(t<ta){pr=.5*ar*t*t;vr=ar*t;a0=ar}else if(t<ta+tc){pr=.5*ar*ta*ta+peak*(t-ta);vr=peak;a0=0}else if(t<total){const l=total-t;pr=D-.5*ar*l*l;vr=ar*l;a0=-ar}else{pr=D;vr=0;a0=0}
  const a=(useA?a0:0)+KD*((useV?vr:0)-v)+KP*(pr-x);behind=Math.max(behind,pr-x);past=Math.max(past,x-D);pts.push([t,(pr-x)*100]);v+=a*DT;x+=v*DT}
 return {behind,past,pts,end:total+8}}
function update(){const r=run(num('ar'),$('usea').checked,$('usev').checked);put('behind',(r.behind*100).toFixed(2)+' cm');put('past',(r.past*100).toFixed(2)+' cm');
 const good=r.behind<.005&&r.past<.005;put('verdict',good?'You stay within 5 mm of the plan.':'You leave the plan by more than 5 mm.');tone('verdict','verdict '+(good?'green':'orange'));
 const top=Math.max(1,Math.ceil(Math.max(...r.pts.map(p=>Math.abs(p[1])))));
 $('chart').innerHTML=graph('Distance behind the plan over time',r.end,-top,top,[[r.pts,'#2563eb']],'s','cm behind the plan');}
sliders([['ar',' m/s²',3]],update);for(const i of ['usea','usev'])$(i).addEventListener('change',update);
const pick=(a,v)=>{$('usea').checked=a;$('usev').checked=v;set({ar:.03},update)};
$('full').onclick=()=>pick(true,true);$('noa').onclick=()=>pick(false,true);$('none').onclick=()=>pick(false,false);
'''
    page('map-follow', 'Follow a moving plan', 'Switch parts of the map off. Which hurts most?', body, js,
         'A 1.5 m plan with top speed 0.2 m/s. No lids and no fan limit. A model.')

def bucket():
    body = (slider('held', 'Held this far off', 2, 0.5, 2, 0.1) + slider('secs', 'Held for', 30, 0, 60, 5) + slider('ki', 'Bucket gain (example)', 0.3, 0.1, 1, 0.05)
            + check('lid', 'Put the lid on the bucket itself') + buttons(('pour', 'Lid on output'), ('full', 'Lid on bucket'))
            + tiles(('past', 'Past the line'), ('home', 'Home within 2 mm')) + VERDICT + '<div id="chart"></div>')
    js = r'''
function run(on,ki,held,hold){let x=-held,v=0,I=0,t=0,past=0,home=0;const pts=[],end=hold+200;
 while(t<end-1e-9){const e=-x;if(Math.abs(e)<.05){I+=e*DT;if(on)I=Math.max(-IMAX/ki,Math.min(IMAX/ki,I))}const c=Math.max(-IMAX,Math.min(IMAX,ki*I));
  if(t<hold){x=-held;v=0}else{v+=(KP*-x-KD*v+c)*DT;x+=v*DT;past=Math.max(past,x);if(Math.abs(x)>.002)home=t-hold;if(t-hold<=60)pts.push([t-hold,x*100])}t+=DT}
 return {past,home,pts}}
function update(){const on=$('lid').checked,r=run(on,num('ki'),num('held')/100,num('secs'));put('past',(r.past*100).toFixed(2)+' cm');put('home',r.home>199.9?'over 200 s':r.home.toFixed(1)+' s');
 const ok=r.home<=15;put('verdict',ok?'Recovers within 15 seconds.':'Still draining after 15 seconds.');tone('verdict','verdict '+(ok?'green':'orange'));
 $('chart').innerHTML=graph('Position after release',60,-2.2,2.2,[[r.pts,on?'#16a34a':'#d97706']],'s','cm from the line');}
sliders([['held',' cm',1],['secs',' s',0],['ki','',2]],update);$('lid').addEventListener('change',update);
$('pour').onclick=()=>{$('lid').checked=false;set({held:2,secs:30,ki:.3},update)};$('full').onclick=()=>{$('lid').checked=true;set({held:2,secs:30,ki:.3},update)};
'''
    page('bucket', 'Fill the bucket, then let go', 'Hold the robot longer. Does the lid’s place matter?', body, js,
         'The notes give no KI and hide the lid line. Release happens at time zero on the graph. A model.')

def knock():
    body = (slider('d', 'Knocked this far off', 50, 10, 150, 5) + slider('push', 'Most force the fans give that way', 100, 77, 181, 1) + slider('eta', 'Share promised to braking (η)', 0.4, 0.2, 1.5, 0.05)
            + buttons(('lesson', 'Lesson case'), ('greedy', 'Promise too much'), ('x', 'Along x'))
            + tiles(('none', 'Past: no lid'), ('fixed', 'Past: 6 cm/s'), ('curve', 'Past: curve'), ('home', 'Curve: home in'))
            + VERDICT + '<div id="chart"></div>')
    js = r'''
function run(d0,cap,mode,eta){let x=d0,v=0,a=0,t=0,past=0,home=0;const am=cap/MASS,pts=[[0,d0*100]];
 while(t<60-1e-9){const lid=mode===0?1e9:mode===1?.06:retCap(Math.abs(x),cap,eta),vc=clamp(KP/KD*-x,lid),cmd=clamp(KD*(vc-v),am);
  for(let i=0;i<20;i++){a+=(cmd-a)*Math.min(1,DT/20/LAG);v+=a*DT/20;x+=v*DT/20}t+=DT;past=Math.max(past,-x);if(Math.abs(x)>.01)home=t;if(t<=30)pts.push([t,x*100])}
 return {past,home,pts}}
function update(){const d=num('d')/100,cap=num('push')/1000,eta=num('eta'),n=run(d,cap,0,eta),f=run(d,cap,1,eta),c=run(d,cap,2,eta);
 put('none',(n.past*100).toFixed(1)+' cm');put('fixed',(f.past*100).toFixed(1)+' cm');put('curve',(c.past*100).toFixed(1)+' cm');put('home',c.home>59.9?'over 60 s':c.home.toFixed(1)+' s');
 const ok=c.past<.005;put('verdict',ok?'The curve comes home without passing the line.':'The curve passes the line: it promised too much.');tone('verdict','verdict '+(ok?'green':'red'));
 const low=Math.min(-10,Math.floor(Math.min(...n.pts.map(p=>p[1]),...c.pts.map(p=>p[1]))/10)*10);
 $('chart').innerHTML=graph('Three ways home',30,low,d*100,[[n.pts,'#dc2626'],[f.pts,'#2563eb','6 3'],[c.pts,'#16a34a']],'s','cm from the line')+key([['#dc2626','no lid'],['#2563eb','6 cm/s'],['#16a34a','curve']]);}
sliders([['d',' cm',0],['push',' mN',0],['eta','',2]],update);
$('lesson').onclick=()=>set({d:50,push:100,eta:.4},update);$('greedy').onclick=()=>set({d:50,push:100,eta:1.5},update);$('x').onclick=()=>set({d:50,push:181,eta:.4},update);
'''
    page('knock-back', 'Fly home after a knock', 'Raise η until the curve overshoots.', body, js,
         'One axis, 10 ms fan lag, fan limit, no noise or delay. The notes give no η. A model.')

def orbit():
    body = (slider('start', 'Start this far off', 4, 1, 8, 0.5) + slider('delay', 'Extra delay', 0, 0, 1.2, 0.02) + slider('lag', 'Fan lag', 10, 0, 100, 10)
            + slider('noise', 'Fan noise', 20, 0, 40, 5) + check('cap', 'Speed lid on (6 cm/s)', True)
            + buttons(('v20', 'Version 2.0'), ('v21', 'Version 2.1'), ('slow', 'Long delay'))
            + tiles(('size', 'Wobble, last 30 s'),) + VERDICT + '<div id="chart"></div>')
    js = r'''
function run(start,lag,delay,noise,lidOn){let st=1;const uni=()=>{st=st*48271%2147483647;return st/2147483647},gauss=sd=>{const a=uni(),b=uni();return sd*Math.sqrt(-2*Math.log(a))*Math.cos(2*Math.PI*b)};
 let x=start,v=0,a=0,t=0,tail=0;const am=0.09955178616/MASS,q=Array(Math.round(delay/DT)).fill([x,v]),pts=[];
 while(t<60-1e-9){q.push([x,v]);let [xs,vs]=q.shift();xs+=gauss(.00085);vs+=gauss(.0018);const lid=lidOn?.06:1e9,vc=clamp(KP/KD*-xs,lid);let cmd=clamp(KD*(vc-vs),am);cmd*=1+gauss(noise);
  for(let i=0;i<10;i++){if(lag>0)a+=(cmd-a)*Math.min(1,DT/10/lag);else a=cmd;v+=a*DT/10;x+=v*DT/10}t+=DT;if(t>30)tail=Math.max(tail,Math.abs(x));pts.push([t,x*100])}
 return {tail,pts}}
function update(){const r=run(num('start')/100,num('lag')/1000,num('delay'),num('noise')/100,$('cap').checked);put('size',(r.tail*100).toFixed(2)+' cm');
 const bad=r.tail>.01;put('verdict',bad?'It keeps wobbling.':'It settles onto the line.');tone('verdict','verdict '+(bad?'orange':'green'));
 const top=Math.max(8,Math.ceil(Math.max(...r.pts.map(p=>Math.abs(p[1])))));
 $('chart').innerHTML=graph('Position over 60 seconds',60,-top,top,[[r.pts,bad?'#d97706':'#16a34a']],'s','cm from the line');}
sliders([['start',' cm',1],['delay',' s',2],['lag',' ms',0],['noise','%',0]],update);$('cap').addEventListener('change',update);
const pick=(c,d)=>{$('cap').checked=c;set({start:4,delay:d,lag:10,noise:20},update)};
$('v20').onclick=()=>pick(false,0);$('v21').onclick=()=>pick(true,0);$('slow').onclick=()=>pick(true,.8);
'''
    page('orbit', 'Try to make an orbit', 'Which setting keeps it wobbling? Does the lid change it?', body, js,
         'One axis along y, noise sizes from JAXA’s simulator. It has no coupling between turning and moving.')

LABS = [
 ('Lab A — Will it fit?', 'You are 2 cm off along y, at rest. The spring has kp = 1.44. Can the fans, with 100 mN that way, send what it asks?',
  [('a = 1.44 × 0.02 = 0.0288 m/s².', 'Stiffness times error.'), ('F = 3.216 × 0.0288 = 0.093 N.', 'Mass times acceleration.'), ('93 mN is under 100 mN: it fits.', 'But only just.')]),
 ('Lab B — Without the map', 'The plan accelerates at 0.015 m/s². The map’s acceleration is missing. How far behind do you settle?',
  [('lag = a / kp', 'The spring must supply the whole push.'), ('0.015 / 1.44 = 0.0104 m.', 'One division.'), ('About 1 cm behind.', 'Ten times the 1 mm you might hope for.')]),
 ('Lab C — A stronger wind', 'A steady 14 mN pulls on the robot. Where does it rest with no bucket? Can the bucket cancel it?',
  [('0.014 / (3.216 × 1.44) = 0.0030 m.', 'Twice the pull, twice the offset.'), ('The bucket may add 3.216 × 0.02 = 64 mN.', 'I_MAX times mass.'), ('14 mN is well under 64 mN: yes.', 'It takes some seconds.')]),
 ('Lab D — Read the curve', 'You are 1 m off along x. The fans give 181 mN and η = 0.4. What speed lid do you get?',
  [('a = 0.4 × 0.181 / 3.216 = 0.0225 m/s².', 'The share promised to braking.'), ('√(2 × 0.0225 × 0.97) = 0.209 m/s.', '1 m minus the 3 cm spare.'), ('The lid is 0.20 m/s.', 'The top limit wins.')]),
]

QUIZ = [
 ('What does the spring term react to?', ['The plan’s acceleration', 'The distance from the line', 'The speed of the fans'], 1, 'Stiffness times error.'),
 ('What happens with a spring and no shock absorber?', ['It swings past again and again', 'It stops exactly on the line', 'It never moves'], 0, 'Nothing takes the speed away.'),
 ('kp = ωn² with ωn = 1.2 gives…', ['2.16', '1.2', '1.44'], 2, '2.16 is kd.'),
 ('The speed form and the force form of PD are…', ['The same law', 'Two different laws', 'Equal only at rest'], 0, 'The lid is what differs.'),
 ('What is feedforward for?', ['Removing sensor bias', 'Sending the push the plan already knows', 'Stopping the fans'], 1, 'So you need no error to start.'),
 ('A steady pull gives a spring-and-shock loop…', ['An offset that keeps growing', 'No offset', 'A constant offset'], 2, 'The bucket removes it.'),
 ('Where should the bucket’s lid go?', ['On the stored total', 'Only on the output', 'Nowhere'], 0, 'Otherwise it keeps filling.'),
 ('Why does the brake curve allow more speed far away?', ['The fans are stronger there', 'There is more room to stop', 'The judge is not watching'], 1, 'v = √(2ad).'),
 ('A 4 cm wobble meets a lid that starts at 9 cm. The lid…', ['Stops the wobble', 'Halves the wobble', 'Never acts'], 2, 'So it cannot be the fix by itself.'),
 ('The fans shrink your order. What should you record?', ['What was sent', 'What you wished', 'Nothing'], 0, 'The predictor believes the record.'),
]

def labs():
    body = ''.join(f'<h2>{escape(t)}</h2><p>{escape(q)}</p><div id="l{i}"></div><button type="button" id="b{i}">Show step 1</button>'
                   for i, (t, q, _) in enumerate(LABS))
    js = 'const LABS=' + json.dumps([s for _, _, s in LABS]) + r""";
LABS.forEach((steps,i)=>{let n=0;$('b'+i).onclick=()=>{if(n>=steps.length){n=0;$('l'+i).innerHTML='';put('b'+i,'Show step 1');return}
 const [a,why]=steps[n++];$('l'+i).insertAdjacentHTML('beforeend','<div class="step"><b>'+a+'</b><br><span class="caption">'+why+'</span></div>');
 put('b'+i,n<steps.length?'Show step '+(n+1):'Hide the steps')}});
"""
    page('labs', 'Four short labs', 'Answer first. Then open one step at a time.', body, js, 'Teaching numbers from a model, not flight data.')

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
    spring(); tick(); follow(); bucket(); knock(); orbit(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
