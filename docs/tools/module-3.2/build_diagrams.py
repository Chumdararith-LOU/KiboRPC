"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-3.2'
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
from pipeline_labs import trace, rotating, phases
def node(x,y,w,h,title,sub='',c=B):
 return rect(x,y,w,h,'#fff',c,9)+txt(x+w/2,y+26,title,18,c,700,'middle')+(txt(x+w/2,y+48,sub,14,I,400,'middle') if sub else '')
def plot(name,title,series,xmax,ymax,xticks,yticks,xlab,ylab,caption='',markers=()):
 X=lambda v:95+750*v/xmax;Y=lambda v:300-220*v/ymax
 body=rect(95,80,750,220,'#fff',L,3)
 for v in xticks:body+=line(X(v),80,X(v),300,L,1)+txt(X(v),321,f'{v:g}',15,M,400,'middle')
 for v in yticks:body+=line(95,Y(v),845,Y(v),L,1)+txt(85,Y(v)+4,f'{v:g}',15,M,400,'end')
 body+=txt(95,69,ylab,14,M,600)+txt(845,342,xlab,14,M,600,'end')
 for k,(lab,points,c) in enumerate(series):
  body+=path('M'+'L'.join(f'{X(x):.2f} {Y(y):.2f}' for x,y in points),c,3)
  xx=95+k*250;body+=line(xx,371,xx+29,371,c,3)+txt(xx+36,376,lab,15,I,600)
 for xv,yv,c in markers:body+=circ(X(xv),Y(yv),5,c,c)
 panel(name,title,421,body,caption)
def measurebar(name,title,rows,maximum,caption=''):
 body=''
 for i,(lab,val,show,c) in enumerate(rows):
  y=78+i*56;body+=txt(25,y+22,lab,18,I,600)+rect(340,y,425,28,'#e6edf5',L,5)+rect(340,y,max(1,425*val/maximum),28,c,c,5)+txt(780,y+21,show,17,I,700)
 panel(name,title,108+len(rows)*56,body,caption)
# 01 stale
panel('held-command','Stopping publication does not erase the last target',330,
 txt(27,87,'Messages',18,I,700)+''.join(rect(170+100*i,67,70,35,B,B,5)+txt(205+100*i,90,'50 mN',15,'#fff',700,'middle') for i in range(4))+
 line(170,138,845,138,M,2,True)+line(170,137,170,170,B,3)+line(170,170,845,170,B,4)+txt(510,160,'Held target stays 50 mN',18,B,700,'middle')+
 line(540,64,540,195,R,2,False,True)+txt(555,83,'No new messages',16,R,700)+txt(35,228,'If zero arrives',18,G,700)+path('M170 242 L540 242 L540 283 L845 283',G,4)+txt(700,274,'0 target',16,G,700,'middle'),
 'Schematic target state; actual force changes with lag, noise and the plant.')
panel('straight-drift','A held force can cross a corridor from rest',295,
 rect(49,91,803,103,'#e6edf5',M,7)+rect(49,83,14,119,M,M,0)+rect(838,83,14,119,M,M,0)+bot(76,141,0,20)+line(97,141,210,141,B,4,True)+txt(156,122,'0.05 N',16,B,700,'middle')+line(76,211,839,211,M,2,True)+txt(457,240,'7 m centre-to-boundary distance',18,I,600,'middle')+txt(450,74,'v₀ = 0, a = 0.01555 m/s²',18,B,700,'middle'),
 'Ideal point mass with fixed heading, no disturbances: time ≈ 30.008 s.')
