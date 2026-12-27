"""Generate the offline calculators, labs and quiz for Module 6.9 (each one HTML file)."""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.9'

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

# brake_model.py, in the browser
LIB = r"""
const M=3.216,CAPT=a=>1/load(ZERO,a),ARM=[[1,0,0],[0,1,0],[0,0,1]];
const WRENCH=(()=>{const P=[[1,1,1],[1,-1,1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,1,1],[-1,-1,1],[-1,-1,-1]],V=[[-1,-1,-1],[-1,1,-1],[-1,1,1],[-1,-1,1],[1,-1,1],[1,-1,-1],[1,1,-1],[1,1,1]],a=.754180198,b=.414799109,c=.509071634;
 return P.map((s,i)=>{const p=[.045*s[0],.07*s[1],.0555*s[2]],v=[a*V[i][0],b*V[i][1],c*V[i][2]];return [v[0],v[1],v[2],p[1]*v[2]-p[2]*v[1],p[2]*v[0]-p[0]*v[2],p[0]*v[1]-p[1]*v[0]]})})();
const norm=v=>Math.hypot(...v),scale=(v,k)=>v.map(x=>x*k),unit=v=>{const n=norm(v);return n<1e-12?[0,0,0]:scale(v,1/n)};
const WEAK=unit([-.3922,.7131,.5811]),DIR={weakest:WEAK,y:[0,1,0],z:[0,0,1],x:[1,0,0],o:unit([.5,.7,-.5])};
const qmul=([ax,ay,az,aw],[bx,by,bz,bw])=>[aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz];
const conj=q=>[-q[0],-q[1],-q[2],q[3]],rot=(q,v)=>qmul(qmul(q,[v[0],v[1],v[2],0]),conj(q)).slice(0,3);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function limit(F,T){if(load(F,T)<=.95)return [F,T];const cap=.95*.6,lt=load(ZERO,T);if(lt>cap)T=scale(T,cap/lt);
 let lo=0,hi=1;for(let i=0;i<20;i++){const mid=(lo+hi)/2;if(load(scale(F,mid),T)<=.95)lo=mid;else hi=mid}return [scale(F,lo),T]}
function brake(v,om,spinGate){const dt=.002;let q=[0,0,0,1],Fa=[0,0,0],Ta=[0,0,0],F=[0,0,0],T=[0,0,0],since=null;const old=[0,0,0,0,0].map(()=>om.slice());const tr=[];
 for(let k=0;k<=15000;k++){const t=k*dt;if(k%10===0){const raw=old.shift();old.push(om.slice());if(k%100===0)tr.push([t,100*norm(v)]);
   if(norm(v)<.02&&(!spinGate||norm(raw)<.05)){if(since===null)since=t;if(t-since>=.5-1e-9){tr.push([t,100*norm(v)]);return {t,v:norm(v),w:norm(om),tr}}}else since=null;
   const F0=rot(conj(q),scale(v,-2.16*M)),g=cross(om,om.map((x,i)=>INERTIA[i]*x)),T0=om.map((x,i)=>INERTIA[i]*(-4.5*x)+g[i]);[F,T]=limit(F0,T0)}
  Fa=Fa.map((x,i)=>x+(F[i]-x)*dt/.01);Ta=Ta.map((x,i)=>x+(T[i]-x)*dt/.01);
  const a=rot(q,Fa);v=v.map((x,i)=>x+a[i]/M*dt);const g=cross(om,om.map((x,i)=>INERTIA[i]*x));om=om.map((x,i)=>x+(Ta[i]-g[i])/INERTIA[i]*dt);
  const n=norm(om),ang=n*dt;if(ang>0){const s=Math.sin(ang/2)/n;q=qmul(q,[om[0]*s,om[1]*s,om[2]*s,Math.cos(ang/2)]);q=unit(q)}}
 return {t:null,v:norm(v),w:norm(om),tr}}
function drift(w0,i){const dt=.002,I=INERTIA[i],cap=CAPT(ARM[i]);let th=0,om=w0,act=0,T=0,peak=0;const tr=[];
 for(let k=0;k<5000;k++){if(k%10===0){const wc=Math.max(-.2,Math.min(.2,6.25/4.5*-th));T=I*4.5*(wc-om);if(Math.abs(T)/cap>.95)T=.57*cap*Math.sign(T)}
  act+=(T-act)*dt/.01;om+=act/I*dt;th+=om*dt;peak=Math.max(peak,Math.abs(th));if(k%50===0)tr.push([k*dt,th/RAD])}
 return {peak:peak/RAD,tr,cap,I}}
function deliver(F,T){const asked=fans(F,T),over=asked.filter(x=>x>FMAX+1e-12).length;let out;
 if(over>=4){const key=asked.map(x=>Math.round(x*1e9)),top=asked.map((x,i)=>i).sort((a,b)=>key[b]-key[a]||a-b).slice(0,4);out=asked.map((x,i)=>top.includes(i)?FMAX:0)}
 else out=asked.map(x=>Math.min(x,FMAX));
 const w=[0,1,2,3,4,5].map(c=>out.reduce((s,f,i)=>s+f*WRENCH[i][c],0));return {asked,out,over,F:w.slice(0,3),T:w.slice(3)}}
const angle=(a,b)=>{const na=norm(a),nb=norm(b);if(na<1e-9||nb<1e-9)return 0;return Math.acos(Math.max(-1,Math.min(1,a.reduce((s,x,i)=>s+x*b[i],0)/na/nb)))/RAD};
function lines(sets,xmax,ymin,ymax,unit_,label,xunit){const X=t=>36+292*t/xmax,Y=y=>118-104*(y-ymin)/(ymax-ymin);
 let o='<path d="M36 14V120M36 '+Y(0).toFixed(1)+'H328" stroke="currentColor" opacity=".45" fill="none"/>'+tx(4,10,unit_)+tx(32,Y(0)+4,'0','currentColor','end')+tx(32,Y(ymax)+11,ymax.toFixed(ymax<10?1:0),'currentColor','end')+tx(328,136,xmax.toFixed(0)+' '+xunit,'currentColor','end');
 sets.forEach(([pts,col])=>o+='<polyline fill="none" stroke="'+col+'" stroke-width="2" points="'+pts.filter(p=>p[0]<=xmax).map(([t,y])=>X(t).toFixed(1)+','+Y(y).toFixed(1)).join(' ')+'"/>');
 return pic(142,label,o)}
"""

