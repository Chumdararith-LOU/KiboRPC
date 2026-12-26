from pathlib import Path
from html import escape
D=Path(__file__).resolve().parents[1]/'docs/source/_static/interactive/module-3.3'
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
calc('bias-calculator','Bias vector magnitude and tolerance share',[
 ('vx','Velocity bias X (mm/s)',-5.6,-100,100),('vy','Velocity bias Y (mm/s)',-4.3,-100,100),('vz','Velocity bias Z (mm/s)',.24,-100,100),('px','Position bias X (mm)',-2.1,-100,100),('py','Position bias Y (mm)',-1.8,-100,100),('pz','Position bias Z (mm)',-.07,-100,100)],[
 ('v','Velocity norm (mm/s)'),('p','Position norm (mm)'),('vr','Share of 10 mm/s (%)'),('pr','Share of 50 mm (%)')],
 "let v=Math.hypot(...['vx','vy','vz'].map(read)),p=Math.hypot(...['px','py','pz'].map(read));put('v',fmt(v,5));put('p',fmt(p,5));put('vr',fmt(10*v,3));put('pr',fmt(2*p,3));",
 [('source','Source bias',{'vx':-5.6,'vy':-4.3,'vz':.24,'px':-2.1,'py':-1.8,'pz':-.07}),('zero','No bias',{k:0 for k in ['vx','vy','vz','px','py','pz']})],'No noise in this comparison. Norm ratios are not pass probabilities.')
calc('delay-calculator','Motion during delayed observation',[
 ('v','Initial signed speed (m/s)',.25,-1,1),('a','Signed acceleration (m/s²)',.034,-1,1),('w','Signed turn rate (rad/s)',.5,-10,10),('t','Delay (ms)',100,0,5000)],[
 ('p','Signed displacement (mm)'),('angle','Signed angle (°)'),('pr','Magnitude / 50 mm (%)'),('ar','Magnitude / 6° (%)')],
 "let t=read('t')/1000,p=1000*(read('v')*t+.5*read('a')*t*t),a=deg(read('w')*t);put('p',fmt(p,5));put('angle',fmt(a,5));put('pr',fmt(2*Math.abs(p),3));put('ar',fmt(100*Math.abs(a)/6,3));",
 [('cruise','Source cruise',{'v':.25,'a':.034,'w':.5,'t':100}),('still','Stationary',{'v':0,'a':0,'w':0})],'One-dimensional motion and fixed rotation axis; no wrapping or other errors.')
calc('age-calculator','Modeled sensor age plus arrival and reuse age',[
 ('delay','Built-in delay (ms)',100,0,5000),('lookup','History discretization (ms)',1,0,50),('transport','Transport / queue delay (ms)',0,0,5000),('reuse','Time since receipt (ms)',40,0,10000),('v','Constant speed (m/s)',.25,0,5)],[
 ('total','Total effective age (ms)'),('travel','Motion over total age (mm)'),('extra','Extra motion beyond model (mm)'),('stale','Fan receipt-age gate (>500 ms)')],
 "let t=read('delay')+read('lookup')+read('transport')+read('reuse');put('total',fmt(t,3));put('travel',fmt(t*read('v'),3));put('extra',fmt((t-read('delay'))*read('v'),3));put('stale',read('reuse')>500?'Stale':'Not triggered by age alone');",
 [('normal','Nominal reuse',{'delay':100,'lookup':1,'transport':0,'reuse':40,'v':.25}),('lost','No new receipt',{'reuse':600})],'All terms assumed in equivalent time units and nonoverlapping; age gate is not a safety guarantee.')
