"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-2.5'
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
panel('three-exams','Checkpoint visit: the weakest measured band wins',305,
 card(24,72,276,135,'Distance',['9 cm → Lv3','Within 10 cm'],G)+card(312,72,276,135,'Centering',['10.204° → Lv2','Beyond 10°'],R)+card(600,72,276,135,'Roll',['0° → Lv3','Same reference'],G)+line(450,211,450,232,R,3,True)+boxrow(310,232,280,43,'Overall level = 2',R),'Source example bands only; a complete report also requires judging conditions.')
panel('camera-analogy','Aim first, then adjust rotation around the lens',315,
 camera_frame(25,83,268,155,63,0)+camera_frame(316,83,268,155,0,23)+camera_frame(607,83,268,155,0,0)+label(159,263,'Off-centre',R)+label(450,263,'Centred, tilt differs',O)+label(741,263,'Centred, tilt matches',G),'Schematic camera images; the judge uses quaternion twist, not an image-based horizon detector.')
panel('coordinate-setup','Three points, two sightlines, one marker',345,
 target(288,99)+circ(288,272,27,'none',M)+bot(345,272,-90,30)+line(288,242,288,119,M,2,True,True)+line(335,244,294,119,B,4,True)+txt(288,71,'Marker m',18,G,700,'middle')+txt(274,310,'c',21,M,700,'middle')+txt(360,310,'p',21,B,700,'middle')+line(288,272,345,272,O,2,True)+txt(362,217,'view from p',18,B,700)+txt(191,183,'nominal view',17,M,600)+card(493,77,382,195,'Example A (world frame)',['c = (3, 0, 1) m','m = (3, −0.5, 1) m','p = (3.09, 0, 1) m','Same marker; different view.'],B),'Top-down schematic (vertical page direction is world −Y).')
pair('metric-comparison','The judge uses the actual view in both angle metrics',('Centering',['Angle(forward(q), view)','Measures pointing','No roll comparison'],B),('Roll',['Twist(q, view) − twist(t, view)','Wrap, then absolute value','Same axis in both measurements'],G),'Distance is a third, independent checkpoint metric.')
panel('plain-attitude','Keep the target quaternion but move the robot',330,
 target(210,90)+bot(270,242,-90,29)+line(270,211,270,92,M,3,True,True)+line(270,211,219,110,B,4,True)+angle_arc(270,211,50,90,117,O)+txt(282,91,'Plain forward',17,M,700)+txt(148,163,'Actual view',17,B,700)+card(478,77,397,194,'When q = t',['Forward stays the same.','Actual view changes.','Centering can increase.','Roll difference = 0.'],B),'The two roll measurements are identical whenever twist is defined.')
panel('leak-triangle','Sideways error forms a right triangle',350,
 target(155,103)+circ(155,270,8,'#fff',M)+circ(278,270,8,P,B)+line(155,122,155,261,M,3)+line(164,270,269,270,O,3)+line(275,261,163,116,B,4,True)+line(278,261,278,176,M,2,False,True)+path('M155 250L175 250L175 270',M,2)+angle_arc(278,270,55,90,126,O)+txt(173,198,'L = 0.5 m',17,M,600)+label(217,299,'Sideways e',O)+txt(288,222,'θ',20,O,700)+txt(155,87,'Marker',17,G,700,'middle')+card(473,78,402,199,'Example: 9 cm sideways',['tan θ = 0.09 / 0.5','θ = atan(0.18)','θ = 10.204°','Distance from c = 0.09 m'],B),'Schematic triangle, not drawn to scale. For a parallel component use L − ℓ.')
