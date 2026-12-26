"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-3.6'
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
m=3.216;r=.1;IN=(.0136245+.0139967+.0130568)/3;me=1/(1/m+r*r/IN)
def impact(vn,slip,mu=.5):
 j=min(mu*m*vn,me*slip)
 return j,j/m,r*j/IN,slip-j/me
def floor(y=240): return rect(42,y,816,29,'#aab6c6',M,4)+label(753,y+20,'Surface',I)
def vmeasure(x,y0,y1,text,c=B,side='left'):
 return line(x,y0,x,y1,c,2)+line(x-7,y0,x+7,y0,c,2)+line(x-7,y1,x+7,y1,c,2)+txt(x+(-12 if side=='left' else 12),(y0+y1)/2+5,text,16,c,700,'end' if side=='left' else 'start')
trio('three-questions','Three questions about the nearest surface',[
 ('Distance d',['Where is nearest?','Centre to surface','Scalar in metres'],B),('Normal n',['Which way is away?','Unit vector','Needed for impulse'],G),('Skin gap d − r',['Touching or clear?','Sphere radius 0.1 m','Negative → overlap'],O)],'The contact model assumes an outside-side nearest surface.')
panel('clearance','Centre distance is not the skin gap',360,
 floor(256)+circ(370,150,85,P,B)+circ(370,150,4,B,B)+line(370,150,370,256,M,2,dash=True)+vmeasure(239,150,256,'d = 104 mm',B)+vmeasure(500,150,235,'r = 100 mm',G,'right')+vmeasure(500,235,256,'gap = 4 mm',O,'right')+label(370,60,'Robot centre',B)+label(440,307,'Gap = d − r',I),'Schematic: 4 mm gap enlarged so the labels are readable.')
panel('parking-analogy','Screen first, investigate only when necessary',300,
 card(24,75,259,173,'Far away',['Coarse grid','Cheap lookup','Skip exact query'],G)+card(320,75,259,173,'Getting close',['Exact mesh query','Distance + normal','Cache anchor'],O)+card(616,75,259,173,'Small movement',['Plane estimate','Refresh after 4 mm','Check penetration'],B),'Like a parking sensor followed by inspection, but this grid has a conditional mathematical bound.')
panel('mesh-surface','A mesh describes surfaces with triangle faces',320,
 polygon([(80,248),(75,85),(380,85),(440,248)],'#e5effb',B)+''.join(line(*a,*b,B,1.5) for a,b in [((75,85),(235,170)),((80,248),(235,170)),((380,85),(235,170)),((235,170),(440,248)),((75,85),(220,85)),((220,85),(235,170)),((80,248),(245,248)),((245,248),(235,170))])+circ(235,170,5,O,O)+circ(632,143,12,P,B)+line(620,155,385,183,G,3,True)+circ(385,183,5,G,G)+label(655,111,'Query centre',B)+label(613,207,'Closest point may be',G)+label(613,232,'inside a triangle',G),'Original conceptual mesh, not jpm.dae.')
panel('mesh-query','Closest point is not necessarily the closest vertex',288,
 polygon([(120,221),(350,85),(650,221)],'#dce9fb',B)+circ(375,144,5,G,G)+circ(375,77,7,O,O)+line(375,77,375,144,G,3,True)+line(375,77,350,85,R,2,dash=True)+label(494,96,'query point',O)+label(498,152,'nearest face point',G)+label(350,244,'Triangle surface',B),'Schematic planar projection; actual nearest-point query is three-dimensional.')
panel('marker-fit','Fit a common set of markers in two coordinate frames',340,
 rect(30,72,345,220,'#fff',L)+rect(525,72,345,220,'#fff',L)+ax(85,250,0,72,B,'m')+ax(582,250,0,72,G,'s')+''.join(circ(x,y,9,c,c)+txt(x+13,y-9,t,15,c,700) for x,y,c,t in [(128,133,B,'A'),(260,107,O,'B'),(297,205,G,'C'),(652,106,B,'A'),(760,143,O,'B'),(746,231,G,'C')])+line(380,176,519,176,M,4,True)+label(450,151,'s, R, t',I),'Correspondences are known marker identities; plotted locations are illustrative.')
