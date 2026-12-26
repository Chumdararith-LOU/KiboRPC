"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-2.1'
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
panel('translation-rotation','Two different kinds of motion',300,
 rect(24,69,415,180)+rect(461,69,415,180)+txt(232,99,'Translation',21,B,700,'middle')+txt(668,99,'Rotation',21,O,700,'middle')+bot(104,160)+bot(350,160)+line(155,160,295,160,B,4,True)+bot(668,162,-90)+path('M618 174 A53 53 0 0 1 690 113',O,4,True)+txt(232,227,'Centre changes position',17,I,400,'middle')+txt(668,227,'Facing direction changes',17,I,400,'middle'),'Simplified top-down views; both motions can occur together.')
panel('mass-weight','Mass stays the same in orbital free fall',320,
 rect(24,70,415,202)+rect(461,70,415,202)+txt(231,100,'Standing on Earth',21,I,700,'middle')+txt(669,100,'Inside the orbiting ISS',21,I,700,'middle')+bot(231,165)+bot(669,165)+line(231,203,231,244,R,4,True)+line(669,203,669,244,M,2,True,True)+txt(250,238,'31.55 N Earth weight',16,R,600)+txt(669,120,'3.216 kg',19,B,700,'middle')+txt(231,120,'3.216 kg',19,B,700,'middle')+txt(690,224,'Shared free fall',17,M,600),'Near weightlessness does not remove mass or Earth gravity.')
panel('coast-brake','Fans off is not the same as braking',325,
 txt(25,92,'Fans off: ideal coasting',20,I,700)+bot(235,132,0,25)+bot(440,132,0,25)+bot(645,132,0,25)+line(269,132,311,132,B,4,True)+line(474,132,516,132,B,4,True)+line(679,132,721,132,B,4,True)+txt(794,138,'same speed',17,B,600,'middle')+
 line(26,183,875,183,L,1)+txt(25,215,'Opposing thrust: slowing to a stop',20,I,700)+bot(235,258,0,25)+bot(440,258,0,25)+bot(545,258,0,25)+line(269,258,318,258,B,4,True)+line(474,258,493,258,B,4,True)+line(200,258,156,258,R,4,True)+line(405,258,361,258,R,4,True)+txt(660,254,'Stopped',18,G,700)+txt(660,276,'Velocity = 0',16,M),'Blue: velocity. Red: opposing thrust. Equal time intervals shown schematically.')
bars('force-scale','How small are the fan forces?', [('One fan',.06,'0.06 N',B),('Best net push',.181,'0.181 N',G),('8 fans (scalar sum)',.48,'0.48 N',O)],'N',.48,'Earth-weight equivalents: 6.1 g, 18.5 g and 48.9 g respectively.')
panel('fan-vector','One diagonal force, three components',365,
 circ(195,264,5,I,I)+line(195,264,505,264,B,3,True)+line(195,264,82,310,G,3,True)+line(195,264,195,75,O,3,True)+line(195,264,430,115,R,5,True)+line(430,115,430,250,M,2,False,True)+line(430,250,505,217,M,2,False,True)+txt(507,269,'+X',20,B,700)+txt(66,330,'+Y',20,G,700)+txt(172,72,'+Z',20,O,700)+txt(312,138,'0.06 N',20,R,700)+rect(565,76,310,237)+txt(585,112,'Vector components',20,I,700)+txt(585,153,'X = 0.04525 N',20,B,600)+txt(585,194,'Y = 0.02489 N',20,G,600)+txt(585,235,'Z = 0.03054 N',20,O,600)+txt(585,280,'Magnitude = 0.06 N',18,I,700),'Projected sketch, not to scale. Components are perpendicular in three dimensions.')
panel('fan-cancellation','Four fans combine into a pure +X force',320,
 rect(25,69,410,200)+rect(465,69,410,200)+txt(230,102,'Component cancellation',20,I,700,'middle')+txt(670,102,'Net translation',20,I,700,'middle')+
 line(112,207,201,134,B,4,True)+line(112,134,201,207,B,4,True)+line(249,207,338,134,G,4,True)+line(249,134,338,207,G,4,True)+txt(230,247,'Y and Z cancel in symmetric pairs',16,M,400,'middle')+bot(570,170)+line(620,170,803,170,B,6,True)+txt(710,147,'4 × 0.06 × a',19,B,700,'middle')+txt(670,247,'0.181 N along +X',22,B,700,'middle'),'Conceptual projection of four vectors; see component-sign table for the full 3D sum.')
