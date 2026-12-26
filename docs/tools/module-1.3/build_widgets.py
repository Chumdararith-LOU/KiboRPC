from pathlib import Path
import html,json
R=Path(__file__).resolve().parents[1];S=R/'docs/source/_static';W=S/'interactive/module-1.3';W.mkdir(parents=True,exist_ok=True)
E=html.escape
STYLE="""html{color-scheme:light dark}body{margin:0;background:transparent;color:#192636;font:16px/1.5 system-ui,sans-serif}*{box-sizing:border-box}main{--panel:#f4f6f8;--border:#cbd5e1;--muted:#566373;--track:#e0e6ee;--blue:#3569d4;--green:#218b4c;--red:#c7323b;--orange:#b76b11;background:#fff;border:1px solid var(--border);border-radius:12px;padding:15px}button,input{font:inherit}button{border:1px solid var(--border);border-radius:7px;background:var(--panel);color:inherit;padding:8px 12px;cursor:pointer}button:hover{border-color:var(--blue)}button:focus-visible,input:focus-visible{outline:2px solid #3569d4}button.block{display:block;width:100%;margin-top:10px}.m13-w-row{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:11px}input[type=range]{width:100%;accent-color:#3569d4;margin:8px 0 3px}input[type=checkbox],input[type=radio]{accent-color:#3569d4}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.metric,.panel{background:var(--panel);border-radius:9px;border:1px solid var(--border);padding:12px;min-width:0}.metric b,.kpi{display:block;font-size:1.55rem;font-weight:700;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.caption{color:var(--muted);font-size:.88rem}.green{color:var(--green)}.red{color:var(--red)}.orange{color:var(--orange)}.good{background:#16a34a13;border:1px solid #16a34a40}.bad{background:#dc262613;border:1px solid #dc262640}.warning{background:#d9770615;border:1px solid #d9770640}.center{text-align:center}h2{font-size:1.13rem;margin:0 0 10px}hr{border:0;border-top:1px solid var(--border);margin:14px 0}p{margin:9px 0}.buttons{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}fieldset{border:0;margin:12px 0;padding:0;min-width:0}legend{font-weight:650;margin-bottom:7px}.option{display:flex;align-items:flex-start;gap:7px;margin:5px 0}.option input{margin-top:5px}.feedback{padding:10px;border-radius:8px;margin-top:10px}.progress{height:8px;background:var(--track);border-radius:5px;overflow:hidden;margin-top:10px}.progress>div{height:100%;background:#16a34a}pre{border:1px solid var(--border);background:var(--panel);border-radius:7px;padding:10px;overflow:auto;font:13px/1.5 ui-monospace,SFMono-Regular,Consolas,monospace}table{width:100%;border-collapse:collapse}td,th{border-bottom:1px solid var(--border);padding:7px;text-align:left}ul{padding-left:22px}li{margin:4px 0}[hidden]{display:none!important}math[display=block]{margin:12px 0} @media(prefers-color-scheme:dark){body{color:#eee}main{--panel:#272c32;--border:#434b55;--muted:#b7bfca;--track:#3d4550;--green:#73d69b;--red:#fc8b92;--orange:#f4b665;background:#1e2025}} @media(max-width:500px){main{padding:10px}.metric b,.kpi{font-size:1.25rem}.grid{gap:8px}.m13-w-row{gap:6px}}
"""
HELPER="""const $=id=>document.getElementById(id);const n=id=>Number($(id).value);const put=(id,t)=>{$(id).textContent=t;};function bind(ids,fn){ids.forEach(id=>$(id).addEventListener('input',fn));fn()}function fit(){try{if(window.frameElement)window.frameElement.style.height=Math.ceil(document.body.getBoundingClientRect().height+8)+'px'}catch(_){}}if(typeof ResizeObserver!=='undefined')new ResizeObserver(fit).observe(document.body);window.addEventListener('load',fit);"""
widgets={}
def doc(name,title,body,js,ref):
    widgets[name]=ref
    (W/(name+'.html')).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><style>{STYLE}</style></head><body><main>{body}</main><script>"use strict";{HELPER}{js}</script></body></html>',encoding='utf-8')
