"""Generate the offline calculators, labs and quiz for Part 7 (each one HTML file)."""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/part-7'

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
const $=id=>document.getElementById(id);const put=(id,s)=>{$(id).textContent=s};const num=id=>Number($(id).value);
const tone=(id,c)=>{$(id).className=c};
function sliders(spec,fn){for(const [id,unit,dp] of spec){const show=()=>put(id+'o',Number($(id).value).toFixed(dp)+unit);$(id).addEventListener('input',()=>{show();fn()});$(id)._show=show;show()}fn()}
function set(values,fn){for(const k in values){$(k).value=String(values[k]);$(k)._show()}fn()}
const tx=(x,y,s,c='currentColor',a='start')=>'<text x="'+x+'" y="'+y+'" font-size="12" fill="'+c+'" text-anchor="'+a+'">'+s+'</text>';
const pic=(h,label,body)=>'<svg role="img" aria-label="'+label+'" viewBox="0 0 340 '+h+'" style="color:var(--t)" xmlns="http://www.w3.org/2000/svg">'+body+'</svg>';
const key=items=>'<p class="caption">'+items.map(([c,t])=>'<span style="color:'+c+'">■</span> '+t).join(' &nbsp; ')+'</p>';
const rect=(x,y,w,h,f,op=1)=>'<rect x="'+x+'" y="'+y+'" width="'+Math.max(0,w)+'" height="'+h+'" fill="'+f+'" fill-opacity="'+op+'"/>';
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

def select(i, label, options):
    return (f'<label for="{i}">{escape(label)}</label><select id="{i}">'
            + ''.join(f'<option value="{v}">{escape(t)}</option>' for v, t in options) + '</select>')


def gohome():
    body = (select('mode', 'Who is flying', (('fan', 'your fan controller'), ('jaxa', 'JAXA’s controller')))
            + slider('t', 'Time already used', 100, 0, 300, 1) + slider('a', 'Flight time to this checkpoint', 20, 5, 60, 0.5)
            + slider('b', 'Then from it to the goal', 20, 5, 60, 0.5)
            + buttons(('roomy', 'Early'), ('tight', 'Late, fan'), ('slow', 'Late, JAXA'))
            + tiles(('need', 'Padded time needed'), ('total', 'Predicted finish'), ('spare', 'Spare'))
            + VERDICT + '<div id="chart"></div>')
    js = r"""
const FAC={fan:[1.05,1],jaxa:[1.03,1.15]};
function update(){const [pad,g]=FAC[$('mode').value],t=num('t'),need=pad*(num('a')+g*num('b')),total=t+need+6,go=!(total>300);
 put('need',need.toFixed(1)+' s');put('total',total.toFixed(1)+' s');put('spare',(300-total).toFixed(1)+' s');
 put('verdict',go?'Go: the goal is still reachable.':'Go home now.');tone('verdict','verdict '+(go?'green':'red'));
 const top=Math.max(330,total),X=v=>10+320*v/top;let o=rect(10,20,320,22,'#9ca3af',.18)+rect(X(0),20,X(t)-10,22,'#9ca3af')+rect(X(t),20,X(t+need)-X(t),22,'#2563eb')+rect(X(t+need),20,X(total)-X(t+need),22,'#d97706')+'<path d="M'+X(300)+' 10V52" stroke="#dc2626" stroke-width="2.5"/>'+tx(X(300),66,'300 s','#dc2626','middle');
 $('chart').innerHTML=pic(72,'Time used, time needed and reserve against the 300 second limit',o)+key([['#9ca3af','used'],['#2563eb','legs with pad'],['#d97706','6 s reserve']]);}
sliders([['t',' s',0],['a',' s',1],['b',' s',1]],update);$('mode').addEventListener('change',update);
const to=(m,t,a,b)=>{$('mode').value=m;set({t,a,b},update)};$('roomy').onclick=()=>to('fan',100,20,20);$('tight').onclick=()=>to('fan',250,20,20);$('slow').onclick=()=>to('jaxa',250,20,20);
"""
    page('gohome', 'Go on or go home?', 'The check before each checkpoint.', body, js, 'Same leg times in both modes, to show only the factors. Real JAXA legs are slower too.')

