"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-2.2'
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
top_pair('forward-turn','Forward changes; the station axes do not',
 ('Before turning',ax(100,252,0,65,M,'w')+bot(228,185)+line(279,185,375,185,R,4,True)+txt(320,166,'Forward',18,R,700,'middle')),
 ('After +90° yaw',ax(537,252,0,65,M,'w')+bot(669,185,-90)+line(669,135,669,115,R,4,True)+txt(696,141,'Forward',18,R,700)),
 'Top view. Robot forward follows the camera; the world axes stay fixed.')
panel('coordinate-ruler','A frame has an origin and three axis directions',325,
 grid(30,75,384,192)+ax(165,237,0,156,B)+line(165,237,105,287,O,3,True)+txt(78,281,'+Z',17,O,700)+circ(165,237,5,I,I)+txt(178,260,'Origin (0,0,0)',17,I,600)+card(480,82,392,190,'Coordinates require context',['(1, 0, 0): one unit along +X','Axes tell us which direction.','Origin locates points.','Vectors need a frame and units.'],B),
 'Schematic 3D projection. The three axes are mutually perpendicular in space.')
panel('point-vector','A new origin changes position, not a free vector',310,
 line(76,183,827,183,M,2,True)+circ(135,183,6,B,B)+circ(375,183,6,O,O)+circ(735,183,9,G,G)+txt(135,214,'Origin A',18,B,700,'middle')+txt(375,214,'Origin B',18,O,700,'middle')+txt(735,214,'Point P',18,G,700,'middle')+line(135,127,735,127,B,3,True)+txt(435,116,'5 m from A',19,B,700,'middle')+line(375,153,735,153,O,3,True)+txt(555,143,'3 m from B',18,O,700,'middle')+line(150,251,247,251,G,3,True)+txt(260,257,'Velocity 0.1 m/s along +X in either aligned frame',18,G,600),
 'Two fixed origins separated by 2 m. The same point has different coordinates.')
panel('world-frame','The station axes define the destination',340,
 rect(24,69,572,221,'#eaf0f7',L)+grid(46,91,512,160,40)+ax(86,245,0,112,M,'w')+bot(251,194,-30,26)+circ(486,125,23,'#e0f2e7',G)+circ(486,125,6,G,G)+line(287,183,461,135,G,3,True,True)+txt(487,91,'Checkpoint',17,G,700,'middle')+card(618,79,255,213,'World frame',['iss_body','Fixed to the station','Target: (3, 0.5, 1) m','Same destination when','the robot turns.'],B),
 'Top-view sketch only. Example target is a 3D coordinate, not plotted to scale.')
top_pair('body-frame','The body frame rotates with the camera',
 ('Heading 0°',bot(231,202,0,33)+ax(231,202,0,62,B,'b')+txt(231,268,'Body +X points right',18,B,600,'middle')),
 ('Heading 90°',bot(668,202,-90,33)+ax(668,202,90,62,B,'b')+txt(668,268,'Body +X points up',18,B,600,'middle')),
 'The fan geometry remains fixed relative to the body.')
panel('one-arrow-two-rulers','One physical arrow has two coordinate descriptions',340,
 ax(70,252,0,43,M,'w')+ax(228,245,90,95,O,'b')+line(228,245,228,85,B,5,True)+txt(250,96,'Same force',20,B,700)+card(494,78,378,92,'Body components',['(0.05, 0, 0) N'],O)+card(494,184,378,92,'World components',['(0, 0.05, 0) N'],B),
 'Shown at 90° yaw. Arrow magnitude and physical direction have not changed.')
panel('ship-map','Map north is the port side of an east-facing ship',330,
 ax(115,256,0,102,M)+txt(225,258,'East',17,M,700)+txt(115,117,'North',17,M,700,'middle')+
 '<path d="M308 174 L462 174 L510 200 L462 226 L308 226 Z" fill="#dce9fb" stroke="#3569d4" stroke-width="2.5"/>'+txt(310,163,'Stern',17,I)+txt(486,164,'Bow',17,I)+line(407,174,407,90,G,4,True)+txt(427,100,'Port / north',18,G,700)+line(407,226,407,273,O,3,True)+txt(427,279,'Starboard / south',17,O,700)+card(610,75,260,173,'Map instruction',['Go north.','Full ahead → east.','Port → north.'],G),
 'Top view; ship orientation illustrates relative directions, not a ship manoeuvre model.')
