"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-5.3'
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
pair('boundary-overview','All checkpoints versus a feasible subset',('Full route',['Optimise order of all stops','300 s may not be enough','Goal stays last'],O),('Budgeted route',['Choose a subset and order','Check remaining budget','Goal stays last'],G),'Orienteering chooses the subset and sequence.')
verdict('reported-full','Reported median fastest full-route time',[('Hard',317,O),('Very hard',368,R)],'Source-reported feasibility study; not independently reproduced.')
panel('fixed-goal','The goal is fixed; ordinary stops are optional',259,
    circ(70,140,27,'white',B)+label(70,146,'S',B)+line(100,140,160,140,B,3,True)+''.join(rect(174+i*145,109,115,63,'#e5f2e8' if i!=1 else '#eef1f5',G if i!=1 else M,7)+label(231+i*145,147,str(i+1),G if i!=1 else M) for i in range(3))+line(590,140,782,140,G,3,True)+circ(818,140,28,'white',O)+label(818,146,'G',O)+label(450,207,'Example subset: 1 and 3; goal remains last',I),'S is start; G is the goal; gray means omitted ordinary stop.')
panel('hiking-branch','At a junction, check the proposed detour',337,
    circ(113,147,25,'white',G)+label(113,153,'Car',G)+circ(393,147,25,'white',B)+label(393,153,'You',B)+circ(729,108,28,'white',O)+label(729,113,'View',O)+line(421,143,698,111,O,4,True)+txt(560,104,'12 min',17,O,700,'middle')+path('M713 130 Q420 280 135 171',R,4,True,True)+label(440,239,'15 min to return',R)+label(390,76,'32 min already used',B)+label(451,278,'32 + 12 + 15 + 4 = 63 > 60 min',R),'Skip this branch; verify the direct return from the current junction.')
chain('fuel-budget','Fuel reserve analogy',[('Already used',['Measured past'],M),('Passenger trip',['Estimate'],B),('Depot return',['Estimate'],O),('Reserve',['Safety buffer'],G)],'Same budget structure, with fuel instead of seconds.')
pair('promise-enforcement','The promise must match enforcement',('Planner too optimistic',['Books impossible branch','Live gate rejects later','Wasted detour possible'],R),('Planner too pessimistic',['Rejects a feasible branch','Leaves opportunity unused','Potential lost score'],O),'Shared gate shape; measured live inputs and documented policy may differ.')
cmp_bars('score-cliff','Completion cliff at identical 240 s finish',[('One ordinary + G',24,'24 pt',B),('Two ordinary + G',36,'36 pt',B),('All 3 ordinary + G',84,'84 pt',G)],84,'30-point bonus only at completion; fixed-time final-stop difference 48 pt.')
# Boolean lattice nonempty subsets
nodes={0:(450,86),1:(155,165),2:(450,165),4:(745,165),3:(155,244),5:(450,244),6:(745,244),7:(450,323)}
b=''
for m,(x,y) in nodes.items():
 for k in range(3):
  if not m&(1<<k):
   a,z=nodes[m|1<<k];b+=line(x,y+17,a,z-17,M,2,True)
