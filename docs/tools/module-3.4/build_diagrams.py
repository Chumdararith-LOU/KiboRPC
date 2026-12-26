"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-3.4'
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
  y=78+i*56;body+=txt(25,y+22,lab,18,I,600)+rect(340,y,425,28,'#e6edf5',L,5)+rect(340,y,425*val/maximum,28,c,c,5)+txt(780,y+21,show,17,I,700)
 panel(name,title,108+len(rows)*56,body,caption)
from web_local_labs import CAPS,MASS,PULSES,force,excursion
colors=[G,B,O,R]
names=['Nose X','Body Z','Body Y','Weak diagonal']
# 01
measurebar('hold-mismatch','Naive clock calculation does not match observations',[
 ('Expected at RTF 0.36',10.8,'10.8',B),('Reported low',22,'22',O),('Reported high',27,'27',O),('1 sim-second at 30 Hz',30,'30',G)],30,'Expected sample intervals versus reported sample counts; endpoint details matter.')
panel('hold-inference','A possible explanation, not a proven clock',308,
 card(24,73,414,105,'Observation A',['22–27 samples at ~30 sim-Hz'],B)+card(462,73,414,105,'Observation B',['Verdict after ~0.8 sim-s'],O)+line(231,179,231,205,M,2)+line(669,179,669,205,M,2)+line(231,205,669,205,M,2)+line(450,205,450,219,M,2,True)+rect(160,222,580,46,'#e3f1e8',G,8)+label(450,250,'Consistent with 1 wall-s at hold RTF ≈ 0.8',G),'Actual sample and verdict timing require verification.')
pair('local-vs-web','Same modeled robot, different disturbance coverage',('Local Gazebo',['Judge + mesh + fan pipeline','No reported web gravity or KPR','Wind files missing'],B),('Web',['Gravity changes','KPR + airflow behavior','Different RTF'],O),'Source account; do not treat local success as web robustness.')
trio('three-antagonists','Three different types of disturbance',[
 ('Gravity',['External force','Can overpower fans','Limit then recover'],R),('KPR',['Action preemption','Changes control owner','Bounded retry'],O),('Airflow',['Fluid drag','Often smaller scale','Quantify first'],B)],'Timing (RTF) is an additional environmental difference.')
panel('gravity-frames','Map Gazebo acceleration into ISS coordinates',320,
 card(24,78,340,160,'Gazebo input',['gx, gy, gz','m/s²'],B)+line(375,150,525,150,M,4,True)+label(450,128,'Axis mapping',O)+card(536,78,340,160,'ISS acceleration',['−gy, −gx, −gz','× mass → force'],G)+label(450,275,'Example gx = −0.039497 → +ISS Y',R),'Rotate ISS force into the body frame before comparing with fan capacity.')
measurebar('baseline-force','Baseline: component magnitudes vs vector norm',[
 ('ISS |Fx|',6.7536,'6.75 mN',B),('ISS |Fy|',7.0752,'7.08 mN',B),('ISS |Fz|',6.7536,'6.75 mN',B),('Vector length',math.hypot(*force((.0022,.0021,.0021)))*1000,'11.89 mN',O)],12,'Components are all negative with the example mapping; bars compare magnitudes.')
measurebar('pulse-catalogue','101 reported pulses across 15 recordings',[
 ('Gazebo X',39,'39',B),('Gazebo Y',27,'27',O),('Gazebo Z',35,'35',G)],40,'Source counts, 4–11 per run; durations 1–16 s.')
measurebar('fan-capacity','Pure translation capacity versus peak gravity force',[
 ('Nose ±X',181,'181',G),('Peak component',141.8256,'141.83',R),('Body ±Z',122,'122',B),('Body ±Y',99.6,'99.6',O),('Weak diagonal',71,'71',M)],190,'Magnitudes in mN, full capacity; body direction and torque demand matter.')
panel('force-balance','Opposing force helps even when it is too small',295,
 bot(450,150,0,42)+line(450,150,785,150,R,5,True)+label(700,122,'Gravity 140 mN',R)+line(450,150,224,150,B,5,True)+label(225,122,'Oppose 94.62 mN',B)+line(450,220,559,220,O,5,True)+label(505,252,'Net +45.38 mN',O),'Illustrative body-Y aligned scalar case, runtime cap 95%.')
