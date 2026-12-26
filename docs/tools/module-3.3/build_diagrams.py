"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-3.3'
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
from navigation_labs import hover,BV,BP,norm
# 01 stationarity, vector not to scale
panel('phantom-speed','Stationary robot, nonzero measurement',315,
 rect(69,81,310,160,'#e6edf5',M,10)+rect(71,219,306,17,M,M,3)+bot(223,178,0,39)+label(223,109,'Mechanically docked',G)+label(223,265,'Actual speed: 0 mm/s',G)+
 rect(481,81,350,160)+txt(505,113,'Navigation reports',20,I,700)+txt(505,151,'(−5.6, −4.3, +0.24)',24,B,700)+txt(505,184,'Magnitude: 7.06 mm/s',23,R,700)+txt(505,213,'Bias, not real motion',17,M),
 'Illustration of a fixed velocity offset, no random noise shown.')
# 02 message
panel('nav-message','One navigation message carries four quantities',342,
 card(24,75,414,105,'Position p',['World X, Y, Z • metres'],B)+card(462,75,414,105,'Attitude q',['Quaternion • body to world'],O)+card(24,193,414,105,'Linear velocity v',['World X, Y, Z • m/s'],G)+card(462,193,414,105,'Angular velocity ω',['Body X, Y, Z • rad/s'],R),
 'Frame convention follows the supplied project snapshot.')
chain('feedback-loop','The information returns to the controller',[
 ('Navigation',['Reported pose','and twist'],B),('Controller',['Correct and','predict state'],G),('Fan pipeline',['Commands','to motion'],O),('Physics',['New robot','state'],R)],'Feedback: new state becomes the next navigation observation.')
# 03 errors visual scatter
b=''
for i,(title,c) in enumerate([('Delay',B),('Bias',O),('Noise',R)]):
 x=24+288*i;b+=rect(x,74,276,214)+txt(x+138,104,title,22,c,700,'middle')+line(x+25,190,x+251,190,M,2)+circ(x+150,190,15,G,G)
 if i==0:b+=circ(x+70,190,14,P,B)+line(x+88,190,x+128,190,B,3,True)+label(x+138,253,'Advance old state',B)
 if i==1:b+=circ(x+105,165,14,'#fce6c9',O)+line(x+115,175,x+140,184,O,3,True)+label(x+138,253,'Estimate fixed offset',O)
 if i==2:
  for a,z in [(-25,13),(13,21),(25,-17),(-14,-23),(5,8)]:b+=circ(x+150+a,190+z,4,'#f8b4b1',R)
  b+=label(x+138,253,'Average / filter',R)
panel('three-errors','Different errors need different treatments',333,b,'Green point = true location. Colored observations are schematic.')
chain('error-model','How a reported position or velocity is built', [('Historical state',['t − 0.1 s'],B),('Add fixed bias',['Same vector','each sample'],O),('Add noise',['New random','perturbation'],R),('Navigation',['Reported','observation'],G)],'Quaternion: delayed, without modeled random attitude error.')
panel('bias-vectors','Bias components and lengths',335,
 card(24,74,414,210,'Velocity bias (mm/s)', ['X = −5.60','Y = −4.30','Z = +0.24','Length = 7.0645'],B)+card(462,74,414,210,'Position bias (mm)',['X = −2.10','Y = −1.80','Z = −0.07','Length = 2.7667'],O),'A vector length is square root of the sum of squared components.')
panel('delay-distance','At cruise, 0.1 s of delay means 2.5 cm',290,
 bot(205,145,0,40)+bot(690,145,0,40)+line(270,145,625,145,O,5,True)+txt(450,122,'25 mm',26,O,700,'middle')+label(205,216,'Reported position')+label(690,216,'Current position')+txt(450,251,'0.25 m/s × 0.1 s = 0.025 m',19,B,700,'middle'),
 'Schematic, constant velocity. Adding the source acceleration gives 25.17 mm.')
measurebar('delay-margins','Motion over 100 ms compared with internal margins',[('Position (50 mm)',50.34,'50.34%',B),('Attitude (6°)',47.75,'47.75%',O)],100,'Each full bar is 100% of its own internal tolerance.')
# history time scale exact
b=line(65,187,835,187,M,2,True)
for i in range(76):
 x=65+i*10;b+=line(x,180,x,194,B if i==25 else M,2 if i==25 else 1)
