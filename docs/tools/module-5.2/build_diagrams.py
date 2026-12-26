"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-5.2'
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
chain('motion-to-route','First price each leg; then choose the global order',[('Motion model',['Pose i → pose j'],B),('Cost matrix',['Seconds per edge'],B),('Held–Karp',['Minimum model time'],O),('Execution',['Feedback + rules'],G)],'The model predicts; the planner chooses; the controller executes.')
panel('path-vs-cycle','Round trip versus fixed-end path',322,
 rect(22,72,415,210,'#fff',L,9)+rect(462,72,415,210,'#fff',L,9)+label(229,98,'Classic cycle',B)+label(669,98,'Fixed end path',G)+line(105,170,225,126,B,3,True)+line(235,132,350,180,B,3,True)+line(330,190,125,190,B,3,True)+circ(105,170,20,'white',B)+label(105,176,'S',B)+circ(230,126,20,'white',B)+label(230,132,'A',B)+circ(350,180,20,'white',B)+label(350,186,'B',B)+line(521,180,606,139,G,3,True)+line(628,139,707,172,G,3,True)+line(729,171,817,183,G,3,True)+circ(521,180,18,'white',B)+label(521,186,'S',B)+circ(618,134,18,'white',G)+label(618,140,'A',G)+circ(718,173,18,'white',G)+label(718,179,'B',G)+circ(826,185,18,'white',O)+label(826,191,'G',O)+label(230,255,'Return to S',B)+label(670,255,'Finish at G',G),'Start and goal are fixed and distinct in the modeled mission.')
panel('fixed-ends','Eleven ordinary stops; thirteen total nodes',301,
 circ(70,135,29,'white',B)+label(70,141,'S',B)+circ(830,135,29,'white',O)+label(830,141,'G',O)+''.join(rect(136+i*57,105,49,59,'#e3f1e8',G,5)+label(160+i*57,140,str(i+1),G) for i in range(11))+line(99,135,132,135,M,3,True)+line(756,135,797,135,M,3,True)+label(450,205,'11-bit mask: ordinary checkpoints only',G)+label(450,253,'n+1 = 12 legs for any complete order',I),'Boxes are checklist bits, not a fixed order. No stops: S → G.')
panel('zigzag','List order can cross a corridor repeatedly',356,
 rect(34,80,832,234,'#fff',L,10)+''.join(circ(x,y,18,'white',G)+label(x,y+6,k,G) for k,(x,y) in {'1':(220,123),'2':(730,270),'3':(330,236),'4':(800,123),'5':(120,270)}.items())+path('M80 125 L201 124 M238 130 L712 263 M711 267 L349 238 M348 230 L781 128 M782 128 L138 264',R,3,True,dash=True)+label(450,190,'Repeated crossings',R),'Schematic numbering example only, not recorded E1 geometry.')
panel('shopping-map','Shopping list versus walking order',330,
 rect(30,75,840,210,'white',L,8)+''.join(rect(125+i*180,95,95,150,'#e4ebf5',M,6)+label(173+i*180,170,'ABC'[i] if i<3 else 'D',B) for i in range(4))+path('M65 260 L65 90 L173 90 L173 255 L350 255 L350 90 L533 90 L533 260 L830 260',G,3,True)+label(70,282,'Entry',G)+label(829,282,'Exit',O),'Illustration of fixed endpoints and aisles, not a store map.')
