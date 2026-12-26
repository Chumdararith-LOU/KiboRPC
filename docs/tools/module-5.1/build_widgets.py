import math
from pathlib import Path
from html import escape
D=Path(__file__).resolve().parents[1]/'docs/source/_static/interactive/module-5.1'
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
def calc(name,title,inputs,outs,code,presets=(),caption='',graph=False):
 ids=[x[0] for x in inputs];out=[x[0] for x in outs]
 import json
 js='const ids='+json.dumps(ids)+',out='+json.dumps(out)+';function update(){if(!safe(ids,out)){if($("chart"))$("chart").innerHTML="";return;}'+code+'}bind(ids,update);'
 for key,label,values in presets:js+="btn("+json.dumps(key)+",()=>preset("+json.dumps(values)+",update));"
 write(name,title,fields(*(num(*x) for x in inputs))+buttons(*[(p[0],p[1]) for p in presets])+metrics(*outs)+('<div id="chart"></div>' if graph else "")+note(caption),js)
COMMON += """
const P=(d,v,a)=>{if(d===0)return {d,v,a,sw:v*v/a,ta:0,tc:0,vp:0,T:0,shape:'Zero distance'};let sw=v*v/a,tri=d<=sw,ta=tri?Math.sqrt(d/a):v/a,tc=tri?0:(d-sw)/v,vp=tri?a*ta:v;return {d,v,a,sw,ta,tc,vp,T:2*ta+tc,shape:tri?'Triangle':'Trapezoid'}};
const S=(p,t)=>{let z=Math.max(0,Math.min(p.T,t));if(z>=p.T)return [p.d,0,0,'Endpoint'];let {ta,tc,vp,a,T,d}=p,s1=.5*a*ta*ta;if(z<ta)return [.5*a*z*z,a*z,a,'Accelerate'];if(z<ta+tc)return [s1+vp*(z-ta),vp,0,'Cruise'];let tr=T-z;return [d-.5*a*tr*tr,a*tr,-a,'Brake']};
const need=(d,v,t)=>d===0?0:t<=d/v?Infinity:2*d/t<=v?4*d/(t*t):v/(t-d/v);
const yes=b=>b?'Yes':'No';const clamp=(x,lo,hi)=>Math.max(lo,Math.min(hi,x));
function draw(p,t=null){
 const xmax=Math.max(p.T,1e-9),ymax=Math.max(p.v,p.vp,1e-9)*1.12,X=x=>52+390*x/xmax,Y=y=>172-135*y/ymax;
 let pts=[[0,0],[p.ta,p.vp],[p.ta+p.tc,p.vp],[p.T,0]].map(([x,y])=>X(x)+','+Y(y)).join(' ');
 let dot=t===null?'':'<circle cx="'+X(clamp(t,0,p.T))+'" cy="'+Y(S(p,t)[1])+'" r="6" fill="#e1a349" stroke="#72511b" stroke-width="1"/>';
 $('chart').innerHTML='<svg role="img" aria-label="Velocity profile and speed cap" viewBox="0 0 480 231" xmlns="http://www.w3.org/2000/svg"><rect x="1" y="1" width="478" height="229" rx="12" fill="#f8fafc" stroke="#cbd5e1"/><path d="M52 25V172H442" stroke="#63798e" fill="none"/><polyline points="'+pts+'" fill="none" stroke="#3569d4" stroke-width="3"/><path d="M52 '+Y(p.v)+'H442" stroke="#bd761d" stroke-dasharray="6 5" fill="none"/>'+dot+'<g font-size="12" fill="#192636"><text x="52" y="20">Speed (units/s)</text><text x="52" y="192">0</text><text x="442" y="192" text-anchor="end">'+fmt(p.T,3)+' s</text><text x="440" y="'+(Y(p.v)-7)+'" text-anchor="end">Cap '+fmt(p.v,3)+'</text><text x="52" y="215">Blue: planned speed • dashed orange: cap</text></g></svg>';
}
"""
common_inputs=[('d','Distance (m)',3,0,1000),('a','Acceleration (m/s²)',.034,.00001,100),('v','Speed cap (m/s)',.25,.00001,100)]
pres=[('short','1 m triangle',{'d':1,'a':.034,'v':.25}),('switch','Exact switch',{'d':.25**2/.034,'a':.034,'v':.25}),('long','3 m trapezoid',{'d':3,'a':.034,'v':.25}),('goal','6.39 m',{'d':6.39,'a':.034,'v':.25}),('zero','Zero distance',{'d':0})]
calc('profile-calculator','Choose the fastest feasible profile',common_inputs,
 [('regime','Selected regime'),('sw','Switch distance (m)'),('T','Feasible time (s)'),('peak','Feasible peak (m/s)'),('unc','Uncapped triangle time (s)'),('uncpeak','Uncapped peak (m/s)'),('ok','Uncapped triangle respects cap?'),('gain','Uncapped time advantage (s)')],
 "let d=read('d'),a=read('a'),v=read('v'),p=P(d,v,a),u=2*Math.sqrt(d/a),up=Math.sqrt(a*d);put('regime',p.shape);put('sw',fmt(p.sw,6));put('T',fmt(p.T,6));put('peak',fmt(p.vp,6));put('unc',fmt(u,6));put('uncpeak',fmt(up,6));put('ok',yes(d<=p.sw));put('gain',fmt(Math.max(0,p.T-u),6));draw(p);",
 pres,'Ideal rest-to-rest scalar profile, hard symmetric acceleration and speed bounds. A smaller infeasible time is not a valid plan.',True)