def slider(id,label,lo,hi,step,val):return f'<div class="m13-w-row"><label for="{id}">{E(label)}</label><b id="{id}-label"></b></div><input id="{id}" type="range" min="{lo}" max="{hi}" step="{step}" value="{val}">'
def metric(id,label):return f'<div class="metric"><div class="caption">{E(label)}</div><b id="{id}"></b></div>'
body='<h2>Unpaired experiment cost calculator</h2>'+slider('sigma','Assumed single-run standard deviation',1,30,1,15)+slider('se','Target standard error',.5,5,.5,1)+slider('tickets','Monthly web ticket budget',30,300,10,120)+'<hr><div class="grid">'+metric('runs','Runs per version')+metric('total','Total tickets')+'</div><div class="panel warning" style="margin:10px 0"><div class="caption">Estimated months required</div><div class="kpi orange" id="months"></div></div><p class="caption" id="three"></p><button id="reset" class="block">Restore lesson values</button>'
js="""function update(){let s=n('sigma'),se=n('se'),t=n('tickets'),r=Math.ceil(2*s*s/(se*se));put('sigma-label',s+' points');put('se-label',se.toFixed(1)+' points');put('tickets-label',t);put('runs',r.toLocaleString('en-US'));put('total',(r*2).toLocaleString('en-US'));put('months',(2*r/t).toFixed(2));put('three','SE with only three runs per version: '+(s*Math.sqrt(2/3)).toFixed(2)+' points.')}bind(['sigma','se','tickets'],update);$('reset').onclick=()=>{$('sigma').value=15;$('se').value=1;$('tickets').value=120;update();};"""
doc('ticket-budget','Unpaired experiment cost calculator',body,js,{'title':'Unpaired experiment cost calculator','controls':[{'label':'Assumed single-run standard deviation','min':1,'max':30,'step':1,'default':15},{'label':'Target standard error','min':.5,'max':5,'step':.5,'default':1},{'label':'Monthly web ticket budget','min':30,'max':300,'step':10,'default':120}],'labels':['Runs per version','Total tickets','Estimated months required','SE with only three runs per version: {value} points.','Restore lesson values']})
body='<h2>Reconstruct a mission score</h2>'+slider('lv3','Counted Lv3 checkpoints',0,12,1,8)+slider('duration','Mission duration',0,300,.01,158.16)+'<label class="option"><input type="checkbox" id="bonus" checked>30-point completion bonus awarded</label><hr><div class="grid">'+metric('base','Base points')+metric('mult','Time multiplier')+'</div><div class="panel good center" style="margin-top:10px"><div class="caption">Recomputed mission score</div><div class="kpi green" id="score"></div></div><div class="buttons"><button id="normal">W12 Normal</button><button id="hard">W12 Hard</button><button id="veryhard">W12 Very Hard</button></div><p class="caption">This calculator demonstrates the team’s decoded model. It does not independently simulate the official judge’s acceptance requirements.</p>'
# Keep ASCII apostrophes from approved message.
body=body.replace('team’s',"team's").replace('judge’s',"judge's")
js="""function update(){let l=n('lv3'),d=n('duration'),b=10*l+($('bonus').checked?30:0),m=2-d/300;put('lv3-label',l);put('duration-label',d.toFixed(2)+' s');put('base',b);put('mult',m.toFixed(4)+'×');put('score',(b*m).toFixed(2)+' pt')}bind(['lv3','duration'],update);$('bonus').addEventListener('change',update);function preset(l,d){$('lv3').value=l;$('duration').value=d;$('bonus').checked=true;update()}$('normal').onclick=()=>preset(8,158.16);$('hard').onclick=()=>preset(10,200.81);$('veryhard').onclick=()=>preset(12,223.72);"""
doc('score-audit','Reconstruct a mission score',body,js,{'title':'Reconstruct a mission score','controls':[{'label':'Counted Lv3 checkpoints','min':0,'max':12,'step':1,'default':8},{'label':'Mission duration','min':0,'max':300,'step':.01,'default':158.16},{'label':'30-point completion bonus awarded','default':True}], 'presets':[['W12 Normal',8,158.16],['W12 Hard',10,200.81],['W12 Very Hard',12,223.72]],'labels':['Base points','Time multiplier','Recomputed mission score',"This calculator demonstrates the team's decoded model. It does not independently simulate the official judge's acceptance requirements."]})
# Native MathML with tex annotation keeps the equations readable without web dependencies.
def math(inner,tex,block=False):return f'<math xmlns="http://www.w3.org/1998/Math/MathML" display="{"block" if block else "inline"}"><semantics><mrow>{inner}</mrow><annotation encoding="application/x-tex">{E(tex)}</annotation></semantics></math>'
a_lines=['`PLAN_LOAD = 0.8` limits planned fan utilization, reserving nominal capacity for corrections.','W6 revealed recurring controller hand-backs.','P1 measured gravity-related disturbances.',r'The estimated force was \(3.216\times0.0441\approx0.14\text{ N}\).','v2.1 introduced 80% planning load alongside validated path-following and recovery improvements.','The offline Very Hard comparison improved from 3/10 perfect runs to 10/10, and W7 confirmed the bundle with 30/30 Lv3 and zero hand-backs.','Later studies retained 0.8 rather than the tested 0.75 and 0.85 alternatives.']
a_html='<strong>Solution</strong><ul>'+''.join('<li>'+E(t).replace('`PLAN_LOAD = 0.8`','<code>PLAN_LOAD = 0.8</code>').replace(E(r'\(3.216\times0.0441\approx0.14\text{ N}\)'),math('<mn>3.216</mn><mo>×</mo><mn>0.0441</mn><mo>≈</mo><mn>0.14</mn><mtext> N</mtext>',r'3.216\times0.0441\approx0.14\text{ N}'))+'</li>' for t in a_lines)+'</ul>'
b_html='<table><thead><tr><th>Course</th><th>Recomputed score</th></tr></thead><tbody><tr><td>Normal</td><td>162.01</td></tr><tr><td>Hard</td><td>172.98</td></tr><tr><td>Very Hard</td><td>188.14</td></tr><tr><td>Average</td><td><strong>174.38</strong></td></tr></tbody></table><p><strong>W12 Hard recovery evidence:</strong></p><ul><li>Recovery trigger: 88.4 s</li><li>Error: 0.44 m / 60°</li><li>Braking occurred in fan mode.</li><li>Final CP4 distance: 0.012 m</li><li>Final outcome: 10/10 Lv3 and no hand-backs.</li></ul>'
code='''rows = [
    ("normal", 8, True, 158.16),
    ("hard", 10, True, 200.81),
    ("veryhard", 12, True, 223.72)
]

def calculate_score(lv3, bonus, time):
    base = 10 * lv3 + 30 * int(bonus)
    multiplier = 1 + (300 - time) / 300
    return base * multiplier

scores = []

for course, lv3, bonus, time in rows:
    score = calculate_score(lv3, bonus, time)
    scores.append(score)

    print(
        f"{course}: "
        f"Lv3={lv3}, "
        f"Time={time:.2f}s, "
        f"Score={score:.2f}, "
        f"Hand-back=False"
    )

average = sum(scores) / len(scores)

print(f"Average score: {average:.2f}")'''
out='''normal: Lv3=8, Time=158.16s, Score=162.01, Hand-back=False
hard: Lv3=10, Time=200.81s, Score=172.98, Hand-back=False
veryhard: Lv3=12, Time=223.72s, Score=188.14, Hand-back=False

Average score: 174.38'''
c_html=f'<pre><code>{E(code)}</code></pre><p>Expected output:</p><pre><code>{E(out)}</code></pre><p>This is a simplified educational version of the project\'s result summarizer.</p>'
d_html=math('<mi>n</mi><mo>=</mo><mfrac><mrow><mn>2</mn><msup><mrow><mo>(</mo><mn>15</mn><mo>)</mo></mrow><mn>2</mn></msup></mrow><msup><mn>1</mn><mn>2</mn></msup></mfrac><mo>=</mo><mn>450</mn>',r'n=\frac{2(15)^2}{1^2}=450',True)+'<p>Total tickets:</p>'+math('<mn>450</mn><mo>×</mo><mn>2</mn><mo>=</mo><mn>900</mn>',r'450\times2=900',True)+'<p>Required months:</p>'+math('<mfrac><mn>900</mn><mn>120</mn></mfrac><mo>=</mo><mn>7.5</mn>',r'\frac{900}{120}=7.5',True)+'<p>Pairing matches the course and gravity phase between versions, reducing environmental variation in the measured difference.</p>'
for name,show,hide,content,reference in [
('lab-a','Reveal Lab A solution','Hide solution',a_html,{'solution':a_lines}),
('lab-b','Reveal Lab B solution','Hide solution',b_html,{'solution_html':b_html}),
('lab-c','Reveal Python solution','Hide solution',c_html,{'code':code,'expected_output':out,'final_sentence':"This is a simplified educational version of the project's result summarizer."}),
('lab-d','Reveal Lab D solution','Hide solution',d_html,{'solution_html':d_html})]:
    body=f'<button id="show" class="block" aria-expanded="false" aria-controls="solution">{E(show)}</button><div id="solution" class="panel" hidden style="margin-top:10px">{content}</div>'
    js=f'$("show").onclick=()=>{{const s=$("solution");s.hidden=!s.hidden;put("show",s.hidden?{json.dumps(show)}:{json.dumps(hide)});$("show").setAttribute("aria-expanded",String(!s.hidden));fit()}};'
    doc(name,show,body,js,{'show':show,'hide':hide,**reference})