calc('average-calculator','Stationary calibration precision',[
 ('sigma','Velocity noise σ per axis (mm/s)',1.5,0,100),('n','Independent sample count N',100,1,10000),('rate','Sample rate (Hz)',20,.1,1000)],[
 ('se','Per-axis SE (mm/s)'),('rms','3D residual RMS (mm/s)'),('duration','Nominal collection time (s)'),('span','First-to-last span (s)')],
 "if(!Number.isInteger(read('n')))return clear(out,'Use a whole-number count.');let n=read('n'),s=read('sigma')/Math.sqrt(n),r=read('rate');put('se',fmt(s,6));put('rms',fmt(Math.sqrt(3)*s,6));put('duration',fmt(n/r,4));put('span',fmt((n-1)/r,4));",
 [('ten','10 samples',{'n':10}),('hundred','100 samples',{'n':100}),('twohundred','200 samples',{'n':200})],'IID, zero-mean component noise, known true zero velocity, no real drift; source learns at most 100 in engage.')
calc('frame-calculator','World-fixed bias expressed in rotated body axes',[
 ('x','World X (mm/s)',-5.6,-100,100),('y','World Y (mm/s)',-4.3,-100,100),('z','World Z (mm/s)',.24,-100,100),('yaw','Body yaw (°)',90,-360,360)],[
 ('body','Body components X, Y, Z (mm/s)'),('length','Vector magnitude (mm/s)')],
 "let t=rad(read('yaw')),x=read('x'),y=read('y'),z=read('z'),b=[Math.cos(t)*x+Math.sin(t)*y,-Math.sin(t)*x+Math.cos(t)*y,z];put('body',vec(b,5));put('length',fmt(Math.hypot(...b),5));",
 [('yaw0','Aligned',{'yaw':0}),('yaw90','90° yaw',{'yaw':90})],'Planar yaw rotation; v_body = Rᵀ v_world. A fixed own-frame bias can be subtracted in that frame.')
calc('window-calculator','Noise from pose differencing',[
 ('sigma','Position σ per axis (mm)',.85,0,100),('window','Time between positions (s)',.5,.001,60),('limit','Stillness threshold (mm/s)',30,.001,1000)],[
 ('sd','Signed component SD (mm/s)'),('ratio','Threshold / per-axis SD'),('mean','Expected stationary norm (mm/s)'),('rms','Stationary norm RMS (mm/s)')],
 "let s=Math.SQRT2*read('sigma')/read('window');put('sd',fmt(s,5));put('ratio',s?fmt(read('limit')/s,5):'No modeled noise');put('mean',fmt(s*Math.sqrt(8/Math.PI),5));put('rms',fmt(Math.sqrt(3)*s,5));",
 [('long','0.5 s',{'window':.5}),('medium','0.1 s',{'window':.1}),('short','0.05 s',{'window':.05})],'Assumes two independent equally noisy positions, three independent axes. Longer window measures net displacement, not all intermediate motion.')
calc('stillness-calculator','Fan-path stillness vs pose-difference linear test',[
 ('vx','Reported vx (mm/s)',-5.2,-200,200),('vy','Reported vy (mm/s)',-4.8,-200,200),('vz','Reported vz (mm/s)',.4,-200,200),('bx','Learned bx (mm/s)',-5.6,-100,100),('by','Learned by (mm/s)',-4.3,-100,100),('bz','Learned bz (mm/s)',.24,-100,100),('omega','Angular speed magnitude (rad/s)',.005,0,10),('d','Net pose distance (mm)',1.5,0,10000),('dt','Actual pose interval (s)',.5,.001,60)],[
 ('v','Corrected velocity norm (mm/s)'),('fan','Fan norm thresholds'),('diff','Pose difference speed (mm/s)'),('jaxa','JAXA linear threshold only')],
 "let v=Math.hypot(read('vx')-read('bx'),read('vy')-read('by'),read('vz')-read('bz')),d=read('d')/read('dt');put('v',fmt(v,5));put('fan',v<10&&read('omega')<.02?'Passes both norms':'Fails at least one');put('diff',fmt(d,5));put('jaxa',read('dt')<.5?'Window too short':d<30?'Linear passes':'Linear fails');",
 [('source','Near stationary',{'vx':-5.2,'vy':-4.8,'vz':.4,'bx':-5.6,'by':-4.3,'bz':.24,'omega':.005,'d':1.5,'dt':.5}),('glide','Real glide',{'vx':14.4,'vy':-4.3,'vz':.24,'d':10,'dt':.5})],'Strict less-than tests. JAXA angular threshold not given in source; this tool does not determine actual judge validity.')
