"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-4.2'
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
# Generic fiducial symbol: not a decodable physical marker.
def mark(x,y,size=45,offset=0):
 return f'<g transform="translate({x} {y}) rotate({offset})">'+rect(-size/2,-size/2,size,size,'#fff',I,3)+rect(-size*.32,-size*.32,size*.24,size*.24,I,I,0)+rect(size*.08,-size*.32,size*.24,size*.24,I,I,0)+rect(-size*.32,size*.08,size*.24,size*.24,I,I,0)+circ(size*.19,size*.19,size*.1,I,I)+'</g>'
def fview(x,y,w,h,dx=0,rot=0):
 cx=x+w/2;cy=y+h/2
 return rect(x,y,w,h,'#e8eef4',M,7)+line(cx,y+10,cx,y+h-10,L,2)+line(x+10,cy,x+w-10,cy,L,2)+mark(cx+dx,cy,52,rot)+circ(cx,cy,3,O,O)
def bands_plot(name,title,values,labels,unit,caption):
 w=776;x=60;y=112;h=64;colors=[G,B,O,R]
 body=''
 for i in range(4):
  body+=rect(x+i*w/4,y,w/4,h,colors[i],colors[i],0)+txt(x+(i+.5)*w/4,y+39,labels[i],20,'white',700,'middle')
 for i,v in enumerate(values):body+=line(x+(i+1)*w/4,y+h,x+(i+1)*w/4,y+h+10,M,2)+txt(x+(i+1)*w/4,y+h+32,str(v),17,I,600,'middle')
 body+=txt(x,y+h+32,'0',17,I,600,'middle')+txt(840,228,unit,15,M,600,'end')
 panel(name,title,282,body,caption)
# All sketches and charts are original and represent the illustrative model, not logs.
pair('instant-vs-hold','Passing now is not enough',('At report',['90 mm ≤ 100 mm','Instant grade: Lv3'],G),('At last sample',['118 mm > 100 mm','Hold grade: Lv2'],R),'Illustrative otherwise-perfect pose; the real judge evaluates a later window.')
pair('checkpoint-vs-goal','Checkpoint report vs final goal',('Checkpoint report',['Pose hold + result','Accepted checkpoint ID'],B),('Final goal',['Goal pose hold','All checkpoint IDs present'],G),'Goal acceptance and all-perfect bonus are different concepts.')
panel('stale-pose','A stale observation hides 2 mm of drift',300,
 line(75,154,820,154,M,3,True)+circ(300,154,25,P,B)+circ(460,154,25,'#e9f5ee',G)+line(333,154,425,154,O,4,True)+label(300,207,'90 mm observed',B)+label(460,115,'92 mm now',G)+label(380,140,'+2 mm',O)+line(690,98,690,226,R,3,dash=True)+label(690,87,'100 mm boundary',R)+label(380,264,'20 mm/s × 0.1 s = 2 mm',I),'Not to scale; robot centres and distances from hover centre are represented on one axis.')
plot('drift-curve','The predicted distance crosses Lv3 before the hold ends',[
 ('Outward drift',[(0,92),(.3,98),(1.3,118)],B),('Lv3 limit',[(0,100),(1.5,100)],R)],1.5,130,[0,.3,.5,1,1.3,1.5],[0,25,50,75,100,125],'Time since report (s)','Distance (mm)','Lag 0.3 s; nominal window ends at 1.3 s.',[(.3,98,O),(1.3,118,R)])
pair('two-guards','Two independent reasons to wait',('Geometry guard',['90 mm > 50 mm','Distance not safe'],R),('Speed guard',['20 mm/s > 10 mm/s','Not settled'],R),'Even one failed predicate blocks the illustrated settled-report policy.')
trio('three-questions','Before requesting a grade',[
 ('What?',['scorer.evaluate','Grade the pose'],B),('When?',['Lag + hold','Find sample times'],O),('Where?',['Prediction + margins','Actual future pose'],G)],'Each question is distinct; a local grade is only one input.')
panel('burst-frames','Every sampled frame must pass',345,
 ''.join(fview(25+i*175,84,165,150,dx,ang)+label(107+i*175,258,f'Frame {i+1}: Lv{lv}',G if lv==3 else R) for i,(dx,ang,lv) in enumerate([(0,0,3),(0,2,3),(37,20,2),(0,0,3),(0,0,3)]))+label(450,300,'Minimum = Lv2',R),'Conceptual viewfinder sketch; grading evaluates geometry, not photographic blur.')