panel('fit-residuals','Fit translation using the average residual',315,
 ''.join(txt(34,100+59*i,t,18,I,600)+line(230,94+59*i,850,94+59*i,L,1)+circ(460,94+59*i,5,B,B)+circ(460+dx*1900,94+59*i,7,O,O)+line(451,94+59*i,460+dx*1900+8,94+59*i,O,3,True)+txt(825,100+59*i,f'{dx:+.2f} m',17,O,700,'end') for i,(t,dx) in enumerate([('Marker A',-.09),('Marker B',-.11),('Marker C',-.10)]))+label(450,274,'Mean residual = −0.10 m → fitted x translation',G),'Illustrative one-axis example; residuals after fit are +10, −10 and 0 mm.')
chain('transform-stages','Mesh to station coordinate chain',[
 ('Raw vertex',['v in mesh'],B),('Scale',['s = 1.0858'],O),('Model pose',['D + t_u'],B),('Frame map',['M + t_o'],G),('Our position',['p in iss_body'],G)],'Combine linear terms and translated origin; order matters.')
panel('scale-example','8.58% scale enlargement of a 2 m separation',280,
 line(130,138,730,138,B,5)+line(130,125,130,150,B,3)+line(730,125,730,150,B,3)+label(430,119,'2.0000 m',B)+line(130,205,781.48,205,O,5)+line(130,192,130,218,O,3)+line(781.48,192,781.48,218,O,3)+label(455,188,'2.1716 m',O),'Positive uniform scaling before model placement.')
pair('right-handed','Determinant distinguishes rotation from reflection',
 ('D = diag(−1,1,−1)',['Two axis sign changes','det D = +1','180° about Y'],B),('M: swap + negate',['Swap X/Y; negate all','det M = +1','180° about (1,−1,0)'],G),'Their product is proper rotation; positive scale preserves orientation.')
panel('rotation-90','Combined Rz(+90°) maps X to Y and Y to −X',320,
 ax(240,185,0,100,B,'')+line(240,185,340,185,O,4,True)+label(240,275,'Before: +X',B)+line(400,180,500,180,M,3,True)+label(450,155,'+90°',O)+ax(665,185,0,100,G,'')+line(665,185,665,85,O,4,True)+label(665,275,'After: +Y',G),'The coordinate rotation is about Z, with Z unchanged.')
panel('transform-worked','Worked vertex: (1, 2, 0.5)',360,
 card(24,76,414,101,'Scale and apply D',['(−1.0858, 2.1716, −0.5429)'],B)+card(462,76,414,101,'Model translation',['(9.8500938, −0.1648698, 4.3076872)'],O)+card(24,192,414,111,'Composite rotation + scale',['(−2.1716, 1.0858, 0.5429)'],B)+card(462,192,414,111,'Station point',['(−3.3116902, 1.0858002, 1.3359338)'],G),'Both routes produce the same coordinates to rounding.')
pair('point-vs-normal','A point and a normal need different transformations',
 ('Point p',['Scale displacement','Rotate','Add translation'],B),('Unit normal n',['Rotate normal','Normalize','No translation'],G),'For positive uniform scale; nonuniform transforms require inverse-transpose treatment.')
panel('distance-field','A distance field stores numbers at spatial nodes',364,
 ''.join(rect(70+i*92,70+j*48,90,46,['#e2effe','#e8f5ea','#f6eeda','#fbe4df','#fce7dc'][j],L,2)+txt(115+i*92,99+j*48,f'{(5-j)*4}',17,I,600,'middle') for j in range(5) for i in range(8))+rect(70,312,734,6,M,M,2),'Illustrative 2D slice in cm; distance decreases toward the wall. Nodes are sampled in 3D.')
