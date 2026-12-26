import math
from pathlib import Path
from html import escape
D=Path(__file__).resolve().parents[1]/'docs/source/_static/interactive/module-4.3'
CSS="""*{box-sizing:border-box}html{color-scheme:light dark}body{font:16px/1.52 system-ui,sans-serif;margin:0;color:#192636;background:#fff}main{padding:18px;border:1px solid #cbd5e1;border-radius:14px}h2{font-size:20px;margin:0 0 12px}p{margin:8px 0}label{display:block;font-weight:600;margin:4px 0}input,select{width:100%;padding:8px;border:1px solid #cbd5e1;border-radius:6px;font:inherit;color:inherit;background:transparent}button{font:inherit;font-weight:600;padding:8px 12px;background:#3569d4;color:white;border:0;border-radius:8px;cursor:pointer;margin:4px 4px 4px 0}button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #7fa5ff}.fields,.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0}.metric{background:#f4f7fb;border:1px solid #d6e0ea;border-radius:10px;padding:12px;min-width:0}.metric b{display:block;font-size:21px;line-height:1.3;overflow-wrap:anywhere}.caption{font-size:14px;color:#607080}details{border:1px solid #d6e0ea;border-radius:8px;padding:10px;margin:10px 0}summary{font-weight:600;cursor:pointer}details p{margin:9px 0 0}input:invalid{border-color:#ca4550}svg{width:100%;height:auto;display:block;max-width:620px;margin:auto}#error{color:#b74343;font-weight:600}@media(prefers-color-scheme:dark){body{background:#1c2027;color:#eef1f6}main,details,input,select{border-color:#414954}.metric{background:#282f39;border-color:#414954}.caption{color:#bcc6d1}#error{color:#ff9f9f}}@media(max-width:480px){main{padding:12px}.metric b{font-size:17px}.fields,.grid{gap:7px}}"""
COMMON="""'use strict';const $=id=>document.getElementById(id);const read=id=>Number($(id).value);const put=(id,s)=>{$(id).textContent=s};const fmt=(x,n=2)=>Number(x).toFixed(n);const valid=ids=>ids.every(id=>$(id).value.trim()!==''&&$(id).checkValidity()&&Number.isFinite(read(id)));function bind(ids,fn){ids.forEach(id=>$(id).addEventListener('input',fn));fn()}function clear(ids,msg='Enter valid values within the stated ranges.'){ids.forEach(id=>put(id,'—'));put('error',msg)}function preset(obj,fn){for(const [k,v] of Object.entries(obj))$(k).value=String(v);fn()}function btn(id,fn){$(id).onclick=fn}"""
FIT="""function fit(){try{if(window.frameElement)window.frameElement.style.height=Math.ceil(document.body.getBoundingClientRect().height+8)+'px'}catch(_){}}if(typeof ResizeObserver!=='undefined')new ResizeObserver(fit).observe(document.body);window.addEventListener('load',fit);"""
def write(name,title,body,js=''):
 (D/(name+'.html')).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>{CSS}</style></head><body><main><h2>{escape(title)}</h2>{body}</main><script>{COMMON}{js}{FIT}</script></body></html>')
def num(id,label,val,lo=-1000,hi=1000):
 return f'<div><label for="{id}">{label}</label><input type="number" id="{id}" value="{val}" min="{lo}" max="{hi}" step="any" required></div>'
def fields(*items):return '<div class="fields">'+''.join(items)+'</div>'
def metrics(*pairs):return '<div class="grid">'+''.join(f'<div class="metric"><span class="caption">{label}</span><b id="{id}">—</b></div>' for id,label in pairs)+'</div><p id="error" role="status"></p>'
def select(id,label,opts):return f'<div><label for="{id}">{label}</label><select id="{id}">'+''.join(f'<option value="{v}">{t}</option>' for v,t in opts)+'</select></div>'
def buttons(*pairs):return '<p>'+''.join(f'<button id="{i}" type="button">{escape(t)}</button>' for i,t in pairs)+'</p>'
def note(t):return f'<p class="caption">{escape(t)}</p>'
def reveal(q,a):return '<details><summary>'+escape(q)+'</summary><p>'+escape(a)+'</p></details>'
def lab(name,title,question,answer):
 write(name,title,'<p>'+escape(question)+'</p>'+reveal('Show worked solution',answer))
