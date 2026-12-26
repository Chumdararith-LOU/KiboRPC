"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-5.1'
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
# All diagrams are original instructional illustrations; not packet traces or log screenshots.
def timeaxis(name,title,lo,hi,points,caption):
 X=lambda t:100+700*(t-lo)/(hi-lo)
 b=line(65,180,850,180,M,3,True)
 for i,(t,desc,c) in enumerate(points):
  x=X(t);b+=circ(x,180,7,c,c)+line(x,180,x,113 if i%2==0 else 241,c,2)+label(x,94 if i%2==0 else 270,desc,c)+txt(x,152 if i%2==0 else 224,f'{t:+.3g} s',15,c,700,'middle')
 panel(name,title,322,b,caption)
# Lesson-specific numeric geometry.
def prof(d,v,a):
 ta=min(v/a, math.sqrt(d/a));vp=a*ta;tc=max(0,(d-a*ta*ta)/v);return ta,tc,vp,2*ta+tc
def sample(t,d,v,a):
 ta,tc,vp,T=prof(d,v,a);t=max(0,min(t,T));s1=.5*a*ta*ta
 if t>=T:return d,0,0
 if t<ta:return .5*a*t*t,a*t,a
 if t<ta+tc:return s1+vp*(t-ta),vp,0
 tr=T-t;return d-.5*a*tr*tr,a*tr,-a
def vpts(d,v,a):
 ta,tc,vp,T=prof(d,v,a);return [(0,0),(ta,vp),(ta+tc,vp),(T,0)]
def T(d,v,a):return prof(d,v,a)[-1]
def speedchart(name,title,d,v,a,caption):
 ta,tc,vp,t=prof(d,v,a);mx=math.ceil(t/5)*5
 plot(name,title,[('Feasible speed',vpts(d,v,a),B),('Speed cap',[(0,v),(mx,v)],O)],mx,.30,list(range(0,mx+1,5)),[0,.1,.2,.25,.3],'Time (s)','Speed (m/s)',caption,[(ta,vp,G),(ta+tc,vp,G)])
def schedule(name,title,rows,maxv,caption):
 x0=242;w=610;body=''
 for i,(lab,parts) in enumerate(rows):
  y=85+i*68;body+=txt(26,y+24,lab,17,I,700)+rect(x0,y,w,35,'#e6edf5',L,5)
  for start,dur,c,tag in parts:
   xx=x0+w*start/maxv;ww=w*dur/maxv
   body+=rect(xx,y,max(2,ww),35,c,c,4)
   if ww>42:body+=txt(xx+ww/2,y+23,tag,14,'white',700,'middle')
 for i in range(6):
  t=maxv*i/5;xx=x0+w*i/5;yy=85+68*len(rows)
  body+=line(xx,yy-15,xx,yy-6,M,1)+txt(xx,yy+10,f'{t:g}',14,M,400,'middle')
 body+=txt(850,85+68*len(rows)+34,'Time (s)',15,M,600,'end')
 panel(name,title,160+68*len(rows),body,caption)
def segment(name,title,ds,caption):
 b='';x=65
 for val,lab,c in ds:
  w=770*val/sum(v for v,_,__ in ds)
  b+=rect(x,101,w-2,72,c,c,4)+txt(x+w/2,129,lab,17,'white',700,'middle')+txt(x+w/2,151,f'{val:.3f} m',16,'white',600,'middle');x+=w
 b+=line(65,202,835,202,M,2,True)+label(450,234,f'Total = {sum(v for v,_,__ in ds):.3f} m',I)
 panel(name,title,282,b,caption)
a=.034;v=.25;d=3;ta,tc,vp,tot=prof(d,v,a);s1=.5*a*ta**2;sw=v*v/a
panel('robot-leg','One planned straight leg: start and finish at rest',305,
 line(118,150,782,150,M,3,True,dash=True)+bot(118,150,0,40)+target(782,150)+label(118,222,'Start: v = 0',B)+label(782,222,'Target: v = 0',G)+label(450,120,'3.00 m',I)+label(450,264,'a = 0.034 m/s² • v cap = 0.25 m/s',O),'Conceptual path only; not official course geometry.')