chain('three-frames','Three different coordinate systems',[('Gazebo',['Gravity log','(gx, gy, gz)'],O),('ISS/world',['Station axes','(-gy, -gx, -gz)'],G),('Robot/body',['Camera and fans','Current attitude q'],B)],'Gazebo ↔ ISS is a fixed mapping; ISS ↔ body changes with attitude.')
panel('projections','Resolve a unit vector at 30° into X and Y',350,
 ax(110,275,0,200,M)+line(110,275,300.526,165,B,5,True)+line(300.526,165,300.526,275,M,2,False,True)+line(110,165,300.526,165,M,2,False,True)+path('M174 275 A64 64 0 0 0 165.43 243',O,3)+txt(185,259,'30°',18,O,700)+txt(202,299,'cos 30° = 0.866',18,B,600,'middle')+txt(308,212,'sin 30° = 0.5',18,B,600)+card(510,78,362,190,'Same unit length',['Vector: (0.866, 0.5)','√(0.866² + 0.5²) ≈ 1','Components are projections.'],B),
 'XY plane, counterclockwise rotation about +Z.')
top_pair('forty-five','A 45° yaw changes components, not force magnitude',
 ('Body: (0.06, 0.02) N',ax(127,248,0,127,M)+line(127,248,265,202,B,4,True)+line(265,202,265,248,M,2,False,True)+txt(205,275,'0.06 N',17,B,600,'middle')+txt(274,228,'0.02 N',16,B,600)),
 ('World: (0.0283, 0.0566) N',ax(553,248,0,127,M)+line(553,248,618.054,117.892,B,4,True)+line(618.054,117.892,618.054,248,M,2,False,True)+txt(590,275,'0.0283 N',17,B,600,'middle')+txt(630,179,'0.0566 N',16,B,600)),
 'Vectors share the same length scale. Both magnitudes ≈ 0.06325 N.')
panel('inverse-push','World +X becomes body −Y at 90° yaw',315,
 bot(215,175,-90)+ax(65,250,0,45,M,'w')+ax(215,175,90,72,O,'b')+line(252,175,410,175,G,5,True)+txt(330,160,'Wanted world +X',17,G,700,'middle')+card(485,74,386,197,'Inverse rotation',['World F = (0.05, 0, 0) N','Apply yaw −90°.','Body F = (0, −0.05, 0) N','The same physical push.'],G),
 'Top view. A forward body command would instead send the robot along world +Y.')
panel('rotation-axes','A robot can turn about three different axes',300,
 ''.join(rect(24+i*290,70,270,177)+bot(159+i*290,160,0,30)+line(159+i*290-dx,160-dy,159+i*290+dx,160+dy,c,3,True)+path(f'M{124+i*290} 135 A45 45 0 0 1 {193+i*290} 186',c,3,True)+txt(159+i*290,105,t,20,c,700,'middle')+txt(159+i*290,227,d,16,I,400,'middle') for i,(t,c,dx,dy,d) in enumerate([('Roll (X)',B,82,0,'About the nose axis'),('Pitch (Y)',G,40,-40,'About the transverse axis'),('Yaw (Z)',O,0,-46,'About the vertical axis')])),'Axes shown schematically from different projections; signs follow the right-hand rule.')
panel('half-angle','Build a unit quaternion from axis and angle',290,
 card(24,74,250,168,'Rotation axis',['n = (0, 0, 1)','Around +Z'],B)+line(282,155,313,155,M,3,True)+card(322,74,250,168,'Physical angle',['θ = 90°','θ/2 = 45°'],O)+line(580,155,611,155,M,3,True)+card(620,74,256,168,'Quaternion XYZW',['[0, 0, sin 45°, cos 45°]','≈ [0, 0, .7071, .7071]'],G),
 'The quaternion is normalized. The physical turn remains 90°, not 45°.')