COMMON += """const deg=x=>x*180/Math.PI;const rad=x=>x*Math.PI/180;const vec=(x,n=4)=>x.map(v=>fmt(Math.abs(v)<.5*10**(-n)?0:v,n)).join(', ');const safe=(ids,out)=>{if(!valid(ids)){clear(out);return false}put('error','');return true};"""
def calc(name,title,inputs,outs,code,presets=(),caption=''):
 ids=[x[0] for x in inputs];out=[x[0] for x in outs]
 import json
 js='const ids='+json.dumps(ids)+',out='+json.dumps(out)+';function update(){if(!safe(ids,out))return;'+code+'}bind(ids,update);'
 for key,label,values in presets:js+="btn("+json.dumps(key)+",()=>preset("+json.dumps(values)+",update));"
 write(name,title,fields(*(num(*x) for x in inputs))+buttons(*[(p[0],p[1]) for p in presets])+metrics(*outs)+note(caption),js)
COMMON += """const yn=b=>b?'Yes':'No';const integer=(...xs)=>xs.every(Number.isInteger);
function gate(reg,conn,entry,period,errorAt=-1,codeError=false){let rows=[];for(let i=0;i<=Math.ceil(45/period)+2;i++){let t=entry+i*period,elapsed=i*period,seen=t>=reg-1e-9,ready=seen&&t>=conn-1e-9,err=errorAt>=0&&Math.abs(elapsed-errorAt)<period/2-1e-10;if(err){ready=false;if(!codeError)seen=false}let limit=seen?45:5;rows.push({t,elapsed,seen,ready,limit,err});if(ready||elapsed>=limit-1e-9)return {t,elapsed,ready,limit,rows};}throw Error('model loop bound');}
function pollAt(t,origin,period){return origin+Math.max(0,Math.ceil((t-origin)/period-1e-10))*period}
"""
calc('timeline-calculator','Compare registration, connection and gate observations',[
 ('r','Registration relative to signal (s)',-2.4,-120,120),('c','Observed connection relative to signal (s)',0.5,-120,120),('g','Gate confirmed relative to signal (s)',1.8,-120,120)],
 [('span','Registration → gate interval (s)'),('cspan','Registration → connection obs. (s)'),('gspan','Connection obs. → gate (s)'),('prior','Transport observed before signal?')],
 "let r=read('r'),c=read('c'),g=read('g');if(c<r||g<c)return clear(out,'Use ordered illustrative observations: registration ≤ connection ≤ gate.');put('span',fmt(g-r,3));put('cspan',fmt(c-r,3));put('gspan',fmt(g-c,3));put('prior',yn(c<0));",
 [('w1','W1 endpoints; illustrative connection',{'r':-2.4,'c':.5,'g':1.8}),('w2','W2 illustrative prereqs',{'r':-8,'c':-7.5,'g':2})],
 'W1 registration/gate and W2 connection/gate endpoints come from notes. Intermediate W1 connection and W2 registration are illustrative, not logged values; these intervals are not handshake duration.')
calc('timestamp-calculator','Subtract log times in the same minute',[
 ('a','Publication or first event (seconds within minute)',18.996,0,59.999),('b','Connection or second event (seconds within minute)',22.656,0,59.999)],
 [('delta','Second minus first (s)'),('abs','Absolute separation (s)'),('order','Ordering')],
 "let a=read('a'),b=read('b');put('delta',fmt(b-a,3));put('abs',fmt(Math.abs(b-a),3));put('order',b>a?'Second event later':b<a?'Second event earlier':'Same timestamp');",
 [('e6','E6 publication → link',{'a':18.996,'b':22.656}),('e7','E7 link → publication',{'a':42.705,'b':48.044})],
 'For logs in the same minute and clock domain only. Subtract full timestamps for minute/hour/day rollover; clock skew affects comparison.')
