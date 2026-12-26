from pathlib import Path
import json, html, csv, re
ROOT=Path(__file__).resolve().parents[1]
STATIC=ROOT/'docs/source/_static'
IMG=STATIC/'images/module-1.2'; WIDGET=STATIC/'interactive/module-1.2'
IMG.mkdir(parents=True,exist_ok=True);WIDGET.mkdir(parents=True,exist_ok=True)
V={}; S={}
def e(x):return html.escape(str(x))
def save_svg(name,box,body):
    # Retain original geometry/colors; use ordinary SVG attribute names.
    body=re.sub(r'\b(strokeWidth|strokeDasharray|textAnchor|fontSize|fontWeight|strokeLinecap|strokeLinejoin|fillOpacity|stopColor)\b',lambda m:re.sub(r'([A-Z])',lambda x:'-'+x.group(1).lower(),m.group(0)),body)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" role="img"><style>:root{{color:#28313b}}@media(prefers-color-scheme:dark){{:root{{color:#e6e8ed}}}}</style>{body}</svg>'
    (IMG/(name+'.svg')).write_text(svg)
    S[name]=box
    return f'<img class="m12-diagram" src="../_static/images/module-1.2/{name}.svg" alt="{e(name.replace("-"," "))}">'
def card(s):return '<div class="m12-card">'+s+'</div>'
def title(s):return '<div class="m12-title">'+s+'</div>'
def cap(s):return '<p class="m12-caption">'+s+'</p>'
def br():return '<hr>'
def badge(s,col='green'):return f'<span class="m12-badge {col}">{s}</span>'
def grid(s):return '<div class="m12-grid">'+s+'</div>'
def panel(s):return '<div class="m12-panel">'+s+'</div>'
def bar(label,value,pct,color):
    return f'<div class="m12-barlabel"><span>{label}</span><b>{value}</b></div><div class="m12-track"><div style="background:{color};width:{pct}%"></div></div>'
def icon(name,col='currentColor'):
    paths={'target':'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>','camera':'<path d="M4 6h4l2-3h4l2 3h4v14H4z"/><circle cx="12" cy="13" r="4"/>','lock':'<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 018 0v3"/>','trophy':'<path d="M8 3h8v8a4 4 0 01-8 0zM8 5H4v3a4 4 0 004 4M16 5h4v3a4 4 0 01-4 4M12 15v6M7 21h10"/>','timer':'<circle cx="12" cy="13" r="8"/><path d="M12 13V8M9 2h6M12 2v3M18 5l2-2"/>','key':'<circle cx="8" cy="8" r="5"/><path d="M12 12l9 9m-3-3 2-2m-5-1 2-2"/>','x':'<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6m0-6-6 6"/>','gift':'<rect x="4" y="9" width="16" height="4"/><path d="M6 13v8h12v-8M12 9v12M12 9C4 9 5 2 9 4l3 5 3-5c4-2 5 5-3 5z"/>','refresh':'<path d="M20 7v5h-5M4 17v-5h5M6 7a7 7 0 0112-1l2 6M18 17a7 7 0 01-12 1l-2-6"/>','pin':'<path d="M12 21C7 15 4 12 4 8a8 8 0 0116 0c0 4-3 7-8 13z"/><circle cx="12" cy="8" r="2"/>','flag':'<path d="M5 22V3m0 0c6-5 9 5 16 0v12c-7 5-10-5-16 0"/>','arrow':'<path d="M5 12h14m-6-6 6 6-6 6"/>'}
    return f'<svg class="m12-icon" viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>'