def leakplot():
 x,y,w,h=85,284,760,196;b=''
 for val in [0,5,10,15,20]:
  yy=y-h*val/20;b+=line(x,yy,x+w,yy,L,1)+txt(x-12,yy+5,str(val)+'°',15,M,400,'end')
 for val in [0,2,4,6,8,10,12,14,16,18]:
  xx=x+w*val/18;b+=line(xx,y-h,xx,y,L,1)+txt(xx,y+21,str(val),14,M,400,'middle')
 pts=[(x+w*i/180,y-h*math.degrees(math.atan((i/10)/50))/20) for i in range(181)]
 b+=path('M'+' L'.join(f'{xx:.2f} {yy:.2f}' for xx,yy in pts),B,4)
 b+=line(x,y-h*.5,x+w,y-h*.5,R,2,False,True)+txt(x+6,y-h*.5-9,'Lv3 angle boundary 10°',15,R,700)
 for cm,dy in [(4,-14),(9,-14)]:
  a=math.degrees(math.atan(cm/50));xx=x+w*cm/18;yy=y-h*a/20;b+=circ(xx,yy,6,O,O)+txt(xx+10,yy+dy,f'{cm} cm: {a:.3f}°',15,O,700)
 panel('leak-chart','Pure lateral displacement → centering at 0.5 m',346,b,'Horizontal axis: perpendicular displacement (cm). Blue: atan(offset / 0.5 m).')
leakplot()
panel('swing-arrows','Shortest swing aligns the old forward arrow with the view',322,
 circ(210,243,5,I,I)+arrowvec(210,243,90,145,M)+arrowvec(210,243,120,145,B)+angle_arc(210,243,70,90,120,O)+txt(219,96,'u',22,M,700)+txt(117,104,'view',18,B,700)+txt(150,202,'θ',18,O,700)+axis_symbol(210,243,True,R,12)+txt(229,271,'Axis ⟂ plane',17,R,700)+card(457,76,419,196,'Construct the swing',['Axis direction: u × view','Scalar: 1 + u · view','Normalize to unit quaternion','Choose shortest turn'],B),'Illustrative angle; the formula works for nonparallel directions and handles special cases.')
pipeline('swing-proof','The swing acts on world camera direction',[('Body +X',['(1,0,0)'],B),('Target t',['Rotate to u'],M),('Swing s',['Rotate u to view'],O),('Result',['Forward = view','Centering = 0'],G)],'Composition is s ⊗ t (left multiplication about a world direction).')
panel('swing-twist-knobs','Two pointing degrees of freedom + one twist',318,
 camera_frame(25,85,268,159,62,0)+camera_frame(316,85,268,159,0,30)+camera_frame(607,85,268,159,0,0)+label(159,266,'Plain target',R)+label(450,266,'After swing',O)+label(741,266,'After twist fix',G),'At the aligned view, twist changes image tilt without displacing the ideal centre.')
panel('twist-pair','The twist metric reads only two quaternion quantities',310,
 line(170,237,392,237,M,3,True)+line(170,237,306,110,B,4,True)+line(306,110,306,237,L,2,False,True)+line(170,237,306,237,G,5,True)+txt(398,242,'a',21,M,700)+txt(313,107,'v',20,B,700)+txt(237,260,'P = v · a',18,G,700,'middle')+card(460,77,415,185,'Pair (w, P)',['Scalar w','Projection P = v · a','Twist = 2 atan2(P, w)','Pair cannot be (0, 0).'],B),'a is the chosen unit axis, not necessarily global X, Y, or Z.')
panel('lemma-rotation','The (w, P) pair rotates by half the added twist',338,
 circ(217,197,121,'none',L)+line(217,197,360,197,M,2,True)+line(217,197,217,66,M,2,True)+arrowvec(217,197,15,121,B)+arrowvec(217,197,25,121,G)+angle_arc(217,197,70,15,25,O)+txt(367,204,'w',18,M,700)+txt(201,75,'P',18,M,700)+txt(310,168,'15°',17,B,700)+txt(276,128,'25°',17,G,700)+card(461,75,414,200,'Example: add 20°',['Initial pair angle = 15°','Rotation of pair = 10°','Final pair angle = 25°','Twist: 30° → 50°'],G),'The lemma is modulo 360° after canonicalizing the quaternion sign.')
