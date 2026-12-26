"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-2.6'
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
def label(x,y,s,c=I):return txt(x,y,s,17,c,600,'middle')
def boxrow(x,y,w,h,s,c=B):return rect(x,y,w,h,'white',c,7)+txt(x+w/2,y+h/2+7,s,18,c,700,'middle')
def tab(name,title,headers,rows,widths,caption=''):
 h=111+len(rows)*55+53;x0=24;y0=70;body='';x=x0
 for t,w in zip(headers,widths):
  body+=rect(x,y0,w-3,42,'#e6edf5','#d6dfe8',5)+txt(x+w/2,y0+27,t,16,I,700,'middle');x+=w
 for i,row in enumerate(rows):
  x=x0;y=y0+49+55*i
  for j,(v,w) in enumerate(zip(row,widths)):
   c=I
   if str(v) in ('Lv3','0°','PASS','0.000°'):c=G
   if str(v) in ('Lv2','FAIL'):c=R
   body+=rect(x,y,w-3,48,'#fff',L,5)+txt(x+w/2,y+30,v,17,c,600 if j==0 or c!=I else 400,'middle');x+=w
 panel(name,title,h,body,caption)
def target(x,y):
 return rect(x-17,y-17,34,34,'#e3f1e8',G,3)+line(x-9,y,x+9,y,G,2)+line(x,y-9,x,y+9,G,2)
def camera_frame(x,y,w,h,offset=0,roll=0):
 cx=x+w/2;cy=y+h/2;mx=cx+offset
 return rect(x,y,w,h,'#e6edf5',M,8)+line(cx,y+14,cx,y+h-14,L,1)+line(x+14,cy,x+w-14,cy,L,1)+f'<g transform="rotate({roll} {mx} {cy})">'+rect(mx-30,cy-25,60,50,P,B,4)+line(mx-20,cy,mx+20,cy,B,3)+'</g>'+circ(cx,cy,3,'#fff',M)
def pipeline(name,title,items,caption=''):
 n=len(items);w=830/n-15;body=''
 for i,(t,ls,c) in enumerate(items):
  x=33+i*830/n;body+=rect(x,76,w,123)+txt(x+w/2,104,t,17,c,700,'middle')
  for j,l in enumerate(ls):body+=txt(x+w/2,135+j*22,l,15,I,400,'middle')
  if i<n-1:body+=line(x+w+1,136,x+w+13,136,M,2,True)
 panel(name,title,244,body,caption)
# Actual geometry and comparison diagrams; all values are drawn from the authored lesson.
def plot(name,title,series,xmax,ymin,ymax,xlabel,ylabel,xticks,yticks,caption='',h=390):
 x,y,w,hh=94,79,755,h-170
 b=rect(x,y,w,hh,'#ffffff',L,2)
 px=lambda v:x+w*v/xmax
 py=lambda v:y+hh*(ymax-v)/(ymax-ymin)
 for v in xticks:
  b+=line(px(v),y,px(v),y+hh,L,1)+txt(px(v),y+hh+22,f'{v:g}',15,M,400,'middle')
 for v in yticks:
  b+=line(x,py(v),x+w,py(v),L,1)+txt(x-9,py(v)+5,f'{v:g}',15,M,400,'end')
 b+=txt(x,y-10,ylabel,14,M,600)+txt(x+w,y+hh+42,xlabel,14,M,600,'end')
 for j,(labelname,pts,color) in enumerate(series):
  b+=path('M'+'L'.join(f'{px(a):.2f} {py(v):.2f}' for a,v in pts),color,3)
  xx=96+j*250
  b+=line(xx,h-48,xx+30,h-48,color,3)+txt(xx+39,h-43,labelname,15,I,600)
 panel(name,title,h,b,caption)
def hbars(name,title,rows,maximum,footer=''):
 h=110+len(rows)*54
 b=''
 for i,(labelname,v,show,color) in enumerate(rows):
  y=72+i*54
  b+=txt(26,y+21,labelname,18,I,600)+rect(288,y,470,28,'#e6edf5','#e6edf5',5)+rect(288,y,max(2,470*v/maximum),28,color,color,5)+txt(770,y+21,show,17,I,700)
 panel(name,title,h,b,footer)