bars('acceleration-compare','Same mass, different acceleration', [('Nose X',.05628,'0.0563',B),('Z',.03794,'0.0379',G),('Y',.03097,'0.0310',G),('Weak diagonal',.02208,'0.0221',O)],'m/s²',.05628,'Acceleration in m/s² at full translational cap; m = 3.216 kg.')
panel('accel-brake-graph','Acceleration and braking are mirror images',340,
 line(92,270,835,270,I,2,True)+line(92,270,92,72,I,2,True)+txt(103,69,'Speed (m/s)',17,M)+txt(800,298,'Time',18,M)+line(92,94,835,94,L,1,False,True)+txt(80,100,'0.25',16,M,400,'end')+txt(80,276,'0',16,M,400,'end')+
 '<path d="M110 270L432 94L432 270Z" fill="#dce9fb"/><path d="M432 270L432 94L754 270Z" fill="#f8e8d2"/>'+line(110,270,432,94,B,4)+line(432,94,754,270,O,4)+txt(270,206,'Accelerate',18,B,700,'middle')+txt(597,206,'Brake',18,O,700,'middle')+txt(432,291,'4.44 s',16,I,400,'middle')+txt(754,291,'8.88 s',16,I,400,'middle')+txt(111,291,'0 s',16,I,400,'middle'),'Nose acceleration from rest to 0.25 m/s and immediate braking; equal triangular areas.')
# parabola from actual equation
b=line(90,270,840,270,I,2,True)+line(90,270,90,64,I,2,True)+txt(105,65,'Distance (m)',16,M)+txt(837,303,'Speed (m/s)',16,M,400,'end')
for yy in [0,.5,1,1.5]:
 y=270-yy/1.5*184;b+=line(90,y,820,y,L,1)+txt(79,y+5,f'{yy:g}',15,M,400,'end')
for v in [0,.1,.2,.3,.4]:b+=txt(90+v/.4*730,291,f'{v:.1f}',15,M,400,'middle')
pts=[(90+v/.4*730,270-(v*v/(2*.05628))/1.5*184) for v in [i*.004 for i in range(101)]]
b+=path('M'+' L'.join(f'{x:.2f} {y:.2f}' for x,y in pts),B,4)
for v in [.1,.2,.25,.4]:
 x=90+v/.4*730;y=270-(v*v/(2*.05628))/1.5*184;b+=circ(x,y,5,B,B)+txt(x-9,y-12,f'{v*v/(2*.05628):.3f}',15,B,600,'end')
panel('speed-squared','Stopping distance grows with speed squared',340,b,'Ideal nose braking, a = 0.05628 m/s². The speed values are illustrative.')
panel('door-torque','Same push, different turning effect',310,
 rect(24,70,416,190)+rect(460,70,416,190)+txt(232,98,'Near the hinge',20,I,700,'middle')+txt(668,98,'Far from the hinge',20,I,700,'middle')+
 rect(70,142,315,24,'#dce9fb',B,3)+circ(82,154,9,I,I)+line(129,208,129,172,R,4,True)+line(84,190,128,190,M,2)+txt(106,232,'Small r',17,M,600,'middle')+
 rect(506,142,315,24,'#dce9fb',B,3)+circ(518,154,9,I,I)+line(792,208,792,172,R,4,True)+line(520,190,790,190,M,2)+txt(656,232,'Large r → larger torque',17,G,600,'middle'),'Top view of a door; perpendicular forces are equal.')
panel('inertia-distribution','Same mass, four times the inertia',300,
 rect(24,70,416,181)+rect(460,70,416,181)+txt(232,101,'Masses 5 cm from axis',19,I,700,'middle')+txt(668,101,'Masses 10 cm from axis',19,I,700,'middle')+
 line(173,164,291,164,M,7)+circ(173,164,25,P,B)+circ(291,164,25,P,B)+circ(232,164,6,I,I)+line(550,164,786,164,M,7)+circ(550,164,25,P,B)+circ(786,164,25,P,B)+circ(668,164,6,I,I)+txt(232,224,'I = 0.0025 kg·m²',19,B,700,'middle')+txt(668,224,'I = 0.0100 kg·m²',19,O,700,'middle'),'Two 0.5 kg point masses, negligible bar mass, rotation axis through the centre.')