# 3.24 m displayed equal axis scale (wide horizontal path, exact x transverse); use drift y horizontal, x vertical.
points=[rotating(.05,3.216,.3,i*.1)[:2] for i in range(601)]
sx=lambda y:65+235*y;sy=lambda x:257-235*x
body=rect(42,82,817,220,'#fff',L,4)+line(65,257,842,257,M,2,True)+line(65,257,65,98,M,2,True)+txt(840,106,'world +Y (drift)',16,M,600,'end')+txt(76,106,'world +X',15,M,600)
for j in range(4):body+=line(sx(j),252,sx(j),263,M,1.5)+txt(sx(j),284,f'{j} m',14,M,500,'middle')
body+=path('M'+'L'.join(f'{sx(y):.2f} {sy(x):.2f}' for x,y in points),B,4)+circ(sx(0),sy(0),6,G,G)+circ(sx(points[-1][1]),sy(points[-1][0]),7,R,R)+txt(805,227,'60 s',17,R,700,'end')
panel('rotating-drift','Rotating body force produces a cycloidal drift',374,body+txt(450,335,'Radius scale 0.173 m   •   mean drift 0.0518 m/s',18,I,700,'middle'),'Equal axis scale; drift coordinate horizontal, transverse coordinate vertical.')
chain('zero-release','A controlled release has more than one step',[('Zero 1',['Send request'],B),('Zero 2',['Repeat'],B),('Zero 3',['Repeat'],B),('KEEP_POSE',['Request holder'],G)],'Repetition is not acknowledgment. Verify ownership and state.')
pipeline('pipeline','The five-stage command and feedback pipeline',[('fsm',['Allocate +','protect'],B),('prop',['Forward'],O),('thr',['Cap + lag','+ noise'],G),('Gazebo',['Integrate'],B),('Navigation',['Feedback'],G)],'The controller uses feedback on the next update; force is not pose.')
panel('kitchen-map','Restaurant analogy: order, execute, inspect',324,
 card(24,72,417,106,'Ticket → manager → pass',['Our wrench → fsm → prop'],B)+card(460,72,416,106,'Cooks → dish',['thr → actual Gazebo motion'],G)+card(24,194,417,90,'Critic',['sensor_fusion → delayed report'],O)+card(460,194,416,90,'Head chef',['ctl_only: another command source'],R),'An analogy, not a claim about physical robot components.')
panel('full-graph','Signal path and competing controller',600,
 node(28,73,268,63,'/krpc_user','50 Hz, body wrench',B)+node(604,73,268,63,'ctl_only','~200 Hz when active',O)+
 line(161,136,364,174,B,3,True)+line(738,136,536,174,O,3,True)+node(315,176,270,64,'fsm','/ctl/wrench → /ctl/duty',B)+
 line(450,240,450,264,B,3,True)+node(315,267,270,62,'prop','8 duty values',O)+line(450,329,450,353,B,3,True)+node(315,355,270,64,'thr plugin','Every physics step',G)+line(450,419,450,444,G,3,True)+node(315,446,270,64,'Gazebo','Rigid body + gravity',B)+
 node(30,446,240,64,'sensor_fusion','Delayed navigation',G)+line(315,478,272,478,G,3,True)+path('M150 446 L150 150 L162 150 L162 138',G,3,True,True)+
 card(612,256,263,145,'Side interfaces',['/ctl/command (action)','/ctl/status (topic)','Judge branch separate'],O)+txt(602,543,'Model: 2 ms physics step',15,M,600,'end'),
 'High-level architecture; model rates and source-reported web rates differ.')
chain('allocation-flow','fsm: distribute and remove common demand',[('Wrench',['6 signed values'],B),('Split signs',['WP / WM'],B),('Subtract min',['8 magnitudes'],G),('Peak load',['max(f) / 60 mN'],O)],'Balance equations use geometric-centre torque reference.')
plot('duty-curve','Fan target force is quadratic in duty',[('Target force',[(i/100,60*(i/100)**2) for i in range(101)],B)],1,60,[0,.25,.5,.75,1],[0,15,30,45,60],'Duty fraction','Force (mN)','Half duty → 15 mN; sqrt(0.95) ≈ 0.974679 duty.',[(.5,15,G),(.974679,57,O)])
pair('cliff','Protection has two unlike regimes',('0–3 demands > 60 mN',['Clip excess individually','Other demands remain'],B),('4+ demands > 60 mN',['Top four at 60 mN','Other four shut off'],R),'Exactly 60 mN is not above the modeled threshold.')
chain('pass-through','prop forwards the eight duty targets',[('fsm',['Publish duty'],B),('prop',['Forward'],O),('thr',['Use target'],G)],'Propagation and scheduling can add delay; pass-through is source model behavior.')
chain('thr-stages','Thr target and realization are different',[('Convert',['0.06 × duty²'],B),('Cap',['Target ≤ 60 mN'],O),('Lag',['τ = 10 ms'],G),('Noise',['σ = 0.2 × f'],R)],'Noise follows lag in the supplied model; verify any actual final cap.')
plot('lag-curve','One step: force closes the remaining gap',[('Rising to target',[(i,100*(1-math.exp(-i/10))) for i in range(61)],B),('Falling to zero',[(i,100*math.exp(-i/10)) for i in range(61)],O)],60,100,[0,10,20,30,40,50,60],[0,25,50,75,100],'Time (ms)','Initial/target fraction (%)','At 20 ms: rise 86.47%; decay 13.53%. Same target continues settling.',[(20,86.466,G),(20,13.534,R)])
panel('noise-scale','20% noise means standard deviation, not a bound',308,
 line(95,184,846,184,M,2,True)+rect(320,121,260,60,'#dce9fb',B,5)+line(450,92,450,199,B,3)+txt(450,83,'Nominal 40 mN',20,B,700,'middle')+
 txt(320,208,'32',18,M,600,'middle')+txt(450,208,'40',18,M,600,'middle')+txt(580,208,'48',18,M,600,'middle')+txt(450,153,'± 1σ (8 mN)',20,B,700,'middle')+
 txt(450,253,'≈68% of untruncated Gaussian samples within band',18,I,600,'middle'),
 'Clipping and correlations can change the mean and variance.')