plot('teaser-profiles','Two candidate speed profiles for 3 m',[('Feasible trapezoid',vpts(d,v,a),B),('Uncapped triangle',vpts(d,1,a),R)],20,.35,[0,5,10,15,20],[0,.1,.2,.25,.3],'Time (s)','Speed (m/s)','Both areas are 3 m; only the blue profile respects the 0.25 m/s cap.')
plot('speed-trap','The faster candidate crosses the cap',[('Uncapped triangle',vpts(d,1,a),R),('Speed cap',[(0,.25),(20,.25)],O),('Feasible',vpts(d,v,a),B)],20,.35,[0,5,10,15,20],[0,.1,.2,.25,.3],'Time (s)','Speed (m/s)','Uncapped peak 0.3194 m/s at 9.393 s; infeasible for this cap.',[(math.sqrt(d/a),math.sqrt(d*a),R)])
measurebar('turn-switch','All five switch angles are below 90°',[(lab,math.degrees(.25/alpha),f'{math.degrees(.25/alpha):.2f}°',B) for lab,alpha in [('z full',.6273),('y full',.3251),('x full',.2224),('z ETA .35',.2195),('z balanced',.5018)]]+[('Required turn',90,'90°',O)],90,'Switch = W²/α; W = .5 rad/s. Each requires cruise.')
tab('turn-correction','Correct 90° turn times with the rate cap',['Case','Uncapped (s)','Cap-aware (s)','Uncapped peak'],[[lab,f'{2*math.sqrt(math.pi/2/alpha):.3f}',f'{math.pi+.5/alpha:.3f}',f'{math.sqrt(alpha*math.pi/2):.3f} rad/s'] for lab,alpha in [('z full',.6273),('y full',.3251),('x full',.2224),('z ETA .35',.2195),('z balanced',.5018)]],[220,207,207,214],'Uncapped numbers cannot satisfy 0.5 rad/s. Qualitative ordering survives.')
chain('planner-model-loop','Predict first; execute and measure later',[('Cost model',['Leg estimates'],B),('Route planner',['Choose order'],O),('Motion control',['Reference'],B),('Robot + feedback',['Measured state'],G)],'Do not confuse an estimate with actual travel or a judge result.')
panel('matrix','A 13 × 13 matrix caches ordered leg costs',474,
 ''.join(rect(67+j*26,90+i*26,25,25,'#dce5ee' if i==j else '#dbe9ff' if i!=2 or j!=9 else '#bd761d',L,2) for i in range(13) for j in range(13))+txt(405,82,'Destination j',15,M,600,'end')+txt(65,73,'Start i ↓',15,M,600)+card(448,95,415,128,'169 stored cells',['13 diagonal cells','156 non-self directed pairs'],B)+card(448,252,415,128,'Compute, then reuse',['Leg time can be directional','No flight required for each path'],G),'Matrix size illustration; actual endpoint conventions determine needed edges.')
panel('elevator-analogy','Short vs long elevator rides',340,
 rect(52,76,344,202,'#eef2f7',L,8)+rect(504,76,344,202,'#eef2f7',L,8)+''.join(line(74,104+i*40,176,104+i*40,M,1)+line(526,97+i*27,628,97+i*27,M,1) for i in range(5))+rect(104,204,56,45,P,B,6)+line(130,195,130,149,B,3,True)+rect(555,231,56,35,P,B,6)+line(583,222,583,99,G,3,True)+txt(188,137,'Short ride',20,B,700)+txt(188,164,'Ramp / brake',16,I)+txt(639,137,'Long ride',20,G,700)+txt(639,164,'Cruise possible',16,I)+label(225,304,'No cruise',B)+label(675,304,'Speed cap reached',G),'Idealized analogy; real lifts may use jerk-limited profiles.')
