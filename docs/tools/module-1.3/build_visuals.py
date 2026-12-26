from pathlib import Path
import html, json, re, subprocess
R=Path(__file__).resolve().parents[1]; S=R/'docs/source/_static'; A=S/'images/module-1.3'; V=S/'visuals/module-1.3'
A.mkdir(parents=True,exist_ok=True);V.mkdir(parents=True,exist_ok=True)
E=html.escape
fr={}
def esc(a):return E(str(a))
def div(body,cls='m13-panel'):return f'<div class="{cls}">{body}</div>'
def title(t):return f'<div class="m13-title">{esc(t)}</div>'
def cap(t):return f'<p class="m13-caption">{esc(t)}</p>'
def strong(t):return f'<strong>{esc(t)}</strong>'
def kpi(t,c=''):return f'<div class="m13-kpi {c}">{esc(t)}</div>'
def row(body):return div(body,'m13-row')
def grid(items):return div(''.join(items),'m13-grid')
def panel(t,d='',c='',extra=''):return div(strong(t)+(cap(d) if d else '')+extra,'m13-panel '+c)
def arrow():return '<div class="m13-arrow" aria-hidden="true">↓</div>'
def flow(items):return div(arrow().join(panel(t,d,c) for t,d,c in items),'m13-flow')
def add(n,body):fr[n]=div(body,'m13-card')
def bars(h,items,maxval,caption='',show_unit=''):
    b=title(h)
    for n,v,c,f in items:
        b+=row(strong(n)+f'<span>{esc(f)}</span>')+f'<div class="m13-track"><div style="width:{100*v/maxval:.6f}%;background:{c}"></div></div>'
    if caption:b+=cap(caption)
    return b
def nblocks(n,total=10,yes='#16a34a',no='var(--m13-track)'):
    return div(''.join(f'<span style="background:{yes if i<n else no}"></span>' for i in range(total)),'m13-blocks')
def image(name,alt):
    return f'<img class="m13-diagram" src="../_static/images/module-1.3/{name}.svg" alt="{esc(alt)}">'
def image_replacement(name,alt):
    return div(f'<img class="m13-photo" src="../_static/images/module-1.3/{name}.svg" alt="{esc(alt)}">'+cap('Replacement illustration'),'m13-photo-wrap')