def select(i, label, options):
    return (f'<label for="{i}">{escape(label)}</label><select id="{i}">'
            + ''.join(f'<option value="{v}">{escape(t)}</option>' for v, t in options) + '</select>')

def stop():
    body = (select('dir', 'Direction of travel', (('weakest', 'weakest'), ('y', 'sideways'), ('z', 'up or down'), ('x', 'nose first')))
            + slider('v', 'Speed at the start', 25, 0, 30, 1) + select('ax', 'Spin axis', (('z', 'about z'), ('x', 'about the nose')))
            + slider('w', 'Spin at the start', 0, 0, 1, 0.05) + check('gate', 'Check spin too (brake_to_rest)', True)
            + buttons(('full', 'Full speed'), ('spin', 'Full speed, spinning'), ('still', 'Still but spinning'))
            + tiles(('t', 'Gate passes after'), ('left', 'Speed left'), ('wl', 'Spin left')) + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const k=$('dir').value,v=num('v')/100,w=num('w'),ax=$('ax').value,x=brake(scale(DIR[k],v),scale(DIR[ax],w),$('gate').checked);
 put('t',x.t===null?'over 30 s':x.t.toFixed(1)+' s');put('left',(100*x.v).toFixed(1)+' cm/s');put('wl',x.w.toFixed(2)+' rad/s');
 const late=x.t===null||x.t>12+1e-6;put('verdict',late?'Too slow: the 12 s timer runs out.':x.t>11?'Inside 12 s, with little to spare.':'Inside 12 s.');tone('verdict','verdict '+(late?'red':x.t>11?'orange':'green'));
 $('chart').innerHTML=lines([[x.tr,'#2563eb'],[[[0,2],[16,2]],'#9ca3af']],16,0,Math.max(5,num('v')),'cm/s','Speed against time while braking','s')+key([['#2563eb','speed'],['#9ca3af','2 cm/s gate']]);}