panel('grid-box','Station distance grid coverage (schematic)',300,
 polygon([(150,120),(580,120),(710,68),(280,68)],'#dce9fb',B)+polygon([(150,220),(150,120),(580,120),(580,220)],'#edf4fc',B)+polygon([(580,120),(710,68),(710,168),(580,220)],'#dce9fb',B)+line(150,220,580,220,B,3,True)+line(150,220,150,120,G,3,True)+line(580,220,710,168,O,3,True)+label(365,253,'X length 8.2 m',B)+label(87,153,'Z 2.8 m',G)+label(756,215,'Y 2.6 m',O),'Bounds x [−0.4,7.8], y [−1.3,1.3], z [−0.6,2.2]; 4 cm steps.')
trio('grid-count','From axis lengths to cache size',[
 ('Node counts',['206 × 66 × 71','965,316 samples'],B),('Float32 storage',['3,861,264 bytes','3.682 MiB'],O),('Query batches',['20,000 per batch','49 incl. final 5,316'],G)],'Raw values only; compressed file size and working memory differ.')
panel('lipschitz-proof','Distance change is bounded by how far you move',360,
 floor(255)+circ(220,126,7,O,O)+circ(490,183,7,B,B)+circ(490,255,6,G,G)+line(220,126,490,183,O,3,True)+line(490,183,490,255,B,3,True)+line(220,126,490,255,M,2,dash=True)+label(220,111,'p',O)+label(490,166,'q',B)+label(525,243,'c_q',G)+label(355,136,'‖p−q‖',O)+label(595,223,'d(q)',B)+label(398,301,'Candidate surface point',G),'Triangle inequality: d(p) ≤ ‖p−q‖ + d(q); exchange p and q.')
panel('cell-diagonal','Worst-case nearest-node distance in a 4 cm cube',382,
 polygon([(290,142),(470,142),(470,302),(290,302)],'#eef4fc',B)+polygon([(290,142),(370,70),(550,70),(470,142)],'#dce9fb',B)+polygon([(470,142),(550,70),(550,230),(470,302)],'#dce9fb',B)+line(290,302,420,186,M,2,dash=True)+line(420,186,550,70,O,4,True)+circ(420,186,5,R,R)+label(650,127,'Centre → corner',O)+label(650,155,'√3 × 4 / 2',O)+label(650,185,'= 3.464 cm',O)+label(380,334,'4 cm',B),'Nearest-node bound under valid in-grid sampling.')
panel('node-error','The node sample bounds the exact query distance',288,
 line(100,153,800,153,M,3,True)+circ(450,153,8,B,B)+line(250,153,650,153,O,5)+line(250,138,250,168,O,3)+line(650,138,650,168,O,3)+label(450,118,'coarse(p)',B)+label(250,195,'−34.64 mm',O)+label(650,195,'+34.64 mm',O)+label(450,229,'True distance in this bounded interval',G),'Also include any independently bounded error in stored node distances.')
panel('two-gates','Two conservative gates, two different margins',334,
 card(24,75,414,196,'Contact gate: 180 mm',['180 − 34.64 = 145.36 mm','Subtract 100 mm radius','Minimum skin gap 45.36 mm','Skip exact contact query'],B)+card(462,75,414,196,'Clearance gate: 220 mm',['220 − 34.64 = 185.36 mm','Subtract 100 mm radius','Minimum skin gap 85.36 mm','Return approximate gap'],G),'At queried centre, in range, exact nearest-node samples and valid outside-side geometry.')
panel('plane-update','Cache a flat wall plane and update by dot product',340,
 floor(255)+circ(220,135,54,P,B)+circ(560,164,54,'#fce6c9',O)+line(220,135,560,164,M,3,True)+line(220,135,220,255,B,2,dash=True)+line(560,164,560,255,O,2,dash=True)+line(715,255,715,164,G,3,True)+label(220,69,'anchor p_c',B)+label(560,88,'new p',O)+label(715,151,'n',G)+label(388,222,'d = d_c + (p−p_c)·n',I),'Exact for a flat face that remains nearest, with correct-side distance.')
panel('curvature','A tangent approximation to a smooth circular patch',335,
 line(110,140,790,140,M,2,dash=True)+path('M155 222 Q450 58 745 222',B,4)+circ(450,140,4,B,B)+line(450,140,665,140,O,3,True)+line(665,140,665,191,R,3,True)+label(560,118,'lateral offset δ',O)+label(736,177,'sagitta',R)+label(450,272,'(4 mm)² / (2 × 100 mm) ≈ 0.08 mm',G),'Sagitta schematic exaggerated; circular model, not a global cache error bound.')
