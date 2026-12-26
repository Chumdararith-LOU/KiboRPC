"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-2.7'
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
from fan_labs import *
def hbars(name,title,rows,maximum,footer=''):
 h=112+len(rows)*53;b=''
 for i,(lab,val,show,col) in enumerate(rows):
  y=72+i*53;b+=txt(26,y+21,lab,18,I,600)+rect(288,y,470,27,'#e6edf5','#e6edf5',4)+rect(288,y,max(2,470*val/maximum),27,col,col,4)+txt(770,y+20,show,17,I,700)
 panel(name,title,h,b,footer)
# avoid shadowing style constants with math constants from model import
B='#3569d4';R='#c34b45';G='#278753';O='#bd761d';I='#192636';M='#617080';L='#d6dfe8';P='#dce9fb'
def fanset(selected,x=75,y=108,step=86,values=None,col=B):
 b=''
 for j in range(8):
  xx=x+j*step;on=j in selected;b+=rect(xx,y,step-10,52,col if on else '#e6edf5',col if on else L,6)+txt(xx+(step-10)/2,y+31,str(j),21,'#ffffff' if on else M,700,'middle')
  if values is not None:b+=txt(xx+(step-10)/2,y+75,values[j],15,I,600,'middle')
 return b
def chart(name,title,series,xmax,ymax,xticks,yticks,xlab,ylab,caption='',markers=()):
 h=425;X=lambda v:92+755*v/xmax;Y=lambda v:300-220*v/ymax
 b=rect(92,80,755,220,'#fff',L,2)
 for v in xticks:b+=line(X(v),80,X(v),300,L,1)+txt(X(v),322,f'{v:g}',15,M,400,'middle')
 for v in yticks:b+=line(92,Y(v),847,Y(v),L,1)+txt(82,Y(v)+4,f'{v:g}',15,M,400,'end')
 b+=txt(92,69,ylab,14,M,600)+txt(847,343,xlab,14,M,600,'end')
 for k,(lab,points,color) in enumerate(series):
  b+=path('M'+'L'.join(f'{X(x):.2f} {Y(y):.2f}' for x,y in points),color,3)
  xx=92+k*242;b+=line(xx,372,xx+30,372,color,3)+txt(xx+38,377,lab,15,I,600)
 for x,labelname,color in markers:
  b+=line(X(x),80,X(x),300,color,2,False,True)+txt(X(x)-7,101,labelname,15,color,700,'end')
 panel(name,title,h,b,caption)
def groupbars(name,title,first,second,l1,l2,caption,ym=100):
 h=435;b='';X=lambda j:110+j*94;Y=lambda v:321-235*v/ym
 for t in [0,ym/4,ym/2,3*ym/4,ym]:
  b+=line(85,Y(t),850,Y(t),L,1)+txt(73,Y(t)+5,f'{t:g}',14,M,400,'end')
 for j,(x,y) in enumerate(zip(first,second)):
  xx=X(j);b+=rect(xx-26,Y(x),24,max(1,321-Y(x)),B,B,2)+rect(xx+2,Y(y),24,max(1,321-Y(y)),G,G,2)+txt(xx,345,str(j),18,I,600,'middle')
  if x>0:b+=txt(xx-14,Y(x)-12,f'{x:.1f}',12,B,600,'middle')
  if y>0:b+=txt(xx+14,Y(y)-7,f'{y:.1f}',12,G,600,'middle')
 b+=txt(86,72,'Force (mN)',15,M,600)+txt(856,345,'Fan',16,M,600,'end')+rect(114,365,16,16,B,B,3)+txt(137,379,l1,15,I,600)+rect(429,365,16,16,G,G,3)+txt(452,379,l2,15,I,600)
 panel(name,title,h,b,caption)
panel('one-way','Fans provide nonnegative thrust in fixed directions',300,
 bot(180,139,0,40)+line(222,139,359,139,B,5,True)+label(280,115,'Positive force',B)+txt(180,212,'0 ≤ f ≤ 60 mN',19,I,700,'middle')+
 bot(670,139,180,40)+line(628,139,493,139,G,5,True)+label(558,115,'Use opposite fans',G)+txt(670,212,'No negative fan thrust',19,I,700,'middle'),
 'A negative wrench component is achieved through another fan set, not a negative magnitude.')