calc('turn-calculator','Repair the angular profile calculation',[
 ('theta','Angle (degrees)',90,0,360),('alpha','Angular acceleration (rad/s²)',.6273,.00001,100),('W','Rate cap (rad/s)',.5,.00001,100)],
 [('rad','Angle (rad)'),('switchdeg','Switch angle (degrees)'),('kind','Feasible regime'),('time','Feasible time (s)'),('unctime','Uncapped time (s)'),('uncpeak','Uncapped peak (rad/s)'),('fits','Uncapped respects cap?')],
 "let angle=rad(read('theta')),a=read('alpha'),v=read('W'),p=P(angle,v,a);put('rad',fmt(angle,6));put('switchdeg',fmt(deg(p.sw),6));put('kind',p.shape);put('time',fmt(p.T,6));put('unctime',fmt(2*Math.sqrt(angle/a),6));put('uncpeak',fmt(Math.sqrt(angle*a),6));put('fits',yes(angle<=p.sw));",
 [(k,l,{'theta':90,'alpha':a,'W':.5}) for k,l,a in [('z','z full',.6273),('y','y full',.3251),('x','x full',.2224),('eta','z ETA .35',.2195),('bal','z balanced',.5018)]],
 'Angles are converted to radians before using the same scalar model. Not a shortest-arc quaternion solver or an actual turn measurement.')
calc('phase-calculator','Compute all phase durations and distances',common_inputs,
 [('ta','Acceleration duration (s)'),('tc','Cruise duration (s)'),('tb','Braking duration (s)'),('T','Total time (s)'),('sa','First ramp (m)'),('sc','Cruise (m)'),('sb','Brake (m)'),('brakestart','Brake begins at (s)'),('brakepos','Brake begins at (m)')],
 "let p=P(read('d'),read('v'),read('a')),sa=.5*p.a*p.ta*p.ta;put('ta',fmt(p.ta,6));put('tc',fmt(p.tc,6));put('tb',fmt(p.ta,6));put('T',fmt(p.T,6));put('sa',fmt(sa,6));put('sc',fmt(p.vp*p.tc,6));put('sb',fmt(sa,6));put('brakestart',fmt(p.ta+p.tc,6));put('brakepos',fmt(p.d-sa,6));draw(p);",
 pres,'The first ramp is half the switch distance only when the speed cap is reached.',True)
