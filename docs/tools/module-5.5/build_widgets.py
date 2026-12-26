"""Generate the offline calculators, labs and quiz for Module 5.5."""
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parents[1] / 'docs/source/_static/interactive/module-5.5'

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

def slack():
    body = ('<div class="fields">' + number('d', 'Leg length (m)', 3, 0, 20) + number('s', 'Stop short by (cm)', 5, 0, 25)
            + number('th', 'Turn (degrees)', 90, 0, 180) + number('ds', 'Turn less by (degrees)', 6, 0, 26)
            + number('a', 'Acceleration (m/s²)', 0.01, 0.001, 1) + number('v', 'Speed cap (m/s)', 0.2, 0.01, 2)
            + number('al', 'Turn accel. (rad/s²)', 0.18, 0.01, 5) + number('w', 'Turn rate cap (rad/s)', 0.4363, 0.01, 5) + '</div>'
            + buttons(('short', '20 cm move'), ('one', '1 m leg'), ('lesson', '3 m leg'), ('long', '6.39 m leg'), ('code', 'Code: 4 cm, 4°'))
            + metrics(('t0', 'Move time to centre (s)'), ('t1', 'Move time to edge (s)'), ('sp', 'Saved by distance (s)'),
                      ('sa', 'Saved by angle (s)'), ('leg', 'Saved on this leg (s)'), ('total', 'Over 12 equal legs (s)'))
            + tail('Rest-to-rest model from Module 5.1, translate then turn. The defaults are teaching values, not the study’s own constants.'))
    js = r"""
const ids=['d','s','th','ds','a','v','al','w'],out=['t0','t1','sp','sa','leg','total'];
function update(){if(!guard(ids,out))return;const d=read('d'),a=read('a'),v=read('v'),al=read('al'),w=read('w');
 const d1=Math.max(0,d-read('s')/100),t0=T(d,v,a),t1=T(d1,v,a),th=rad(read('th')),th1=Math.max(0,th-rad(read('ds')));
 const sp=t0-t1,sa=T(th,w,al)-T(th1,w,al);put('t0',fmt(t0,3));put('t1',fmt(t1,3));put('sp',fmt(sp,3));put('sa',fmt(sa,3));put('leg',fmt(sp+sa,3));put('total',fmt(12*(sp+sa),2));
 const lo=Math.max(0,t0-Math.max(4*sp,1)),span=Math.max(t0-lo,1e-9);
 const speed=(len,t)=>{const vp=Math.min(v,Math.sqrt(a*len)),tt=T(len,v,a);return Math.max(0,Math.min(vp,a*t,a*(tt-t)))};
 const times=Array.from({length:201},(_,i)=>lo+span*i/200),peak=Math.max(1e-9,...times.map(t=>Math.max(speed(d,t),speed(d1,t))));
 const poly=(len,c)=>'<polyline fill="none" stroke="'+c+'" stroke-width="3" points="'+times.map(t=>(30+300*(t-lo)/span)+','+(150-110*speed(len,t)/peak)).join(' ')+'"/>';
 $('chart').innerHTML=box(200,'<path d="M30 30V150H340" stroke="#556575" fill="none"/>'+poly(d,'#3569d4')+poly(d1,'#278753')+tx(30,22,'speed in the last seconds of the move')+tx(30,168,fmt(lo,1)+' s')+tx(330,168,fmt(t0,1)+' s','#192636','end')+tx(30,188,'blue: centre · green: edge (arrives sooner)'),'Speed near arrival for centre and edge targets');}
bind(ids,update);
preset('short',{d:0.2,s:5,th:0},update);preset('one',{d:1,s:5,th:90,ds:6},update);preset('lesson',{d:3,s:5,th:90,ds:6,a:0.01,v:0.2,al:0.18,w:0.4363},update);
preset('long',{d:6.39,s:5,th:90,ds:6},update);preset('code',{s:4,ds:4},update);
"""
    page('slack-calculator', 'How much time does stopping short save?', body, js)