panel('body-wrench','Eight individual fans combine to a body wrench',312,
 bot(203,159,0,60)+''.join(arrowvec(203+60*math.cos(i*math.pi/4),159-60*math.sin(i*math.pi/4),i*45+180,24-13*math.cos(i*math.pi/4),B) for i in range(8))+line(203,159,349,159,G,5,True)+txt(337,143,'Net F',18,G,700)+card(468,77,405,174,'Sum each contribution',['F = Σ fᵢ VECᵢ','T = Σ fᵢ ARMᵢ','Torque measured about CG'],B),
 'Schematic, not a literal fan geometry. Actual VEC and ARM are in the model.')
panel('feedback-delay','A late position is not the current position',280,
 bot(190,127,0,43)+bot(690,127,0,43)+line(250,127,630,127,O,5,True)+txt(440,104,'0.025 m (2.5 cm)',20,O,700,'middle')+txt(190,198,'Reported 0.1 s ago',19,M,600,'middle')+txt(690,198,'Current at 0.25 m/s',19,B,700,'middle'),
 'Conceptual constant-velocity motion, delay only; additional bias not shown.')
plot('zoh-staircase','50 Hz sampling creates a held staircase',[('Continuous request',[(0,0),(80,40)],M),('Held target',[(0,0),(20,0),(20,10),(40,10),(40,20),(60,20),(60,30),(80,30),(80,40)],B)],80,40,[0,20,40,60,80],[0,10,20,30,40],'Time (ms)','Target force (mN)','A new message changes the target; actual fan force still has lag.')
measurebar('phase-bars','50 Hz phase cost at ω = 2.5 rad/s',[('Navigation delay',phases(2.5,50,.1,.01)[0],'14.324°',R),('Zero-order hold',phases(2.5,50,.1,.01)[1],'1.432°',B),('Fan lag',phases(2.5,50,.1,.01)[2],'1.432°',G),('Total',sum(phases(2.5,50,.1,.01)),'17.188°',O)],18,'At 100 Hz total ≈ 16.472°; saving ≈ 0.716°. This is not a stability proof.')
chain('predictor','Predict current state by replaying held intervals',[('Reported pose',['t = 0'],O),('Slice 1',['+0.02 m/s²','40 ms'],B),('Slice 2',['−0.01 m/s²','60 ms'],G),('Estimate now',['t = 100 ms'],B)],'Ideal example: p = 0.046 mm, v = 0.2 mm/s; actual prediction errors remain.')
tab('goal-modes','Stock controller: standby plus four other modes',['Value','Name','Function'],[('0','STAND_BY','Quiet after zero'),('10','KEEP_POSE','Hold target pose'),('20','STOP_MOVING','Stop/brake mode'),('30','MOVE_TO_RELATIVE_TARGET','Relative target'),('40','MOVE_TO_ABSOLUTE_TARGET','ISS/world target')],[100,385,365],'Source-reported mode semantics; verify exact controller contract.')
tab('result-codes','Action result codes (source-reported)',['Value','Result','Interpretation'],[('0','SUCCESS','Completed per stock criteria'),('1','ABORTED','Terminated without success'),('2','TIME_OUT','Exceeded goal budget'),('3','INVALID_NAV','Navigation invalid/stale'),('4','INVALID_CMD','Invalid request')],[100,260,490],'Match names and numerical constants in project message types.')
panel('success-bands','Stock success angle is not a Lv3 angle',312,
 line(85,182,829,182,M,2,True)+rect(85,106,708,45,'#e5eefb',B,5)+rect(85,106,247,45,'#d9f2e2',G,5)+txt(210,135,'Lv3 ≤10°',20,G,700,'middle')+txt(563,135,'Stock ≤28.65°',20,B,700,'middle')+
 ''.join(line(85+24.7*d,155,85+24.7*d,191,M,2)+txt(85+24.7*d,215,str(d)+'°',16,M,600,'middle') for d in [0,10,20,30])+
 circ(85+24.7*20,182,8,R,R)+txt(85+24.7*20,247,'20°: passes stock angle, not Lv3 angle',17,R,700,'middle'),
 'Angle alone does not determine stock success or full checkpoint grade.')