panel('corner-cache','A small move near an edge can change the nearest face',350,
 rect(102,248,685,25,'#aab6c6',M,4)+rect(102,73,25,200,'#aab6c6',M,4)+circ(190,180,36,P,B)+circ(205,215,30,'#fce6c9',O)+line(190,180,127,180,B,3,True)+line(205,215,205,248,O,3,True)+line(190,180,205,215,G,3,True)+label(340,128,'Old nearest face: vertical',B)+label(470,204,'New nearest face: floor',O)+label(450,302,'Cached normal may no longer apply',R),'Illustrative geometry near corner; abrupt normal changes need special handling.')
panel('cache-timing','Refresh relative to the last exact query anchor',310,
 line(112,150,790,150,M,2,True)+circ(190,150,15,B,B)+circ(440,150,15,G,G)+circ(690,150,15,O,O)+line(190,106,590,106,R,3,dash=True)+label(390,91,'4 mm cache limit',R)+line(590,114,590,180,R,2,dash=True)+label(190,208,'Anchor: 0 mm',B)+label(440,208,'+2.5 mm',G)+label(690,208,'+5 mm',O)+label(440,239,'Reuse plane',G)+label(690,239,'Refresh exact',O),'Straight displacement at 0.25 m/s with 10 ms checks.')
panel('normal-vector','The normal candidate points from surface to centre',330,
 floor(245)+circ(360,115,8,B,B)+circ(360,245,6,O,O)+line(360,245,360,115,G,4,True)+label(430,111,'p (centre)',B)+label(450,234,'c (closest point)',O)+label(500,170,'n = (p − c) / ‖p − c‖',G)+'','For outside-side geometry. At p=c, the direction is undefined.')
panel('projection','Move the centre out of penetration',338,
 floor(235)+circ(220,184,65,P,B)+line(220,184,220,235,O,2,dash=True)+label(206,99,'d < r',R)+line(315,184,315,125,G,4,True)+label(329,110,'n',G)+line(395,175,525,175,M,3,True)+circ(650,170,65,P,B)+line(650,170,650,235,B,2)+label(650,93,'d = r',G)+label(450,291,'Project by depth × n',G),'Single isolated flat face, valid outward-to-centre normal; no global guarantee.')
panel('side-crossing','Unsigned distance cannot distinguish the two sides',315,
 rect(430,65,40,200,'#aab6c6',M,4)+rect(470,65,400,200,'#fce8e5','#fce8e5',3)+circ(280,164,28,P,B)+circ(620,164,28,'#f8cbcb',R)+line(430,164,280,164,B,4,True)+line(470,164,620,164,R,4,True)+label(260,108,'Free-space side',B)+label(666,108,'Wrong side',R)+label(270,225,'n points outward',B)+label(665,225,'n points deeper in',R),'Simplified solid slab cross-section; a crossed centre may fool an unsigned-distance query.')
panel('normal-impulse','Inelastic normal response removes inward velocity',305,
 floor(220)+circ(220,160,60,P,B)+line(220,160,220,214,R,4,True)+line(220,160,339,160,B,4,True)+label(200,90,'Approaching',R)+line(390,145,508,145,M,3,True)+label(450,124,'Jn',O)+circ(660,160,60,P,B)+line(660,160,779,160,B,4,True)+label(660,90,'No inward speed',G),'Preserve tangent velocity in this normal-only update; friction follows separately.')
panel('slip-velocity','Slip combines translation and rim motion',340,
 floor(235)+circ(450,170,65,P,B)+line(450,170,670,170,B,4,True)+label(670,148,'centre velocity',B)+angle_arc(450,170,48,200,20,G)+line(450,235,285,235,G,4,True)+label(260,218,'rim motion',G)+line(450,235,565,235,O,4,True)+label(590,218,'net slip',O)+circ(450,235,5,R,R),'Rolling without slip is when these contact-point contributions cancel.')