panel('train-analogy','The next station determines the profile',345,
 line(72,128,828,128,M,3)+line(72,243,828,243,M,3)+''.join(rect(x,y-22,38,44,'#e8edf3',M,3) for x,y in [(72,128),(350,128),(72,243),(790,243)])+rect(132,106,88,37,P,B,7)+circ(152,145,7,I,I)+circ(200,145,7,I,I)+line(224,125,329,125,B,3,True)+rect(132,221,88,37,P,B,7)+circ(152,260,7,I,I)+circ(200,260,7,I,I)+line(224,240,770,240,G,3,True)+label(450,90,'Short hop: accelerate then brake',B)+label(450,205,'Long hop: accelerate, cruise, brake',G)+label(450,303,'Same speed limit • different distance',I),'Schematic route; not a real train acceleration measurement.')
schedule('jobs-analogy','Two jobs: serial versus simultaneous',[('Serial',[(0,12,B,'12 s'),(12,8,O,'8 s')]),('Concurrent job A',[(0,12,B,'12 s')]),('Concurrent job B',[(0,8,O,'8 s')])],20,'Serial total 20 s; independent concurrent total 12 s.')
panel('area-distance','Area under speed is distance',340,
 line(86,268,840,268,M,2,True)+line(86,268,86,76,M,2,True)+polygon([(86,268),(310,95),(600,95),(815,268)],'#dce9fb',B,3)+line(310,95,310,268,B,2,dash=True)+line(600,95,600,268,B,2,dash=True)+label(197,247,'Ramp',B)+label(455,196,'Cruise',B)+label(706,247,'Brake',B)+txt(96,65,'Speed',16,M,600)+txt(850,291,'Time',16,M,600,'end'),'Slopes: +a, zero, −a. Triangle/rectangle/triangle areas sum to distance.')
def triplegraphs(name,title,caption):
 b='';X=lambda t:133+706*t/tot
 for j,(lab,ys,lo,hi,c) in enumerate([('Position (m)',[(tot*i/100,sample(tot*i/100,d,v,a)[0]) for i in range(101)],0,3,B),('Speed (m/s)',vpts(d,v,a),0,.25,G),('Acceleration (m/s²)',[(0,a),(ta,a),(ta,0),(ta+tc,0),(ta+tc,-a),(tot,-a),(tot,0)],-a,a,O)]):
  top=83+j*116;bottom=top+87;Y=lambda y:bottom-(y-lo)/(hi-lo)*82
  b+=rect(133,top,706,87,'white',L,4)+txt(133,top-6,lab,14,I,600)+txt(122,Y(hi)+5,f'{hi:g}',13,M,400,'end')+txt(122,Y(lo)+5,f'{lo:g}',13,M,400,'end')
  for t in [ta,ta+tc]:b+=line(X(t),top,X(t),bottom,M,1,dash=True)
  if lo<0:b+=line(133,Y(0),839,Y(0),L,1)
  b+=path('M'+'L'.join(f'{X(t):.4f} {Y(y):.4f}' for t,y in ys),c,3)
 for t,lab in [(0,'0'),(ta,'7.353'),(ta+tc,'12.0'),(tot,'19.353')]:b+=txt(X(t),435,lab,14,M,600,'middle')
 b+=txt(839,455,'Time (s)',14,M,600,'end')
 panel(name,title,492,b,caption)
triplegraphs('three-graphs','The same 3 m leg in three graphs','Position rises continuously; speed is continuous; ideal acceleration jumps.')
panel('ramp-distance','Derive a ramp from constant acceleration',300,
 line(82,218,820,218,M,2,True)+line(82,218,82,76,M,2,True)+polygon([(82,218),(600,86),(600,218)],'#dce9fb',B,3)+line(600,86,600,218,O,2,dash=True)+label(340,183,'Area = ½ × tₐ × vₚ',B)+label(600,246,'tₐ = vₚ/a',O)+txt(610,94,'vₚ',18,B,700)+txt(82,66,'Speed',15,M,600)+txt(833,246,'Time',15,M,600,'end'),'Ramp area sₐ = vₚ²/(2a); both symmetric ramps total vₚ²/a.')