measurebar('direction-budget','Same mass, different directional acceleration',[('Nose: 0.181 N × 40%',.4*.181/3.216,'0.02251',B),('Typical: 0.082 N × 40%',.4*.082/3.216,'0.01020',G)],.024,'Acceleration in m/s²; representative direction is not a universal stock capacity.')
panel('translate-then-turn','Translation before turning can be off-nose',303,
 bot(145,170,-90,38)+line(190,170,588,170,B,4,True)+txt(385,151,'Translate while facing +Y',18,B,700,'middle')+bot(620,170,-90,38)+path('M620 103 A67 67 0 0 1 687 170',O,4,True)+bot(792,170,0,36)+txt(792,239,'Then turn',18,O,700,'middle')+txt(145,239,'Starting attitude',18,I,600,'middle'),
 'Conceptual sequence from supplied stock-controller observations.')
# paired trace contribution bars, stack from zero
y=(.06,0,0,0,0,.001);f,d,w,wt,acc=trace(y)
body=''
for j,val in enumerate(f):
 x=93+j*97;b0=.019889144538059702 if j>=4 else 0;b1=val-b0
 body+=rect(x,290-6.5*b0*1000,51,max(0.2,6.5*b0*1000),B,B,2)
 body+=rect(x,290-6.5*val*1000,51,max(.2,6.5*b1*1000),G,G,2)
 body+=txt(x+25,282-6.5*val*1000,f'{val*1000:.2f}',14,I,700,'middle')+txt(x+25,315,str(j),18,I,600,'middle')
panel('trace-forces','Worked trace: X force and Z torque shares (mN)',400,body+line(63,290,861,290,M,2)+rect(120,337,16,16,B,B,3)+txt(145,350,'X force share',15,I,600)+rect(405,337,16,16,G,G,3)+txt(430,350,'Z torque share',15,I,600),'Peak = 27.2148 mN; load 0.45358. Fan 6 and 7 receive both shares.')
body=''
for j,v in enumerate(d):
 x=92+j*97;body+=rect(x,75,52,200,'#e6edf5',L,4)+rect(x,275-200*v,52,max(1,200*v),B,B,4)+txt(x+26,295,str(j),16,I,600,'middle')+txt(x+26,265-200*v,f'{v:.3f}',14,I,700,'middle')
panel('trace-duty','Eight duty fractions in the worked trace',342,body+txt(24,91,'1.0',15,M,600)+line(72,75,851,75,R,1.5,False,True),'All are < 1.0, so modeled protection does not alter the targets.')
panel('cg-torque','Torque reference shift creates a small residue',314,
 circ(185,161,84,P,B)+circ(185,161,5,M,M)+circ(217,138,7,R,R)+line(185,161,217,138,O,3,True)+line(217,138,360,138,B,4,True)+txt(185,192,'Centre',16,M,600,'middle')+txt(224,125,'CG',18,R,700)+txt(350,124,'F',19,B,700)+
 card(462,74,414,194,'Torque about CG',['Tx = 0','Ty = −0.01494 mN·m','Tz = 1.08178 mN·m','Tcg = Tcentre − CG × F'],G),'CG offset enlarged for visibility; uncompensated worked example.')