panel('margin-envelope','A bound is not an aiming target',325,
 circ(275,180,110,'#eaf1fc',B)+circ(275,180,55,'#e9f5ee',G)+circ(275,180,5,G,G)+circ(328,180,8,O,O)+line(275,180,385,180,B,2,True)+label(275,65,'100 mm Lv3 zone',B)+label(275,249,'50 mm guard',G)+card(485,96,390,140,'Aim at the centre',['Initial spare at 3 mm: 97 mm','Initial spare at 50 mm: 50 mm','Allow for later motion'],O),'Plan toward the centre. The circles represent centre-position tolerances, not the robot shell.')
chain('mirror-contract','Separate the pose grade from the mission',[
 ('Nav + course',['Authorized data'],B),('Metrics',['d, centering, roll'],O),('Classify',['Grade each'],G),('Minimum',['Instant level'],G)],'Hold, locking, clock, goal gate and points are separate.')
tab('metric-minimum','One weak metric determines the final level',['Metric','Measurement','Level'],[['Distance','80 mm','Lv3'],['Centering','12°','Lv2'],['Roll','4°','Lv3'],['Combined','Minimum','Lv2']],[300,280,270],'Illustrative thresholds 100 mm and 10° for Lv3.')
panel('paired-evaluation','Same authorized fixtures, two independent evaluators',370,
 node(315,69,270,64,'Identical test pose','Course + nav',B)+line(407,133,215,176,B,3,True)+line(493,133,685,176,B,3,True)+node(57,177,315,70,'Permitted referee','Offline evaluator',G)+node(528,177,315,70,'Local scorer','Offline mirror',O)+line(215,247,385,281,M,3,True)+line(685,247,515,281,M,3,True)+node(310,282,280,56,'Compare','Discrete + numerical',G),'Only if actual source is authorized; bundled lab uses a synthetic referee.')
chain('four-stubs','Load definitions without bringing up ROS',[
 ('Module names',['sys.modules'],B),('Message types',['Pose, Navigation'],G),('Clock',['Fixed to_sec()'],O),('runpy',['Non-main name'],B)],'Top-level code still executes: isolate and trust the fixture.')
pair('constructor-bypass','Allocate the test object without starting ROS',('Ordinary construction',['Referee(...)','Calls __init__','May start node'],R),('Offline fixture',['object.__new__(Referee)','Inject required fields','Call selected method'],G),'The bypass skips initialization, not all other code; provide complete test state.')
panel('same-band-different-number','Same grade does not prove identical mathematics',325,
 line(110,177,795,177,M,3,True)+rect(110,148,570,58,'#e9f5ee',G,3)+line(680,128,680,218,R,2)+label(753,116,'100 mm limit',R)+circ(515,177,8,B,B)+circ(674,177,8,O,O)+label(515,233,'71 mm',B)+label(674,258,'99 mm',O)+line(522,130,668,130,O,3,True)+label(577,96,'28 mm mismatch',O)+label(185,182,'Lv3 band',G),'Two correct-looking grades with different values fail the continuous comparison.')
pair('pose-populations','Exercise both nearby and wild attitudes',('80% near',['Perturb target q','World-frame left multiply','Realistic local errors'],B),('20% wild',['Normalized Gaussian q','Broad attitudes','Stress sign and angle wrap'],O),'Position offsets sampled independently from the stated cube.')
panel('cube-spheres','Uniform offsets in a 0.7 m cube',350,
 polygon([(100,250),(330,250),(440,170),(210,170)],'#eef4fc',B)+polygon([(100,250),(100,110),(330,110),(330,250)],'#e6effa',B)+polygon([(330,110),(440,30+0+0+0+40),(440,170),(330,250)],'#dce9fb',B)+circ(215,180,59,'#e9f5ee',G)+circ(215,180,20,'#fff3dc',O)+label(215,272,'Cube side 0.70 m',B)+card(485,90,390,175,'Volume ratio',['Small sphere r = 0.10 m','Large sphere r = 0.30 m','P = sphere volume / cube volume'],G),'Schematic projection, radii illustrated rather than drawn as an exact 3D projection.')