calc('switch-calculator','Inspect the exact join and finite differences',[
 ('a','Acceleration (m/s²)',.034,.00001,100),('v','Speed cap (m/s)',.25,.00001,100),('eps','Relative distance step',.000001,.00000001,.25)],
 [('dstar','Switch (m)'),('Tstar','Exact join time (s)'),('left','Triangle at join (s)'),('right','Trapezoid at join (s)'),('slope','Exact common slope (s/m)'),('fdl','Left secant slope (s/m)'),('fdr','Right secant slope (s/m)'),('gap','Right minus left sample times (s)')],
 "let a=read('a'),v=read('v'),e=read('eps'),d=v*v/a,h=e*d,tt=2*v/a,l=P(d-h,v,a).T,r=P(d+h,v,a).T;put('dstar',fmt(d,8));put('Tstar',fmt(tt,8));put('left',fmt(2*Math.sqrt(d/a),8));put('right',fmt(d/v+v/a,8));put('slope',fmt(1/v,8));put('fdl',fmt((tt-l)/h,8));put('fdr',fmt((r-tt)/h,8));put('gap',fmt(r-l,8));",
 [('base','Small step',{'a':.034,'v':.25,'eps':.000001}),('wide','Wide step',{'eps':.1})],
 'The sampled times at d*±h are different. Each slope approaches 1/v; use scale-aware comparisons, not a fixed absolute equality between distinct distances.')
calc('sampler-calculator','Sample the reference at any moment',common_inputs+[('t','Requested time (s)',16,-1000,1000000)],
 [('phase','Phase'),('clamped','Clamped time (s)'),('s','Position (m)'),('speed','Speed (m/s)'),('acc','Acceleration (m/s²)'),('remain','Distance remaining (m)'),('total','Profile duration (s)')],
 "let p=P(read('d'),read('v'),read('a')),t=read('t'),z=S(p,t);put('phase',z[3]);put('clamped',fmt(clamp(t,0,p.T),6));put('s',fmt(z[0],6));put('speed',fmt(z[1],6));put('acc',fmt(z[2],6));put('remain',fmt(Math.max(0,p.d-z[0]),6));put('total',fmt(p.T,6));draw(p,t);",
 [('initial','Start',{'d':3,'a':.034,'v':.25,'t':0}),('join1','First join',{'t':.25/.034}),('join2','Brake begins',{'t':12}),('brake','Brake sample t=16',{'t':16}),('after','After endpoint',{'t':100})],
 'At a join the exact branch is selected by < comparisons; acceleration is discontinuous. Reference position is not actual navigation feedback.',True)
calc('overlap-calculator','Compare serial and concurrent leg time',[
 ('p','Translation time (s)',28.1,0,1000),('r','Rotation time (s)',9.1,0,1000),('gap','Serial gap (s)',0,0,100),('ss','Serial settle (s)',3,0,100),('cs','Concurrent settle (s)',1.6,0,100)],
 [('serial','Serial total (s)'),('con','Concurrent total (s)'),('save','Difference (s)'),('dom','Concurrent bottleneck'),('overlap','Flight overlap saving (s)')],
 "let p=read('p'),r=read('r'),g=read('gap'),s=read('ss'),c=read('cs');let A=p+r+g+s,B=Math.max(p,r)+c;put('serial',fmt(A,5));put('con',fmt(B,5));put('save',fmt(A-B,5));put('dom',p>r?'Translation':p<r?'Rotation':'Tie');put('overlap',fmt(Math.min(p,r),5));",
 [('source','28.1 push, 9.1 turn',{'p':28.1,'r':9.1,'gap':0,'ss':3,'cs':1.6}),('turn','Rotation dominates',{'p':5,'r':8,'ss':0,'cs':0,'gap':0}),('gapcase','Serial gap example',{'gap':1.7})],
 'Max is valid only when the independently modeled simultaneous profiles can physically execute safely together.')
