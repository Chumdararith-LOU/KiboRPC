"""Generate the offline calculators, labs and quiz for Part 9 (each one HTML file)."""
import json
from html import escape
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/part-9'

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
import evidence_model as M

def clockw():
    body = (slider('d', 'Lines lost in the middle', 2, 0, 6, 0.5) + slider('a', 'The gap starts at', 100, 10, 190, 10)
            + buttons(('none', 'No gap'), ('mid', 'Gap in the middle'), ('early', 'Early gap'))
            + tiles(('w', 'Worst time error'), ('r', 'Fitted rate'), ('e', 'Error at both ends')) + VERDICT + '<div id="chart"></div>')
    js = r"""
function update(){const T=200,d=num('d'),a=num('a'),k=T/(T-d);
 const before=a*k-a,after=a*k-(a+d),w=Math.max(Math.abs(before),Math.abs(after));
 put('w',w.toFixed(2)+' s');put('r',(190*(T-d)/T).toFixed(1)+' /s');put('e','0.00 s');
 put('verdict',d===0?'Every line is dated correctly.':'The middle is wrong, and the ends hide it.');tone('verdict','verdict '+(d===0?'green':'red'));
 const X=t=>30+300*t/T,Y=v=>70-v*9;
 let o='<path d="M30 70H330" stroke="currentColor" stroke-opacity=".4"/>'+tx(4,74,'0 s')+tx(30,138,'start of run')+tx(330,138,'end','currentColor','end')
  +'<path d="M'+X(0)+' 70L'+X(a)+' '+Y(before)+'L'+X(a+d)+' '+Y(after)+'L'+X(T)+' 70" fill="none" stroke="#2563eb" stroke-width="2.5"/>';
 $('chart').innerHTML=pic(146,'Time error along the run: zero at both ends and largest at the gap',o)}
sliders([['d',' s',1],['a',' s',0]],update);
const to=(d,a)=>set({d,a},update);$('none').onclick=()=>to(0,100);$('mid').onclick=()=>to(2,100);$('early').onclick=()=>to(2,50);
"""
    page('clock', 'A gap in the file', 'A 200 s log, 190 lines a second, anchored at both ends.', body, js, 'Ideal anchors. Real ones add their own errors.')

def cover():
    body = (slider('h', 'Largest offset on each axis', 0.35, 0.3, 0.5, 0.05) + slider('r', 'Radius a grade allows', 0.10, 0.05, 0.30, 0.01)
            + buttons(('lv3', 'Lv3, 10 cm'), ('lv1', '30 cm'), ('tight', '5 cm'))
            + tiles(('s', 'Share of poses inside'), ('n', 'Poses inside, of 6480'), ('o', 'Poses outside')) + VERDICT)
    js = r"""
function update(){const h=num('h'),r=num('r'),s=4/3*Math.PI*r**3/(2*h)**3,n=s*6480;
 put('s',(100*s).toFixed(1)+' %');put('n',n.toFixed(0));put('o',(6480-n).toFixed(0));
 put('verdict',s<0.05?'Very few poses test a pass.':'Many poses fall inside this radius.');tone('verdict','verdict '+(s<0.05?'orange':'green'))}
sliders([['h',' m',2],['r',' m',2]],update);
const to=r=>set({h:0.35,r},update);$('lv3').onclick=()=>to(0.10);$('lv1').onclick=()=>to(0.30);$('tight').onclick=()=>to(0.05);
"""
    page('cover', 'What do the test poses cover?', 'Poses are drawn evenly in a cube. Count those inside the distance limit.', body, js, 'Distance only. Angle limits leave even fewer.')

def ticks():
    body = (select('s', 'World step', (('2', '2 ms'), ('5', '5 ms'), ('10', '10 ms'), ('20', '20 ms')), '10')
            + slider('z', 'Samples asked for each second', 30, 10, 60, 1) + slider('h', 'Hold length', 1, 0.5, 3, 0.1)
            + buttons(('code', 'As printed'), ('fine', '2 ms steps'), ('exact', 'Ask for 25'))
            + tiles(('a', 'Samples you get each second'), ('g', 'Gap between samples'), ('n', 'Samples in the hold')) + VERDICT)
    js = r"""
function update(){const s=num('s'),z=num('z'),h=num('h'),g=Math.ceil((1000/z)/s-1e-9)*s,a=1000/g,n=Math.floor(h*1000/g+1e-9)+1;
 put('a',a.toFixed(1)+' Hz');put('g',g+' ms');put('n',String(n));
 const ok=Math.abs(a-z)<0.05;put('verdict',ok?'You get what you asked for.':'Fewer samples than asked.');tone('verdict','verdict '+(ok?'green':'orange'))}
sliders([['z',' Hz',0],['h',' s',1]],update);$('s').addEventListener('change',update);
const to=(s,z)=>{$('s').value=s;set({z,h:1},update)};$('code').onclick=()=>to('10',30);$('fine').onclick=()=>to('2',30);$('exact').onclick=()=>to('10',25);
"""
    page('ticks', 'The judge’s stopwatch', 'The next sample time is set from now, then checked once per step.', body, js, 'A model of the printed judge tick.')

