"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-2.3'
B='#3569d4'; R='#c34b45'; G='#278753'; O='#bd761d'; I='#192636'; M='#617080'; L='#d6dfe8'; P='#dce9fb'
def txt(x,y,t,s=20,c=I,w=400,a='start'):
 return f'<text x="{x}" y="{y}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{s}" font-weight="{w}" fill="{c}" text-anchor="{a}">{escape(str(t))}</text>'
def rect(x,y,w,h,fill='#fff',stroke=L,r=10):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
def line(x,y,x2,y2,c=M,w=3,arrow=False,dash=False):
 return f'<path d="M{x} {y} L{x2} {y2}" stroke="{c}" stroke-width="{w}" fill="none"'+(f' marker-end="url(#a{c[1:]})"' if arrow else '')+(' stroke-dasharray="7 6"' if dash else '')+'/>'
def circ(x,y,r,c=P,s=B):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{s}" stroke-width="2.5"/>'
def path(d,c=B,w=3,arrow=False,dash=False):return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none"'+(f' marker-end="url(#a{c[1:]})"' if arrow else '')+(' stroke-dasharray="7 6"' if dash else '')+'/>'
def panel(name,title,h,body,caption=''):
 cap=txt(24,h-18,caption,14,M) if caption else ''
 defs=''.join(f'<marker id="a{c[1:]}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="{c}"/></marker>' for c in [B,R,G,O,M,I])
 xml=f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}" role="img"><title>{escape(title)}</title><defs>{defs}</defs>'+rect(1,1,898,h-2,'#f8fafc','#cbd5e1',14)+txt(24,40,title,25,I,700)+body+cap+'</svg>'
 (D/(name+'.svg')).write_text(xml)
def bot(x,y,rot=0,r=34):
 return f'<g transform="translate({x} {y}) rotate({rot})">'+circ(0,0,r)+rect(r-3,-10,18,20,'#30445f','#30445f',4)+'</g>'
def bars(name,title,rows,unit,maxv,footer=''):
 h=100+len(rows)*57+45
 b=''
 for i,(label,val,show,c) in enumerate(rows):
  y=80+57*i;b+=txt(25,y+20,label,18,I,600)+rect(325,y,465,28,'#e6edf5','#e6edf5',4)+rect(325,y,max(2,465*val/maxv),28,c,c,4)+txt(804,y+20,show,17,I,600)
 panel(name,title,h,b,footer)
def ax(x,y,deg=0,n=90,c=B,sub='',dots=True):
 t=math.radians(deg)
 a=(x+n*math.cos(t),y-n*math.sin(t))
 b=(x-n*math.sin(t),y-n*math.cos(t))
 off=lambda p:(p[0]+(14 if p[0]>=x else -12),p[1]+(-7 if p[1]<y else 17))
 p=off(a);q=off(b)
 return line(x,y,*a,c,2.7,True)+line(x,y,*b,c,2.7,True)+txt(*p,'+X'+sub,17,c,700,'middle')+txt(*q,'+Y'+sub,17,c,700,'middle')+(circ(x,y,4,c,c) if dots else '')
def grid(x,y,w,h,step=32):
 return ''.join(line(i,y,i,y+h,L,1) for i in range(x,x+w+1,step))+''.join(line(x,j,x+w,j,L,1) for j in range(y,y+h+1,step))
def card(x,y,w,h,title,lines,c=B):
 out=rect(x,y,w,h)+rect(x+1,y+1,6,h-2,c,c,4)+txt(x+18,y+31,title,20,c,700)
 for j,s in enumerate(lines):out+=txt(x+18,y+61+j*25,s,17,I)
 return out