panel('coast','Zero command does not mean zero velocity',340,
 bot(170,134,0,34)+line(205,134,315,134,B,4,True)+txt(260,107,'Velocity',18,B,700,'middle')+
 bot(510,134,0,34)+line(545,134,675,134,B,4,True)+txt(620,107,'Still moving',18,B,700,'middle')+
 line(345,134,440,134,M,2,True,True)+txt(390,120,'Later',15,M,600,'middle')+
 card(26,207,414,92,'Coast',['No net force → velocity unchanged.'],B)+card(462,207,412,92,'Brake',['Opposing thrust → velocity decreases.'],O),'Illustration assumes negligible drag and no other disturbance.')
pipeline('module-map','From target to motion and back',
 [('Planner',['Target, timing'],B),('Controller',['Required wrench'],G),('Fans',['Body force + torque'],O),('Dynamics',['Update state'],B)],'Navigation feeds back the estimated state; geometry alone does not move the robot.')
panel('state','13 stored numbers; 12 independent mechanical values',350,
 card(25,75,415,104,'World position p',['3 values · metres'],B)+card(460,75,415,104,'World velocity v',['3 values · m/s'],B)+
 card(25,196,415,104,'Attitude q',['4 values · unit quaternion'],O)+card(460,196,415,104,'Body angular velocity ω',['3 values · rad/s'],G),
 'Fan state, held commands and navigation history are additional simulator state.')
pair('two-laws','Translation and rotation use different resistance',
 ('Newton',['F = ma','Mass resists acceleration','Force / mass → Δv'],B),
 ('Euler rigid-body law',['τ = Iα + ω × Iω','Inertia resists angular acceleration','Torque minus coupling → Δω'],G),
 'Quaternion kinematics maps the changing body spin into attitude.')
panel('frame-force','Same body thrust, different world direction',327,
 bot(200,182,0,38)+line(200,182,345,182,B,5,True)+line(200,182,200,78,M,2,True)+txt(345,205,'+Xw',17,M,600,'end')+txt(213,85,'+Yw',17,M,600)+
 bot(650,182,-90,38)+line(650,182,650,72,B,5,True)+line(650,182,790,182,M,2,True)+txt(790,205,'+Xw',17,M,600,'end')+txt(664,80,'+Yw',17,M,600)+
 label(200,255,'Yaw 0°: force → world X',B)+label(650,255,'Yaw 90°: force → world Y',B),
 'The camera nose and velocity need not point in the same direction.')
plot('newton-motion','Constant thrust from rest: displacement grows as t²',
 [('Position (mm)',[(i/20,1000*.5*.05/3.216*(i/20)**2) for i in range(41)],B)],
 2,0,35,'Time (s)','Position (mm)',[0,.5,1,1.5,2],[0,10,20,30],
 '0.05 N on 3.216 kg → 7.77 mm at 1 s; 31.09 mm at 2 s.')
panel('mass-gravity','Mass stress affects thrust, not imposed gravity acceleration',330,
 card(24,75,415,200,'Nominal mass: 3.216 kg',['Thrust 0.05 N','a = 0.015547 m/s²','Imposed gravity = 0.04353 m/s²'],B)+
 card(460,75,415,200,'15% heavier: 3.6984 kg',['Same thrust 0.05 N','a = 0.013519 m/s²','Same gravity = 0.04353 m/s²'],G),
 'The source models gravity as nominal mass × imposed acceleration, then divides by nominal mass.')
hbars('inertia-order','Three principal moments: the nose is intermediate',
 [('Z · minimum',.0130568,'0.01306',G),('X · middle',.0136245,'0.01362',R),('Y · maximum',.0139967,'0.01400',G)],.016,
 'Units: kg·m². Bars start at zero. Largest moment exceeds smallest by 7.20%.')
panel('rotating-frame','World arrow fixed; body components change',340,
 rect(29,71,410,220)+rect(461,71,410,220)+line(220,205,311,205,M,2.7,True)+line(220,205,220,114,M,2.7,True)+txt(321,219,'+Xb',17,M,700)+txt(201,128,'+Yb',16,M,700,'end')+line(220,205,220,85,G,4,True)+txt(234,90,'L world',18,G,700)+
 ax(655,205,45,91,B,'b')+line(655,205,655,85,G,4,True)+txt(669,90,'L world',18,G,700)+
 label(220,268,'Body frame before',M)+label(655,268,'Body axes rotate 45°',B),
 'In world axes L is fixed in the ideal torque-free case; its body coordinates change.')
