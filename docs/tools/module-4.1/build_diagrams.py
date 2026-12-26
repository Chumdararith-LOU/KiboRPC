"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-4.1'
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
trio('three-exams','One checkpoint, three separate tests',[
 ('Distance',['Hover centre error','Metres','Not marker distance'],B),('Centering',['Camera points at target','Degrees','Forward vs sightline'],G),('Roll',['Twist about sightline','Degrees','Reference alignment'],O)],'The final grade depends on every required metric.')
panel('camera-comparison','A centered target can still have the wrong roll',340,
 fview(35,85,260,170,0,0)+fview(320,85,260,170,74,0)+fview(605,85,260,170,0,25)+label(165,291,'Centered and aligned',G)+label(450,291,'Off-center',O)+label(735,291,'Centered but tilted',R),'Conceptual viewfinder examples; symbols are illustrative, not actual Kibo markers.')
panel('checkpoint-geometry','Hover at c; aim toward the marker m',330,
 rect(778,80,45,196,'#aab6c6',M,5)+mark(778,165,58)+bot(260,165,0,38)+circ(260,165,73,'none',B)+circ(260,165,4,B,B)+bot(380,220,-9,32)+line(380,220,771,167,G,4,True)+line(260,165,380,220,O,3,True)+line(260,165,740,165,M,2,dash=True)+label(260,76,'Desired hover c',B)+label(380,281,'Actual centre p',O)+label(703,124,'Marker m',G)+label(574,224,'Sightline m − p',G),'Positions and radius enlarged for teaching; physical standoff is course-specific.')
panel('json-anatomy','Read checkpoint fields as physical quantities',386,
 card(24,78,410,115,'checkpoint_id',['Identify checkpoint to report','position → desired centre c'],B)+card(466,78,410,115,'marker_pose',['position → visual target m','Not hover point'],G)+card(24,208,410,131,'score_bands',['Distance threshold / level','Units: m'],O)+card(466,208,410,131,'attitude',['quaternion → q*','centering_bands, roll_bands','Units: degrees for bands'],B),'Illustrative schema matching the supplied excerpt; verify exact serialization.')
chain('rubric-envelope','Course service supplies geometry and grading rubric',[
 ('Mission API',['Checkpoint list'],B),('Course loader',['Resolve fields'],O),('Spec',['c, m, q* + bands'],G),('Scorer',['Estimated pose'],B),('Grade',['Minimum'],G)],'Do not hard-code official thresholds from the teaching defaults.')
bands_plot('distance-bands','Default illustrative distance thresholds',[.10,.20,.30],['Lv3','Lv2','Lv1','0'],'metres','Threshold endpoints belong to the band on their left; the failure region extends beyond 0.30 m.')
bands_plot('angle-bands','Default illustrative angular thresholds',[10,20,30],['Lv3','Lv2','Lv1','0'],'degrees','Used separately for centering and roll in examples; actual course bands may differ.')
panel('distance-vector','Measure distance to the hover centre, not the marker',320,
 grid(85,71,722,208,40)+circ(280,185,60,'none',G)+circ(280,185,8,G,G)+bot(445,124,0,30)+line(280,185,445,124,O,4,True)+label(280,265,'Target c',G)+label(445,84,'Actual p',B)+label(407,198,'d = ‖p − c‖',O)+mark(745,165,53)+label(745,221,'Marker m',M),'Grid is schematic, not a scale drawing of target radii.')
panel('distance-triangle','A 3–4–5 cm right triangle',320,
 line(185,226,485,226,B,4,True)+line(485,226,485,66,G,4,True)+line(185,226,485,66,O,4,True)+circ(185,226,6,B,B)+circ(485,66,6,O,O)+label(332,250,'3 cm along X',B)+label(615,143,'4 cm along Y',G)+label(305,113,'5 cm direct distance',O)+label(450,286,'√(0.03² + 0.04²) = 0.05 m',I),'Axis lengths labeled; drawn triangle not to physical scale.')
panel('distance-3d','Three individually small axis errors can exceed the sphere',325,
 polygon([(110,235),(370,235),(520,180),(260,150)],'#eef4fc',B)+polygon([(110,235),(110,125),(370,125),(370,235)],'#edf4fc',B)+polygon([(370,125),(520,70),(520,180),(370,235)],'#dce9fb',B)+line(110,235,520,70,O,4,True)+label(230,258,'6 cm',B)+label(500,215,'6 cm',B)+label(87,174,'6 cm',B)+card(574,91,300,148,'3D length',['√3 × 6 cm','= 10.392 cm','Outside 10 cm sphere'],R),'Each axis individually passes 10 cm, but Euclidean distance fails Lv3.')
