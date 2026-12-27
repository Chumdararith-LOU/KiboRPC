"""Generate the offline calculators, labs and quiz for Part 8 (each one HTML file)."""
import json
from html import escape
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/part-8'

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

def select(i, label, options, chosen=None):
    return (f'<label for="{i}">{escape(label)}</label><select id="{i}">'
            + ''.join(f'<option value="{v}"{" selected" if v == chosen else ""}>{escape(t)}</option>' for v, t in options) + '</select>')


sys.path.insert(0, str(Path(__file__).resolve().parent))
import shove_model as M

DIRS = (('nose', 'nose or tail'), ('z', 'up and down (z)'), ('y', 'sideways (y)'), ('weak', 'weakest direction'))
CONSTS = 'const CAP=' + json.dumps(M.CAP) + ';const M=' + str(M.MASS) + ';const L=' + str(M.LOAD_MAX) + ';\n'

def air():
    body = (slider('v', 'Speed of the air past the robot', 0.25, 0, 1.2, 0.01)
            + buttons(('typ', 'Typical draft'), ('max', 'Strong draft'))
            + tiles(('t', 'Public drag table'), ('s', 'Scaled by speed squared'), ('k', 'Peak pulse is this many times bigger'))
            + VERDICT + '<div id="chart"></div>')
    js = 'const TAB=' + json.dumps(M.DRAG_TABLE) + r""";
function table(v){for(let i=1;i<TAB.length;i++){const [a,b]=TAB[i-1],[c,d]=TAB[i];if(v<=c)return b+(d-b)*(v-a)/(c-a)}return TAB[TAB.length-1][1]}
function update(){const v=num('v'),t=table(v)*1000,s=27*(v/1.1)**2;
 put('t',t.toFixed(1)+' mN');put('s',s.toFixed(1)+' mN');put('k',t>0?(142/t).toFixed(0)+'×':'no drag');
 put('verdict',t>11.9?'Bigger than the gravity baseline.':t>0?'Smaller than the gravity baseline.':'Still air.');tone('verdict','verdict '+(t>11.9?'orange':'green'));
 const X=m=>10+320*m/34;let o='';for(const [i,[val,c,name]] of [[t,'#2563eb','draft '+t.toFixed(1)],[11.9,'#d97706','baseline 11.9']].entries()){o+=rect(10,8+40*i,320,14,'#9ca3af',.18)+rect(10,8+40*i,X(Math.min(val,34))-10,14,c)+tx(10,36+40*i,name+' mN')}
 $('chart').innerHTML=pic(82,'Drag from the draft against the gravity baseline',o)}
sliders([['v',' m/s',2]],update);$('typ').onclick=()=>set({v:0.25},update);$('max').onclick=()=>set({v:1.1},update);
"""
    page('air', 'How hard does the draft pull?', 'Drag depends on the air speed past the robot.', body, js,
         'The table is force_table_linear.csv in JAXA’s public simulator. The web may differ.')

def clockw():
    body = (slider('r', 'Simulator speed (real-time factor)', 0.36, 0.2, 1, 0.01) + slider('p', 'playTime, wall minutes', 12, 5, 30, 1)
            + buttons(('web', 'Web'), ('mac', 'Local Mac'), ('long', 'Web, 15 minutes'))
            + tiles(('need', 'Wall time for 300 s'), ('have', 'Simulated time you get'), ('hold', 'A 1 s wall hold lasts'))
            + VERDICT)
    js = r"""
function update(){const r=num('r'),p=num('p'),need=300/r/60,have=p*60*r;
 put('need',need.toFixed(1)+' min');put('have',have.toFixed(0)+' s');put('hold',r.toFixed(2)+' s sim');
 const ok=have>=300-1e-6;put('verdict',ok?'A full 300 s mission fits, before startup.':'A full 300 s mission does not fit.');tone('verdict','verdict '+(ok?'green':'red'))}
sliders([['r','',2],['p',' min',0]],update);
$('web').onclick=()=>set({r:.36,p:12},update);$('mac').onclick=()=>set({r:.5,p:12},update);$('long').onclick=()=>set({r:.36,p:15},update);
"""
    page('clock', 'Two clocks', 'Does the mission fit inside playTime?', body, js, 'It assumes playTime counts wall time. Check that in your setup.')

