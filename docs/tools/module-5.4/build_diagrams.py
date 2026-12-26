"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-5.4'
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
from itertools import permutations
from math import factorial,log10
def route_graph(name,title,points,routes,caption='',h=330):
 # positions given in panel coordinates, route edges drawn before nodes
 b=''
 for seq,c,dash in routes:
  for a,z in zip(seq,seq[1:]):
   x,y=points[a];xx,yy=points[z];dd=math.hypot(xx-x,yy-y)
   if dd:b+=line(x+20*(xx-x)/dd,y+20*(yy-y)/dd,xx-23*(xx-x)/dd,yy-23*(yy-y)/dd,c,3,True,dash)
 for k,(x,y) in points.items():
  col=B if k=='S' else O if k=='G' else G
  b+=circ(x,y,20,'white',col)+label(x,y+6,k,col)
 panel(name,title,h,b,caption)
def matrix_view(name,title,cols,rows,values,caption='',width=75):
 x0=(900-len(cols)*width)/2;y0=100
 b=''
 for j,c in enumerate(cols):b+=label(x0+(j+.5)*width,84,c,M)
 for i,row in enumerate(rows):
  b+=txt(x0-15,y0+i*42+26,row,16,M,600,'end')
  for j,val in enumerate(values[i]):
   x=x0+j*width;y=y0+i*42;special=val not in ('∞','—','')
   b+=rect(x,y,width-3,39,'#deebfa' if special else '#eef1f5',B if special else L,4)+txt(x+width/2,y+25,val,17,I if special else M,600,'middle')
 panel(name,title,140+len(rows)*42,b,caption)
def path_rows(name,title,rows,caption):
 b=''
 for i,(names,c,desc) in enumerate(rows):
  y=90+i*106;x0=65;dx=610/(len(names)-1)
  for k,label0 in enumerate(names):
   x=x0+k*dx
   if k<len(names)-1:b+=line(x+20,y,x+dx-22,y,c,3,True)
   b+=circ(x,y,19,'white',c)+label(x,y+5,label0,c)
  b+=txt(700,y+5,desc,17,c,700)
 panel(name,title,106+len(rows)*106,b,caption)
def cmp_bars(name,title,values,maxv,caption):
 b=''
 for i,(lab,val,show,col) in enumerate(values):
  y=78+56*i
  b+=txt(24,y+22,lab,17,I,600)+rect(320,y,425,28,'#e6edf5',L,4)+rect(320,y,max(1,425*val/maxv),28,col,col,4)+txt(765,y+22,show,17,I,700)
 panel(name,title,110+56*len(values),b,caption)
def verdict(name,title,rows,caption):
    b='';mx=max(300,max(x[1] for x in rows))
    x0=310;w=420
    for k,(lab,v,c) in enumerate(rows):
        y=82+k*57;b+=txt(24,y+21,lab,17,I,600)+rect(x0,y,w,28,'#e6edf5',L,4)+rect(x0,y,w*v/mx,28,c,c,4)+txt(750,y+21,f'{v:g} s',17,c,700)
    xx=x0+w*300/mx;b+=line(xx,72,xx,82+len(rows)*57-24,R,2,dash=True)+txt(xx,67,'300 s',14,R,700,'middle')
    panel(name,title,110+len(rows)*57,b,caption)