def flow(label,iconname):return f'<div class="m12-step">{icon(iconname)}<div>{label}</div></div>'
def arrow():return '<span class="m12-arrow">↓</span>'
def direction():return '<span class="m12-right">→</span>'
def kpi(label,value,detail='',col=''):return f'<div class="m12-panel"><div class="m12-caption">{label}</div><div class="m12-kpi {col}">{value}</div><div class="m12-caption">{detail}</div></div>'
# 1 — personalities
V['personalities']=card(br().join(f'<div class="m12-person"><div class="m12-iconbox">{icon(i)}</div><div><b>{n}. {t}</b><p>{d}</p></div></div>' for n,(i,t,d) in enumerate([
('target','The weakest-link grader','Your worst measurement determines your entire checkpoint grade.'),
('camera','The photo-finish camera','You must maintain your accuracy for one second, not just one instant.'),
('lock','The one-shot lock','Once your grade is accepted, you cannot improve it.'),
('trophy','The completionist','You receive a large bonus only when every checkpoint passes.'),
('timer','The stopwatch','The faster you finish, the more valuable your earned points become.')],1)))
# 2 — original SVG geometry
distance=save_svg('distance-position','0 0 340 150','''<rect x="285" y="15" width="18" height="120" rx="3" fill="#9ca3af"/>
<rect x="277" y="55" width="26" height="32" fill="#31343a"/><rect x="282" y="60" width="16" height="22" fill="#fff"/>
<circle cx="180" cy="71" r="42" fill="#16a34a" opacity=".10" stroke="#16a34a" strokeDasharray="4 3"/>
<circle cx="180" cy="71" r="4" fill="#16a34a"/><circle cx="119" cy="71" r="25" fill="#dbeafe" stroke="#2563eb" strokeWidth="2"/>
<rect x="137" y="63" width="10" height="16" rx="3" fill="#2563eb"/>
<path d="M119 108 L180 108 M119 103 V113 M180 103 V113" stroke="#dc2626" strokeWidth="1.8"/>
<text x="150" y="126" fontSize="11" fill="#dc2626" textAnchor="middle">Distance error</text><text x="180" y="16" fontSize="11" fill="currentColor" textAnchor="middle">Desired checkpoint</text>
<text x="92" y="35" fontSize="11" fill="currentColor" textAnchor="middle">Robot</text><text x="287" y="145" fontSize="11" fill="currentColor" textAnchor="middle">Marker</text>''')
centering=save_svg('centering-angle','0 0 340 150','''<rect x="290" y="10" width="14" height="130" rx="2" fill="#9ca3af"/><rect x="278" y="44" width="26" height="32" fill="#34383f"/><rect x="284" y="50" width="14" height="20" fill="#fff"/>
<circle cx="72" cy="98" r="26" fill="#dbeafe" stroke="#2563eb" strokeWidth="2"/><path d="M72 98 L290 60" stroke="#16a34a" strokeWidth="2" strokeDasharray="5 3"/>
<path d="M72 98 L290 98" stroke="#dc2626" strokeWidth="2"/><rect x="91" y="90" width="12" height="16" rx="3" fill="#2563eb"/>
<path d="M144 86 A73 73 0 0 1 145 98" fill="none" stroke="#d97706" strokeWidth="3"/>
<text x="161" y="83" fill="#d97706" fontSize="11">Angle error</text><text x="190" y="50" fill="#16a34a" fontSize="11">Correct direction</text><text x="184" y="114" fill="#dc2626" fontSize="11">Actual direction</text>''')
roll=""
for i,ang in enumerate([0,20,45]):
    col=['#16a34a','#d97706','#dc2626'][i]
    roll+=f'''<g transform="translate({65+105*i},51)"><circle r="36" fill="#dbeafe" stroke="#2563eb" strokeWidth="1.5"/><path d="M-40 0 H40" stroke="#16a34a" strokeDasharray="3 3"/>
    <g transform="rotate({ang})"><rect x="-21" y="-17" width="42" height="34" rx="4" fill="#6b7280"/><circle r="10" fill="#1f2937" stroke="#fff" strokeWidth="2"/><path d="M-29 0 H29" stroke="{'#16a34a' if ang==0 else '#dc2626'}" strokeWidth="2"/></g></g>
    <text x="{65+105*i}" y="105" textAnchor="middle" fontSize="13" fontWeight="bold" fill="{col}">{ang}° — {['Lv3','Lv2','Fail'][i]}</text>'''