def chain(name,title,items,caption=''):
 n=len(items);w=830/n-14;body=''
 for i,(t,sub,c) in enumerate(items):
  x=32+i*(830/n);body+=rect(x,75,w,120)+txt(x+w/2,105,t,18,c,700,'middle')
  for j,s in enumerate(sub):body+=txt(x+w/2,134+j*22,s,15,I,400,'middle')
  if i<n-1:body+=line(x+w+1,135,x+w+13,135,M,2,True)
 panel(name,title,238,body,caption)
def top_pair(name,title,left,right,caption):
 b=rect(24,70,415,220)+rect(461,70,415,220)+txt(231,101,left[0],20,I,700,'middle')+txt(668,101,right[0],20,I,700,'middle')+left[1]+right[1]
 panel(name,title,338,b,caption)
def polygon(points,fill,stroke=M,w=2):return f'<polygon points="{" ".join(f"{x},{y}" for x,y in points)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'
def axis_symbol(x,y,positive=True,c=B,r=15):
 b=circ(x,y,r,'#ffffff',c)
 return b+(circ(x,y,4,c,c) if positive else line(x-7,y-7,x+7,y+7,c,2)+line(x-7,y+7,x+7,y-7,c,2))
panel('scalar-vector','Scalar vs vector: amount alone or amount plus direction',290,
 card(24,72,414,160,'Scalar',['Speed = 30 km/h','One numerical magnitude;','no direction specified.'],O)+card(462,72,414,160,'Vector',['Velocity = 30 km/h east','Magnitude plus direction.'],B)+line(680,195,824,195,B,5,True)+txt(750,185,'East',18,B,700,'middle'),
 'A scalar can have a sign; a vector describes a directed quantity.')
panel('frame-reminder','Same force, different coordinate descriptions',310,
 bot(235,182,-90)+ax(90,249,0,58,M,'w')+ax(235,182,90,75,O,'b')+line(235,137,235,80,B,5,True)+txt(282,93,'Physical force',18,B,700)+card(480,75,393,96,'In body coordinates',['(0.05, 0, 0) N'],O)+card(480,184,393,96,'In world coordinates',['(0, 0.05, 0) N'],B),
 'Yaw +90°. Convert to a common frame before adding forces.')