def arrival():
    body = ('<div class="fields">' + number('c', 'Commanded offset (cm)', 4, 0, 10) + number('e', 'Arrival miss (cm)', 2.4, 0, 6)
            + number('dir', 'Miss direction (0 = away from centre)', 0, 0, 360) + number('ac', 'Commanded angle off (°)', 4, 0, 10)
            + number('ae', 'Arrival angle miss (°)', 3.5, 0, 8) + '</div>'
            + buttons(('worst', 'Worst reported miss'), ('typ', 'About 1 cm miss'), ('back', 'Miss toward centre'), ('bold', '9 cm command'))
            + metrics(('dist', 'Actual distance (cm)'), ('wd', 'Worst distance for this command (cm)'), ('wa', 'Worst angle (°)'),
                      ('audit', 'Passes the command audit?'), ('lv', 'This arrival inside Lv3?'), ('safe', 'Every direction inside Lv3?'))
            + tail('Limits: judge 10 cm and 10°. Audit 5 cm and 4.5°. Angles are added as a worst case. A flat slice of the real 3-D zone.'))
    js = r"""
const ids=['c','e','dir','ac','ae'],out=['dist','wd','wa','audit','lv','safe'];
function update(){if(!guard(ids,out))return;const c=read('c'),e=read('e'),t=rad(read('dir')),ac=read('ac'),ae=read('ae');
 const x=c+e*Math.cos(t),y=e*Math.sin(t),dist=Math.hypot(x,y),eps=1e-9,wa=ac+ae;
 put('dist',fmt(dist));put('wd',fmt(c+e));put('wa',fmt(wa,1));put('audit',c<=5+eps&&ac<=4.5+eps?'Yes':'No');
 put('lv',dist<=10+eps&&wa<=10+eps?'Yes':'No');put('safe',c+e<=10+eps&&wa<=10+eps?'Yes':'No');
 const k=8,X=v=>180+v*k,Y=v=>160-v*k,cir=(cx,cy,r,f,s,d)=>'<circle cx="'+cx+'" cy="'+cy+'" r="'+r+'" fill="'+f+'" stroke="'+s+'" stroke-width="2"'+(d?' stroke-dasharray="5 4"':'')+'/>';
 $('chart').innerHTML=box(340,cir(X(0),Y(0),10*k,'#eef7f1','#278753')+cir(X(0),Y(0),5*k,'none','#3569d4',true)+cir(X(-c),Y(0),e*k,'#fdf0d8','#bd761d')+cir(X(0),Y(0),3,'#192636','#192636')+cir(X(-c),Y(0),4,'#bd761d','#bd761d')+cir(X(-x),Y(y),6,dist<=10?'#278753':'#c34b45','#192636')+tx(14,24,'dashed: 5 cm audit · solid: 10 cm')+tx(14,326,'large dot: where the robot landed'),'Position of the arrival inside the acceptance circle');}
bind(ids,update);
preset('worst',{c:4,e:2.4,dir:0,ac:4,ae:3.5},update);preset('typ',{c:4,e:1,dir:90},update);preset('back',{c:4,e:2.4,dir:180},update);preset('bold',{c:9,e:2.4,dir:0},update);
"""
    page('arrival-simulator', 'Will the arrival still be Lv3?', body, js)