pipeline('gyro-derivation','Why the cross product appears',
 [('World law',['dL/dt = τ'],B),('Rotating axes',['dL/dt + ω × L'],O),('Body momentum',['L = Iω'],B),('Result',['Iα = τ − ω × Iω'],G)],
 'Both derivatives are compared in the same axes; the cross term is not an external push.')
tab('gyro-coefficients','Torque-free spin coupling comes from inertia differences',
 ['Axis','Coefficient','Value'],[('X','(Iy − Iz) / Ix','+0.068986'),('Y','(Iz − Ix) / Iy','−0.040560'),('Z','(Ix − Iy) / Iz','−0.028506')],[180,405,267],
 'The remaining factor is the product of the other two body angular velocity components.')
panel('gyro-example','Two-axis spin creates a third-axis acceleration',350,
 bot(207,187,-12,42)+line(207,187,350,187,B,4,True)+line(207,187,207,79,G,4,True)+axis_symbol(207,187,False,O,16)+
 txt(351,210,'ωx = 0.5',17,B,700,'end')+txt(223,85,'ωz = 0.3',17,G,700)+txt(92,261,'+Y gyro; −Y accel.',17,O,700)+
 card(458,75,417,206,'Calculate Y',['Iω = (.00681225, 0, .00391704)','gyroY = +0.085155 mN·m','αY = −0.006084 rad/s²','Cancel with +0.085155 mN·m'],O),
 'Schematic XZ view; X right, Z up, +Y into page (−Y out of page is opposite).')
# Fix physical drawing: with X right and Z up, +Y is into the page; acceleration −Y is out.
p=D/'gyro-example.svg';p.write_text(p.read_text().replace('<path d="M200 180 L214 194"','<path d="M200 180 L214 194"'))
hbars('gyro-budget','Gyro torque matters for precision commands',
 [('X cap',3.03,'3.03',M),('Example |gyro X|',.234975,'0.235',R),('Small command',.2,'0.200',O)],3.03,
 'mN·m. Example gyro term is 7.8% of X cap, 117.5% of 0.2 mN·m.')
panel('racket-axes','Why the middle inertia axis is special',348,
 rect(164,159,54,121,'#70839e','#43566f',7)+f'<ellipse cx="191" cy="120" rx="84" ry="72" fill="#e8edf6" stroke="{B}" stroke-width="8"/>'+
 ''.join(line(128+i*21,80,128+i*21,158,L,1) for i in range(7))+
 ''.join(line(133,83+i*15,249,83+i*15,L,1) for i in range(6))+
 line(191,210,191,52,G,4,True)+line(81,120,303,120,R,4,True)+axis_symbol(191,120,True,B,17)+
 txt(211,72,'Length',17,G,700)+txt(325,106,'Width',17,R,700,'end')+
 card(430,76,445,205,'Typical racket',['Length: minimum inertia','Width: intermediate inertia','Face-normal: maximum inertia','Middle-axis spin is unstable.'],R),
 'Schematic of a typical flat racket; actual axes/moments depend on its mass distribution.')
plot('instability-chart','Growing-mode perturbation at two nose-spin rates',
 [('0.5 rad/s',[(i,math.exp(.0170014684*i)) for i in range(121)],R),('0.05 rad/s',[(i,math.exp(.00170014684*i)) for i in range(121)],G)],120,0,8,'Time (s)','Relative amplitude',[0,30,60,90,120],[0,2,4,6,8],
 'Linearised growth only; once the perturbation is large use the nonlinear dynamics.')
panel('quaternion-step','A 2 ms update turns only 0.0573° at 0.5 rad/s',295,
 bot(179,158,-15,41)+line(179,158,315,158,M,3,True,True)+line(179,158,310,123,B,4,True)+angle_arc(179,158,84,0,15,O)+txt(275,121,'Δθ',20,O,700)+
 card(438,78,437,157,'Finite body increment',['Δθ = |ω| Δt = 0.001 rad','qnew = normalize(qold ⊗ dq)','Right multiplication: body spin'],B),
 'Angle enlarged for visibility. Constant frozen angular velocity over the step is assumed.')