panel('operation-map','Seven tools and the types of their results',344,
 ''.join(card(24+(i%2)*437,72+(i//2)*61,414,56,t,[s],c) if False else rect(24+(i%2)*437,72+(i//2)*61,414,53)+txt(37+(i%2)*437,93+(i//2)*61,t,18,c,700)+txt(37+(i%2)*437,115+(i//2)*61,s,15,I) for i,(t,s,c) in enumerate([('Add → vector','Combine two arrows.',B),('Subtract → vector','Find an error/displacement.',B),('Scale → vector','Change magnitude or sign.',B),('Norm → scalar','Measure length.',O),('Unit → vector','Keep direction only.',B),('Dot → scalar','Measure alignment.',O),('Cross → vector','Find perpendicular axis and area.',G)])),
 'Normalization uses norm and scaling; all operations depend on consistent frames and units.')
panel('vector-addition','Tip-to-tail addition: 3 m east + 4 m north',400,
 grid(45,68,480,276,40)+circ(113,322,5,I,I)+line(113,322,293,322,B,5,True)+line(293,322,293,82,G,5,True)+line(113,322,293,82,O,4,True)+txt(203,348,'3 m east',18,B,700,'middle')+txt(305,207,'4 m north',18,G,700)+txt(182,209,'Sum',18,O,700)+txt(313,88,'End (3, 4)',18,I,600)+card(555,82,315,191,'Net displacement',['a = (3, 0, 0) m','b = (0, 4, 0) m','a + b = (3, 4, 0) m','Route length = 7 m'],B),
 'Same scale for both input arrows. The straight-line displacement is 5 m.')
panel('vector-subtraction','Subtract position from target to get the error arrow',310,
 grid(35,74,500,180,40)+bot(135,132,0,26)+circ(435,177,20,'#dcefe3',G)+circ(435,177,5,G,G)+line(168,137,413,174,O,4,True)+txt(135,95,'Robot p',17,B,700,'middle')+txt(436,217,'Checkpoint c',17,G,700,'middle')+txt(275,125,'e = c − p',21,O,700,'middle')+card(555,74,320,190,'All three components',['c = (3.2, 0.1, 1.0) m','p = (1.2, 0.4, 0.8) m','e = (2, −0.3, 0.2) m','Reverse order → reverse arrow'],O),
 'XY projection; the +0.2 m Z component is stated in the calculation.')
panel('vector-scaling','Scaling stretches, shrinks or reverses a vector',330,
 ax(278,207,0,117,M)+line(278,207,406,143,B,4,True)+txt(417,144,'a = (2, 1)',18,B,700)+line(278,207,534,79,G,4,True)+txt(546,87,'2a',20,G,700)+line(278,207,342,175,O,4,True)+txt(349,196,'0.5a',18,O,700)+line(278,207,150,271,R,4,True)+txt(125,287,'−a',20,R,700)+card(630,100,244,135,'Zero scale',['0a = (0, 0, 0)','No direction.'],M),
 'All shown collinear arrows use the same component scale.')
panel('norm-triangle','Pythagoras measures the arrow length',365,
 line(130,285,280,285,M,4)+line(280,285,280,85,M,4)+line(130,285,280,85,B,4,True)+rect(261,266,19,19,'#f8fafc',M,1)+txt(205,312,'3 m',20,I,700,'middle')+txt(296,189,'4 m',20,I,700)+txt(192,170,'5 m',23,B,700)+card(480,75,390,222,'Norm calculation',['3² + 4² = 25','√25 = 5 m','In 3D: add z²','Distance is nonnegative.'],B),
 'The right triangle uses a 3:4 aspect ratio.')
panel('unit-vector','Normalize, then choose any desired magnitude',320,
 line(120,253,255,73,B,4,True)+line(120,253,147,217,O,4,True)+txt(270,89,'a = (3, 4)',18,B,700)+txt(172,215,'unit direction',18,O,700)+card(490,78,380,99,'Normalize',['(3, 4, 0) / 5 = (0.6, 0.8, 0)'],O)+card(490,194,380,90,'Scale to speed',['0.25 × unit = (0.15, 0.20, 0)'],G),
 'The unit vector preserves direction, removes physical units, and has length 1.')
panel('position-prediction','Predict position by adding velocity × time',290,
 bot(140,161,0,35)+line(184,161,330,161,B,4,True)+bot(376,161,0,35)+txt(140,224,'Reported',18,M,600,'middle')+txt(376,224,'Predicted',18,G,700,'middle')+txt(256,142,'v × 0.1 s',18,B,700,'middle')+card(501,74,370,180,'World coordinates',['p = (1, 0.5, 0.8) m','Δp = (.02, −.01, .005) m','p̂ = (1.02, .49, .805) m'],G),
 'Conceptual movement arrow, not a spatial projection. Constant velocity assumed.')
panel('dot-shadow','The dot with a unit direction is a signed shadow',340,
 ax(105,265,0,188,M)+line(105,265,197.5,104.785,B,5,True)+line(197.5,104.785,197.5,265,M,2,False,True)+line(105,265,197.5,265,G,5,True)+txt(151,292,'5 N forward',18,G,700,'middle')+txt(212,175,'8.66 N sideways',17,M,600)+txt(124,173,'10 N',20,B,700)+path('M150 265 A45 45 0 0 0 127.5 226',O,3)+txt(158,232,'60°',17,O,700)+card(530,78,344,188,'60° push',['Along path: 10 cos 60°','= 5 N','Perpendicular: 8.66 N','Magnitude remains 10 N'],G),
 'Projection onto the unit desired path direction.')
panel('dot-signs','Sign of the dot product tells us alignment',300,
 ''.join(rect(24+i*290,75,270,170)+line(159+i*290,180,247+i*290,180,M,3,True)+line(159+i*290,180,159+i*290+dx,180-dy,c,4,True)+txt(159+i*290,107,t,22,c,700,'middle')+txt(159+i*290,229,s,16,I,500,'middle') for i,(t,dx,dy,s,c) in enumerate([('Positive',78,49,'Partly forward',G),('Zero',0,65,'Perpendicular',B),('Negative',-78,49,'Partly backward',R)])),
 'For nonzero vectors. Gray: reference unit direction along +X.')
panel('dot-angle','From components to the angle',330,
 ax(130,268,0,172,M)+line(130,268,250,208,B,4,True)+line(130,268,190,88,G,4,True)+path('M193 236.5 A70.4 70.4 0 0 0 152.3 201.2',O,3)+txt(194,210,'45°',18,O,700)+txt(261,211,'a = (2, 1)',18,B,700)+txt(202,79,'b = (1, 3)',18,G,700)+card(490,77,384,208,'Dot plus normalization',['a · b = 5','|a| = √5, |b| = √10','cos θ = 5 / √50 ≈ .7071','θ = 45°'],O),
 'Both arrows are plotted using the same length scale in the XY plane.')
panel('clamp-guard','Clamp a normalized dot before inverse cosine',280,
 line(100,156,800,156,M,2)+rect(190,145,520,22,'#dcefe3','#bedbc9',4)+line(190,130,190,179,M,2)+line(710,130,710,179,M,2)+txt(190,198,'−1',18,I,700,'middle')+txt(710,198,'+1',18,I,700,'middle')+circ(744,156,7,R,R)+line(744,116,710,144,R,3,True)+txt(775,105,'1.0000000002',17,R,700,'end')+txt(450,138,'Valid acos domain',19,G,700,'middle')+txt(450,236,'Clamp small round-off to +1, then acos(1) = 0°',21,I,700,'middle'),
 'Outside-domain distance exaggerated; normalize first and handle zero vectors.')
panel('centering-geometry','The camera is near the marker but not centered',375,
 bot(340,100,90,27)+line(340,145,340,290,B,4,True)+circ(304,300,11,G,G)+line(340,100,304,300,G,4,True)+line(304,300,340,300,M,2,False,True)+path('M340 160 A60 60 0 0 1 329.4 159.0',O,3)+txt(354,184,'10.204°',20,O,700)+txt(355,269,'0.50 m along −Y',18,M)+txt(322,329,'0.09 m',17,M,600,'middle')+txt(215,302,'Marker',17,G,700)+card(515,74,359,207,'World top view',['Robot = (3.09, 0, 1) m','Marker = (3, −.5, 1) m','Camera f = (0, −1, 0)','View = (−.09, −.5, 0)'],G),
 'Marker and robot share the same Z coordinate. Off-axis angle shown schematically.')
chain('centering-steps','From positions to the camera centering angle',[('Subtract',['View = marker − robot','(−.09, −.5, 0)'],B),('Normalize',['Length .508035 m','Unit view'],O),('Dot',['f · unit = .984183','Alignment'],G),('Read angle',['acos(.984183)','10.204°'],G)],'The original source assigns Lv2 to this particular example; no threshold inferred.')
panel('leg-progress','Projection ignores the cross-track component',350,
 line(110,218,790,218,B,4,True)+circ(110,218,9,I,I)+circ(790,218,11,G,G)+circ(450,218,7,G,G)+bot(450,127,0,25)+line(450,154,450,218,O,3,True,True)+rect(450,204,14,14,'#f8fafc',M,1)+txt(110,246,'Start',18,I,700,'middle')+txt(790,196,'End',18,G,700,'middle')+txt(470,174,'5 cm lateral offset',17,O,700)+line(110,266,450,266,G,3,True)+txt(280,291,'Progress = 1.5811 m',18,G,700,'middle')+txt(645,249,'Leg length 3.1623 m',17,B,700,'middle')+txt(450,99,'Robot',18,B,700,'middle'),
 'Path-aligned view, not station axes. Lateral separation exaggerated.')
panel('lead-limit','Limit reference lead using projected distance',300,
 line(75,176,826,176,M,3,True)+circ(257,176,10,B,B)+circ(512,176,10,G,G)+circ(640,176,10,R,R)+line(257,130,640,130,R,3,True)+txt(449,116,'15 cm requested lead',19,R,700,'middle')+line(257,217,512,217,G,3,True)+txt(384,243,'10 cm illustrative cap',18,G,700,'middle')+txt(257,201,'Actual: 1.50 m',17,B,700,'middle')+txt(512,201,'1.60 m',17,G,700,'middle')+txt(640,201,'1.65 m',17,R,700,'middle'),
 'Illustrative path-coordinate example; inspect fanmode for exact trigger logic.')
panel('lever-arm','The same force creates more torque farther from the pivot',325,
 rect(24,74,414,200)+txt(231,105,'Near the bolt',20,I,700,'middle')+circ(87,172,16,M,M)+rect(87,164,270,16,'#ccd6e4',M,3)+line(147,236,147,181,R,4,True)+line(87,198,147,198,M,2)+txt(117,257,'Small lever arm',17,M,600,'middle')+rect(462,74,414,200)+txt(669,105,'Far from the bolt',20,I,700,'middle')+circ(525,172,16,M,M)+rect(525,164,270,16,'#ccd6e4',M,3)+line(781,236,781,181,R,4,True)+line(525,198,781,198,M,2)+txt(669,257,'Larger lever arm → more torque',17,G,700,'middle'),
 'Equal perpendicular forces (red); the gray circle is the pivot.')
panel('cross-axis','Right-hand rule: +X × +Y = +Z',300,
 line(205,210,370,210,B,4,True)+line(205,210,205,78,G,4,True)+axis_symbol(205,210,True,O,20)+path('M261 210 A56 56 0 0 0 205 154',O,4,True)+txt(380,215,'a = +X',19,B,700)+txt(218,88,'b = +Y',19,G,700)+txt(205,252,'+Z toward viewer',18,O,700,'middle')+card(490,76,383,180,'Thumb gives the axis',['Fingers along +X','Curl toward +Y','Thumb toward +Z','a × b = (0, 0, 1)'],O),
 'View from +Z onto the XY plane. Dot in circle means out of page.')
panel('cross-area','Cross magnitude equals the parallelogram area',320,
 polygon([(80,246),(290,246),(380,142),(170,142)],'#dcefe3',G)+line(80,246,290,246,B,4,True)+line(80,246,170,142,O,4,True)+line(170,142,170,246,M,2,False,True)+txt(190,270,'Base |a|',18,B,700,'middle')+txt(186,196,'Height = |b| sin θ',17,G,700)+txt(100,161,'b',18,O,700)+card(498,77,375,194,'Perpendicular leverage',['Area = |a| |b| sin θ','90° → maximum','0° / 180° → zero','Torque: same geometry'],G),
 'The diagram presents the area relation conceptually; for torque the units are N·m.')
top_pair('cross-order','Reversing the cross-product order reverses the axis',
 ('a × b = +Z',line(222,211,341,211,B,4,True)+line(222,211,222,126,G,4,True)+axis_symbol(222,211,True,O,17)+txt(343,232,'a',19,B,700)+txt(236,133,'b',19,G,700)+txt(231,268,'Out of the page',18,O,600,'middle')),
 ('b × a = −Z',line(659,211,778,211,B,4,True)+line(659,211,659,126,G,4,True)+axis_symbol(659,211,False,R,17)+txt(781,232,'a',19,B,700)+txt(675,133,'b',19,G,700)+txt(668,268,'Into the page',18,R,600,'middle')),
 'Input vectors are unchanged; only multiplication order is reversed.')
b=line(88,186,848,186,M,1.5)+line(88,78,88,294,M,2)+txt(24,84,'1',16,M)+txt(24,191,'0',16,M)+txt(24,298,'−1',16,M)
for deg in [0,30,60,90,120,150,180]:
 x=88+deg/180*740;b+=line(x,78,x,294,L,1)+txt(x,316,str(deg)+'°',16,M,400,'middle')
for trig,c in [(math.cos,B),(math.sin,O)]:
 pts=[(88+i/180*740,186-108*trig(math.radians(i))) for i in range(181)]
 b+=path('M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in pts),c,4)
b+=txt(495,57,'Dot = cos θ',18,B,700)+txt(680,57,'Cross |·| = sin θ',18,O,700)
panel('dot-cross-graph','Dot and cross for unit vectors',352,b,'0–180° included angle. Lagrange identity: cos² θ + sin² θ = 1.')
panel('fan-geometry','Fan torque uses the lever arm from the centre of mass',345,
 circ(244,185,108,'#eaf1fb',B)+circ(244,185,5,M,M)+circ(256,174,5,R,R)+line(256,174,339,107,O,4,True)+circ(339,107,9,'#f4e2cc',O)+line(339,107,276,141,B,5,True)+txt(352,96,'Fan 0 position',17,O,700)+txt(255,212,'CG',17,R,700)+txt(278,158,'r',18,O,700)+txt(292,130,'VEC',17,B,700)+card(495,74,380,220,'Body-frame input',['POS₀ = (.045, .07, .0555)','CG = (.001489, .001363,','          .000249) m','r₀ = POS₀ − CG','ARM₀ = r₀ × VEC₀'],B),
 'Projected conceptual geometry, not a CAD model. CG offset exaggerated.')
panel('fan0-steps','Fan 0 cross product: calculate each component',345,
 card(24,73,852,71,'X: 0.068637(−0.509072) − 0.055251(−0.414799) = −0.012023 m',[],B)+card(24,151,852,71,'Y: 0.055251(−0.754180) − 0.043511(−0.509072) = −0.019519 m',[],G)+card(24,229,852,71,'Z: 0.043511(−0.414799) − 0.068637(−0.754180) = +0.033716 m',[],O),
 'Round after calculation. ARM is in metres; multiplying by fan force produces torque.')
panel('fan0-torque','Fan 0 torque components at 0.06 N',302,
 line(450,73,450,246,M,2)+txt(450,263,'0',16,M,700,'middle')+
 ''.join(txt(24,106+i*57,t,19,I,700)+rect(450+min(0,x)*145,86+i*57,abs(x)*145,26,c,c,4)+txt(450+x*145+(11 if x>=0 else -11),106+i*57,f'{x:+.3f} mN·m',17,c,700,'start' if x>=0 else 'end') for i,(t,x,c) in enumerate([('X',-.721,B),('Y',-1.171,G),('Z',2.023,O)])),
 'Sign gives the axis direction; one fan does not produce a pure Z-axis torque.')
bars('torque-capacity','Reported pure-axis torque capacity',[('X: 4 selected fans',3.027,'3.027',B),('Y: 4 selected fans',4.548,'4.548',G),('Z: 4 selected fans',8.190,'8.190',O)],'mN·m',8.190,'Torque in mN·m. Same fan limit; different sums of projected torque arms.')
panel('turn-compare','Torque affects angular acceleration and turn time',300,
 card(24,73,414,177,'X-axis turn',['Torque = 3.027 mN·m','α ≈ 0.2222 rad/s²','90° ideal turn ≈ 5.32 s'],B)+card(462,73,414,177,'Z-axis turn',['Torque = 8.190 mN·m','α ≈ 0.6273 rad/s²','90° ideal turn ≈ 3.16 s'],G),
 'Independent principal-axis, symmetric rest-to-rest turns. Time ∝ 1/√α.')
top_pair('opposite-fans','Reverse both inputs and the cross product keeps its sign',
 ('r × F',line(218,204,334,204,B,4,True)+line(334,204,334,128,R,4,True)+axis_symbol(218,204,True,G,16)+txt(268,226,'r',18,B,700)+txt(346,141,'F',18,R,700)+txt(231,266,'+Z torque',19,G,700,'middle')),
 ('(−r) × (−F)',line(655,204,539,204,B,4,True)+line(539,204,539,272,R,4,True)+axis_symbol(655,204,True,G,16)+txt(596,225,'−r',18,B,700)+txt(551,253,'−F',18,R,700)+txt(690,266,'+Z torque',19,G,700,'middle')),
 'Ideal symmetric lever arms. Nonzero CG means the actual arms are not perfectly opposite.')
panel('contact-slip','Subtract the wall-normal velocity to isolate slip',330,
 rect(87,75,36,218,'#99a9bc','#99a9bc',3)+txt(105,64,'Wall',18,M,700,'middle')+circ(210,239,6,I,I)+line(210,239,348,239,M,3,True)+txt(357,245,'n = +X',18,M,700)+line(210,239,148,115,B,5,True)+line(210,239,148,239,R,3,True)+line(210,239,210,115,G,4,True)+line(148,115,210,115,M,2,False,True)+txt(145,100,'vc',18,B,700)+txt(226,121,'vt',18,G,700)+txt(147,260,'Normal',15,R,700)+card(480,76,394,207,'Vector subtraction',['vc = (−.06, .12, .02) m/s','Normal part = (−.06, 0, 0)','vt = (0, .12, .02) m/s','vt · n = 0'],G),
 'XY projection only. The +0.02 m/s Z component remains in tangential slip.')
panel('shortest-arc','Cross gives the swing axis; dot gives the angle',322,
 bot(227,216,0,25)+line(227,216,359,216,B,4,True)+line(227,216,227,91,G,4,True)+path('M286 216 A59 59 0 0 0 227 157',O,4,True)+axis_symbol(227,216,True,O,15)+txt(366,221,'u = +X',19,B,700)+txt(243,102,'v = +Y',19,G,700)+txt(294,162,'90°',18,O,700)+card(497,76,375,210,'Shortest arc',['u × v = (0, 0, 1)','u · v = 0','Normalize [0, 0, 1, 1]','q ≈ [0, 0, .7071, .7071]'],O),
 'Ordinary non-antiparallel case, both direction vectors normalized.')
panel('mission-map','One small vector library, many mission tasks',365,
 ''.join(card(24+(i%2)*437,74+(i//2)*90,414,77,t,[s],c) for i,(t,s,c) in enumerate([('Position prediction','Scale velocity, then add.',B),('Checkpoint error','Subtract positions, take norm.',B),('Camera alignment','Normalize, dot, acos.',G),('Leg progress','Dot displacement with unit path.',G),('Fan torque','Cross lever arm with force.',O),('Contact slip','Subtract the normal projection.',R)])),
 'Each operation has meaning only when frames, units and input validity are correct.')
panel('mental-model','Six primitive operations and normalization',297,
 card(24,75,270,171,'Move',['Add / subtract','Scale','Norm / unit'],B)+card(315,75,270,171,'Align',['Dot','Projection','Angle via acos'],G)+card(606,75,270,171,'Turn',['Cross','Axis / leverage','Right-hand rule'],O),
 'These operations link mission geometry, fan allocation and physical response.')
chain('next-quaternion','Next: why a 90° turn has four numbers',[('Axis',['(0, 0, 1)','Cross'],B),('Angle',['90°','Dot + acos'],G),('Quaternion',['[0, 0, .7071, .7071]','Half-angle'],O)],'Module 2.4 explains quaternion construction and rotation composition.')
print('Built',len(list(D.glob('*.svg'))),'SVG diagrams.')