def geometry():
    body = ('<div class="fields">' + number('l1', 'First leg (m)', 2, 0.5, 10) + number('l2', 'Second leg (m)', 2, 0.5, 10)
            + number('psi', 'Heading change (°)', 0, 0, 180) + number('s', 'Stop short by (cm)', 4, 0, 10) + '</div>'
            + buttons(('straight', 'Straight on'), ('right', 'Right angle'), ('back', 'Turn back'))
            + metrics(('mid', 'Real saving, middle stop (cm)'), ('end', 'Real saving, last stop (cm)'),
                      ('real', 'Real saving, total (cm)'), ('model', 'EdgeModel saving (cm)'), ('gap', 'EdgeModel minus real (cm)'))
            + tail('Two straight legs in a plane. Each stop is short on the side the robot comes from, as in the lesson’s code. Path length only, not time.'))
    js = r"""
const ids=['l1','l2','psi','s'],out=['mid','end','real','model','gap'];
function update(){if(!guard(ids,out))return;const l1=read('l1'),l2=read('l2'),p=rad(read('psi')),s=read('s')/100;
 const c2x=l1+l2*Math.cos(p),c2y=l2*Math.sin(p),p1=l1-s,leg2=Math.hypot(c2x-p1,c2y);
 const mid=(s+l2-leg2)*100,end=s*100,real=mid+end,model=2*s*100;
 put('mid',fmt(mid));put('end',fmt(end));put('real',fmt(real));put('model',fmt(model));put('gap',fmt(model-real));
 const k=150/Math.max(l1,l2),X=x=>30+(x-Math.min(0,c2x))*k*Math.min(1,300/((Math.max(l1,c2x)-Math.min(0,c2x))*k)),sc=Math.min(1,300/((Math.max(l1,c2x)-Math.min(0,c2x))*k)),Y=y=>190-y*k*sc;
 $('chart').innerHTML=box(230,'<path d="M'+X(0)+' '+Y(0)+'L'+X(l1)+' '+Y(0)+'L'+X(c2x)+' '+Y(c2y)+'" stroke="#3569d4" stroke-width="3" fill="none"/>'+[[0,0],[l1,0],[c2x,c2y]].map(q=>'<circle cx="'+X(q[0])+'" cy="'+Y(q[1])+'" r="6" fill="#192636"/>').join('')+tx(X(0),Y(0)+22,'start')+tx(X(l1),Y(0)+22,'stop 1','#192636','middle')+tx(14,22,'The route through the two checkpoint centres'),'Two-leg route shape');}
bind(ids,update);preset('straight',{psi:0},update);preset('right',{psi:90},update);preset('back',{psi:180},update);
"""
    page('geometry-calculator', 'Does every short stop really save distance?', body, js)

def fits():
    body = ('<div class="fields">' + select('diff', 'Difficulty', (('2', 'Very Hard'), ('1', 'Hard'), ('0', 'Normal')))
            + number('p', 'Padding factor', 1.03, 1, 1.5) + number('r', 'Reserve (s)', 6, 0, 60) + '</div>'
            + buttons(('raw', 'Raw medians'), ('margin', 'Module 5.3 margins'))
            + metrics(('limit', 'Largest raw time that passes (s)'), ('count', 'Strategies whose median passes'))
            + tail('Medians are copied from the lesson’s table; the study was not re-run. A passing median does not say how many of the 30 courses pass.'))
    js = r"""
const data=[['Exact centre',[289,339,394]],['Lv3 edge',[282,331,384]],['Lv2 edge',[269,315,364]],['Lv1 edge',[255,298,339]]];
const ids=['p','r'],out=['limit','count'];
function update(){if(!guard(ids,out))return;const i=Number($('diff').value),p=read('p'),r=read('r');let n=0,rows='';
 for(const [name,t] of data){const g=p*t[i]+r,ok=g<=300+1e-9;n+=ok;rows+='<tr><td>'+name+'</td><td>'+t[i]+' s</td><td>'+fmt(g,1)+' s</td><td>'+(ok?'Yes':'No')+'</td></tr>'}
 put('limit',fmt((300-r)/p,1));put('count',n+' of 4');$('chart').innerHTML='<table><thead><tr><th>Strategy</th><th>Raw median</th><th>With margins</th><th>Passes 300 s?</th></tr></thead><tbody>'+rows+'</tbody></table>';}
$('diff').addEventListener('input',update);bind(ids,update);preset('raw',{p:1,r:0},update);preset('margin',{p:1.03,r:6},update);
"""
    page('fits-calculator', 'What does “fits in 300 s” mean?', body, js)

