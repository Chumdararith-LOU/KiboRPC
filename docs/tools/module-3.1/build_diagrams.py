"""Generate the supplemental pedagogical SVGs. No external assets are required."""
from pathlib import Path
from html import escape
import math
D=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-3.1'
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
 return rect(x,y,w,h,'#fff',c,9)+txt(x+w/2,y+27,title,18,c,700,'middle')+(txt(x+w/2,y+50,sub,14,I,400,'middle') if sub else '')
def horiz(name,title,a,b,c,caption):
 panel(name,title,258,node(35,90,225,90,*a)+node(340,90,225,90,*b)+node(645,90,220,90,*c)+line(260,135,336,135,M,3,True)+line(565,135,641,135,M,3,True),caption)
def timeaxis(x,y,x2,ticks,scale,unit):
 b=line(x,y,x2,y,M,2,True)
 for v,l in ticks:
  xx=x+scale*v;b+=line(xx,y-4,xx,y+8,M,2)+txt(xx,y+28,l,14,M,600,'middle')
 return b+txt(x2,y+47,unit,14,M,600,'end')
# 01
panel('ros-team','Separate programs cooperate through ROS',390,
 node(32,82,250,95,'Navigation','Estimate pose',G)+node(32,222,250,95,'Mission logic','Plan next checkpoint',B)+node(345,152,210,92,'ROS interfaces','Typed exchanges',O)+node(618,82,250,95,'Fan controller','Translate wrench to duty',B)+node(618,222,250,95,'Judge','Evaluate reports',G)+
 line(282,129,342,180,G,3,True)+line(282,269,342,211,B,3,True)+line(555,180,615,129,B,3,True)+line(555,211,615,269,G,3,True),
 'Conceptual responsibilities; the ROS master does not relay topic payloads.')
panel('four-patterns','Pick the pattern that fits the job',365,
 card(25,74,415,125,'Topic · radio',['Publish continuously','Listeners receive new samples'],B)+card(462,74,414,125,'Service · phone',['Request and wait','One reply'],O)+card(25,214,415,110,'Action · taxi',['Goal, progress, result, cancel'],G)+card(462,214,414,110,'Parameter · noticeboard',['Read or update current value'],B),
 'The fourth item is shared configuration, not a streaming transport.')
panel('topic-broadcast','A connected subscriber gets new messages',318,
 node(28,110,210,95,'Publisher','Radio station',B)+node(345,110,210,95,'Named topic','/gs/data',O)+node(655,65,215,68,'Subscriber A','Connected',G)+node(655,162,215,68,'Subscriber B','Connected',G)+line(238,157,340,157,B,4,True)+line(555,144,650,100,G,3,True)+line(555,176,650,196,G,3,True),
 'Arrows represent data flow, not a central topic relay.')
panel('event-vs-stream','A lost sample is not the same as a lost event',337,
 txt(30,92,'Navigation stream',18,B,700)+timeaxis(206,150,850,[(0,'0'),(1,'1'),(2,'2'),(3,'3'),(4,'4')],145,'sample index')+
 ''.join(circ(206+145*i,122,12,'#dce9fb' if i!=2 else '#fff',B if i!=2 else R) for i in range(5))+txt(496,105,'missed',14,R,600,'middle')+
 txt(30,229,'Mission Start',18,R,700)+line(206,260,850,260,M,2,True)+circ(206,260,13,'#fff',R)+txt(206,302,'lost',15,R,700,'middle')+txt(550,248,'No replacement event',18,R,600,'middle'),
 'Streaming data has another opportunity; a one-time unlatched event may not.')
panel('latching','Late subscriber: unlatched versus latched',334,
 card(24,73,415,220,'Unlatched publisher',['1. Publish “Start”','2. Subscriber connects later','3. Nothing is replayed'],R)+card(461,73,415,220,'Latched publisher',['1. Publish “State = ready”','2. Subscriber connects later','3. Last state is sent'],G),
 'Latching keeps only the last message per active latched publisher.')