panel('angular-impulse','An off-centre impulse creates angular momentum',320,
 floor(232)+circ(450,166,66,P,B)+line(450,166,450,232,B,4,True)+label(507,195,'r_w',B)+line(450,232,210,232,R,5,True)+label(210,204,'J_t opposing slip',R)+angle_arc(450,166,52,200,20,G)+label(450,91,'Δω',G)+label(676,129,'ΔL = r_w × J_t',G),'Torque direction follows the right-hand rule, clockwise in this side-view example.')
measurebar('effective-mass','Contact-point effective mass is smaller than actual mass',[
 ('Actual mass',m,'3.216 kg',B),('Effective mass',me,f'{me:.3f} kg',O)],m,'Translation and spin both contribute to contact-point response.')
pair('friction-regimes','The smaller of two impulse caps wins',
 ('Friction-limited',['μJn < m_eff × slip','Not enough friction','Residual slip remains'],O),('Slip-stopping',['μJn ≥ m_eff × slip','Enough impulse','Zero modeled slip'],G),'At equality both produce the same impulse; scalar model.')
plot('regime-map','Contact regimes for μ = 0.5',[
 ('Boundary',[(0,0),(.2,me/(.5*m)*.2)],R)],.2,.15,[0,.05,.1,.15,.2],[0,.03,.06,.09,.12,.15],'slip speed (m/s)','normal approach (m/s)','Above boundary: slip-stopping; below: friction-limited.',[(.1,.1,G),(.1,.02,O)])
panel('impulse-frames','Use world angular impulse, then rotate into body',310,
 card(25,74,272,182,'World contact',['r_w and J_t','ΔL_w = r_w × J_t','Translate by J_t/m'],B)+line(305,166,438,166,M,3,True)+label(371,141,'R(q)ᵀ',O)+card(448,74,427,182,'Body angular update',['ΔL_b = R(q)ᵀ ΔL_w','Δw_i = ΔL_b,i / I_i','Actual diagonal inertia'],G),'Mean inertia sizes impulse; full body inertia applies angular change.')
j,dv,dw,rem=impact(.1,.1)
measurebar('heavy-impact','0.10 m/s approach: slip-stopping is the smaller cap',[
 ('Coulomb μJn',.1608,'0.16080',B),('Slip-stopping cap',j,f'{j:.5f}',O),('Chosen impulse',j,f'{j:.5f}',G)],.17,'N·s, μ=0.5; angular change ≈0.7034 rad/s.')
panel('rolling-check','After impact, rim motion can cancel centre speed',330,
 floor(230)+circ(440,165,65,P,B)+line(440,165,652,165,B,4,True)+label(650,142,'+0.07034 m/s',B)+line(440,230,228,230,O,4,True)+label(228,208,'−0.07034 m/s',O)+angle_arc(440,165,48,200,20,G)+label(440,295,'Net contact slip = 0 m/s',G),'Scalar isotropic case at slip-stopping cap; instantaneous rolling.')
j,dv,dw,rem=impact(.02,.1)
measurebar('light-impact','0.02 m/s approach: friction is the smaller cap',[
 ('Coulomb μJn',j,f'{j:.5f}',O),('Slip-stopping cap',me*.1,f'{me*.1:.5f}',B),('Chosen impulse',j,f'{j:.5f}',G)],.11,'N·s; angular change ≈0.2372 rad/s and remaining slip ≈0.0663 m/s.')
plot('friction-sweep','Spin saturates once slip can be stopped',[
 ('vn = 0.10 m/s',[(i/100,impact(.1,.1,i/100)[2]) for i in range(101)],B),('vn = 0.02 m/s',[(i/100,impact(.02,.1,i/100)[2]) for i in range(101)],O)],1,.8,[0,.25,.5,.75,1],[0,.2,.4,.6,.8],'friction coefficient μ','Δω (rad/s)','Initial slip 0.10 m/s, isotropic inertia; μ=0.25 strong approach still friction-limited.')