calc('inverse-calculator','Required acceleration for a requested time',[
 ('d','Distance (m)',3,0,1000),('v','Speed cap (m/s)',.25,.00001,100),('t','Requested time (s)',3/.25+.25/.034,0,1000000)],
 [('min','Instantaneous-ramp lower bound (s)'),('switch','Time separating inverse branches (s)'),('tri','Triangle candidate peak (m/s)'),('a','Required acceleration (m/s²)'),('branch','Inverse regime'),('roundtrip','Recomputed time (s)')],
 "let d=read('d'),v=read('v'),t=read('t'),a=need(d,v,t);put('min',fmt(d/v,6));put('switch',fmt(2*d/v,6));put('tri',t>0?fmt(2*d/t,6):'Undefined');put('a',Number.isFinite(a)?fmt(a,8):'No finite value');put('branch',d===0?'Zero distance':!Number.isFinite(a)?'Impossible':2*d/t<=v?'Triangle':'Trapezoid');put('roundtrip',d===0?'0.000000':Number.isFinite(a)?fmt(P(d,v,a).T,6):'—');",
 [('source','Recover 0.034',{'d':3,'v':.25,'t':3/.25+.25/.034}),('tri','30 s triangle',{'t':30}),('bound','12 s impossible',{'t':12}),('zero','Zero distance',{'d':0,'t':0})],
 'For zero distance no motion is required; positive distance with time ≤d/v is impossible at finite acceleration. Does not test real force feasibility.')
calc('calibration-calculator','Convert effective force into acceleration',[
 ('eta','Authority fraction',.4,0,1),('mass','Mass (kg)',3.216,.001,1000),('F','Direction force capacity (N)',.082,0,1000),('torque','Torque capacity (N·m)',.0081904,0,1000),('J','Effective inertia (kg·m²)',.0136,.000001,1000)],
 [('a','Linear acceleration (m/s²)'),('alpha','Angular acceleration (rad/s²)'),('F_eff','Effective force (N)'),('ratio','a relative to .010 baseline')],
 "let e=read('eta'),m=read('mass'),F=read('F'),q=read('torque'),J=read('J'),a=e*F/m;put('a',fmt(a,8));put('alpha',fmt(e*q/J,8));put('F_eff',fmt(e*F,8));put('ratio',fmt(a/.01,6));",
 [('nom','Best-axis baseline',{'eta':.4,'mass':3.216,'F':.181,'torque':.0081904,'J':.0136}),('typ','Typical baseline',{'eta':.4,'F':.082}),('fan','Typical fan',{'eta':.6,'F':.082}),('weak','Weak fan',{'eta':.6,'F':.071})],
 'The scalar effective inertia/torque example is not a full three-axis dynamics calculation and does not establish coupled simultaneous authority.')
calc('cap-calculator','Compare two speed caps for the same distance',[
 ('d','Distance (m)',2,0,1000),('a','Acceleration (m/s²)',.0152,.00001,100),('v1','Cap A (m/s)',.25,.00001,100),('v2','Cap B (m/s)',.30,.00001,100)],
 [('s1','Switch A (m)'),('s2','Switch B (m)'),('t1','Time A (s)'),('t2','Time B (s)'),('p1','Peak A (m/s)'),('p2','Peak B (m/s)'),('save','A minus B (s)'),('ratio','Nominal reached-cap stop distance B/A')],
 "let d=read('d'),a=read('a'),v=read('v1'),w=read('v2'),p=P(d,v,a),q=P(d,w,a);put('s1',fmt(p.sw,6));put('s2',fmt(q.sw,6));put('t1',fmt(p.T,6));put('t2',fmt(q.T,6));put('p1',fmt(p.vp,6));put('p2',fmt(q.vp,6));put('save',fmt(p.T-q.T,6));put('ratio',fmt((w/v)**2,6));",
 [('short','2 m short leg',{'d':2,'a':.0152,'v1':.25,'v2':.30}),('long','7 m longer leg',{'d':7})],
 'Stopping-distance ratio compares the reached caps; actual peak may be the same on short legs.')