sliders([['v',' cm/s',0],['w',' rad/s',2]],update);for(const i of ['dir','ax','gate'])$(i).addEventListener('change',update);
const to=(d,a,v,w,g)=>{$('dir').value=d;$('ax').value=a;$('gate').checked=g;set({v,w},update)};
$('full').onclick=()=>to('weakest','z',25,0,true);$('spin').onclick=()=>to('weakest','x',25,.5,true);$('still').onclick=()=>to('weakest','z',0,.75,true);
"""
    page('stop', 'Race the timer', 'Brake from a chosen speed and spin.', body, js, 'Toy brake with the notes’ gains and gates. No noise.')

def driftw():
    body = (select('ax', 'Spin axis', (('x', 'x, the nose'), ('y', 'y'), ('z', 'z'))) + slider('w', 'Leftover spin', 0.05, 0, 0.8, 0.005)
            + buttons(('gate', 'At the gate'), ('edge', 'The 6° edge'), ('fast', '0.75'))
            + tiles(('toy', 'Toy drift'), ('notes', 'Notes’ formula'), ('ld', 'Fan budget first asked')) + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const i='xyz'.indexOf($('ax').value),w=num('w'),x=drift(w,i),notes=w*w/(2*.57*x.cap/x.I)/RAD,ld=100*4.5*w*x.I/x.cap;
 put('toy',x.peak.toFixed(2)+'°');put('notes',notes.toFixed(2)+'°');put('ld',ld.toFixed(0)+'%');
 put('verdict',x.peak<1?'Cheap: the next leg absorbs it.':x.peak<6?'Inside the 6° report margin.':'The report margin is gone.');tone('verdict','verdict '+(x.peak<1?'green':x.peak<6?'orange':'red'));
 const lo=Math.min(0,...x.tr.map(p=>p[1])),hi=Math.max(1,x.peak);$('chart').innerHTML=lines([[x.tr,'#2563eb']],10,lo,hi,'degrees','Attitude error against time','s');}
sliders([['w',' rad/s',3]],update);$('ax').addEventListener('change',update);
const to=(a,w)=>{$('ax').value=a;set({w},update)};$('gate').onclick=()=>to('z',.05);$('edge').onclick=()=>to('x',.165);$('fast').onclick=()=>to('x',.75);
"""
    page('drift', 'What leftover spin costs', 'Start a new leg while still turning.', body, js, 'Toy, one axis, rest-to-rest hold.')

def clip():
    body = (slider('cx', 'Twist mix: x', 1, -1, 1, 0.25) + slider('cy', 'Twist mix: y', 1, -1, 1, 0.25) + slider('cz', 'Twist mix: z', 0, -1, 1, 0.25)
            + slider('k', 'Size, times what one fan allows', 4, 0.5, 4, 0.1) + slider('f', 'Added sideways push', 0, 0, 200, 5)
            + buttons(('one', 'One axis'), ('two', 'x and y'), ('push', 'Twist plus push'))
            + tiles(('n', 'Fans asked over limit'), ('ang', 'Twist direction off'), ('tq', 'Twist delivered'), ('off', 'Push error'))
            + VERDICT + '<p class="caption">Force each fan is asked for:</p><div id="chart"></div>')
    js = LIB + r"""
function update(){const d=unit([num('cx'),num('cy'),num('cz')]),none=norm(d)===0,T=none?[0,0,0]:scale(d,CAPT(d)*num('k')),F=[0,num('f')/1000,0],r=deliver(F,T);
 const off=norm(r.F.map((x,i)=>x-F[i])),a=angle(r.T,T);
 put('n',String(r.over));put('ang',a.toFixed(0)+'°');put('tq',(1000*norm(r.T)).toFixed(2)+' mN·m');put('off',(1000*off).toFixed(0)+' mN');
 put('verdict',r.over===0?'Nothing clipped.':off>.002?'Clipped, and the push is wrong.':a>1?'No stray push, but the twist turned.':'Only weaker. Direction is right.');
 tone('verdict','verdict '+(r.over===0?'green':off>.002||a>1?'red':'orange'));
 $('chart').innerHTML=fanBars(r.asked,'Force each of the eight fans is asked for, against its limit');}
sliders([['cx','',2],['cy','',2],['cz','',2],['k','×',1],['f',' mN',0]],update);
$('one').onclick=()=>set({cx:0,cy:0,cz:1,k:4,f:0},update);$('two').onclick=()=>set({cx:1,cy:1,cz:0,k:4,f:0},update);$('push').onclick=()=>set({cx:0,cy:0,cz:1,k:3,f:70},update);
"""
    page('clip', 'Ask too much', 'Mix a twist. See what the fans deliver.', body, js, 'JAXA’s public fan layout and clipping rule.')