bars('coverage-bars','Distance-only coverage of the random offset test',[('Inside 0.10 m',1.2212,'1.22%',G),('Inside 0.30 m',32.973,'32.97%',B),('Outside 0.30 m',67.027,'67.03%',R)],'%',100,'Overlapping categories: the small sphere is contained within the large sphere.')
pair('two-test-regimes','Broad equivalence and targeted aiming',('6,480 random poses',['All levels, including 0','Discrete AND continuous','Source-reported result'],B),('Distance-valid poses',['Recompute aim','Check centering and roll','Different coverage goal'],G),'Add exact edge cases; finite random tests cannot prove universal equivalence.')
def timeline(name,title,rows,caption):
 body='';X=lambda t:165+155*t
 for i,(lab,start,end,reply) in enumerate(rows):
  y=106+i*105
  body+=txt(20,y+7,lab,18,I,700)+line(X(0),y,X(4.4),y,M,2,True)+rect(X(start),y-22,(end-start)*155,44,'#d6f0dc',G,4)+circ(X(0),y,5,B,B)+circ(X(reply),y,6,O,O)+txt(X(start)-4,y-31,f'{start:g} s',16,G,700,'end')+txt(X(end)+4,y-31,f'{end:g} s',16,G,700,'start')+txt(X(reply),y+42,f'Reply {reply:g} s',15,O,600,'middle')
 for t in [0,1,2,3,4]:body+=txt(X(t),96+len(rows)*105,f'{t} s',15,M,400,'middle')
 panel(name,title,160+len(rows)*105,body,caption)
timeline('hold-timeline','Normal report: lag, sample interval, reply',[('Normal',.3,1.3,1.5)],'Green = sample window; time zero = report; orange = nominal reply.')
timeline('first-window','First-report delay shifts the sampling window',[('Normal',.3,1.3,1.5),('First',3,4,4.2)],'Both holds last 1.0 s; first report nominal exposure 4.0 / 1.3 = 3.08×.')
chain('sample-reducer','What happens on each judge tick',[
 ('Sample',['Last nav'],B),('Grade',['Evaluate pose'],G),('Reduce',['min(level)'],R),('Diagnose',['max(d), max(angle)'],O),('Deliver',['At fire time'],G)],'Discrete samples, not guaranteed continuous observation.')
panel('worst-sample','A later perfect sample cannot undo an earlier demotion',335,
 ''.join(rect(32+i*168,92,148,62,'#e7f4ec' if v==3 else '#fbe8e6',G if v==3 else R)+label(106+i*168,130,f'Lv{v}',G if v==3 else R)+label(106+i*168,192,f'Min: Lv{min([3,3,2,3,3][:i+1])}',I)+txt(106+i*168,219,f'Sample {i+1}',15,M,400,'middle') for i,v in enumerate([3,3,2,3,3]))+card(250,245,400,58,'Final = Lv2',[],R),'The maximum distance and angle may be observed at different ticks.')
panel('pulse-forces','Disturbance plus available opposing force',337,
 bot(228,158,0,40)+line(273,158,419,158,R,5,True)+line(183,158,87,158,G,5,True)+label(346,136,'0.140 N',R)+label(132,136,'0.06745 N',G)+label(230,236,'Fought net: 0.07255 N',O)+bot(640,158,0,40)+line(687,158,834,158,R,5,True)+label(760,136,'0.140 N',R)+label(668,236,'Unfought net: 0.140 N',R),'Ideal aligned constant forces; actual fan allocation and response may differ.')
def ledger():
 body=''
 X=lambda v:180+5.6*v
 for i,(lab,pulse) in enumerate([('Fought',22.107),('Unfought',42.662)]):
  y=105+i*100;body+=label(83,y+26,lab,I);s=0
  for v,c in [(50,B),(1,O),(13,'#e5a646'),(pulse,G if i==0 else R)]:
   body+=rect(X(s),y,5.6*v,45,c,c,1);s+=v
  body+=txt(X(s)+8,y+29,f'{s:.1f} mm',16,I,700)
 body+=line(X(100),75,X(100),270,R,2,dash=True)+label(X(100),65,'100 mm',R)
 for i,(t,c) in enumerate([('Offset 50',B),('Age 1',O),('Hold 13','#e5a646'),('Pulse 22 / 43',G)]):body+=rect(25+220*i,293,17,17,c,c,2)+txt(49+220*i,307,t,15,I)
 panel('margin-ledger','Fought fits; unfought exceeds the position budget',350,body,'Distance ledger in mm under the same ideal 1.4 s scalar exposure.')