def svg(name,vb,body,t):
    (A/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img"><title>{esc(t)}</title>{body}</svg>',encoding='utf-8')
def svgtext(x,y,t,size=12,color='#e5e7eb',anchor='start',weight=400):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" font-family="DejaVu Sans,Arial,sans-serif" text-anchor="{anchor}">{esc(t)}</text>'
def rect(x,y,w,h,c,rx=0,stroke='none',sw=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'
def line(x1,y1,x2,y2,c='#a3aab5',sw=2,dash=''):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>'
def circle(x,y,r,c,stroke='none',sw=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(d,fill,stroke='none',sw=1):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
# Six approved replacement illustrations; all original vector drawings, not actual photos.
# Shared art direction: technical editorial illustration, 4:3 / 4:5, no extra visible text.
def art(name,body,t,vb='0 0 320 240'):
    svg(name,vb,body,t)
def plane(cx=0,cy=0,scale=1):
    return f'<g transform="translate({cx} {cy}) scale({scale})">'+path('M-101 7 Q-104 0 -91 -7 L52 -12 Q73 -11 101 3 Q107 10 89 14 L-81 19 Q-98 16 -101 7Z','#e7edf2','#526779',2)+path('M-15 0 L-51 58 L-19 63 L67 9Z','#9dafc1','#526779',2)+path('M-12 -7 L-48 -51 L-30 -57 L49 -9Z','#b8c6d3','#526779',2)+path('M-86 -8 L-91 -43 L-70 -35 L-52 -6Z','#aabccc','#526779',2)+path('M56 -10 L75 -6 L84 0 L63 0Z','#35546d')+path('M-17 13 L-6 24 L27 24 L37 13Z','#657d93','#526779',1.5)+'</g>'
# hangar
b=rect(0,0,320,240,'#d5e0e7')+path('M0 77 L160 8 L320 77 L320 213 L0 213Z','#8298ac')+path('M11 81 L160 21 L309 81 L309 187 L11 187Z','#283d4d')+path('M12 175 L309 175 L320 240 L0 240Z','#a8b4bb')+''.join(line(i,81,i,177,'#637e91',4) for i in [31,88,160,230,289])+path('M20 80 L160 21 L300 80','none','#dbe6ed',3)+plane(160,148,1.05)+circle(111,193,8,'#293644')+circle(205,193,8,'#293644')+line(110,161,111,185,'#4e6576',3)+line(210,159,205,185,'#4e6576',3)+line(17,223,303,223,'#e6d79c',3)
art('illustration-aircraft-hangar',b,'Original replacement illustration — experimental aircraft prototype in aerospace hangar')
# maintenance manual and blueprint
b=rect(0,0,320,240,'#9eadae')+path('M15 28 L190 17 L211 217 L34 226Z','#416985','#304e66',2)+path('M28 41 L179 32 L198 203 L48 211Z','#edf3f5')+plane(111,111,.62)+''.join(line(48,160+i*11,170,153+i*11,'#9aafbc',2) for i in range(4))+path('M190 49 L294 69 L283 214 L181 195Z','#fbfbf6','#6d7f87',2)+''.join(line(201,80+i*15,276,95+i*15,'#879ba5',2) for i in range(7))+path('M254 43 L266 46 L224 183 L218 187 L217 177Z','#e6a842','#7c653c',1)
art('illustration-manual',b,'Original replacement illustration — aircraft engineering maintenance manual and blueprint')
# wind tunnel
b=rect(0,0,320,240,'#dce6eb')+path('M0 38 L84 58 L238 58 L320 28 L320 212 L238 182 L84 182 L0 202Z','#b3c9d5','#567d92',2)+rect(84,58,154,124,'#c8e6ef',6,'#577888',3)+line(84,60,84,182,'#7395a6',3)+line(238,60,238,182,'#7395a6',3)+''.join(path(f'M12 {y} C65 {y} 73 {y+12} 118 {y+12} S209 {y+12} 300 {y}','none','#78b5c5',2) for y in [77,98,120,142,163])+plane(161,115,.60)+line(161,136,161,183,'#476678',4)+rect(145,179,32,8,'#526b79',3)
art('illustration-wind-tunnel',b,'Original replacement illustration — model aircraft in aerodynamic wind tunnel')
# test flight
b=rect(0,0,320,240,'#bad9eb')+circle(266,38,24,'#f4dfa0')+path('M0 132 Q52 92 112 136 Q191 98 320 131 L320 240 L0 240Z','#92aa92')+path('M116 160 L161 160 L302 240 L0 240Z','#747c84')+path('M137 166 L147 166 L124 240 L101 240Z','#f7f7f4')+plane(153,104,1.03)+path('M0 151 L114 160 L0 175Z','#6e8e76')
art('illustration-test-flight',b,'Original replacement illustration — experimental airplane taking off')
# logbook
b=rect(0,0,320,240,'#a9b9c3')+path('M21 35 Q88 21 156 47 Q222 21 300 37 L292 207 Q222 191 156 214 Q85 191 28 205Z','#3c5363')+path('M28 32 Q91 18 156 46 L156 207 Q88 183 35 199Z','#faf9f0','#9aa4a6',1.5)+path('M156 46 Q224 19 295 35 L284 199 Q218 181 156 207Z','#fffcf1','#9aa4a6',1.5)+''.join(line(48,y,138,y+12,'#bac4c9',1.5) for y in range(53,183,18))+''.join(line(174,y+8,275,y,'#b4c0c7',1.5) for y in range(55,182,18))+''.join(path(f'M51 {y} l4 4 8 -8','none','#328e65',2) for y in [82,119,156])+path('M246 53 L259 56 L223 188 L216 197 L214 186Z','#425d73','#2b4050',1.5)
art('illustration-maintenance-log',b,'Original replacement illustration — open aircraft maintenance logbook')
# conceptual Int-Ball2 replacement, not actual photo
b=rect(0,0,240,300,'#c3d3de')+path('M0 0 L48 46 L48 254 L0 300Z','#8c9fad')+path('M240 0 L192 44 L192 256 L240 300Z','#7c92a3')+rect(48,43,144,214,'#e5edf2',4,'#7f99ac',2)+''.join(rect(60,y,19,21,'#9eb2c0',2) for y in [63,97,131,165,199])+''.join(rect(160,y,19,21,'#9eb2c0',2) for y in [63,97,131,165,199])+circle(121,153,52,'#f3f5f7','#627b8e',3)+path('M83 125 Q121 96 159 127 L162 153 Q122 181 80 151Z','#8aa5b8','#527689',2)+circle(121,140,18,'#203648','#526e84',3)+circle(122,139,8,'#6bacd9')+circle(119,136,3,'#f1f8fa')+circle(91,170,7,'#3b5569')+circle(153,170,7,'#3b5569')+path('M100 192 Q121 200 143 192','none','#8296a6',2)
art('illustration-int-ball2',b,'Original conceptual replacement illustration — spherical camera robot in Kibo cabin, not an exact photograph','0 0 240 300')

# Rebuilt visual blocks
add('two-approaches',title('Two approaches to software improvement')+grid([
div(strong('Uncontrolled testing')+div('Change 1 + 2 + 3 + 4 + 5','m13-step')+arrow()+div('Run robot','m13-step')+arrow()+kpi('Score improved','m13-green')+'<hr>'+cap('Which change caused the improvement?')+kpi('Unknown','m13-red'),'m13-panel m13-center m13-red-top'),
div(strong('Controlled testing')+div('Change one thing','m13-step')+arrow()+div('Compare with baseline','m13-step')+arrow()+kpi('Measure the effect','m13-green')+'<hr>'+cap('Which change caused the improvement?')+kpi('Traceable','m13-green'),'m13-panel m13-center m13-green-top')]))
def bullet(ls):return '<ul>'+''.join('<li>'+esc(x)+'</li>' for x in ls)+'</ul>'
add('three-territories',''.join(div(strong(t)+cap(d)+bullet(ls),'m13-panel '+c) for t,d,ls,c in [
('Territory 1 — Our software','What we build and submit',['Robot movement and control','Mission planning','Checkpoint reporting','Recovery logic'],'m13-blue'),
("Territory 2 — JAXA's reference",'What defines the environment and rules',['Official simulator','Judge implementation','Robot physical parameters','Course generator'],'m13-orange'),
('Territory 3 — Evidence','What proves that our software works',['Experiment logs','Web competition results','Offline simulation results','Frozen submission packages'],'m13-green-bg')]))
add('submitted-files',grid([div(cap('Submitted Python files')+kpi('9','m13-green')),div(cap('Total lines of code')+kpi('2,168'))]))
analog=[('illustration-aircraft-hangar','The aircraft','Our nine submitted Python files. This is the actual product that operates in the competition.'),('illustration-manual',"The manufacturer's manuals","JAXA's reference code and physical specifications. These describe how the system is supposed to work."),('illustration-wind-tunnel','The wind tunnel','Our offline simulator. Engineers perform controlled experiments before conducting expensive real flights.'),('illustration-test-flight','The test flight','The official web run. It confirms whether the software performs successfully in the official environment.'),('illustration-maintenance-log','The maintenance log','Our experiment log. Every important modification must be connected to a reason, measurement, and test.')]
add('aircraft-analogy','<hr>'.join(div(image_replacement(n,t)+div(strong(t)+f'<p>{esc(d)}</p>','m13-flex'),'m13-photo-row') for n,t,d in analog))
files=[('user_template.py',664),('fanmode.py',444),('fanctl.py',353),('planner.py',225),('geometry.py',178),('startup_probe.py',101),('scorer.py',85),('fans.py',66),('judge_link.py',52)]
add('file-counts',bars('Distribution of the 2,168 submitted lines of Python',[(n,v,'#3569d4',f'{v} lines') for n,v in files],664)+'<hr>'+row(cap('Total')+kpi('2,168 lines')))
add('movement-pipeline',flow([('user_template.py','Manage the mission and decide what happens next','m13-blue'),('planner.py','Choose checkpoint order and estimate travel time',''),('fanmode.py','Execute movement, monitor progress, report and recover',''),('fanctl.py','Compute physically feasible forces, rotations and braking','m13-blue'),('fans.py','Allocate the required force and torque across eight fans',''),('Int-Ball2 / simulator',"Physics updates the robot's actual state",'m13-green-bg')]))
mermaid='''flowchart TD
 U["user_template.py"] --> FM["fanmode.py"]
 U --> P["planner.py"]
 U --> S["scorer.py"]
 U --> J["judge_link.py"]
 U --> G["geometry.py"]
 FM --> FC["fanctl.py"]
 FM --> S
 FM --> G
 FC --> F["fans.py"]
 FC --> G
 S --> G
 P --> G
 SP["startup_probe.py"] --> J
 class U blue
 class FM,FC orange
 class G,F green
'''
(R/'reference/dependency-graph.mmd').write_text(mermaid)
dot='''digraph dependencies {
  graph [rankdir=TB, bgcolor="transparent", pad=".12", nodesep=".22", ranksep=".45", splines=polyline];
  node [shape=box, style="rounded,filled", color="#8494a5", fontname="DejaVu Sans", fontsize=12, fillcolor="#edf1f6", fontcolor="#192636", margin=".12,.10"];
  edge [color="#788596", arrowsize=.65];
  U [label="user_template.py",fillcolor="#dce9ff",color="#3569d4"];
  FM [label="fanmode.py",fillcolor="#ffedda",color="#d97706"];
  FC [label="fanctl.py",fillcolor="#ffedda",color="#d97706"];
  P [label="planner.py"]; S [label="scorer.py"]; J [label="judge_link.py"]; SP [label="startup_probe.py"];
  G [label="geometry.py",fillcolor="#d9f5e4",color="#16a34a"]; F [label="fans.py",fillcolor="#d9f5e4",color="#16a34a"];
  U -> {FM P S J G}; FM -> {FC S G}; FC -> {F G}; S->G; P->G; SP->J;
}'''
(R/'reference/dependency-graph.dot').write_text(dot)
subprocess.run(['dot','-Tsvg','-o',str(A/'dependency-graph.svg')],input=dot,text=True,check=True)
add('dependency-graph',image('dependency-graph','The complete dependency relationship'))
add('evidence-decision',flow([(t,d,'m13-green-bg' if i==5 else '') for i,(t,d) in enumerate([('Observation','The robot unexpectedly hands control back.'),('Hypothesis','Perhaps another controller is interfering.'),('Measurement','Inspect logs, publishers, fan duty and forces.'),('Conclusion','Identify the actual cause supported by evidence.'),('Software change','Implement a modification that addresses that cause.'),('Validation','Repeat the experiment and confirm the improvement.')])]))
add('bundled-changes',bars('Why bundled changes hide useful information',[(n,v,c,f'{v} pt') for n,v,c in [('Baseline',120,'#64748b'),('Change A only',130,'#16a34a'),('Change B only',105,'#dc2626'),('A and B together',115,'#d97706')]],140,'Illustrative values, not recorded Kibo-RPC scores.'))
add('early-versions',title('Checkpoint performance across early versions')+''.join(div(row(strong(n)+f'<span style="color:{c}">{v}/10 checkpoints</span>')+nblocks(v,10,c)+(cap('Finishing time: '+t) if t else ''),'m13-group') for n,v,c,t in [('v1.0 — E3',8,'#64748b','265.3 s'),('v1.1 — E4',7,'#dc2626','244.3 s'),('v1.2 — E5',9,'#16a34a','')]))
# Original SVG coordinates and labels
b=rect(8,8,324,169,'#20252d',12)+svgtext(24,32,'Old version',12,'#e4e7ec')+rect(24,42,240,24,'#64748b',3)+rect(264,42,13,24,'#22c55e',2)+svgtext(316,59,'158',15,'#86efac','end',700)+svgtext(24,82,'150 + favorable conditions (8)',11,'#9ca3af')+svgtext(24,111,'New version',12,'#e4e7ec')+rect(24,121,235,24,'#3569d4',3)+rect(259,121,8,24,'#dc2626')+svgtext(316,138,'147',15,'#fca5a5','end',700)+svgtext(24,162,'152 − unfavorable conditions (5)',11,'#9ca3af')
svg('environmental-variation','0 0 340 185',b,'How environmental variation can hide a real improvement')
add('environmental-variation',title('How environmental variation can hide a real improvement')+image('environmental-variation','Old and new version scores')+cap('Hypothetical example: the better software appears to lose by 11 points because the environmental conditions differ.'))
add('paired-design',title('Paired experimental design')+div(strong('Identical test conditions')+cap('Same course + same gravity starting phase'),'m13-panel m13-center')+grid([div(arrow()+div(strong('Old version')+kpi('145')+cap('150 − 5'),'m13-panel m13-center'),'m13-center'),div(arrow()+div(strong('New version')+kpi('147','m13-green')+cap('152 − 5'),'m13-panel m13-center'),'m13-center')])+div(cap('Measured improvement')+kpi('+2 points','m13-green')+'Same unfavorable condition in both runs','m13-panel m13-green-bg m13-center'))
b=''.join(rect(16+(i%20)*15.5,8+(i//20*5+j)*7.5,12,5.5,['#3569d4','#4d7fdd','#6692e4','#83a7ea','#a2bdf0'][j],1.5) for i in range(40) for j in range(5))
svg('offline-design','0 0 340 92',b,'200 matched course and gravity-start scenarios')
add('offline-design',title('Offline experimental design')+div(div(cap('Different courses')+kpi('40','m13-blue-text'),'m13-flex')+kpi('×')+div(cap('Gravity starting phases')+kpi('5','m13-orange-text'),'m13-flex')+kpi('=')+div(cap('Matched scenarios')+kpi('200','m13-green'),'m13-flex'),'m13-row')+'<hr>'+image('offline-design','200 paired scenarios')+cap('Each small rectangle represents one course and gravity-phase combination. Both software versions are evaluated against the same scenario.'))
add('signal-noise',bars('Signal versus statistical uncertainty',[('Software improvement we want to detect',2,'#16a34a','2 pt'),('Standard error with 3 runs per version',12.25,'#d97706','12.25 pt'),('Assumed single-run spread',15,'#dc2626','15 pt')],15,'The uncertainty is approximately six times larger than the effect we want to measure.'))
add('ticket-comparison',grid([div(cap('Unpaired official web comparison')+kpi('900 tickets','m13-orange-text')+'<hr>'+kpi('7.5 months')+cap('At approximately 120 tickets per month')),div(cap('Paired offline comparison')+kpi('200 pairs','m13-green')+'<hr>'+kpi('~1 hour')+cap('Reported experiment campaign on eight parallel workers'))]))
add('acceleration-estimate',bars('Evolution of the translation acceleration estimate',[(n,v,c,f'{v:.4f} m/s²') for n,v,c in [('Datasheet / initial default',.0225,'#64748b'),('E1 measurement',.014,'#d97706'),('E2 refitted estimate',.010,'#16a34a')]],.0225))
add('acceleration-time',bars('Predicted acceleration time to 0.20 m/s',[('Original default',8.89,'#64748b','8.89 s'),('Refitted estimate',20,'#3569d4','20.00 s')],20,'Illustrative constant-acceleration calculation using the two planning parameters.'))
b=rect(3,3,334,171,'#20252d',9)+line(42,83,310,83)+path('M302 79 L310 83 L302 87','none','#a3aab5',2)+circle(78,83,7,'#ef4444')+circle(255,83,7,'#60a5fa')+svgtext(78,28,'Mission Start',13,'#fca5a5','middle',700)+svgtext(78,47,'16:11:18.996',11,'#e2e8f0','middle')+svgtext(255,28,'Judge connects',13,'#93c5fd','middle',700)+svgtext(255,47,'16:11:22.656',11,'#e2e8f0','middle')+line(78,105,255,105,'#f59e0b')+line(78,99,78,111,'#f59e0b')+line(255,99,255,111,'#f59e0b')+svgtext(166,127,'3.660 seconds',16,'#fbbf24','middle',700)+svgtext(166,151,'The start message was already published.',11,'#d1d5db','middle')
svg('e6-timeline','0 0 340 177',b,'The judge missed the Mission Start event')
add('e6-timeline',title('The judge missed the Mission Start event')+image('e6-timeline','E6 event timeline'))
add('readiness-gate',grid([div(strong('Before')+flow([('Start mission','',''),('Judge connects','','')])+arrow()+div('Start missed','m13-badge m13-red'),'m13-panel m13-center'),div(strong('After')+flow([('Check readiness','',''),('Judge ready','',''),('Start mission','','m13-green-bg')])+div('Start received','m13-badge m13-green'),'m13-panel m13-center')]))
def stacked(planned,c='#3569d4',label='',right=True):
    return f'<div class="m13-stacked"><div style="flex:{planned};background:{c}">{label or str(planned)+"% planned"}</div><div style="flex:{100-planned};background:#16a34a">{str(100-planned)+"%" if right else ""}</div></div>'
add('headroom',title('Available capacity for corrections')+row(strong('Previous planning load')+strong('95%'))+stacked(95,'#dc2626',right=False)+cap('Only 5% nominal fan headroom remains.')+row(strong('v2.1 planning limit')+strong('80%'))+stacked(80)+cap('20% nominal fan headroom remains.')+'<hr>'+row(cap('Nominal reserved capacity')+kpi('4× greater','m13-green')))
add('disturbance-force',bars('Disturbance versus available directional thrust',[(t,v,c,f'{v:.2f} N') for t,v,c in [('Weak directional push (lower end)',.07,'#3569d4'),('Weak directional push (upper end)',.10,'#3569d4'),('Recorded gravity-pulse magnitude',.14,'#dc2626')]],.14,"Magnitudes from the team's probe and hardware-model evidence. The effective opposition depends on direction."))
five=[('20% fan headroom','Leave more capacity available for corrections.'),('Path following with a 10 cm lead limit','Avoid letting the target advance too far ahead of the robot.'),('Correction-speed caps and gated integral','Limit excessive corrections and manage accumulated control error.'),('60-second settling timeout','Allow more time when disturbances prevent normal settling.'),('Brake before handing control back','Reduce residual movement before returning control to the official controller.')]
add('five-changes','<hr>'.join(div(div(str(i+1),'m13-number')+div(strong(t)+cap(d),'m13-flex'),'m13-row') for i,(t,d) in enumerate(five)))
add('offline-validation',grid([div(title('Before — v2.0')+cap('Perfect runs')+kpi('3/10','m13-red')+nblocks(3,10,'#16a34a','#dc2626')+'<hr>'+div('7 hand-backs','m13-red')),div(title('After — v2.1')+cap('Perfect runs')+kpi('10/10','m13-green')+nblocks(10,10,'#16a34a','#dc2626')+'<hr>'+div('0 hand-backs','m13-green'))]))
add('complete-evidence-chain',flow([('W6 — Failure observed','Hand-backs occurred during official web runs.','m13-red-bg'),('P1 — Root cause investigated','Gravity pulses of approximately 0.14 N and insufficient correction headroom.',''),('P1 + S2 — Solutions evaluated offline','Individually investigate and validate the proposed changes.','m13-blue'),('v2.1 — Combine validated changes','10/10 perfect offline tests, zero hand-backs.',''),('W7 — Official confirmation','30/30 Lv3 checkpoints, zero hand-backs.','m13-green-bg'),('S4 / S5 — Production validation','Retain 0.8 in later versions after additional studies.','')]))
add('planning-capacity',title('Planning capacity versus correction capacity')+''.join(row(strong(f'PLAN_LOAD = {p/100:.2f}')+(div('Selected','m13-badge m13-green') if p==80 else ''))+stacked(p) for p in (75,80,85)))
add('result-folders','<div class="m13-folder"><strong>▰ web_results/</strong>'+''.join(f'<div class="m13-indent">▰ {t}/<div class="m13-indent">▰ judge_module_logs/<div class="m13-indent m13-green"><strong>▤ result.json</strong></div></div></div>' for t in ('Normal','Hard','Very Hard'))+'</div><hr>'+panel('summarize_runs.py','Collect results and convert them into comparable statistics.'))
# Recreated W12 chart: exact values and zero baseline.
b=rect(0,0,620,335,'#f7f9fc',10)+''.join(line(58,290-i*52,595,290-i*52,'#ced6df',1)+svgtext(47,294-i*52,str(i*40),12,'#526372','end') for i in range(6))+line(58,30,58,290,'#526372')+line(58,290,595,290,'#526372')
for x,n,v in [(111,'Normal',162.01),(281,'Hard',172.98),(451,'Very Hard',188.14)]:
    h=v/200*260;b+=rect(x,290-h,104,h,'#3569d4',3)+svgtext(x+52,280-h,f'{v:.2f} pt',12,'#1f448a','middle',700)+svgtext(x+52,316,n,13,'#263845','middle')
svg('w12-scores','0 0 620 335',b,'W12 — Audited competition scores')
add('w12-audited-scores',title('W12 — Audited competition scores')+image('w12-scores','W12 audited scores, Normal 162.01, Hard 172.98, Very Hard 188.14')+'<hr>'+div(''.join(div(cap(n)+kpi(v),'m13-flex') for n,v in [('Normal','162.01'),('Hard','172.98'),('Very Hard','188.14')]),'m13-row'))
add('release-controls',flow([('Source code — v2.6','All nine submitted Python files',''),('Run offline tests','',''),('Python 3.6 syntax compatibility gate','',''),('Pack submission archive','KongVong_v2.6.tar.gz',''),('Freeze the certified release','frozen/krpc_v2.6_SUBMIT.zip','m13-orange'),('Verify SHA256 hash','Check that the release bytes match the expected archive.','m13-green-bg')]))
b=rect(3,3,334,154,'#20252d',10)+svgtext(18,22,'Active development',12)+path('M36 51 H305','none','#60a5fa',3)
for x,t in [(36,'v2.4'),(113,'v2.5'),(190,'v2.6'),(283,'Future')]:
    b+=circle(x,51,7,'#4ade80' if x==190 else '#93c5fd')+svgtext(x,75,t,12,'#e5e7eb','middle')
b+=path('M190 62 V97','none','#4ade80',2).replace('/>',' stroke-dasharray="4 3"/>')+rect(99,98,182,42,'#153e2f',7,'#4ade80')+svgtext(190,115,'Frozen v2.6 submission',12,'#86efac','middle',700)+svgtext(190,130,'Preserved independently',10,'#e5e7eb','middle')
svg('frozen-version','0 0 340 160',b,'Frozen version')
add('frozen-version',image('frozen-version','Frozen v2.6 submission')+cap('Later development must not silently modify the already certified submission.'))
add('hash-integrity',title('Verifying file integrity')+grid([div(div('▤ ✓','m13-icon m13-green')+strong('Tested archive')+div('<code>d716f1cd…</code>'),'m13-panel m13-center'),div(div('▤ ✓','m13-icon m13-green')+strong('Received archive')+div('<code>d716f1cd…</code>'),'m13-panel m13-center')])+div(div('✓','m13-icon m13-green')+strong('Matching full hashes')+cap('Strong evidence that the file contents are identical.'),'m13-panel m13-green-bg m13-center'))
add('slow-judge',bars('Performance under slow-judge conditions',[('v2.5',100,'#dc2626','~100 pt'),('v2.6',161,'#16a34a','~161 pt')],175,'Approximate results reported for the slow-judge comparison, not guaranteed scores for arbitrary missions.'))
add('engineering-workflow',flow([('Study the existing system',"Read JAXA's reference and our software architecture.",''),('Establish a baseline','Measure the current version before changing anything.',''),('Investigate the problem','Inspect evidence, formulate a hypothesis and reproduce the failure.','m13-blue'),('Implement a controlled modification','',''),('Evaluate offline','Use paired comparisons and regression tests.','m13-blue'),('Confirm through official web runs','','m13-green-bg'),('Record the evidence and decision','',''),('Freeze and verify the certified submission','','m13-green-bg')]))
add('next-module',div(image_replacement('illustration-int-ball2','Conceptual illustration of Int-Ball2 in Kibo cabin')+div(strong('We will investigate:')+bullet(["The robot's mass and inertia.",'Eight-fan thrust allocation.','Acceleration and braking.','Why movement in microgravity is challenging.','Direction-dependent pushing and turning capability.','How physical limitations influence our software.']),'m13-flex'),'m13-photo-row'))
# shared CSS; keep all rules scoped to module classes.
CSS="""
.m13-card{--m13-bg:#fff;--m13-panel:#f4f6f8;--m13-text:#192636;--m13-muted:#566373;--m13-border:#cbd5e1;--m13-track:#e0e6ee;background:var(--m13-bg);color:var(--m13-text);border:1px solid var(--m13-border);border-radius:13px;padding:16px;margin:16px 0;box-sizing:border-box;min-width:0;line-height:1.5}
.m13-card *{box-sizing:border-box}.m13-card p{margin:7px 0}.m13-card ul{margin:8px 0 0 22px;padding:0}.m13-card li{margin:4px 0}.m13-card hr{border:0;border-top:1px solid var(--m13-border);margin:13px 0}.m13-title{font-weight:700;font-size:1.13rem;margin:0 0 13px}.m13-caption{font-size:.88rem;color:var(--m13-muted);margin:5px 0}.m13-panel,.m13-step{background:var(--m13-panel);border:1px solid var(--m13-border);border-radius:10px;padding:13px;margin:6px 0;min-width:0}.m13-center{text-align:center}.m13-arrow{text-align:center;color:var(--m13-muted);font-size:18px;line-height:1.4}.m13-flow{max-width:100%;text-align:center}.m13-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.m13-row{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:8px 0;min-width:0}.m13-row>strong{min-width:0}.m13-row>span{white-space:nowrap;font-variant-numeric:tabular-nums}.m13-flex{flex:1;min-width:0}.m13-kpi{font-weight:700;font-size:1.4rem;line-height:1.4;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}.m13-track{height:24px;border-radius:5px;background:var(--m13-track);overflow:hidden;margin:0 0 13px}.m13-track>div{height:100%;border-radius:5px}.m13-diagram{display:block;width:100%;max-width:100%;height:auto;margin:6px auto}.m13-photo-row{display:flex;align-items:center;gap:15px}.m13-photo-wrap{flex:0 0 112px;max-width:28%;text-align:center}.m13-photo{display:block;max-width:100%;width:100%;height:auto;border-radius:7px}.m13-photo-wrap .m13-caption{font-size:.7rem;line-height:1.3}.m13-photo-row p{margin:5px 0}.m13-blue{border-color:#3569d4;background:#3569d414}.m13-orange{border-color:#d97706;background:#d9770614}.m13-green-bg{background:#16a34a14;border-color:#16a34a55}.m13-red-bg{background:#dc262614}.m13-green{color:#218b4c}.m13-red{color:#c7323b}.m13-blue-text{color:#3569d4}.m13-orange-text{color:#b76b11}.m13-red-top{border-top:3px solid #dc2626}.m13-green-top{border-top:3px solid #16a34a}.m13-blocks{display:flex;gap:4px;margin:8px 0}.m13-blocks span{flex:1;min-width:0;height:23px;border-radius:3px}.m13-group{margin:12px 0}.m13-badge{display:inline-block;padding:3px 8px;border-radius:5px;background:var(--m13-panel);font-weight:700;font-size:.85rem}.m13-stacked{display:flex;overflow:hidden;height:35px;border-radius:6px;margin:8px 0}.m13-stacked>div{display:flex;align-items:center;justify-content:center;color:#fff;font-size:.8rem;font-weight:650;white-space:nowrap}.m13-number{flex:0 0 34px;height:34px;border-radius:50%;display:grid;place-items:center;background:#3569d415;color:#3569d4;font-weight:700}.m13-folder{font-family:monospace;line-height:1.75;overflow:auto}.m13-indent{padding-left:20px;white-space:nowrap}.m13-icon{font-size:2rem}.m13-frame{width:100%;display:block;border:0;margin:12px 0;min-height:160px}
@media(prefers-color-scheme:dark){.m13-card{--m13-bg:#1e2025;--m13-panel:#272c32;--m13-text:#eee;--m13-muted:#b7bfca;--m13-border:#434b55;--m13-track:#3d4550}.m13-card .m13-green{color:#65d497}.m13-card .m13-red{color:#fc8b92}.m13-card .m13-blue-text{color:#88b5ff}.m13-card .m13-orange-text{color:#f4b665}}
@media(max-width:560px){.m13-card,.m13-panel{padding:10px}.m13-grid{gap:8px}.m13-kpi{font-size:1.12rem}.m13-row{gap:7px}.m13-stacked>div{font-size:.72rem}.m13-blocks{gap:2px}.m13-photo-wrap{flex-basis:100px}.m13-photo-row{gap:10px}.m13-row>span{font-size:.85rem}.m13-photo-row .m13-flex{font-size:.92rem}}
"""
(S/'module-1.3.css').write_text(CSS,encoding='utf-8')
(R/'reference/visual-fragments.json').write_text(json.dumps(fr,ensure_ascii=False,indent=2),encoding='utf-8')
for n,body in fr.items():
    standalone=body.replace('../_static/images/module-1.3/','../../images/module-1.3/')
    (V/(n+'.html')).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(n)}</title><link rel="stylesheet" href="../../module-1.3.css"></head><body style="margin:8px">{standalone}</body></html>',encoding='utf-8')
print('Built',len(fr),'static visual blocks;',len(list(A.glob('*.svg'))),'SVG assets.')