roll=save_svg('roll-tilt','0 0 340 135',roll)
V['measurements']=card(title('Distance — Position accuracy')+distance+cap("Distance measures the error between the robot's actual center and the desired checkpoint.")+br()+title('Centering — Camera pointing accuracy')+centering+cap('Even at the correct position, the camera can point in the wrong direction.')+br()+title('Roll — Camera tilt accuracy')+roll+cap('The camera can point directly at the marker but still be rotated sideways.'))
# 3
side=save_svg('sideways-error','0 0 340 235','''<rect x="35" y="12" width="270" height="14" rx="2" fill="#9ca3af"/><rect x="132" y="8" width="37" height="22" fill="#30343b"/><rect x="140" y="12" width="21" height="14" fill="white"/>
<path d="M150 192 V30" stroke="#16a34a" strokeDasharray="5 4" strokeWidth="2"/><path d="M201 192 V30" stroke="#dc2626" strokeDasharray="5 4" strokeWidth="2"/><path d="M201 192 L150 30" stroke="#2563eb" strokeWidth="2"/><path d="M201 147 A45 45 0 0 0 187 149" stroke="#d97706" fill="none" strokeWidth="2"/>
<text x="218" y="154" fontSize="12" fill="#d97706">10.2°</text><circle cx="150" cy="192" r="18" fill="#16a34a" opacity=".13" stroke="#16a34a" strokeDasharray="3 3"/><circle cx="201" cy="192" r="18" fill="#dbeafe" stroke="#2563eb" strokeWidth="2"/><rect x="195" y="170" width="12" height="10" fill="#2563eb" rx="2"/>
<path d="M150 220 H201 M150 215 V225 M201 215 V225" stroke="#d97706"/><text x="175" y="232" textAnchor="middle" fill="#d97706" fontSize="11">9 cm</text><path d="M105 30 V192 M100 30 H110 M100 192 H110" stroke="currentColor"/><text x="96" y="115" textAnchor="end" fontSize="12" fill="currentColor">50 cm</text><text x="150" y="43" textAnchor="end" dx="-18" fontSize="12" fill="currentColor">AR marker</text><text x="142" y="178" textAnchor="end" dx="-15" fontSize="11" fill="#16a34a">Checkpoint</text><text x="226" y="196" fontSize="11" fill="currentColor">Robot</text>''')
V['sideways-error']=card(side+cap('Top view, schematic: the actual camera direction (red) differs from the correct line of sight (blue).'))
pre=save_svg('reaim-before','0 0 150 130','''<rect x="44" y="8" width="30" height="19" fill="#374151"/><rect x="50" y="12" width="18" height="11" fill="white"/><circle cx="105" cy="103" r="18" fill="#dbeafe" stroke="#2563eb"/><path d="M105 85 V18" stroke="#dc2626" strokeWidth="2"/><path d="M105 103 L59 27" stroke="#9ca3af" strokeDasharray="4 3"/><rect x="100" y="80" width="10" height="10" rx="2" fill="#2563eb"/><text x="82" y="57" fontSize="10" fill="#dc2626">Miss</text>''')
post=save_svg('reaim-after','0 0 150 130','''<rect x="44" y="8" width="30" height="19" fill="#374151"/><rect x="50" y="12" width="18" height="11" fill="white"/><circle cx="105" cy="103" r="18" fill="#dbeafe" stroke="#2563eb"/><path d="M105 103 L59 27" stroke="#16a34a" strokeWidth="2"/><rect x="100" y="80" width="10" height="10" rx="2" fill="#2563eb" transform="rotate(-31 105 103)"/><text x="92" y="56" fontSize="10" fill="#16a34a">Hit</text>''')
V['reaiming']=grid(panel(pre+'<b>Before re-aiming</b><p>'+badge('Potential Lv2','orange')+'</p>'+cap('Camera points in the predefined direction.'))+panel(post+'<b>After re-aiming</b><p>'+badge('Potential Lv3')+'</p>'+cap('Camera points toward the actual marker.')))
# 4 samples
parts=[]
for text,fail,col,desc,verdict,bc in [('Example A — Successful Lv3 hold',-1,'#16a34a','All 30 samples are Lv3.','Final: Lv3','green'),('Example B — One inaccurate sample',19,'#eab308','29 Lv3 samples + 1 Lv2 sample.','Final: Lv2','orange'),('Example C — One failed sample',23,'#dc2626','29 Lv3 samples + 1 failed sample.','Final: Failed','red')]:
    cells=''.join(f'<div style="background:{col if i==fail else "#16a34a"}"></div>' for i in range(30))
    parts.append(title(text)+f'<div class="m12-samples">{cells}</div><div class="m12-barlabel m12-caption"><span>0 seconds</span><span>1 second</span></div><div class="m12-barlabel"><span>{desc}</span>{badge(verdict,bc)}</div>')