questions=[
("What are the repository's three territories?",["Frontend, backend, database","Our software, JAXA's reference, evidence","Planning, testing, deployment","Python, ROS, Gazebo"],1,"The territories distinguish what we submit, what defines the official environment, and what supports our engineering conclusions."),
("Why does the one-change rule exist?",["To reduce the number of Python files","To prevent developers from working together","To attribute measured effects to specific changes","To guarantee that every version improves"],2,"Controlled changes help identify which modification caused an improvement or regression."),
("A new version is genuinely 2 points better but receives 5 points of unfavorable environmental variation. Can its observed score be lower?",["Yes","No","Only if the judge crashes","Only on Hard courses"],0,"Observed scores include both software effects and environmental variability."),
("What primarily cancels in a paired comparison under the additive model?",["The software-version effect","The checkpoint score","The robot's mass","The common course and gravity-phase offsets"],3,"Both versions experience matched conditions, allowing those common effects to cancel when the scores are subtracted."),
("How much nominal fan headroom remains when PLAN_LOAD = 0.8?",["8%","20%","80%","100%"],1,"The remaining nominal capacity is 1 − 0.8 = 0.2, or 20%."),
("What caused the E6 judge-readiness problem?",["The robot failed every checkpoint","The camera was misaligned","The judge connected after Mission Start had already been published","The robot ran out of fan power"],2,"The communication channel did not preserve the earlier Mission Start message for the late-connecting judge."),
("What does SHA256 primarily help verify in our submission process?",["File integrity against the expected hash","The confidentiality of the file","Python syntax compatibility","Robot movement accuracy"],0,"Comparing full cryptographic hashes helps establish that the tested and received artifact contents match."),
("Why select v2.6 despite v2.5's impressive individual score?",["Because larger version numbers are always better","Because v2.6 contains fewer lines","Because v2.5 was never tested","Because v2.6 demonstrated stronger robustness under problematic conditions"],3,"The project prioritizes reliable performance and survival of adverse conditions rather than relying on a favorable individual result.")]
body='<div class="m13-w-row"><div><h2 style="margin-bottom:3px">Module 1.3 assessment</h2><div class="caption" id="progress">0 of 8 answered</div></div><div class="kpi green" id="score">0/8</div></div><div class="progress"><div id="progressbar" style="width:0%"></div></div>'
for i,(q,opts,a,why) in enumerate(questions):
    body+=f'<hr><fieldset><legend>{i+1}. {E(q)}</legend>'+''.join(f'<label class="option"><input type="radio" name="q{i}" value="{j}">{E(o)}</label>' for j,o in enumerate(opts))+f'<div class="feedback" id="feedback{i}" hidden><strong id="feedbacktitle{i}"></strong><div id="feedbackwhy{i}"></div></div></fieldset>'