def score():
    body = ('<div class="fields">' + number('n', 'Ordinary checkpoints', 11, 1, 20) + number('k', 'Skipped by the Lv3 route', 1, 0, 20)
            + number('t3', 'Lv3 route finish (s)', 290, 0, 300) + number('tl', 'Lower-grade finish (s)', 298, 0, 300)
            + number('pt', 'Points per lower-grade report (your value)', 8, 0, 10)
            + select('bonus', 'Bonus at the lower grade?', (('1', 'Yes, it counts'), ('0', 'No'))) + '</div>'
            + buttons(('case', 'Lesson case'), ('low', '5 points'), ('high', '9 points'))
            + metrics(('s3', 'Lv3 route score'), ('sl', 'Lower-grade route score'), ('win', 'Higher score'), ('be', 'Break-even points per report'))
            + tail('Score model from Module 5.3: (10 per Lv3 report + 30 if nothing is skipped) × (2 − T/300). The lower-grade points are NOT in the supplied notes. Enter the value from your rulebook.'))
    js = r"""
const ids=['n','k','t3','tl','pt'],out=['s3','sl','win','be'];
function update(){if(!guard(ids,out))return;const n=read('n'),k=read('k');
 if(!Number.isInteger(n)||!Number.isInteger(k)||k>n){out.forEach(o=>put(o,'—'));put('error','Checkpoints must be whole numbers, with skipped no more than the total.');return}
 const b=$('bonus').value==='1'?30:0,m3=2-read('t3')/300,ml=2-read('tl')/300;
 const s3=(10*(n-k+1)+(k===0?30:0))*m3,sl=(read('pt')*(n+1)+b)*ml,be=(s3/ml-b)/(n+1);
 put('s3',fmt(s3));put('sl',fmt(sl));put('win',Math.abs(s3-sl)<1e-9?'Tie':s3>sl?'Lv3 route':'Lower grade');put('be',be>10?'Above 10':fmt(Math.max(0,be)));}
$('bonus').addEventListener('input',update);bind(ids,update);
preset('case',{n:11,k:1,t3:290,tl:298,pt:8,bonus:1},update);preset('low',{pt:5},update);preset('high',{pt:9},update);
"""
    page('score-calculator', 'Is a lower grade really a trap?', body, js)

def audit():
    body = ('<div class="fields">' + number('o', 'Full offset (cm)', 4, 0, 30) + number('g', 'Full early turn (°)', 4, 0, 30)
            + number('ld', 'Audit distance limit (cm)', 5, 0, 30) + number('la', 'Audit angle limit (°)', 4.5, 0, 30)
            + number('away', 'Robot’s distance from checkpoint (cm)', 100, 0, 1000) + number('turn', 'Turn still needed (°)', 60, 0, 180) + '</div>'
            + buttons(('code', 'Code values'), ('b7', '7 cm offset'), ('b8', '8° early'), ('b12', '12 cm offset'), ('noturn', 'No turn needed'))
            + metrics(('tier', 'Tier chosen'), ('shift', 'Commanded offset (cm)'), ('early', 'Commanded angle off (°)'))
            + tail('Simplified audit: distance equals the offset and the angle error equals the early turn. The real scorer.evaluate was not supplied.'))
    js = r"""
const ids=['o','g','ld','la','away','turn'],out=['tier','shift','early'];
function update(){if(!guard(ids,out))return;let chosen=null,rows='';
 [1,0.5,0].forEach((f,i)=>{const s=Math.min(read('o')*f,read('away')),a=Math.min(read('g')*f,read('turn')),ok=s<=read('ld')+1e-9&&a<=read('la')+1e-9;
  let note=chosen?'not tried':ok?'pass, use it':'fail';if(!chosen&&ok)chosen={i:i+1,s,a};rows+='<tr><td>'+(i+1)+'</td><td>'+fmt(s,1)+' cm</td><td>'+fmt(a,1)+'°</td><td>'+note+'</td></tr>'});
 put('tier',chosen?'Tier '+chosen.i:'Exact centre');put('shift',fmt(chosen?chosen.s:0,1));put('early',fmt(chosen?chosen.a:0,1));
 $('chart').innerHTML='<table><thead><tr><th>Tier</th><th>Offset</th><th>Early turn</th><th>Audit</th></tr></thead><tbody>'+rows+'</tbody></table>';}
bind(ids,update);preset('code',{o:4,g:4,ld:5,la:4.5,away:100,turn:60},update);preset('b7',{o:7,g:4},update);preset('b8',{o:4,g:8},update);preset('b12',{o:12,g:4},update);preset('noturn',{o:4,g:4,turn:0},update);
"""
    page('audit-stepper', 'Step through the three-tier audit', body, js)