panel('lemma-matrix','Why only the projection and scalar matter',324,
 card(24,75,414,190,'Hamilton product',['P′ = C P + S w','w′ = C w − S P','S = sin(α/2), C = cos(α/2)','Cross term projects to zero.'],B)+card(462,75,414,190,'Ordinary planar rotation',['(w′, P′) = R(α/2)(w, P)','Pair magnitude is preserved.','atan2 advances by α/2.','Twist advances by α.'],G),'Valid for a nonzero projection/scalar pair and a unit correction axis.')
tab('lemma-numeric','Numerical proof: 30° twist + 20° = 50°',
 ['Pair','w','P','Twist'],[('Before','0.965926','0.258819','30°'),('After','0.906308','0.422618','50°')],[236,205,205,206],'Both components rotate by 10° in the pair plane; the output twist doubles its angle.')
panel('swing-coupling','Perpendicular swing can change both inputs to atan2',325,
 card(24,75,414,190,'Projection',['P′ = C P + S D','D = (k × v) · a','P′ − P = (C − 1)P + SD','k is perpendicular to a.'],B)+card(462,75,414,190,'Scalar',['w′ = C w − S K','K = k · v','Twist depends on BOTH','Compare atan2(P′, w′).'],O),'A determinant-only expression omits a cosine term and the change in the scalar.')
pair('coupling-conditions','Twist conservation requires collinear nonzero pairs',
 ('Invariant modulo 360°',['wP′ − Pw′ = 0','Equivalent: S(wD + PK) = 0','Both pairs must be nonzero.'],G),
 ('Not sufficient generally',['D = 0 alone','Projection alone unchanged','A swing being “just aim”'],R),'Example A is a special case; B and C require evaluating the actual residual.')
pipeline('measure-delta','Measure both twists on the same actual view',
 [('Swing qₛ',['Twist(qₛ, view)'],O),('Target t',['Twist(t, view)'],B),('Subtract',['Signed difference'],M),('Wrap',['δ in [−180°,180°)'],G)],'The reference can change when view changes, even if t is constant.')
pair('wrap-delta','350° raw difference → −10° residual',
 ('Raw',['Actual = 175°','Reference = −175°','Difference = +350°'],R),
 ('Wrapped',['(350 + 180) mod 360 − 180','Residual = −10°','Correction = +10°'],G),'Angles differing by 360° represent the same twist.')
pair('fix-sign','The correction always opposes the measured residual',
 ('Example B',['δ = −7.119°','Fix = +7.119°','About actual view'],B),
 ('Example C',['δ = +5.596°','Fix = −5.596°','About actual view'],G),'Construct the rotation quaternion using radians; left-multiply onto the swing result.')
panel('fix-axis','A vector on the axis cannot move under its own rotation',310,
 circ(225,190,70,P,B)+line(225,270,225,83,G,5,True)+path('M169 183C169 153 281 153 281 183C281 214 169 214 169 183',O,4,True)+txt(245,96,'view = forward',18,G,700)+txt(225,230,'Roll around view',17,O,700,'middle')+card(470,76,405,192,'After the swing',['Forward(qₛ) = view','Apply rotation about view','Forward(qf) = view','Centering remains 0.'],G),'Axis direction is fixed; the surrounding camera orientation changes.')
pipeline('two-stage-flow','One closed-form construction, two angular requirements',
 [('Actual view',['Normalize m − p'],B),('Swing',['Align forward','Centering = 0'],O),('Measure δ',['Compare twists'],M),('Twist fix',['About view','Roll = 0'],G)],'The final distance from the checkpoint is unchanged; physical execution is separate.')