calc('predictor-calculator','Replay two constant-acceleration intervals',[
 ('v','Initial velocity (mm/s)',250,-1000,1000),('a1','First acceleration (mm/s²)',34,-1000,1000),('t1','First interval (ms)',40,0,1000),('a2','Second acceleration (mm/s²)',-20,-1000,1000),('t2','Second interval (ms)',60,0,1000)],[
 ('p1','Position after segment 1 (mm)'),('v1','Velocity after segment 1 (mm/s)'),('p2','Total displacement (mm)'),('v2','Final velocity (mm/s)')],
 "let t=read('t1')/1000,u=read('t2')/1000,v=read('v'),a=read('a1'),b=read('a2'),p=v*t+.5*a*t*t,w=v+a*t;put('p1',fmt(p,6));put('v1',fmt(w,6));put('p2',fmt(p+w*u+.5*b*u*u,6));put('v2',fmt(w+b*u,6));",
 [('example','Worked example',{'v':250,'a1':34,'t1':40,'a2':-20,'t2':60}),('constant','Constant accelerations',{'a1':34,'a2':34})],'Initial position zero; inputs are already clipped segment durations. Known modeled acceleration, not measured realized acceleration.')
calc('residual-calculator','Step-lag and unmodeled pulse residuals',[
 ('a','Acceleration step magnitude (m/s²)',.034,0,10),('tau','Fan time constant (ms)',10,.001,10000),('h','Window (ms)',100,0,10000),('force','Constant pulse force (N)',.14,0,100),('mass','Mass (kg)',3.216,.001,1000)],[
 ('lagApprox','Lag approximate displacement (mm)'),('lagExact','Lag exact step displacement (mm)'),('dv','Pulse velocity change (mm/s)'),('dp','Pulse displacement (mm)')],
 "let a=read('a'),t=read('tau')/1000,h=read('h')/1000,f=read('force')/read('mass');put('lagApprox',fmt(1000*a*t*h,6));put('lagExact',fmt(1000*a*t*(h+t*Math.expm1(-h/t)),6));put('dv',fmt(1000*f*h,6));put('dp',fmt(500*f*h*h,6));",
 [('example','Source example',{'a':.034,'tau':10,'h':100,'force':.14,'mass':3.216}),('none','No pulse',{'force':0})],'Step begins at zero acceleration, pulse acts for entire window; separate ideal examples, not an error bound.')
calc('control-price','Velocity bias cost inside an isolated PD hover',[
 ('bias','Bias magnitude (mm/s)',7.0645311239,0,100),('kp','Position gain (s⁻²)',1.44,.0001,100),('kd','Velocity gain (s⁻¹)',2.16,0,100),('mass','Mass (kg)',3.216,.001,1000),('ki','Integral gain (s⁻³)',.4,0,100),('cap','Integral accel cap (m/s²)',.02,0,1)],[
 ('a','Phantom acceleration magnitude (m/s²)'),('f','Phantom force (mN)'),('e','PD equilibrium offset (mm)'),('share','Share of 50 mm (%)'),('time','Fixed-error integral ramp (s)'),('capok','Cap compared with required correction')],
 "let a=read('bias')/1000*read('kd'),e=a/read('kp'),ki=read('ki');put('a',fmt(a,7));put('f',fmt(1000*a*read('mass'),4));put('e',fmt(1000*e,5));put('share',fmt(2000*e,4));put('time',a===0?'0':ki===0?'No integral':fmt(a/(ki*e),5));put('capok',read('cap')>=a?'Sufficient magnitude':'Insufficient cap');",
 [('example','Source bias',{'bias':7.0645311239,'kp':1.44,'kd':2.16,'mass':3.216,'ki':.4,'cap':.02}),('corrected','Exact subtraction',{'bias':0})],'Force direction opposite bias. No integral in PD equilibrium; ramp assumes frozen error and is not true settling time.')
