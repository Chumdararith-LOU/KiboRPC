"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-4.3'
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
timeaxis('w1-timeline','W1: register, start signal, gate confirms',-3,2.4,[(-2.4,'Judge registered',B),(0,'Start signal',O),(1.8,'Gate confirmed',G)],'Observed interval = 4.2 s. This does not isolate TCPROS handshake duration.')
panel('w2-timeline','W2: judge may be ready long before the gate',332,
 line(80,183,845,183,M,3,True)+rect(128,159,463,48,'#dcecdf',G,4)+line(619,110,619,246,O,2)+line(756,110,756,246,B,2)+label(353,142,'Reported connection range',G)+label(128,232,'−7.5 s',G)+label(591,232,'−0.5 s',G)+label(619,95,'0 s',O)+label(756,95,'+1.9–2.0 s',B)+label(619,271,'Signal',O)+label(756,271,'Gate passes',B),'Separate reported runs; illustrative relative scale. Course prerequisites can dominate confirmation.')
pair('observation-vs-transition','Observed time is not exact transition time',('Physical state',['Handshake may complete','between polls'],G),('Observed state',['Next successful query','records first evidence'],B),'A main-flow prerequisite may postpone the first eligible query.')
panel('five-participants','Five independent participants',390,
 node(315,77,270,62,'ROS master','Discovery directory',B)+node(30,184,245,68,'User node','/krpc_user',B)+node(327,184,245,68,'API node','Event relay',O)+node(625,184,245,68,'Judge','Mission evaluator',G)+node(327,290,245,63,'Controller + physics','Motion',B)+line(390,139,160,184,M,2,True)+line(450,139,450,184,M,2,True)+line(510,139,740,184,M,2,True)+line(275,219,326,219,O,3,True)+line(572,219,624,219,G,3,True)+line(153,252,327,311,B,3,True),'Arrows are conceptual relationships. Startup order is not guaranteed.')
chain('event-flow','A supported call becomes a topic event',[
 ('Start signal',['User notified'],B),('User flow',['Prerequisites'],O),('Start service',['API relay'],B),('Topic event',['/gs/data'],G),('Judge',['Process start'],G)],'Service, topic transport and application processing are separate steps.')
chain('readiness-states','Readiness is layered, not a single boolean',[
 ('Registered',['Directory'],B),('Connected',['Transport'],O),('Event sent',['Publication'],B),('Processed',['App state'],G)],'Each layer is distinct. A transport snapshot is not an application acknowledgment.')
panel('mail-analogy','Address known ≠ invitation received',320,
 node(35,100,230,75,'Address book','Guest registered',B)+line(265,136,347,136,M,3,True)+rect(347,100,200,75,'#fff2e7',O,8)+label(447,130,'Route not open',O)+label(447,154,'Yet',O)+line(547,136,632,136,R,3,dash=True)+node(632,100,230,75,'Guest mailbox','No receipt',R)+label(450,241,'One-shot event may not be replayed',R),'Postal analogy only. Real mail may be stored and retried.')
pair('transport-vs-app','A working link is not processed data',('Transport evidence',['Connected peer / topic','Snapshot of local state'],B),('Application evidence',['Judge accepted event','Protocol acknowledgment','Correct mission state'],G),'Even a TCP connection may disconnect or the receiver may fail to process an event.')
panel('handshake-sequence','Correct ROS 1 TCPROS connection direction',478,
 node(48,70,225,60,'Judge','Subscriber',G)+node(338,70,225,60,'ROS master','Discovery',B)+node(627,70,225,60,'API','Publisher',O)+''.join(line(x,130,x,426,M,1,dash=True) for x in (160,450,740))+
 line(160,165,450,165,G,3,True)+label(302,153,'registerSubscriber',G)+line(450,218,160,218,B,3,True)+label(300,206,'Publisher URI(s)',B)+line(160,272,740,272,G,3,True)+label(450,260,'requestTopic',G)+line(740,323,160,323,O,3,True)+label(450,311,'TCP endpoint settings',O)+line(160,374,740,374,G,3,True)+label(450,362,'Subscriber connects + headers',G)+line(740,420,160,420,O,3,True)+label(450,408,'Mission Start event',O),'Discovery via master; negotiation and data are peer-to-peer. Ordinary ROS 1, not an E6 trace.')
panel('danger-window','Registration may precede a usable connection',308,
 line(85,163,815,163,M,3,True)+rect(160,133,465,60,'#fbe5e2',R,2)+rect(625,133,165,60,'#e9f5ee',G,2)+label(160,107,'Registered',B)+label(625,107,'Connected',G)+label(392,169,'Risk: send before connection',R)+label(706,169,'Link up',G)+label(450,247,'Do not infer readiness from directory listing',I),'No app-level delivery guarantee even after the transport opens.')
