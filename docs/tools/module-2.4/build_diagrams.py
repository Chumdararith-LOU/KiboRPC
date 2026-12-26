"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-2.4'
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
def pair(name,title,a,b,caption=''):
 panel(name,title,260,card(24,73,414,145,a[0],a[1],a[2])+card(462,73,414,145,b[0],b[1],b[2]),caption)
def trio(name,title,items,caption=''):
 panel(name,title,280,''.join(card(24+i*288,73,276,166,t,ls,c) for i,(t,ls,c) in enumerate(items)),caption)
def arrowvec(x,y,deg,n=100,c=B):
 t=math.radians(deg);return line(x,y,x+n*math.cos(t),y-n*math.sin(t),c,5,True)
def angle_arc(x,y,r,a,b,c=O):
 aa,bb=map(math.radians,(a,b));return path(f'M{x+r*math.cos(aa)} {y-r*math.sin(aa)} A{r} {r} 0 {int(abs(b-a)>180)} {int(b<a)} {x+r*math.cos(bb)} {y-r*math.sin(bb)}',c,3,True)
def axisview(x,y,angle,label):
 return bot(x,y,-angle,36)+arrowvec(x,y,angle,93,B)+txt(x,y+73,label,17,I,600,'middle')
panel('position-attitude','Same position does not mean same orientation',310,
 rect(24,70,414,193)+rect(462,70,414,193)+grid(55,85,320,150,30)+grid(490,85,320,150,30)+bot(230,172,0,31)+arrowvec(230,172,0,70,B)+bot(665,172,-90,31)+arrowvec(665,172,90,64,B)+txt(230,253,'Camera +X',17,I,600,'middle')+txt(665,253,'Camera +Y',17,I,600,'middle')+txt(230,94,'Position (1, 2, 3) m',16,I,700,'middle')+txt(665,94,'Position (1, 2, 3) m',16,I,700,'middle'),'Only the attitude changes; position remains fixed.')
trio('representations','Three descriptions of the same Z90 turn',[
 ('Euler angles',['Yaw = 90°','Pitch = roll = 0°','Ordered turns'],O),
 ('Axis–angle',['Axis = (0, 0, 1)','Angle = 90°','One fixed line'],G),
 ('Quaternion',['[0, 0, .707, .707]','XYZW, unit norm','Four numbers'],B)],'All three can represent the same physical orientation.')
panel('rotation-invariants','A proper rotation preserves lengths and angles',335,
 rect(24,72,414,223)+rect(462,72,414,223)+grid(60,85,320,190,30)+grid(490,85,320,190,30)+line(170,245,260,125,B,4,True)+line(170,245,290,335-90,G,4,True)+txt(260,120,'(3, 4)',18,B,700)+line(690,245,570,155,B,4,True)+line(690,245,690,125,G,4,True)+txt(555,145,'(−4, 3)',18,B,700)+txt(230,282,'Before: |v| = 5',18,I,600,'middle')+txt(670,282,'After: |Rv| = 5',18,I,600,'middle'),'The blue vector and green +X axis are both rotated by +90°.')
panel('gimbal-lock','Pitch +90°: yaw and roll share an axis line',355,
 rect(24,70,410,245)+rect(460,70,416,245)+line(225,245,225,116,B,5,True)+line(225,147,225,275,R,5,True)+circ(225,205,36,'#dce9fb',M)+txt(241,120,'World +Z / yaw',17,B,700)+txt(241,277,'Carried roll axis −Z',17,R,700)+angle_arc(225,205,53,20,155,O)+txt(225,99,'Axes aligned',17,I,700,'middle')+card(474,86,388,100,'Case A',['Yaw 30°, pitch 90°, roll 10°'],B)+card(474,200,388,100,'Case B',['Yaw 50°, pitch 90°, roll 30°'],G),'Both have yaw − roll = 20°: one orientation, two coordinate descriptions.')