ledger()
measurebar('angular-ledger','Simple angular ledger: 7.60° < 10°',[('Initial angle bound',6,'6.00°',B),('Bound + drift',7.6043,'7.60°',G),('Lv3 example limit',10,'10.00°',R)],10,'Orientation-only drift illustration; sightline changes also affect centering.')
panel('stillness-reset','A broken predicate resets the dwell timer',320,
 line(110,232,840,232,M,2,True)+rect(110,104,226,63,'#dcecdf',G)+rect(336,104,96,63,'#fbe5e2',R)+rect(432,104,294,63,'#dcecdf',G)+label(220,141,'All ready',G)+label(384,141,'Break',R)+label(580,141,'All ready again',G)+line(110,216,336,177,G,3)+line(336,177,336,216,R,3)+line(336,216,432,216,M,2)+line(432,216,726,177,G,3)+label(226,258,'Start',M)+label(385,258,'Reset',R)+label(726,258,'Dwell ≥ 0.3 s',G),'Elapsed ready time rises, resets, then rises again; timing sketch is not to scale.')
pair('spin-risk','Translation may be still while attitude drifts',('Translation',['Velocity near zero','Position test passes'],G),('Rotation',['Angular rate remains','Roll may drift 14°','Source-reported S6'],R),'Both linear and angular slow conditions are needed for settled reporting.')
chain('report-gate','Source report gate is a conjunction',[
 ('Progress',['Both axes'],B),('Safe grade',['50 mm / 6°'],G),('Slow',['Linear + angular'],O),('No pending',['One request'],B),('Dwell',['0.3 s then report'],G)],'Freshness, validity and all required fields must be verified in production.')
chain('pending-state','One request awaiting evaluation',[
 ('Ready',['Send report'],G),('Pending',['Do not duplicate'],O),('Judge hold',['Track conditions'],B),('Verdict',['Correlate ID'],G)],'Rejection and completion must be handled according to the supported protocol.')
trio('judge-guards','Pre-evaluation request checks',[
 ('Mission',['Started?','Not finished?'],B),('Checkpoint',['Known ID?','Not already passed?'],O),('Accepted',['Begin async hold','Not yet a grade'],G)],'Illustrative local dry_run guards from supplied source.')
pair('goal-gate','Goal acceptance has two prerequisites',('Goal-level check',['Positive level','Not outside outer band'],B),('Checkpoint check',['Every ID in reports','Presence is not Lv3'],G),'All-perfect bonus is a distinct condition; verify actual scoring rules.')
panel('reference-actual','The reference can be safe while the robot is not',325,
 circ(240,167,115,'#eef3fc',B)+circ(240,167,57.5,'#e9f5ee',G)+circ(240,167,4,I,I)+circ(297.5,167,8,G,G)+circ(363,167,13,'#fbe5e2',R)+line(308,167,346,167,R,3,True)+label(240,90,'100 mm',B)+label(288,233,'50 mm reference',G)+label(368,136,'107 mm actual',R)+card(485,98,390,130,'Outward tracking error',['50 mm reference','+57 mm error','=107 mm actual'],R),'One-axis example; the real error vector may point in any direction.')
pair('overlap-budget','Overlap uses the same initial reference envelope',('Settled report',['50 mm / 6° guard','Typical target centre'],G),('Pending reference',['50 mm / 6° limit','Actual tracking may differ'],O),'Both limits match in the supplied settings; not a guarantee of actual pose.')
measurebar('first-margin','Longer first-report exposure consumes margin',[('Normal drift bound',64,'64 mm',G),('First drift bound',91,'91 mm',O),('Lv3 limit',100,'100 mm',R)],100,'Initial position = 50 mm, speed 10 mm/s, navigation age 0.1 s, no pulse.')
pair('park-vs-overlap','Two policies while evaluation is pending',('Hold at checkpoint',['Reference stays near centre','More distance margin'],G),('Advance reference',['May save time','Tracking error consumes margin'],O),'The supplied policy disables first-report overlap.')
panel('fly-through','Moving through the centreline at 80 mm/s',340,
 rect(115,122,670,80,'#e9f5ee',G,4)+line(115,162,815,162,M,2,True)+line(450,114,450,213,M,2)+line(165,162,514,162,B,4,True)+circ(165,162,8,B,B)+circ(246,162,6,O,O)+circ(514,162,8,G,G)+label(165,100,'Report −85 mm',B)+label(246,245,'Start −61 mm',O)+label(514,100,'End +19 mm',G)+label(450,245,'Centre',I)+label(115,280,'−100',M)+label(785,280,'+100 mm',M)+label(450,305,'Travel to end: 104 mm',I),'Centerline slice of a sphere, at nominal normal-report sample times.')