panel('edge-cases','Valid geometry and numerical guards',385,
 card(24,72,414,120,'Undefined view',['p = marker → no direction','Do not claim a valid aim.'],R)+card(462,72,414,120,'Opposite directions',['Choose perpendicular axis','Check near-opposite residual.'],O)+card(24,206,414,120,'Degenerate twist',['w = P = 0 → undefined','No unique roll constraint.'],R)+card(462,206,414,120,'Roundoff',['Normalize and clamp','Use angle tolerance 1e−4°.'],G),'The ideal zero proof requires valid, nonsingular inputs.')
panel('example-a-geometry','Example A: pure sideways error in world XY',342,
 target(210,90)+circ(210,270,10,'none',M)+bot(267,270,-90,25)+line(210,257,210,113,M,2,False,True)+line(267,240,267,100,M,2,True,True)+line(267,240,219,113,B,4,True)+line(210,270,241,270,O,2,True)+txt(210,72,'m',19,G,700,'middle')+txt(191,297,'c',20,M,700)+txt(277,302,'p',20,B,700)+txt(276,170,'Plain forward',16,M,600)+txt(119,174,'Actual view',16,B,700)+card(467,76,410,200,'9 cm lateral',['p = (3.09, 0, 1)','d = .090000 m','view = (−.177153,','           −.984183, 0)'],B),'Top-down schematic, not to scale. The swing axis is world −Z.')
tab('example-a-results','Example A: the twist fix is identity',
 ['Stage','Distance','Centering','Roll','Level'],[('Plain target','9.00 cm','10.204°','0°','Lv2'),('After swing','9.00 cm','0°','0°','Lv3'),('After fix','9.00 cm','0°','0°','Lv3')],[206,154,180,160,152],'All displayed angular zeroes are ideal geometric values; practical tolerance applies.')
panel('example-b-geometry','Example B: both lateral and vertical displacement',350,
 line(120,260,340,260,M,2,True)+line(120,260,120,89,M,2,True)+line(120,260,230,260,O,3,True)+line(230,260,230,150,O,3,True)+line(120,260,230,150,B,4,True)+circ(120,260,6,M,M)+circ(230,150,6,B,B)+txt(344,267,'X',18,M,700)+txt(104,89,'Z',18,M,700)+txt(221,145,'p',19,B,700)+txt(97,281,'c',19,M,700)+txt(174,288,'7 cm',17,O,700,'middle')+txt(240,210,'7 cm',17,O,700)+card(462,76,413,212,'Offset in X and Z',['e = (.07, 0, .07) m','Distance = √(.07² + .07²)','= .098995 m','Lateral to nominal −Y','Centering = 11.199°'],B),'Front XZ projection; the marker is 0.5 m in world −Y from c.')
tab('example-b-results','Example B: the swing leaves 7.119° roll error',
 ['Stage','Distance','Centering','Roll','Level'],[('Plain target','9.8995 cm','11.199°','0°','Lv2'),('After swing','9.8995 cm','0°','7.119°','Lv3'),('After fix','9.8995 cm','0°','0°','Lv3')],[206,154,180,160,152],'Swing-only roll margin = 2.881°. Corrected roll margin = 10°; distance margin ≈ 1.005 mm.')
panel('example-c-reference','Example C: same target quaternion, different reference twist',307,
 card(24,73,414,185,'Nominal position c',['view₀ = (0, −1, 0)','Target t has 30° nominal roll.','Twist(t, view₀) = 30°'],B)+card(462,73,414,185,'Actual position p',['view = (−.177153, −.984183, 0)','Same target t','Twist(t, view) = 24.404°'],O),'Plain roll error = 0 because actual and reference are both t about the actual view.')
tab('example-c-results','Example C: correct the +5.596° twist residual',
 ['Stage','Centering','Twist','Ref. twist','Roll error'],[('Plain target','10.204°','24.404°','24.404°','0°'),('After swing','0°','30.000°','24.404°','5.596°'),('After fix','0°','24.404°','24.404°','0°')],[196,162,160,162,172],'Final fix is −5.596° about the actual view; distance remains 9 cm.')