def stopbtn():
    body = (select('when', 'The stop arrives', (('before', 'before the loop checks'), ('between', 'after the check, before publish'), ('after', 'after publish')))
            + check('kp', 'KEEP_POSE takes hold', True) + check('fix', 'Proposed fix: no publish once stopping')
            + buttons(('usual', 'Usual day'), ('bad', 'Bad timing'), ('fixed', 'Bad timing, fixed'))
            + tiles(('last', 'Left on the fans'), ('who', 'JAXA holding')) + VERDICT + '<div id="log"></div>')
    js = r"""
function update(){const when=$('when').value,ok=$('kp').checked,fix=$('fix').checked;let last='push',active=true,hold=false,stop=false;const log=[];
 const handler=()=>{stop=true;last='zero';log.push('Stop handler: sends three zeros');if(active&&ok){hold=true;log.push('KEEP_POSE takes hold')}else log.push('KEEP_POSE does not take');active=false;log.push('Stop handler: active = False')};
 if(when==='before')handler();
 if(!stop){log.push('Loop: checks, no stop yet');if(when==='between')handler();if(!(fix&&stop)){last='push';log.push('Loop: publishes a push order')}else log.push('Loop: publish refused');if(when==='after')handler()}
 log.push('Loop: next check aborts');if(active){last='zero';if(ok)hold=true;active=false;log.push('finally: release()')}else log.push('finally: active is False, skips release()');
 const left=hold?'JAXA’s orders':last==='zero'?'zero':'your old push';
 put('last',left);put('who',hold?'yes':'no');put('verdict',hold?'Safe: JAXA overwrites the fans.':last==='zero'?'Safe: the fans are off.':'Unsafe: the old push can stay on.');
 tone('verdict','verdict '+(hold||last==='zero'?'green':'red'));$('log').innerHTML=log.map((s,i)=>'<div class="step">'+(i+1)+'. '+s+'</div>').join('')}
for(const i of ['when','kp','fix'])$(i).addEventListener('change',update);
const to=(w,k,f)=>{$('when').value=w;$('kp').checked=k;$('fix').checked=f;update()};$('usual').onclick=()=>to('between',true,false);$('bad').onclick=()=>to('between',false,false);$('fixed').onclick=()=>to('between',false,true);update();
"""
    page('stopbtn', 'Press stop', 'Choose the moment. See what the fans hear last.', body, js, 'A model of the printed code. It assumes the handler finishes within one cycle.')

def lead():
    body = (slider('a', 'Lag along the leg', 8, 0, 30, 1) + slider('s', 'Miss to the side', 40, 0, 250, 5)
            + slider('g', 'Attitude error', 5, 0, 90, 1)
            + buttons(('side', 'Pushed sideways'), ('slow', 'Just slow'), ('w12', 'Like W12'))
            + tiles(('p', 'Push clock'), ('e', 'Tracking error'), ('l', 'This leg')) + VERDICT + '<div id="chart"></div>')
    js = r"""
function update(){const a=num('a')/100,s=num('s')/100,g=num('g'),pause=a>.10,err=Math.hypot(a,s),abort=err>2||g>60;
 put('p',pause?'waits':'runs');put('e',err.toFixed(2)+' m');put('l',abort?'aborts':'goes on');
 put('verdict',abort?'Recoverable abort: brake and fly again.':pause?'The reference waits for you.':err>.10?'Far off, and the clock does not notice.':'Close to the line.');
 tone('verdict','verdict '+(abort?'red':pause?'orange':err>.10?'orange':'green'));
 const rx=290,ry=110,x=rx-260*Math.min(a,.3),y=ry-Math.min(92,40*s);
 const o='<path d="M10 110H330" stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="5 4"/><circle cx="'+rx+'" cy="'+ry+'" r="8" fill="#2563eb"/><circle cx="'+x+'" cy="'+y+'" r="9" fill="#d97706"/><path d="M'+x+' '+y+'V110H'+rx+'" stroke="#dc2626" stroke-width="2" fill="none" stroke-dasharray="3 3"/>'+tx(rx,132,'reference','currentColor','middle')+tx(Math.min(x,300),Math.max(14,y-14),'robot','currentColor','middle');
 $('chart').innerHTML=pic(140,'Top view of the robot and the reference on the leg. Not to scale',o)+'<p class="caption">Sketch, not to scale.</p>';}
sliders([['a',' cm',0],['s',' cm',0],['g','°',0]],update);
$('side').onclick=()=>set({a:8,s:40,g:5},update);$('slow').onclick=()=>set({a:15,s:0,g:5},update);$('w12').onclick=()=>set({a:10,s:45,g:61},update);
"""
    page('lead', 'What does the clock see?', 'Move the robot off the reference.', body, js, 'The notes’ limits: 0.10 m lead, 2 m or 60° abort. The W12 button uses a made-up split of its 0.44 m.')