tab('notebook-state','Notebook stores one minimum per state',['Visited set','Last','Minimum cost','Previous'],[['{A,B,C}','C','32 min','B'],['{A,B,C}','A','Other state','…'],['{A,B}','B','Other state','A']],[240,160,248,200],'Each row is identified by BOTH visited set and last stop.')
cmp_bars('dominance','Same state, same future: cheaper prefix wins',[('Prefix 32 + future 18',50,'50 min',G),('Prefix 37 + future 18',55,'55 min',O)],55,'If the future is identical, the 5 min advantage persists.')
pair('state-boundary','When can we discard a prefix?',('State is sufficient',['Same visited set','Same last node','Static additive costs'],G),('History matters',['Time windows / battery','Residual velocity / risk','Augment the state'],O),'A proof about the model is not proof about all real dynamics.')
chain('leg-price','From pose pair to one time cost',[('Distance',['||pⱼ − pᵢ||'],B),('Turn angle',['θ(qᵢ,qⱼ)'],O),('Profile model',['Sum or feasible max'],G),('Settle',['Add once per leg'],B)],'Fixed attitude costs may distinguish two equal-distance legs.')
matrix_view('matrix-cost','A cost matrix includes the final edge',['S','A','B','G'],['S','A','B','G'],[['—','cSA','cSB','cSG'],['cAS','—','cAB','cAG'],['cBS','cBA','—','cBG'],['cGS','cGA','cGB','—']],'Each route sums only chosen directed edges; the diagonal is unused.',100)
panel('greedy-geometry','Nearest first is not necessarily best overall',302,
 line(90,151,825,151,M,3,True)+''.join(circ(x,151,17,'white',c)+label(x,156,k,c)+label(x,194,pos,c) for x,k,pos,c in [(110,'B','−.5 m',G),(205,'S','0',B),(281,'A','+.4 m',G),(775,'G','+3 m',O)])+line(205,107,281,107,B,3,True)+label(243,92,'0.4',B)+line(205,231,110,231,O,3,True)+label(158,263,'0.5',O),'Positions to scale; identical attitudes and same travel-time profile.')
path_rows('greedy-routes','Two feasible orders; one global minimum',[(('S','A','B','G'),R,'78.039 s'),(('S','B','A','G'),G,'74.365 s')],'The nearer initial stop causes a longer final leg.')
cmp_bars('greedy-totals','Greedy loses 3.6745 seconds',[('S,A,B,G',78.039350,'78.039 s',R),('S,B,A,G',74.364833,'74.365 s',G)],80,'Both include three 3 s settles; difference is 0.8 m of travel plus profile timing.')
path_rows('four-stop-routes','Four-stop counterexample: greedy loses 11.509 s',[(('S','C','D','B','A','G'),R,'119.252 s'),(('S','C','B','A','D','G'),G,'107.743 s')],'All five-leg routes include 15 s settle. Optimum checked over all 24 orders.')
cmp_bars('stop-penalty','Extra rest-to-rest stops cost flight time',[('One 2 m leg',2*math.sqrt(2/.01),'28.284 s',G),('Two 1 m legs',40,'40.000 s',O)],40,'Flight alone at .010, .20 cap; actual checkpoint obligations still apply.')
panel('permutation-tree','Three stops: six leaves in the permutation tree',378,
 node(360,70,180,52,'Start','S',B)+''.join(line(450,122,x,157,M,2,True)+node(x-78,158,156,55,k,'First',G) for x,k in [(160,'A'),(450,'B'),(740,'C')])+''.join(line(x,213,xx,252,M,2,True)+node(xx-60,253,120,58,seq,'Order',B) for x,xx,seq in [(160,88,'ABC'),(160,232,'ACB'),(450,378,'BAC'),(450,522,'BCA'),(740,668,'CAB'),(740,812,'CBA')]),'Six complete ordinary orders × four edge lookups = 24. Goal appended to each.')
pair('state-collapse','Many histories collapse into fewer states',('Brute-force prefixes',['n=11: 108,505,111','All partial permutations'],O),('DP valid states',['11,264 states','Visited set + last'],G),'These counts measure different objects; neither alone is a runtime benchmark.')
panel('bitmask-checklist','Binary mask 101 means stops 1 and 3 visited',299,
 ''.join(rect(220+i*160,91,140,82,'#e3f1e8' if bit else '#f3f5f9',G if bit else M,8)+label(290+i*160,124,str(bit),G if bit else M)+label(290+i*160,151,f'Stop {k}',I) for i,(k,bit) in enumerate([(3,1),(2,0),(1,1)]))+label(450,212,'4 + 0 + 1 = 5',I)+label(450,250,'Bit index 0 is the rightmost position',B),'Full mask for three stops = 111₂ = 7.')