for x,t in [(65,'t−150 ms'),(315,'t−100 ms'),(815,'t now')]:b+=line(x,135,x,202,B if x==315 else M,2)+label(x,225,t)
b+=rect(65,85,250,32,'#fce6c9',O,4)+label(190,107,'50 ms slack',O)+rect(315,85,500,32,P,B,4)+label(565,107,'100 ms model delay',B)
panel('history-buffer','Keep a rolling history, then look back 100 ms',280,b,'75 intervals of 2 ms; endpoint inclusion can give 76 records.')
panel('publication-age','A message can be reused before the next arrival',315,
 line(70,185,840,185,M,2,True)+line(130,140,650,140,B,4,True)+label(390,124,'100 ms modeled age',B)+line(650,140,810,140,O,4,True)+label(730,118,'Reuse age',O)+
 circ(130,185,6,B,B)+circ(650,185,6,G,G)+circ(810,185,6,O,O)+label(130,214,'Pose time')+label(650,214,'Arrival')+label(810,214,'Use')+txt(450,266,'Extra 50 ms at 0.25 m/s ≈ 12.5 mm',20,R,700,'middle'),'Illustrative timing; arrival may also include transport and queue delay.')
trio('identifiability','Three possibilities produce the same +3 mm/s reading',[
 ('Moving', ['True: +3','Bias: 0','Read: +3'],B),('Moving differently',['True: +8','Bias: −5','Read: +3'],O),('Stationary',['True: 0','Bias: +3','Read: +3'],G)],'Known stationary truth separates the two unknowns.')
chain('dock-calibration','The dock gives a known stationary reference', [('Docked',['True v = 0'],G),('Read v',['Bias + noise'],B),('Average',['Estimate bias'],O),('Subtract',['Corrected v'],G)],'Pre-mission collection must actually be stationary at the sampled time.')
# samples graph signed values with mean line
vals=[-5,-6.2,-5.5,-4.8,-6.5]
X=lambda i:110+i*170;Y=lambda v:165-(v+5.6)*65
b=rect(75,82,750,168,'#fff',L,5)+line(75,Y(-5.6),825,Y(-5.6),G,2,False,True)+label(730,Y(-5.6)-12,'Mean −5.6',G)
for i,v in enumerate(vals):b+=circ(X(i),Y(v),7,P,B)+label(X(i),Y(v)-13,f'{v:g}',B)+label(X(i),274,f'Sample {i+1}')
panel('sample-mean','Five noisy samples around a fixed bias',322,b,'Example in mm/s; averaging estimates the offset, not zero.')
plot('averaging-curve','Independent sample mean gets more precise', [('Per-axis SE',[(n,1.5/math.sqrt(n)) for n in range(1,201)],B)],200,1.5,[0,50,100,150,200],[0,.3,.6,.9,1.2,1.5],'Samples N','SE (mm/s)','100 samples → 0.15 mm/s. Correlated errors need a different model.',[(10,1.5/math.sqrt(10),O),(100,.15,G),(200,1.5/math.sqrt(200),G)])
panel('calibration-queue','Keep 200 samples; learn from latest at most 100',294,
 rect(60,99,390,65,'#e6edf5',M,5)+rect(450,99,390,65,P,B,5)+label(255,137,'Older samples')+label(645,137,'Latest up to 100',B)+line(645,166,645,195,B,3,True)+rect(495,198,300,43,'#e3f1e8',G,5)+label(645,225,'Learn if total ≥ 10',G)+label(255,217,'Discard oldest when >200',M),
 'Nominal 20 Hz: 100 samples span 99 intervals = 4.95 s.')
panel('frame-bias','A world-fixed bias changes body components on yaw',335,
 bot(223,180,0,40)+ax(223,180,0,98,B,'b')+line(223,180,350,180,R,4,True)+label(223,265,'Yaw 0°: +X body',R)+bot(663,180,-90,40)+ax(663,180,90,98,B,'b')+line(663,180,790,180,R,4,True)+label(663,265,'Yaw +90°: −Y body',R),
 'Red = same world +X vector; blue = robot axes.')