timeaxis('e6-timeline','E6: publication precedes connection',-.4,4.1,[(0,'Published 16:11:18.996',R),(3.66,'Connected 16:11:22.656',G)],'Reported gap 3.660 s, measured between two node log observations.')
chain('e6-fault-chain','How one missed start can invalidate later scoring',[
 ('Early event',['Unlatched topic'],R),('No receipt',['Judge not started'],R),('Later reports',['Rejected'],O),('No result',['Watchdog'],R)],'Source-reported mechanism; 9 of 12 at Lv3 was not a perfect flight.')
timeaxis('e7-timeline','E7: connection observed before publication',-.4,5.8,[(0,'Connected 16:35:42.705',G),(5.339,'Published 16:35:48.044',B)],'Positive margin 5.339 s in the reported run, not a delivery guarantee.')
pair('e6-e7-comparison','Same event, different ordering',('E6',['Publish 3.660 s before link','Start not recognized','Source-reported result absent'],R),('E7',['Link 5.339 s before publish','Positive observed margin','Source-reported normal finish'],G),'Timestamp order is evidence of a race, not a full distributed trace.')
panel('xmlrpc-endpoints','Two endpoints, three XML-RPC calls',345,
 node(40,90,255,76,'Mission user','Caller ID',B)+node(525,72,338,88,'ROS master','Directory API',B)+node(525,210,338,88,'API publisher','Node XML-RPC API',G)+line(295,110,525,110,B,3,True)+label(410,96,'getSystemState',B)+line(295,140,525,140,B,3,True)+label(410,167,'lookupNode',B)+line(165,166,165,245,M,2)+line(165,245,525,245,G,3,True)+label(350,230,'getBusInfo(uri)',G),'The node XML-RPC URI is not its TCPROS data port.')
pair('rpc-return-shapes','Raw RPC vs rosgraph wrapper',('Raw endpoint',['(code, message, data)','Check success status'],B),('rosgraph.Master',['Returns unwrapped data','Raises on failure'],G),'Source uses wrapper for master and raw XML-RPC for node.')
panel('bus-row','An illustrative publisher bus row',332,
 ''.join(rect(x,92,w-4,65,'#fff',L,5)+txt(x+w/2,119,f'[{i}]',16,M,600,'middle')+txt(x+w/2,143,v,16,I,700,'middle') for i,(x,w,v) in enumerate([(25,70,'2'),(95,220,'/kibo_rpc_judge'),(315,95,'o'),(410,130,'TCPROS'),(540,165,'/gs/data'),(705,170,'True')]))+
 ''.join(txt(x+w/2,188,t,16,I,600,'middle') for x,w,t in [(25,70,'ID'),(95,220,'Peer'),(315,95,'Dir.'),(410,130,'Transport'),(540,165,'Topic'),(705,170,'Connected')])+
 label(450,252,'Verify peer identity, outgoing direction, topic, connected state',G),'Fixture schema. Real node API representation can vary; match verified implementation.')
chain('bus-filter','Defensive filter for the six-field teaching schema',[
 ('Shape',['6 fields'],B),('Identity',['Expected judge'],B),('Topic',['/gs/data'],O),('Direction',['o or b'],O),('Status',['True'],G)],'Unknown schema/identity must stay unconfirmed rather than be treated as positive.')
tab('bus-counterexamples','Why matching only topic and name is not enough',['Peer','Direction','Connected','Strict evidence'],[['/judge','o','True','PASS'],['/judge','i','True','FAIL'],['/judge','o','False','FAIL'],['/recorder','o','True','Not judge']],[260,160,170,258],'Assume /gs/data for all rows; six-field fixture, not universal ROS row parsing.')
panel('adaptive-flow','Gate evaluates readiness before timeout',480,
 node(315,70,270,64,'Poll current evidence','Check abort first',B)+line(450,134,450,169,M,2,True)+node(315,169,270,65,'Ready?','If true, return',G)+line(585,203,641,203,G,3,True)+node(642,168,223,68,'Return ready','No timeout',G)+line(450,234,450,267,M,2,True)+node(315,267,270,65,'Choose limit','Seen: 45, absent: 5',O)+line(450,332,450,365,M,2,True)+node(315,365,270,56,'Elapsed ≥ limit?','Yes: warn / unconfirmed',R)+path('M315 393 L150 393 L150 102 L315 102',B,2,True)+label(100,265,'No: poll',B),'Deadline always measured from gate-entry t0; no reset on registration.')