calc('judge-calculator','Reported vs true pose at a threshold',[
 ('truth','Signed true error (mm)',49,-500,500),('bias','Signed position bias (mm)',2.7667,-100,100),('noise','Signed sample noise (mm)',0,-100,100),('limit','Illustrative internal tolerance (mm)',50,.01,500)],[
 ('reported','Signed reported error (mm)'),('truecheck','True-position comparison'),('judge','Reported-position comparison')],
 "let p=read('truth'),r=p+read('bias')+read('noise'),lim=read('limit');put('reported',fmt(r,5));put('truecheck',Math.abs(p)<=lim?'Inside / at limit':'Outside');put('judge',Math.abs(r)<=lim?'Inside / at limit':'Outside');",
 [('boundary','Boundary example',{'truth':49,'bias':2.7667,'noise':0,'limit':50}),('centre','At centre',{'truth':0})],'One dimension, ignoring delay and angle. Internal tolerance comparison only, not actual judge grade.')
calc('stale-calculator','Unobserved travel after last receipt',[
 ('v','Constant speed (m/s)',.25,0,5),('stale','Time since last receipt (s)',.5,0,30),('base','Age at receipt (s)',.1,0,30)],[
 ('travel','Travel since receipt (mm)'),('total','Total effective age (s)'),('margin','Times 50 mm margin'),('fan','Fan age gate'),('user','User pose age gate'),('stock','Stock age comparison')],
 "let s=read('stale'),d=read('v')*s*1000;put('travel',fmt(d,4));put('total',fmt(s+read('base'),4));put('margin',fmt(d/50,4));put('fan',s>.5?'Over 0.5 s':'At / below 0.5 s');put('user',s>1?'Over 1 s':'At / below 1 s');put('stock',s>10?'Over 10 s':'At / below 10 s');",
 [('fanlimit','0.5 s',{'stale':.5}),('usrlimit','1 s',{'stale':1}),('stocklimit','10 s',{'stale':10})],'Illustrative comparisons only. Fan code uses strict >. Missing data can trigger immediately. Check stock clock and exact comparison.')
calc('clock-calculator','Hold sampling with separate clock bases',[
 ('rtf','Sim time / wall time (RTF)',.36,.001,10),('hold','Hold length (seconds)',1,0,60),('rate','Nominal sampling rate (Hz)',30,0,1000)],[
 ('a','Wall hold, sim-rate intervals'),('b','Sim hold, sim-rate intervals'),('c','Sim hold, wall-rate intervals'),('d','Wall hold, wall-rate intervals')],
 "let r=read('rtf'),n=read('hold')*read('rate');put('a',fmt(r*n,4));put('b',fmt(n,4));put('c',fmt(n/r,4));put('d',fmt(n,4));",
 [('web','RTF 0.36',{'rtf':.36,'hold':1,'rate':30}),('real','RTF 1',{'rtf':1})],'Nominal interval counts, not integer sample counts; endpoints, actual rates, missed observations, and clock choices matter.')
