import math
from pathlib import Path
from html import escape
D=Path(__file__).resolve().parents[1]/'docs/source/_static/interactive/module-4.2'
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
COMMON += """const level=(x,a)=>{for(let i=0;i<a.length;i++)if(x<=a[i])return 3-i;return 0};const lv=n=>n?'Lv'+n:'0 (Fail)';const dlev=x=>level(x,[100,200,300]);const alev=x=>level(x,[10,20,30]);const yn=b=>b?'Yes':'No';"""
calc('drift-calculator','Predict the last-sample distance',[
 ('d','Last reported outward offset (mm)',90,0,1000),('v','Outward velocity (mm/s)',20,0,500),('age','Navigation age (s)',.1,0,10),('end','Report to last sample (s)',1.3,0,20)],[
 ('now','Estimated offset now (mm)'),('last','Predicted last sample (mm)'),('grade','Example distance level'),('safe','50 mm guard passes?'),('slow','Strictly below 10 mm/s?'),('head','Lv3 headroom (mm)')],
 "let d=read('d'),v=read('v'),a=read('age'),t=read('end'),n=d+v*a,z=n+v*t;put('now',fmt(n));put('last',fmt(z));put('grade',lv(dlev(z)));put('safe',yn(d<=50));put('slow',yn(v<10));put('head',fmt(100-z));",
 [('teaser','90 mm / 20 mm/s',{'d':90,'v':20,'age':.1,'end':1.3}),('guard','Guard envelope',{'d':50,'v':10,'age':.1,'end':1.3}),('lab','Lab A: 9 mm/s',{'d':50,'v':9,'age':.1,'end':1.3}),('first','First report',{'end':4})],
 'Constant directly outward motion, no other error and example bands. Strict speed condition is different from the closed envelope used in arithmetic.')
calc('grade-calculator','Compare pose grade with a stricter report guard',[
 ('d','Distance (mm)',80,0,1000),('c','Centering (°)',12,0,180),('r','Roll (°)',4,0,180)],
 [('dl','Distance'),('cl','Centering'),('rl','Roll'),('level','Pose level'),('guard','Illustrative _safe')],
 "let d=read('d'),c=read('c'),r=read('r'),ls=[dlev(d),alev(c),alev(r)],n=Math.min(...ls);['dl','cl','rl'].forEach((id,i)=>put(id,lv(ls[i])));put('level',lv(n));put('guard',yn(n===3&&d<=50&&c<=6&&r<=6));",
 [('betray','90 mm with perfect aim',{'d':90,'c':0,'r':0}),('good','Inside guard',{'d':30,'c':5,'r':5}),('outside','120 mm',{'d':120,'c':0,'r':0})],
 'Illustrative all-three-required rubric 100/200/300 mm, 10/20/30°. Guard is 50 mm / 6°; motion and dwell still required.')
calc('equivalence-calculator','Same level is not the same number',[
 ('a','Referee distance (m)',.071,0,2),('b','Mirror distance (m)',.099,0,2),('tol','Strict metric error tolerance (m)',.000001,.000000000001,1)],
 [('levels','Distance levels (referee/mirror)'),('diff','Absolute numeric error (m)'),('disc','Discrete assertion'),('num','Continuous assertion'),('both','Combined check')],
 "let a=read('a'),b=read('b'),t=read('tol'),la=dlev(a*1000),lb=dlev(b*1000),v=Math.abs(a-b);put('levels',lv(la)+' / '+lv(lb));put('diff',fmt(v,10));put('disc',yn(la===lb));put('num',yn(v<t));put('both',la===lb&&v<t?'PASS':'FAIL');",
 [('sameband','Same band, wrong metric',{'a':.071,'b':.099}),('close','Almost identical',{'a':.071,'b':.0710002}),('boundary','Boundary disagreement',{'a':.1,'b':.1000002})],
 'Distance only; compare angular metrics separately in degrees. The tolerance is strict (<), not ≤.')