tab('bit-operations','Test, add and clear one bit',['Operation','Binary','Decimal'],[['Mask','101','5'],['Test stop 2: AND','101 & 010 = 000','0'],['Add stop 2: OR','101 | 010 = 111','7'],['Clear set bit: XOR','111 ^ 010 = 101','5']],[260,390,198],'XOR toggles; clear only if the selected bit is known to be set.')
pair('dp-cell','A valid state has its last inside the visited set',('Valid: (101,C)',['Visited A and C','Last C is present','Can relax to B'],G),('Invalid: (101,B)',['Last B is absent','Keep value infinity','Not a reachable prefix'],R),'A bitmask alone loses the current location; last alone loses the visited set.')
panel('recurrence-pull','Pull the minimum from all predecessor states',330,
 node(36,84,260,61,'D(AB,A) = 27','Prefix ends at A',B)+node(36,196,260,61,'D(AB,B) = 22','Prefix ends at B',B)+line(296,114,520,164,O,3,True)+label(410,115,'+18',O)+line(296,226,520,174,G,3,True)+label(410,221,'+11',G)+node(522,137,340,67,'D(ABC,C) = 33','min(45, 33)',G),'Only compare candidates entering the identical destination state.')
tab('goal-min','The final goal edge can change the winner',['Full state','Prefix','Goal edge','Total'],[['ABC,A','43','25','68'],['ABC,B','39','14','53'],['ABC,C','33','16','49']],[240,180,200,228],'Minimum 49, last C. Goal is appended outside the DP.')
pair('push-pull','Two implementations of the same recurrence',('Pull',['For target (M,last)','Look at all predecessors','Write their minimum'],B),('Push',['For a finite state','Try each unvisited node','Relax destination cells'],G),'Both are exact for static additive costs and correct dependency order.')
panel('mask-dag','Dependency graph: setting a bit increases the mask',356,
 ''.join(node(x-70,y-26,140,52,lab,'',B if y<230 else G) for x,y,lab in [(150,95,'001 = 1'),(450,95,'010 = 2'),(750,95,'100 = 4'),(150,205,'011 = 3'),(450,205,'101 = 5'),(750,205,'110 = 6'),(450,295,'111 = 7')])+''.join(line(x,y+26,xx,yy-26,M,2,True) for x,y,xx,yy in [(150,95,150,205),(150,95,450,205),(450,95,150,205),(450,95,750,205),(750,95,450,205),(750,95,750,205),(150,205,450,295),(450,205,450,295),(750,205,450,295)]),'Edges always add one absent bit; each subset also has its own last-node states.')
panel('numeric-order','Numeric order is topological, even without sorting by size',280,
 ''.join(rect(35+i*119,100,106,70,'#e3f1e8' if i==6 else '#dce9fb',G if i==6 else B,6)+label(88+i*119,125,str(i+1),B)+label(88+i*119,150,format(i+1,'03b'),I)+(line(142+i*119,135,151+i*119,135,M,2,True) if i<6 else '') for i in range(7))+label(450,212,'3 (011) has 2 bits; 4 (100) has 1 bit',I),'Increasing integers guarantees a smaller predecessor; decreasing scan generally fails.')