panel('pass-through','Passing the checkpoint is not being still',305,
 circ(440,160,90,'#e3f1e8',G)+circ(440,160,5,G,G)+line(135,160,765,160,B,3,True,True)+bot(440,160,0,30)+bot(585,160,0,30)+line(474,125,552,125,O,4,True)+label(514,105,'20 mm in 1 s',O)+label(440,266,'Checkpoint centre',G),
 'Robot can be inside now but moving during the hold; schematic, not to scale.')
panel('pose-difference','Constant position bias cancels in a difference',316,
 line(100,110,820,110,M,2,True)+circ(250,110,7,G,G)+circ(650,110,7,G,G)+label(250,85,'True 100')+label(650,85,'True 110')+line(166,195,820,195,M,2,True)+circ(166,195,7,B,B)+circ(566,195,7,B,B)+label(166,178,'97.9',B)+label(566,178,'107.9',B)+line(176,222,556,222,O,3,True)+label(366,252,'Difference = 10 mm',O),
 'Both positions shifted by −2.1 mm. Difference unchanged (constant error).')
plot('window-noise','Shorter pose windows amplify measurement noise',[('Per-axis SD',[(d,math.sqrt(2)*.85/d) for d in [i/1000 for i in range(40,501,5)]],B),('30 mm/s limit',[(0,30),(.5,30)],R)],.5,35,[0,.1,.2,.3,.4,.5],[0,10,20,30],'Window Δ (s)','SD (mm/s)','At 0.05 s: 24.04. At 0.5 s: 2.40.',[(.05,24.0416,O),(.1,12.0208,O),(.5,2.4042,G)])
panel('component-vs-norm','Signed components cancel; speeds remain nonnegative',309,
 line(55,146,421,146,M,2,True)+line(238,87,238,214,M,1)+txt(238,236,'0',17,I,600,'middle')+path('M62 145 Q150 145 182 108 Q238 39 294 108 Q326 145 416 145',B,3)+label(238,267,'Signed component: mean 0',B)+line(487,146,850,146,M,2,True)+path('M487 146 Q510 144 547 101 Q600 48 645 97 Q710 142 850 146',G,3)+txt(487,236,'0',17,I,600,'middle')+label(668,267,'Speed: positive mean',G),
 'Schematic Gaussian component / nonnegative magnitude distribution, not to scale.')
pair('stillness-paths','Two measurements of slow motion',('Fan path',['Bias-subtracted velocity norm','Linear < 10 mm/s','Angular < 0.02 rad/s'],B),('JAXA path',['Reported pose difference / dt','Linear < 30 mm/s','Angle / dt: source threshold'],G),'JAXA angular limit numeric value is not supplied.')
panel('predictor-timeline','Advance delayed state using recorded commands',292,
 line(70,159,850,159,M,2,True)+circ(100,159,7,B,B)+circ(410,159,7,O,O)+circ(820,159,7,G,G)+rect(100,100,310,31,P,B,3)+label(255,122,'a₁ held for 40 ms',B)+rect(410,100,410,31,'#fce6c9',O,3)+label(615,122,'a₂ held for 60 ms',O)+label(100,200,'0.900 s')+label(410,200,'0.940 s')+label(820,200,'1.000 s')+label(460,246,'Replay 100 ms total',G),'Toy two-interval example.')
tab('replay-segments','Compute each segment using its own acceleration',['Segment','Duration','End p (mm)','End v (mm/s)'],[
 ('Initial','0 ms','0','250'),('a₁ = +34','40 ms','10.0272','251.36'),('a₂ = −20','60 ms','25.0728','250.16')],[235,175,218,224],'Acceleration in mm/s². Position is relative to the starting position.')