segment('switch-segments','Switch distance is both ramps combined',[(s1,'Accelerate',B),(s1,'Brake',O)],'At a=.034, cap=.25, each ramp is 0.919118 m; switch = 1.838235 m.')
speedchart('triangle-numeric','1 m: triangular profile',1,v,a,'Peak .184391 m/s, total 10.846523 s; cap is not reached.')
speedchart('trapezoid-numeric','3 m: trapezoidal profile',d,v,a,'Ramp 7.352941 s, cruise 4.647059 s, brake 7.352941 s.')
segment('distance-slices','Where the 3 metres come from',[(s1,'Accelerate',B),(d-2*s1,'Cruise',G),(s1,'Brake',O)],'Ramp + cruise + brake = .919118 + 1.161765 + .919118 m.')
plot('time-curve','Travel time is continuous at the switch',[('Feasible T(d)',[(6*i/200,T(6*i/200,v,a)) for i in range(201)],B)],6,35,[0,1,2,3,4,5,6],[0,5,10,15,20,25,30,35],'Distance (m)','Time (s)','At switch 1.838235 m, T=14.705882 s; curved below, linear above.',[(sw,2*v/a,O)])
plot('slope-curve','The first derivative joins at 1/v',[('dT/dd',[(.2+5.8*i/200,1/math.sqrt(a*(.2+5.8*i/200)) if .2+5.8*i/200<sw else 1/v) for i in range(201)],G)],6,13,[0,1,2,3,4,5,6],[0,2,4,6,8,10,12],'Distance (m)','Slope (s/m)','Both slopes = 4 s/m at the switch; slope diverges as d approaches zero.',[(sw,1/v,O)])
panel('profile-flow','Choose the branch from the distance',356,
 node(315,70,270,62,'Compute d* = v²/a','Validate limits',B)+line(450,132,450,160,M,2,True)+node(315,160,270,65,'d > d* ?','Compare in same units',O)+line(315,194,184,194,M,2)+line(184,194,184,245,M,2,True)+line(585,194,718,194,M,2)+line(718,194,718,245,M,2,True)+label(236,183,'No',B)+label(663,183,'Yes',G)+node(42,246,284,65,'Triangle','T = 2√(d/a)',B)+node(574,246,284,65,'Trapezoid','T = d/v + v/a',G),'At equality the triangle branch returns the same time; cruise = 0.')
tab('units','One scalar formula, two physical interpretations',['Parameter','Translation','Rotation'],[['Distance','d (m)','θ (rad)'],['Acceleration','a (m/s²)','α (rad/s²)'],['Cap','v (m/s)','W (rad/s)'],['Time','T (s)','T (s)']],[260,294,294],'Convert degrees to radians before angular calculation.')
tab('sampler-branches','Three interior sampling branches',['Phase','Position','Speed','Accel.'],[['Accelerate','½at²','at','+a'],['Cruise','s₁ + vₚ(t − tₐ)','vₚ','0'],['Brake','S − ½a(T − t)²','a(T − t)','−a'],['At end','S','0','0']],[170,350,195,133],'Time is clamped to [0,T]; each profile uses its own duration.')
panel('brake-backward','Brake by counting backward from the target',298,
 line(97,152,805,152,M,3,True)+bot(550,152,0,29)+target(805,152)+line(550,105,805,105,O,3,True)+label(677,91,'Remaining distance = ½a tᵣ²',O)+label(550,207,'s(t)',B)+label(805,207,'S',G)+label(450,258,'tᵣ = T − t  →  s = S − ½a tᵣ²',I),'Example at t=16 s: remaining 0.191118 m, speed .114 m/s.')