panel('fly-through-plot','Nominal signed path during the normal hold',404,
 rect(90,80,750,230,'#fff',L,4)+rect(90+750*.3/1.5,80,750*1/1.5,230,'#e9f5ee','#e9f5ee',0)+''.join(line(90,195-v*1.05,840,195-v*1.05,L,1)+txt(80,200-v*1.05,f'{v}',15,M,400,'end') for v in [-100,-50,0,50,100])+line(90,89.999,840,89.999,R,2,dash=True)+line(90,300,840,300,R,2,dash=True)+line(90,284.25,840,158.25,B,3)+circ(240,259.05,5,O,O)+circ(740,175.05,5,G,G)+label(270,281,'−61',O)+label(740,151,'+19',G)+txt(90,69,'Signed offset (mm)',15,M,600)+''.join(txt(90+750*v/1.5,333,str(v),15,M,400,'middle') for v in [0,.3,1,1.3,1.5])+label(450,369,'Time since report (s) · green = samples',I),'Both nominal sampled endpoints are inside ±100 mm; no tracking/attitude errors included.')
panel('chord-geometry','Lateral displacement shortens the valid path',365,
 circ(260,195,122,'#eaf1fc',B)+line(138,195,382,195,B,2,dash=True)+line(162.4,121.8,357.6,121.8,G,5)+line(260,195,260,121.8,O,3,True)+line(260,195,357.6,121.8,B,2)+label(310,174,'R',B)+label(240,160,'b',O)+label(310,108,'h',G)+card(470,95,400,170,'Half-width along path',['h = √(R² − b²)','R = 100 mm, b = 60 mm','h = 80 mm','A −85 mm report is outside'],G),'Sphere cross section shown to scale. Additional tracking/time/angle limits can tighten the bound.')
pair('data-boundary','Mission inputs must be authorized',('Allowed per notes',['Navigation and course data','Connection bookkeeping','Verify current rules'],G),('Do not access',['Hidden simulator truth','Private disturbance state','Unauthorized diagnostics'],R),'An observed flag is not an authorization policy.')
measurebar('stop-vs-ramp','Reported worst distance with no pulses',[('Hard stop',72,'72 mm',R),('Smooth ramp',27,'27 mm',G),('Illustrative Lv3 limit',100,'100 mm',B)],100,'Source-reported maxima; angles respectively 8.2° and 5.8°, not universal bounds.')
panel('perfect-run-rates','Reported S9 perfect-run counts (200 each)',325,
 card(24,75,414,167,'Hold first',['199 perfect / 200','1 imperfect (0.5%)','Baseline'],G)+card(462,75,414,167,'Overlap first',['198 perfect / 200','2 imperfect (1.0%)','+0.24 pt reported mean'],O)+label(450,286,'One extra failure = +0.5 percentage points',R),'Finite-sample point estimates; compare on paired conditions and actual score rules.')
pair('risk-arithmetic','A cost example is not automatically a net mean',('If +0.24 is gross',['Incremental risk × cost','0.005 × 59 = 0.295','Net = −0.055 pt'],O),('If +0.24 is observed',['Already includes failures','Do not subtract again','Reliability can still reject'],G),'Assumes a 59-point conditional failure cost; verify actual score rules.')
bars('round-risk','Probability of ≥1 failure in 10 independent runs',[('p = 0.5% per run',4.889,'4.89%',G),('p = 1.0% per run',9.562,'9.56%',O)],'%',12,'Illustrative independent constant-risk model, not a competition prediction.')
trio('acceptance-rule','Accept mean improvement only with reliability',[
 ('Mean',['Higher score'],B),('Reliability',['No extra imperfect runs','No extra hand-backs'],O),('Margins',['Worst pose acceptable','Verified constraints'],G)],'All are required in the source-reported selection policy.')
chain('next-link','Registration alone is not application readiness',[
 ('Registered',['ROS discovery'],B),('Connected',['Transport ready?'],O),('Mission state',['Started?'],G),('Report',['Correctly delivered'],G)],'Module 4.3: distinguish discovery from readiness.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs.')
