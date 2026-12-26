"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-3.5'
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
trio('three-worlds','Choose the test layer for the question',[
 ('Physics twin',['Fast, repeatable','Targeted physics','Many seeds'],G),('Local Gazebo',['Packaged interfaces','Judge and geometry','Environment differs'],B),('Web simulator',['Competition context','Limited tickets','Real environment tests'],O)],'These test layers complement each other.')
chain('training-logic','Use a simulator like a flight instructor',[
 ('Calibrate',['Nominal flight'],B),('Challenge',['Inject failures'],O),('Compare',['Observe recovery'],G),('Validate',['Confirm externally'],R)],'Training evidence is not the same as operational certification.')
panel('validation-compare','Two different kinds of validation',320,
 card(24,74,414,186,'Nominal timing',['6.6 m leg','Plan 40.1 s; actual 40.2 s','Partly calibrated regime','One measured quantity'],B)+card(462,74,414,186,'W10 anomaly replay',['Web: 0.13 m / 60°','Twin: 0.13 m / 61°','Both: abort','Multiple coupled quantities'],G),'Reported retrospective comparison, n = 1; raw logs not supplied.')
panel('two-rooms','Two rooms linked by an instrument channel',330,
 rect(24,75,330,193,'#edf4fc',B,10)+rect(546,75,330,193,'#edf2e9',G,10)+label(189,106,'Truth room',B)+bot(189,173,0,36)+label(189,243,'Actual physical robot',B)+label(711,106,'Controller room',G)+rect(614,137,194,72,'white',G)+txt(711,164,'Navigation',20,G,700,'middle')+txt(711,188,'old + imperfect',16,I,400,'middle')+line(360,155,540,155,O,3,True)+label(450,133,'nav()',O)+line(540,218,360,218,B,3,True)+label(450,245,'command()',B),'truth() is reserved for measurements; no hidden state fed back to controller.')
panel('feedback-loop','One closed-loop simulation cycle',375,
 node(30,82,255,70,'Truth state','p, v, q, w',B)+node(322,82,255,70,'History → nav','delay + bias + noise',O)+node(614,82,255,70,'Controller','wrench using nav',G)+line(285,116,321,116,M,3,True)+line(577,116,613,116,M,3,True)+line(741,154,741,220,M,3,True)+node(614,222,255,70,'Allocation','cliff + held targets',G)+node(322,222,255,70,'Fan realization','lag + noise',O)+node(30,222,255,70,'Physics tick','forces + contact',B)+line(613,257,578,257,M,3,True)+line(321,257,286,257,M,3,True)+line(157,222,157,154,B,3,True),'The plant updates truth; the controller only receives the navigation channel.')
panel('nav-lag','At 0.25 m/s, 100 ms corresponds to 25 mm',320,
 bot(190,161,0,45)+bot(690,161,0,45)+line(246,161,629,161,O,5,True)+label(440,139,'25 mm',O)+label(190,231,'Reported (old)',M)+label(690,231,'Actual (now)',B)+label(440,273,'0.25 m/s × 0.1 s = 0.025 m',I),'Schematic only; relative positions enlarged to explain latency.')
panel('bias-noise','Bias shifts the mean; noise scatters the readings',300,
 line(75,164,832,164,M,2,True)+txt(832,191,'position',14,M,400,'end')+line(570,80,570,218,B,3,dash=True)+label(570,239,'Truth',B)+line(385,80,385,218,O,3,dash=True)+label(385,239,'Biased mean',O)+''.join(circ(385+d,164+dy,6,O,O) for d,dy in [(-90,-15),(-55,10),(-20,-20),(0,10),(25,-10),(52,15),(90,0)])+line(570,94,385,94,O,3,True)+label(477,81,'bias',O),'Illustrative axis; nav noise represents a distribution, not a fixed displacement.')
