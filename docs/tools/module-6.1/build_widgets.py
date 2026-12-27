"""Generate the offline calculators, labs and quiz for Module 6.1."""
from pathlib import Path
import json
from html import escape

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-6.1'

FC = json.loads((Path(__file__).resolve().parents[1] / 'reference/fan-capacity.json').read_text())

CSS = ('*{box-sizing:border-box}html{color-scheme:light dark}body{font:16px/1.5 system-ui,sans-serif;margin:0;color:#192636;background:#fff}'
 'main{padding:16px;border:1px solid #cbd5e1;border-radius:14px}h2{font-size:20px;line-height:1.3;margin:0 0 12px}p{margin:8px 0}'
 'label{display:block;font-weight:600;font-size:14px;margin:4px 0}input,select{width:100%;padding:8px;border:1px solid #cbd5e1;border-radius:6px;font:inherit;color:inherit;background:transparent}'
 'select option{color:#192636;background:#fff}button{font:inherit;font-weight:600;padding:8px 12px;background:#3569d4;color:#fff;border:0;border-radius:8px;cursor:pointer;margin:4px 4px 4px 0}'
 'button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #7fa5ff}'
 '.fields,.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0;align-items:end}'
 '.metric{background:#f4f7fb;border:1px solid #d6e0ea;border-radius:10px;padding:10px;min-width:0;align-self:stretch}.metric b{display:block;font-size:20px;overflow-wrap:anywhere}'
 '.caption{font-size:14px;color:#556575}details{border:1px solid #d6e0ea;border-radius:8px;padding:10px;margin:10px 0}summary{font-weight:600;cursor:pointer}'
 'svg{width:100%;height:auto;display:block;max-width:480px;margin:auto}table{width:100%;border-collapse:collapse;font-size:14px}th,td{border:1px solid #d6e0ea;padding:6px;text-align:left}'
 '#error{color:#b02a2a;font-weight:600}@media(prefers-color-scheme:dark){body{background:#1c2027;color:#eef1f6}main,details,input,select,th,td{border-color:#414954}'
 '.metric{background:#282f39;border-color:#414954}.caption{color:#bcc6d1}#error{color:#ff9f9f}select option{color:#eef1f6;background:#282f39}}'
 '@media(max-width:480px){main{padding:12px}.metric b{font-size:17px}}')

COMMON = r"""'use strict';
const $=id=>document.getElementById(id);const put=(id,s)=>{$(id).textContent=s};const read=id=>Number($(id).value);
const fmt=(x,n=2)=>Number(x).toFixed(n);const rad=x=>x*Math.PI/180;
const valid=ids=>ids.every(id=>String($(id).value).trim()!==''&&$(id).checkValidity()&&Number.isFinite(read(id)));
function guard(ids,outs,msg){if(valid(ids)){put('error','');return true}outs.forEach(o=>put(o,'—'));if($('chart'))$('chart').innerHTML='';put('error',msg||'Enter values inside the allowed ranges.');return false}
function bind(ids,fn){ids.forEach(id=>{$(id).addEventListener('input',fn)});fn()}
function preset(id,values,fn){$(id).onclick=()=>{for(const k in values)$(k).value=String(values[k]);fn()}}
const T=(d,v,a)=>d<=0?0:d<=v*v/a?2*Math.sqrt(d/a):d/v+v/a;
const box=(h,body,label)=>'<svg role="img" aria-label="'+label+'" viewBox="0 0 360 '+h+'" xmlns="http://www.w3.org/2000/svg"><rect x="1" y="1" width="358" height="'+(h-2)+'" rx="12" fill="#f8fafc" stroke="#cbd5e1"/>'+body+'</svg>';
const tx=(x,y,s,c='#192636',a='start')=>'<text x="'+x+'" y="'+y+'" font-size="14" font-family="system-ui,sans-serif" fill="'+c+'" text-anchor="'+a+'">'+s+'</text>';
"""
FIT = ("function fit(){try{if(window.frameElement)window.frameElement.style.height=Math.ceil(document.body.getBoundingClientRect().height+8)+'px'}catch(_){}}"
       "if(typeof ResizeObserver!=='undefined')new ResizeObserver(fit).observe(document.body);window.addEventListener('load',fit);")

def page(name, title, body, js=''):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'{name}.html').write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{escape(title)}</title><style>{CSS}</style></head><body><main><h2>{escape(title)}</h2>{body}</main>'
        f'<script>{COMMON}{js}{FIT}</script></body></html>\n')

def number(i, label, value, lo, hi):
    return f'<div><label for="{i}">{label}</label><input type="number" id="{i}" value="{value}" min="{lo}" max="{hi}" step="any" required></div>'