chain('quaternion-sandwich','Quaternion rotation is a sandwich product',[('q',['Body → world','rotation'],B),('v',['Pure quaternion','[vx, vy, vz, 0]'],G),('q*',['Conjugate','unit inverse'],O)],'Multiply q ⊗ v ⊗ q* in that order, then return the vector part.')
chain('sandwich-worked','The 90° quaternion multiplication, step by step',[('Input v',['[.05, 0, 0, 0]'],B),('q ⊗ v',['[.05c, .05c, 0, 0]'],O),('× q*',['[0, .1c², 0, 0]'],O),('World',['[0, .05, 0] N'],G)],'c = √2/2. The scalar component of the rotated pure quaternion is 0.')
chain('conjugate-round-trip','The conjugate returns the original vector',[('Body',['(.05, 0, 0) N'],B),('q → world',['(0, .05, 0) N'],G),('q* → body',['(.05, 0, 0) N'],B)],'For a unit quaternion q ⊗ q* = identity. The round trip must preserve vector magnitude.')
panel('frame-cheatsheet','Where do the most important quantities live?',330,
 card(24,74,270,209,'World / ISS',['Position, checkpoints','Linear velocity','Path direction','Gravity push','Target PoseStamped'],G)+card(315,74,270,209,'Robot body',['Force and torque','Fan VEC / POS / ARM','Angular velocity','Relative turn axis'],B)+card(606,74,270,209,'Gazebo',['Raw gravity log','Convert all axes.','Fixed transform M','Not the robot frame'],O),
 'Attitude q is the body-to-world dictionary. Check the detailed table for reference-body quantities.')
top_pair('inertia-frame','Mass distribution stays fixed relative to body axes',
 ('Before yaw',ax(110,259,0,85,M,'w')+bot(241,185)+f'<ellipse cx="241" cy="185" rx="75" ry="64" fill="none" stroke="{B}" stroke-width="3"/>'+ax(241,185,0,48,B,'b')),
 ('After yaw',ax(547,259,0,85,M,'w')+bot(678,185,-90)+f'<ellipse cx="678" cy="185" rx="64" ry="75" fill="none" stroke="{B}" stroke-width="3"/>'+ax(678,185,90,48,B,'b')),
 'Exaggerated inertia ellipse illustrates fixed body principal axes; I_world = R I_body Rᵀ.')
top_pair('angular-trap','Brake the actual angular velocity axis',
 ('Correct: world −Y torque',bot(232,183,-90)+ax(232,190,0,62,M,'w')+line(232,183,232,116,G,4,True)+line(232,183,232,253,B,4,True)+txt(260,132,'ω +Y',16,G,700)+txt(245,270,'τ −Y',17,B,700)),
 ('Wrong: world −X torque',bot(669,183,-90)+ax(669,190,0,62,M,'w')+line(669,183,669,116,G,4,True)+line(669,183,561,183,R,4,True)+txt(696,131,'ω +Y',16,G,700)+txt(555,207,'τ −X',17,R,700)),
 'Arrows represent spin and torque axes, not linear motion; 90° yaw.')
panel('axis-map','Gazebo axes → station axes',305,
 txt(188,84,'Gazebo reading',20,O,700,'middle')+txt(710,84,'ISS direction',20,G,700,'middle')+
 ''.join(rect(60,100+i*53,250,40)+txt(185,126+i*53,a,20,O,700,'middle')+line(310,120+i*53,590,120+i*53,c,3,True)+rect(590,100+i*53,250,40)+txt(715,126+i*53,b,20,G,700,'middle') for i,(a,b,c) in enumerate([('+X','−Y',B),('+Y','−X',G),('+Z','−Z',O)])),
 'Fixed project convention. Vector map (gx, gy, gz) → (−gy, −gx, −gz); multiply by mass for force.')
chain('rotation-reflection','Why swap plus negate is a proper rotation',[('Swap X and Y',['det = −1','Reflection'],O),('Negate 3 axes',['det = −1','Reflection'],O),('Combine both',['det = +1','Proper rotation'],G)],'The combined matrix is orthogonal. Determinants multiply.')
panel('half-turn-axis','The 180° rotation leaves one diagonal axis fixed',342,
 ax(250,196,0,112,M)+line(155,101,345,291,B,4,True)+line(345,291,155,101,B,4,True)+txt(60,87,'Fixed axis',19,B,700)+line(250,196,345,101,O,4,True)+line(250,196,155,291,O,4,True)+txt(363,100,'(1, 1, 0)',17,O,700)+txt(45,283,'(−1, −1, 0)',17,O,700)+card(493,83,380,205,'180° half-turn',['(1, −1, 0) stays fixed.','(1, 1, 0) reverses.','+Z becomes −Z.','Apply twice → identity.'],B),
 'XY projection with the fixed axis running along (1, −1, 0).')