panel('three-clocks','Three update frequencies, one simulation clock',300,
 ''.join(txt(24,100+60*i,t,17,I,700)+line(255,96+60*i,855,96+60*i,L,2)+''.join(line(255+j*600/count,85+60*i,255+j*600/count,109+60*i,c,3) for j in range(count+1))+txt(855,124+60*i,period,14,c,600,'end') for i,(t,count,c,period) in enumerate([('Physics 500 Hz',20,B,'2 ms'),('Contact 100 Hz',4,O,'10 ms'),('Controller 50 Hz',2,G,'20 ms')])),'Window: 40 ms. Endpoints included for illustration.')
plot('zoh-steps','Commands are held between updates',[('fan target',[(0,20),(20,20),(20,50),(40,50),(40,30),(60,30)],B)],60,60,[0,10,20,30,40,50,60],[0,20,40,60],'time (ms)','target (mN)','Each 20 ms plateau contains ten 2 ms physics intervals.')
pair('fan-arrays','One target array, one lagged-force array',
 ('cmd_f[0..7]',['Eight commanded forces','Held until next command','After saturation'],B),('fan[0..7]',['Eight internal force states','Update every physics tick','Noise applied afterward'],O),'For each fan the state moves toward its own held target.')
plot('fan-response','50 mN step input with a 10 ms time constant',[('target',[(0,50),(40,50)],B),('lagged force',[(t,50*(1-math.exp(-t/10))) for t in range(41)],O)],40,60,[0,10,20,30,40],[0,15,30,45,60],'time (ms)','force (mN)','At 10 ms: 31.61 mN; at 20 ms: 43.23 mN.',[(10,50*(1-math.exp(-1)),O),(20,50*(1-math.exp(-2)),O)])
chain('allocation-flow','Wrench request to eight realized fan forces',[
 ('Allocate',['F, T → 8 fans'],B),('Count',['Raw over-cap'],O),('Saturate',['Cliff or cap'],R),('Hold',['cmd_f targets'],G),('Realize',['Lag + noise'],B)],'The shared allocation function is a critical dependency.')
panel('cliff','Illustrative four-fan cliff (strictly above 60 mN)',345,
 ''.join(txt(115+i*98,290,str(i+1),16,I,600,'middle')+rect(88+i*98,258-v*2,27,v*2,B,B,2)+rect(117+i*98,258-(60 if i<4 else 0)*2,27,max(1,(60 if i<4 else 0)*2),O,O,2) for i,v in enumerate([78,72,68,64,52,40,26,14]))+line(62,138,845,138,R,2,dash=True)+txt(845,130,'60 mN',15,R,600,'end')+rect(260,76,18,14,B,B,2)+txt(284,89,'raw request',16,I)+rect(470,76,18,14,O,O,2)+txt(494,89,'cliff output',16,I),'Example descending forces; exact ties/common mode depend on fans.py.')
panel('frames-force','Convert forces into a consistent frame',330,
 bot(218,181,-45,47)+ax(218,181,45,102,B,'b')+arrowvec(218,181,25,142,O)+label(218,263,'Body force and torque',B)+line(355,175,530,175,M,3,True)+label(444,148,'R(q)',O)+bot(681,181,-45,47)+ax(681,181,0,100,G,'w')+arrowvec(681,181,25,142,O)+label(681,263,'World fan force',G),'Torque and angular velocity remain in the body frame.')
pair('mass-gravity','Doubling mass changes thrust acceleration, not gravity',
 ('Nominal mass: 3.216 kg',['64.32 mN / 3.216 kg','Thrust: 0.020 m/s²','Gravity: 0.030 m/s²'],B),('Twice mass: 6.432 kg',['64.32 mN / 6.432 kg','Thrust: 0.010 m/s²','Gravity: 0.030 m/s²'],G),'Same thrust and replay acceleration; independent stress multipliers.')
pair('euler-order','Which velocity is used to update position?',
 ('Explicit Euler',['p ← p + old v × h','v ← v + a × h','Lags for positive a'],O),('Semi-implicit Euler',['v ← v + a × h','p ← p + new v × h','Leads for positive a'],B),'Both use the same velocity update under constant acceleration.')