for m,(x,y) in nodes.items():b+=rect(x-50,y-16,100,34,'#e5f2e8' if m==7 else '#fff',G if m==7 else B,6)+label(x,y+6,f'{m:03b}',G if m==7 else B)
panel('subset-lattice','One notebook spans every subset',375,b,'8 subsets including empty; each nonempty mask has one cell per possible last node.')
pair('selection-change','Same DP states, different terminal selection',('Full-set TSP',['Inspect mask 111 only','Add last → G cost','Choose min finish'],B),('Orienteering',['Inspect every reachable mask','Apply relevant feasibility','Choose count or score'],G),'No repeat Held–Karp per subset.')
tab('subset-counts','Counting the full eleven-stop table',['Quantity','Formula','n = 11'],[['Subsets incl. empty','2ⁿ','2,048'],['Valid states','n × 2ⁿ⁻¹','11,264'],['Valid transitions','n(n−1) × 2ⁿ⁻²','56,320'],['Dense cells / table','n × 2ⁿ','22,528']],[290,300,250],'Before feasibility pruning; full finite matrix.')
cmp_bars('count-comparison','Consistent proxy: reused versus repeated',[('One pass',78848,'78,848',B),('Per subset',3464208,'3,464,208',O)],3464208,'Ratio = 43.94; proxy counts dense cells + valid transitions, not CPU time.')
# n=11 decomposition
from math import comb
vals=[comb(11,k)*(k*2**k+(k*(k-1)*2**(k-2) if k>=2 else 0)) for k in range(1,12)]
plot('middle-lattice','Repeated solves peak near the middle',[('Repeated proxy by size',list(zip(range(1,12),vals)),B)],11,1000000,range(1,12),[0,250000,500000,750000,1000000],'Subset size k','Proxy count','Size 8 contributes 929,280 of the 3,464,208 repeated proxy.',[(8,929280,O)])
panel('go-home-geometry','Before leaving i, budget both future legs',278,
    bot(117,132,0,29)+circ(448,132,25,'white',B)+label(448,138,'j',B)+circ(783,132,28,'#e5f2e8',G)+label(783,138,'G',G)+line(158,132,419,132,B,4,True)+line(477,132,751,132,O,4,True)+label(290,104,'c(i,j)',B)+label(615,104,'gf × c(j,G)',O)+label(112,201,'Current i',I)+label(448,201,'Candidate',I)+label(782,201,'Goal',G)+label(450,242,'t + pad × (next + adjusted home) + reserve ≤ L',I),'This is an estimated escape budget, not a proof of safe flight.')
chain('gate-terms','Read the inequality from left to right',[('t',['Past/prefix'],M),('pad × next',['Next leg'],B),('pad × home',['Adjusted goal'],O),('reserve',['Fixed slack'],G)],'Compare sum against deadline L.')
ledger('gate-waterfall','Worked gate: 280.5025 s fits',[('Elapsed',180,M),('Padded next',41.2,B),('Padded adjusted goal',53.3025,O),('Reserve',6,G)],300,'19.4975 s model slack; p=1.03, gf=1.15.')
panel('past-future','Do not inflate time already spent',278,
    rect(52,98,260,78,'#d8e1eb',M,5)+rect(312,98,534,78,'#dce9fb',B,5)+label(182,130,'Measured elapsed',I)+label(182,154,'or modeled prefix',I)+label(579,130,'Predicted future + home',B)+label(579,154,'Apply padding here',B)+line(312,81,312,194,M,3,dash=True)+label(312,216,'Decision time',M),'Stage 2 separately pads the remaining plan from its own start time.')
verdict('w4-padding','W4 arithmetic: past must remain unpadded',[('Past + padded future',314.7,R),('Pad everything',315.3,O)],'Difference 0.6 s = 5% × 12 s; reported number is 314.7.')
pair('prefix-vs-total','Raw finish is not the departure gate',('Raw estimate',['100 + 40 + 150','290 seconds','Inside raw 300 s limit'],G),('With margin',['100 + 1.05 × 190 + 6','305.5 seconds','Reject this departure'],R),'Every ordinary departure needs the model escape check.')
panel('dominance-state','Two histories, same visited set and last',270,
    node(27,75,237,65,'History A','120 s raw prefix',G)+node(27,166,237,65,'History B','155 s raw prefix',O)+node(350,115,239,90,'Same DP state','Mask M, last ℓ',B)+node(670,115,200,90,'Same future','Static costs',B)+line(264,108,350,141,G,3,True)+line(264,198,350,180,O,3,True)+line(589,160,670,160,B,3,True),'Keep the earlier feasible prefix: it admits every continuation of the later one.')