panel('heartbeat','Ten physics updates per 20 ms command interval',337,
 line(80,128,820,128,M,2)+''.join(line(80+i*74,115,80+i*74,141,B,3)+txt(80+i*74,162,f'{i*2}',15,M,400,'middle') for i in range(11))+
 txt(80,99,'Physics (ms)',18,B,700)+line(80,191,820,191,O,2)+''.join(line(80+i*370,179,80+i*370,203,O,4) for i in range(3))+
 txt(80,221,'Contact check: 0, 10, 20 ms',17,O,700)+line(80,247,820,247,G,3)+line(80,235,80,260,G,4)+line(820,235,820,260,G,4)+txt(80,280,'Controller: hold command from 0 to 20 ms',17,G,700),
 'Navigation delay may span five such 20 ms intervals (100 ms).')
panel('euler-one-step','One 0.1 s step from rest: a = 0.05 m/s²',335,
 line(140,180,758,180,M,3,True)+''.join(line(x,171,x,190,M,2) for x in [180,440,700])+
 circ(180,180,9,R,R)+circ(440,180,9,G,G)+circ(700,180,9,B,B)+
 txt(180,126,'Explicit',19,R,700,'middle')+txt(180,148,'0 mm',17,I,600,'middle')+
 txt(440,126,'Exact',19,G,700,'middle')+txt(440,148,'0.25 mm',17,I,600,'middle')+
 txt(700,126,'Semi-implicit',19,B,700,'middle')+txt(700,148,'0.50 mm',17,I,600,'middle')+
 txt(450,239,'All three produce v₁ = 0.005 m/s',22,I,700,'middle'),
 'The old versus new velocity is what changes the position update.')
a=.05/3.216
plot('euler-chart','Ten coarse steps: position compared with exact solution',
 [('Explicit',[(n/10,1000*a*.01*n*(n-1)/2) for n in range(11)],R),('Exact',[(n/10,1000*.5*a*(n/10)**2) for n in range(11)],G),('Semi-implicit',[(n/10,1000*a*.01*n*(n+1)/2) for n in range(11)],B)],
 1,0,9,'Time (s)','Position (mm)',[0,.2,.4,.6,.8,1],[0,2,4,6,8],
 'At 1 s: explicit 6.996 mm, exact 7.774 mm, semi-implicit 8.551 mm.')
pair('predictor-comparison','Two numerical methods, one underlying physics',
 ('Simulator: 2 ms',['Update v, then p with new v','500 steps per second','Constant-a lead: 1.12 mm / 20 s'],B),
 ('Predictor: ~20 ms',['p += v dt + ½ a dt²','About 5 short rollout steps','Exact for frozen acceleration'],G),
 'Changing force, body attitude and contact introduce other errors.')
plot('fan-lag','Fan response to a 30 mN command (τ = 10 ms)',
 [('Actual force',[(i,30*(1-math.exp(-i/10))) for i in range(51)],B),('Command',[(0,30),(50,30)],O)],50,0,33,'Time (ms)','Force (mN)',[0,10,20,30,40,50],[0,10,20,30],
 '10 ms: 63.2%; 20 ms: 86.5%; 30 ms: 95.0%; 50 ms: 99.3%.')
hbars('delay-compare','At 2.5 rad/s, navigation lag has 10× the phase cost',
 [('Fan lag: 10 ms',math.degrees(math.atan(.025)),'1.43°',B),('Nav delay: 100 ms',math.degrees(.25),'14.32°',O)],15,
 'Fan phase = atan(Ωτ); transport delay phase = ΩTd, shown as positive lag magnitudes.')
panel('noise-pulse','Random taps versus a sustained push',360,
 rect(24,75,852,108)+line(45,141,852,141,L,2)+
 ''.join(line(60+i*32,141,60+i*32,141-([21,-15,35,-23,12,-30,18,-12,22,-32,25,-22][i%12]),B,3,True) for i in range(24))+
 txt(40,98,'Independent fluctuations around zero',18,B,700)+
 rect(24,201,852,108)+line(45,276,852,276,L,2)+path('M60 276 L60 244 L840 244 L840 276',O,4)+txt(40,226,'Coherent force of one sign',18,O,700),
 'Illustrative force histories, not measured fan or gravity replay traces.')