a=.056; h=.1; T=2
plot('euler-trajectories','Compare the position curves at 100 ms steps',[
 ('Explicit',[(j*h,.5*a*(j*h)**2-.5*a*h*j*h) for j in range(21)],O),('Exact',[(j*h,.5*a*(j*h)**2) for j in range(21)],G),('Semi-implicit',[(j*h,.5*a*(j*h)**2+.5*a*h*j*h) for j in range(21)],B)],2,.12,[0,.5,1,1.5,2],[0,.03,.06,.09,.12],'time (s)','position (m)','Constant a = 0.056 m/s², from rest; position curves for a 2 s window.')
measurebar('euler-errors','Position lead over 20 seconds',[
 ('2 ms physics step',1.12,'1.12 mm',G),('100 ms step',56,'56 mm',O),('Lv3 radius (reference)',100,'100 mm',B)],100,'Constant acceleration 0.056 m/s²; signed lead for positive acceleration.')
panel('rotation-step','Right-multiply by the small body-frame rotation',284,
 bot(195,142,0,35)+bot(705,142,-25,35)+line(255,142,645,142,M,3,True)+label(450,122,'q × Δq(w, h)',B)+label(195,207,'Old q',M)+label(705,207,'New q',B)+label(450,233,'0.5 rad/s × 2 ms = 0.0573°',O),'Angular change enlarged; a per-step increment is not an error bound.')
panel('contact-normal','Project out, then remove inward normal velocity',350,
 rect(30,233,840,36,'#aab6c6',M,5)+label(450,257,'Rigid surface',I)+circ(240,185,65,P,B)+line(240,185,240,233,O,3)+label(165,214,'d < r',O)+line(315,200,315,130,G,4,True)+label(340,118,'n',G)+circ(660,167,65,P,B)+line(660,167,660,232,B,2)+label(727,204,'r',B)+line(450,180,555,180,G,3,True)+label(502,162,'project',G)+label(240,100,'Penetration',R)+label(660,80,'Corrected centre',G),'If already separating, no inward velocity impulse is needed.')
panel('contact-slip','Impulse at a point changes translation and rotation',340,
 rect(68,232,764,30,'#aab6c6',M,5)+circ(449,166,66,P,B)+circ(449,232,5,R,R)+line(449,166,642,166,B,4,True)+label(640,144,'centre velocity',B)+line(449,232,665,232,O,4,True)+label(665,215,'slip',O)+line(449,232,232,232,R,4,True)+label(224,212,'friction impulse',R)+angle_arc(449,166,48,200,20,G)+line(449,232,449,118,G,3,True)+label(505,99,'normal',G),'Illustrative contact in a planar view; sign of angular change follows r × J.')
measurebar('effective-mass','Effective contact mass versus physical mass',[
 ('Physical mass m',3.216,'3.216 kg',B),('Contact-point m_eff',1/(1/3.216+.01/.013559333),'0.954 kg',O)],3.216,'Contact-point velocity responds through translation and rotation; mass itself does not change.')
panel('impulse-path','Size the impulse, then apply to both states',340,
 node(302,72,296,75,'Tangential impulse J','min(μJn, m_eff × slip)',O)+line(450,147,450,174,M,3)+line(450,174,240,174,M,3)+line(450,174,660,174,M,3)+line(240,174,240,198,M,3,True)+line(660,174,660,198,M,3,True)+card(24,200,414,100,'Translation',['Δv = J / full mass'],B)+card(462,200,414,100,'Rotation',['Δw = I⁻¹ × body angular impulse'],G),'Effective mass sizes J; use actual mass and inertia for state updates.')
measurebar('impulse-caps','Friction example: choose the smaller allowable impulse',[
 ('μ × Jn',.03216,'0.03216',O),('m_eff × slip',.1/(1/3.216+.01/.013559333),'0.0954',B),('Chosen Jt',.03216,'0.03216',G)],.11,'Impulse in N·s; μ = 0.5, 0.02 m/s approach, 0.10 m/s slip.')