verdict('dominance-slack','Earlier prefix keeps its 35-second advantage',[('A: raw prefix 120',220.5,G),('B: raw prefix 155',255.5,O)],'Identical 90 s predicted future, pad 1.05 and reserve 6.')
pair('state-boundary','Dominance needs a sufficient state',('Works here',['Fixed costs and margins','Same mask and last','Earlier finish no worse'],G),('May fail',['Battery or time windows','Residual motion or report level','History-dependent rewards'],O),'Add missing state rather than assume physical optimality.')
chain('dp-insertion','Insert only feasible transitions',[('Known entry',['Mask + last'],B),('Unvisited j',['Try next'],B),('Gate passes?',['Both future legs'],O),('Relax cell',['Keep earlier t'],G)],'Stored elapsed is raw: val = t + c(i,j), not padded total.')
panel('prune-flow','Rejected transition is not inserted',300,
    node(43,95,220,83,'Reachable state','t at i',B)+node(341,95,220,83,'Test candidate','Gate ≤ L?',O)+node(650,65,218,83,'Yes: relax','Store raw time',G)+node(650,185,218,83,'No: reject','No new entry',R)+line(263,137,341,137,B,3,True)+line(561,133,650,105,G,3,True)+line(561,152,650,225,R,3,True),'Another earlier predecessor might still reach the same subset and last.')