route_graph('example-network','Illustrative five-node routing graph',{'S':(90,167),'A':(300,95),'B':(300,243),'C':(580,167),'G':(800,167)},[(('S','A','B','C','G'),B,False),(('S','B','G'),M,True),(('A','C'),M,True)],'See matrix for all directed costs; selected drawing edges are illustrative.')
matrix_view('example-matrix','Five-node example costs (seconds)',['S','A','B','C','G'],['S','A','B','C','G'],[['0','10','15','20','30'],['10','0','12','18','25'],['15','12','0','11','14'],['20','18','11','0','16'],['30','25','14','16','0']],'S↔G = 30 added only as unused teaching-matrix entry.',115)
matrix_view('dp-singletons','Base case: singleton masks',['A','B','C'],['001','010','100'],[['10','∞','∞'],['∞','15','∞'],['∞','∞','20']],'Initial finite values are direct from S; invalid cells remain infinity.',150)
matrix_view('dp-pairs','Size-2 prefixes: different last nodes are different states',['A','B','C'],['011','101','110'],[['27','22','∞'],['38','∞','28'],['∞','31','26']],'For each fixed two-node set and last there is only one order.',150)
tab('dp-full','Full mask 111: compare predecessor candidates',['Last','Option 1','Option 2','Min'],[['A','31+12=43','26+18=44','43'],['B','38+12=50','28+11=39','39'],['C','27+18=45','22+11=33','33']],[140,260,260,188],'These prefixes visit all ordinary checkpoints; goal edge not yet counted.')
cmp_bars('terminal-costs','Complete route cost depends on the final edge',[('End at A',68,'68 s',O),('End at B',53,'53 s',B),('End at C',49,'49 s',G)],68,'Minimum includes the goal leg; winner C.')
path_rows('state-competition','Two histories enter exactly the same full-state cell',[(('S','B','A','C'),R,'45 s'),(('S','A','B','C'),G,'33 s')],'Both end at C after {A,B,C}; only 33 survives. Parent = B.')
chain('parent-walk','Walk backward through parent pointers',[('111, C',['Parent B'],B),('011, B',['Parent A'],B),('001, A',['Parent −1'],G),('000',['Reverse collected'],O)],'Clear the known set bit with XOR; collected C,B,A becomes A,B,C.')
path_rows('optimal-route','Reconstructed optimum: 49 seconds',[(('S','A','B','C','G'),G,'49 s')],'10 + 12 + 11 + 16 = 49 seconds.')
cmp_bars('brute-orders','Brute-force oracle: all six ordinary permutations',[(k,v,str(v)+' s',G if v==49 else B) for k,v in [('ABC',49),('ACB',53),('BAC',61),('BCA',69),('CAB',64),('CBA',68)]],70,'The independent enumeration confirms the minimum of this teaching matrix.')
chain('count-states','Count states by fixing one last node',[('Choose last',['n choices'],B),('Require last',['Bit = 1'],G),('Other bits',['2^(n−1) choices'],O),('Product',['n × 2^(n−1)'],B)],'For n=11, 11 × 1024 = 11,264 valid states.')
chain('count-transitions','Count transitions by fixing two different nodes',[('Choose last',['n choices'],B),('Choose next',['n−1 choices'],O),('Other bits',['2^(n−2)'],G),('Product',['n(n−1)2^(n−2)'],B)],'For n=11, 11×10×512=56,320 valid attempted relaxations.')
tab('count-ledger','The n=11 operation-count ledger',['Quantity','Count'],[['Orders','39,916,800'],['Brute edge lookups','479,001,600'],['Valid states','11,264'],['Attempted relaxations','56,320'],['Dense cells (one table)','22,528'],['Simplified DP proxy','78,848'],['Inner membership checks','123,904']],[465,383],'479,001,600 / 78,848 = 6,075 (proxy, not measured runtime).')
def cnt(n):
 st=n*2**(n-1);tr=st*(n-1)//2;cells=n*2**n;return st,tr,cells,factorial(n)*(n+1)