calc('bus-calculator','Compare the supplied filter and defensive fixture predicate',[
 ('n','Registered judge? (0/1)',1,0,1),('peer','Matching judge identity? (0/1)',1,0,1),('topic','Correct /gs/data topic? (0/1)',1,0,1),('dir','Direction: 0 inbound, 1 outbound, 2 both',1,0,2),('status','Connected flag: 0 false, 1 true, 2 absent',1,0,2),('rec','Additional required judge is missing? (0/1)',0,0,1),('code','RPC success status? (0/1)',1,0,1)],
 [('source','Source-style level of evidence'),('strict','Strict fixture evidence'),('reason','Strict result detail')],
 "let a=['n','peer','topic','dir','status','rec','code'].map(read);if(!integer(...a))return clear(out,'Use integer flags.');let [n,p,t,d,s,r,c]=a,src=n===1&&p===1&&t===1&&r===0&&c===1,strict=src&&d>=1&&s===1;put('source',src?'Ready':'Unconfirmed');put('strict',strict?'Ready':'Unconfirmed');put('reason',!n?'No registered judge':!c?'RPC failed':!p?'Wrong identity':!t?'Wrong topic':r?'Additional judge missing':d===0?'Inbound row':s!==1?'Disconnected or unknown':'Matching outgoing true row');",
 [('good','Connected judge',{'n':1,'peer':1,'topic':1,'dir':1,'status':1,'rec':0,'code':1}),('dis','Disconnected row',{'status':0}),('incoming','Inbound row',{'status':1,'dir':0}),('missing','Second judge missing',{'dir':1,'rec':1}),('failed','RPC failed',{'rec':0,'code':0})],
 'One candidate bus row plus extra-missing flag: reproduces source topic/name filtering versus stricter six-field teaching assumption. Real peer URI/flag schemas vary.')
calc('adaptive-calculator','Trace the adaptive 45/5 timeout',[
 ('reg','Registration after gate entry (s)',4,0,100),('conn','Connection after gate entry (s)',20,0,100),('step','Ideal poll period (s)',.2,.05,1),('err','Forced error time (−1 = none, on a poll) (s)',-1,-1,100),('kind','Error kind (0 exception, 1 non-success bus code)',0,0,1)],
 [('time','Gate returns at (s)'),('result','Return evidence'),('limit','Limit on final poll (s)'),('count','Poll count'),('seen','First observed registration (s)'),('firsterr','Error observed at (s)')],
 "let r=read('reg'),c=read('conn'),s=read('step'),e=read('err'),k=read('kind');if(c<r||!integer(k))return clear(out,'Require connection ≥ registration and integer error kind.');let z=gate(r,c,0,s,e,k===1),a=z.rows.find(x=>x.seen),b=z.rows.find(x=>x.err);put('time',fmt(z.elapsed,4));put('result',z.ready?'Ready':'Timed out / unconfirmed');put('limit',z.limit);put('count',z.rows.length);put('seen',a?fmt(a.elapsed,4):'Not observed');put('firsterr',b?fmt(b.elapsed,4):'None observed');",
 [('nominal','Register 4, connect 20',{'reg':4,'conn':20,'step':.2,'err':-1,'kind':0}),('throws','Exception at 10 s',{'err':10,'kind':0}),('badcode','Non-success bus code',{'err':10,'kind':1}),('late','Register at 6 / connect 7',{'reg':6,'conn':7,'err':-1}),('lateconn','Register 4 / connect 48',{'reg':4,'conn':48,'err':-1})],
 'Ideal discrete polling, no RPC/scheduling time; error applied to a poll less than half a period away. Limit measured from entry. A non-success bus code case assumes judge seen.')