tab('example-comparison','Three examples, one construction',
 ['Example','Plain cen.','Swing roll','Signed δ','Fix angle'],[('A: planar','10.204°','0°','0°','0°'),('B: out of plane','11.199°','7.119°','−7.119°','+7.119°'),('C: rolled target','10.204°','5.596°','+5.596°','−5.596°')],[208,160,162,160,162],'All three cases finish with ideal centering = 0 and roll = 0; distance does not change.')
panel('code-map','The six lines of aim_from_here reuse earlier modules',365,
 card(24,72,414,122,'Vectors (2.3)',['Subtract m − p, normalize','Dot and cross → shortest arc'],B)+card(462,72,414,122,'Frames (2.2)',['Camera body +X to world','Left rotations use world axes'],O)+card(24,208,414,122,'Quaternions (2.4)',['Compose, normalize, twist','Axis-angle and wrap'],G)+card(462,208,414,122,'Scoring (1.2)',['Centering and roll metrics','Validate candidate before use'],B),'This function constructs an attitude; it does not send commands or allocate fan force.')
panel('edge-target','Stop inside the scoring zone rather than at its centre',345,
 circ(500,178,111,'#e3f1e8',G)+circ(500,178,7,G,G)+line(100,178,490,178,M,3,True,True)+bot(170,178,0,28)+circ(456,178,8,B,B)+line(456,205,500,205,O,3,True)+txt(456,152,'p_cmd',18,B,700,'middle')+txt(500,141,'c',19,G,700,'middle')+label(478,231,'4 cm',O)+label(500,304,'Lv3 zone (example 10 cm radius)',G)+txt(165,132,'Approach',17,M,700,'middle')+card(662,75,213,146,'Trade-off',['Shorter leg','New view line','Re-aim and check'],B),'Relative marker geometry omitted; zone and 4 cm shift conceptual along approach.')
pipeline('edge-pipeline','Validate edge candidate before sending motion',
 [('p_cmd',['Up to 4 cm short'],B),('q_aim',['Aim from p_cmd'],G),('q_cmd',['Early turn via','Slerp'],O),('Evaluate',['Distance + angles','Lv3 required'],B)],'If the candidate fails, source describes reducing offset or reverting to centre.')
panel('edge-limit','4 cm sideways exceeds the 4.5° internal angle limit',335,
 rect(120,98,700,45,'#e6edf5',L,6)+rect(120,98,700*4.573921/5,45,'#efd0cc',R,6)+line(120+700*4.5/5,78,120+700*4.5/5,166,G,4)+txt(120,185,'0°',16,M)+txt(820,185,'5°',16,M,400,'end')+txt(120+700*4.5/5-8,69,'4.5° limit',19,G,700,'end')+txt(120+700*4.573921/5-8,128,'4.574°',19,R,700,'end')+card(24,205,414,86,'Without re-aim',['4.573921° > 4.5°'],R)+card(462,205,414,86,'At the re-aimed point',['Ideal centering = 0°'],G),'Pure lateral offset at 0.5 m; other approach directions may introduce less or more leak.')
panel('budget-distance','Distance budget: planned shift plus arrival error',283,
 rect(90,100,700,54,'#e6edf5',L,6)+rect(90,100,350,54,B,B,6)+rect(440,100,210,54,O,O,6)+label(265,133,'4 cm planned','#ffffff')+label(545,133,'2.4 cm error','#ffffff')+label(720,133,'1.6 cm',M)+line(790,78,790,177,G,4)+txt(790,70,'8 cm report margin',17,G,700,'end')+txt(90,196,'Triangle inequality: ≤ 6.4 cm if both bounds hold.',20,I,700),'Illustrative one-dimensional worst-case sum; actual distance depends on the error direction.')
panel('budget-angle','Arrival angle budget is not a guaranteed pass',324,
 card(24,73,414,202,'View-change estimate',['Pure lateral at 0.5 m: 2.748°','At range ≥ 0.46 m:','asin(.024/.46) ≤ 2.991°','Conditional geometric bound'],B)+card(462,73,414,202,'Pessimistic stacking',['Candidate centering 4°','Arrival attitude 3.5°','View direction change 2.991°','= 10.491° > 8° margin'],R),'Do not claim all early-turn and arrival errors fit; check actual measured pose and roll independently.')