panel('angle-wrap','179° to −179°: take the short route',326,
 circ(228,188,112,'none',L)+line(228,188,116,186,B,3,True)+line(228,188,116,190,G,3,True)+angle_arc(228,188,100,179,-179,R)+angle_arc(228,188,122,179,181,G)+txt(111,137,'+179°',18,B,700)+txt(111,241,'−179°',18,G,700)+txt(305,188,'0°',18,M)+card(465,84,410,91,'Naive interpolation',['Through 0°: −358°'],R)+card(465,185,410,97,'Shortest interpolation',['Cross ±180°: +2°'],G),'The ends are intentionally only two degrees apart on the circle.')
panel('axis-angle','Axis direction + angle amount',325,
 circ(240,185,100,'#dce9fb',B)+line(240,300,240,74,R,4,True)+path('M143 171 C143 124 337 124 337 171 C337 215 143 215 143 171',O,3,True)+txt(255,91,'+Z / axis',19,R,700)+txt(240,233,'Turn θ',22,O,700,'middle')+card(460,86,416,180,'Normalize the axis',['Raw axis (0, 0, 5)','Length = 5','Unit axis (0, 0, 1)','Choose θ = 90°'],B),'Right-hand rule: positive Z rotates +X toward +Y.')
panel('quaternion-recipe','From the axis and angle to XYZW',320,
 card(24,72,412,130,'Vector part',['û sin(θ/2)','(0, 0, 1) × sin45°'],B)+card(462,72,414,130,'Scalar part',['cos(θ/2)','cos45° = √2/2'],G)+line(230,207,345,233,B,3,True)+line(666,207,555,233,G,3,True)+rect(285,235,330,40,'#dce9fb',B,8)+txt(450,262,'[0, 0, .7071, .7071]',22,B,700,'middle'),'The physical angle is 90°; the sine and cosine use 45°.')
panel('unit-quaternion','One constraint leaves three degrees of freedom',265,
 ''.join(rect(24+i*218,78,196,73,'#e6eefb' if i<3 else '#e3f1e8',B if i<3 else G,8)+txt(122+i*218,110,t,22,B if i<3 else G,700,'middle')+txt(122+i*218,138,v,17,I,400,'middle') for i,(t,v) in enumerate([('x','0'),('y','0'),('z','0.7071'),('w','0.7071')]))+txt(450,202,'x² + y² + z² + w² = 1',30,I,700,'middle'),'Example: Z90; rounded values shown. Exact squared sum = 1.')
panel('double-cover','Continuous Z turn: 360° flips sign, 720° returns',350,
 circ(250,200,110,'none',L)+angle_arc(250,200,110,0,179,B)+angle_arc(250,200,110,180,359,G)+circ(360,200,7,B,B)+circ(250,90,7,O,O)+circ(140,200,7,R,R)+circ(250,310,7,O,O)+txt(370,190,'0° / 720°',16,B,700)+txt(250,78,'180°',16,O,700,'middle')+txt(125,190,'360°',16,R,700,'end')+txt(265,310,'540°',16,O,700)+card(496,85,379,200,'Same attitude',['q at 0°: [0,0,0,1]','q at 360°: [0,0,0,−1]','q at 720°: [0,0,0,1]','q and −q are equivalent.'],B),'Circle is the (w,z) slice of S³; physical turn is twice its angular progress.')
panel('normalization','Normalize to bring the quaternion back to unit length',315,
 circ(220,180,90,'none',L)+line(220,180,285,115,B,3,True)+line(220,180,310,90,R,3,True)+circ(285,115,7,B,B)+circ(310,90,7,R,R)+txt(320,91,'Norm > 1',17,R,700)+txt(280,145,'Unit',17,B,700)+card(470,86,405,181,'Example: norm 1.02',['Divide all entries by 1.02','Before sandwich: scale 1.0404','After normalize: scale 1.0000'],G),'Illustrative 2D slice; real unit quaternion sphere is four-dimensional ambient space.')
panel('hamilton-product','Hamilton product uses dot and cross products',295,
 card(24,75,414,171,'Vector part',['wₐ b + wᵦ a + a × b','3 vector components','Cross gives order sensitivity.'],B)+card(462,75,414,171,'Scalar part',['wₐ wᵦ − a · b','One scalar component','Dot is symmetric.'],G),'All components refer to quaternion vector/scalar parts, not position.')