calc('decision-calculator','Hypothetical attempt vs abort under uncertainty',[
 ('p','Probability of permitted successful attempt (0–1)',.8,0,1),('s','Benefit if successful (equivalent units)',100,0,1000),('c','Cost of failed attempt (equivalent units)',10,0,1000),('a','Abort outcome (equivalent units)',0,-1000,1000)],
 [('ev','Expected outcome for attempt'),('diff','Difference vs abort'),('break','Break-even success probability'),('compare','Toy comparison')],
 "let p=read('p'),s=read('s'),c=read('c'),a=read('a'),ev=p*s-(1-p)*c,den=s+c;put('ev',fmt(ev,5));put('diff',fmt(ev-a,5));put('break',den>0?fmt((a+c)/den,5):'Undefined');put('compare',ev>a?'Attempt higher in toy model':ev<a?'Abort higher in toy model':'Equal');",
 [('benign','Benign assumptions',{'p':.8,'s':100,'c':10,'a':0}),('costly','Higher failure cost',{'p':.2,'s':100,'c':100,'a':0})],
 'Illustrative probability example only. Not permission to start or move when required conditions are unconfirmed. Real safety/rule constraints override a numerical score comparison.')
calc('clock-calculator','Convert simulation and wall time',[
 ('rtf','Real-time factor',.36,.000001,10),('sim','Sim-time wait (s)',45,0,2000),('wall','Wall budget (s)',180,0,5000)],
 [('wallneed','Equivalent wall wait (s)'),('simspan','Equivalent sim time (s)'),('ratio','Wall/sim ratio'),('model','Meaning')],
 "let r=read('rtf'),s=read('sim'),w=read('wall');put('wallneed',fmt(s/r,6));put('simspan',fmt(w*r,6));put('ratio',fmt(1/r,6));put('model','Constant positive RTF only');",
 [('default','Source RTF 0.36',{'rtf':.36,'sim':45,'wall':180}),('five','5 sim seconds',{'sim':5}),('realtime','RTF 1',{'rtf':1})],
 'A paused sim clock or blocked RPC is outside this constant-rate conversion. Do not use converted time instead of a monotonic wall watchdog.')
calc('poll-calculator','Ideal detection granularity',[
 ('t','Transition relative to time zero (s)',.2875,0,100),('origin','First poll time (s)',0,0,100),('hz','Polling frequency (Hz)',5,.01,100)],
 [('period','Period (s)'),('next','First ideal poll at or after transition (s)'),('lag','Detection delay (s)'),('count','Poll index from zero')],
 "let t=read('t'),o=read('origin'),h=read('hz'),p=1/h,z=pollAt(t,o,p);put('period',fmt(p,7));put('next',fmt(z,7));put('lag',fmt(z-t,7));put('count',Math.round((z-o)/p));",
 [('source','5 Hz example',{'t':.2875,'origin':0,'hz':5}),('late','Gate begins after link',{'t':.2875,'origin':1.8,'hz':5})],
 'If first poll occurs after the transition, delay includes time before gate started, not only quantization. RPC and scheduling omitted.')
calc('budget-calculator','Old timer preflight expense vs reported local restart',[
 ('budget','Nominal scored-time budget (s)',300,.001,10000),('setup','Pre-announcement setup (sim s)',12,0,10000),('rtf','Constant RTF',.36,.000001,10)],
 [('fraction','Old timer consumed (%)'),('old','Old nominal remaining (s)'),('new','Local restart illustrative remaining (s)'),('wall','Setup wall duration (s)')],
 "let b=read('budget'),s=read('setup'),r=read('rtf');put('fraction',fmt(100*s/b,4));put('old',fmt(Math.max(0,b-s),4));put('new',fmt(b,4));put('wall',fmt(s/r,4));",
 [('setupcase','12 s setup',{'budget':300,'setup':12,'rtf':.36}),('gatecase','45 s wait',{'setup':45})],
 'Local clock model under source-reported valid-start semantics; actual official timing, watchdog, motion and playTime constraints remain.')