pair('contact-threshold','A 0.75 rad/s change requires both limits to allow J',
 ('Normal impulse limit',['Approach ≥ 0.06324 m/s','At μ = 0.5','Required J ≈ 0.10170 N·s'],B),('Slip limit',['Slip ≥ 0.1066 m/s','At 0.10 m/s: insufficient','Both limits must agree'],O),'Mean-inertia approximation; this is angular-rate change, not total angle.')
chain('geometry-tiers','Fast collision query decision',[
 ('Grid gate',['4 cm cells','>18 cm: skip'],G),('Cache test',['Moved >4 mm?','Missing anchor?'],O),('Exact mesh',['Distance + normal','Refresh anchor'],B),('Plane update',['Approximate d','Test r − d'],R)],'If cache remains valid, bypass exact mesh and go directly to the plane update.')
panel('grid-diagonal','Worst-case distance to nearest node in a 4 cm cube',385,
 polygon([(310,142),(490,142),(490,302),(310,302)],'#eef4fc',B)+polygon([(310,142),(390,70),(570,70),(490,142)],'#dce9fb',B)+polygon([(490,142),(570,70),(570,230),(490,302)],'#dce9fb',B)+line(310,302,440,186,M,2,dash=True)+line(440,186,570,70,O,4,True)+circ(440,186,5,R,R)+label(650,127,'Centre → corner',O)+label(650,155,'√3 × 4 / 2',O)+label(650,185,'= 3.464 cm',O)+label(400,334,'4 cm',B),'A correct nearest-node sample of the unsigned distance has this spatial error bound.')
panel('gate-margin','A conservative coarse-grid gate',288,
 line(75,145,830,145,M,3,True)+''.join(line(75+v*3500,129,75+v*3500,163,c,4)+txt(75+v*3500,113,s,16,c,700,'middle') for v,s,c in [(.1,'100 mm radius',R),(.145359,'145.36 mm',G),(.18,'180 mm gate',B)])+line(425,180,584,180,G,4,True)+label(505,206,'45.36 mm margin',G)+line(705,227,584,227,O,4,True)+label(648,250,'34.64 mm error',O),'At a queried centre, under exact nearest-node and correct mesh/frame assumptions.')
panel('cache-motion','Cache displacement is measured from the anchor',310,
 line(110,155,790,155,M,2,True)+circ(190,155,16,B,B)+circ(440,155,16,G,G)+circ(690,155,16,O,O)+line(190,112,590,112,R,3,dash=True)+label(390,96,'4 mm cache limit',R)+line(590,120,590,185,R,2,dash=True)+label(190,208,'Anchor: 0 mm',B)+label(440,208,'+2.5 mm',G)+label(690,208,'+5 mm',O)+label(440,239,'Reuse plane',G)+label(690,239,'Refresh exact',O),'Straight motion at 0.25 m/s, 10 ms check interval.')
measurebar('disturbance-scale','Magnitude scale of disturbance forces',[
 ('Constant default',2,'2 mN',B),('Web baseline norm',11.886,'11.9 mN',O),('6× constant',12,'12 mN',G),('15× constant',30,'30 mN',G),('Breaking-point test',50,'50 mN',M),('Peak component',141.8256,'141.8 mN',R)],150,'Source-reported values; a norm and a peak component are not the same statistic.')
pair('gravity-modes','Historic synthetic vs recorded replay',
 ('Synthetic --gravity1d',['Five idealized X pulses','First onset + gaps','Regression mode'],O),('Recorded --gravity',['15 three-axis traces','Flatten + wrap','Phase index via --gstart'],B),'Read the mode before interpreting the start parameter.')