panel('service-flow','Service: request → wait → reply',296,
 node(35,100,225,95,'Client','Ask for checkpoints',B)+node(640,100,225,95,'Server','Build response',G)+line(260,122,638,122,B,3,True)+txt(450,109,'Request',17,B,600,'middle')+
 line(640,173,262,173,G,3,True)+txt(450,201,'Reply',17,G,600,'middle'),
 'The calling thread waits for the answer; availability wait is a different operation.')
panel('action-five-topics','Actionlib uses five named topic channels',425,
 rect(35,76,210,285,'#fff',B,9)+txt(140,211,'Client',20,B,700,'middle')+txt(140,237,'Goal owner',15,I,400,'middle')+rect(655,76,210,285,'#fff',G,9)+txt(760,211,'Server',20,G,700,'middle')+txt(760,237,'Execute job',15,I,400,'middle')+
 ''.join(line(245 if k<2 else 655,105+k*55,655 if k<2 else 245,105+k*55,B if k<2 else G,3,True)+txt(450,97+k*55,t,17,B if k<2 else G,700,'middle') for k,t in enumerate(['goal','cancel','status','feedback','result'])),
 'Each action groups these topics under its namespace.')
panel('overlap-timeline','One-second verdict: block or keep controlling?',354,
 txt(30,105,'Service on control thread',19,R,700)+rect(265,124,580,45,'#f6d9d7',R,4)+txt(555,152,'Waiting: no fresh loop commands',18,R,600,'middle')+
 txt(30,213,'Action + polling',19,G,700)+rect(265,224,580,45,'#e7f2e9',G,4)+''.join(line(267+i*11.5,226,267+i*11.5,267,B,1.7) for i in range(50))+txt(555,292,'50 nominal control-cycle opportunities',17,G,600,'middle')+
 txt(265,196,'0 s',14,M,600)+txt(845,196,'1 s',14,M,600,'end'),
 'Same time basis; ticks are opportunities, not a measured scheduler trace.')
chain('cancel-ack','Cancellation is a request, not a completed stop',
 [('Request',['cancel_goal()'],R),('Wait',['Terminal state'],O),('Verify',['Safe handoff'],G),('New goal',['Send job'],B)],
 'Server policies and actuator behavior determine when handoff is safe.')
panel('parameter-board','Parameter server: one current value',287,
 node(30,85,220,92,'Our node','set_param',B)+node(329,75,242,116,'Noticeboard','/ib2_user/ready = True',O)+node(650,85,220,92,'Platform','get_param',G)+line(250,131,325,131,B,3,True)+line(571,131,646,131,G,3,True)+txt(450,233,'A current flag, not a history of events',18,I,600,'middle'),
 'Reading and writing configuration requires the parameter server.')
panel('master-direct','Directory access and payload are different',324,
 node(320,74,260,80,'ROS master','Registered addresses',O)+node(40,202,245,76,'Publisher','API node',B)+node(615,202,245,76,'Subscriber','Judge',G)+line(285,225,615,225,B,4,True)+txt(450,215,'TCPROS payload',18,B,700,'middle')+line(158,202,362,155,M,2,True,True)+line(738,202,540,155,M,2,True,True)+txt(220,145,'register',15,M,600)+txt(688,145,'discover',15,M,600,'end'),
 'Dashed lines are discovery/API traffic; solid line is direct data.')