chain('command-history','Remember feasible commands, not wishful requests',[('PD request',['Desired','wrench'],B),('Limiter',['Feasible','wrench'],O),('Model',['World a','Body α'],G),('cmd_hist',['Time, a, α'],B)],'Command-derived acceleration is not measured realized acceleration.')
panel('interval-clipping','Integrate only the intersection with the replay window',299,
 rect(50,90,400,48,P,B,5)+rect(450,90,400,48,'#fce6c9',O,5)+label(250,120,'Command 1 active',B)+label(650,120,'Command 2 active',O)+rect(220,164,230,43,'#c6e0ff',B,5)+rect(450,164,340,43,'#fce6c9',O,5)+label(335,192,'Part of C1',B)+label(620,192,'Part of C2',O)+line(220,70,220,225,G,2,False,True)+line(790,70,790,225,G,2,False,True)+label(220,252,'t_nav',G)+label(790,252,'now',G),'Keep the predecessor spanning t_nav; skip empty intervals.')
panel('quaternion-update','Body-frame rotation increment goes on the right',312,
 bot(180,164,0,43)+arrowvec(180,164,0,110,B)+angle_arc(180,164,65,0,65,O)+label(180,250,'Old q',B)+line(322,163,550,163,O,4,True)+label(436,139,'q ⊗ Δq_body',O)+bot(720,164,-65,43)+arrowvec(720,164,65,110,B)+label(720,250,'Normalized new q',G),
 'Schematic rotation. Constant angular velocity within one segment.')
chain('correction-order','Calibration precedes time extrapolation',[('Delayed nav',['p, v, q, ω'],B),('Subtract bias',['v − b̂'],O),('Replay',['History','integration'],G),('Control',['Estimated','current state'],B)],'Velocity calibration does not automatically remove position bias.')
plot('fan-lag','A first-order fan cannot jump to target immediately',[('Ideal acceleration',[(0,.034),(.1,.034)],B),('Lagged step',[(t/1000,.034*(1-math.exp(-t/10))) for t in range(101)],O)],.1,.04,[0,.025,.05,.075,.1],[0,.01,.02,.03,.04],'Elapsed (s)','Acceleration (m/s²)','Starting from zero, τ = 10 ms. Position gap ≈ 0.0306 mm after 0.1 s.')
measurebar('residual-scale','Example displacement scales (mm)',[
 ('Motion corrected',25.17,'25.17',B),('Pulse residual',.21766,'0.218',R),('Fan lag residual',.03060,'0.031',O)],25.17,'Common linear scale; lag/pulse examples are not worst-case error bounds.')
measurebar('phantom-force','Sensor bias becomes a force command',[
 ('Baseline disturbance',7,'7 mN',G),('Phantom command',49.07,'49 mN',R)],55,'m × kd × |bv|; unwanted force points opposite bias.')
panel('pd-balance','At equilibrium the position term balances the bias',315,
 line(90,176,810,176,M,2,True)+circ(585,176,8,G,G)+bot(318,176,0,40)+line(318,124,165,124,R,4,True)+label(215,102,'−kd b',R)+line(318,124,471,124,G,4,True)+label(430,102,'kp e',G)+line(332,237,575,237,O,3,True)+label(450,265,'10.60 mm',O)+label(585,205,'Target',G),
 'One-dimensional positive bias; no integral, position bias, limits or external force.')
# plots with positive magnitude for offset
p=hover();p0=hover(norm(BV))
plot('pd-response','PD hover: displacement magnitude after start',[('Uncalibrated',[(t,abs(x)) for t,x,v in p],R),('Ideal calibrated',[(t,abs(x)) for t,x,v in p0],G)],10,12,[0,2,4,6,8,10],[0,3,6,9,12],'Time (s)','Offset magnitude (mm)','Isolated model; no integral, delay, noise, limits or other bias.')
plot('integral-cost','Illustrative integral correction at fixed error',[('Fixed-error ramp',[(0,0),(3.6,.0152593),(4.7,.0199219)],B),('Needed correction',[(0,.0152593),(4.7,.0152593)],O),('Cap',[(0,.02),(4.7,.02)],R)],4.7,.025,[0,1,2,3,3.6,4.7],[0,.005,.01,.015,.02,.025],'Time (s)','Acceleration correction (m/s²)','3.6 s is a fixed-error illustration, not closed-loop settling time.')
panel('judge-branches','Same topic, two different jobs',358,
 node(305,72,290,65,'Navigation message','Reported pose + velocity',B)+line(450,137,450,164,M,2)+line(240,164,660,164,M,2)+line(240,164,240,196,M,2,True)+line(660,164,660,196,M,2,True)+card(24,200,420,112,'Controller',['Correct velocity; predict','Choose safe commands'],G)+card(456,200,420,112,'Scorer / judge',['Use reported p and q','Evaluate applicable rules'],O),
 'Same topic does not guarantee identical sample timing or verdicts.')