panel('centering-vectors','Centering is the angle between two unit vectors',330,
 bot(190,195,0,36)+line(190,195,690,195,B,5,True)+line(190,195,741,100,G,4,True)+mark(763,96,54)+angle_arc(190,195,130,0,10,O)+label(379,169,'θc',O)+label(578,223,'Camera forward f',B)+label(569,107,'Line of sight v',G)+label(190,269,'Robot p',I),'Small angle enlarged in the drawing; both directions must be in one frame.')
panel('dot-angle','The dot product encodes the angle',305,
 ''.join(rect(24+i*288,76,276,174)+circ(157+i*288,147,4,M,M)+arrowvec(157+i*288,147,0,73,B)+arrowvec(157+i*288,147,ang,73,G)+label(157+i*288,211,angstr,c)+label(157+i*288,236,cosstr,M) for i,(ang,angstr,cosstr,c) in enumerate([(0,'0°','dot = +1',G),(90,'90°','dot = 0',O),(180,'180°','dot = −1',R)])),'Normalize vectors; clamp tiny floating-point excursions before acos.')
panel('drift-aim','A 9 cm lateral drift makes the nominal aim miss',347,
 rect(782,75,33,219,'#aab6c6',M)+mark(782,129,50)+circ(180,129,6,G,G)+bot(180,236,0,31)+line(180,129,782,129,M,2,dash=True)+line(180,236,781,236,B,4,True)+line(180,236,770,131,G,4,True)+line(180,129,180,236,O,2)+label(120,183,'9 cm',O)+label(470,106,'50 cm axial distance',I)+angle_arc(180,236,120,0,10.204,O)+label(339,216,'10.2°',O)+label(539,266,'Nominal camera ray',B),'The displacement is 0.09 m (Lv3); centering is about 10.204° (Lv2).')
plot('centering-curve','Short standoff amplifies angular error',[
 ('0.50 m axial range',[(i/100,math.degrees(math.atan2(i/100,.5))) for i in range(21)],B),('10° Lv3 example',[(0,10),(.2,10)],R)],.2,25,[0,.05,.10,.15,.2],[0,5,10,15,20,25],'lateral offset (m)','centering (°)','Default example boundary at lateral offset 0.08816 m.',[(.09,math.degrees(math.atan2(.09,.5)),O)])
panel('roll-comparison','Rotation about the sightline changes roll, not aim',325,
 fview(76,80,304,175,0,0)+fview(519,80,304,175,0,25)+line(384,166,515,166,O,3,True)+label(450,143,'+25°',O)+label(228,286,'Reference aligned',G)+label(671,286,'Same centre, rolled',R),'Viewfinder symbols for explanation; orientation reference is course-defined.')
panel('twist-projection','Project quaternion vector part onto sight axis',320,
 ax(290,190,0,130,M,'')+line(290,190,495,81,B,4,True)+line(495,81,495,190,M,2,dash=True)+line(290,190,495,190,G,5,True)+label(506,72,'v_q',B)+label(425,219,'v_q · view',G)+card(580,95,295,158,'Twist angle',['2 atan2(projection, w)','Convert to degrees','Undefined if both zero'],O),'3D projection represented in a plane; absolute quaternion twists are source-defined.')
pair('quaternion-roll','Pure roll around +X: subtract target twist',
 ('Actual +25°',['q = (0.976296,','0.216440, 0, 0)','twist = 25°'],B),('Target +5°',['q* = (0.999048,','0.043619, 0, 0)','twist = 5°'],G),'Roll error = |wrap(25° − 5°)| = 20°; wxyz convention.')
panel('wrap-circle','359° and 1° are close on a circle',360,
 circ(310,192,104,'#fff',L)+line(310,192,414,192,M,2,dash=True)+line(310,192,413.94,193.82,B,3,True)+line(310,192,413.94,190.18,G,3,True)+circ(414,194,4,B,B)+circ(414,190,4,G,G)+label(495,220,'359°',B)+label(495,169,'1°',G)+line(465,215,416,195,B,2)+line(465,173,416,190,G,2)+label(310,320,'Shortest separation = 2°',O)+card(592,98,278,175,'Wrap first',['Raw difference 358°','Wrapped −2°','Absolute error 2°'],G),'Circle angles exaggerated for visibility by callout placement; shortest arc is 2°.')
tab('wrap-examples','A half-open interval of signed angles',['Input (°)','Wrapped (°)','Interpretation'],[
 ('350','−10','10° backward'),('−190','170','170° forward'),('180','−180','Boundary convention'),('−358','2','Two degrees forward')],[230,235,385],'Wrap to [−180°, 180°), then use magnitude for roll error.')
chain('pose-flow','From a reported pose to three geometric measurements',[
 ('p and c',['Euclidean norm'],B),('q and m−p',['Forward dot view'],G),('q and q*',['Twists + wrap'],O),('Bands',['Classify each'],B),('Final',['Minimum'],G)],'All coordinates in a consistent frame; angular metrics assume valid inputs.')