panel('connection-lifecycle','TCPROS: registration, negotiation, data',460,
 txt(190,77,'Publisher',18,B,700,'middle')+txt(450,77,'Master',18,O,700,'middle')+txt(710,77,'Subscriber',18,G,700,'middle')+
 ''.join(line(x,90,x,420,L,2,False,True) for x in [190,450,710])+
 line(190,112,450,112,B,2,True)+txt(320,104,'registerPublisher',14,B,600,'middle')+
 line(710,171,450,171,G,2,True)+txt(580,163,'registerSubscriber',14,G,600,'middle')+
 line(450,227,710,227,O,2,True)+txt(580,219,'Publisher URI(s)',14,O,600,'middle')+
 line(710,282,190,282,G,2,True)+txt(450,274,'requestTopic',15,G,600,'middle')+
 line(190,337,710,337,B,2,True)+txt(450,329,'Negotiate, connect and exchange headers',15,B,600,'middle')+
 line(190,394,710,394,B,4,True)+txt(450,386,'Direct message data',16,B,700,'middle'),
 'One typical ordering; updates can also be sent to an already registered subscriber.')
pair('registered-connected','Same registered judge; different network state',
 ('Registered only',['Master lists the judge','Transport not established','Not ready to receive'],R),
 ('Registered + connected',['Master lists the judge','Live transport reported','Ready at inspection time'],G),
 'Transport readiness is not application-level acknowledgement.')
panel('e6-timeline','E6: a 3.660-second connection gap',294,
 line(110,161,790,161,M,3,True)+circ(110,161,12,'#fff',R)+circ(790,161,12,G,G)+
 txt(110,103,'16:11:18.996',19,R,700,'middle')+txt(110,129,'Start sent',16,R,700,'middle')+
 txt(790,103,'16:11:22.656',19,G,700,'middle')+txt(790,129,'Judge connects',16,G,700,'middle')+
 line(123,186,777,186,R,3,False,True)+txt(450,223,'3.660 seconds — no replay of start',22,R,700,'middle'),
 'Timeline from supplied E6 account; not a reconstructed network capture.')
panel('e6-outcome','Excellent motion cannot repair a missing start event',275,
 card(25,77,415,145,'Physical mission',['9 of 12 checkpoints at Lv3','Goal reached at 256.3 s'],G)+card(462,77,414,145,'Judge state',['Mission start not received','Score 0; no result file'],R),
 'Source-reported E6 observations.')
chain('gate-calls','Three API operations answer two readiness questions',
 [('getSystemState',['Registered judges'],O),('lookupNode',['Publisher URI'],B),('getBusInfo',['Connected peers'],G)],
 'Inspect live transport state on the actual /gs/data publisher.')
panel('bus-row','Read the transport row by field',317,
 ''.join(rect(24+i*142,88,138,122,'#fff',L,6)+txt(93+i*142,116,str(i),20,B,700,'middle')+txt(93+i*142,151,t,14,I,600,'middle')+txt(93+i*142,181,v,13,M,500,'middle') for i,(t,v) in enumerate([('Connection ID','opaque'),('Peer ID','name / URI'),('Direction','o'),('Transport','TCPROS'),('Topic','/gs/data'),('Connected','True*')]))+
 txt(25,252,'*Connected flag may vary by implementation; additional fields may follow.',17,M,600),
 'Illustrative row, not an actual captured API response.')
panel('gate-decision','Bound the wait, then report the outcome',490,
 node(307,69,286,67,'Judge registered?','Inspect registration',O)+line(350,136,212,166,M,2,True)+line(550,136,688,166,M,2,True)+txt(259,153,'Yes',15,G,700)+txt(638,153,'No',15,R,700)+
 node(36,170,352,77,'45 s budget','Judge registered',G)+node(512,170,352,77,'5 s fallback','No visible judge / failed check',O)+
 line(212,247,371,275,M,2,True)+line(688,247,529,275,M,2,True)+node(307,278,286,67,'Check connection','Until budget expires',B)+
 line(350,345,212,373,G,2,True)+line(550,345,688,373,R,2,True)+node(36,376,352,74,'Connected → send','Snapshot only',G)+node(512,376,352,74,'Deadline → warn','Source fallback',R),
 'Simplified policy; exact polling, transitions and deadline handling require code verification.')