# plot log10 axes explicitly, avoiding visual compression of the factorial scale
plot('growth-log','Factorial enumeration vs exponential DP (log scale)',[('log₁₀ brute lookups',[(n,log10(cnt(n)[3])) for n in range(2,12)],O),('log₁₀ DP proxy',[(n,log10(sum(cnt(n)[1:3]))) for n in range(2,12)],B)],11,9,[2,3,4,5,6,7,8,9,10,11],[0,2,4,6,8],'Ordinary stops n','log₁₀(count)','Lines show distinct proxy units, not observed CPU time.')
plot('ratio-growth','Proxy advantage grows sharply with n',[('Ratio (log₁₀)',[(n,log10(cnt(n)[3]/sum(cnt(n)[1:3]))) for n in range(4,12)],G)],11,4,[4,5,6,7,8,9,10,11],[0,1,2,3,4],'Ordinary stops n','log₁₀(ratio)','n=7: 18×; n=9: 262.5×; n=11: 6,075× under the stated proxy.')
cmp_bars('memory-growth','Memory grows beyond the practical Python range',[(f'n={n}',cnt(n)[2]*64/1e9,f'{cnt(n)[2]*64/1e9:.3f} GB',G if n<=20 else R if n>=25 else O) for n in [11,15,18,20,24,25]],54,'Illustrative 32 bytes/cell/table × 2; 32 GB threshold exceeded at n=25.')
panel('matrix-symmetry','Mirror a matrix only after verifying symmetry',360,
 ''.join(rect(70+j*39,86+i*39,36,36,'#e3f1e8' if j>=i else '#e7ebf1',G if j>=i else L,3)+txt(88+j*39,110+i*39,'•' if j>=i else '↖',15,G if j>=i else M,600,'middle') for i in range(6) for j in range(6))+card(360,82,480,92,'Full 13 × 13',['169 entries'],B)+card(360,183,480,104,'Symmetric independent entries',['91 including diagonal; 78 off-diagonal','Do not assume symmetry for directed costs'],G),'Fixed-end paths may need fewer edges. DP works without mirroring.')
POS=[{4,5,6,7},{1,2,6,7},{2,3,4,7},{1,3,4,6},{2,3,5,6},{0,3,6,7}]
W=[.3315,.6027,.4911,19.8198,13.1935,7.3257]
b='';x0=157;w=117
for k,c in enumerate(['Fx','Fy','Fz','Tx','Ty','Tz']):
 b+=label(x0+(k+.5)*w,83,c,M)
 for i in range(8):
  plus=i in POS[k];x=x0+k*w;y=100+i*38;b+=rect(x,y,w-4,34,'#dce9fb' if plus else '#fae6ce',B if plus else O,4)+txt(x+w/2,y+22,'+' if plus else '−',19,B if plus else O,700,'middle')
 b+=txt(x0+(k+.5)*w,428,f'{W[k]:g}',14,I,600,'middle')
for i in range(8):b+=txt(x0-15,122+i*38,str(i),16,M,600,'end')
b+=txt(22,87,'Fan index',16,M,600)+txt(20,428,'wₖ',16,M,600)
panel('fan-complements','Six rounded columns: every fan has exactly one sign',475,b,'Blue = WP weight; orange = WM weight. For each cell, WP+WM=wₖ.')
chain('complement-proof','Global wrench inversion reflects all raw allocations',[('Raw aᵢ',['Positive / negative'],B),('Reverse signs',['Swap WP and WM'],O),('Column sum',['wₖ independent of i'],G),('Result',['aᵢ(−y)=C−aᵢ(y)'],B)],'C = Σ wₖ |yₖ|. Identity holds for the supplied rounded complement fixture.')
panel('range-reflection','Reflection preserves max minus min',280,
 line(85,106,820,106,M,2,True)+line(85,205,820,205,M,2,True)+rect(193,87,459,38,'#dce9fb',B,4)+rect(248,186,459,38,'#fae6ce',O,4)+label(193,78,'min a',B)+label(652,78,'max a',B)+label(248,177,'C−max a',O)+label(707,177,'C−min a',O)+label(422,112,'range',B)+label(478,211,'same range',O),'Subtract each minimum. Peak normalized load is identical under global inversion.')
# paired raw bars: exactly scaled
a=[0,.018081,.018081,0,.01326,.01326,.031341,.031341];C=.031341
b='';x0=103;y0=300;w=88;scale=200/C
for i,q in enumerate(a):
 x=x0+i*w
 b+=rect(x,y0-q*scale,30,max(1,q*scale),B,B,3)+rect(x+33,y0-(C-q)*scale,30,max(1,(C-q)*scale),O,O,3)+label(x+31,325,str(i),M)