panel('two-turns','Two Z90 turns make Z180',270,
 axisview(150,155,0,'Start +X')+axisview(450,155,90,'After first: +Y')+axisview(750,155,180,'After second: −X')+line(255,150,350,150,M,3,True)+line(550,150,625,150,M,3,True),'[0,0,s,c] ⊗ [0,0,s,c] = [0,0,1,0].')
panel('composition-order','Same factors, different order, different output',320,
 card(24,74,414,196,'X90 then Z90',['Start +Y → +Z → +Z','qz ⊗ qx','[.5, .5, .5, .5]','Angle 120°'],B)+card(462,74,414,196,'Z90 then X90',['Start +Y → −X → −X','qx ⊗ qz','[.5, −.5, .5, .5]','Angle 120°'],O),'The two composite orientations have a shortest angular distance of 120°.')
chain('inverse','Conjugate undoes a unit rotation',[('Body +X',['(1, 0, 0)'],B),('Apply q',['Z90'],O),('World +Y',['(0, 1, 0)'],G),('Apply q*',['Z−90'],O),('Body +X',['(1, 0, 0)'],B)],'For nonunit q, inverse is q* / ‖q‖².')
chain('sandwich-flow','The complete quaternion sandwich',[('Embed',['(vx,vy,vz,0)'],B),('Left product',['q ⊗ ṽ'],O),('Right product',['(q ⊗ ṽ) ⊗ q*'],G),('Extract',['(x,y,z)'],B)],'The scalar of the final pure-vector quaternion cancels.')
panel('sandwich-worked','A single product is not a full vector rotation',320,
 rect(24,75,268,190)+rect(316,75,268,190)+rect(608,75,268,190)+arrowvec(129,181,0,91,B)+arrowvec(422,181,45,89,O)+arrowvec(742,181,90,82,G)+txt(158,101,'Input',19,B,700,'middle')+txt(450,101,'Left only',19,O,700,'middle')+txt(742,101,'Sandwich',19,G,700,'middle')+txt(158,246,'[1,0,0,0]',19,I,600,'middle')+txt(450,246,'[c,s,0,0]',19,I,600,'middle')+txt(742,246,'[0,1,0,0]',19,I,600,'middle'),'The middle vector part is at 45°; the completed rotation is 90°.')
panel('rodrigues','Rodrigues: parallel component stays, perpendicular turns',325,
 circ(240,181,105,'none',L)+line(240,181,337,181,M,3,True)+line(240,181,309,112,G,4,True)+angle_arc(240,181,55,0,45,O)+txt(344,184,'v⊥',17,M,700)+txt(315,109,'v′⊥',17,G,700)+axis_symbol(240,181,True,R,12)+txt(255,263,'Axis û out of plane',17,R,700)+card(448,75,428,199,'Three terms',['v cosθ','(û × v) sinθ','û(û · v)(1 − cosθ)','Double-angle identities'],B),'Plane perpendicular to the rotation axis, example θ = 45°.')
pair('left-right','Incremental turn about body X or world X',('Right: q0 ⊗ qx',['Initial nose world +Y','Roll about own nose','Final nose world +Y'],G),('Left: qx ⊗ q0',['Initial nose world +Y','Turn about fixed world +X','Final nose world +Z'],B),'q0 is Z90; increment is X90. The side of multiplication selects the frame.')
panel('attitude-distance','Quaternion arc angle is half the physical attitude distance',315,
 circ(210,200,100,'none',L)+line(210,200,310,200,B,3,True)+line(210,200,281,129,G,3,True)+angle_arc(210,200,66,0,45,O)+txt(321,203,'a',20,B,700)+txt(289,125,'b',20,G,700)+txt(265,177,'45°',18,O,700)+card(454,76,420,181,'Z90 from identity',['Dot = √2/2','4D angle = 45°','Physical angle = 2 × 45°','Result = 90°'],B),'Take absolute dot to identify q and −q.')