V['hold-samples']=card(br().join(parts)+br()+'<div class="m12-legend"><span><i style="background:#16a34a"></i>Lv3</span><span><i style="background:#eab308"></i>Lv2</span><span><i style="background:#dc2626"></i>Lv0</span></div>')
# 5
d='<rect x="48" y="53" width="267" height="127" fill="#16a34a" opacity=".08"/><rect x="48" y="18" width="267" height="35" fill="#eab308" opacity=".12"/>'
for n in [0,2,4,6,8,10,12]:
    d+=f'<line x1="48" x2="315" y1="{180-n*12.7}" y2="{180-n*12.7}" stroke="#888" opacity=".2"/><text x="40" y="{184-n*12.7}" fill="currentColor" fontSize="10" textAnchor="end">{n}</text>'
d+='<path d="M48 18 V180 H315" fill="none" stroke="currentColor"/><path d="M48 53 H315" stroke="#d97706" strokeWidth="2" strokeDasharray="5 4"/><path d="M48 65.7 L315 40.3" fill="none" stroke="#dc2626" strokeWidth="3"/><path d="M48 116.5 L315 103.8" fill="none" stroke="#16a34a" strokeWidth="3"/>'
for t in [0,.25,.5,.75,1]:
    d+=f'<text x="{48+t*267}" y="195" fontSize="11" textAnchor="middle" fill="currentColor">{t}</text>'