def select(i, label, options):
    o = ''.join(f'<option value="{v}">{t}</option>' for v, t in options)
    return f'<div><label for="{i}">{label}</label><select id="{i}">{o}</select></div>'
def buttons(*items):
    return '<p>' + ''.join(f'<button id="{i}" type="button">{t}</button>' for i, t in items) + '</p>'
def metrics(*items):
    return '<div class="grid">' + ''.join(f'<div class="metric"><span class="caption">{t}</span><b id="{i}">—</b></div>' for i, t in items) + '</div>'
def tail(caption):
    return f'<p id="error" role="status"></p><div id="chart"></div><p class="caption">{caption}</p>'

def leg_race():
    body = ('<div class="fields">' + number('d', 'Leg length (m)', 3, 0, 20) + number('th', 'Turn (degrees)', 90, 0, 180)
            + number('a', 'New acceleration (m/s²)', 0.034, 0.005, 0.1) + number('v', 'New speed cap (m/s)', 0.25, 0.05, 1)
            + number('al', 'New turn accel. (rad/s²)', 0.5, 0.05, 2) + number('w', 'New turn cap (rad/s)', 0.5, 0.05, 2) + '</div>'
            + buttons(('notes', 'Notes’ 3 m leg'), ('slow', 'A weaker push'), ('hop', '10 cm hop'), ('far', '6.39 m leg'))
            + metrics(('stock', 'Stock total (s)'), ('new', 'New total (s)'), ('save', 'Saved (s)'), ('sets', 'What sets the new leg’s time'))
            + tail('Stock: a 0.010, v 0.20, α 0.18, ω 0.4363, gap 1.7, hold 3.0. New: move and turn together, settle 1.6. A model, not a flight.'))
    js = r"""
const ids=['d','th','a','v','al','w'],out=['stock','new','save','sets'];
function update(){if(!guard(ids,out))return;const d=read('d'),th=rad(read('th'));
 const sm=T(d,0.2,0.01),st=T(th,0.4363,0.18),stock=sm+1.7+st+3;
 const nm=T(d,read('v'),read('a')),nt=T(th,read('w'),read('al')),nw=Math.max(nm,nt)+1.6;
 put('stock',fmt(stock));put('new',fmt(nw));put('save',fmt(stock-nw));put('sets',nm>=nt?'The move':'The turn');
 const k=300/Math.max(stock,nw),bar=(x,y,s,c)=>'<rect x="'+x+'" y="'+y+'" width="'+(s*k)+'" height="22" fill="'+c+'"/>';
 $('chart').innerHTML=box(150,tx(20,24,'stock: move, gap, turn, hold')+bar(20,32,sm,'#3569d4')+bar(20+sm*k,32,1.7,'#556575')+bar(20+(sm+1.7)*k,32,st,'#bd761d')+bar(20+(sm+1.7+st)*k,32,3,'#94a3b8')+tx(20,78,'new: move (green), turn (orange), settle')+bar(20,86,nm,'#278753')+bar(20,112,nt,'#bd761d')+bar(20+Math.max(nm,nt)*k,86,1.6,'#94a3b8'),'Timelines of the stock and new leg');}
bind(ids,update);
preset('notes',{d:3,th:90,a:0.034,v:0.25,al:0.5,w:0.5},update);preset('slow',{a:0.019},update);preset('hop',{d:0.1,th:90,a:0.034},update);preset('far',{d:6.39,th:179,a:0.034},update);
"""
    page('leg-race', 'Race the two controllers over one leg', body, js)