calc('notebook-calculator','Reconstruct baseline checkpoint estimates',[
 ('d','Distance (m)',6.39,0,1000),('angle','Turn (degrees)',179,0,360),('a','Translation accel (m/s²)',.010,.00001,100),('v','Speed cap (m/s)',.20,.00001,100),('alpha','Angular accel (rad/s²)',.18,.00001,100),('W','Rate cap (rad/s)',.4363,.00001,100),('settle','Settle (s)',3,0,100),('over','Additional overhead (s)',0,0,100),('logged','Reported estimate (s)',64.6,0,10000)],
 [('push','Translation (s)'),('turn','Rotation (s)'),('flight','No-settle estimate (s)'),('full','Full estimate (s)'),('errlog','Computed minus logged (s)'),('timeout','Clamped updated timeout (s)')],
 "let p=P(read('d'),read('v'),read('a')),r=P(rad(read('angle')),read('W'),read('alpha')),f=p.T+r.T+read('over'),z=f+read('settle');put('push',fmt(p.T,6));put('turn',fmt(r.T,6));put('flight',fmt(f,6));put('full',fmt(z,6));put('errlog',fmt(z-read('logged'),6));put('timeout',fmt(clamp(1.5*f+15,25,100),6));",
 [(k,l,{'d':d,'angle':ang,'a':.01,'v':.2,'alpha':.18,'W':.4363,'settle':3,'over':0,'logged':lg}) for k,l,d,ang,lg in [('cp1','CP1',1.67,104,35.4),('cp5','CP5',2.57,75,40.5),('cp12','CP12 goal',6.39,179,64.6)]],
 'Compared with rounded source-reported values, not actual independent flight measurements.')
calc('saving-calculator','Attribute modeled saving under translation-dominant fan hypothesis',[
 ('d','Distance (m)',3,.00001,1000),('angle','Turn (degrees)',167,0,360),('oldA','Baseline translation accel',.01,.00001,100),('oldV','Baseline speed cap',.20,.00001,100),('alpha','Baseline angular accel',.18,.00001,100),('W','Baseline rate cap',.4363,.00001,100),('oldS','Baseline settle (s)',3,0,100),('fanT','Reported fan duration incl. settle (s)',29.7,.00001,10000),('fanS','Fan settle (s)',1.6,0,100),('fanV','Fan speed cap',.25,.00001,100),('mass','Mass (kg)',3.216,.001,1000),('eta','Effective force fraction',.6,.00001,1)],
 [('old','Baseline total (s)'),('new','Fan inferred translation time (s)'),('a','Implied accel (m/s²)'),('F','Implied capacity (N)'),('regime','Inferred translation regime'),('da','Translation saving (s)'),('dt','Overlap term (s)'),('ds','Settle saving (s)'),('total','Total modeled saving (s)')],
 "let d=read('d'),f=read('fanT')-read('fanS'),v=read('fanV'),a=need(d,v,f);if(f<=0||!Number.isFinite(a))return clear(out,'Reported duration minus settle cannot meet this cap.');let p=P(d,read('oldV'),read('oldA')).T,r=P(rad(read('angle')),read('W'),read('alpha')).T,os=read('oldS'),ns=read('fanS');put('old',fmt(p+r+os,6));put('new',fmt(f,6));put('a',fmt(a,8));put('F',fmt(a*read('mass')/read('eta'),8));put('regime',2*d/f<=v?'Triangle':'Trapezoid');put('da',fmt(p-f,6));put('dt',fmt(r,6));put('ds',fmt(os-ns,6));put('total',fmt(p+r+os-read('fanT'),6));",
 [('example','Source example',{'d':3,'angle':167,'oldA':.01,'oldV':.2,'alpha':.18,'W':.4363,'oldS':3,'fanT':29.7,'fanS':1.6,'fanV':.25,'mass':3.216,'eta':.6})],
 'Inference assumes fan push determines total and turn safely fits within it. The inverse handles either branch. Not an experimental causal attribution.')