panel('trace-rotate','Facing world +Y: body +X maps to world +Y',319,
 ax(175,180,0,83,M,'w')+bot(425,165,-90,47)+arrowvec(425,165,90,104,B)+txt(445,80,'F = 60 mN',19,B,700)+txt(425,240,'Robot +90° yaw',18,I,600,'middle')+card(624,80,247,161,'World acceleration',['ax = 0','ay = 0.018657 m/s²','az = 0'],G),'No external accelerations; constant yaw in illustration.')
pair('frame-boundaries','Different commands use different coordinate frames',('Wrench publisher',['frame_id = body','Force and torque in robot axes'],B),('Stock pose goal',['frame_id = iss_body','Absolute target in ISS/world'],G),'Verify actual transform and message conventions.')
panel('engage-stability','Engage: observe standby over an interval',310,
 line(105,166,805,166,M,2,True)+line(155,166,155,95,O,2)+txt(155,84,'Request standby',17,O,700,'middle')+
 rect(257,117,518,45,'#d9f2e2',G,5)+txt(516,145,'Stable interval 0.5 s',20,G,700,'middle')+
 ''.join(circ(257+103.6*i,166,6,G,G)+txt(257+103.6*i,195,f'{i*.1:.1f}',15,M,600,'middle') for i in range(6))+
 txt(450,246,'Five 0.1 s intervals; six endpoints shown',18,I,600,'middle'),
 '10 Hz is the dry-run status rate; require actual freshness, not cached state.')
panel('watchdog-budget','Rate-limited re-engage: eight permitted requests',304,
 ''.join(rect(42+i*95,99,76,56,B,B,5)+txt(80+i*95,135,str(i+1),20,'#fff',700,'middle') for i in range(8))+
 line(42,181,802,181,M,2,True)+txt(424,205,'At least 0.5 s between eligible requests',18,I,600,'middle')+
 rect(275,229,350,43,'#f9e0df',R,6)+txt(450,257,'Ninth eligible wake → abort',18,R,700,'middle'),'Illustrative sequence; actual observation times and retry gaps vary.')
pipeline('handover-sequence','Engage, control, brake, release',[('Engage',['Standby stable'],B),('Control',['50 Hz wrench'],G),('Brake',['Speed < 0.02','for 0.5 s'],O),('Zero',['Repeat 3x'],B),('Hand back',['KEEP_POSE'],G)],'Source policy; check angular motion, pose, status and clearance as required.')
panel('kpr-timeline','Source W1: goal replaced shortly after first command',270,
 line(95,147,805,147,M,3,True)+circ(95,147,9,B,B)+circ(805,147,10,R,R)+txt(95,102,'t = 0',20,B,700,'middle')+txt(95,124,'User goal',15,B,600,'middle')+txt(805,102,'t = 8 ms',20,R,700,'middle')+txt(805,124,'Other goal',15,R,600,'middle')+txt(450,200,'Stock action preemption → result 1 (reported)',19,R,700,'middle'),'Illustrative relative timing from source; not an original bag trace.')
pair('w1-w2','Bounded retry changed the reported W1/W2 outcome',('W1: six of six',['First move aborted','Skipped first checkpoint'],R),('W2: three of three',['First move aborted','Retry succeeded'],G),'Source report: 0.5 s retry gap, not guaranteed total delay.')
pair('w10-w12','Reported saturation evidence: W10 vs W12',('W10 Normal',['0.56 s saturation','After stock hand-back'],R),('W12: three runs',['0 recorded overload counts','Peak duty 0.9750'],G),'Source observations; no universal never-saturates claim.')
panel('judge-branch','Reporting and fan control run on separate branches',350,
 node(24,133,240,79,'/krpc_user','Action client + control',B)+node(335,73,230,70,'Fan pipeline','Wrench → motion',G)+node(335,203,230,69,'API node','Checkpoint action',O)+node(624,203,250,69,'Judge','Samples navigation',G)+
 line(264,157,333,112,G,3,True)+line(264,195,333,236,O,3,True)+line(565,225,622,225,O,3,True)+path('M747 272 L747 303 L141 303 L141 215',G,2,True,True)+txt(450,297,'Result after evaluation',15,G,700,'middle'),
 'Action client can poll while controlling; mandatory judge holds remain applicable.')
chain('next-module','Next: follow the feedback path',[('Robot',['Actual state'],B),('Sensors',['Estimate'],G),('ROS nav',['Delay + bias'],O),('Predictor',['Estimate now'],B)],'At rest, a nonzero reported velocity may indicate systematic bias.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs.')