tab('join-values','Corrected Lab C phase boundaries',['Phase','Time (s)','Position (m)','Speed (m/s)'],[['Start','0','0','0'],['Accel → cruise','7.352941','0.919118','0.25'],['Cruise → brake','12','2.080882','0.25'],['End','19.352941','3','0']],[222,207,212,207],'The original notes confused a single ramp with the combined ramp distance.')
triplegraphs('join-graphs','At the joins: position and speed match','Dashed lines locate both joins. Acceleration intentionally jumps between phases.')
schedule('parallel-sequential','Same tasks, different completion times',[('Serial',[(0,28.1,B,'Push 28.1'),(28.1,9.1,O,'Turn 9.1')]),('Concurrent push',[(0,28.1,B,'Push 28.1')]),('Concurrent turn',[(0,9.1,O,'Turn 9.1')])],40,'Flight only: sum = 37.2, max = 28.1 s if both motions feasible.')
schedule('rotation-dominates','Rotation can also determine leg duration',[('Translation',[(0,5,B,'5 s')]),('Rotation',[(0,8,O,'8 s')]),('Leg',[(0,8,G,'max = 8 s')])],10,'Once translation finishes, its ideal position reference remains at rest.')
pair('cost-comparison','Two model contracts',('MotionModel',['Translation + rotation','+ conditional settle','+ overhead'],B),('FanModel',['max(push, turn)','+ conditional settle','Full Leg construction'],G),'A full Leg estimate may require directional allocation/balance checks.')
panel('inverse-branches','A requested duration selects the inverse branch',330,
 line(82,140,818,140,M,3,True)+rect(82,115,248,50,'#f9e3e3',R,4)+rect(330,115,248,50,'#faecd7',O,4)+rect(578,115,240,50,'#e3f1e8',G,4)+label(206,146,'Impossible',R)+label(454,146,'Trapezoid',O)+label(698,146,'Triangle',G)+label(330,197,'d/v',R)+label(578,197,'2d/v',G)+label(206,243,'No finite a',R)+label(454,243,'a = v/(T − d/v)',O)+label(698,243,'a = 4d/T²',G),'Positive distance and speed cap. At T=2d/v both finite formulas agree.')
plot('inverse-curve','Required acceleration rises near the speed limit',[('a needed',[(13+17*i/160, .25/(13+17*i/160-12) if 13+17*i/160<24 else 12/(13+17*i/160)**2) for i in range(161)],B)],30,.26,[0,6,12,18,24,30],[0,.05,.1,.15,.2,.25],'Requested time (s)','Required acceleration (m/s²)','3 m with .25 cap: no finite acceleration at T≤12 s.',[(tot,.034,G)])
measurebar('calibration-bars','Translation acceleration: nominal vs refit',[('Nominal .4 × best',.0225,'.0225',B),('E1 reported',.014,'.014',O),('E2 refit',.010,'.010',G)],.025,'Units m/s². These are reported input estimates, not independently measured here.')
measurebar('direction-capacity','Direction changes the modeled force budget',[('Nose',.181,'.181 N',B),('Typical',.082,'.082 N',G),('Weak direction',.071,'.071 N',O)],.181,'a = ηF/m. Reported model capacities, not a new hardware measurement.')
chain('fit-chain','Calibration workflow: do not mistake fit for proof',[('Measure',['Real timings'],B),('Fit',['Estimate inputs'],O),('Validate',['New run data'],G),('Inspect error',['Margins'],B)],'Matching the same notebook estimates checks arithmetic, not independent physical accuracy.')
tab('switch-table','Translation switch distances',['Model','a (m/s²)','v (m/s)','d* (m)'],[[lab,str(a0),str(v0),f'{v0*v0/a0:.3f}'] for lab,a0,v0 in [('Baseline nominal',.0225,.2),('Baseline refit',.01,.2),('Fan nose',.0338,.25),('Fan typical',.0153,.25),('Fan weakest',.0132,.25)]],[280,190,190,188],'Same speed cap does not imply same switch distance.')
plot('three-m-controller','Translation comparison for the same 3 m',[('Baseline .010',vpts(3,.2,.01),O),('Fan .034',vpts(3,.25,.034),B)],35,.3,[0,5,10,15,20,25,30,35],[0,.1,.2,.25,.3],'Time (s)','Speed (m/s)','Ideal translation alone: 34.641 vs 19.353 seconds; fan example is near nose authority.')
plot('cap-sensitivity','2 m: increasing the cap makes no difference',[('Both caps: same profile',vpts(2,.25,.0152),B),('Cap .25',[(0,.25),(25,.25)],O),('Cap .30',[(0,.30),(25,.30)],G)],25,.32,[0,5,10,15,20,25],[0,.1,.2,.25,.3],'Time (s)','Speed (m/s)','Same peak √(.0152×2)≈.1744 m/s, total≈22.942 s.')
measurebar('braking-cost','At reached speed, stopping distance grows quadratically',[('0.25 m/s',.25**2/(2*.0152),'2.056 m',B),('0.30 m/s',.30**2/(2*.0152),'2.961 m',O)],3,'Assume symmetric a=.0152 m/s². Ratio 1.44; compare only when that speed is reached.')
panel('cp12-path','E3 goal leg: 6.39 m plus 179° rotation',312,
 line(105,154,792,154,M,3,True,dash=True)+bot(105,154,0,36)+bot(792,154,179,36)+label(105,221,'Initial pose',B)+label(792,221,'Goal pose',G)+label(450,127,'6.39 m',I)+label(450,270,'179° angular change',O),'Schematic based on supplied rounded distances/angles; not actual course geometry.')