def fan_direction():
    data = json.dumps(FC['grid_el_az_N'], separators=(',', ':'))
    body = ('<div class="fields">' + number('az', 'Direction around (°, 0 = x, 90 = y)', 0, 0, 360) + number('el', 'Direction up or down (°, 90 = z)', 0, -90, 90)
            + number('eta', 'Share of capacity used (%)', 80, 10, 100) + number('d', 'Leg length (m)', 3, 0, 20) + '</div>'
            + buttons(('x', 'Best: x'), ('y', 'Along y'), ('z', 'Along z'), ('weak', 'A weak direction'))
            + metrics(('cap', 'Most force that way (N)'), ('acc', 'Acceleration at this share (m/s²)'), ('need', 'Can it give 0.034 m/s²?'), ('leg', 'Leg time with settle (s)'))
            + tail('Upper limits: pure push with no twist, from JAXA’s fan layout, rounded to the nearest 5°. Speed cap 0.25 m/s. Not a measurement.'))
    weak = min(((v, el, az) for el, row in enumerate(FC['grid_el_az_N']) for az, v in enumerate(row)))
    js = f"const G={data};\n" + r"""
const ids=['az','el','eta','d'],out=['cap','acc','need','leg'];
function update(){if(!guard(ids,out))return;const az=Math.round(read('az')/5)%72,el=Math.round((read('el')+90)/5),cap=G[el][az],a=read('eta')/100*cap/3.216;
 put('cap',fmt(cap,3));put('acc',fmt(a,4));put('need',a>=0.034-1e-9?'Yes':'No');put('leg',fmt(T(read('d'),0.25,a)+1.6,1));
 const k=320/0.2,bar=(y,v,c)=>'<rect x="20" y="'+y+'" width="'+(v*k)+'" height="20" fill="'+c+'"/>',need=20+0.034*3.216*k;
 $('chart').innerHTML=box(130,tx(20,22,'capacity this way')+bar(28,cap,'#3569d4')+tx(20,70,'force used at this share')+bar(76,cap*read('eta')/100,'#278753')+'<path d="M'+need+' 26V100" stroke="#c34b45" stroke-width="2" stroke-dasharray="5 4"/>'+tx(need,118,'0.109 N needed','#c34b45','middle'),'Force available against force needed');}
bind(ids,update);
preset('x',{az:0,el:0},update);preset('y',{az:90,el:0},update);preset('z',{az:0,el:90},update);
""" + f"preset('weak',{{az:{weak[2]*5},el:{weak[1]*5-90}}},update);\n"
    page('fan-direction', 'How hard can the fans push that way?', body, js)

def levers():
    yn = (('1', 'On'), ('0', 'Off'))
    body = ('<div class="fields">' + select('acc', 'Higher acceleration (0.034)', yn) + select('spd', 'Higher speed cap (0.25)', yn)
            + select('ovl', 'Move and turn together', yn) + select('set', 'Shorter settle (1.6 s)', yn) + '</div>'
            + buttons(('all', 'All on'), ('none', 'All off'), ('only', 'Overlap only'))
            + metrics(('total', 'Leg time (s)'), ('saved', 'Saved against stock (s)'))
            + tail('3 m and 90°. Faster turn values come with overlap. With overlap off, the stock turn and 1.7 s gap stay. Model values only.'))
    js = r"""
const out=['total','saved'];
function update(){const on=i=>$(i).value==='1',a=on('acc')?0.034:0.01,v=on('spd')?0.25:0.2,s=on('set')?1.6:3,th=rad(90),move=T(3,v,a);
 const stockTurn=T(th,0.4363,0.18),total=(on('ovl')?Math.max(move,T(th,0.5,0.5)):move+1.7+stockTurn)+s,stock=T(3,0.2,0.01)+1.7+stockTurn+3;
 put('total',fmt(total));put('saved',fmt(stock-total));const k=320/stock;
 $('chart').innerHTML=box(120,tx(20,22,'stock')+'<rect x="20" y="30" width="'+(stock*k)+'" height="20" fill="#3569d4"/>'+tx(20,72,'your settings')+'<rect x="20" y="80" width="'+(total*k)+'" height="20" fill="#278753"/>','Leg time against stock');}
for(const i of ['acc','spd','ovl','set'])$(i).addEventListener('input',update);update();
preset('all',{acc:1,spd:1,ovl:1,set:1},update);preset('none',{acc:0,spd:0,ovl:0,set:0},update);preset('only',{acc:0,spd:0,ovl:1,set:0},update);
"""
    page('lever-splitter', 'Switch the levers on one at a time', body, js)

def braking():
    body = ('<div class="fields">' + number('v', 'Speed (m/s)', 0.25, 0, 1) + number('a', 'Braking (m/s²)', 0.034, 0.002, 0.2) + '</div>'
            + buttons(('stock', 'Stock'), ('notes', 'Notes’ values'), ('logged', 'Logged push'), ('even', 'Break-even'))
            + metrics(('dist', 'Braking distance (m)'), ('time', 'Braking time (s)'), ('cmp', 'Against stock’s 2.00 m'))
            + tail('Constant braking, v² / 2a. No delay, pulse or navigation error, all of which add distance.'))
    js = r"""
const ids=['v','a'],out=['dist','time','cmp'];
function update(){if(!guard(ids,out))return;const v=read('v'),a=read('a'),d=v*v/(2*a);put('dist',fmt(d));put('time',fmt(v/a,1));
 put('cmp',Math.abs(d-2)<0.005?'About the same':d<2?'Shorter':'Longer');const k=320/Math.max(d,2);
 $('chart').innerHTML=box(120,tx(20,22,'stock: 2.00 m')+'<rect x="20" y="30" width="'+(2*k)+'" height="20" fill="#3569d4"/>'+tx(20,72,'your values')+'<rect x="20" y="80" width="'+(d*k)+'" height="20" fill="#bd761d"/>','Braking distance against stock');}
bind(ids,update);preset('stock',{v:0.2,a:0.01},update);preset('notes',{v:0.25,a:0.034},update);preset('logged',{v:0.25,a:0.0152},update);preset('even',{v:0.25,a:0.015625},update);
"""
    page('braking-calculator', 'How far does it take to stop?', body, js)