calc('population-calculator','Compute random-test volume and pose count',[
 ('side','Cube side (m)',.7,.001,10),('r3','Inner distance radius (m)',.1,0,5),('r1','Outer distance radius (m)',.3,0,5),('sets','Course sets',3,1,100),('cps','Total checkpoints per set',36,1,1000),('n','Poses per checkpoint',60,1,10000)],
 [('count','Total poses'),('norm','Largest cube offset (m)'),('small','Inside inner sphere (%)'),('big','Inside outer sphere (%)'),('outside','Outside outer sphere (%)'),('expected','Expected count inside inner')],
 "let s=read('side'),r=read('r3'),R=read('r1'),k=read('sets'),c=read('cps'),n=read('n');if(![k,c,n].every(Number.isInteger)||r>R||R>s/2)return clear(out,'Require integer counts and 0 ≤ inner ≤ outer ≤ cube half-side.');let a=4*Math.PI*r**3/3/s**3,b=4*Math.PI*R**3/3/s**3,N=k*c*n;put('count',N.toLocaleString('en-US'));put('norm',fmt(Math.sqrt(3)*s/2,6));put('small',fmt(100*a,5));put('big',fmt(100*b,5));put('outside',fmt(100*(1-b),5));put('expected',fmt(N*a,2));",
 [('source','Source configuration',{'side':.7,'r3':.1,'r1':.3,'sets':3,'cps':36,'n':60})],
 'Volume ratio exact only for concentric spheres contained in the sampling cube. Expected count is not realized sample count.')
calc('timeline-calculator','Nominal hold and response timing',[
 ('lag','Normal lag (s)',.3,0,10),('first','First-report extra lag (s)',2.7,0,20),('h','Hold duration (s)',1,.01,20),('reply','Reply lag (s)',.2,0,10),('hz','Sample rate (Hz)',30,.1,200)],
 [('normal','Normal sample window (s)'),('nreply','Normal reply (s)'),('firstw','First window (s)'),('freply','First reply (s)'),('ratio','First/normal report-to-end exposure'),('samples','Nominal intervals / inclusive samples')],
 "let l=read('lag'),a=read('first'),h=read('h'),r=read('reply'),f=read('hz'),n=l+h,b=l+a+h;put('normal',fmt(l)+' → '+fmt(n));put('nreply',fmt(n+r));put('firstw',fmt(l+a)+' → '+fmt(b));put('freply',fmt(b+r));put('ratio',fmt(b/n,4)+'×');put('samples',fmt(h*f,3)+' / '+(Math.ceil(h*f-1e-10)+1));",
 [('source','JLAG [0.3, 2.7, 0.2]',{'lag':.3,'first':2.7,'h':1,'reply':.2,'hz':30})],
 'Inclusive teaching sampler includes both endpoints; noninteger interval counts add a shortened final interval. Real ticks and clocks can differ.')