panel('judge-boundary','A small reported offset can change a threshold result',302,
 rect(75,118,700,71,'#e3f1e8',G,4)+line(75,191,850,191,M,2,True)+line(775,90,775,222,R,3,False,True)+label(775,83,'50 mm limit',R)+circ(75,153,7,G,G)+label(85,218,'Target',G)+circ(761,153,9,B,B)+circ(799.78,153,9,R,R)+line(761,146,715,103,B,2)+label(660,95,'True 49 mm',B)+line(800,160,830,227,R,2)+txt(850,252,'Reported 51.77 mm',17,R,700,'end'),
 'One-dimensional example; internal 50 mm tolerance is not the full judge rule.')
panel('staleness-timeline','Three receipt-age gates serve different layers',339,
 card(24,73,852,68,'0.5 s — fan path',[],R)+txt(467,113,'Missing / stale → FanAbort',18,I,600)+card(24,154,852,68,'1.0 s — user template',[],O)+txt(467,194,'Pose helper returns None',18,I,600)+card(24,235,852,68,'10 s — stock guard',[],B)+txt(467,275,'INVALID_NAV (source E2)',18,I,600),
 'Separate policies, not a guarantee that motion is safe up to each timeout.')
measurebar('stale-distance','At cruise, half a second of missing receipts matters',[
 ('Internal margin',50,'50 mm',G),('Lv3 radius example',100,'100 mm',B),('0.5 s travel',125,'125 mm',R)],125,'Distance at constant 0.25 m/s; last pose may already be older.')
chain('code-chain','Trace the source observation and correction chain',[
 ('ib2sim',['Delay + bias','+ noise'],B),('Callback',['Collect dock','samples'],G),('fanmode',['Freshness','and reorder'],O),('fanctl',['Subtract','then predict'],B)],'dry_run also stores reported pose for judge-style assessment.')
tab('l1-comparison','L1 learned bias: source observations',['Sample','X (mm/s)','Y (mm/s)','Z (mm/s)'],[
 ('Nominal','−5.6','−4.3','+0.24'),('L1 run 1','−7.6','−4.6','+1.1'),('L1 run 2','−5.5','−3.9','−1.4')],[238,205,205,204],'Reported in the supplied lesson; not independently reproduced.')
panel('e5-glide','E5 CP2: actual movement is not calibration bias',295,
 circ(755,153,57,'#e3f1e8',G)+circ(755,153,5,G,G)+bot(205,153,0,36)+line(258,153,682,153,O,4,True,True)+label(470,117,'Last 20 mm at ≈20 mm/s',O)+label(470,217,'≈1 s at constant speed',B)+label(755,240,'Checkpoint',G),'Conceptual interpretation of source note; not a recorded trajectory.')
plot('lab-pd','Lab E: displacement magnitude and expected equilibrium',[('No calibration',[(t,abs(x)) for t,x,v in p],R),('Exact bias subtraction',[(t,abs(x)) for t,x,v in p0],G),('PD equilibrium',[(0,1.5*norm(BV)),(10,1.5*norm(BV))],O)],10,12,[0,2,4,6,8,10],[0,3,6,9,12],'Time (s)','Offset (mm)','Python teaching model. Exact subtraction is an ideal reference.')
trio('takeaways','Choose a different remedy for each error',[
 ('Delay',['Old data','Replay to now'],B),('Bias',['Fixed offset','Calibrate'],O),('Noise',['Random jitter','Average / filter'],G)],'Estimated current state is still not ground truth.')
measurebar('clock-teaser','One second and 30 Hz: which clocks?',[
 ('Wall hold, sim-rate',10.8,'10.8',B),('Sim hold, sim-rate',30,'30',G),('Sim hold, wall-rate',30/.36,'83.3',O)],85,'RTF = 0.36; nominal intervals, not observed judge sample counts.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs')