panel('adaptive-deadline','Registration at 4 s extends deadline to 45 s',365,
 line(92,277,835,277,M,2,True)+line(92,90,92,277,M,2)+line(92,250,158,250,O,4)+line(158,250,158,106,O,4)+line(158,106,835,106,G,4)+line(422,277,422,106,B,2,dash=True)+circ(422,106,6,B,B)+label(422,85,'Connect: 20 s',B)+label(72,254,'5 s',O)+label(65,110,'45 s',G)+label(158,301,'4 s',O)+label(422,301,'20 s',B)+label(835,301,'45 s',M)+txt(105,69,'Deadline from gate entry',15,M,600),'Illustration: first observed registration before 5 s, connection observed at 20 s.')
pair('exception-vs-code','Two failure paths have different deadlines',('Bus status non-success',['Judge was seen','ready=False','Limit remains 45 s'],O),('Thrown query exception',['Wrapper sets seen=False','At t=10: 10 ≥ 5','Immediate unconfirmed return'],R),'Source policy can shorten wait on a transient exception.')
tab('wait-cases','Adaptive policy uses current evidence',['Condition','Seen','Ready','Limit'],[['No registration','False','False','5 s'],['Registered, no link','True','False','45 s'],['Connected','True','True','Return'],['Bus non-success','True','False','45 s'],['Exception','False','False','5 s']],[340,160,160,192],'Hard stop or explicit abort is separate.')
pair('decision-options','Inspect failed evidence without pretending it is success',('Abort',['No permitted attempt','No score opportunity','May be safest'],O),('Permitted attempt',['Only under rule contract','Unknown delivery risk','Require start validity'],B),'A best-effort return is not permission to move before a required start.')
pair('bounded-vs-blocked','Sim-time deadline is not a wall watchdog',('Nominal 45 s',['Polls return promptly','ROS clock advances','Elapsed can reach limit'],G),('Blocked or paused',['RPC call hangs','Simulation clock stalls','Loop may not reach check'],R),'Separate monotonic wall limit and per-call timeouts are needed for hard bounds.')
chain('race-after-check','Time-of-check to time-of-use gap',[
 ('Check',['Connected'],G),('Plan',['Time passes'],O),('Disconnect',['Possible'],R),('Send',['No receipt?'],R)],'Recheck near send and use supported application acknowledgment where available.')
panel('probe-vs-gate','Observer begins before the start signal',327,
 line(95,134,834,134,B,4,True)+label(95,111,'Launch',B)+label(276,111,'Probe polls',B)+line(405,72,405,266,O,2,dash=True)+label(405,60,'Start signal',O)+line(405,220,834,220,G,4,True)+label(520,197,'Prerequisites',G)+label(750,197,'Gate polls',G)+label(98,270,'Negative offsets',B)+label(700,270,'Positive offsets',G),'Observer records; actor decides. Gate starts after main-flow prerequisites.')
panel('first-occurrence','First observation recorded once per label',308,
 ''.join(rect(28+i*168,89,151,65,'#e8f2fa' if i==0 else '#fff',B if i==0 else L,6)+label(103+i*168,116,f'Poll {i+1}',B)+txt(103+i*168,140,'Seen',16,G,600,'middle') for i in range(5))+line(103,155,103,208,G,3,True)+node(20,209,355,60,'Mark first occurrence','Store label, ROS and wall',G)+label(650,238,'No duplicate labels',M),'A later drop/reconnect is not described by a first-seen-only timeline.')
trio('probe-diagnostics','Make slow startup distinguishable from failed observation',[
 ('Poll count',['How often checked'],B),('Error count',['How often failed'],R),('Never seen',['Evidence absent','Not proof of absence'],O)],'Record first/last check detail and both clocks, without accessing hidden state.')
panel('clock-compression','Before simulated clock arrives, wall time still advances',345,
 line(130,121,828,121,M,2,True)+line(130,242,828,242,M,2,True)+txt(32,127,'Wall',18,B,700)+txt(32,248,'ROS',18,O,700)+''.join(circ(x,121,7,B,B)+label(x,100,str(i)+' s',B) for i,x in enumerate((160,340,520,700)))+circ(160,242,8,O,O)+label(160,218,'t=0 ×3',O)+circ(700,242,8,G,G)+label(700,218,'Clock started',G)+line(160,128,160,234,M,1,dash=True)+line(340,128,160,234,M,1,dash=True)+line(520,128,160,234,M,1,dash=True)+line(700,128,700,234,M,1,dash=True),'Illustrative timestamps, not W1 trace. Use monotonic wall durations for watchdogs.')