panel('weakest-link','The lowest participating grade determines the result',295,
 rect(50,100,232,91,'#e3f1e8',G)+label(166,130,'Distance',G)+txt(166,169,'Lv3',30,G,700,'middle')+rect(334,100,232,91,'#fae9d6',O)+label(450,130,'Centering',O)+txt(450,169,'Lv2',30,O,700,'middle')+rect(618,100,232,91,'#e3f1e8',G)+label(734,130,'Roll',G)+txt(734,169,'Lv3',30,G,700,'middle')+line(450,191,450,211,O,3,True)+rect(310,214,280,47,'#fae9d6',O)+label(450,244,'Final = Lv2',O),'Not an average; improving an already higher grade may not change the result.')
panel('weakest-chain','A chain is limited by its weakest required link',276,
 ''.join(f'<ellipse cx="{x}" cy="135" rx="115" ry="46" fill="none" stroke="{c}" stroke-width="15"/>'+txt(x,142,t,20,c,700,'middle') for x,c,t in [(260,G,'Distance 3'),(450,R,'Roll 0'),(640,G,'Centering 3')])+label(450,220,'Minimum = 0 → checkpoint level 0',R),'A failed required metric is not rescued by two perfect ones.')
tab('scenario-table','Five pose scenarios under the illustrative rubric',['State','D','C','R','Final'],[
 ('A — perfect','3','3','3','Lv3'),('B — drift','2','3','3','Lv2'),('C — nominal aim','3','2','3','Lv2'),('D — bad roll','3','3','1','Lv1'),('E — failed roll','3','3','0','0')],[340,122,122,122,144],'Grades only; point conversion requires a separate authorized rule table.')
panel('aim-correction','Recompute the pointing direction from the actual pose',340,
 rect(419,72,33,206,'#aab6c6',M)+mark(419,134,40)+bot(116,219,0,28)+line(116,219,419,219,R,3,True)+line(116,219,408,136,M,2,dash=True)+label(240,250,'Old aim misses',R)+rect(850,72,23,206,'#aab6c6',M)+mark(850,134,40)+bot(548,219,-16,28)+line(548,219,844,136,G,4,True)+label(700,250,'Corrected aim',G)+label(116,289,'Same p',B)+label(548,289,'Same p',B),'Illustrative angle exaggerated. Centering improves; distance is unchanged.')
chain('aim-pipeline','Ideal geometric aim-from-here construction',[
 ('Current estimate',['p_est'],B),('Sight axis',['normalize m−p'],G),('Point',['+X → sight'],B),('Twist',['Match q* twist'],O),('Command',['Desired q'],G)],'Requires nonsingular twists, consistent conventions, visibility and successful tracking.')
pair('aim-caveat','Ideal geometry is not guaranteed actual performance',
 ('Ideal reference',['Point exactly at marker','Match desired twist','Distance unchanged'],G),('Actual robot',['Delayed noisy nav','Finite tracking error','Limits and disturbances'],O),'Local estimated grade is not necessarily the judge grade.')
panel('alias-map','Threshold aliases depend on the metric',321,
 card(24,76,414,164,'Distance key: radius',['radius → margin → distance','threshold not a fallback','Example radius: 0.10 m'],B)+card(462,76,414,164,'Angular key: angle',['angle → margin → threshold','distance not a fallback','Example angle: 10°'],G)+rect(150,253,600,35,'#e6edf5',L)+label(450,276,'Level aliases: level → score → point → points',I),'Exact cascade in the supplied code excerpt; no unsupported typo guessing.')
pair('alias-cascade','A key with None is different from an absent key',
 ('Absent radius',['{"margin": 0.2}','Fallback → 0.2','Conversion succeeds'],G),('Present radius = None',['{"radius": null, "margin": 0.2}','get returns None','float(None) raises TypeError'],R),'The source skips that row; strict parsing should explicitly diagnose invalid/conflicting aliases.')
chain('parser-pipeline','The supplied _bands function',[
 ('List?',['Nonlist → []'],B),('Object?',['Skip other rows'],O),('Aliases',['Choose fields'],G),('Convert',['float, int'],B),('Sort',['Ascending t'],G)],'TypeError/ValueError caught; not complete schema validation.')
panel('sorted-bands','Sort numeric thresholds before classifying',309,
 card(24,76,395,185,'Unsorted input',['(0.20, Lv2)','(0.10, Lv3)','(0.30, Lv1)'],O)+line(423,171,479,171,M,3,True)+card(484,76,392,185,'Ascending thresholds',['(0.10, Lv3)','(0.20, Lv2)','(0.30, Lv1)'],G),'For x=0.15 m, first threshold ≥ x is 0.20 → Lv2.')