panel('rotation-vector','Rotation vector = axis × shortest angle',282,
 line(135,207,135,82,B,5,True)+txt(149,88,'+Z',20,B,700)+txt(149,169,'1.5708 rad',18,B,700)+line(410,123,410,215,R,5,True)+txt(425,215,'−Z',20,R,700)+txt(425,170,'0.1745 rad',18,R,700)+card(610,80,265,151,'Z350°',['Shortest turn −10°','Vector (0,0,−.1745)'],O),'Arrow directions meaningful; lengths illustrative (not mutually to scale).')
chain('controller-error','From current/reference attitude to body torque',[('Current q',['Body → world'],B),('Relative dq',['q* ⊗ qr'],O),('rotvec',['Axis × radians'],G),('Controller',['Torque request'],B)],'Use body angular error and rate feedback; actual allocation imposes limits.')
panel('arc-chord','Interpolate on the arc, not along the chord',330,
 circ(270,185,110,'none',L)+line(270,185,380,185,M,2)+line(270,185,279.59,75.42,M,2)+line(380,185,279.59,75.42,R,3)+angle_arc(270,185,110,0,85,B)+circ(380,185,7,G,G)+circ(279.59,75.42,7,G,G)+txt(391,191,'a',20,G,700)+txt(291,81,'b',20,G,700)+txt(317,108,'Chord',18,R,700)+txt(389,133,'Arc',18,B,700)+card(506,86,368,179,'Nlerp / Slerp',['Nlerp projects chord','back to the sphere.','Slerp uses equal arc steps.'],B),'2D great-circle plane through a and b in quaternion space.')
panel('slerp-derivation','Decompose b into components along a and p',326,
 line(210,238,396,238,B,4,True)+line(210,238,210,79,G,4,True)+line(210,238,330,118,O,4,True)+line(330,118,330,238,L,2,False,True)+line(330,118,210,118,L,2,False,True)+angle_arc(210,238,52,0,45,O)+txt(403,246,'a',20,B,700)+txt(192,87,'p',20,G,700)+txt(341,112,'b',20,O,700)+txt(268,261,'cos Θ',17,B,700,'middle')+txt(153,183,'sin Θ',17,G,700)+card(482,78,392,194,'Great-circle point',['b = a cosΘ + p sinΘ','p ⟂ a, both unit','q(f) = a cos(fΘ)','       + p sin(fΘ)'],B),'The physical attitude angle from a is 2fΘ.')
pair('slerp-fallback','Near-parallel guard prevents tiny denominator',('General arc',['d ≤ 0.9995','Use spherical sine weights','Exact constant arc progress'],B),('Tiny arc',['d > 0.9995','Use normalized linear blend','Approximate arc progress'],G),'At the switch, the physical angle is about 3.624°.')
def nangle(f):return math.degrees(2*math.atan2(f*math.sin(math.radians(85)),1-f+f*math.cos(math.radians(85))))
def chart():
 x,y,w,h=105,283,710,194
 b=''
 for i in range(5):
  X=x+i*w/4;b+=line(X,y-h,X,y,L,1)+txt(X,y+22,str(i/4),15,M,400,'middle')
 for a in [0,42.5,85,127.5,170]:
  Y=y-h*a/170;b+=line(x,Y,x+w,Y,L,1)+txt(x-12,Y+5,str(a)+'°',14,M,400,'end')
 for fn,c in [(lambda f:170*f,B),(nangle,O)]:
  pts=[(x+w*i/100,y-h*fn(i/100)/170) for i in range(101)]
  b+=path('M'+' L'.join(f'{X:.2f} {Y:.2f}' for X,Y in pts),c,4)
 b+=txt(160,75,'Slerp',16,B,700)+txt(250,75,'Nlerp',16,O,700)
 panel('slerp-progress','170° turn: angle versus interpolation fraction',340,b,'Blue: constant angle progress. Orange: slow ends, fast middle.')
chart()
bars('slerp-speed','Per-second nlerp angular progress, 4-second 170° turn',[
 ('0 to 1 s',nangle(.25),'35.77°',O),('1 to 2 s',85-nangle(.25),'49.23°',O),('2 to 3 s',nangle(.75)-85,'49.23°',O),('3 to 4 s',170-nangle(.75),'35.77°',O),('Slerp: every second',42.5,'42.50°',B)],'°',50,'For f = t/4. Nlerp angular progress is greatest in the middle.')