def ledger(name,title,items,limit,caption):
    total=sum(v for _,v,_ in items);scale=778/max(total,limit);x=60;y=105;b=''
    for i,(lab,v,c) in enumerate(items):
        w=v*scale;b+=rect(x,y,max(w,1),42,c,c,0)
        if w>=55:b+=txt(x+w/2,y+27,f'{v:g}',15,'white',700,'middle')
        x+=w
    xlim=60+limit*scale;b+=line(xlim,88,xlim,160,R,3,dash=True)+txt(xlim,76,f'Limit {limit:g}',16,R,700,'middle')
    for i,(lab,v,c) in enumerate(items):
        xx=60+(i%2)*405;yy=192+(i//2)*37;b+=rect(xx,yy-15,17,17,c,c,3)+txt(xx+25,yy,lab+' = '+f'{v:g} s',17,I,600)
    panel(name,title,283,b,caption)
chain('module-pipeline','From leg cost to expected score',[('5.1 motion',['Estimate each leg'],B),('5.2 routing',['Held–Karp states'],B),('5.3 budget',['Prune infeasible'],O),('5.4 objective',['Max score'],G)],'Feasibility and objective are distinct.')
pair('proxy-vs-objective','Count is a proxy; score is the objective',('Count first',['Most ordinary stops','Earliest finish only on tie','Higher count always wins'],B),('Score first',['Checkpoint base and bonus','Multiply by time factor','Earlier finish on score tie'],G),'Both compare eligible candidates; policies may produce different routes.')
tab('lex-order','Lexicographic comparison: count then finish',['Route','Ordinary count','Finish','Rank'],[['A','5','100 s','3'],['B','6','260 s','2'],['C','6','240 s','1']],[180,240,220,200],'C beats B on finish and A on count. All assumed eligible.')
cmp_bars('photo-money','The complete portfolio pays more',[('7 photos × multiplier 1.20',84,'$84',O),('8 photos + bonus × 1.10',121,'$121',G)],121,'Despite finishing later, full portfolio pays $37 more.')
panel('bonus-unlock','Final required photo unlocks the bonus',252,
 rect(40,100,460,59,B,B,5)+label(270,135,'7 photos = $70','white')+rect(500,100,66,59,G,G,1)+txt(533,135,'+$10',16,'white',700,'middle')+rect(566,100,198,59,O,O,5)+label(665,135,'+$30 bonus','white')+label(403,201,'Complete portfolio: $110 base',G),'The marginal +$40 occurs only when completion qualifies.')
cmp_bars('reverse-money','Sometimes the smaller portfolio wins',[('7 photos at 1.80',126,'$126',G),('8 photos + bonus at 1.0667',117.3333,'$117.33',O)],126,'Count-first chooses eight if feasible; score/payment-first chooses seven.')
panel('count-layout','The fixed goal counts only if it qualifies',254,
 circ(48,136,22,'white',B)+label(48,142,'S',B)+line(70,136,95,136,B,2,True)+''.join(rect(100+i*92,109,76,54,'#e5f2e8',G,5)+label(138+i*92,141,str(i+1),G) for i in range(7))+line(732,136,783,136,G,3,True)+circ(816,136,28,'white',O)+label(816,142,'G',O)+label(411,205,'n = 7 ordinary   |   N = 8 total including G',I),'Start S is not scored. G is always last in this model.')
tab('count-conventions','Do not mix the two counting conventions',['Interpretation','Ordinary n','Total N','Complete base'],[['W4 arithmetic','7','8','110 pt'],['Literal source Lab A','8','9','120 pt']],[268,190,190,192],'Both use 10 points per qualified checkpoint plus 30 for completion.')
chain('score-anatomy','Score = base points × time multiplier',[('Count',['10 × (k+1)'],B),('Completion',['+30 if k=n'],O),('Time factor',['2 − T/300'],G),('Score',['Base × factor'],G)],'Goal must qualify; formula used only for modeled valid finish.')
plot('multiplier-line','Valid multiplier decreases from 2 to 1',[('M(T)',[(0,2),(150,1.5),(300,1)],B)],300,2,[0,75,150,225,300],[0,.5,1,1.5,2],'Finish (s)','Multiplier','At the deadline multiplier is 1, not zero.',[(150,1.5,O),(300,1,G)])
cmp_bars('base-cliff','Base points jump at completion, N = 8',[('5 total',50,'50',B),('6 total',60,'60',B),('7 total',70,'70',B),('8 total',110,'110',G)],110,'Last qualifying checkpoint adds 40 base; other adds 10.')
cmp_bars('fixed-time-cliff','Same 240 s finish, different qualified count',[('6 total',72,'72 pt',B),('7 total',84,'84 pt',B),('8 total',132,'132 pt',G)],132,'Last required checkpoint adds 48 modeled points at M=1.2.')
plot('score-lines','Score decreases linearly at fixed base',[('Base 70',[(0,140),(300,70)],B),('Base 110',[(0,220),(300,110)],G)],300,240,[0,60,120,180,240,300],[0,60,120,180,240],'Finish (s)','Modeled score','Slope equals −base/300; bonus changes base, not time slope.')
cmp_bars('seconds-worth','Saving ten seconds on the same route',[('Base 70',2.33333,'+2.333 pt',B),('Base 110',3.66667,'+3.667 pt',G)],3.66667,'Assumes same checkpoints and both times valid.')
pair('lab-a-routes','Main example: eight total required',('A: partial',['7 total passed','Finish 200 s','Base 70'],B),('B: full',['8 total passed','Finish 240 s','Base 110'],G),'Both include a qualifying goal.')
cmp_bars('lab-a-score','Main example: B wins by 38.6667 points',[('A: 70 × 1.3333',93.33333,'93.33',B),('B: 110 × 1.2',132,'132.00',G)],132,'Eight total including goal; same simplified reward rules.')
cmp_bars('literal-lab-a','Literal nine-total interpretation',[('A: 8 passed, 200 s',106.6667,'106.67',B),('B: 9 passed, 240 s',144,'144.00',G)],144,'If 8 ordinary + goal: B wins by 37.3333; tie at 333.333 s (invalid).')
# specialized crossing chart marks valid interval; no invalid points presented as legitimate scores.
def crossing(name,title,A,base,tie,caption):
 X=lambda t:80+2.01*t;Y=lambda s:315-230*s/230
 b=rect(80,85,X(300)-80,230,'#e8f3e9',L,2)+rect(X(300),85,X(380)-X(300),230,'#f6e6e6',L,2)
 for t in [0,60,120,180,240,300,380]:
  b+=line(X(t),85,X(t),315,L,1)+txt(X(t),337,t,15,M,400,'middle')
 for v in [0,50,100,150,200]:
  b+=line(80,Y(v),X(380),Y(v),L,1)+txt(69,Y(v)+5,v,14,M,400,'end')
 b+=line(X(0),Y(A),X(380),Y(A),B,3)+line(X(0),Y(2*base),X(300),Y(base),G,3)+line(X(300),Y(base),X(380),Y(base*(2-380/300)),R,3,dash=True)+line(X(300),85,X(300),315,R,2,dash=True)+txt(X(150),76,'Valid finish',15,G,700,'middle')+txt(X(340),76,'Outside limit',15,R,700,'middle')+circ(X(tie),Y(A),6,O,O)+txt(X(tie)-6,Y(A)-13,f'{tie:.2f} s',15,O,700,'end')+line(80,371,109,371,B,3)+txt(118,376,'Reference A',15,I,600)+line(290,371,319,371,G,3)+txt(328,376,'B by finish',15,I,600)+txt(844,357,'Finish (seconds)',15,M,400,'end')
 panel(name,title,425,b,caption)
crossing('tie-outside','Tie is outside the allowed finish domain',93.333333,110,345.454545,'B wins at any valid finish ≤300; dashed red is mathematical extrapolation.')
trio('tie-domains','Interpret a computed crossing time',[('Below zero',['B never beats A','on valid domain'],R),('Within 0–300',['B wins earlier','A wins later'],B),('Above 300',['B wins throughout','valid domain'],G)],'Equality exactly at threshold; feasibility may narrow the interval.')
cmp_bars('count-counterexample','Counterexample: fewer passed, higher score',[('A: 7 total, 60 s',126,'126.00',G),('B: 8 total, 280 s',117.33333,'117.33',O)],126,'Both pass modeled Stage 2 with p=1.03 and reserve 6; A wins by 8.6667.')
crossing('tie-inside','A real score crossing within the time limit',126,110,256.363636,'A=126; complete route wins before 256.36 s, loses after (valid domain).')
panel('chain-course','Directed teaching course: two eligible choices',348,
 ''.join(circ(46+i*100,135,20,'white',B if i==0 else G)+label(46+i*100,141,'S' if i==0 else str(i),B if i==0 else G) for i in range(8))+''.join(line(66+i*100,135,126+i*100,135,B if i<6 else O,3,True)+txt(96+i*100,114,'5' if i<6 else '210',16,B if i<6 else O,700,'middle') for i in range(7))+circ(805,258,24,'white',O)+label(805,264,'G',O)+path('M646 157 Q690 248 780 258',G,3,True)+label(678,233,'30 s',G)+line(748,153,792,234,O,3,True)+label(798,192,'40 s',O)+label(393,206,'Other direct goal edges: S,1..5 → G = 30 s',I)+label(415,301,'Partial 60 s; full 280 s',I),'All other distinct-node edges unavailable; diagonal zero.')
plot('full-at-deadline','One-missing threshold vs total required count',[('Threshold',[(n,300*(2-(n+3)/(n-1))) for n in range(5,13)],B)],12,200,[5,6,7,8,9,10,11,12],[0,50,100,150,200],'Total N','Threshold (s)','N≤5: threshold ≤0; N=8: 128.571 s; partial must finish earlier.',[(8,128.5714286,O)])
pair('detour-ledger','Extra reward versus extra time penalty',('Gain',['ΔB × old multiplier','Completion may add 40','Evaluate at old finish'],G),('Cost',['New base × ΔT/limit','Paid on new base','Larger base: steeper slope'],O),'Net score change = reward − extra time cost.')
cmp_bars('detour-budget','Maximum additional time for fixed reward gain',[('Old 200 s, tie allowance',145.4545,'145.45 s',G),('Old 200 s, raw time left',100,'100 s',B),('Old 60 s, tie allowance',196.3636,'196.36 s',O)],196.3636,'Base70→110. Actual margin gates may reduce available time further.')
pair('two-lenses','First admit, then rank',('Feasibility',['Padded remaining plan','Reserve and goal factor','Reject over limit'],O),('Expected value',['Unpadded expected finish','Base × time factor','Choose highest score'],G),'Stage 1 and Stage 2 must both pass for score candidates.')
chain('gate-vs-score','One expected finish, two downstream uses',[('Raw prefix',['Elapsed t'],M),('Add goal',['gf × raw leg'],B),('Expected F',['Score uses F'],G),('Gate',['Pad future + r'],O)],'Stage 2 pads F−t₀, not already elapsed t₀.')
cmp_bars('goal-factor','Goal-specific inflation belongs in F',[('Raw goal leg',40,'40 s',B),('Adjusted goal 1.15 × 40',46,'46 s',O)],46,'Goal factor adds 6 s to expected finish; pad/reserve separately filter.')
ledger('dual-ledger','Stage 2 gate for expected finish 268 s',[('Already elapsed',12,M),('Padded ordinary',216.3,B),('Padded adjusted goal',47.38,O),('Reserve',6,G)],300,'Expected score uses 268 s, not gate 281.68 s. Slack 18.32 s.')
tab('padding-flip','Wrongly scoring gate time can reverse rank',['Route','F','Gate','Expected score','Gate-as-time'],[['A partial','110','119.30','114.333','112.163'],['B complete','285','299.55','115.500','110.165']],[170,130,154,194,192],'Both pass Stage 2. Correct expected objective selects B; wrong padded score selects A.')
pair('notebook-selection','Same subset notebook, new final decision',('DP population',['Stage 1 checks each leg','Keep minimum raw prefix','Store parent pointer'],B),('Terminal choice',['Add adjusted home','Stage 2 checks complete plan','Compare expected score'],G),'No repeated searches required; source cost-state assumptions still matter.')
cmp_bars('dominance-score','Earlier time dominates within the same state',[('Same base 70, F=160',102.6667,'102.67',G),('Same base 70, F=195',94.5,'94.50',O)],102.6667,'Same mask and last, identical future costs; earlier raw prefix no worse.')
chain('code-flow','Selection over every reachable terminal state',[('Read state',['Mask, last, t'],B),('Add home',['Expected F'],B),('Check Stage 2',['Reject if over'],O),('Compare score',['Update best'],G)],'Parent reconstruction follows the winning state.')
panel('choice-tuple','Store four values in the winning tuple',235,
 ''.join(rect(32+i*213,85,197,72,'#e7f0fb' if i<2 else '#fff',B if i<2 else L,8)+label(130+i*213,114,a,B if i<2 else M)+label(130+i*213,139,b,I) for i,(a,b) in enumerate([('score','Primary'),('finish','Tie-break'),('mask','Visited set'),('last','Backtrack key')])),
 'Mask and last reconstruct the route; they do not define the score comparison.')
tab('candidate-table','Boundary fixture: selection across masks',['Ordinary set','F (s)','Stage 2','Score'],[['Empty','100','111','16.667'],['1','160','174','29.333'],['2','200','216','26.667'],['3','210','226.5','26.000'],['1,2','240','258','36.000'],['1,3','260','279','34.000'],['3,2','250','268.5','35.000']],[245,180,205,210],'Goal factor 1, p=1.05, reserve 6, t₀=0.')
cmp_bars('selection-best','Highest eligible score wins',[('Empty goal only',16.6667,'16.67',M),('1 + G',29.3333,'29.33',B),('2 + G',26.6667,'26.67',B),('3 + G',26,'26.00',B),('1,2 + G',36,'36.00',G),('1,3 + G',34,'34.00',O),('3,2 + G',35,'35.00',O)],36,'Select 1,2 at 240 s. No full state survived.')
pair('float-zoom','Two near-equal times yield distinct floats',('Route A',['150.0000000000 s','165.0 points','Earlier finish'],G),('Route B',['150.0000000001 s','164.99999999996334','Later finish'],B),'Analytic score gap ≈3.667×10⁻¹¹, not zero.')
# Log magnitude for numerical scales; all values positive and plotted on logarithmic axis.
b='';X=lambda x:180+630*(math.log10(x)+15)/7
for k in range(-15,-7):
 x=X(10**k);b+=line(x,76,x,244,L,1)+txt(x,269,f'10^{k}',14,M,400,'middle')
for y,lab,v,col in [(111,'ULP at 165',math.ulp(165),B),(169,'Computed gap',165-164.99999999996334,O),(227,'Epsilon',1e-9,G)]:
 b+=txt(24,y+5,lab,16,I,600)+line(180,y,X(v),y,col,4)+circ(X(v),y,6,col,col)+txt(X(v)+10,y+5,f'{v:.3g}',15,col,700)
panel('ulp-scale','Tolerance is much larger than float spacing',309,b,'Logarithmic horizontal axis (points); gap is about 1,290 ULPs.')
panel('epsilon-band','Absolute epsilon band around incumbent',283,
 rect(55,104,245,72,'#f4dddd',R,5)+rect(300,104,300,72,'#e0ebfa',B,0)+rect(600,104,245,72,'#dcefe2',G,5)+label(177,136,'Reject',R)+label(450,136,'Tie: earlier finish',B)+label(723,136,'Higher score wins',G)+label(300,205,'−ε',B)+label(450,205,'0',I)+label(600,205,'+ε',B)+label(450,244,'Candidate score − incumbent score',I),'ε = 10⁻⁹ points; boundaries inclusive for tie.')
chain('tie-decision','Pairwise comparison as written in the source',[('Δscore > ε?',['Yes → update'],G),('|Δscore| ≤ ε?',['No → retain'],O),('Earlier finish?',['Yes → update'],B),('Otherwise',['Retain'],M)],'Do not treat epsilon as exact floating-point equality.')
panel('epsilon-chain','Pairwise epsilon chaining can drift',288,
 node(40,92,235,85,'A','score 100.0',G)+node(331,92,235,85,'B','−0.7e−9 vs A',B)+node(622,92,235,85,'C','−1.4e−9 vs A',O)+line(275,133,331,133,B,3,True)+line(566,133,622,133,O,3,True)+label(158,210,'100 s',G)+label(449,210,'90 s',B)+label(740,210,'80 s',O)+label(450,249,'A → B → C: each replacement within ε of previous',I),'C is > ε below the global maximum A. Order can matter.')
panel('global-band','Global tolerance band avoids sequential drift',284,
 rect(70,100,390,62,'#e3f1e8',G,5)+rect(460,100,370,62,'#f4dddd',R,5)+label(265,93,'Eligible band from max score',G)+label(645,93,'Outside max band',R)+circ(116,131,17,G,G)+label(116,137,'A','white')+circ(385,131,17,B,B)+label(385,137,'B','white')+circ(635,131,17,R,R)+label(635,137,'C','white')+label(115,194,'max score',G)+label(386,194,'earlier finish',B)+label(635,194,'reject',R)+label(450,244,'Choose B inside the global max − ε band',I),'Alternative for consideration; not a production change.')
pair('empty-subset','Zero ordinary stops: two different bases',('n > 0',['One assumed goal pass','No completion bonus','Base10, F100 → 16.67'],B),('n = 0',['All required qualified','Completion bonus applies','Base40, F100 → 66.67'],G),'Goal must actually qualify; empty ordinary subset is separate.')
verdict('home-risk','Direct home can still exceed the model deadline',[('Expected finish with gf',313,R),('Whole gate with pad/reserve',319.69,R)],'Elapsed290, raw goal20, gf1.15, pad1.03, reserve6. No guarantee.')
ledger('w4-old','W4 old whole-plan arithmetic',[('Old offset',12,M),('Padded raw future',287.7,B),('Reserve',15,O)],300,'314.7 > 300; eligibility rejects the modeled full plan.')
verdict('w4-clock-only','Changing only clock origin buys 12 s',[('Old offset 12',314.7,R),('Offset 0',302.7,R)],'Corrected arithmetic: 302.7 > 300. Clock-only still fails.')
cmp_bars('w4-spare','Spare time depends on clock origin',[('300 − 225.8',74.2,'74.2 s',B),('Subtract separate startup 12',62.2,'62.2 s',O),('Source reported',62,'≈62 s',M)],74.2,'Plausible reconciliation only; verify actual event timestamps.')
ledger('w4-new','Revised modeled full route fits Stage 2',[('Padded raw future',282.22,B),('Padded +6s goal adjustment',6.18,O),('Reserve',6,G)],300,'Expected F≈280, gate294.4, slack5.6 s. Prefix gates must also pass.')
verdict('w4-steps','Separate clock and margin changes',[('Old offset and margins',314.7,R),('Clock-only',302.7,R),('New pad/reserve raw goal',288.22,G),('New + adjusted goal',294.4,G)],'Source rounded inputs; individual arithmetic scenarios, not measured reruns.')
cmp_bars('w4-score','Reported actual versus modeled replay',[('Reported 7 total',87.3,'87.30',O),('Modeled all 8 at 280 s',117.333333,'117.33',G)],117.333333,'Difference ≈30.03 pt; expected recovery, not verified measured gain.')
chain('macro-micro','Planning and control form different layers',[('Objective',['Choose valuable subset'],G),('Route order',['Cost matrix'],B),('Controller',['Execute motion'],O),('Judge',['Actual reports'],G)],'Controller change can invalidate assumed static costs and timing margins.')
chain('next-module','Next: target the checkpoint safely',[('Score plan',['Which checkpoints'],B),('Motion target',['Where to aim'],B),('Tolerance',['Uncertainty margin'],O),('Qualified pass',['Position + attitude'],G)],'Module 5.5 addresses target geometry and tolerance evidence.')
panel('edge-teaser','Target offset and outward position error',305,
 rect(84,89,610,69,'#dcefe2',G,8)+rect(694,89,122,69,'#f4dddd',R,3)+line(84,123,816,123,M,2)+''.join(line(84+610*x/.10,105,84+610*x/.10,145,I,2)+txt(84+610*x/.10,179,f'{x:.2f}',15,I,600,'middle') for x in [0,.02,.04,.06,.08,.10])+line(694,77,694,207,R,3,dash=True)+circ(450,123,10,B,B)+circ(572,123,9,G,G)+circ(755,123,9,R,R)+label(450,77,'Target',B)+label(572,216,'+0.02 → 0.08',G)+label(755,216,'+0.05 → 0.11',R)+label(410,255,'Distance limit 0.10 m; target 0.06 m',I),'Outward error shown; attitude, holding and actual judge checks remain separate.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs')