calc('hold-sampler','Sample a scalar drifting pose and optional delayed pulse',[
 ('d','Reported distance (mm)',90,0,1000),('age','Observation age (s)',.1,0,10),('v','Outward drift (mm/s)',20,0,500),('lag','Sampling start (s)',.3,0,10),('h','Hold duration (s)',1,.001,10),('hz','Sample rate (Hz)',30,.1,200),('cen','Constant centering (°)',0,0,180),('roll','Constant roll (°)',0,0,180),('ps','Pulse start after report (s)',.5,0,20),('acc','Additional outward acceleration (m/s²; persists to end)',0,0,2)],
 [('count','Inclusive ideal samples'),('start','First distance (mm)'),('last','Last distance (mm)'),('md','Max sampled distance (mm)'),('ma','Max sampled angle (°)'),('worst','Worst sampled level'),('partial','First five sample grades')],
 "let d=read('d'),a=read('age'),v=read('v'),l=read('lag'),h=read('h'),hz=read('hz'),c=read('cen'),r=read('roll'),s=read('ps'),acc=read('acc'),n=Math.ceil(h*hz-1e-10),ds=[],ls=[];for(let i=0;i<=n;i++){let t=l+Math.min(i/hz,h),z=d+v*(a+t)+500*acc*Math.max(0,t-s)**2;ds.push(z);ls.push(Math.min(dlev(z),alev(c),alev(r)))}put('count',ds.length);put('start',fmt(ds[0],5));put('last',fmt(ds.at(-1),5));put('md',fmt(Math.max(...ds),5));put('ma',fmt(Math.max(c,r),3));put('worst',lv(Math.min(...ls)));put('partial',ls.slice(0,5).map(lv).join(', '));",
 [('static','Static 30 mm',{'d':30,'v':0,'age':.1,'lag':.3,'h':1,'hz':30,'acc':0,'cen':0,'roll':0}),('drift','Drift 90 mm',{'d':90,'v':20,'age':.1,'acc':0,'lag':.3,'h':1,'cen':0,'roll':0}),('pulse','Lab E delayed fought pulse',{'d':50,'v':10,'age':.1,'lag':.3,'h':1,'ps':.5,'acc':(.14-.95*.071)/3.216,'cen':0,'roll':0})],
 'Ideal endpoint-inclusive sample times; pulse starts after report and persists through end. Constant-angle assumptions are explicit. Not actual _judge_tick.')
calc('ledger-calculator','Compare fought and unfought displacement budgets',[
 ('d','Report offset (mm)',50,0,1000),('v','Outward speed bound (mm/s)',10,0,500),('age','Observation age (s)',.1,0,10),('end','Report to sample end (s)',1.3,0,20),('tau','Pulse acceleration duration (s)',1.4,0,20),('m','Mass (kg)',3.216,.001,100),('f','Disturbance force (N)',.14,0,10),('cap','Opposing force capacity (N)',.071,0,10),('fraction','Available fraction (0–1)',.95,0,1)],
 [('base','Offset + drift (mm)'),('af','Fought acceleration (m/s²)'),('df','Fought excursion (mm)'),('du','Unfought excursion (mm)'),('tf','Fought total (mm)'),('tu','Unfought total (mm)'),('mf','Fought headroom (mm)'),('mu','Unfought headroom (mm)')],
 "let b=read('d')+read('v')*(read('age')+read('end')),m=read('m'),f=read('f'),u=f/m,a=Math.max(0,f-read('cap')*read('fraction'))/m,q=read('tau');if(q>read('age')+read('end')+1e-10)return clear(out,'Pulse duration must fit the modeled exposure.');let df=500*a*q*q,du=500*u*q*q;for(let [id,val] of Object.entries({base:b,af:a,df:df,du:du,tf:b+df,tu:b+du,mf:100-b-df,mu:100-b-du}))put(id,fmt(val,id==='af'?8:5));",
 [('weak','Weakest path',{'d':50,'v':10,'age':.1,'end':1.3,'tau':1.4,'m':3.216,'f':.14,'cap':.071,'fraction':.95}),('nose','Nose capacity',{'cap':.181}),('typical','Typical 3 mm initial',{'d':3,'cap':.071})],
 'Net outward acceleration clamped at zero under ideal capacity cancellation; does not model delayed control, residual velocity or acceleration after the selected duration. For full-window example only.')
calc('angular-calculator','Compute a simplified angular drift budget',[
 ('a','Initial angular error (°)',6,0,180),('w','Angular speed bound (rad/s)',.02,0,3.2),('age','Observation age (s)',.1,0,10),('end','Report to sample end (s)',1.3,0,20)],
 [('rate','Angular speed (°/s)'),('drift','Additional angle (°)'),('total','Total angle bound (°)'),('spare','Headroom to 10° (°)')],
 "let w=deg(read('w')),d=w*(read('age')+read('end')),t=read('a')+d;put('rate',fmt(w,7));put('drift',fmt(d,7));put('total',fmt(t,7));put('spare',fmt(10-t,7));",
 [('normal','Normal report',{'a':6,'w':.02,'age':.1,'end':1.3}),('first','First report',{'end':4})],
 'Single angular scalar bound only; actual sightline motion/rotation and roll need separate treatment.')