chain('one-clock','A single received event initializes judge timing',
 [('API node',['Send start'],B),('Transport',['Deliver event'],O),('Judge',['Enable mission','Start clock'],G)],
 'If the event is missed, the judge may reject subsequent checkpoint reports.')
panel('publisher-shares','50 + 200 = 250 ideal messages per second',291,
 rect(60,104,780,58,'#e6edf5',L,8)+rect(60,104,156,58,B,B,6)+rect(216,104,624,58,O,O,6)+txt(138,141,'20%',22,'#fff',700,'middle')+txt(529,141,'80%',22,'#fff',700,'middle')+
 txt(60,197,'Our 50 Hz',19,B,700)+txt(840,197,'Other 200 Hz',19,O,700,'end')+txt(450,241,'Count ratio = 1 : 4, not time ownership',20,I,700,'middle'),
 'Assumes ideal delivery and a shared time basis.')
panel('latest-consumer','Consumer phase can change which command is read',390,
 txt(28,95,'Publisher A',17,B,700)+txt(28,142,'Publisher B',17,O,700)+txt(28,211,'Read at +1 ms',17,G,700)+txt(28,277,'Read at +19 ms',17,R,700)+
 ''.join(circ(205+13*v,90,7,B,B) for v in [0,20,40])+''.join(circ(205+13*v,137,6,O,O) for v in range(2,50,5))+
 ''.join(circ(205+13*v,205,8,G,G) for v in [1,21,41])+''.join(circ(205+13*v,271,8,R,R) for v in [19,39])+
 timeaxis(205,317,860,[(i,str(i)) for i in [0,10,20,30,40,50]],13,'ms')+
 txt(824,213,'A',18,G,700)+txt(824,279,'B',18,R,700),
 'One illustrative fixed-rate consumer; sample proportions depend on phase.')
panel('queue-one','Queue capacity changes which unsent items remain',330,
 txt(28,93,'Generated',18,I,700)+''.join(rect(255+i*105,65,80,53,'#e6edf5',L,6)+txt(295+i*105,98,str(i+1),20,I,700,'middle') for i in range(5))+
 txt(28,174,'Capacity 1',18,B,700)+rect(675,140,80,53,B,B,6)+txt(715,173,'5',20,'#fff',700,'middle')+
 txt(28,256,'Capacity 3',18,G,700)+''.join(rect(465+i*105,222,80,53,G,G,6)+txt(505+i*105,255,str(i+3),20,'#fff',700,'middle') for i in range(3)),
 'Toy queue: all five items arrive before the next send. In-flight data is not shown.')
chain('w6-evidence','W6: hypothesis → record → conclusion',
 [('Hypothesis',['Rogue publisher'],O),('Probe',['Count callerid'],B),('Evidence',['Two known nodes'],G),('Interpret',['No rogue recorded'],R)],
 'Observed bag coverage matters; the third-publisher premise was not supported.')
panel('bag-header','A bag groups a message with connection metadata',324,
 card(25,75,415,204,'Payload',['topic = /ctl/wrench','time = recorded timestamp','data = WrenchStamped'],B)+card(462,75,414,204,'Connection metadata',['callerid = /krpc_user','type / connection fields','Count (topic, callerid) pairs'],G),
 'Illustrative record, not a W6 raw data entry.')
panel('two-clocks','100 simulated seconds at RTF 0.36',287,
 txt(25,99,'Simulated elapsed',18,B,700)+rect(279,75,190,34,B,B,6)+txt(480,98,'100 s',19,B,700)+
 txt(25,168,'Wall elapsed',18,O,700)+rect(279,144,528,34,O,O,6)+txt(804,136,'277.78 s',19,O,700,'end')+
 txt(450,230,'Wall / ROS ≈ 2.78',22,I,700,'middle'),
 'Assumes constant positive RTF and elapsed durations, not absolute clock stamps.')