tab('notebook-totals','Reconstructed times vs rounded notebook estimates',['CP','Push','Turn','+ settle total','Logged'],[['1','25.846','6.584','35.430','35.4'],['5','32.062','5.424','40.487','40.5'],['12','51.950','9.584','64.534','64.6']],[100,180,180,220,168],'Seconds. Baseline refit +3 s; assume no separate extra overhead.')
schedule('saving-schedules','3 m + 167° model comparison',[('Baseline serial',[(0,34.641,B,'Push 34.641'),(34.641,9.104,O,'Turn'),(43.745,3,M,'3')]),('Fan push',[(0,28.1,B,'Push 28.1'),(28.1,1.6,G,'')]),('Fan turn',[(0,28.1,O,'Turn ≤ 28.1 (bound)')])],50,'Fan settle 1.6 s (thin green block); actual fan turn time not provided.')
measurebar('saving-waterfall','Conditional decomposition of 17.045 s saving',[('Acceleration',6.541,'6.541 s',B),('Overlap',9.104,'9.104 s',O),('Settle',1.4,'1.400 s',G),('Total',17.045,'17.045 s',M)],17.045,'Chosen model decomposition; the components sum exactly up to rounding.')
chain('three-consumers','One model feeds three decisions',[('Price legs',['Route matrix'],B),('Budget check',['Remaining time'],G),('Timeout',['Local wait policy'],O)],'Common predictions should be checked against actual state and remaining official obligations.')
chain('padding-ledger','Checkpoint overhead in the supplied fan model',[('Stillness',['.3 s'],B),('Hold',['~1.0 s'],O),('Margin',['.3 s'],G),('Subtotal',['1.6 s'],B)],'Reported engineering model, not an official timing specification.')
measurebar('goal-factor','Goal leg model comparison: reported factors',[('Baseline factor',1.15,'1.15×',O),('Fan factor',1.0,'1.00×',B),('L1 actual/plan',40.2/40.1,'1.0025×',G)],1.25,'One L1 measurement and reported baseline range .1.10–1.20× do not prove worst-case bounds.'.replace('.1.10','1.10'))
panel('go-home-ledger','Illustrative remaining-time ledger: 297.4 s',290,
 ''.join(rect(46+806*q/300,92,806*w/300,55,c,c,4) for q,w,c in [(0,220,B),(220,29.4,O),(249.4,42,G),(291.4,6,M)])+line(852,75,852,164,R,3)+label(841,187,'300 s',R)+label(342,125,'Elapsed 220 s','white')+label(450,223,'220 + 1.05 × (28 + 40) + 6 = 297.4',I)+label(450,251,'Nominal remaining margin = 2.6 s',G),'Orange: candidate, green: goal, gray: reserve. This is an estimate, not proof.')