panel('shortest-arc','Build a shortest turn from two directions',315,
 line(220,238,350,238,B,4,True)+line(220,238,220,108,G,4,True)+angle_arc(220,238,63,0,90,O)+axis_symbol(220,238,True,R,12)+txt(358,242,'u = +X',18,B,700)+txt(230,108,'v = +Y',18,G,700)+txt(250,194,'90°',18,O,700)+card(487,77,388,203,'Cross and dot',['u × v = (0,0,1)','1 + u·v = 1','Raw [0,0,1,1]','Normalize → Z90'],B),'Cross supplies the turn axis; dot supplies angle information.')
pair('arc-opposite','Shortest-arc edge cases',('Same direction',['u = v','Cross = 0, dot = +1','Returns identity'],G),('Opposite directions',['u = −v','Cross = 0, dot = −1','Choose perpendicular axis'],O),'Zero-length input directions are invalid; normalize valid input directions first.')
panel('aim-roll','Aim and roll measure different things',332,
 rect(24,70,414,214)+rect(462,70,414,214)+rect(115,101,230,145,'#e6edf5',M,7)+line(230,125,230,222,L,2)+line(145,173,315,173,L,2)+rect(205,148,50,50,'#dce9fb',B,4)+rect(553,101,230,145,'#e6edf5',M,7)+line(668,125,668,222,L,2)+line(583,173,753,173,L,2)+f'<g transform="rotate(30 668 173)">{rect(643,148,50,50,"#dce9fb",R,4)}</g>'+txt(230,270,'Centred and level',18,G,700,'middle')+txt(668,270,'Centred but tilted',18,R,700,'middle'),'Conceptual camera images, not actual Kibo camera frames.')
panel('twist-projection','Project the quaternion vector part onto the chosen axis',310,
 line(220,235,387,235,M,3,True)+line(220,235,328,110,B,4,True)+line(328,110,328,235,L,2,False,True)+line(220,235,328,235,G,5,True)+txt(388,245,'â',20,M,700)+txt(334,104,'v_q',19,B,700)+txt(266,260,'v_q · â',18,G,700)+card(474,76,402,183,'Twist formula',['2 atan2(v_q · â, w_q)','Unit axis and unit q','Canonical sign w ≥ 0'],B),'If both projection and scalar are zero, twist is undefined.')
trio('twist-example','View −Y: twist survives a perpendicular swing',[
 ('Roll 30°',['Projection .258819','Scalar .965926','Twist 30°'],B),
 ('Swing 40°',['Projection 0','Scalar .939693','Twist 0°'],O),
 ('Swing ⊗ roll',['Projection .243210','Scalar .907673','Twist 30°'],G)],'The projection and scalar are scaled by the same cos20° factor.')
panel('roll-wrap','350° difference means −10° after wrapping',280,
 rect(24,75,414,160)+rect(462,75,414,160)+txt(230,110,'Unwrapped',21,R,700,'middle')+txt(230,155,'175° − (−175°)',22,I,700,'middle')+txt(230,205,'350°',32,R,700,'middle')+txt(668,110,'Wrapped',21,G,700,'middle')+txt(668,155,'(350 + 180) mod 360 − 180',18,I,600,'middle')+txt(668,205,'−10° → |10°|',30,G,700,'middle'),'Compute both twists about the same chosen view axis.')
panel('numerical-guards','Four common failures and their guards',325,
 card(24,72,414,105,'Double cover',['Flip sign or take absolute dot.'],B)+card(462,72,414,105,'Norm drift',['Normalize; handle invalid zero.'],G)+card(24,191,414,105,'acos precision',['Clamp the domain; set tolerance.'],O)+card(462,191,414,105,'Nearly parallel',['Nlerp avoids tiny sine divisor.'],R),'Also handle opposite directions and degenerate twist explicitly.')
panel('precision','Floating-point error is not physical aiming error',275,
 card(24,73,414,155,'Dot roundoff',['d ≈ 1 − 10⁻¹⁶','acos(d) ≈ 1.4 × 10⁻⁸ rad','Physical angle ≈ 1.6 × 10⁻⁶°'],O)+card(462,73,414,155,'Reported test tolerance',['Centering < 0.0001°','Roll < 0.0001°','Do not compare floats to zero.'],B),'Near d = 1, acos is sensitive; near d = 0, it is well conditioned.')