def shove():
    body = (select('d', 'Direction of the push', DIRS, 'y') + slider('f', 'Pulse strength', 140, 20, 142, 1)
            + slider('t', 'Pulse length', 16, 1, 16, 0.5)
            + buttons(('side', 'Sideways, 16 s'), ('ud', 'Up, 16 s'), ('short', 'Sideways, 10 s'))
            + tiles(('a', 'Drift when the pulse ends'), ('b', 'Slide while braking'), ('c', 'Total'))
            + VERDICT + '<div id="chart"></div>')
    js = CONSTS + r"""
function update(){const cap=L*CAP[$('d').value],F=num('f')/1000,T=num('t'),a=Math.max(0,F-cap)/M,v=a*T,during=.5*a*T*T,after=v*v/(2*cap/M),all=during+after;
 put('a',during.toFixed(2)+' m');put('b',after.toFixed(2)+' m');put('c',all.toFixed(2)+' m');
 put('verdict',a===0?'The fans hold station.':all>2?'Over 2 m: the abort trips.':'Inside the 2 m abort.');tone('verdict','verdict '+(all>2?'red':a===0?'green':'orange'));
 const top=Math.max(2.4,all),X=x=>10+320*x/top;
 let o=rect(10,20,320,22,'#9ca3af',.18)+rect(10,20,X(during)-10,22,'#2563eb')+rect(X(during),20,X(all)-X(during),22,'#d97706')+'<path d="M'+X(2)+' 10V52" stroke="#dc2626" stroke-width="2.5"/>'+tx(X(2),66,'2 m','#dc2626','middle');
 $('chart').innerHTML=pic(72,'Drift during the pulse and slide after it, against the 2 metre abort',o)+key([['#2563eb','during the pulse'],['#d97706','braking afterwards']])}
sliders([['f',' mN',0],['t',' s',1]],update);$('d').addEventListener('change',update);
const to=(d,t)=>{$('d').value=d;set({f:140,t},update)};$('side').onclick=()=>to('y',16);$('ud').onclick=()=>to('z',16);$('short').onclick=()=>to('y',10);
"""
    page('shove', 'Shove the robot', 'It starts at rest and fights at 95% of the fans.', body, js,
         'The best case for any controller with that cap. No baseline, walls or delay.')

def brake():
    body = (select('d', 'Direction of the stop', DIRS, 'weak') + slider('v', 'Speed now', 0.25, 0.05, 0.45, 0.01)
            + buttons(('cruise', 'Full cruise'), ('w11', 'W11 speed'), ('long', 'After a long pulse'))
            + tiles(('t', 'Time to stop'), ('s', 'Distance'), ('k', 'Inside 12 s?')) + VERDICT)
    js = CONSTS + r"""
function update(){const a=L*CAP[$('d').value]/M,v=num('v'),t=v/a,s=v*v/(2*a);
 put('t',t.toFixed(1)+' s');put('s',s.toFixed(2)+' m');put('k',t<=12?'yes':'no');
 put('verdict',t<=12?'BRAKE_MAX_S is long enough.':'The brake times out before the robot stops.');tone('verdict','verdict '+(t<=12?'green':'red'))}
sliders([['v',' m/s',2]],update);$('d').addEventListener('change',update);
const to=(d,v)=>{$('d').value=d;set({v},update)};$('cruise').onclick=()=>to('weak',.25);$('w11').onclick=()=>to('weak',.17);$('long').onclick=()=>to('weak',.36);
"""
    page('brake', 'The braking wall', 'No pulse is pushing. How long does stopping take?', body, js, 'At 95% of the fans, with instant response.')

def spin():
    body = (select('a', 'Spin axis', (('x', 'about x (weak)'), ('z', 'about z (strong)')))
            + slider('w', 'Spin left when the next leg starts', 0.05, 0, 0.8, 0.001)
            + buttons(('gate', 'At the gate'), ('edge', 'Margin gone'), ('graze', 'After a graze'))
            + tiles(('d', 'Extra turn'), ('g', 'Settle gate'), ('h', 'Abort line')) + VERDICT)
    js = 'const AL=' + json.dumps(M.ALPHA) + r""";
function update(){const w=num('w'),d=w*w/(2*AL[$('a').value])*180/Math.PI;
 put('d',d.toFixed(1)+'°');put('g','6°');put('h','60°');
 put('verdict',d>60?'Past the abort line.':d>6?'Past the settle gate.':'Inside the settle gate.');tone('verdict','verdict '+(d>60?'red':d>6?'orange':'green'))}
sliders([['w',' rad/s',3]],update);$('a').addEventListener('change',update);
const to=(a,w)=>{$('a').value=a;set({w},update)};$('gate').onclick=()=>to('x',.05);$('edge').onclick=()=>to('x',.17);$('graze').onclick=()=>to('z',.7);
"""
    page('spin', 'Left-over spin', 'How far does it turn before the fans stop it?', body, js, 'Constant braking at the turn cap. The loop’s delay is left out.')