d+='''<circle cx="48" cy="65.7" r="4" fill="#dc2626"/><circle cx="315" cy="40.3" r="4" fill="#dc2626"/><circle cx="48" cy="116.5" r="4" fill="#16a34a"/><circle cx="315" cy="103.8" r="4" fill="#16a34a"/>
<text x="185" y="28" fill="#dc2626" fontSize="11">Unsafe: 9 → 11 cm</text><text x="185" y="97" fill="#16a34a" fontSize="11">Safe: 5 → 6 cm</text><text x="303" y="67" fill="#d97706" fontSize="10" textAnchor="end">Lv3 limit</text><text x="50" y="10" fill="currentColor" fontSize="11">Distance error (cm)</text><text x="184" y="216" textAnchor="middle" fill="currentColor" fontSize="11">Time (seconds)</text>'''
V['distance-during-hold']=card(title("Distance error during the judge's hold")+save_svg('distance-during-hold','0 0 340 222',d))
# 6
linear=save_svg('linear-motion','0 0 150 115','''<circle cx="37" cy="53" r="22" stroke="#2563eb" strokeDasharray="3 3" fill="#dbeafe" opacity=".4"/><circle cx="112" cy="53" r="22" stroke="#2563eb" fill="#dbeafe" strokeWidth="2"/><path d="M65 53 H84" stroke="#16a34a" strokeWidth="3"/><path d="M77 47 L85 53 L77 59" fill="none" stroke="#16a34a" strokeWidth="3"/><rect x="128" y="47" width="8" height="12" rx="2" fill="#2563eb"/><text x="75" y="100" textAnchor="middle" fontSize="12" fill="currentColor">Translation</text>''')
angular=save_svg('angular-motion','0 0 150 115','''<circle cx="75" cy="53" r="26" fill="#dbeafe" stroke="#2563eb" strokeWidth="2"/><rect x="68" y="22" width="14" height="11" rx="2" fill="#2563eb"/><path d="M34 53 A41 41 0 1 1 110 74" fill="none" stroke="#d97706" strokeWidth="3"/><path d="M111 65 L110 75 L120 73" fill="none" stroke="#d97706" strokeWidth="3"/><circle cx="75" cy="53" r="3" fill="#374151"/><text x="75" y="105" textAnchor="middle" fontSize="12" fill="currentColor">Rotation</text>''')
V['linear-angular']=grid(panel(linear+'<b>Linear motion</b><p>Position changes.</p><p>Unit: m/s</p>')+panel(angular+'<b>Angular motion</b><p>Orientation changes.</p><p>Unit: rad/s</p>'))
# 7
V['settle-timeline']=card(title('Safe reporting timeline')+save_svg('settle-timeline','0 0 340 164','''<rect x="10" y="48" width="85" height="24" fill="#9ca3af" rx="4"/><rect x="95" y="48" width="65" height="24" fill="#2563eb" rx="4"/><rect x="160" y="48" width="170" height="24" fill="#16a34a" rx="4"/>
<text x="52" y="63" fontSize="10" fill="white" textAnchor="middle" fontWeight="bold">Approach</text><text x="127" y="63" fontSize="10" fill="white" textAnchor="middle" fontWeight="bold">Settle</text><text x="245" y="63" fontSize="11" fill="white" textAnchor="middle" fontWeight="bold">Judge's hold</text>
<path d="M95 37 V87 M160 37 V87 M330 37 V87" stroke="currentColor" strokeDasharray="3 3"/><text x="95" y="29" fontSize="10" textAnchor="middle" fill="currentColor">Safe + slow</text><text x="160" y="13" fontSize="11" fontWeight="bold" textAnchor="middle" fill="#2563eb">SEND REPORT</text><text x="330" y="29" fontSize="10" textAnchor="end" fill="currentColor">Verdict</text><path d="M95 89 V94 H160 V89" stroke="#2563eb" fill="none"/><path d="M160 89 V94 H330 V89" stroke="#16a34a" fill="none"/><text x="127" y="110" textAnchor="middle" fontSize="12" fill="#2563eb">0.3 s</text><text x="245" y="110" textAnchor="middle" fontSize="12" fill="#16a34a">1.0 s</text><text x="170" y="141" textAnchor="middle" fill="currentColor" fontSize="11">Maintain the safe pose throughout both periods.</text>'''))
# 9
branch=save_svg('one-shot-branch','0 0 300 35','<path d="M150 0 V15 H75 V32 M150 15 H225 V32" fill="none" stroke="currentColor"/><path d="M71 25 L75 32 L79 25 M221 25 L225 32 L229 25" fill="none" stroke="currentColor"/>')
V['one-shot-lock']=card('<div class="m12-flow">'+panel('Report checkpoint')+arrow()+panel('Judge evaluates 1 s hold')+branch+grid('<div>'+panel('<b class="red">Rejected: Lv0</b>'+cap('Checkpoint not passed'))+arrow()+panel(icon('refresh','#16a34a')+'<br><b>Retry allowed</b>')+'</div><div>'+panel('<b class="green">Accepted: Lv1–3</b>'+cap('Checkpoint passed'))+arrow()+panel(icon('lock','#d97706')+'<br><b>Grade permanently locked</b>')+'</div>')+'</div>')
# 10
def keys(missing=False):
    return '<div class="m12-keyrow">'+''.join('<div>'+icon('x' if missing and i==3 else 'key','#dc2626' if missing and i==3 else '#9ca3af' if missing and i==7 else '#16a34a')+cap('Goal' if i==7 else f'CP{i+1}')+'</div>' for i in range(8))+'</div>'