calc('reserve-calculator','Check modeled time remaining before a candidate leg',[
 ('E','Official elapsed time example (s)',220,0,10000),('C','Candidate cost (s)',28,0,10000),('G','Goal cost (s)',40,0,10000),('p','Padding factor',1.05,1,10),('g','Goal-leg factor',1,1,10),('R','Reserve (s)',6,0,10000),('B','Total budget (s)',300,.001,10000)],
 [('cand','Padded candidate (s)'),('goal','Padded goal (s)'),('total','Projected total (s)'),('margin','Nominal remaining margin (s)'),('result','Model check')],
 "let E=read('E'),C=read('C'),G=read('G'),p=read('p'),g=read('g'),R=read('R'),B=read('B'),z=E+p*(C+g*G)+R;put('cand',fmt(p*C,6));put('goal',fmt(p*g*G,6));put('total',fmt(z,6));put('margin',fmt(B-z,6));put('result',z<=B?'Fits model inequality':'Does not fit');",
 [('fan','Fan example',{'E':220,'C':28,'G':40,'p':1.05,'g':1,'R':6,'B':300}),('baseline','Goal factor 1.15',{'g':1.15})],
 'A model inequality cannot guarantee a valid finish. Use verified official clock, actual state, rules and uncertainty margins.')
calc('timeout-calculator','Estimate-driven local timeout policy',[
 ('est','No-settle estimate (s)',61.5344191686731,0,10000),('factor','Multiplier',1.5,0,10),('offset','Fixed overhead (s)',15,0,1000),('lo','Minimum timeout (s)',25,0,1000),('hi','Maximum timeout (s)',100,0,10000)],
 [('raw','Unclamped (s)'),('timeout','Clamped timeout (s)'),('margin','Timeout minus estimate (s)'),('branch','Selected clamp'),('old','60 s cap minus estimate (s)')],
 "let e=read('est'),f=read('factor'),o=read('offset'),lo=read('lo'),hi=read('hi');if(hi<lo)return clear(out,'Maximum must be ≥ minimum.');let raw=f*e+o,q=clamp(raw,lo,hi);put('raw',fmt(raw,6));put('timeout',fmt(q,6));put('margin',fmt(q-e,6));put('branch',raw<lo?'Floor':raw>hi?'Ceiling':'Unclamped');put('old',fmt(60-e,6));",
 [('goal','CP12 example',{'est':61.5344191686731,'factor':1.5,'offset':15,'lo':25,'hi':100}),('short','Short estimate',{'est':4}),('normal','Ordinary 30 s leg',{'est':30}),('exceeds','Estimate exceeds maximum',{'est':120})],
 'This is a local policy illustration. It must be reconciled with remaining budget, allowed operations, safe cancellation and live state.')
lab('lab-a','Lab A — Both branches','Use a=.034 and v=.25. Find d*, the peak and total for 1 m, exact switch, 3 m and 6.39 m. Compare uncapped triangle at 3 m.',
 'd*=1.838235 m. 1 m: triangle, .184391 m/s, 10.846523 s. Exact switch: cap .25, T=14.705882 s, cruise zero. 3 m: trapezoid, .25, 19.352941 s. 6.39 m: trapezoid, .25, 32.912941 s. Uncapped 3 m triangle: 18.786729 s but .319374 m/s > .25, infeasible.')
lab('lab-b','Lab B — Notebook estimates','Compute CP1, CP5, CP12 and revised timeout for CP12. Use baseline refit and assume extra overhead zero.',
 'CP1: 25.845696 + 6.584197 + 3 = 35.429893 s. CP5: 32.062439 + 5.424111 + 3 = 40.486550 s. CP12: 51.95 + 9.584419 + 3 = 64.534419 s. CP12 no settle 61.534419 s → raw 107.301629 → clamped 100 s. Reported 64.6 differs by .065581 s.')
lab('lab-c','Lab C — Correct sampler joins','Derive both join points and their left/right acceleration values for the 3 m leg.',
 'ta=7.352941, tc=4.647059, brake starts 12 s, T=19.352941. At 0: s=0,v=0,a=+.034. At ta: s=.919118, v=.25, acceleration +.034→0. At 12: s=2.080882, v=.25, 0→−.034. At end: s=3,v=0, −.034→0. Position and speed continuous; acceleration jumps. Original Lab C mistakenly used the combined ramp distance and an incorrect join time.')