pair('stage-two','Two distinct feasibility horizons',('Stage 1 (per departure)',['Past/prefix t unpadded','Pad next and direct goal','Must pass each insertion'],B),('Stage 2 (selection)',['Keep pre-plan t₀ raw','Pad all predicted remaining','Apply to final score candidate'],O),'Stage 2 uses planned finish including the goal factor.')
verdict('stage-gap','A raw 285-second finish passes only Stage 1',[('Stage 1',295.25,G),('Stage 2',305.25,R)],'For t₀=0, tprev=200, S=85, p=1.05, reserve 6: difference = 10 s.')
pair('objectives','Decide what the planner maximizes',('Count planner',['First: more ordinary stops','Then: earlier raw finish','Stage 1, gf=1'],B),('Score planner',['First: larger modeled score','Then: earlier adjusted finish','Stage 1 + Stage 2'],G),'Source-described versions; clarify tie-breaking and empty fallback.')
cmp_bars('count-vs-score','Fewer stops can earn a higher score',[('A: 1 stop + G, 30 s',38,'38 pt',G),('B: 2 stops + G, 260 s',34,'34 pt',O)],38,'n=3; no completion bonus for either. Count selects B; score selects A.')
matrix_view('sparse-table','Only reachable DP keys need storage',['1','2','3'],['001','010','011','100','101','110','111'],[['80','—','—'],['—','140','—'],['—','180','—'],['—','—','120'],['—','—','170'],['—','190','—'],['—','—','—']],'Boundary example: six feasible entries; dash means absent.',125)
chain('solver-pipeline','All subsets, one search',[('Build matrix',['Seconds'],B),('Gate + relax',['All masks'],B),('Select',['Score / count'],O),('Backtrack',['Append goal'],G)],'Include the separate empty ordinary subset and flag infeasible fallback.')
c=[[0,80,140,120,100],[80,0,100,90,80],[140,100,0,70,60],[120,90,70,0,90],[100,80,60,90,0]]
matrix_view('course-matrix','The five-node boundary course (seconds)',['S','1','2','3','G'],['S','1','2','3','G'],[[str(x) for x in row] for row in c],'Static symmetric teaching matrix; settle included, not actual flight data.',99)
cmp_bars('full-orders','All six complete orders, including goal',[('1–2–3',340,'340 s',O),('1–3–2',300,'300 s',G),('2–1–3',420,'420 s',R),('2–3–1',380,'380 s',O),('3–1–2',370,'370 s',O),('3–2–1',370,'370 s',O)],420,'Fastest raw order fits exactly at 300 s before padding or reserve.')
tab('singleton-table','Initialize the three singleton states',['Mask / last','Stage 1','Stored prefix'],[['001 / 1','174 s','80 s'],['010 / 2','216 s','140 s'],['100 / 3','226.5 s','120 s']],[280,280,280],'All three pass; store raw prefix, not gate value.')
verdict('pair-gates','Check all six two-stop prefixes',[('1 → 2',254,G),('1 → 3',275,G),('2 → 1',335,R),('2 → 3',314,R),('3 → 1',304.5,R),('3 → 2',262.5,G)],'Three pair states survive: 011/2, 101/3, 110/2.')
verdict('triple-pruned','Every reachable triple attempt fails',[('1,2 → 3',354,R),('1,3 → 2',312.5,R),('3,2 → 1',385,R)],'Other complete orders were already rejected at the pair stage.')
tab('pruned-notebook','Six nonempty reachable states',['Mask','Last','Raw t','Parent'],[['001','1','80','S'],['010','2','140','S'],['100','3','120','S'],['011','2','180','1'],['101','3','170','1'],['110','2','190','3']],[200,200,220,220],'3 singletons + 3 pairs; no 111 state. Empty fallback is separate.')
cmp_bars('candidate-scores','Compare feasible candidates by modeled score',[('Direct G',16.6667,'16.67',M),('1 + G',29.3333,'29.33',B),('2 + G',26.6667,'26.67',B),('3 + G',26,'26.00',B),('1,2 + G',36,'36.00',G),('1,3 + G',34,'34.00',O),('3,2 + G',35,'35.00',O)],36,'Winner: 1,2 with 240 s finish; all candidates also fit Stage 2 under stated factors.')
path_rows('winning-route','Budgeted optimum: 240 seconds',[(['S','1','2','G'],G,'36 pt')],'80 + 100 + 60 = 240 s; skip ordinary checkpoint 3.')
panel('live-mismatch','Full plan fails at its third departure',295,
    node(35,83,180,78,'S → 1','174: pass',G)+node(250,83,180,78,'1 → 3','275: pass',G)+node(465,83,180,78,'3 → 2','312.5: fail',R)+node(700,83,165,78,'2','Not visited',M)+line(215,122,250,122,G,3,True)+line(430,122,465,122,G,3,True)+line(645,122,700,122,R,2,dash=True)+node(465,193,180,68,'3 → G','Finish 260 s',O)+line(555,161,555,193,O,3,True),'The actual enforced path is S→1→3→G; different from the promised route.')
path_rows('route-comparison','Same visited count, different finish',[(['S','1','2','G'],G,'240 s / 36 pt'),(['S','1','3','G'],O,'260 s / 34 pt')],'Net disadvantage 20 s and 2 pt; not 90 s net flight waste.')
ledger('margin-ledger','Margin may reject a route without adding a wait',[('Raw finish',240,B),('Extra pad',12,O),('Reserve',6,G)],300,'Selected physical duration is not the gate sum; here Stage 2 = 258 s.')
# plot the reserve step function for fixed p=1.05
plot('margin-step','Modeled best score as reserve increases',[('Best valid score',[(0,36),(48,36),(48.001,29.3333),(132,29.3333),(132.001,16.6667),(195,16.6667)],G)],205,40,[0,48,100,132,195],[0,10,20,30,40],'Reserve (s)','Score','Boundary example, fixed pad 1.05; above 195 no valid estimated route.')
# dot plot observed ratios
b=''
for y,vals,name in [(128,[.95,1.03,1.03,.973,.991,.974],'Whole missions'),(239,[1.11,1.10,1.20,1.13,1.13],'Goal legs')]:
    b+=txt(24,y-32,name,17,I,700)+line(230,y,845,y,M,2)
    for v in [.90,1,1.10,1.20,1.25]: 
        x=230+615*(v-.9)/.35;b+=line(x,y-8,x,y+8,M,1)+txt(x,y+30,f'{v:.2f}',14,M,400,'middle')
    seen={}
    for v in vals:
        x=230+615*(v-.9)/.35;bucket=round(v,2);j=seen.get(bucket,0);seen[bucket]=j+1;b+=circ(x,y-10-j*15,7,B,B)
    threshold=1.03 if y==128 else 1.15;x=230+615*(threshold-.9)/.35;b+=line(x,y-42,x,y+4,O,2,dash=True)+txt(x,y-48,f'{threshold:g}',14,O,700,'middle')