V['completion-keys']=card(cap('Scenario A — All checkpoints passed')+keys()+panel('<div class="m12-center green">'+icon('gift','#16a34a')+'<div class="m12-kpi">+30 points</div>Completion bonus unlocked</div>')+br()+cap('Scenario B — One checkpoint skipped')+keys(True)+panel('<div class="m12-center">'+icon('lock')+'<div class="m12-kpi">0 bonus points</div>Completion bonus locked</div>'))
V['comparison-180']=card(title('Score comparison at 180 seconds')+''.join(bar(n,f'{v} pt',v/154*100,c) for n,v,c in [('All Lv3',154,'#16a34a'),('One Lv1 pass',140,'#2563eb'),('Incomplete mission',98,'#d97706')])+cap('Uses the known scoring model, excluding any unconfirmed Lv1 points.'))
# 11 preserve data and chart labels, standalone SVG re-render
rows=[(0,220,260,300),(60,198,234,270),(120,176,208,240),(180,154,182,210),(240,132,156,180),(300,110,130,150)]
with (IMG/'score-time-chart.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['time','normal','hard','veryhard']);w.writerows(rows)
b=''
for val in [0,60,120,180,240,300]:
    y=255-val/300*205;b+=f'<path d="M52 {y} H550" stroke="#9ca3af" opacity=".25"/><text x="44" y="{y+4}" text-anchor="end" font-size="11" fill="currentColor">{val}</text>'
for t in [0,60,120,180,240,300]:
    b+=f'<text x="{52+t/300*498}" y="272" text-anchor="middle" font-size="11" fill="currentColor">{t}</text>'
b+='<path d="M52 50 V255 H550" stroke="currentColor" fill="none"/><text x="301" y="300" text-anchor="middle" font-size="13" fill="currentColor">Mission duration (seconds)</text><text x="15" y="151" transform="rotate(-90 15 151)" text-anchor="middle" font-size="13" fill="currentColor">Score (points)</text>'
for j,(name,c) in enumerate([('Normal — 8 checkpoints','#2563eb'),('Hard — 10 checkpoints','#d97706'),('Very hard — 12 checkpoints','#16a34a')],1):
    pts=' '.join(f'{52+row[0]/300*498},{255-row[j]/300*205}' for row in rows)
    b+=f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="3"/>'
    for row in rows:b+=f'<circle cx="{52+row[0]/300*498}" cy="{255-row[j]/300*205}" r="3" fill="{c}"><title>{row[0]} s: {row[j]} points</title></circle>'
    x=28+(j-1)*182;b+=f'<path d="M{x} 23 h15" stroke="{c}" stroke-width="3"/><text x="{x+19}" y="27" font-size="10" fill="currentColor">{name}</text>'
V['score-time-chart']=card(save_svg('score-time-chart','0 0 580 310',b))
# 12
d='<path d="M18 45 H318" stroke="#9ca3af" strokeWidth="2"/>'
for x,a,label in [(18,'0 s','Undock'),(85,'12 s','Mission Start'),(318,'262 s','Finish')]:
    align='start' if x==18 else 'end' if x==318 else 'middle'
    d+=f'<circle cx="{x}" cy="45" r="4" fill="#2563eb"/><text x="{x}" y="14" fontSize="11" textAnchor="{align}" fill="currentColor">{a}</text><text x="{x}" y="29" fontSize="10" textAnchor="{align}" fill="currentColor">{label}</text>'
d+='''<rect x="18" y="67" width="300" height="19" fill="#d97706" rx="3"/><text x="168" y="80" fontSize="11" fill="white" textAnchor="middle">Rulebook clock — 262 s</text><rect x="85" y="96" width="233" height="19" fill="#2563eb" rx="3"/><text x="201" y="109" fontSize="11" fill="white" textAnchor="middle">Web clock — 250 s</text><path d="M18 126 V130 H85 V126" fill="none" stroke="currentColor"/><text x="51" y="145" fill="currentColor" fontSize="10" textAnchor="middle">12 s startup</text><text x="170" y="172" fill="currentColor" fontSize="10" textAnchor="middle">Timeline is schematic, not to scale.</text>'''
V['mission-clock']=card(title('Example mission timeline')+save_svg('mission-clock','0 0 340 182',d))
# 13
V['finish-then-hold']=card(title('Traditional order')+'<div class="m12-steps">'+direction().join([flow('Arrive safely','pin'),flow('Extra hold','timer'),flow('Finish','flag')])+'</div>'+cap('The extra pre-finish wait consumes score-clock time.')+br()+title('Optimized order')+'<div class="m12-steps">'+direction().join([flow('Arrive safely','pin'),flow('Finish','flag'),flow('Hold for judge','timer')])+'</div>'+cap('The observed web score clock stops before the required post-finish evaluation.'))
# 14
def route(full):
    pts=[[15,70],[34,23],[54,60],[75,20],[111,24],[131,65]]
    if full:pts.insert(4,[96,65])
    col='#16a34a' if full else '#2563eb'
    d='<path d="M'+' L'.join(f'{x} {y}' for x,y in pts)+f'" fill="none" stroke="{col}" stroke-width="2"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="{col}"/>' for x,y in pts)
    if not full:d+='<circle cx="96" cy="65" r="7" fill="none" stroke="#dc2626" stroke-dasharray="2 2"/><path d="M92 61 L100 69 M100 61 L92 69" stroke="#dc2626"/><text x="96" y="85" fill="#dc2626" font-size="9" text-anchor="middle">Skipped</text>'
    return save_svg('route-'+('complete' if full else 'incomplete'),'0 0 150 90',d)