calc('hardstop-calculator','Compare local and judge elapsed timers',[
 ('local','Local elapsed at same instant (s)',225.4,0,1000),('judge','Judge elapsed at same instant (s)',222.3,0,1000),('hard','Local ordinary hard stop (s)',285,0,1000),('goal','Local goal hard stop (s)',294,0,1000),('limit','Nominal judge limit (s)',300,0,1000)],
 [('lead','Local elapsed − judge elapsed (s)'),('hj','Judge elapsed at ordinary hard stop (s)'),('gj','Judge elapsed at goal hard stop (s)'),('hm','Ordinary nominal margin (s)'),('gm','Goal nominal margin (s)')],
 "let l=read('local')-read('judge'),h=read('hard')-l,g=read('goal')-l,b=read('limit');put('lead',fmt(l,4));put('hj',fmt(h,4));put('gj',fmt(g,4));put('hm',fmt(b-h,4));put('gm',fmt(b-g,4));",
 [('l1','L1 observation',{'local':225.4,'judge':222.3,'hard':285,'goal':294,'limit':300}),('zero','No local lead',{'judge':225.4}),('behind','Local clock behind 8 s',{'judge':233.4})],
 'Assumes simultaneous comparison, constant offset and common rate. Negative nominal margin means danger; remaining braking, finish/hold and rule obligations must also fit.')
calc('startup-calculator','Serial main-flow latency and independent judge link',[
 ('ctl','Controller server wait (s)',4,0,100),('rep','Report action wait (s)',4,0,100),('course','Course retrieval (s)',2,0,100),('reg','Judge registration relative to signal (s)',-2,-120,120),('conn','Judge connection relative to signal (s)',10.8,-120,120),('poll','Ideal gate poll period (s)',.2,.05,1),('plan','Planning (s)',.2,0,100),('svc','Service/relay to publish (s)',3,0,100)],
 [('entry','Gate entry (s)'),('wait','Gate wait (s)'),('evidence','Gate result'),('send','Nominal publication time (s)'),('margin','Publication minus link (s)'),('result','Toy delivery')],
 "let pre=read('ctl')+read('rep')+read('course'),r=read('reg'),c=read('conn'),p=read('poll');if(c<r)return clear(out,'Connection must not precede registration.');let z=gate(r,c,pre,p),s=z.t+read('plan')+read('svc');put('entry',fmt(pre,4));put('wait',fmt(z.elapsed,4));put('evidence',z.ready?'Ready':'Unconfirmed');put('send',fmt(s,4));put('margin',fmt(s-c,4));put('result',s>=c-1e-9?'Toy event delivered':'Toy event lost');",
 [('example','14 s sample',{'ctl':4,'rep':4,'course':2,'reg':-2,'conn':10.8,'poll':.2,'plan':.2,'svc':3}),('pre','Already connected before signal',{'conn':-1,'reg':-2}),('late','Late link',{'conn':80,'reg':-2})],
 'Ideal stable connection, serial stages, immediate polls, no RPC overhead beyond editable stages. Toy event delivery does not imply valid application start.')
calc('race-calculator','Synthetic unlatched race comparison',[
 ('reg','Registration after signal (s)',0,0,120),('conn','Connection after signal (s)',3.7,0,120),('entry','Gate entry after signal (s)',0,0,120),('step','Ideal poll period (s)',.2,.05,1),('relay','Planning/send delay after return (s)',0,0,30)],
 [('regret','Registration-only return (s)'),('regdel','Registration-only event'),('gret','Two-question return (s)'),('proof','Gate evidence'),('gdel','Two-question event'),('limit','Nominal limit on last poll')],
 "let r=read('reg'),c=read('conn'),e=read('entry'),p=read('step'),d=read('relay');if(c<r)return clear(out,'Connection must not precede registration.');let ro=Math.min(pollAt(r,e,p),pollAt(e+5,e,p)),z=gate(r,c,e,p),a=ro+d,b=z.t+d;put('regret',fmt(ro,4));put('regdel',a>=c-1e-9?'Delivered':'Lost');put('gret',fmt(z.t,4));put('proof',z.ready?'Ready':'Unconfirmed');put('gdel',b>=c-1e-9?'Delivered':'Lost');put('limit',z.limit);",
 [('late37','3.7 s delayed connection',{'reg':0,'conn':3.7,'entry':0,'step':.2,'relay':0}),('late60','60 s delayed connection',{'conn':60}),('lateReg','Register at 6, connect 7',{'reg':6,'conn':7}),('pre','Prereq completes after link',{'reg':0,'conn':3.7,'entry':4})],
 'Comparison uses a five-second cap for registration-only toy gate. Immediate stable persistent link; all events in same time domain. Unconfirmed means no proof, not a real start instruction.')