def verdictw():
    body = (select('o', 'The judge’s answer for checkpoint A', (('accepted3', 'accepted, band 3'), ('accepted2', 'accepted, band 2'), ('rejected', 'rejected'), ('silent', 'nothing for 15 s')))
            + select('r', 'Reason in a rejection', (('plain', 'not met'), ('already', '“already”'), ('not started', '“not started”')))
            + check('ab', 'The fly-back to A aborts before reporting')
            + buttons(('good', 'Good report'), ('back', 'Rejected'), ('lost', 'Rejected, fly-back aborts'))
            + tiles(('lg', 'Your log says for A'), ('fb', 'Flies back to A'), ('rec', 'Result stored')) + VERDICT)
    js = r"""
function update(){const o=$('o').value,r=$('r').value,ab=$('ab').checked;let log=3,back=false,rec=true,v,c;
 if(o.startsWith('accepted')){log=+o.slice(-1);v='The judge’s band replaces the provisional 3.';c='green'}
 else if(o==='silent'){log=0;v='Recorded as 0. Not flown again.';c='orange'}
 else if(r==='plain'){back=true;if(ab){rec=false;v='Wrong log: the judge refused A, the log says 3.';c='red'}else{log=3;v='Flown back once, reported again.';c='green'}}
 else{log=0;v='No retry can help. Recorded as 0.';c='orange'}
 put('lg',String(log));put('fb',back?'yes':'no');put('rec',rec?'yes':'no');put('verdict',v);tone('verdict','verdict '+c)}
for(const i of ['o','r','ab'])$(i).addEventListener('change',update);
const to=(o,a)=>{$('o').value=o;$('r').value='plain';$('ab').checked=a;update()};$('good').onclick=()=>to('accepted3',false);$('back').onclick=()=>to('rejected',false);$('lost').onclick=()=>to('rejected',true);update();
"""
    page('verdict', 'The answer comes later', 'Checkpoint A was reported. You are already flying to B.', body, js, 'A model of the printed branches. A successful fly-back is assumed to score 3.')

def margins():
    body = (slider('a', 'Aim this far off the marker', 4, 0, 5, 0.5) + slider('e', 'Arrival error', 1.5, 0, 2.4, 0.1)
            + slider('d', 'Error direction (0° = straight away)', 0, 0, 180, 15)
            + buttons(('edge', 'Edge aim'), ('mid', 'Aim at centre'), ('worst', 'Worst case'))
            + tiles(('x', 'Distance from marker'), ('m5', '5 cm margin'), ('m8', '8 cm margin'), ('lv', '10 cm Lv3 band'))
            + VERDICT + '<div id="chart"></div>')
    js = r"""
function update(){const a=num('a'),e=num('e'),x=Math.sqrt(Math.max(0,a*a+e*e+2*a*e*Math.cos(num('d')*Math.PI/180)));
 const ok=m=>x<=m+1e-9?'passes':'fails';put('x',x.toFixed(1)+' cm');put('m5',ok(5));put('m8',ok(8));put('lv',ok(10));
 put('verdict',x<=5+1e-9?'Either margin would do.':x<=8+1e-9?'Only the 8 cm margin lets it report.':'Not safe enough to report.');tone('verdict','verdict '+(x<=5+1e-9?'green':x<=8+1e-9?'orange':'red'));
 const X=v=>10+320*v/11;let o=rect(10,20,320,20,'#9ca3af',.18)+rect(10,20,X(x)-10,20,'#2563eb');for(const [v,c,t] of [[5,'#d97706','5'],[8,'#16a34a','8'],[10,'#dc2626','10']])o+='<path d="M'+X(v)+' 12V48" stroke="'+c+'" stroke-width="2.5"/>'+tx(X(v),62,t+' cm','currentColor','middle');
 $('chart').innerHTML=pic(68,'Distance from the marker against the three limits',o)}
sliders([['a',' cm',1],['e',' cm',1],['d','°',0]],update);
$('edge').onclick=()=>set({a:4,e:1.5,d:0},update);$('mid').onclick=()=>set({a:0,e:1.5,d:0},update);$('worst').onclick=()=>set({a:5,e:2.4,d:0},update);
"""
    page('margins', 'Aim at the edge', 'Why does the JAXA path need a wider margin?', body, js, 'Distance only. The centring and roll margins are separate.')