def handover():
    body = (select('dir', 'Direction of travel', (('weakest', 'weakest'), ('o', 'slanted'), ('y', 'sideways'), ('x', 'nose first')))
            + slider('v', 'Speed at hand-over', 2, 0, 25, 0.5) + select('ax', 'Spin axis', (('z', 'about z'), ('x', 'about the nose'), ('y', 'about y')))
            + slider('w', 'Spin at hand-over', 0, 0, 1, 0.01) + buttons(('gate', 'At the gate'), ('fast', '13 cm/s'), ('spin', 'Spin only'))
            + tiles(('ask', 'JAXA asks'), ('got', 'Fans give'), ('ang', 'Push direction off'), ('off', 'Push error'))
            + VERDICT + '<div id="chart"></div>')
    js = LIB + r"""
function update(){const d=DIR[$('dir').value],F=scale(d,-3.216*1.1152*num('v')/100),T=scale(DIR[$('ax').value],-3.2361*.0136*num('w')),r=deliver(F,T),off=norm(r.F.map((x,i)=>x-F[i]));
 put('ask',(1000*norm(F)).toFixed(0)+' mN');put('got',(1000*norm(r.F)).toFixed(0)+' mN');put('ang',angle(r.F,F).toFixed(0)+'°');put('off',(1000*off).toFixed(0)+' mN');
 put('verdict',off<=.002?'Clean: the push is what JAXA asked.':off<=.02?'Slightly clipped.':'Clipped: not the push JAXA asked.');tone('verdict','verdict '+(off<=.002?'green':off<=.02?'orange':'red'));
 $('chart').innerHTML=fanBars(r.asked,'Force each of the eight fans is asked for at hand-over');}
sliders([['v',' cm/s',1],['w',' rad/s',2]],update);for(const i of ['dir','ax'])$(i).addEventListener('change',update);
const to=(k,v,w)=>{$('dir').value=k;$('ax').value='z';set({v,w},update)};$('gate').onclick=()=>to('weakest',2,0);$('fast').onclick=()=>to('o',13,0);$('spin').onclick=()=>to('weakest',0,.57);
"""
    page('handover', 'Hand the robot over', 'JAXA takes the controls. What does it ask first?', body, js, 'First command only, JAXA’s public gains. One chosen direction.')

def keys():
    body = (check('fail', 'The KEEP_POSE goal fails') + check('fix', 'Proposed fix: clear active only on success')
            + buttons(('call', 'Call release()'), ('reset', 'Reset'))
            + tiles(('z', 'Zero wrenches sent'), ('g', 'Goals tried'), ('a', 'active'), ('h', 'JAXA holding')) + VERDICT + '<div id="log"></div>')
    js = r"""
let zeros=0,goals=0,active=true,held=false,calls=0;
function show(){put('z',String(zeros));put('g',String(goals));put('a',active?'True':'False');put('h',held?'yes':'no');
 put('verdict',calls===0?'The fans are in your hands.':held?'Let go safely.':active?'Not held. The next call tries again.':'Not held, and no later call will try.');
 tone('verdict','verdict '+(calls===0?'blue':held?'green':active?'orange':'red'));}
function release(){calls++;zeros+=3;let did='3 zeros';if(active){goals++;const ok=!$('fail').checked;if(ok)held=true;did+=ok?', KEEP_POSE accepted':', KEEP_POSE failed';if(ok||!$('fix').checked)active=false}
 $('log').insertAdjacentHTML('beforeend','<div class="step">Call '+calls+': '+did+'</div>');show()}
function reset(){zeros=goals=calls=0;active=true;held=false;$('log').innerHTML='';show()}
$('call').onclick=release;$('reset').onclick=reset;$('fail').addEventListener('change',reset);$('fix').addEventListener('change',reset);show();
"""
    page('keys', 'Hand over the keys', 'Call release() more than once. Try a failing goal.', body, js, 'The notes’ release() logic. The fix is a suggestion, not tested on a robot.')