trio('parser-edge-cases','Conversion success does not guarantee a valid rubric',[
 ('Nonfinite',['float("nan") accepted','float("inf") accepted','int(inf) can raise'],R),('Coercion',['int(2.9) → 2','int(True) → 1','Negative values'],O),('Structure',['Duplicate thresholds','Conflicting aliases','Missing band'],B)],'Validate finiteness, integral level and actual schema; do not silently disable criteria.')
chain('strict-parser','A safer teaching validation policy',[
 ('Shape',['List of objects'],B),('Aliases',['Check conflict'],O),('Types',['Finite / legal'],G),('Order',['Unique / monotone'],B),('Outcome',['Valid or explicit error'],R)],'Teaching contract requires Lv3/2/1; official schema may differ.')
panel('spec-fields','CheckpointSpec normalizes fields into a model',330,
 card(24,74,414,203,'Geometry',['id via aliases','position → c','marker_position → m','target_q → reference'],B)+card(462,74,414,203,'Scoring rubric',['distance_bands','centering_bands','roll_bands','Keep metric ownership explicit'],G),'Normalize quaternion and types only after validating dimensions, units and semantics.')
pair('fallback-behavior','The source uses different fallback behavior by metric',
 ('Distance',['Empty parse list','or DEFAULT_DISTANCE_BANDS','Default explicitly applied'],B),('Centering / roll',['Empty parse list stays empty','DEFAULT_ANGLE_BANDS declared','But not used here'],O),'Missing required angular bands must not silently improve an official score.')
panel('evaluate-flow','Evaluate a checkpoint with participating metrics',340,
 node(302,71,296,70,'Always distance','d → classify',B)+line(450,141,450,166,M,3,True)+node(263,167,374,66,'Attitude condition?','flag true and target_q present',O)+line(263,201,238,201,M,3,True)+node(26,167,211,66,'If no','distance only',B)+line(637,201,660,201,M,3,True)+node(662,167,211,66,'If yes','compute angles',G)+line(132,234,132,260,M,2)+line(768,234,768,260,M,2)+line(132,260,768,260,M,2)+line(450,260,450,269,M,2,True)+rect(223,270,454,36,'#e3f1e8',G)+label(450,294,'Minimum of added levels',G),'Angle levels added only when their bands are nonempty; source excerpt.')
pair('participating-metrics','Missing data can falsely raise a local grade',
 ('All required bands',['Distance Lv3','Centering Lv2','Roll Lv3 → Final Lv2'],G),('Centering omitted',['Distance Lv3','No centering grade added','Roll Lv3 → Final Lv3'],R),'Illustration of source conditional aggregation, not an authorized bypass of scoring.')
pair('two-contracts','Action result and judge grade answer different questions',
 ('Movement controller',['Did the action settle?','Reported: 0.10 m / 0.5 rad','Reported hold 3 s'],B),('Checkpoint judge',['Distance, centering, roll','Per-checkpoint grade bands','Required evaluation hold'],G),'Source-reported controller values; orientation measurements may not be the same.')
measurebar('success-gap','Reported controller angle versus illustrative Lv3 angle',[
 ('Lv3 individual threshold',10,'10.00°',G),('Controller tolerance',.5*180/math.pi,'28.65°',O)],30,'0.5 rad = 28.648°; comparison of magnitudes, not proof of same angular metric.')
panel('e5-evidence','E5 CP5: reported result and unresolved detail',325,
 card(24,75,414,202,'Source-reported',['Move SUCCESS','Distance 0.08 m','Attitude error ~22°','Judge: Lv2'],B)+card(462,75,414,202,'Needs verification',['22° as individual metric','Default bands → Lv1','Total angle may differ','Read actual payload + logs'],O),'The case establishes a mismatch of contracts, not the exact metric or cause.')
chain('report-flow','A movement result is only the beginning of verification',[
 ('Move result',['SUCCESS'],B),('Evaluate',['Current nav'],O),('Correct',['If grade too low'],R),('Stabilize',['Required hold'],G),('Report',['Verified protocol'],G)],'Use actual rule and safety criteria; no timer or action-result shortcut.')
panel('next-hold','A delayed position estimate consumes remaining margin',320,
 line(90,165,820,165,M,2,True)+''.join(line(x,147,x,183,c,3)+txt(x,108 if x==160 else 134,t,17,c,700,'middle') for x,t,c in [(160,'90 mm estimate',B),(288,'92 mm now',O),(800,'100 mm boundary',R)])+line(166,206,282,206,O,3,True)+label(224,233,'2 mm',O)+line(294,206,794,206,G,3,True)+label(544,233,'8 mm remaining',G)+label(450,278,'At 20 mm/s: 0.4 s from now to boundary',I),'Assumes 0.1 s delay, constant directly outward motion, no other error.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs.')