panel('gravity-torque','Uniform gravity acts through the centre of mass',310,
 circ(250,141,59,P,B)+circ(250,141,5,B,B)+line(250,141,250,235,R,5,True)+label(302,232,'mg',R)+label(250,73,'Centre of mass',B)+circ(660,141,59,P,B)+line(660,141,660,200,B,3,dash=True)+line(660,200,515,200,O,5,True)+angle_arc(660,141,42,200,20,G)+label(660,73,'Contact lever arm',G)+label(504,182,'J_t',O)+label(250,267,'Direct torque = 0',G)+label(660,267,'Angular impulse ≠ 0',O),'Gravity can indirectly cause rotation by moving the sphere into contact.')
measurebar('torque-comparison','Illustrative torque demand for 0.75 rad/s in 0.5 s',[
 ('Logged fan high',1.1,'1.1',M),('Full X authority',3.03,'3.03',B),('Full Z authority',8.19,'8.19',G),('Required about X',20.43675,'20.44',R),('Airflow estimate',.14,'0.14',O)],22,'mN·m, source-reported authority and approximate airflow; same-axis demand assumption.')
pair('contact-vs-torque','A large contact impulse can produce spin',
 ('Direct torque',['20.44 mN·m × 0.5 s','≈0.01022 N·m·s','Compare logged authority'],B),('Tangential contact',['0.1 m × 0.1017 N·s','≈0.01017 N·m·s','Both friction caps matter'],O),'Angular momentum comparison; latter uses mean inertia, not Ix.')
measurebar('braking-time','Ideal brake time from 0.75 rad/s',[
 ('X axis',.0136245*.75/.00303,'3.37 s',B),('Reported W11 brake',1.9,'1.90 s',O),('Z axis',.0130568*.75/.00819,'1.20 s',G)],3.5,'Different axes and initial conditions; reported 1.9 s not proof of mixed-axis dynamics.')
panel('two-clearances','Two reported clearances imply different centre heights',405,
 floor(285)+circ(235,207,75,P,B)+circ(665,127.5,75,P,B)+circ(235,207,4,B,B)+circ(665,127.5,4,B,B)+vmeasure(105,207,285,'104 mm',B)+line(235,282,327,265,O,2)+label(378,259,'4 mm',O)+vmeasure(807,127.5,285,'210 mm',B,'left')+vmeasure(560,202.5,285,'110 mm',G)+label(235,348,'Report §7 interpretation',R)+label(665,348,'Report §3 interpretation',G),'Same sphere size, scale 0.75 px/mm; both require actual same-course geometry audit.')
panel('pulse-forces','Fought pulse leaves a smaller downward net force',305,
 circ(410,130,52,P,B)+line(410,130,410,254,R,5,True)+label(555,219,'Downward 131 mN',R)+line(410,130,410,66,G,5,True)+label(573,82,'Oppose 115.9 mN',G)+line(220,130,220,185,O,4,True)+label(135,209,'Net 15.1 mN',O),'Aligned axis, fixed 95% authority, no contact. Arrows schematic.')
a=.0151/m; au=.131/m
plot('sink-graph','Ideal free-flight downward displacement',[
 ('Fully fought',[(i*.03,1000*.5*a*(i*.03)**2) for i in range(101)],B),('Unopposed',[(i*.03,1000*.5*au*(i*.03)**2) for i in range(101)],O),('110 mm gap',[(0,110),(3,110)],R)],3,200,[0,1,2,3],[0,50,100,150,200],'time (s)','sink (mm)','Initially at rest, constant force; curves continue mathematically past a possible contact.')
measurebar('closure-bars','Time to close the reported gaps from rest',[
 ('Fought, 4 mm',math.sqrt(.008/a),'1.31 s',B),('Fought, 110 mm',math.sqrt(.22/a),'6.85 s',R),('Unopposed, 4 mm',math.sqrt(.008/au),'0.44 s',G),('Unopposed, 110 mm',math.sqrt(.22/au),'2.32 s',O),('Pulse duration',3,'3.00 s',M)],7,'The fully fought 3-second scenario closes 4 mm but not 110 mm.')