b+=line(93,300,815,300,M,2)+line(93,100,815,100,L,1,dash=True)+txt(87,104,'.031341',14,M,600,'end')+txt(87,304,'0',14,M,600,'end')+txt(104,80,'Raw force (N)',16,M,600)+line(106,350,138,350,B,3)+txt(145,355,'a(y)',15,I,600)+line(312,350,344,350,O,3)+txt(351,355,'a(−y)',15,I,600)+txt(797,350,'Fan index',15,M,600,'end')
panel('fan-example','Mixed wrench fixture: reflected per-fan raw forces',404,b,'F=(.04,.03,0), T=0; max−min .031341 N in both directions; load .52235.')
panel('reverse-leg','Reversing a leg reverses matched directions',326,
 bot(130,141,0,35)+bot(770,141,65,35)+line(175,115,725,115,B,3,True)+line(725,167,175,167,O,3,True)+label(450,99,'i → j: direction u',B)+label(450,193,'j → i: direction −u',O)+label(130,213,'Pose i',B)+label(770,213,'Pose j',G)+label(450,265,'Same attitude sample set if interpolation reverses consistently',I),'Conditional: conventions, limits, samples and balance must actually be reversal invariant.')
tab('sign-set','Four worst-case sign combinations are invariant',['Original','Global inverse'],[['(+F,+T)','(−F,−T)'],['(+F,−T)','(−F,+T)'],['(−F,+T)','(+F,−T)'],['(−F,−T)','(+F,+T)']],[424,424],'Set equality is not proof that the real exact-sign schedule or physics reverses.')
pair('exact-sign-caveat','Exact-sign planning is not automatically asymmetric',('Global inversion',['load(y)=load(−y)','Even for a single sign pair','Complement identity'],G),('May become asymmetric',['Relative phase/sign changes','Direction-dependent limits','Time/order constraints'],O),'Test actual reversed Leg duration before exploiting matrix symmetry.')
chain('solver-pipeline','End-to-end Held–Karp implementation',[('Build matrix',['Static costs'],B),('Initialize',['Singletons'],B),('Relax',['Increasing masks'],O),('Final min',['Add goal edge'],G),('Backtrack',['Map keys'],B)],'Check n=0, infinity, missing route, ties and caller-key conversion.')
pair('oracle-tests','Two independent assertions catch different mistakes',('Re-sum returned path',['Check all ordinary stops','Start and goal fixed','Same stored total'],B),('Brute force',['Enumerate small cases','Compare global optimum','Include directed cases'],G),'Known-angle expected-value tests separately exercise model physics.')
chain('matrix-work','Separate matrix construction from subset search',[('Attitudes',['9 samples'],B),('Signs',['4 per sweep'],O),('Toy sweeps',['41 assumed'],G),('169 edges',['249,444 calls'],B)],'36×41×169 under assumed loop count; benchmark real FanModel separately.')
tab('case-compare','Source-reported early mission results',['Run','Checkpoint report','Time / goal'],[['E1','2/8','216.5 s; no goal'],['E2','8/8 Lv3','262.9 s; goal'],['E3','8/10','Different Hard course']],[180,270,398],'Observations are not an isolated routing experiment.')
chain('validation-layers','Separate four kinds of validation evidence',[('Proof',['Static matrix'],G),('Oracle tests',['Small input cases'],B),('Model calibration',['Compare measured time'],O),('Live validation',['Rules + actual state'],G)],'One reported route agreement is useful but does not prove global physical optimality.')
panel('next-subset','Next lesson: choose a feasible subset',318,
 ''.join(rect(45+i*72,95,62,60,'#e3f1e8' if i in [0,2,3,6,9] else '#e5e9ef',G if i in [0,2,3,6,9] else M,5)+label(76+i*72,130,str(i+1),G if i in [0,2,3,6,9] else M) for i in range(11))+label(450,191,'2¹¹ = 2,048 subsets including empty',I)+label(450,235,'Reuse existing prefix states for each subset',B),'Budgeted routing still needs a final goal edge, reserve, authorized timing and feasibility.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs')