plot('rtf-graph','At RTF 0.36 the simulator advances slowly',[('RTF 1.0',[(0,0),(125,125)],M),('RTF 0.36',[(0,0),(125,45)],B)],125,125,[0,25,50,75,100,125],[0,25,45,75,100,125],'Wall time (s)','Sim time (s)','125 wall s → 45 simulated s at constant RTF 0.36.',[(125,45,G)])
bars('wall-budget','Nominal wait cost at RTF 0.36',[('5 sim seconds',5/.36,'13.89 s',O),('45 sim seconds',45/.36,'125 s',B),('Probe wall budget',180,'180 s',G)],'wall s',180,'The 180 s wall probe corresponds to 64.8 sim s only if RTF is constant.')
panel('poll-quantization','A transition between polls is seen later',314,
 line(90,166,830,166,M,3,True)+''.join(line(120+160*i,135,120+160*i,197,B,2)+label(120+160*i,230,f'{i*.2:.1f} s',B) for i in range(5))+circ(350,166,8,O,O)+label(350,110,'Connect 0.2875 s',O)+circ(440,166,8,G,G)+label(510,145,'Next poll sees it',G)+line(357,122,432,122,O,3,True)+label(450,272,'Detection lag ≈ 0.1125 s',I),'Ideal instantaneous same-clock polls; actual scheduling/RPC can add delay.')
panel('clock-restart','Separate startup from the modeled mission clock',325,
 line(90,144,820,144,M,2,True)+rect(90,116,300,56,'#f6e5cb',O,4)+rect(390,116,430,56,'#e6f1fc',B,4)+label(240,150,'Prerequisites / plan',O)+label(605,150,'Measured mission',B)+line(390,86,390,222,G,3,dash=True)+label(390,76,'Supported start event',G)+label(90,207,'Signal',O)+label(390,247,'Local timer near call',G)+label(810,207,'Finish',B),'Local t0 does not set the judge clock. Official timing/rules govern permitted movement.')
measurebar('startup-cost-bars','Old 300 s timer: preflight time consumes budget',[('12 s setup',12,'4%',O),('45 s wait',45,'15%',R),('Budget',300,'100%',B)],300,'Under source-reported later timer these setup tasks happen before start, but still cost wall time.')
panel('clock-offset','Two durations at the same comparison instant',322,
 rect(65,95,770,55,'#e4eefb',B,6)+rect(65,190,759.4,55,'#e6f2e8',G,6)+label(450,128,'Local timer: 225.4 s',B)+label(445,223,'Judge timer: 222.3 s',G)+line(824.4,168,835,168,O,3,True)+label(740,167,'3.1 s lead',O),'If same comparison time/rate, local origin was earlier. Bars share zero origin for duration comparison.')
measurebar('hard-stops','Nominal judge timeline at local hard stops',[('Local hard stop 285',281.9,'281.9 s',B),('Goal hard stop 294',290.9,'290.9 s',O),('Judge deadline',300,'300 s',R)],300,'Assumes 3.1 s local lead, same rate, no jumps; other motion/hold/finish time still required.')
panel('startup-order','Order the main flow; probe runs independently',470,
 node(25,80,265,65,'Start signal','Provisional clock',B)+line(290,112,315,112,M,2,True)+node(315,80,265,65,'Control server','Wait ≤10 s',O)+line(580,112,605,112,M,2,True)+node(605,80,270,65,'Report server','Wait ≤10 s',O)+line(740,145,740,174,M,2,True)+node(605,174,270,65,'Get course','Service',B)+line(605,207,580,207,M,2,True)+node(315,174,265,65,'Judge gate','45/5 nominal',G)+line(315,207,290,207,M,2,True)+node(25,174,265,65,'Plan route','t_start=0',B)+line(157,239,157,270,M,2,True)+node(25,270,265,65,'Local timer','Reset near call',B)+line(290,302,315,302,M,2,True)+node(315,270,265,65,'Start service','Verify protocol',G)+line(580,302,605,302,M,2,True)+node(605,270,270,65,'Permitted motion','Only valid start',G)+rect(25,374,850,45,'#e8f2fa',B,5)+label(450,403,'Probe runs concurrently from launch',B),'Source-described sequence; nominal waits do not bound unshown service/planning duration.')