panel('nav-lock','Read and write a coherent navigation snapshot',330,
 node(24,83,242,88,'Nav callback','Write new data',B)+node(331,83,238,88,'Lock + snapshot','Short critical section',O)+node(634,83,242,88,'Control loop','Read consistent pose',G)+
 line(266,127,328,127,B,3,True)+line(569,127,631,127,G,3,True)+card(137,203,626,79,'Avoid long blocking work under the lock',[],R),
 'Logical concurrent roles; actual rospy thread count can vary.')
panel('interface-map','Our ROS interfaces: consume and offer',385,
 card(25,70,415,132,'Consume topics',['/ib2_user/start','/sensor_fusion/navigation'],B)+card(462,70,414,132,'Consume actions',['/ctl/command','/event/checkpoint_passed'],G)+
 card(25,217,415,126,'Consume services',['get_checkpoints, mission_start','mission_finished'],O)+card(462,217,414,126,'Offer / write',['/ib2_user/stop (service)','/ib2_user/ready (parameter)'],B),
 'Interface summary from supplied user_template initialization.')
chain('watchdog','Fan-mode status watchdog',
 [('Read status',['/ctl/status'],B),('Check state',['Standby?'],O),('Re-engage',['If permitted'],R),('Bound retry',['Budget: 8'],G)],
 'Source-reported control loop checks status at 50 Hz.')
pair('fake-clock','Only the main fake loop steps the world',
 ('Main Rate.sleep()',['Advance WORLD.t by dt','50 Hz → 0.02 s / step','100 steps → 2 s'],G),
 ('Background rospy.sleep()',['Yield / real sleep','Do not advance WORLD.t','Probe cannot move the world'],B),
 'Independent model; not complete ROS replacement.')
panel('mission-graph','KiboRPC mission communication (high-level)',660,
 node(24,80,245,63,'Start topic','/ib2_user/start',G)+node(24,155,245,63,'Navigation topic','/sensor_fusion/navigation',G)+
 node(330,115,240,89,'/krpc_user','Our mission logic',B)+line(269,111,327,143,G,3,True)+line(269,187,327,177,G,3,True)+
 node(655,78,217,70,'fsm','/ctl/wrench (50 Hz)',B)+line(570,142,652,114,B,3,True)+
 node(655,168,217,70,'prop','/ctl/duty',B)+line(763,148,763,165,B,3,True)+node(655,258,217,67,'thr','Apply fan thrust',B)+line(763,238,763,255,B,3,True)+
 node(655,345,217,65,'Gazebo','Motion simulation',G)+line(763,325,763,342,G,3,True)+
 node(24,265,245,92,'ctl_only','Official control',O)+line(330,192,269,287,O,3,True)+txt(25,245,'/ctl/command (action)',14,O,600)+line(269,325,328,213,M,2,True,True)+txt(82,378,'/ctl/status → user',15,M,600)+
 node(306,344,280,124,'krpc_api_node','Services + checkpoint action',B)+line(450,204,450,341,B,3,True)+txt(466,244,'get_checkpoints',14,I)+txt(466,264,'mission_start',14,I)+txt(466,284,'mission_finished',14,I)+txt(466,304,'checkpoint_passed',14,I)+
 node(306,548,280,67,'kibo_rpc_judge','Receives Mission Start',R)+line(450,468,450,545,R,5,True)+txt(466,502,'/gs/data',16,R,700)+txt(466,524,'Unlatched topic',14,R,600),
 'Grouped service/action interfaces; not a literal rqt_graph export.')
chain('next-module','Next: follow the wrench all the way to motion',
 [('Our node',['Wrench'],B),('fsm',['Duty request'],O),('prop / thr',['Actual thrust'],G),('Gazebo',['Motion'],B)],
 'Silence is not necessarily a zero command. Verify actual controller behavior.')
print('Generated',len(list(D.glob('*.svg'))),'SVGs')