def course():
    body = ('<div class="fields">' + number('legs', 'Legs on the course', 12, 1, 30) + number('per', 'Saved per leg (s)', 13.6, 0, 40)
            + number('base', 'Stock course time (s)', 368, 0, 1000) + number('lim', 'Time limit (s)', 300, 1, 1000) + '</div>'
            + buttons(('low', '15 s per leg'), ('high', '20 s per leg'), ('fit', 'Smallest saving that fits'), ('notes', '13 legs'))
            + metrics(('total', 'Total saved (s)'), ('new', 'New course time (s)'), ('min', 'Saving per leg needed (s)'), ('ok', 'Inside the limit?'))
            + tail('Equal saving on every leg is a simplification. 368 s is the notes’ estimate.'))
    js = r"""
const ids=['legs','per','base','lim'],out=['total','new','min','ok'];
function update(){if(!guard(ids,out))return;const n=read('legs'),p=read('per'),b=read('base'),l=read('lim'),t=n*p,nw=b-t,need=Math.max(0,(b-l)/n);
 put('total',fmt(t,1));put('new',fmt(Math.max(0,nw),1));put('min',fmt(need));put('ok',nw<=l+1e-9?'Yes':'No');const k=320/Math.max(b,l,1),x=20+l*k;
 $('chart').innerHTML=box(120,tx(20,22,'stock')+'<rect x="20" y="30" width="'+(b*k)+'" height="20" fill="#3569d4"/>'+tx(20,72,'after saving')+'<rect x="20" y="80" width="'+(Math.max(0,nw)*k)+'" height="20" fill="'+(nw<=l?'#278753':'#c34b45')+'"/>'+'<path d="M'+x+' 24V106" stroke="#c34b45" stroke-width="2" stroke-dasharray="5 4"/>','Course time against the limit');}
bind(ids,update);preset('low',{legs:12,per:15},update);preset('high',{legs:12,per:20},update);preset('fit',{legs:12,per:5.67},update);preset('notes',{legs:13,per:15},update);
"""
    page('course-budget', 'Does the saving fit the course?', body, js)

def watchdog():
    body = ('<div class="fields">' + select('fix', 'Code', (('0', 'As shown in the excerpt'), ('1', 'With the missing line')))
            + number('delay', 'Time until STAND_BY is confirmed (s)', 0.3, 0.02, 10) + number('gap', 'Rate-limit gap (s)', 0.5, 0.02, 5)
            + number('max', 'Attempts allowed (assumed)', 5, 1, 100) + '</div>'
            + buttons(('shown', 'As shown'), ('fixed', 'Fixed'), ('slow', 'Fixed, slow confirm'))
            + metrics(('sent', 'Goals sent'), ('when', 'Time (s)'), ('res', 'Outcome'))
            + tail('One override, checked 50 times a second. Confirmation is counted from the first goal. MAX_REENGAGE was not given.'))
    js = r"""
const ids=['delay','gap','max'],out=['sent','when','res'];
function update(){if(!guard(ids,out))return;const fix=$('fix').value==='1',delay=Math.round(read('delay')*50),gap=Math.round(read('gap')*50),max=read('max');
 let last=-1e9,count=0,sent=0,first=null,tick=0,res='';const marks=[];
 for(;tick<100000;tick++){if(first!==null&&tick>=first+delay){res='Stock stands by';break}
  if(tick-last<gap)continue;count++;if(count>max){res='FanAbort';break}sent++;marks.push(tick);if(first===null)first=tick;if(fix)last=tick}
 put('sent',String(sent));put('when',fmt(tick/50,2));put('res',res);const k=300/Math.max(tick,1);
 $('chart').innerHTML=box(100,'<path d="M20 60H330" stroke="#556575"/>'+marks.map(m=>'<rect x="'+(20+m*k)+'" y="28" width="3" height="32" fill="'+(fix?'#278753':'#c34b45')+'"/>').join('')+tx(20,86,'0 s')+tx(330,86,fmt(tick/50,2)+' s','#192636','end')+tx(20,20,'each mark is one STAND_BY goal'),'Goals sent over time');}
$('fix').addEventListener('input',update);bind(ids,update);
preset('shown',{fix:0,delay:0.3,gap:0.5,max:5},update);preset('fixed',{fix:1,delay:0.3},update);preset('slow',{fix:1,delay:3},update);
"""
    page('watchdog-simulator', 'Run the watchdog with and without the line', body, js)