def power():
    body = (slider('n', 'Runs for each version', 128, 3, 900, 1) + slider('s', 'Luck in one run (σ)', 8, 4, 16, 1) + slider('d', 'Real difference', 2, 0.5, 6, 0.5)
            + buttons(('notes', 'The notes’ 128'), ('three', '3 runs'), ('enough', '252 runs'))
            + tiles(('e', 'Standard error'), ('p', 'Power'), ('t', 'Tickets in all')) + VERDICT + '<div id="chart"></div>')
    js = r"""
const erf=x=>{const s=x<0?-1:1;x=Math.abs(x);const t=1/(1+0.5*x);const y=t*Math.exp(-x*x-1.26551223+t*(1.00002368+t*(0.37409196+t*(0.09678418+t*(-0.18628806+t*(0.27886807+t*(-1.13520398+t*(1.48851587+t*(-0.82215223+t*0.17087277)))))))));return s*(1-y)};
const phi=x=>0.5*(1+erf(x/Math.SQRT2));
function update(){const n=num('n'),s=num('s'),d=num('d'),se=s*Math.sqrt(2/n),r=d/se,p=phi(r-1.959964)+phi(-r-1.959964);
 put('e',se.toFixed(2)+' pt');put('p',(100*p).toFixed(0)+' %');put('t',String(2*n));
 put('verdict',p<0.6?'About a coin flip, or worse.':p<0.8?'You may well miss it.':'A good chance to see it.');tone('verdict','verdict '+(p<0.6?'red':p<0.8?'orange':'green'));
 const o=rect(10,10,320,20,'#9ca3af',.18)+rect(10,10,320*p,20,'#2563eb')+'<path d="M266 4V36" stroke="#15803d" stroke-width="2.5"/>'+tx(266,50,'80 %','#15803d','middle');
 $('chart').innerHTML=pic(56,'Power as a bar, with the 80 percent line',o)}
sliders([['n','',0],['s',' pt',0],['d',' pt',1]],update);
const to=n=>set({n,s:8,d:2},update);$('notes').onclick=()=>to(128);$('three').onclick=()=>to(3);$('enough').onclick=()=>to(252);
"""
    page('power', 'Can you see the difference?', 'Unpaired runs, two-sided test at 5 %.', body, js, 'A normal approximation. Small batches do even worse.')

def noise():
    body = (select('w', 'Estimator', (('A', 'A: three nearby points'), ('B', 'B: average from rest'), ('C', 'C: fitted curve')), 'A')
            + slider('t', 'Span (h, or t for B)', 0.25, 0.25, 3, 0.25) + slider('p', 'Position noise', 0.85, 0.3, 2, 0.05)
            + buttons(('a', 'A at 0.25 s'), ('b', 'B at 1 s'), ('c', 'C at 1 s'))
            + tiles(('s', 'Acceleration noise'), ('f', 'As a force'), ('r', 'Peak pulse ÷ noise')) + VERDICT)
    js = r"""
function update(){const w=$('w').value,t=num('t'),p=num('p')/1000;let s;
 if(w==='A')s=Math.sqrt(6)*p/(t*t);else if(w==='B')s=2*Math.SQRT2*p/(t*t);else{const n=Math.floor(2*t*190/4+1e-9)+1;s=p/(t*t)*Math.sqrt(45/n)}
 const f=s*3.216*1000,r=142/f;
 put('s',(s*1000).toFixed(2)+' mm/s²');put('f',f.toFixed(1)+' mN');put('r',r.toFixed(1)+'×');
 put('verdict',r<3?'A strong pulse barely stands out.':f>6?'A strong pulse stands out clearly.':'Even the 11.9 mN baseline is in reach.');tone('verdict','verdict '+(r<3?'red':'green'))}
sliders([['t',' s',2],['p',' mm',2]],update);$('w').addEventListener('change',update);
const to=(w,t)=>{$('w').value=w;set({t,p:0.85},update)};$('a').onclick=()=>to('A',0.25);$('b').onclick=()=>to('B',1);$('c').onclick=()=>to('C',1);
"""
    page('noise', 'How loud is the noise?', 'Peak pulse 142 mN. Fresh noise is assumed on every line.', body, js, 'A, B and C answer different questions. See section 10.')