bars('turn-times','Ideal time to turn 90° and stop',[('X full',5.32,'5.32 s',O),('Y full',4.40,'4.40 s',G),('Z full',3.16,'3.16 s',B),('Z at 35%',5.35,'5.35 s',O),('Z at 80%',3.54,'3.54 s',B)],'s',5.35,'Rest-to-rest triangular profiles, independent single-axis turn.')
panel('centre-of-mass','Torque is measured about the centre of mass',345,
 circ(255,175,102,'#eaf1fc',B)+circ(255,175,6,M,M)+circ(276,159,6,R,R)+line(255,175,276,159,R,2)+line(276,159,349,110,M,3,True)+line(349,110,421,170,B,4,True)+txt(135,300,'Geometric centre (grey)',17,M)+txt(270,225,'CG (red)',17,R,600)+txt(333,95,'Fan position',17,I)+rect(495,72,380,219)+txt(515,110,'CG offset, exaggerated',20,I,700)+txt(515,151,'X = 1.489 mm',18,I)+txt(515,181,'Y = 1.363 mm',18,I)+txt(515,211,'Z = 0.249 mm',18,I)+txt(515,255,'Vector magnitude ≈ 2.03 mm',18,R,600),'Sketch exaggerates CG displacement; r = POS − CG.')
bars('disturbance-budget','A disturbance can overpower weak braking',[('Airflow (up to)',.027,'0.027 N',G),('Weak fan capacity',.071,'0.071 N',B),('Gravity pulse (approx. max)',.14,'0.14 N',R),('Nose fan capacity',.181,'0.181 N',B)],'N',.181,'Magnitude comparison only: actual net force depends on direction and time.')
panel('w11-phases','The stop is only part of the time loss',365,
 rect(26,70,848,42,'#e8eef5','#d6dfe8')+txt(450,98,'Station wall',18,M,700,'middle')+bot(147,185,0,24)+bot(485,161,0,24)+path('M171 185 Q325 125 460 161',R,4,True)+path('M510 161 Q654 166 661 255',O,4,True)+circ(661,260,11,G,G)+circ(661,260,34,'none',G)+path('M147 210 V260 H625',G,3,False,True)+txt(250,132,'Disturbance / excursion',18,R,700)+txt(525,222,'Brake, then return',18,O,700,'middle')+txt(661,316,'Goal',20,G,700,'middle')+txt(280,283,'Intended path',17,G,600),'Conceptual path only. It is not a reconstructed W11 trajectory; phases not to scale.')
panel('sensor-bias','Learn the offset when true motion is zero',300,
 rect(24,70,415,180)+rect(461,70,415,180)+txt(231,101,'Docked and still',20,I,700,'middle')+bot(158,161)+rect(94,196,127,13,'#8c9aaa','#8c9aaa',3)+txt(263,149,'True v ≈ 0',18,G,700)+txt(263,176,'Reading ≠ 0',18,R,700)+txt(231,232,'Average readings to estimate bias',16,M,500,'middle')+txt(669,101,'While flying',20,I,700,'middle')+txt(669,151,'Measured velocity',18,I,600,'middle')+txt(669,180,'− estimated bias',18,O,600,'middle')+line(556,191,782,191,M,2)+txt(669,225,'Corrected velocity estimate',18,G,700,'middle'),'The bias estimate helps but does not remove every measurement error.')
panel('complete-model','Four physical constraints the planner must respect',295,
 ''.join(rect(25+(i%2)*438,70+(i//2)*92,412,80)+txt(40+(i%2)*438,101+(i//2)*92,t,19,c,700)+txt(40+(i%2)*438,130+(i//2)*92,sub,16,I) for i,(t,sub,c) in enumerate([('Limited thrust','Acceleration and braking take time.',B),('Direction-dependent muscles','Body orientation changes capability.',O),('Delayed estimates','Predict position and account for bias.',G),('Disturbances','Leave margin for forces and torque.',R)])),'A feasible trajectory respects the physical model, not just the coordinates.')
print('Generated supplemental diagrams.')