body+='<button id="reset" class="block">Restart quiz</button>'
js='const questions='+json.dumps(questions,ensure_ascii=False)+""";let answers={};function update(){const count=Object.keys(answers).length;put('progress',count+' of 8 answered');put('score',questions.filter((q,i)=>answers[i]===q[2]).length+'/8');$('progressbar').style.width=count/8*100+'%';questions.forEach((q,i)=>{const f=$('feedback'+i);f.hidden=answers[i]===undefined;if(!f.hidden){const ok=answers[i]===q[2];f.className='feedback '+(ok?'good':'bad');put('feedbacktitle'+i,ok?'Correct!':'Incorrect. Correct answer: '+q[1][q[2]]);$('feedbacktitle'+i).className=ok?'green':'red';put('feedbackwhy'+i,q[3])}});fit()}document.querySelectorAll('input[type=radio]').forEach(el=>el.onchange=()=>{answers[Number(el.name.slice(1))]=Number(el.value);update()});$('reset').onclick=()=>{answers={};document.querySelectorAll('input[type=radio]').forEach(el=>el.checked=false);update()};update();"""
doc('quiz','Module 1.3 assessment',body,js,{'title':'Module 1.3 assessment','questions':questions,'controls':['Restart quiz']})
(R/'reference/widget-contents.json').write_text(json.dumps(widgets,ensure_ascii=False,indent=2))
print('Created',len(widgets),'inline interactive activities (2 calculators, 4 lab reveals, 1 quiz).')