lab('lab-d','Lab D — Model saving','Compute baseline total and infer fan acceleration/capacity given 29.7 s inclusive of 1.6 s settle.',
 'Baseline 34.641016 + 9.104384 + 3 = 46.745400 s. If translation dominates, 28.1 s flight; inverse triangle a=12/28.1²=.015197376, peak .213523 <.25. Capacity .015197376×3.216/.6=.081457935 N. Difference 6.541016 + 9.104384 + 1.4 = 17.045400 s. Turn must fit and actual force feasibility remains unverified.')
lab('lab-e','Lab E — Cap sensitivity','Compare caps .25 and .30 at 2 m, a=.0152; explain reached-cap braking distance.',
 'Switches 4.111842 and 5.921053 m; both >2. Time 2√(2/.0152)=22.941573 s for both; peak √(.0304)=.174356 m/s. Reached-cap braking-distance ratio (.30/.25)²=1.44. Not proof the higher cap caused the reported score change.')
lab('lab-f','Lab F — 90° correction','Apply θ*=W²/α and check all five rate-capped cases.',
 'For α=.2224,.3251,.6273,.2195,.5018, switch angles 64.406°,44.060°,22.834°,65.257°,28.545°. Times 5.389794,4.679581,3.938659,5.419497,4.138006 s. Uncapped peaks .591054,.714609,.992653,.587188,.887821 rad/s all exceed .5.')
lab('lab-g','Lab G — Property tests','Implement forward/inverse; test 500 random positive parameter sets; check endpoints, continuity and lower bound. Run tools/motion_labs.py.',
 'Need(d,v,profile_time(d,v,a))≈a with scale-aware tolerance away from ill-conditioned cancellation near d/v. At switch compare both exact formulas and one-sided secants to 1/v. Times on opposite sides are not equal; difference is approximately 2εd*/v. For d>0 and T≤d/v, inverse is infinite. Zero distance is a separate case.')
qs=[
 ('Where does d*=v²/a come from?','Add two ramp distances v²/(2a), one for acceleration and one for braking.'),
 ('Why can the triangle be faster and invalid?','Without checking the peak sqrt(ad), the unconstrained time can require more speed than the cap.'),
 ('Which time formula belongs to which branch?','For d≤d*, T=2√(d/a); for d>d*, T=d/v+v/a. At equality both give 2v/a.'),
 ('Is the cost function smooth?','At positive switch, both values 2v/a and derivatives 1/v match. It is C¹ there, not C²; zero distance has singular derivative.'),
 ('Why count backward in the brake formula?','With tr=T−t, remaining distance is ½a tr². Subtract from S; speed is a tr.'),
 ('What makes max appropriate rather than sum?','Independent simultaneous profiles, each feasible, finish when the slower one finishes. Sequential tasks add.'),
 ('Why sample duration+30?','Clamping each profile returns target reference at zero speed; does not prove real vehicle arrived.'),
 ('How can .0225 and .010 differ?','Best-axis theoretical acceleration differs from typical direction and effective fit; fitted totals absorb other overheads.'),
 ('What should a factor of 1.0 mean?','A policy based on reported fit, not a proven upper bound. L1 actual/plan≈1.00249.'),
 ('Why might a larger V_MAX not help?','On the triangle branch the time and peak are independent of cap while the cap remains inactive.'),
 ('What was wrong with 60 s?','It is less than the later baseline model’s 61.534 s flight estimate; revised clamp gives 100 s but is still a local policy bound.'),
 ('How should inverse acceleration be tested?','Check branch condition 2d/T≤v, impossible T≤d/v for d>0, round trip and scale-sensitive derivative/endpoint checks.')
]
write('checkpoint-quiz','Checkpoint quiz — explain before revealing',''.join(reveal(q,a) for q,a in qs))
print('Generated',len(list(D.glob('*.html'))),'widgets.')