def lag():
    body = (slider('t', 'Seconds since the start', 1, 0.5, 3, 0.1) + slider('u', 'Fan lag', 10, 0, 100, 5)
            + buttons(('notes', 'First second'), ('nolag', 'No lag'), ('slow', 'Slow fans'))
            + tiles(('f', 'Force the average shows'), ('e', 'Noise, one sigma'), ('z', '174 is this far off')) + VERDICT)
    js = r"""
function update(){const t=num('t'),u=num('u')/1000,x=t*t/2-u*t+(u>0?u*u*(1-Math.exp(-t/u)):0),f=181*2*x/(t*t),e=2*Math.SQRT2*0.00085/(t*t)*3216,z=Math.abs(174-f)/e;
 put('f',f.toFixed(1)+' mN');put('e',e.toFixed(1)+' mN');put('z',z.toFixed(1)+' σ');
 put('verdict',z<=1?'174 fits this story.':z<=2?'174 is a stretch.':'174 does not fit.');tone('verdict','verdict '+(z<=1?'green':z<=2?'orange':'red'))}
sliders([['t',' s',1],['u',' ms',0]],update);
const to=(t,u)=>set({t,u},update);$('notes').onclick=()=>to(1,10);$('nolag').onclick=()=>to(1,0);$('slow').onclick=()=>to(1,50);
"""
    page('lag', '174 or 181 mN?', 'Four fans at full give 181 mN. They need a moment to spin up.', body, js, 'First-order lag, push starting at rest. It reads 174 as measured at this time.')

LABS = [
 ('Lab A — Date a line', 'Rate 190 lines a second. The first line is at 12.0 s. Which line is at 60 s?',
  [('60 − 12 = 48 s after the first line.', 'Take the start away.'), ('48 × 190 = 9120.', 'Seconds times rate.'), ('Line 9120, if no lines are missing.', 'Say the assumption with the answer.')]),
 ('Lab B — Small batch', 'σ = 8 points. 32 runs for each version. What is the SE?',
  [('2 ÷ 32 = 0.0625.', 'Inside the root.'), ('√0.0625 = 0.25, so SE = 8 × 0.25 = 2.0 pt.', 'Times sigma.'), ('A 2 point effect is only 1 SE. You will usually miss it.', 'Power is about 17 %.')]),
 ('Lab C — A noise floor', 'Estimator A, h = 0.5 s, noise 0.85 mm.',
  [('√6 × 0.85 = 2.08 mm.', 'Coefficients 1, −2, 1.'), ('2.08 ÷ 0.25 = 8.3 mm/s².', 'Divide by h squared.'), ('× 3.216 = 27 mN. The baseline is 11.9.', 'One sample cannot see it.')]),
 ('Lab D — Count the samples', 'World step 10 ms. Next sample asked 33.3 ms later. Hold 1 s.',
  [('10, 20, 30 ms are too early. 40 ms passes.', 'First step past 33.3.'), ('1000 ÷ 40 = 25 Hz.', 'The real rate.'), ('Samples at 0, 40, … 1000 ms: 26 in all.', 'Count both ends.')]),
]

QUIZ = [
 ('What does the clock trick assume about the big file?', ['Its lines are evenly spaced in time', 'Its lines are sorted by position', 'Its lines are rounded to 4 places'], 0, 'One rate turns a line number into a time.'),
 ('Why can a gap in the file go unseen?', ['The fit is exact at both ends', 'The search runs backward too', 'The rate is printed for each run'], 0, 'Only the two end anchors make the line.'),
 ('Why use object.__new__ on the judge?', ['To make it without running __init__', 'To copy its rules into a subclass', 'To start its ROS node more slowly'], 0, 'No node is needed to call one method.'),
 ('With 10 ms steps, how often does the fake judge sample?', ['30 times a second', '25 times a second', '100 times a second'], 1, 'Every fourth step.'),
 ('128 unpaired runs each, σ = 8. Power for 2 points?', ['About 52 %', 'About 80 %', 'About 95 %'], 0, 'The effect is only 2 standard errors.'),
 ('What does pairing cancel?', ['The course and gravity-start effects', 'All of the noise in both runs', 'The difference between versions'], 0, 'Both versions meet the same ones.'),
 ('The batch command gets a third flag. What happens?', ['It is silently dropped', 'The run stops with an error', 'It is added to the label'], 0, 'Only $4 and $5 are passed on.'),
 ('Why probe the original bag?', ['A rewritten copy can lose publisher names', 'A copy is too large to open again', 'A copy has no time on its messages'], 0, 'The Python writer keeps one connection per topic.'),
 ('Which needs a standing start?', ['The fitted curve', 'The average from rest', 'The three nearby points'], 1, 'It assumes the speed starts at zero.'),
 ('accel_bursts shows a burst. What can you say?', ['Something accelerated the robot', 'Gravity pushed the robot', 'The fans hit their limit'], 0, 'It fits positions only. The cause needs another tool.'),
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
    clockw(); cover(); ticks(); power(); noise(); lag(); labs(); quiz()
    print(len(list(OUT.glob('*.html'))), 'widgets.')