def startupw():
    body = (slider('r', 'Simulator speed (real-time factor)', 0.36, 0.2, 1, 0.01) + slider('p', 'Planning, simulated seconds', 0, 0, 20, 1)
            + slider('m', 'playTime, if it counts wall minutes', 12, 5, 30, 1)
            + check('j', 'A judge is there', True) + check('w', 'Service waits count wall seconds', True)
            + buttons(('slow', 'Speed 0.36'), ('full', 'Full speed'), ('notes', 'As the notes count'))
            + tiles(('s', 'Longest listed start'), ('all', 'Start plus 285 s flight'), ('fit', 'Simulated time in playTime'))
            + VERDICT)
    js = r"""
function update(){const r=num('r'),sim=10+10+($('j').checked?45:5)+num('p'),start=$('w').checked?sim/r+60:(sim+60)/r,all=start+285/r,cap=num('m')*60;
 put('s',start.toFixed(0)+' s wall');put('all',(all/60).toFixed(1)+' min');put('fit',(cap*r).toFixed(0)+' s');
 put('verdict',all<=cap?'The slowest listed run still fits.':285/r>cap?'Even a full flight alone does not fit.':'A slow start would not leave room for a full flight.');
 tone('verdict','verdict '+(all<=cap?'green':285/r>cap?'red':'orange'))}
sliders([['r','',2],['p',' s',0],['m',' min',0]],update);for(const i of ['j','w'])$(i).addEventListener('change',update);
const to=(r,w)=>{$('j').checked=true;$('w').checked=w;set({r,p:0,m:12},update)};$('slow').onclick=()=>to(.36,true);$('full').onclick=()=>to(1,true);$('notes').onclick=()=>to(.36,false);
"""
    page('startup', 'How long can the start take?', 'Add the waits, then check the wall clock.', body, js, 'Service calls have no limit, so a hung server can exceed any figure here.')

LABS = [
 ('Lab A — Go home?', '230 s used. 30 s to the checkpoint, 28 s more to the goal. You fly with fans.',
  [('Legs: 30 + 1.00 × 28 = 58 s. Padded: 60.9 s.', 'Fan factors.'), ('230 + 60.9 + 6 = 296.9 s.', 'Add the reserve.'), ('Go. With JAXA’s factors it is 300.07 s: go home.', 'The same legs, another verdict.')]),
 ('Lab B — Is it still?', 'The position moved 12 mm in 0.5 s.',
  [('12 ÷ 0.5 = 24 mm/s.', 'From two positions.'), ('The limit is 30 mm/s.', 'Under it.'), ('Still, if the turn is also under 4°.', '8 °/s for 0.5 s.')]),
 ('Lab C — A stock move', 'A straight 4 m leg. JAXA model: 0.2 m/s and 0.01 m/s².',
  [('Time: 4 ÷ 0.2 + 0.2 ÷ 0.01 = 40 s.', 'Speed up, cruise, slow down.'), ('1.5 × 40 + 15 = 75 s.', 'Stretch, then add.'), ('75 s is between 25 and 100.', 'No clamp.')]),
 ('Lab D — Start on a slow machine', 'Speed 0.5. A judge is there. Service waits count wall seconds.',
  [('Simulated waits: 10 + 10 + 45 = 65 s.', 'Servers and gate.'), ('65 ÷ 0.5 = 130 wall seconds.', 'They stretch.'), ('Add 30 + 30: 190 wall seconds.', 'Service waits do not stretch.')]),
]

QUIZ = [
 ('Where does the whole mission run?', ['Inside the start callback', 'Inside rospy.spin()', 'In the probe thread'], 0, 'It blocks that connection’s thread.'),
 ('Why is the nav tuple built new each time?', ['It is faster', 'A reader keeps a clean old copy', 'ROS requires it'], 1, 'Nothing is edited under a reader.'),
 ('Why plan before setting t0?', ['Planning then costs no mission time', 'The judge needs the plan', 'The fans need it'], 0, 'The clock is not running yet.'),
 ('The go-home rule skips the goal…', ['When late', 'Never', 'After a hand-back'], 1, 'The goal only has its hard stop.'),
 ('__finish sends nothing when…', ['ROS is shutting down', 'The goal was missed', 'Fan mode is off'], 0, 'It returns early.'),
 ('After a stop, the loop can still…', ['Publish one more order', 'Start a new checkpoint', 'Report again'], 0, 'It only notices at its next check.'),
 ('The lead limit cannot see…', ['A lag along the leg', 'A sideways miss', 'The push clock'], 1, 'Progress is a projection.'),
 ('An overlapped report with no answer is…', ['Flown again', 'Recorded as 0', 'Counted as 3'], 1, 'The loop carries on.'),
 ('Why is the JAXA path’s margin 8 cm?', ['It arrives 8 cm out on its own', 'It aims off centre on purpose', 'The band is 8 cm'], 1, 'Edge targeting.'),
 ('Which wait has no limit at all?', ['The judge gate', 'A service call', 'The verdict'], 1, 'rospy waits for the reply.'),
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
    gohome(); stopbtn(); lead(); verdictw(); margins(); startupw(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