panel('gravity-examples','Four gravity readings, four mapped forces',370,
 ''.join(rect(24+(i%2)*437,72+(i//2)*125,414,110)+txt(41+(i%2)*437,101+(i//2)*125,t,19,O,700)+txt(41+(i%2)*437,129+(i//2)*125,f,19,G,700)+txt(41+(i%2)*437,157+(i//2)*125,d,17,I) for i,(t,f,d) in enumerate([('g = (+.0441, 0, 0)','F = (0, −.142, 0) N','ISS −Y'),('g = (0, −.0408, 0)','F = (+.131, 0, 0) N','ISS +X'),('g = (0, 0, +.0408)','F = (0, 0, −.131) N','ISS −Z / deck push'),('g = (0, 0, −.04)','F = (0, 0, +.129) N','ISS +Z / upward')])),
 'Mass 3.216 kg; scale 1; values rounded to 3 decimal places.')
b=txt(52,76,'Disturbance',17,R,700)+rect(26,61,20,16,R,R,2)+txt(246,76,'Matching axis capacity',17,B,700)+rect(220,61,20,16,B,B,2)
for i,(label,f,cap) in enumerate([('ISS −Y',.1418256,.0996),('ISS +X',.1312128,.181),('ISS −Z',.1312128,.122),('ISS +Z',.12864,.122)]):
 y=104+i*63;b+=txt(24,y+24,label,19,I,700)+rect(205,y,550*f/.181,19,R,R,3)+rect(205,y+23,550*cap/.181,19,B,B,3)+txt(770,y+15,f'{f:.3f} N',16,R,600)+txt(770,y+39,f'{cap:.4f} N',16,B,600)
panel('capacity-compare','Disturbance vs opposing fan capacity',402,b,'Aligned body/world axes only; directional capacity changes with robot attitude.')
panel('log-blindness','An X-only investigation can miss a Z pulse',323,
 rect(24,72,415,200)+txt(40,103,'Incomplete log view',20,R,700)+rect(50,120,365,54,'#fbe9e9','#e5b8b8')+txt(232,154,'gx = 0.0000',23,R,700,'middle')+txt(40,207,'Mistaken conclusion:',17,I,600)+txt(40,236,'“No disturbance”',22,R,700)+rect(461,72,415,200)+txt(478,103,'Full 3-axis log view',20,G,700)+txt(481,145,'gx = 0.0000',18,I)+txt(481,180,'gy = 0.0000',18,I)+rect(479,195,375,54,'#e1f2e7','#b7d9c4')+txt(668,229,'gz = +0.0408',23,G,700,'middle'),
 'Illustrative instantaneous reading from the source pulse values, not a reconstructed log.')
chain('w10-forensics','How the W10 investigation found the missed axis',[('Observe',['Goal leg sinks','and spins'],R),('Convert',['Body commands','→ world'],B),('Inspect',['Read all 3 axes','gz +.0408'],O),('Replay',['Compare web','and offline'],G)],'Convert to one frame for comparison. This is a reasoning workflow, not logged timing.')
panel('deck-clearance','Only 4 mm of nominal skin-to-deck clearance',344,
 rect(25,72,488,230)+rect(44,258,450,24,'#91a0b4','#91a0b4',2)+txt(268,276,'Station deck',17,'#ffffff',700,'middle')+circ(238,179,73,P,B)+circ(238,179,5,I,I)+line(238,179,328,179,M,2,False,True)+line(328,179,328,252,B,3)+txt(340,223,'Radius 0.100 m',16,B,600)+line(147,179,147,258,M,3)+txt(75,163,'Centre height',16,M,700)+txt(76,184,'0.104 m',16,M,700)+line(238,252,238,258,R,3)+card(535,75,340,216,'Clearance calculation',['0.104 m − 0.100 m','= 0.004 m = 4 mm','Unopposed 3 s pulse:','0.1836 m displacement','≈ 46 × nominal clearance'],R),
 'Gap exaggerated for clarity. Unopposed displacement is calculated, not recorded.')
bars('spin-torque','Torque scale in the spin-up illustration',[('Fan Z torque cap',8.19,'8.19',B),('Illustrative 0.5 s spin-up',19.5,'19.5',O)],'mN·m',19.5,'Torque in mN·m. I = 0.013 kg·m², Δω = 0.75 rad/s, assumed Δt = 0.5 s.')
panel('w10-replay','Reported web and offline comparison',295,
 card(24,76,414,165,'Web comparison',['Displacement: ≈0.13 m','Attitude change: ≈60°'],B)+card(462,76,414,165,'Offline replay',['Displacement: ≈0.13 m','Attitude change: ≈61°'],G),
 'Reported source figures. The separate 0.146 m excursion is not assumed to be the same metric.')
panel('wrench-boundaries','One wrench command crosses multiple frame boundaries',460,
 card(30,68,840,64,'World: position, velocity → PD acceleration',[],G)+line(450,132,450,150,M,3,True)+card(30,151,840,64,'World force Fw = MASS × a_cmd',[],G)+line(450,215,450,233,M,3,True)+card(30,234,840,64,'Convert to body: q_rotate(q_conj(q), Fw) → fan allocation',[],B)+line(450,298,450,316,M,3,True)+card(30,317,840,64,'Simulator: q_rotate(q, Fb) → world force + world disturbance',[],G)+txt(450,410,'Navigation feeds the next control update',18,M,700,'middle'),
 'Target frame_id = iss_body; wrench frame_id = body.')
chain('reference-rate','Reference body and current body can differ',[('Reference body',['wr = (.2, 0, 0)','qr: 90° yaw'],B),('World',['q_rotate(qr, wr)','(0, .2, 0)'],G),('Current body',['q_conj(q): 0°','(0, .2, 0)'],O)],'Convert through world to compare reference angular velocity to actual body angular velocity.')
top_pair('mesh-registration','Register model frames using corresponding markers',
 ('Model coordinates',ax(99,255,0,90,M)+rect(176,137,150,99,'#e5edf8',B,2)+circ(190,151,7,O,O)+circ(312,151,7,G,G)+circ(190,222,7,B,B)),
 ('Station coordinates',ax(537,255,0,90,M)+f'<g transform="translate(695 196) rotate(-27)">'+rect(-75,-50,150,99,'#e5edf8',B,2)+circ(-61,-36,7,O,O)+circ(61,-36,7,G,G)+circ(-61,35,7,B,B)+'</g>'),
 'Conceptual marker correspondences, not actual mesh geometry. Fit the transform, do not guess.')
panel('frame-rules','Four checks before combining any vectors',298,
 card(24,72,414,84,'Label the frame',['world, body or Gazebo'],B)+card(462,72,414,84,'Convert at the boundary',['q / q* or fixed M'],G)+card(24,169,414,84,'Check a known case',['90° turn, magnitude, round trip'],O)+card(462,169,414,84,'Inspect every axis',['Synchronize attitude and log data'],R),
 'Never add vectors represented in different coordinate systems.')
panel('mental-model','The station decides where; the body decides how',300,
 card(24,74,274,168,'World',['Checkpoint and path','Linear motion', 'PD reference'],G)+card(313,74,274,168,'Body',['Fan allocation','Torque and spin','Inertia tensor'],B)+card(602,74,274,168,'Gazebo',['Gravity reading','M: swap + negate','Convert to world'],O),
 'q and q* link world/body. Keep the fixed simulator mapping separate.')
panel('next-vector-math','Next: vector products explain torque and alignment',330,
 rect(24,68,415,207)+txt(232,100,'Cross product',20,O,700,'middle')+circ(179,200,9,I,I)+line(179,200,286,200,M,4,True)+line(286,200,286,127,R,4,True)+txt(228,224,'r = 7 cm',17,M,600,'middle')+txt(304,151,'Fan F',17,R,700)+txt(232,258,'Torque: r × F',19,O,700,'middle')+
 rect(462,68,415,207)+txt(669,100,'Dot product',20,G,700,'middle')+line(543,220,800,220,M,3,True)+line(543,220,708,143,B,4,True)+line(708,143,708,220,M,2,False,True)+line(543,220,708,220,G,5,True)+txt(625,248,'Projection',17,G,700,'middle')+txt(690,134,'Camera direction',16,B,600),
 'Module 2.3 will develop these vector operations and tie them to the competition.')
print('Built',len(list(D.glob('*.svg'))),'SVG diagrams.')