calc('stillness-calculator','Check settled-report predicates',[
 ('d','Distance (mm)',30,0,1000),('c','Centering (°)',4,0,180),('r','Roll (°)',4,0,180),('v','Bias-subtracted speed (mm/s)',8,0,500),('w','Angular speed (rad/s)',.015,0,10),('dwell','Elapsed continuous ready time (s)',.3,0,10),('progress','Translation AND rotation progress ready? (0/1)',1,0,1),('pending','Pending report? (0/1)',0,0,1),('fresh','Fresh required data? (0/1)',1,0,1)],
 [('geo','Geometric guard'),('slow','Both slow checks'),('ready','All predicates now'),('timer','Dwell state'),('send','Settled report readiness')],
 "let d=read('d'),c=read('c'),r=read('r'),v=read('v'),w=read('w'),t=read('dwell'),p=read('progress'),q=read('pending'),f=read('fresh');if(![p,q,f].every(Number.isInteger))return clear(out,'Flags must be 0 or 1.');let g=d<=50&&c<=6&&r<=6,s=v<10&&w<.02,b=g&&s&&p===1&&q===0&&f===1;put('geo',yn(g));put('slow',yn(s));put('ready',yn(b));put('timer',b?fmt(t,3)+' s':'Reset to 0');put('send',b&&t>=.3?'READY':'WAIT');",
 [('readycase','All conditions ready',{'d':30,'c':4,'r':4,'v':8,'w':.015,'dwell':.3,'progress':1,'pending':0,'fresh':1}),('spin','Spinning',{'w':.03}),('breakcase','Not enough dwell',{'w':.015,'dwell':.2}),('pend','Pending request',{'dwell':.3,'pending':1})],
 'Assumes thresholds from supplied notes; requires explicit fresh data as a defensive teaching predicate. Does not call any API.')
calc('overlap-calculator','Reference vs actual in one signed axis',[
 ('ref','Signed reference error (mm)',50,-300,300),('err','Signed tracking error (mm)',57,-300,300)],
 [('r','Reference distance (mm)'),('actual','Actual distance (mm)'),('upper','Triangle-inequality upper bound (mm)'),('gate','Reference distance gate (only)'),('grade','Actual distance level')],
 "let r=read('ref'),e=read('err');put('r',fmt(Math.abs(r)));put('actual',fmt(Math.abs(r+e)));put('upper',fmt(Math.abs(r)+Math.abs(e)));put('gate',yn(Math.abs(r)<=50));put('grade',lv(dlev(Math.abs(r+e))));",
 [('out','Outward disturbance',{'ref':50,'err':57}),('in','Opposite direction',{'ref':50,'err':-57})],
 'Scalar illustration only; real gate also includes attitudes. Same bounds in a common frame are required for the triangle inequality.')