panel('timeout-timeline','A 60-second timeout is below the later estimate',297,
 line(80,151,833,151,M,3,True)+line(80+753*60/100,90,80+753*60/100,220,R,3)+line(80+753*61.534/100,145,80+753*61.534/100,235,B,2)+line(80+753*64.534/100,100,80+753*64.534/100,151,G,2)+label(512,77,'60 s old cap',R)+line(532,81,80+753*.6,90,R,1)+label(550,251,'61.534 s flight',B)+label(675,89,'64.534 s with settle',G)+label(80,183,'0',M)+label(833,183,'100 s',M),'Refitted v1.1 estimate compared with reported v1.0 policy; different versions.')
plot('timeout-curve','Timeout policy: clamp(1.5 × estimate + 15, 25, 100)',[('Local timeout',[(x,max(25,min(100,1.5*x+15))) for x in [0,20/3,170/3,100]],B),('Estimate',[(0,0),(100,100)],M)],100,110,[0,20,40,60,80,100],[0,25,50,75,100],'Estimate (s)','Timeout (s)','CP12 flight 61.534 s → unclamped 107.302 → 100 s.',[(61.534,100,O)])
panel('ref-pipeline','Two scalar profiles become six reference quantities',314,
 node(28,76,245,68,'Push sampler','s, ṡ, s̈',B)+line(273,110,304,110,B,3,True)+node(306,76,245,68,'World mapping','p, v, a',B)+node(28,180,245,68,'Turn sampler','θ, θ̇, θ̈',O)+line(273,214,304,214,O,3,True)+node(306,180,245,68,'Axis mapping','q, ω, α',O)+line(551,110,615,110,B,3)+line(615,110,615,162,B,3)+line(551,214,615,214,O,3)+line(615,214,615,162,O,3)+line(615,162,645,162,G,3,True)+node(647,127,225,70,'Reference','p, v, a, q, ω, α',G),'Two independent streams, combined into a reference. Actual state comes from navigation.')
panel('world-path','World translation: p = p₀ + u × s',309,
 line(108,129,790,129,M,3,True)+bot(108,129,0,25)+bot(317,129,0,28)+target(790,129)+label(108,195,'(1,2,0)',M)+label(317,195,'(1.919,2,0)',B)+label(790,195,'(4,2,0)',G)+label(450,245,'u = (1,0,0), s = 0.919118 m',I),'World-frame path illustration; no actual position measurement.')
panel('rotation-path','Rotation uses the fixed-axis angular scalar',305,
 bot(210,148,0,45)+arrowvec(210,148,0,93,B)+bot(690,148,-75,45)+arrowvec(690,148,75,93,O)+line(340,148,560,148,M,3,True)+label(450,129,'Increment θ',O)+label(210,232,'Initial q₀',B)+label(690,232,'q₀ ⊗ q_axis(θ)',O),'Illustration assumes the source convention: right multiplication for a body-relative axis.')
panel('lead-limit','Reference progress can lead the measured robot',299,
 line(85,148,826,148,M,2,True)+bot(301,148,0,32)+target(590,148)+line(301,95,590,95,O,3,True)+label(445,80,'Reference − measured',O)+label(301,217,'Measured progress',B)+label(590,217,'Next reference',G)+label(450,255,'If gap > LEAD_M, pause reference advance',I),'Pausing a reference does not physically stop the robot instantly.')
panel('next-routing','Next: choose the order of checkpoint visits',330,
 circ(100,180,19,P,B)+circ(300,95,19,'#e4f1e8',G)+circ(460,230,19,'#e4f1e8',G)+circ(650,98,19,'#e4f1e8',G)+circ(800,224,19,'#fae6ce',O)+line(117,171,283,103,B,3,True)+line(315,106,445,220,B,3,True)+line(475,220,635,108,B,3,True)+line(664,112,787,210,B,3,True)+line(119,191,443,228,M,2,dash=True)+line(317,94,632,97,M,2,dash=True)+label(100,222,'Start',B)+label(300,69,'A',G)+label(460,271,'B',G)+label(650,72,'C',G)+label(800,265,'Goal',O),'Edges have model costs; Held–Karp searches orders using subset and last node.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs')