measurebar('excursion-bars','16 s pulse: ideal pulse-end excursion',[(n,excursion(.14,c,16)[3],f'{excursion(.14,c,16)[3]:.3f} m',co) for n,c,co in zip(names,CAPS,colors)]+[('Unopposed',excursion(.14,0,16)[3],'5.572 m',M)],5.6,'Initially at rest, constant force, no collisions; excludes subsequent braking.')
# 4 trajectories incl 3 nonzero plus unopposed; legend manually lay out
def multplot(name,title,series,xmax,ymax,xticks,yticks,xlab,ylab,caption,thresholds=()):
 X=lambda v:95+750*v/xmax;Y=lambda v:300-220*v/ymax
 b=rect(95,80,750,220,'#fff',L,3)
 for v in xticks:b+=line(X(v),80,X(v),300,L,1)+txt(X(v),321,f'{v:g}',15,M,400,'middle')
 for v in yticks:b+=line(95,Y(v),845,Y(v),L,1)+txt(85,Y(v)+4,f'{v:g}',15,M,400,'end')
 b+=txt(95,69,ylab,14,M,600)+txt(845,342,xlab,14,M,600,'end')
 for k,(lab,points,c) in enumerate(series):
  b+=path('M'+'L'.join(f'{X(x):.2f} {Y(y):.2f}' for x,y in points),c,3)
  xx=95+(k%3)*250;yy=365+(k//3)*26
  b+=line(xx,yy,xx+29,yy,c,3)+txt(xx+36,yy+5,lab,15,I,600)
 for val,lab,c in thresholds:
  b+=line(95,Y(val),845,Y(val),c,2,False,True)+txt(103,Y(val)-7,lab,14,c,700)
 panel(name,title,448,b,caption)
series=[(n,[(t,excursion(.14,c,t)[3]) for t in [i/10 for i in range(161)]],co) for n,c,co in zip(names,CAPS,colors)]
multplot('excursion-curves','Displacement grows quadratically during a constant pulse',series+[('Unopposed',[(i/10,excursion(.14,0,i/10)[3]) for i in range(161)],M)],16,6,[0,4,8,12,16],[0,1,2,3,4,5,6],'Time (s)','Displacement (m)','Scalar ideal model; 0.14 N constant pulse, 95% opposing capacity.')
multplot('threshold-crossing','Old and new tracking thresholds: explanatory comparison',series[1:],16,3.2,[0,4,8,12,16],[0,1,2,3],'Time (s)','Displacement (m)','Reference held fixed here. Actual tracking error and safe clearance may differ.',[(1,'Old 1 m',O),(2,'New 2 m',R)])
panel('braking-after-pulse','The end of a pulse is not the end of travel',344,
 line(85,184,835,184,M,2,True)+bot(95,184,0,28)+bot(575,184,0,28)+bot(807,184,0,28)+line(130,129,543,129,O,4,True)+label(337,109,'1.806 m during pulse',O)+line(608,129,775,129,B,4,True)+label(700,102,'0.866 m brake',B)+label(95,250,'Start at rest')+label(575,250,'Pulse ends')+label(807,250,'Stops')+label(575,280,'v ≈ 0.226 m/s',R),
 'Ideal isolated Y example: total ≈ 2.67 m; no walls, baseline or other forces.')
chain('recovery-loop','Bounded recovery is different from ignoring error',[
 ('Detect',['Large error','or failure'],R),('Brake',['Control motion','with fresh state'],O),('Assess',['Space, time,','safe return'],B),('Return / abort',['Bounded','policy'],G)],'Conceptual sequence; do not infer guaranteed recovery or safe motion.')
panel('kpr-timeline','First move is interrupted by a newer action goal',330,
 line(75,175,835,175,M,2,True)+circ(135,175,8,B,B)+circ(410,175,8,R,R)+circ(765,175,8,G,G)+label(135,212,'First goal')+label(410,212,'KPR preempts',R)+label(765,212,'Retry',G)+line(145,120,397,120,O,3,True)+label(270,100,'~8 ms',O)+line(423,120,755,120,G,3,True)+label(590,100,'Nominal 0.5 s wait',G)+label(410,258,'Result 1: terminated / aborted',R),
 'Nonlinear schematic time scale; exact latency and result semantics require source verification.')
pair('kpr-paths','One preemption, two control paths',('Stock JAXA',['Move goal aborted','Check action result','Bounded retry'],B),('Custom fan path',['Possible stock wake-up','Monitor status','Bounded standby retry'],O),'Fan re-engagement branch was offline insurance in the source account.')
tab('kpr-evidence','Reported KPR trials: evidence versus insurance',['Run','First move','Outcome'],[
 ('W1','6/6 aborted','6 lost first CP'),('W2','3/3 aborted','3 retries succeeded'),('W6/W7 fan','No wake-up warnings','Trigger unobserved')],[185,302,365],'Source observations; small samples do not establish universal success probability.')
plot('drag-curve','Drag rises with squared relative air speed',[('Square-law estimate',[(i/100,.027000*(i/100/1.1)**2*1000) for i in range(111)],B)],1.1,30,[0,.25,.5,.75,1.1],[0,5,10,15,20,25,30],'Relative speed (m/s)','Drag (mN)','Same density, area and Cd; at 0.25 m/s: ~1.395 mN.',[(.25,.027*(.25/1.1)**2*1000,O),(1.1,27,R)])
measurebar('drag-comparison','Cruise drag is small compared with pulse force',[
 ('Cruise drag',1.3946,'1.395',B),('Gravity baseline norm',11.886,'11.89',G),('Planned push example',110,'110',O),('Peak pulse component',141.8256,'141.83',R)],150,'Common force scale in mN; magnitude comparison under stated assumptions.')
panel('rtf-clocks','One laptop second advances two different simulations',305,
 label(150,91,'Wall clock')+rect(300,72,500,36,'#dce9fb',B,6)+label(550,97,'1.00 s',B)+label(150,157,'Local r = 0.5')+rect(300,138,250,36,'#e3f1e8',G,6)+label(425,163,'0.50 sim-s',G)+label(150,223,'Web r = 0.36')+rect(300,204,180,36,'#fce6c9',O,6)+label(390,229,'0.36 sim-s',O),'RTF = sim elapsed / wall elapsed.')
measurebar('control-rate','50 Hz in simulated time: average wall update rate',[
 ('RTF 1.00',50,'50 Hz',G),('RTF 0.50',25,'25 Hz',B),('RTF 0.36',18,'18 Hz',O)],50,'Assuming the loop and simulation clock actually remain aligned.')
measurebar('watchdog-budget','A 300 sim-s mission plus 12 sim-s startup',[
 ('Default watchdog',600,'600 s',R),('Local r=0.5 total',624,'624 s',B),('12-minute watchdog',720,'720 s',G),('Web r=0.36 total',312/.36,'867 s',O)],880,'Local 12m gives 96 s slack in this example; not sufficient at r=0.36.')
tab('trace-format','Each recording row carries time and three axes',['Gravity time','gx (m/s²)','gy (m/s²)','gz (m/s²)'],[
 ('32.137','−0.039497','≈0.0021','≈0.0021'),('33.137','−0.039497','≈0.0021','≈0.0021')],[215,215,210,212],'Example from supplied plateau; other two axes assumed typical baseline, not full raw rows.')
# time spans and markers: pulse duration visually marked, direction and labels table below timeline
b=rect(90,75,745,230,'#fff',L,5)
for t in [0,60,120,180,240,300]:
 x=90+745*t/300;b+=line(x,75,x,305,L,1)+label(x,330,str(t),M)
for axis,y,co in [(0,120,B),(1,190,O),(2,260,G)]:
 b+=txt(25,y+6,['gx','gy','gz'][axis],17,co,700)+line(90,y,835,y,M,1)
 for start,d,k,v in PULSES:
  if k==axis:
   x=90+745*start/300;dx=745*d/300
   b+=rect(x,y-17 if v>0 else y,dx,17,co,co,1)
   b+=txt(x+dx/2,y-23 if v>0 else y+34,f'{start}',13,co,600,'middle')
panel('run1-pulses','Nine source-reported pulse plateaus, three axes',377,b,'Time (s), rounded bin starts. Above line positive; below negative. Width = duration.')
panel('pulse-sampling','Five held values cover five one-second intervals',292,
 ''.join(rect(85+i*145,96,145,60,P,B,3)+label(157+i*145,132,'−0.039497',B)+label(85+i*145,204,f'{32+i}.137') for i in range(5))+
 label(810,204,'37.137')+line(85,230,810,230,O,3,True)+label(450,259,'5 s held plateau',O),
 'Five points span four timestamp differences; last value held to 37.137 s.')
plot('five-second-pulse','+Y example: fighting cuts excursion about 3.92×',[('Unopposed',[(i/20,.5*.039497*(i/20)**2) for i in range(101)],R),('95% Y capacity',[(i/20,excursion(.039497*MASS,.0996,i/20)[3]) for i in range(101)],B)],5,.55,[0,1,2,3,4,5],[0,.1,.2,.3,.4,.5],'Time (s)','Displacement (m)','Constant dominant force, initial rest, aligned body Y; other components ignored.',[(5,.4937125,R),(5,excursion(.039497*MASS,.0996,5)[3],B)])
panel('align-clocks','Two time origins must be aligned before causation',325,
 line(70,125,840,125,M,2,True)+line(70,225,840,225,M,2,True)+label(130,101,'Gravity clock')+label(130,201,'Mission clock')+
 line(238,125,238,225,G,2,False,True)+label(238,150,'10 s',G)+label(238,252,'0 s',G)+rect(545,105,88,38,P,B,4)+label(589,94,'32–37 s',B)+rect(545,205,88,38,P,B,4)+label(589,194,'22–27 s',B)+line(545,145,545,203,B,2,False,True)+line(633,145,633,203,B,2,False,True)+circ(815,225,7,R,R)+label(806,251,'37.5 s',R),
 'Illustrative offset = 10 s. Obtain actual Mission Start from logs.')
panel('floor-clearance','A tiny skin-to-deck gap changes the problem',333,
 rect(86,255,727,32,'#9ba7b5',M,4)+bot(375,172,0,75)+line(475,172,475,255,M,2,True)+txt(497,186,'Centre h = 104 mm',19,I,600)+line(375,172,375,247,B,3,True)+label(281,210,'R = 100 mm',B)+line(375,247,375,255,R,3)+line(379,251,540,240,R,2)+txt(555,245,'Gap = 4 mm',20,R,700)+txt(450,276,'Deck surface',17,'#fff',700,'middle'),
 'Schematic, not to scale. Radius approximation, not actual collision geometry.')
panel('contact-mechanism','Downward force can create contact and spin',349,
 rect(70,242,770,30,'#9ba7b5',M,4)+bot(217,120,0,42)+arrowvec(217,120,-90,94,R)+label(217,73,'Downward push',R)+bot(452,200,15,42)+circ(452,242,6,R,R)+line(452,242,452,171,G,3,True)+label(452,292,'Contact impulse',G)+bot(710,186,-70,42)+angle_arc(710,186,68,0,105,O)+label(710,104,'Spin',O),
 'Conceptual mechanism, not a reconstructed W10 trajectory.')
pair('replay-modes','Old synthetic pattern vs recorded replay',('Historic 1-D',['gx varies; ISS Y force','Easy and interpretable','Cannot model Z pulses'],O),('3-D replay',['Read gx, gy, gz','Map axes + scale','Preserve phase / run identity'],B),'Recording sequence is not automatically a continuous real mission.')
panel('phase-replay','Start phase selects where replay enters the sequence',312,
 ''.join(rect(75+i*150,105,150,55,[P,'#fce6c9','#e3f1e8','#fce6c9',P][i],L,4)+label(150+i*150,138,'Segment '+str(i+1)) for i in range(5))+
 ''.join(line(75+i*150,85,75+i*150,103,B,2,True)+label(75+i*150,74,str(i+1),B) for i in range(5))+
 path('M825 167 Q850 226 750 226 L145 226 Q75 226 75 170',M,3,True)+label(450,258,'Modulo wraps around',O),
 'Five evenly spaced start phases are illustrative; file boundaries can introduce artifacts.')
chain('dryrun-pipeline','Dry-run architecture: isolated, adjustable behaviors',[('Command',['Main rate','advances sim'],B),('Physics',['Replay gravity','and motion'],G),('KPR',['Scheduled','event'],O),('Judge model',['Hold / lag','parameters'],R)],'Background waits must not accidentally advance virtual time.')
pair('publisher-evidence','P1: inspect publishers before blaming interference',('Hypothesis',['Extra node overriding','/ctl/wrench','at 50 Hz'],R),('Observed in P1',['/krpc_user and /ctl_only','ctl_only reportedly silent','Extra publisher disfavored'],G),'Bounded by the interval and logs inspected.')
chain('discovery-sequence','From symptom to a disturbance model',[('W6 symptom',['Handback','174 mN'],R),('P1 probe',['Inspect','publishers'],B),('/rosout',['Find gravity','changes'],O),('Model',['Historic','1-D pattern'],G)],'Source-reported investigation.')
panel('one-vs-three','A one-axis model cannot explain every disturbance',314,
 rect(24,76,414,190)+rect(462,76,414,190)+label(231,105,'1-D model',O)+label(669,105,'3-D recording',B)+bot(231,175,0,34)+arrowvec(231,175,0,116,O)+label(231,246,'Only one axis')+bot(669,175,0,34)+arrowvec(669,175,0,110,B)+arrowvec(669,175,90,58,G)+arrowvec(669,175,-45,78,R)+label(669,246,'X, Y and Z components'),
 'Schematic axes; real frame mapping is defined in Section 3.')
tab('replay-validation','S6: reported W10 failure replay',['Measure','Web','Offline replay','Difference'],[
 ('Excursion','0.13 m','0.13 m','Same at rounding'),('Attitude change','60°','61°','1°')],[230,190,202,230],'Source-reported matching failure signature, not comprehensive validation.')
chain('evidence-workflow','Reproduce before fixing',[('Observe',['Collect','evidence'],B),('Hypothesize',['Test cheap','explanation'],O),('Model',['Replay','failure'],R),('Compare',['Paired runs','then confirm'],G)],'Hold out unseen conditions for generalization checks.')
# table visual: shorter labels, source semantics
tab('fidelity-ledger','Choose the test with the required fidelity',['Layer','Gravity','KPR','Airflow','Contact','Judge'],[
 ('Offline rules','—','—','—','—','Rules'),('Kinematic','—','Opt','—','—','Fake'),('ib2sim','Replay','Opt','—','Model','Fake'),('Local Gazebo','—','—','—','Mesh','Real'),('Web','Yes','Yes','Yes','Yes','Real')],[210,135,105,120,135,147],'Source environment account. “Real” = actual packaged judge in that layer.')
chain('test-workflow','Validation layers are complementary',[('Offline',['Planner /','rules'],B),('Dry run',['Logic /','robustness'],G),('Local',['Actual judge','and mesh'],O),('Web',['Confirm','conditions'],R)],'Select based on the claim; no single run proves future universal success.')
panel('pulse-counting','Counting jumps is not counting pulses',309,
 path('M80 210 L220 210 L220 110 L590 110 L590 210 L820 210',B,4)+line(220,84,220,230,R,2,False,True)+line(590,84,590,230,R,2,False,True)+label(220,75,'Rising edge',R)+label(590,75,'Falling edge',R)+label(405,155,'One active plateau',G)+label(450,270,'Two large jumps ≠ two pulses',O),
 'Define threshold relative to baseline and merge intervals appropriately.')
trio('takeaways','Three remedies, plus disciplined timing',[
 ('Gravity',['Authority limits','Brake / recover'],R),('KPR',['Ownership check','Bounded retry'],O),('Airflow',['Model relative speed','Quantify impact'],B)],'Use the declared hold and correct clocks; verify each result in the appropriate layer.')
pair('next-validation','Two validation questions for Module 3.5',('Nominal motion',['Leg time agreement','−0.2 to +0.1 s','Supports nominal fidelity'],B),('Failure dynamics',['0.13 m vs 0.13 m','60° vs 61°','Supports failure replay'],G),'Source-reported values. Neither alone certifies the full simulator.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs')