panel('critical-path','Parallel readiness can overlap serial prerequisites',342,
 rect(80,96,719,46,'#e8f2fa',B,4)+label(440,124,'Judge may connect independently',B)+''.join(rect(x,185,w-3,62,c,c,4)+txt(x+w/2,213,t,16,'white',700,'middle')+txt(x+w/2,235,s,14,'white',400,'middle') for x,w,c,t,s in [(80,192,B,'Control','4 s'),(272,192,O,'Report','4 s'),(464,96,G,'Course','2 s'),(560,48,B,'Gate','.8 s'),(608,48,M,'Plan','.2 s'),(656,144,G,'Service','3 s')])+label(450,287,'Example total = 14 s',I),'Widths are schematic for short stages. Independent judge readiness may overlap multiple stages.')
chain('cleanup-flow','Cleanup intent on exceptional exits',[
 ('Release fan',['If active'],B),('Cancel move',['Stop control'],O),('Start state',['Verify remote state'],G),('Finish',['Supported protocol'],B)],'Protect independent cleanup steps; do not fake or duplicate control events.')
panel('fake-world','Synthetic world separates registration and link',340,
 card(23,79,414,160,'Fake master',['Judge: listed throughout','Recorder: listed','No real ROS'],B)+card(463,79,414,160,'Fake publisher',['Recorder always connected','Judge appears at t_conn','Toy start marked lost if too early'],G)+label(450,283,'Absolute connect_at = start signal + judge_delay',I),'Used to reproduce timing deterministically, not the real scoring system.')
tab('race-test-matrix','Synthetic delay sweep, registration present at entry',['Delay (s)','Gate return (s)','Evidence','Toy event'],[['0','0','Ready','Delivered'],['3.7','3.8','Ready','Delivered'],['10','10','Ready','Delivered'],['30','30','Ready','Delivered'],['60','45','Timeout','Lost']],[195,226,215,212],'Ideal 0.2 s polls, immediate send, no prerequisites. Source-reported actual run outcomes are separate.')
pair('counterexample-tests','45-second gap rule alone is false',('Late registration',['Register at 6 s','Connect at 7 s','Already returned at 5 s'],R),('Late connection',['Register at 4 s','Connect at 48 s','Total deadline 45 s'],R),'Even with a small registration-to-connection gap, total gate policy may time out.')
panel('latch-vs-event','Replay semantics can change the toy result',326,
 node(30,84,230,65,'Send at t=0','No subscriber',B)+line(260,116,348,116,M,3,True)+node(349,84,245,65,'Unlatched','Event not retained',R)+line(594,116,642,116,R,3,True)+node(643,84,230,65,'Connect at t=2','No earlier event',R)+node(30,195,230,65,'Send at t=0','No subscriber',B)+line(260,227,348,227,M,3,True)+node(349,195,245,65,'Latched','Store latest item',G)+line(594,227,642,227,G,3,True)+node(643,195,230,65,'Connect at t=2','Replay latest item',G),'Toy channel only; latching is not historical event storage and may replay stale control events.')
chain('score-formula','Illustrative score math for a valid run',[
 ('Base points',['B'],B),('Time left',['300 − T'],O),('Multiplier',['1 + (300−T)/300'],G),('Score',['B × multiplier'],G)],'Formula from source; verify actual rules/grade for each run.')
tab('performance-comparison','Reported Very hard performance, identical assumed base',['Run','Time (s)','Points'],[['W13 v5.0','157.54','221.23'],['KSR','147.60','226.20'],['Difference','9.94','4.97']],[300,280,268],'Assumed base 150 and 300 s formula. Arithmetic consistency does not identify cause.')
bars('gap-comparison','10 points is less than half of either earlier gap',[('Gap against 197.7',28.5,'28.5 pt',B),('Reported v2.6 gap',38.06,'38.06 pt',B),('Comparison amount',10,'10 pt',O)],'pt',40,'10/28.5=35.1%; 10/38.06=26.3%. Reported residual v5.0 gap is 4.97 pt.')
pair('rules-boundary','Performance engineering must preserve permitted timing',('Valid improvement',['Route and control','Supported readiness','Account for scored time'],G),('Not permission',['A missing enforcement check','A score correlation','A hidden simulator detail'],R),'Seek organizer clarification; announce as required before permitted movement.')
panel('next-profile','Next: accelerate, coast, brake',366,
 line(100,270,820,270,M,2,True)+line(100,270,100,88,M,2,True)+line(100,270,290,101,B,4)+line(290,101,620,101,B,4)+line(620,101,810,270,B,4)+line(100,270,455,135,O,3,dash=True)+line(455,135,810,270,O,3,dash=True)+txt(100,69,'Speed',15,M,600)+txt(823,290,'Time',15,M,600,'end')+label(455,92,'Speed cap',B)+label(455,185,'Triangular regime',O)+label(455,318,'Switch: distance = v_max²/a',I),'Schematic regimes, not same-distance/time traces. Derive the switch in Module 5.1.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs.')