panel('code-map','Quaternion operations across the project',347,
 card(24,73,414,114,'geometry.py',['Construct • multiply • normalize','rotate • distance • twist • Slerp'],B)+card(462,73,414,114,'planner / fanctl.Leg',['Relative axis + angle','Reference attitude profile'],G)+card(24,202,414,114,'fanctl.wrench / ib2sim',['Body rotation vector','Integrate angular rate'],O)+card(462,202,414,114,'scorer / fanmode',['Centering and roll','Tracking error / abort'],R),'Conceptual grouping of functions named in the source lesson.')
chain('leg-reference','Build the rotational reference through a leg',[('q0, q1',['Start / end'],B),('dq',['q0* ⊗ q1'],O),('Axis + angle',['Shortest sign'],G),('Profile th(t)',['Acceleration / brake'],O),('q(t)',['q0 ⊗ increment'],B)],'The increment is expressed in the initial body frame.')
chain('angular-update','Integrate body angular velocity for one time step',[('ω body',['0,0,.2 rad/s'],B),('Δt',['0.1 s'],O),('θ = |ω|Δt',['0.02 rad'],G),('dq',['Z 1.1459°'],O),('q ← q ⊗ dq',['Normalize'],B)],'Right multiply because angular velocity is in current body axes.')
panel('judge-count','Correction: 6,480 poses — not 43,000+',333,
 ''.join(rect(24+i*216,73,204,90,'#e6eefb',B,8)+txt(126+i*216,105,t,19,I,700,'middle')+txt(126+i*216,143,str(n),28,B,700,'middle') for i,(t,n) in enumerate([('Easy',6),('Normal',8),('Hard',10),('Very hard',12)]))+txt(450,207,'(6 + 8 + 10 + 12) × 3 cycles = 108',24,I,700,'middle')+rect(200,229,500,56,'#e3f1e8',G,8)+txt(450,266,'108 × 60 = 6,480 poses',28,G,700,'middle'),'Source lesson correction based on 12 courses and 60 poses per checkpoint.')
panel('judge-sampling','Two randomized pose populations',288,
 rect(24,82,680,60,'#dce9fb',B,6)+rect(704,82,170,60,'#f4e5cf',O,6)+txt(364,120,'80% near-target (expected)',21,B,700,'middle')+txt(789,119,'20%',20,O,700,'middle')+card(24,158,414,91,'Near target',['World perturbation up to 45°'],B)+card(462,158,414,91,'Fully random',['4 Gaussian values, normalize'],O),'Probabilities, not exact realized sample counts.')
panel('judge-evidence','One pose, two implementations, two checks',332,
 rect(24,74,180,65)+txt(114,114,'Position + q',18,B,700,'middle')+line(206,96,274,96,M,3,True)+line(206,127,274,180,M,3,True)+card(280,67,302,88,'Local scorer',['Evaluate pose'],B)+card(280,166,302,87,'Actual judge.py',['ROS stubbed'],G)+line(586,111,635,111,M,3,True)+line(586,211,635,211,M,3,True)+card(638,73,238,181,'Compare',['Level mismatch = 0','Max diff < 1e−6','Reported sample result'],O),'The source reports agreement; this documentation did not rerun the project test.')
panel('next-module','Re-aim from actual position, then correct twist',320,
 circ(220,215,28,P,B)+circ(220,130,24,'none',M)+circ(710,130,17,'#e3f1e8',G)+line(244,130,690,130,M,2,True,True)+line(244,208,690,133,B,4,True)+txt(120,120,'Nominal',18,M,700)+txt(100,255,'Actual position',17,B,700)+txt(710,102,'Marker',18,G,700,'middle')+txt(430,210,'Actual view line',18,B,700)+angle_arc(220,215,62,0,10,O)+txt(525,270,'Swing to view; twist about view.',19,G,700,'middle'),'Conceptual view from above. Actual 3D twist correction is about the new line of sight.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs')