LABS = {
 'a': ('Lab A — Work both legs',
       'For 3 m and 90°, find the stock total and the new total. Stock: a 0.010, v 0.20, α 0.18, ω 0.4363, gap 1.7 s, hold 3.0 s. New: a 0.034, v 0.25, α 0.50, ω 0.50, settle 1.6 s.',
       ['Stock move: 3 m is under 0.20² / 0.010 = 4 m, so 2√300 = 34.64 s.', 'Stock turn: 1.571 / 0.4363 + 0.4363 / 0.18 = 6.02 s.',
        'Stock total: 45.37 s (rounded parts add to 45.36).', 'New move: 3 / 0.25 + 0.25 / 0.034 = 19.35 s. New turn: 4.14 s.', 'New total: max(19.35, 4.14) + 1.6 = 20.95 s.']),
 'b': ('Lab B — Test the 80% claim',
       'The mass is 3.216 kg. Fan capacity runs from 0.077 to 0.180 N, with a middle value of 0.096 N. What force does 0.034 m/s² need? What acceleration is 80% of the middle value?',
       ['Force: 3.216 × 0.034 = 0.109 N.', '80% of 0.096 N is 0.077 N.', '0.077 / 3.216 = 0.024 m/s².', 'So 0.034 is not an 80% figure for a typical direction.']),
 'c': ('Lab C — Stop in time',
       'Find the braking distance for stock (0.20 m/s, 0.010), the notes (0.25, 0.034) and the logged push (0.25, 0.0152). Which acceleration makes the new one equal stock?',
       ['Stock: 0.04 / 0.020 = 2.00 m.', 'Notes: 0.0625 / 0.068 = 0.92 m.', 'Logged: 0.0625 / 0.0304 = 2.06 m.', 'Equal: a = 0.0625 / 4.00 = 0.0156 m/s².']),
 'd': ('Lab D — Find the missing lines',
       'Read the watchdog and retry excerpts. Each has a counter or time that the limit depends on. Which update is missing in each?',
       ['Watchdog: nothing sets self.last_reengage = now.', 'Retry: nothing does self.__recoveries += 1.',
        'Both may exist in the real files; the excerpts do not show them.', 'Run python tools/control_labs.py to see both behaviours.']),
}
QUIZ = [
 ('Why can’t better routing close the Very Hard gap?', 'It changes the order of stops, not how fast each leg is flown.'),
 ('Name the three software choices behind the stock limit.', 'Using 40% of the force, a 0.20 m/s cap, and turning after moving. The 3 s hold adds to it.'),
 ('Does the new controller skip stopping at checkpoints?', 'No. Each leg starts and ends at rest and then settles.'),
 ('Sequential time is a sum. What is simultaneous time?', 'The maximum of the two, plus settling.'),
 ('Name the three levers.', 'Overlap, higher push (with a higher speed cap) and shorter settle.'),
 ('Is 0.034 m/s² available in every direction?', 'No. Only about one direction in five can give it, even at full power.'),
 ('Does stronger braking lengthen or shorten braking distance?', 'It shortens it.'),
 ('How many legs does a full Very Hard course have?', '12: eleven checkpoints and the goal.'),
 ('What does the stock controller send when told to stand by?', 'One zero wrench, then nothing.'),
 ('Can the fallback promise that nothing ever crashes?', 'No. It covers detected FanAbort cases only.'),
]

def build():
    for f in (leg_race, fan_direction, levers, braking, course, watchdog):
        f()
    for key, (title, task, steps) in LABS.items():
        page(f'lab-{key}', title, f'<p>{escape(task)}</p><details><summary>Reveal the solution</summary><ol>'
             + ''.join(f'<li>{escape(s)}</li>' for s in steps) + '</ol></details>')
    page('checkpoint-quiz', 'Checkpoint quiz — answer before revealing',
         ''.join(f'<details><summary>{i}. {escape(q)}</summary><p>{escape(a)}</p></details>' for i, (q, a) in enumerate(QUIZ, 1)))
    print(len(list(OUT.glob('*.html'))), 'widgets')

if __name__ == '__main__':
    build()