lab('lab-a','Lab A — Phantom speed','Find both lengths and margin fractions. Explain whether the raw speed guarantees stillness.','Vector velocity length = sqrt(49.9076) = 7.0645 mm/s, 70.65% of 10 mm/s. Position = sqrt(7.6549) = 2.7667 mm, 5.53% of 50 mm. Ideal noiseless linear reading passes strict <10; random noise and angular motion can change the outcome.')
lab('lab-b','Lab B — Control price','Compute acceleration, force, offset, integral ramp and direction.','2.16 × 0.0070645 = 0.0152593 m/s²; ×3.216 = 49.07 mN. PD offset 2.16/1.44 × 7.0645 = 10.5968 mm (21.19%). Force and offset opposite bv. Fixed-error integral slope 0.4 × 0.0105968 = 0.0042387 m/s²/s; 3.6 s ramp. Cap 0.02 > needed 0.01526. Not exact settling.')
lab('lab-c','Lab C — Noise','Compute window and calibration accuracies, including norm interpretation.','SD for 0.5, 0.1, 0.05 s = 2.404, 12.021, 24.042 mm/s; ratios to threshold 12.48, 2.50, 1.25. Shortest window has high noise relative to limit. SE for 10,100,200 = 0.4743,0.1500,0.1061 mm/s per axis. Stationary norm expected 3.84 mm/s at 0.5 s; signed components mean zero.')
lab('lab-d','Lab D — Prediction','Calculate motion in a 100 ms window, and lag/pulse residual examples.','25.17 mm and 2.8648° = 50.34% and 47.75% of internal margins. Lag approximation 0.034 mm, exact modeled step 0.03060 mm. Pulse dv=4.353 mm/s, dp=0.21766 mm. 25.17/0.21766 ≈115.6; neither residual is a universal bound.')
lab('lab-e','Lab E — Python verification','Run tools/navigation_labs.py. Compare signed difference and speed, Monte Carlo SE, and PD hover.','Seed 133: raw mean speed ≈7.456 mm/s, signed 0.5 s difference means (0.072,0.019,−0.034) mm/s, mean difference norm 3.599 mm/s. Monte Carlo SE ≈0.4694,0.1519,0.1058. Uncalibrated hover final −10.597 mm; exact calibration 0; finite estimate projected onto the bias axis +0.471 mm. Sample outcomes vary; scalar PD is an isolated teaching model.')
lab('lab-f','Lab F — Staleness, frames and scorer','Compare 0.5 s travel, rotate the bias at +90° yaw, and explain use of reported pose.','125 mm, 2.5× internal 50 mm margin and 1.25× 100 mm radius; prior modeled age adds to it. World (−5.6,−4.3,+0.24) → body (−4.3,+5.6,+0.24) at yaw +90°. Controller corrects/propagates; scorer mirrors reported pose. Verify actual judge timing.')
questions=[
 ('1. Name the three errors and the appropriate response.','Delay → predict forward; bias → calibrate; noise → average/filter or choose a noise-appropriate observation window.'),
 ('2. Why does calibration at the dock work?','Known stationary true velocity zero isolates bias plus noise. In-flight unknown true velocity and unknown bias are confounded without additional references or assumptions.'),
 ('3. Why does pose differencing cancel bias? What does it cost?','A constant position offset subtracts out; independent sample noise propagates as √2 σp / Δ per axis.'),
 ('4. What does command history store? Why post-limit?','Time, modeled world acceleration, modeled body angular acceleration. Post-limit commands represent feasible requested action better than unconstrained desired commands.'),
 ('5. Why subtract gyroscopic coupling?','Body Euler dynamics under principal inertia: α = I⁻¹(T − ω × Iω), not simply I⁻¹T.'),
 ('6. What motion does 100 ms of delay hide at source cruise?','25.17 mm with 0.034 m/s² collinear acceleration, about 50.34% of 50 mm. At 0.5 rad/s, 2.8648° (~47.75% of 6°).'),
 ('7. Why is using the judge topic useful?','It aligns the type of pose used in a mirror scorer, but subscriber timing, algorithm, hold windows and other conditions must still agree.'),
 ('8. Which fan failure is treated as non-recoverable?','Missing/stale navigation raises FanAbort with default non-recoverable behavior. A safe response needs an approved abort/handoff contract.'),
 ('9. Does a zero mean component imply zero mean speed?','No. Speed is a nonnegative norm; for three IID Gaussian axes it has mean σ√(8/π).'),
 ('10. Does the 22–27 sample sighting prove wall-clock hold?','No. At 30 sim-Hz, one wall-second at RTF .36 yields ~10.8 intervals. Need clock basis and actual delivery/timing evidence.')]
write('checkpoint-quiz','Checkpoint quiz — reveal after answering',''.join(reveal(q,a) for q,a in questions))
print('Generated',len(list(D.glob('*.html'))),'offline widgets')