LABS = {
 'a': ('Lab A — Two ways to read “the last 5 cm”',
       'Use a = 0.010 m/s² and a 20 cm rest-to-rest move. (1) How long do the first and last 5 cm take inside the move? (2) How much time do you save by moving 15 cm instead?',
       ['Whole move: 2√(0.20 / 0.010) = 8.944 s.', 'First 5 cm from rest: √(2 × 0.05 / 0.010) = 3.162 s. Braking mirrors it, so the last 5 cm also take 3.162 s.',
        'A 15 cm move takes 2√15 = 7.746 s. Saving: 1.198 s.', 'A separate 5 cm move takes 4.472 s. The 5 cm you cut from a longer move are worth much less than that.']),
 'b': ('Lab B — Add up a mission',
       'Take twelve legs, each 3 m with a 90° turn (a = 0.010, v = 0.20, α = 0.18, ω = 0.4363). Compare 5 cm and 6° with the code’s 4 cm and 4°.',
       ['3 m is under the 4 m switch distance: saving = 20 × (√3 − √2.95) = 0.290 s for 5 cm, 0.232 s for 4 cm.',
        '90° is above the 60.6° switch angle, so angle saving = slack ÷ ω: 0.240 s for 6°, 0.160 s for 4°.',
        '5 cm and 6°: 0.530 s per leg, 6.4 s for twelve.', '4 cm and 4°: 0.392 s per leg, 4.7 s for twelve.',
        'This ignores route geometry (section 9), so treat it as a rough tally.']),
 'c': ('Lab C — Check the worst case',
       'The worst reported misses are 2.4 cm and 3.5°. Find the worst actual pose for the code’s command and for the audit limit.',
       ['Code command: 4 + 2.4 = 6.4 cm and 4 + 3.5 = 7.5°.', 'Audit limit: 5 + 2.4 = 7.4 cm and 4.5 + 3.5 = 8.0°.',
        'All are under 10 cm and 10°.', 'This holds only while real misses stay within those observed values.']),
 'd': ('Lab D — Attack the fallback',
       'The full tier asks for 4 cm and 4°. The audit allows 5 cm and 4.5°. Find an approach that makes tier 1 fail. Then find the crash in the code excerpt.',
       ['Offset is min(4 cm, distance away), so it is never above 4 cm.', 'Early turn is min(4°, turn), so it is never above 4°.',
        'If the scorer measures against this same checkpoint and aim, no approach fails tier 1.', 'A turn of 0° makes early / turn a division by zero. Guard it.',
        'Run python tools/edge_labs.py to test random approaches.']),
}
QUIZ = [
 ('What is edge targeting?', 'Commanding a stop inside the acceptance zone but short of the exact centre.'),
 ('Which costs more: a 5 cm move from rest, or the extra 5 cm of a 20 cm move?', 'The 5 cm move from rest: 4.47 s against 1.20 s in the teaching model.'),
 ('In one rest-to-rest move, how do the first and last 5 cm compare?', 'They take equal time, because braking mirrors speeding up.'),
 ('In the garage, which miss fails: overshooting or stopping short?', 'Stopping short. It leaves the rear bumper outside.'),
 ('What does EdgeModel change?', 'Only the leg price: it subtracts slack from distance and angle.'),
 ('How much real distance does a short stop save if the robot then carries straight on?', 'None at that stop. The next leg is longer by the same amount.'),
 ('Why is “Hard fits on 6 of 30” hard to square with a 298 s median?', 'A median under 300 s means about half or more finish under 300 s, unless “fits” means something stricter.'),
 ('Can we call Lv1 a trap from the supplied numbers?', 'Not yet. The points for a lower-grade report are missing.'),
 ('With the stated values, when do tiers 2 and 3 run?', 'Never, if the audit measures what the notes describe.'),
 ('What would show the time saved in a real run?', 'Repeated runs with the edge setting on and off, everything else unchanged.'),
]

def build():
    for f in (slack, arrival, geometry, fits, score, audit):
        f()
    for key, (title, task, steps) in LABS.items():
        page(f'lab-{key}', title, f'<p>{escape(task)}</p><details><summary>Reveal the solution</summary><ol>'
             + ''.join(f'<li>{escape(s)}</li>' for s in steps) + '</ol></details>')
    page('checkpoint-quiz', 'Checkpoint quiz — answer before revealing',
         ''.join(f'<details><summary>{i}. {escape(q)}</summary><p>{escape(a)}</p></details>' for i, (q, a) in enumerate(QUIZ, 1)))
    print(len(list(OUT.glob('*.html'))), 'widgets')

if __name__ == '__main__':
    build()