panel('replay-chain','Flatten separate runs into one looping array',320,
 ''.join(rect(45+i*160,87,150,65,co,co,5)+txt(120+i*160,127,t,18,'#fff',700,'middle') for i,(co,t) in enumerate([(B,'Run 1'),(G,'Run 2'),(O,'Run 3'),(M,'…'),(B,'Run 15')]))+line(120,178,760,178,M,3,True)+label(440,202,'One sequence of N rows',I)+path('M760 220 L760 264 L120 264 L120 227',O,3,True)+label(440,249,'wrap to index 0',O),'At each simulated second, use int(t + offset) mod N.')
panel('gravity-phases','Five starting phases across a 3,300-sample chain',300,
 rect(65,124,770,44,'#e6edf5',L,6)+''.join(rect(65+770*i/5,124,770*220/3300,44,[B,G,O,B,G][i],[B,G,O,B,G][i],2)+txt(65+770*i/5,105,str(i*660),16,I,600,'middle') for i in range(5))+txt(835,105,'3300',16,M,600,'end')+label(450,214,'Each colored window = 220 samples (6.67%)',I)+label(450,244,'Distinct phase windows ≠ independent environments',O),'Example using approximate source chain length.')
panel('junction-risk','Crossing one join versus any join',335,
 ''.join(rect(62+i*185,85,180,48,[B,G,O,B][i],[B,G,O,B][i],3)+txt(152+i*185,115,f'Run {i+1}',16,'white',700,'middle') for i in range(4))+rect(140,153,185,34,'#fce0cd',O,4)+label(232,176,'220-row window',O)+line(247,79,247,200,R,2,dash=True)+line(432,79,432,200,R,2,dash=True)+line(617,79,617,200,R,2,dash=True)+label(450,224,'One specified join: 219 / 3,300 ≈ 6.64%',B)+label(450,258,'Any of 15 equal-length joins: 3,285 / 3,300 ≈ 99.55%',R),'Equal-length illustrative runs, integer starts, 220 samples; count actual boundaries for real data.')
trio('constructor','Initialize state, disturbances and measurements',[
 ('Plant',['Mass, I, DT','8 targets / actual','Truth and history'],B),('Disturbance',['Fixed vector','Force in world','Torque in body'],O),('Navigation',['Bias constants','Noise on sampling','Delay history'],G)],'Verify copy semantics, clocks, seeded RNG and startup.')
trio('stress-knobs','Instructor fault panel: three physical stress knobs',[
 ('Mass',['mass_k','Increase inertia','Reduce thrust accel'],B),('Fan',['fan_k','Weaken actual jets','Less available force'],O),('Gravity',['gravity_scale','Scale replay pulse','More disturbance'],R)],'nav_delay separately stresses the measurement channel.')