def worth():
    body = (slider('n', 'A failure happens once in this many runs', 200, 20, 600, 1)
            + slider('c', 'Points lost per failure', 55, 20, 70, 1) + slider('k', 'Price of the fix, points per run', 1.5, 0.1, 3, 0.1)
            + buttons(('hold', 'Wait for calm'), ('even', 'Break-even'), ('upper', 'Top of the range'))
            + tiles(('l', 'Expected loss per run'), ('net', 'Net gain from the fix'), ('be', 'Break-even rate')) + VERDICT)
    js = r"""
function update(){const n=num('n'),c=num('c'),k=num('k'),loss=c/n,net=loss-k;
 put('l',loss.toFixed(2)+' pt');put('net',(net>=0?'+':'')+net.toFixed(2)+' pt');put('be','1 in '+(c/k).toFixed(0));
 put('verdict',net>0?'The fix pays for itself.':'The fix costs more than it saves.');tone('verdict','verdict '+(net>0?'green':'red'))}
sliders([['n','',0],['c',' pt',0],['k',' pt',1]],update);
const to=(n,c,k)=>set({n,c,k},update);$('hold').onclick=()=>to(200,55,1.5);$('even').onclick=()=>to(37,55,1.5);$('upper').onclick=()=>to(36,55,1.5);
"""
    page('worth', 'Is the fix worth it?', 'Compare the expected loss with the price.', body, js, 'It assumes the fix stops every such failure, and that its price does not already include that saving.')

LABS = [
 ('Lab A — A sideways pulse', '0.14 N sideways for 10 s. The fans give 0.095 N at the cap. Mass 3.216 kg.',
  [('Net 0.045 N, so a = 0.0141 m/s².', 'Pulse minus fans, over mass.'), ('Drift 0.71 m. Speed 0.14 m/s.', 'Half a t squared, then a t.'), ('Braking adds 0.34 m: 1.04 m in all. No abort.', 'v squared over 2 a, with a = 0.0294.')]),
 ('Lab B — Stop on the z fans', 'Speed 0.17 m/s. Braking a = 0.036 m/s².',
  [('Time: 0.17 ÷ 0.036 = 4.7 s.', 'v over a.'), ('Distance: 0.17² ÷ 0.072 = 0.40 m.', 'v squared over 2 a.'), ('Twice the speed would need 1.60 m.', 'Distance grows with v squared.')]),
 ('Lab C — Left-over spin', '0.163 rad/s about x. α = 0.127 rad/s².',
  [('0.163² = 0.02657.', 'Square the spin.'), ('÷ (2 × 0.127) = 0.105 rad.', 'The extra turn.'), ('0.105 rad = 6.0°: the whole settle gate.', 'So the gate is 0.05, well below.')]),
 ('Lab D — Price a fix', 'A failure costs 40 points and happens 1 time in 400. The fix costs 0.4 points a run.',
  [('Expected loss: 40 ÷ 400 = 0.1 pt.', 'p times C.'), ('0.1 − 0.4 = −0.3 pt.', 'Loss saved minus price.'), ('It pays only above 1 in 100.', 'C over cost.')]),
]

QUIZ = [
 ('Why can the fans not cancel a peak sideways pulse?', ['The pulse is stronger than those fans', 'The loop runs too slowly', 'The navigation is too noisy'], 0, '0.142 N against 0.0996 N.'),
 ('Why is fan noise harmless although it is large?', ['It averages out over time', 'JAXA’s filter removes it', 'It only turns the robot'], 0, 'Size times duration is what hurts.'),
 ('A 16 s sideways pulse of 0.14 N…', ['Stays inside 2 m', 'Trips the abort while braking', 'Is held at the start point'], 1, '1.81 m drift plus 0.87 m slide.'),
 ('Why plan at 0.80 and fly at up to 0.95?', ['To leave room for corrections', 'To save the battery life', 'To hide noise from the judge'], 0, 'Corrections need spare thrust.'),
 ('What did a cap of 0.75 show?', ['Fewer failures for less score', 'No fewer failures than 0.80', 'A faster mission overall'], 1, 'More margin did not help.'),
 ('Why can gravity not spin the robot?', ['It is too weak to turn it', 'It acts at the centre of mass', 'The fans cancel the spin'], 1, 'No lever arm, no torque.'),
 ('Which fault is not retried?', ['A refused report', 'Old navigation data', 'A long pause'], 1, 'You cannot fly blind.'),
 ('Why read the raw spin before a re-fly?', ['A gate should not trust the estimator it guards', 'The prediction is not computed during a brake', 'JAXA’s controller only accepts raw values'], 0, 'Measure before you commit.'),
 ('A mean over all runs already contains the failures. So…', ['Subtract them once more', 'Do not subtract them again', 'Drop those runs first'], 1, 'Otherwise they count twice.'),
 ('The MPC’s 7 to 9 ms is…', ['The time one solve takes', 'The gap between solves', 'The nav delay'], 0, 'Solves happen about 2.4 times a second.'),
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
    air(); clockw(); shove(); brake(); spin(); worth(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