calc('flythrough-calculator','Straight-line path inside a scoring sphere',[
 ('r','Illustrative radius (mm)',100,.001,1000),('x','Signed approach report offset (mm)',-85,-1000,1000),('b','Lateral offset (mm)',0,-1000,1000),('v','Forward speed (mm/s)',80,0,1000),('lag','Hold start (s)',.3,0,10),('h','Hold duration (s)',1,.001,10),('reserve','Extra time reserve (s)',0,0,10),('margin','Shrink radius by spatial margin (mm)',0,0,999)],
 [('width','Effective half-width (mm)'),('first','First sample x (mm)'),('last','Last sample x (mm)'),('worst','Worst sampled nominal distance (mm)'),('available','Remaining forward travel (mm)'),('time','Time to forward edge (s)'),('max','Speed ceiling including reserve (mm/s)'),('fit','Report and reserved interval inside reduced sphere?')],
 "let r=read('r'),x=read('x'),b=read('b'),v=read('v'),l=read('lag'),end=l+read('h'),res=read('reserve'),m=read('margin'),R=r-m;if(R<=0||Math.abs(b)>R)return clear(out,'No usable chord in reduced radius.');let h=Math.sqrt(R*R-b*b),s=x+v*l,e=x+v*end,avail=h-x,valid=Math.abs(x)<=h,good=valid&&x+v*(end+res)<=h;put('width',fmt(h,5));put('first',fmt(s,5));put('last',fmt(e,5));put('worst',fmt(Math.max(Math.hypot(s,b),Math.hypot(e,b)),5));put('available',fmt(avail,5));put('time',valid?(v>0?fmt(avail/v,5):'Infinite (stationary)'):'Report outside');put('max',valid?fmt(avail/(end+res),5):'Report outside');put('fit',yn(good));",
 [('normal','S8 nominal centerline',{'r':100,'x':-85,'b':0,'v':80,'lag':.3,'h':1,'reserve':0,'margin':0}),('firstcase','First hold',{'lag':3}),('lateral','60 mm lateral',{'lag':.3,'b':60,'reserve':.2}),('validlateral','Report at −75 mm lateral',{'x':-75,'b':60,'reserve':.2})],
 'Nominal constant forward speed and lateral offset; checks report plus reserved path, not required stationarity, attitudes, collision or actual tracking.')
calc('risk-calculator','Distinguish gross benefit from observed mean',[
 ('n','Runs per variant',200,1,100000),('a','Baseline imperfect runs',1,0,100000),('b','Candidate imperfect runs',2,0,100000),('base','Conditional lost base points',40,0,1000),('mult','Score multiplier',1.475,0,10),('gain','Candidate gain (pt/run)',.24,-1000,1000),('round','Independent runs per round',10,1,1000),('gross','Gain is gross before failures? (1 yes, 0 observed mean)',0,0,1)],
 [('p0','Baseline risk estimate (%)'),('p1','Candidate risk estimate (%)'),('cost','Conditional loss (pt)'),('extra','Incremental expected loss (pt/run)'),('net','Interpretable candidate mean benefit'),('r0','Baseline round ≥1 failure (%)'),('r1','Candidate round ≥1 failure (%)'),('hole','One loss / round length (pt)')],
 "let n=read('n'),a=read('a'),b=read('b'),k=read('round'),g=read('gross');if(![n,a,b,k,g].every(Number.isInteger)||a>n||b>n)return clear(out,'Require integer counts, imperfect ≤ trials, flag 0 or 1.');let p=a/n,q=b/n,cost=read('base')*read('mult'),extra=(q-p)*cost,gain=read('gain');put('p0',fmt(p*100,4));put('p1',fmt(q*100,4));put('cost',fmt(cost,4));put('extra',fmt(extra,5));put('net',fmt(g===1?gain-extra:gain,5)+(g===1?' (modeled net)':' (observed; no subtraction)'));put('r0',fmt(100*(1-(1-p)**k),5));put('r1',fmt(100*(1-(1-q)**k),5));put('hole',fmt(cost/k,5));",
 [('observed','Observed +0.24 mean',{'n':200,'a':1,'b':2,'base':40,'mult':1.475,'gain':.24,'round':10,'gross':0}),('grosscase','Hypothetical gross gain',{'gross':1})],
 'Point estimates only. Uses rounded 59-point conditional cost by default (40×1.475). Round probability assumes independent identical trials. Check real bonus and whether mean already includes failures.')