calc('latch-calculator','Synthetic event replay semantics',[
 ('pub','First toy event publication time (s)',0,0,100),('conn','Subscriber connects at (s)',2,0,100),('second','Second event time (−1 = none, else ≥ first)',-1,-1,100)],
 [('unlatched','Unlatched observed items'),('latched','Latched observed items'),('first','First event replayed from latch?')],
 "let a=read('pub'),c=read('conn'),b=read('second');if(b>=0&&b<a)return clear(out,'Second publication cannot precede first.');let events=[{t:a,id:'A'}];if(b>=0)events.push({t:b,id:'B'});let live=events.filter(x=>x.t>=c).map(x=>x.id),old=events.filter(x=>x.t<c),lat=old.length?[old.at(-1).id+' (replay)',...live]:live;put('unlatched',live.join(', ')||'None');put('latched',lat.join(', ')||'None');put('first',yn(old.length>0&&old.at(-1).id==='A'));",
 [('one','One old event',{'pub':0,'conn':2,'second':-1}),('overwrite','B overwrites A before connect',{'second':1}),('live','Subscriber already connected',{'pub':1,'conn':0,'second':2})],
 'Toy event order: connection available at equal timestamp. Latched state retains latest item only. No modification of official topic or live replay.')
calc('score-calculator','Compare two valid-run example scores',[
 ('base','Assumed identical base points',150,0,1000),('budget','Time budget (s)',300,.001,10000),('ta','Run A time (s)',157.54,0,10000),('tb','Run B time (s)',147.6,0,10000),('earlier','Earlier score for comparison',197.7,0,1000),('hyp','Hypothetical comparison difference (pt)',10,0,1000)],
 [('a','Illustrative score A'),('b','Illustrative score B'),('slope','Score loss rate (pt/s)'),('diff','B minus A (pt)'),('time','A minus B (s)'),('frac','Hypothetical difference / earlier gap (%)')],
 "let B=read('base'),T=read('budget'),a=read('ta'),b=read('tb'),e=read('earlier'),h=read('hyp');if(a>T||b>T)return clear(out,'This teaching formula is only used for valid times inside the budget.');let A=B*(1+(T-a)/T),C=B*(1+(T-b)/T);put('a',fmt(A,5));put('b',fmt(C,5));put('slope',fmt(B/T,5));put('diff',fmt(C-A,5));put('time',fmt(a-b,5));put('frac',C>e?fmt(100*h/(C-e),4):'No positive earlier gap');",
 [('w13','W13 and KSR comparison',{'base':150,'budget':300,'ta':157.54,'tb':147.6,'earlier':197.7,'hyp':10}),('e6','Illustrative E6 single score',{'base':90,'ta':256.3,'tb':256.3,'earlier':0,'hyp':10})],
 'Conditional formula for valid runs and equal base. E6 uses later rules illustratively. Timing arithmetic is not evidence of rule evasion or permission to change measured timing.')