panel('ratio-observations','Reported ratios and chosen factors',327,b,'Sample observations only; dashed orange = chosen individual factor.')
cmp_bars('goal-factor-bars','Budget a raw 50-second goal leg',[('Goal factor 1.15',57.5,'57.5 s',B),('× general pad 1.03',59.225,'59.225 s',G),('Worst reported ratio 1.20',60,'60 s',O)],60,'Combined factor underestimates this example by 0.775 s; reserve has other duties.')
chain('live-flow','Recompute at each ordinary departure',[('Read state',['Clock + nav'],B),('Select model',['Current mode'],B),('Check gate',['Next + goal'],O),('Act',['Visit or return'],G)],'Goal is handled separately under hard-stop / abort policy.')
verdict('nav-correction','Drift changes the live gate decision',[('Planned pose + t',270.25,G),('Measured pose + t',306.25,R)],'Example: elapsed grows 15 s and next predicted leg grows 20 s.')
pair('model-switch','Hand-back means a new prediction model',('Fan mode',['FAN_MODEL','pad 1.05, gf 1.0','Use current nav'],B),('JAXA mode',['MODEL','pad 1.03, gf 1.15','Recompute, do not reuse'],O),'Source-reported values; verify version and actual remaining controller.')
panel('break-continue','A later checkpoint might still fit',331,
    node(32,91,210,78,'Current A','t = 200 s',B)+node(324,76,220,78,'Candidate B','311 s: fail',R)+node(324,200,220,78,'Later C','269 s: pass',G)+node(666,138,188,78,'Goal','Return',O)+line(242,120,324,115,R,3,True)+line(242,147,324,221,G,3,True)+line(544,239,666,181,G,3,True)+path('M242 158 Q450 180 666 171',O,2,True,True),'Break goes home; continue tests C from A. Toy model gives no live-risk proof.')
chain('case-e4','E4: planner promised all ordinary stops',[('Full order',['No budget'],B),('Far end',['Flight spent'],O),('Live rejects',['Middle stops'],R),('Goal',['7 of 10'],G)],'Conceptual mechanism from source report, not reconstructed trajectory.')
cmp_bars('e4-e5','Reported checkpoint count: E4 versus E5',[('E4 unbudgeted',7,'7 / 10',O),('E5 budget aware',9,'9 / 10',G)],10,'Reported finish 244.3 vs 254.9 s; source logs not independently verified.')
verdict('w4-ledger','W4 old versus revised replay budgets',[('Old, startup + margin',314.7,R),('Revised, raw future',288.22,G),('Revised, +6 s goal factor',294.4,G)],'Last row assumes 40 s raw goal leg and gf=1.15. Check prefix gates too.')
cmp_bars('w4-scores','W4 score arithmetic, not a causal experiment',[('Reported actual 7 CP',87.3,'87.3 pt',O),('Replay all 8, F=280',117.3333,'117.33',G),('Counterfactual F=266',122.4667,'122.47',B)],122.4667,'Only the first value is source-reported actual; others modeled from example inputs.')
chain('next-module','Next: select a route by official score',[('Subset',['Base points'],B),('Finish',['Time factor'],B),('All visits?',['Bonus gate'],O),('Selection',['Max score'],G)],'Module 5.4 focuses on the score objective; verify actual rules.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs')