measurebar('impact-speed-check','A 4 mm gap: calculated impact speed vs separate example',[
 ('Fought model',math.sqrt(.008*a),'0.0061',B),('Unopposed model',math.sqrt(.008*au),'0.0181',O),('Separate impact example',.1,'0.1000',R)],.1,'m/s from rest. The 0.1 m/s normal approach is not implied by the fought pulse.')
panel('w10-event','Hypothesized W10 sequence near the deck',340,
 floor(254)+bot(145,126,0,35)+line(145,161,145,202,R,4,True)+label(245,104,'Gravity pulse',R)+path('M180 143 Q320 150 411 209',O,3,True)+bot(447,218,-25,36)+angle_arc(447,218,49,200,20,R)+path('M489 207 Q630 116 709 149',B,3,True)+bot(748,143,-60,35)+label(748,208,'Spin / abort',R)+label(450,302,'Very small clearance hypothesis',O),'Conceptual mechanism only, not reconstructed trajectory or proof of contact location.')
chain('evidence-chain','Evidence for the proposed mechanism',[
 ('Reported logs',['Pulse + attitude'],B),('Geometry',['Gap hypotheses'],O),('Mechanics',['Impulse plausible'],G),('Replay',['0.13 m / 61°'],B),('Audit',['Raw logs needed'],R)],'Reported web signature: 0.13 m / 60°; retrospective n=1.')
chain('recovery-loop','Reported v2.5 recovery concept',[
 ('Detect',['Excess error'],R),('Brake',['Reduce spin'],O),('Check',['|ω| < 0.05'],G),('Re-fly',['Goal approach'],B),('Verify',['Pose estimate'],G)],'Subject to actual controller/rules; reported W11 success is case evidence.')
chain('mesh-load','Build the exact geometry query once',[
 ('Resolve path',['JPM_DAE'],B),('Load mesh',['Triangles'],B),('Transform',['s, MD, t'],O),('Build',['Trimesh'],G),('Query',['ProximityQuery'],G)],'Verify scene transforms, units, topology and library configuration.')
chain('cache-build','Distance-cache lifecycle',[
 ('Check',['Identity + shape'],O),('If missing',['Grid nodes'],B),('Batch',['Exact distances'],B),('Persist',['Data + metadata'],G),('Validate',['Exact spot checks'],R)],'Proposed hardened lifecycle; source cache does not validate identity.')
panel('lookup-index','Round to the nearest aligned x node',285,
 line(96,145,820,145,M,2,True)+''.join(line(160+i*180,133,160+i*180,157,B,3)+label(160+i*180,182,f'{-.04+i*.04:.2f}',B) for i in range(4))+circ(160+(.053+.04)/.04*180,145,7,O,O)+line(160+(.053+.04)/.04*180,111,520,111,O,3,True)+label(578,94,'p = 0.053 m',O)+label(450,225,'Rounded index = 11 → x = 0.040 m',G),'Slice of x axis only, LO=−0.4 m, step=0.04 m; within grid.')
chain('contact-pipeline','From distance screen to angular-rate log',[
 ('Coarse',['Gate >0.18'],B),('Exact / cache',['d and n'],B),('Project',['depth × n'],O),('Impulse',['Normal + slip'],R),('Log',['t, depth, vn, |w|'],G)],'Use correct-side normal; log angular norm, not necessarily increment.')
panel('hardening','Prioritize correctness of geometry before optimizing',330,
 card(24,75,414,209,'Guard the model',['Reject outside-grid input','Validate free-space side','Invalidate corner cache','Test multiple contacts'],R)+card(462,75,414,209,'Guard the artifact',['Hash mesh content','Hash transform + grid config','Validate shape / finite values','Check exact spot samples'],G),'Keep a portable path and run targeted regressions after changing behavior.')
trio('next-lesson','Part 4: judge measurements and parser contracts',[
 ('Distance',['Position tolerance','Per checkpoint'],B),('Centering',['Camera pointing','Target direction'],G),('Roll',['Image alignment','Angular tolerance'],O)],'Check actual schema, units, aliases and rules; do not invent thresholds.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs.')