V['route-comparison']=grid(panel('<b>Plan A — Fast but incomplete</b>'+route(False)+cap('Time')+'<div class="m12-kpi">200 s</div>'+cap('Final score')+'<div class="m12-kpi">93.3 pt</div>')+panel('<b>Plan B — Slower but complete</b>'+route(True)+cap('Time')+'<div class="m12-kpi">240 s</div>'+cap('Final score')+'<div class="m12-kpi green">132.0 pt</div>'))
V['marginal-value']=card(title('Marginal value at T = 158.16 seconds')+''.join(bar(n,v,p,c) for n,v,p,c in [('One second saved','0.367 pt',.623,'#2563eb'),('10 seconds saved','3.67 pt',6.23,'#2563eb'),('One additional Lv3','14.73 pt',25,'#d97706'),('Last missing checkpoint + bonus','58.91 pt',100,'#16a34a')]))
# 15
V['w4-score']=card(grid(kpi('Actual W4 score','87.3 pt','7 counted Lv3, no bonus')+kpi('Offline replay estimate','122.5 pt','All 8 Lv3 + bonus','green'))+cap('Actual performance')+'<div class="m12-track"><div style="width:71.27%;background:#d97706"></div></div>'+cap('Estimated complete mission')+'<div class="m12-track"><div style="width:100%;background:#16a34a"></div></div><div class="m12-title green m12-center">+40.3% potential score improvement</div>'+cap('The improvement is an offline replay estimate, not a second observed official result.'))
# 16
items=[('planner.py','Determine the route maximizing score'),('user_template.py','Coordinate the mission'),('fanmode.py','Move, aim and stabilize the robot'),('scorer.py','Predict checkpoint grade'),('Report checkpoint','Only after safe and stable conditions')]
V['file-workflow']=card('<div class="m12-flow">'+arrow().join(panel(f'<b>{("<code>"+n+"</code>") if n.endswith(".py") else n}</b>'+cap(d)) for n,d in items)+arrow()+grid(panel('<b><code>dry_run.py</code></b>'+cap('Offline simulated judge'))+panel('<b>JAXA judge</b>'+cap('Official environment')))+'</div>')
# output visual fragments with the same text and labels; no platform-specific components
(ROOT/'reference/visual-fragments.json').write_text(json.dumps(V,ensure_ascii=False,indent=2))
(ROOT/'reference/svg-inventory.json').write_text(json.dumps(S,indent=2))