panel('step-flow','The inner 2 ms integration sequence',344,
 ''.join(node(32+(i%3)*287,78+(i//3)*113,258,76,t,s,c) for i,(t,s,c) in enumerate([('1. Fan realization','lag and noise',B),('2. Wrench','sum and rotate',B),('3. Acceleration','Newton and Euler',O),('6. Clock + history','store truth snapshot',G),('5. Contacts','every fifth tick',R),('4. Integrate','v, p, w, q',O)]))+line(290,116,319,116,M,3,True)+line(577,116,606,116,M,3,True)+line(735,154,735,191,M,3,True)+line(606,229,577,229,M,3,True)+line(319,229,290,229,M,3,True),'Order matters: history records the updated physical state.')
chain('contact-flow','Collision handler from query to logged result',[
 ('Gate',['Coarse distance'],B),('Surface',['Cache / exact'],B),('Project',['Remove depth'],O),('Impulse',['Normal + slip'],R),('Log',['t, depth, vn, |w|'],G)],'Return early when outside, not penetrating, or already separating.')
pair('handover','dry_run switches between two control modes',
 ('Wrench mode',['Physics owns time','Plant integrates','Judge sees nav'],B),('Kinematic mode',['Shadow pose','Zero v and w','Judge sees truth'],O),'Handover is simplified; inspect state and clock continuity.')
panel('fidelity-ledger','Know the model boundary before trusting a result',326,
 card(24,76,414,202,'Represented',['6-DOF rigid body','Fan lag, allocation, noise','Delayed estimate','Gravity replay + contact','Configurable stress'],G)+card(462,76,414,202,'Missing / approximate',['Airflow, power, jitter','Real JAXA dynamics','Attitude bias / noise','Solver / contact detail','Static mesh'],O),'Use the fidelity ledger to select independent experiments.')
panel('case-timeline','How the model evolved after web failures',351,
 ''.join(node(28+(i%3)*290,74+(i//3)*115,264,76,t,s,c) for i,(t,s,c) in enumerate([('L1','Nominal calibration',B),('W6','Web handbacks',R),('P1','Synthetic pulses',O),('S8 / W13','Second controller',G),('v2.5 / v2.6','Paired recovery tests',G),('W10 / S6','3-axis + contact replay',R)]))+line(292,111,318,111,M,3,True)+line(582,111,608,111,M,3,True)+line(740,150,740,189,M,3,True)+line(608,227,582,227,M,3,True)+line(318,227,292,227,M,3,True),'Timeline refers to the supplied project narrative; raw logs not available.')
measurebar('p1-improvement','Reported perfect runs, before and after synthetic pulse work',[
 ('Before',3,'3 / 10',O),('After',10,'10 / 10',G)],10,'Reported small-sample offline experiment; not proof of web robustness.')
panel('w10-chain','Proposed W10 causal chain',323,
 rect(30,238,840,25,'#acb8c8',M,2)+label(635,256,'Deck',I)+bot(145,113,0,31)+line(145,146,145,199,R,4,True)+label(234,159,'downward pulse',R)+bot(444,205,-35,33)+path('M175 132 Q330 135 420 172',O,3,True)+angle_arc(444,205,52,115,350,R)+bot(735,123,-60,31)+path('M475 183 Q610 108 700 125',B,3,True)+label(790,183,'rotate / abort',R),'Conceptual schematic, not the recorded trajectory; replay reports 0.13 m and 61°.')
panel('paired-tests','Compare controllers under matched test inputs',317,
 node(289,74,322,70,'Shared test case','seed, course, phase, flags',O)+line(450,144,450,171,M,3)+line(450,171,240,171,M,3)+line(450,171,660,171,M,3)+line(240,171,240,189,M,3,True)+line(660,171,660,189,M,3,True)+card(24,190,414,90,'Controller A',['Record score and failures'],B)+card(462,190,414,90,'Controller B',['Same inputs, different policy'],G),'Contact-on and --nocontact answer different questions; preserve exact flags.')
pair('provenance','Reported results are not yet independently checked',
 ('W13 self-report',['203.51 points','0 / 937 failed solves','Absorbed pulses 92, 94 mN'],B),('Independent cross-check',['Align rosbag and clock','/rosout + duty.csv','Probe not yet run in source'],O),'W13 states Docker was stopped during analysis.')
panel('bias-learning','Velocity bias creates a steady PD offset',292,
 line(86,151,830,151,M,2,True)+circ(325,151,33,P,B)+circ(575,151,33,'#e3f1e8',G)+line(369,151,529,151,O,3,True)+label(450,128,'≈10.6 mm',O)+label(325,217,'Uncorrected equilibrium',B)+label(575,217,'Bias-corrected target',G),'Isolated scalar PD, no position bias and no other loads; displacement exaggerated.')
panel('next-transform','Next: recover the station frame from corresponding markers',308,
 grid(46,75,270,180,45)+ax(160,200,0,92,B,'u')+circ(115,115,7,O,O)+circ(270,155,7,G,G)+line(329,164,560,164,M,4,True)+label(445,143,'Fit R and t',O)+grid(580,75,270,180,45)+line(720,200,720,260,B,3,True)+line(720,200,628,200,B,3,True)+txt(736,258,'+Xo',16,B,700)+txt(628,219,'+Yo',16,B,700,'middle')+circ(675,115,7,O,O)+circ(830,155,7,G,G),'Check marker correspondences, units, determinant, and held-out residuals.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs.')