panel('wrench-eight','Six requested components → eight fan magnitudes',320,
 card(25,70,275,194,'Body wrench',['Fx, Fy, Fz (N)','Tx, Ty, Tz (N·m)'],B)+line(307,163,380,163,M,3,True)+
 ''.join(rect(402+(j%4)*117,78+(j//4)*89,104,72,'#e5edf9',B,7)+txt(454+(j%4)*117,121+(j//4)*89,'f'+str(j),22,B,700,'middle') for j in range(8)),
 'Allocation maps six requested components to eight nonnegative scalar demands.')
pipeline('pipeline','From desired wrench to robot acceleration',
 [('Allocate',['Sign tables'],B),('Shift',['Subtract min'],G),('Duty',['Square root'],O),('Protect',['Clip / top 4'],R),('Realise',['Lag + noise'],B)],
 'The final body wrench enters the equations of motion in Module 2.6.')
tab('direction-table','Directions: all eight sign combinations',
 ['Fan','VEC x','VEC y','VEC z','POS signs'],[(str(j),*('+' if v>0 else '−' for v in s),''.join('−' if v>0 else '+' for v in s)) for j,s in enumerate(SIGNS)],[130,160,160,160,242],
 'a = .754180; b = .414799; c = .509072. POS signs are opposite to VEC signs in the reconstructed layout.')
def cuboid():
 # project POS signs onto isometric coordinates; arrows represent VEC projected toward interior
 coords=[]
 for p in POS:
  s=[1 if x>0 else -1 for x in p];coords.append((240+90*s[0]+66*s[1],205-35*s[0]+28*s[1]-65*s[2]))
 z=''
 for i in range(8):
  for j in range(i+1,8):
   if sum(a!=b for a,b in zip(SIGNS[i],SIGNS[j]))==1:z+=line(*coords[i],*coords[j],M,2,False,True)
 for i,(x,y) in enumerate(coords):
  z+=circ(x,y,16,P,B)+txt(x,y+6,i,16,B,700,'middle')
 return z
panel('geometry','Coordinate sign layout (not a literal cubical robot)',390,
 cuboid()+card(468,81,408,234,'Reconstructed body coordinates',['Position magnitudes (m):','0.045, 0.070, 0.0555','Direction magnitudes:','0.754180, 0.414799, 0.509072','Opposite signs for POS and VEC'],B),
 'Schematic of eight corner sign combinations. Compare exact POS/VEC against the repository.')
panel('arm-geometry','One fan creates both force and torque',345,
 circ(209,172,87,P,B)+circ(209,172,5,M,M)+circ(226,162,6,R,R)+line(226,162,291,99,O,4,True)+circ(291,99,9,O,O)+line(291,99,251,143,B,5,True)+
 txt(300,93,'Fan 0',18,O,700)+txt(222,198,'CG',17,R,700)+txt(266,125,'r',17,O,700)+txt(320,151,'Force direction',17,B,700)+
 card(487,76,387,215,'Compute the moment',['r = POS − CG','ARM = r × VEC','Torque = f · ARM','Sum over all eight fans'],G),
 'ARM is a vector torque-per-unit-force coefficient, units metres.')
panel('matrix','Six rows × eight columns',360,
 rect(52,83,483,215,'#fff',L,7)+''.join(rect(63+57*j,98+29*k,49,23,'#dce9fb' if k<3 else '#e3f1e8',L,3)+txt(87+57*j,114+29*k,f'{j}',13,I,600,'middle') for k in range(6) for j in range(8))+
 txt(294,74,'A: each column is one fan wrench',17,I,700,'middle')+
 txt(552,192,'×',30,I,700)+rect(589,82,53,215,'#fff',L,6)+''.join(txt(616,104+26*j,'f'+str(j),15,B,600,'middle') for j in range(8))+
 txt(659,192,'=',30,I,700)+card(699,84,173,213,'Wrench',['Fx','Fy','Fz','Tx','Ty','Tz'],G),
 'Rank 6 in this layout → nullity 2; bounds 0 ≤ fᵢ ≤ 0.06 N.')
panel('force-column','Pure +X: four equal pushes add on X',275,
 fanset({4,5,6,7},71,86,94,['0','0','0','0','16.57','16.57','16.57','16.57'])+
 line(435,205,795,205,B,5,True)+txt(435,188,'X force = 4a × f = 50 mN',19,B,700),
 'Numbers under fans are individual force in mN for a +0.05 N request.')
hbars('anisotropy','50 mN request: peak fan effort differs by direction',
 [('+X',16.574,'16.57 mN',B),('+Y',30.135,'30.14 mN',O),('+Z',24.554,'24.55 mN',G)],60,
 '60 mN is the per-fan cap; Y costs 1.82× the peak demand of X.')
panel('torque-column','Pure +Z torque: antipodal forces cancel, moments add',275,
 fanset({0,3,6,7},71,87,94,['7.326','0','0','7.326','0','0','7.326','7.326'],G)+
 txt(450,214,'4 × 0.03412666 m × 0.00732565 N = 0.001 N·m',20,G,700,'middle'),
 'Fan labels show individual force in mN for a +1 mN·m Z torque request.')
hbars('torque-cap','Different moment arms create different torque capacities',
 [('X torque',3.027283,'3.03',O),('Y torque',4.547706,'4.55',B),('Z torque',8.190399,'8.19',G)],8.190399,
 'Units mN·m at 60 mN on the selected four fans. These are pure torque caps.')
panel('column-heatmap','The 12 signed allocation columns',410,
 ''.join(txt(165+58*j,84,['+Fx','−Fx','+Fy','−Fy','+Fz','−Fz','+Tx','−Tx','+Ty','−Ty','+Tz','−Tz'][j],15,I,700,'middle') for j in range(12))+
 ''.join(txt(53,119+31*i,'Fan '+str(i),16,M,600)+''.join(rect(139+58*j,98+31*i,52,26,(B if j<6 else G) if i in (PLUS[j//2] if j%2==0 else MINUS[j//2]) else '#edf1f5',L,4) for j in range(12)) for i in range(8)),
 'Coloured cells identify nonzero weights; blue force, green torque. Each row has six coloured cells.')
pipeline('sign-split','A negative command never needs a negative fan magnitude',
 [('Signed y',['Fx = −50 mN'],O),('Split',['y⁺ = 0','y⁻ = 50 mN'],B),('Select WM',['Use fans 0–3'],G),('Magnitudes',['16.57 mN each'],B)],
 'Positive/negative parts are multiplied by their corresponding nonnegative column weights.')
panel('sign-example','Add the contributions: −X and +Y',
 330,fanset({0,1,2,3,6,7},71,87,94,['16.57','28.63','28.63','16.57','0','0','12.05','12.05'])+
 txt(450,208,'−X: indices 0,1,2,3  |  +Y: indices 1,2,6,7',19,I,700,'middle')+
 txt(450,245,'Fans 1 and 2 get both contributions.',19,B,700,'middle'),
 'Example F = (−0.05,+0.02,0) N, no torque; numbers shown in mN.')
panel('antipodal','Opposite fan directions cancel in pairs',315,
 ''.join(rect(28+219*i,78,202,170)+circ(80+219*i,142,16,P,B)+circ(178+219*i,142,16,'#e3f1e8',G)+line(90+219*i,177,138+219*i,177,B,3,True)+line(169+219*i,200,121+219*i,200,G,3,True)+txt(80+219*i,148,p[0],16,B,700,'middle')+txt(178+219*i,148,p[1],16,G,700,'middle')+txt(129+219*i,112,'Antipodal',17,I,600,'middle') for i,p in enumerate([(0,7),(1,4),(2,5),(3,6)])),
 'Each pair has VECᵢ + VECⱼ = 0; all eight sum to zero.')
tab('torque-cancellation','Centre moment coefficients also sum to zero',
 ['Fan','X (m)','Y (m)','Z (m)'],[(str(j),*(f'{v:+.6f}' for v in CENTRE[j])) for j in range(4)]+[('Sum','0.000000','0.000000','0.000000')],[172,226,226,228],
 'Opposite corner repeats the same cross product; CG force term cancels as well.')
panel('null-groups','Two independent wrench-free directions',310,
 fanset(set(range(8)),71,79,94,['+1']*8,B)+fanset({1,3,5,7},71,191,94,['−1','+1','−1','+1','−1','+1','−1','+1'],G),
 'First row: all ones. Second row: alternating parity. Both map to zero wrench in the model.')
panel('example-contributions','Example A: fan 6 receives five contributions',330,
 card(25,76,415,198,'Force shares',['Fx: 9.945 mN','Fy: 12.054 mN','Fz: 0 mN'],B)+
 card(460,76,415,198,'Torque shares',['Tx: 9.910 mN','Ty: 6.597 mN','Tz: 3.663 mN','Total: 42.168 mN'],G),
 'Per-unit weights times requested components; all five nonzero contributions add.')
y=(.03,.02,.02,.0005,.0005,.0005);raw=allocate_raw(y);f=allocate(y)
groupbars('common-bars','Remove 3.663 mN from every fan', [1000*x for x in raw],[1000*x for x in f],'Raw allocation','After common shift','Peak 42.168 → 38.505 mN; total 207.959 → 178.657 mN. Same wrench.',50)
panel('common-balance','Both X groups lose the same amount',314,
 card(24,76,414,177,'Before shift',['+X group = 123.869 mN','−X group = 84.091 mN','Difference = 39.778 mN'],B)+
 card(462,76,414,177,'After shift',['+X group = 109.218 mN','−X group = 69.439 mN','Difference = 39.778 mN'],G),
 'The common 4 × 3.663 mN subtraction cancels in the difference; Fx stays 30 mN.')
chart('pwm-curve','Thrust is quadratic in duty (not linear)',
 [('Thrust',[(i/100,60*(i/100)**2) for i in range(101)],B)],
 1,60,[0,.25,.5,.75,1],[0,15,30,45,60],'Duty fraction','Force (mN)',
 '50% duty gives 15 mN; 95% force requires duty 0.974679.')
panel('regimes','Two regimes, one discontinuous rule',390,
 card(25,75,415,115,'0–3 requests > 60 mN',['Clip each over-limit fan only.'],B)+card(460,75,415,115,'4+ requests > 60 mN',['Top four full; other four OFF.'],R)+
 txt(230,222,'Illustrative outputs',17,I,700,'middle')+
 ''.join(rect(30+j*49,250,42,35,B if j in [0,1] else '#b9cce8',B if j in [0,1] else L,4)+txt(51+j*49,272,str(j),15,'#fff' if j in [0,1] else I,700,'middle') for j in range(8))+
 ''.join(rect(466+j*49,250,42,35,R if j in [1,2,6,7] else '#e6edf5',R if j in [1,2,6,7] else L,4)+txt(487+j*49,272,str(j),15,'#fff' if j in [1,2,6,7] else I,700,'middle') for j in range(8))+
 txt(230,315,'Only excess is clipped',17,B,700,'middle')+txt(668,315,'Non-survivors become zero',17,R,700,'middle'),
 'Exactly 60 mN does not count as over. Output sets shown for illustration.')
v=(.1,.1,0,0,0,0);fv=allocate(v);sv=saturate(fv)
groupbars('veer-bars','Mixed command: four fans hit the protection cliff',[1000*x for x in fv],[1000*x for x in sv],'Requested','Protected','Survivors 1, 2, 6, 7. Fans 4, 5 lose their forward contribution.',100)
panel('veer-vector','Requested diagonal force → protected sideways force',358,
 ax(235,259,0,138,M,'b')+line(235,259,350,144,B,5,True)+txt(354,111,'Requested',16,B,700,'middle')+txt(354,131,'(100,100)',16,B,700,'middle')+
 line(235,259,235,145,G,5,True)+txt(209,118,'Protected',16,G,700,'end')+txt(209,138,'(0,99.55)',16,G,700,'end')+
 angle_arc(235,259,72,45,90,O)+txt(275,188,'45°',17,O,700)+card(460,76,415,210,'What changed?',['Body X: 100 → 0 mN','Body Y: 100 → 99.55 mN','Forward component lost: 100%','This is protected command force.'],R),
 'Body axes, not a reconstructed flight trajectory. Physical response is smoothed by actuator lag and inertia.')
pair('pure-vs-mixed','Pure overload preserves direction; mixed overload may not',
 ('Pure +X',['Requested (200,0,0) mN','Protected (181.00,0,0) mN','Same direction, smaller magnitude'],G),
 ('Mixed +X/+Y',['Requested (100,100,0) mN','Protected (0,99.55,0) mN','Forward force goes to zero'],R),
 'Both activate the four-fan rule. Difference is the resulting set of directions.')
scl=.06/fv[1]
# Plot one-sided behavior near strict cliff (draw discontinuity intentionally).
samples=sorted(set([i/200 for i in range(251)]+[scl-1e-7,scl+1e-7]))
data=[(s,wrench(saturate([x*s for x in fv]))) for s in samples]
chart('cliff-curve','Mixing X and Y: one forward component collapses',
 [('Requested Fx',[(s,100*s) for s in samples],M),('Protected Fx',[(s,1000*r[0]) for s,r in data],R),('Protected Fy',[(s,1000*r[1]) for s,r in data],G)],
 1.25,130,[0,.25,.5,.75,1,1.25],[0,30,60,90,120],'Common multiplier s','Force (mN)',
 'Strict cliff just above s = 0.99552; load there ≈ 1.550. Curve shows command, not position.',[(scl,'Cliff',R)])
panel('load-gauge','Budget bands: plan 80%, limit 95%, full 100%',325,
 rect(70,120,760,50,'#e6edf5',L,6)+rect(70,120,608,50,'#78b99a','#78b99a',6)+rect(678,120,114,50,'#e5b66e','#e5b66e',0)+rect(792,120,38,50,'#e69b99','#e69b99',0)+
 txt(374,151,'Plan ≤ 0.80',19,'#173b2b',700,'middle')+line(678,110,678,180,G,2)+line(792,106,792,190,O,2)+line(830,106,830,190,R,2)+
 txt(678,205,'48 mN',17,G,700,'middle')+txt(792,233,'57 mN',17,O,700,'end')+txt(830,99,'60 mN',17,R,700,'end')+
 txt(450,273,'Maximum allocated fan demand / 60 mN',20,I,700,'middle'),
 'Planning margin is not a substitute for checking the actual final runtime allocation.')
panel('cg-bias','Moving the torque reference introduces a cross-product term',325,
 circ(230,165,92,P,B)+circ(230,165,5,M,M)+circ(255,145,6,R,R)+line(230,165,255,145,O,3,True)+line(230,165,390,165,B,4,True)+
 txt(230,197,'Centre',16,M,600,'middle')+txt(270,135,'CG',18,R,700)+txt(370,151,'F',22,B,700)+
 card(470,78,404,184,'Reference change',['Tcg = Tcentre − CG × F','Torque bias for pure force','Zero for pure torque (F = 0)'],O),
 'Offset enlarged for clarity; actual CG magnitude is about 2.034 mm.')
chart('homogeneity','Load grows linearly along a fixed wrench direction',
 [('Example A',[(i/100,load(y)*i/100) for i in range(201)],G),('Veer example',[(i/100,load(v)*i/100) for i in range(201)],B)],2,3.2,[0,.5,1,1.5,2],[0,.8,1.6,2.4,3.2],'Positive multiplier','Load',
 'Sign split, minimum and peak all scale together for a positive multiplier.')
panel('force-envelope','Pure-force allocator envelope: XY slice',390,
 rect(46,70,451,267,'#fff',L,5)+line(62,205,482,205,M,2,True)+line(270,326,270,80,M,2,True)+
 polygon([(270+195,205),(270,205-107.25),(270-195,205),(270,205+107.25)],'#e5eefb',B,3)+
 txt(482,226,'Fx',16,M,700,'end')+txt(280,84,'Fy',16,M,700)+txt(465,199,'181',16,B,700,'end')+txt(255,96,'99.6',15,B,700,'end')+
 line(270,205,330,145,G,4,True)+txt(345,139,'45°',17,G,700)+
 card(533,78,342,243,'Capacity (N)',['+X: 0.181003','+Y: 0.099552','XY diagonal: 0.090831','3D weakest: 0.070992','Not the global wrench polytope'],B),
 'Axes scaled equally; numbers by polygon vertices are mN. Force only, geometric-centre torque command = 0.')
panel('planning-samples','Nine attitude samples × four sign cases = 36 evaluations',337,
 ''.join(bot(80+92*j,122,-j*10,22)+txt(80+92*j,169,str(j+1),15,M,600,'middle') for j in range(9))+
 ''.join(card(24+219*j,199,202,79,name,[],col) for j,(name,col) in enumerate([('+F, +T',B),('+F, −T',G),('−F, +T',O),('−F, −T',R)])),
 'Worst evaluated allocation is used for planning. Sampling is not a proof of all intermediate attitudes.')
pipeline('limiter','Torque-first runtime guard',
 [('Torque only',['Compute load'],B),('Cap torque',['≤0.57'],O),('Hold torque',['Bisect force scale'],G),('Check output',['≤0.95'],B)],
 'The final allocation is the condition that prevents commanded saturation.')
pipeline('code-flow','One wrench goes through the simulator',
 [('allocate',['WP / WM','Subtract min'],B),('load',['Peak / FMAX'],O),('saturate',['Protection'],R),('wrench_of',['Real fan forces','Sum F and T'],G)],
 'Force rotated to world, torque stays body; dynamics from Module 2.6.')
hbars('w6-signature','W6 source-reported push versus predicted four-fan signature',
 [('Predicted +X',181.003,'181.0 mN',B),('Inferred extra +X',174,'174 mN',O)],181.003,
 'Difference ≈ 7 mN (3.87% of predicted). A matching signature supports the handoff hypothesis.')
panel('handback','Release only after the robot has stabilised',310,
 card(24,75,414,170,'Moving handoff',['Residual linear/angular speed','Receiver may request strong brake','Protection can distort wrench'],R)+
 card(462,75,414,170,'Brake then release',['Keep guarded command authority','Verify rest and spin contract','Hand back after stabilisation'],G),
 'Conceptual control contract; actual thresholds and state machine require project verification.')
panel('case-results','Reported redesign outcomes',325,
 card(24,75,275,197,'Offline v2.0',['3/10 perfect','7 hand-backs'],R)+card(312,75,275,197,'Offline v2.1',['10/10 perfect','0 hand-backs'],G)+card(600,75,275,197,'Web W7 onward',['30/30 Lv3','0 hand-backs','W12: 0 overload rows'],B),
 'Source-reported test results. Independent package tests do not re-run flight or web logs.')
pipeline('lab-f-method','Find the first 10% distortion boundary',
 [('Normalize',['Axis capacities','Initial load = 1'],B),('Breakpoints',['Each f crosses','60 mN cap'],O),('Measure',['Weighted CG','wrench error'],G),('First crossing',['Check jumps','Bisect interval'],B)],
 'Protection-only error is zero at load ≤1; avoid assuming global monotonicity.')
panel('lab-f-results','5,000 seeded directions: first >10% distortion',
 330,card(24,75,275,136,'Minimum',['Load 1.02490','No crossing below 1'],G)+card(312,75,275,136,'Median',['Load 1.11329','Model-specific'],B)+card(600,75,275,136,'Maximum',['Load 1.15970','34 cliff intervals'],O)+
 line(80,246,820,246,M,2,True)+''.join(line(x,235,x,258,M,2)+txt(x,282,lab,15,M,600,'middle') for x,lab in [(80,'1.00'),(450,'1.10'),(820,'1.20')])+circ(80+3700*.0248985,246,6,G,G)+circ(80+3700*.1132945,246,6,B,B)+circ(80+3700*.1596986,246,6,O,O),
 'Independent simulation under normalized wrench-error metric; not a reason to exceed the 0.95 runtime cap.')
panel('formula-map','Six allocation relationships to remember',390,
 card(24,70,414,91,'Allocate',['fraw = WP y⁺ + WM y⁻'],B)+card(462,70,414,91,'Shift',['f = fraw − min(fraw)'],G)+
 card(24,174,414,91,'Duty',['d = √(f / 0.06)'],O)+card(462,174,414,91,'Load',['max(f) / 0.06'],R)+
 card(24,278,414,72,'Cap',['1 / load(unit direction)'],B)+card(462,278,414,72,'CG torque',['Tcg = Tcentre − CG × F'],G),
 'Respect units, reference axes and final command limits.')
pipeline('next-module','Next: the communication layer (ROS)',
 [('Code',['Publish wrench'],B),('ROS',['Topics / services','Actions'],O),('Subsystems',['Controller','Navigation / judge'],G),('Feedback',['State and events'],B)],
 'Module 3.1 connects the physics stack to messages and mission behavior.')
print('Generated',len(list(D.glob('*.svg'))),'SVG diagrams.')