LABS = [
 ('Lab A — Beat the timer', 'Weakest direction, 13 cm/s, no spin. How long until the gate passes?',
  [('Braking: 0.95 × 0.071 ÷ 3.216 = 0.021 m/s².', 'The best the fans give there.'), ('Down to 2 cm/s: 0.11 ÷ 0.021 = 5.2 s.', 'No need to reach zero.'), ('Add the 0.5 s hold: about 5.7 s.', 'Well inside 12.')]),
 ('Lab B — Price the spin', 'The fans are full. 0.1 rad/s is left about the nose. How far does it drift?',
  [('Braking turn: 0.57 × 3.03 ÷ 13.62 = 0.127 rad/s².', 'Both in mN·m and g·m².'), ('0.1² ÷ (2 × 0.127) = 0.039 rad.', 'Speed squared over twice the braking.'), ('About 2.3°.', 'Inside the 6° margin.')]),
 ('Lab C — Read an old number', 'Raw navigation says 0.04 rad/s while braking. What is the spin now?',
  [('The reading is 0.1 s old.', 'Nav age from the notes.'), ('Decay: e^(−4.5 × 0.1) = 0.64.', 'Damping shrinks spin smoothly.'), ('0.64 × 0.04 = 0.026 rad/s.', 'Less than the reading.')]),
 ('Lab D — Hand over too fast', 'You release at 4 cm/s, moving sideways. Does JAXA’s push fit?',
  [('3.216 × 1.1152 × 0.04 = 0.143 N asked.', 'JAXA’s own damping gain.'), ('Sideways the fans give 0.0996 N.', 'Fan layout.'), ('No. It asks 1.4 times too much.', 'So it clips.')]),
]

QUIZ = [
 ('brake() keeps which part of the controller?', ['Damping only', 'Position and damping', 'Feedforward only'], 0, 'Push against motion, twist against spin.'),
 ('The 12 s limit is tightest…', ['Nose first', 'In the weakest direction, spinning', 'When already still'], 1, 'Turning takes fan power from stopping.'),
 ('brake_to_rest passes when…', ['Speed is low once', 'Speed and spin stay low for 0.5 s', '12 s have passed'], 1, 'Both gates, without a break.'),
 ('Why read raw spin?', ['It is newer', 'It is the larger, older value while braking', 'It has no noise'], 1, 'So the gate is stricter.'),
 ('The speed gate reads…', ['The prediction', 'Raw navigation', 'JAXA’s status'], 0, 'So the rule is only half applied.'),
 ('A too-big twist on one axis gives…', ['A stray push', 'The right direction, weaker', 'Nothing'], 1, 'The four fans cancel as a push.'),
 ('A too-big mixed twist can…', ['Push sideways', 'Turn toward the wrong direction', 'Double the force'], 1, 'No stray push, but the twist changes.'),
 ('At 2 cm/s, JAXA’s push is…', ['About what the weakest direction gives', 'Ten times too big', 'Zero'], 0, '72 mN against 71.'),
 ('Why three zero wrenches?', ['To brake harder', 'A message can be lost', 'To wake JAXA'], 1, 'The last order holds.'),
 ('If the KEEP_POSE goal fails…', ['The next call retries', 'Later calls skip it', 'The fans restart'], 1, 'active is already False.'),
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
    stop(); driftw(); clip(); handover(); keys(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