lab('lab-a','Lab A — Grade versus guard','Explain Lv3 now, Lv2 after 30 mm, and predict the hold.','90 mm → Lv3 but fails 50 mm guard; 120 mm → Lv2. Last = 90+20×1.4=118 mm. At 50 mm and 9 mm/s, last=62.6 mm, spare=37.4 mm. 64 mm is the 10 mm/s envelope.')
lab('lab-b','Lab B — Nominal sampling windows','Use JLAG=[0.3,2.7,0.2], H=1 and 30 Hz.','Normal [0.3,1.3], reply 1.5; first [3,4], reply 4.2. Both span 1 s. About 30 intervals; ideal endpoint-inclusive gives 31. First exposure ratio 4/1.3≈3.08; observed ticks depend on clocks and schedule.')
lab('lab-c','Lab C — Pulse margins','Weakest direction fought/unfought; redo for nose capacity 0.181 N.','Fought opposition .06745 N, net .07255 N, a=.02256 m/s², excursion 22.11 mm; total 86.11. Unfought 42.66 mm; total 106.66. Nose at 95% gives .17195 N, exceeding .14, so ideal outward net is clamped at zero, total 64 mm; not a real safety guarantee.')
lab('lab-d','Lab D — Offline fixture and sampling coverage','Run tools/hold_labs.py and explain the four loading tricks.','Stubs supply imports/classes, clock supplies fixed now(), non-main runpy skips the guarded main, object.__new__ bypasses the raising constructor. 3×36×60=6,480. Fractions 1.2212% and 32.9730%. Boundary and singular cases remain important.')
lab('lab-e','Lab E — Hold simulator','Calculate static, drifting and delayed-pulse worst distance.','Static 30 mm → Lv3. 90+20×1.4=118 mm → Lv2. At .5 s pulse start, only .8 s acts before last sample, so 50+14+500×(.07255/3.216)×.8²≈71.22 mm → Lv3 with zero angles. 86.11 mm assumes 1.4 s pulse, not this delayed pulse.')
lab('lab-f','Lab F — Fly-through geometry','Find centerline travel, endpoint, time to edge, ceiling; add 60 mm lateral and .2 s reserve.','104 mm traveled, +19 mm endpoint, available 185 mm, time 2.3125 s, ceiling 142.31 mm/s. Nominal max sampled absolute offset 61 mm, source reports 63–65. At lateral 60 mm half-width=80 mm so −85 mm report is outside. Moving report to −75 mm gives 155 mm available, ceiling 103.33 mm/s for 1.5 s, pending other constraints.')
questions=[
 ('What are the three questions?','What does the judge compute, when does it sample, and where will the actual robot be?'),
 ('Why predict rather than react?','Accepted checkpoint reports are described as locked; verdict comes after the hold. Action success is not score.'),
 ('Which four loader tricks?','Module stubs, message classes, duck-typed clock, non-main runpy; additionally object.__new__ can bypass construction.'),
 ('Why two equivalence assertions?','A wrong number may land inside the same grade band. Compare discrete result and each metric in its own units.'),
 ('What is the nominal first-report interval?','Samples from 3.0 to 4.0 s after report; reply 4.2 s. Duration remains 1 s.'),
 ('Which nominal ledger term breaches 100 mm?','Unfought pulse ~42.66 mm → total ~106.66 mm, under stated scalar assumptions.'),
 ('Why is the overlap gate not an actual pose guarantee?','It checks leg.ref, the desired trajectory. A tracking error can add to actual offset.'),
 ('What does the S9 arithmetic really establish?','If +.24 is gross, .24−.005×59=−.055 modeled net. If it is observed mean with failures, retain +.24 and reject under reliability criterion.'),
 ('Why does a C1 flag observation not define legality?','Enforcement in one test does not establish authorization. Use only inputs the actual rules permit.'),
 ('Difference between STILL_S and judge H?','0.3 s illustrative pre-report readiness dwell vs 1.0 s sampling duration after the lag.'),
 ('What is the nominal fly-through maximum distance in the sample interval?','61 mm at t=.3 s, with constant centerline speed 80 mm/s and report at −85 mm; actual geometry/attitude must be verified.'),
 ('Why does Lv2 not automatically block goal acceptance?','The shown goal gate checks a positive goal level and all reported checkpoint IDs; perfect-run bonus is distinct.')
]
write('checkpoint-quiz','Checkpoint quiz — explain before revealing',''.join(reveal(q,a) for q,a in questions))
print('Generated',len(list(D.glob('*.html'))),'widgets.')