hbars('impulse-compare','Three seconds: coherent pulse dominates velocity change',
 [('Noise RMS',.40875,'0.409',B),('Pulse Δv',130.597,'130.6',O)],130.597,
 'mm/s. Ratio ≈ 319.5 under the independent fan fluctuation model; not a general noise bound.')
panel('braking-path','Braking requires both time and distance',328,
 bot(137,151,0,35)+line(180,151,300,151,B,4,True)+txt(225,123,'v₀',19,B,700,'middle')+
 bot(437,151,0,30)+line(480,151,535,151,B,4,True)+line(407,103,317,103,O,4,True)+txt(368,89,'Brake',18,O,700,'middle')+
 bot(732,151,0,35)+txt(732,101,'v = 0',18,G,700,'middle')+
 line(137,232,732,232,M,2)+line(137,220,137,245,M,2)+line(732,220,732,245,M,2)+txt(435,264,'d = v₀² / (2a)',23,I,700,'middle'),
 'Stop distance begins when braking starts; reaction travel and disturbances are additional.')
plot('braking-curve','Stopping distance grows with speed squared',
 [('Nose',[(i/1000,(i/1000)**2/(2*.95*.181/3.216)) for i in range(0,251,5)],G),('Weak direction',[(i/1000,(i/1000)**2/(2*.95*.071/3.216)) for i in range(0,251,5)],R)],.25,0,1.6,'Initial speed (m/s)','Stop distance (m)',[0,.05,.1,.15,.2,.25],[0,.4,.8,1.2,1.6],
 'Constant maximum braking acceleration estimates; no continuing disturbance.')
hbars('braking-bars','Stop distance from 0.25 m/s, by force direction',
 [('Nose ±X',.58447,'0.584 m',G),('±Z',.86713,'0.867 m',B),('±Y',1.06214,'1.062 m',O),('Weakest',1.48999,'1.490 m',R)],1.49,
 '95% force cap, nominal mass, ideal constant opposing acceleration.')
panel('w11-path','W11: the disturbance creates a braking excursion',400,
 rect(52,66,796,32,'#9eabb8','#9eabb8',5)+txt(450,88,'Station wall',19,'#fff',700,'middle')+
 bot(170,243,-30,32)+path('M170 243 L725 243',G,3,True,True)+target(725,243)+txt(725,291,'Goal',18,G,700,'middle')+
 path('M170 243 Q297 101 468 139 Q558 145 584 174',R,4,True)+bot(584,174,-10,31)+
 path('M584 174 Q660 194 725 243',O,4,True,True)+txt(280,117,'Pulse / braking slide',18,R,700)+txt(637,162,'Return',18,O,700)+
 txt(350,269,'Intended goal leg',18,G,700,'middle')+txt(312,320,'Computed weak-direction stop distance ≈ 0.69 m',20,I,700,'middle'),
 'Conceptual path, not a reconstruction of recorded trajectory or wall contact.')
hbars('w11-time','21 s observed excess: idealised timing comparison',
 [('Brake',8.10556,'8.11 s',B),('Return, no final stop',12.49151,'12.49 s',O),('Return, rest-to-rest',17.66566,'17.67 s',G),('Observed overrun',21,'21 s',R)],21,
 'Brake + two alternative idealised returns = 20.60 s or 25.77 s; actual plan/trajectory can overlap.')
hbars('speed-tradeoff','Reported score loss from globally lowering cruise speed',
 [('0.15 m/s',2.4,'−2.4 pt',O),('0.12 m/s',4.8,'−4.8 pt',R)],4.8,
 'Source-reported experiments, not predictions. Lower speeds reduced excursions but slowed other legs.')
panel('contact-diagram','A wall graze creates normal and tangential impulses',375,
 rect(65,288,770,35,'#9aa7b5','#9aa7b5',4)+txt(450,311,'Wall / deck',19,'#fff',700,'middle')+
 bot(350,215,0,70)+circ(350,286,5,O,O)+line(350,286,350,160,G,4,True)+txt(368,146,'Jₙ upward',18,G,700)+
 line(348,286,212,286,O,4,True)+txt(149,266,'Jₜ opposes slip',18,O,700)+line(350,215,527,215,B,4,True)+txt(465,198,'Contact slip',17,B,700,'middle')+
 line(350,215,350,262,R,3,True)+txt(367,258,'r',20,R,700)+angle_arc(350,215,95,87,32,O)+txt(431,126,'Spin change',18,O,700),
 'Radial contact: friction impulse supplies angular impulse r × Jₜ. Illustrative geometry.')