pipeline('aim-repair','Repair attempt near a checkpoint',
 [('Evaluate',['Pose not held Lv3'],R),('Read nav',['Measured position'],B),('Aim fix',['q_fix at nav[0]'],G),('Send move',['spec.position','and q_fix'],O)],'Commanding spec.position may translate; verify new position, view and metrics.')
panel('fly-through','Conceptual extension: changing sightlines during motion',328,
 target(450,82)+rect(190,164,520,102,'#e3f1e8',G,12)+line(54,215,840,215,M,3,True,True)+bot(245,215,-45,24)+bot(450,215,-90,24)+bot(655,215,-135,24)+line(265,194,438,99,B,3,True)+line(450,190,450,102,B,3,True)+line(635,194,462,99,B,3,True)+label(450,290,'Judging zone: moving position → moving view',G),'Illustrative continuous re-aiming extension, not a reconstruction of the S8 trajectory.')
pair('fan-vs-jaxa','Why the project can choose different aiming approaches',
 ('Fan mode',['Typical report error 2–5 mm','Lateral leak ≈ 0.23–0.57°','Plain target in source Leg'],G),
 ('JAXA / edge path',['Deliberate offset up to 4 cm','Lateral leak ≈ 4.574°','Re-aim to preserve budget'],B),'Source observations, not universal accuracy guarantees for either controller.')
bars('time-savings','Reported offline mean time saved by v1.7',[('Easy',6,'6.0 s',B),('Normal',1.9,'1.9 s',B),('Hard',4.8,'4.8 s',B),('Very hard',2.2,'2.2 s',B)],'s',6,'20 offline courses with simulated controller error; values reported in the supplied lesson.')
panel('w4-results','W4: accepted checkpoint reports, but goal is separate',305,
 card(24,73,414,185,'Checkpoint geometry',['24 band-3 reports accepted','Distance 2–5 cm','Centering ≤ 4.2°','Roll ≤ 2.6°'],G)+card(462,73,414,185,'Normal goal loss',['Count-maximizing planner','12 s startup against budget','Aiming and route planning','are distinct concerns.'],R),'Source-reported W4 evidence; no new flight logs or judge tests were executed.')
panel('glide-example','A fixed orientation can drift off aim while moving',330,
 target(450,80)+bot(292,234,-50,29)+bot(375,234,-50,29)+line(320,215,397,123,M,2,True,True)+line(401,215,478,123,M,2,True,True)+line(401,207,448,99,B,4,True)+line(315,270,363,270,O,3,True)+label(338,294,'2 cm',O)+card(544,85,330,150,'Source E5 CP2',['Speed ≈ 2 cm/s','Remaining travel ≈ 2 cm','At constant speed ≈ 1 s'],B),'Schematic: fixed forward and moving view. Motivated stillness rather than new geometry.')
pipeline('validation-flow','Check the function across many valid poses',
 [('Valid course',['Marker + target','Within distance band'],B),('Plain evaluate',['Record initial grade'],O),('Apply aim fix',['Evaluate new angles'],G),('Verify',['Lv3 and < 1e−4°','Count upgrades'],B)],'The source reports 2,000 test poses; offline lesson tests are independent math checks.')
panel('next-module','Next: can the robot reach the desired attitude?',310,
 card(24,72,414,185,'Geometry (this module)',['Where should camera point?','Compute target quaternion','Ideal scoring metrics'],B)+card(462,72,414,185,'Dynamics (Module 2.6)',['Force → acceleration','Torque and inertia → spin','Fan lag, braking, integration'],G),'Rigid-body equation: Iα = τ − ω × (Iω).')
print('Generated',len(list(D.glob('*.svg'))),'SVGs')