lab('lab-a','Lab A — Reproduce the timing race','Sweep 0, 3.7, 10, 30, 60 seconds, with stable registration from t=0 and no relay delay.','Ideal gate returns 0, 3.8, 10, 30, 45 s. First four deliver; 60 s case times out unconfirmed and toy event is lost. Registration present means 45 s branch. Actual source-reported scores need the project simulator/logs.')
lab('lab-b','Lab B — Timestamp arithmetic','Calculate E6/E7, E6 illustrative score, and L1 elapsed difference.','E6 22.656−18.996=3.660 s. E7 48.044−42.705=5.339 s. E6 illustrative 90×(1+43.7/300)=103.11 pt, not logged. L1 225.4−222.3=3.1 s local lead, assuming same instant/rate.')
lab('lab-c','Lab C — Registered vs connected','Draw discovery, negotiation, TCP link and data. Explain W1 and W2.','Judge registers with master; master supplies publisher URI to subscriber; judge requests topic and opens TCP connection to API; API publishes. W1 interval 4.2 s between observations; W2 link already observed before signal but gate passes later due to prerequisites. Neither isolates handshake duration.')
lab('lab-d','Lab D — Adaptive wait','Register at 4 s, connect at 20 s; exception at 10 s. RTF .36.','Initial deadline t=5, then t=45 (same origin). Healthy gate observes link at t=20. Exception resets seen=False, so t=10≥5 returns unconfirmed immediately. Bus non-success code with seen=True keeps 45. 45/.36=125 s wall if RTF constant.')
lab('lab-e','Lab E — Synthetic event and parser','Compare one-shot, gate and latch; construct counterexamples.','Registration-only may send before link. Gate only succeeds within observed deadlines and stable link. Register 6/connect 7: gate times out 5; register 4/connect 48: gate times out 45. Latch replays latest item only; B can overwrite A. Reject false-connected/inbound rows in six-field teaching schema. No live ROS.')
lab('lab-f','Lab F — Responsible score arithmetic','Compute W13, KSR, residual and earlier gap fractions.','150×(1+(300−157.54)/300)=221.23; at 147.6 gives 226.2. Gap 4.97 pt = 9.94 s at .5 pt/s. 10/28.5=35.1%, 10/38.06=26.3%, not most. Conditional arithmetic cannot identify competitor conduct; clarify rules and use valid start.')
questions=[
 ('Why is startup a race?','Independent participants become ready at different times; no implicit ordering ensures the receiver is ready.'),
 ('Which XML-RPC calls go where?','getSystemState and lookupNode query the master; getBusInfo queries the API node itself.'),
 ('Who initiates TCPROS connection?','Subscriber requests topic from publisher and initiates transport; publisher sends data over the link.'),
 ('Why query the API publisher?','Its local bus info gives outgoing transport evidence for its own publication. It is not app receipt proof.'),
 ('Why require matching judges, not recorder?','Recorder subscribing does not grade. All-judges heuristic is conservative but a spurious matching name can cause timeout.'),
 ('What changes when registrations appear at 4 s?','Deadline changes from 5 to 45 seconds since entry. The elapsed timer does not restart.'),
 ('What if query throws at 10 seconds?','Source wrapper sets judge_seen=False; elapsed exceeds short limit, so returns unconfirmed. A non-success code preserving seen differs.'),
 ('What can probe see before gate?','Negative offsets relative to start signal because it runs from launch. First-seen marks are not exact transition times.'),
 ('Why store two clocks?','Sim time may be zero/paused; wall timestamps help chronology. Use monotonic duration for hard wall limits.'),
 ('Why can 45 sim seconds cost 125 wall seconds?','At constant RTF=.36, divide by .36. It still costs playTime regardless of local score-clock origin.'),
 ('Why can local hard stops be conservative?','Local timer starts earlier than judge timer in reported observation. Same-rate +3.1 lead makes local 285 read 281.9 on judge. Verify actual timing and remaining finish margin.'),
 ('What is the intent and limitation of finally?','Cleanup control and handle failed startup; each step can fail, duplicate/uncertain remote state requires protocol-aware handling. No guaranteed result.'),
 ('What does latching do?','Replays most recent retained message to later connection if enabled, not complete event history. Do not alter official topic.'),
 ('What does the 4.97-point W13 comparison prove?','Arithmetic matches 9.94 s given base 150 and assumed formula, not a particular competitor strategy or timing violation. Mechanically possible is not authorization.')
]
write('checkpoint-quiz','Checkpoint quiz — explain before revealing',''.join(reveal(q,a) for q,a in questions))
print('Generated',len(list(D.glob('*.html'))),'widgets.')