hbars('contact-budget','Tangential impulse is limited by friction',
 [('Needed to stop slip',.09539,'0.0954',B),('Friction cap',.03216,'0.0322',O),('Applied magnitude',.03216,'0.0322',G)],.09539,
 'N·s. Resulting spin increment ≈ 0.237 rad/s with the stated scalar inertia approximation.')
hbars('forensic-torque','W10: torque needed greatly exceeds reported fan commands',
 [('Estimate for spin rise',20.43675,'20.44',R),('Reported best',8.19,'8.19',M),('X-axis cap',3.03,'3.03',B),('Airflow estimate cap',2.7,'2.70',O),('Logged upper value',1.1,'1.10',G)],20.43675,
 'mN·m. Single-axis, near-rest, 0.5 s assumptions; evidence of contact, not proof by rate alone.')
panel('sim-pipeline','Physics loop: held input → new mechanical state',400,
 card(24,73,275,125,'1. Fans',['Lag + noise','Sum body wrench'],B)+card(312,73,275,125,'2. Forces',['Rotate body force','Add disturbances'],B)+card(600,73,275,125,'3. Dynamics',['Newton + Euler','Compute a and α'],G)+
 line(298,138,312,138,M,2,True)+line(587,138,600,138,M,2,True)+
 line(738,200,738,217,M,2,True)+card(600,217,275,125,'4. Integrate',['v, p, ω, q','Normalise attitude'],G)+card(312,217,275,125,'5. Contact',['Every fifth step','Impulse + correction'],O)+card(24,217,275,125,'6. History',['Store delayed nav','Next 2 ms step'],B)+
 line(601,280,588,280,M,2,True)+line(313,280,300,280,M,2,True),
 'Schematic order based on the supplied ib2sim.step excerpts.')
panel('gyro-cancel','Feedforward torque cancels the body coupling',326,
 card(24,75,414,178,'Desired αy = +0.01',['Inertial torque +0.139967 mN·m','Gyro +0.085155 mN·m','Command +0.225122 mN·m'],B)+
 card(460,75,414,178,'Net torque into Iα',['0.225122 − 0.085155','= +0.139967 mN·m','αy = +0.01 rad/s²'],G),
 'Nominal model, assuming the requested torque is actually achievable.')
pair('feedback','Feedforward buys speed; feedback corrects tracking error',
 ('Nominal command',['0.85 / 1.15 = 73.91%','26.09% acceleration shortfall','From stress supply parameters'],O),
 ('Feedback',['Compare target vs measured','Add corrective acceleration','Respect actuator limits'],G),
 'Source: 219 s vs 151 s, 8/8 Lv3, goal True, no aborts. Not an independent retest.')
panel('formula-map','Six equations to remember',392,
 card(24,72,414,92,'Translate',['a = F / m'],B)+card(462,72,414,92,'Rotate',['α = I⁻¹(τ − ω × Iω)'],G)+
 card(24,176,414,92,'Integrate',['v′ = v + aΔt; p′ = p + v′Δt'],B)+card(462,176,414,92,'Lag',['k = 1 − exp(−Δt / τf)'],O)+
 card(24,280,414,72,'Brake',['d = v² / (2a)'],R)+card(462,280,414,72,'Contact',['Δω = I⁻¹(r × J)'],G),
 'Keep frames, units and assumptions consistent.')
pipeline('next-module','Next: which eight fan forces deliver this wrench?',
 [('Desired',['Fx Fy Fz','τx τy τz'],B),('Allocator',['Eight commands','Nonnegative forces'],O),('Limits',['Load / saturation','Force envelope'],R),('Real wrench',['What actually','reaches dynamics'],G)],
 'Module 2.7: allocation, saturation and force envelope.')
print('Generated',len(list(D.glob('*.svg'))),'SVG diagrams.')
