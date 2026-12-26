"""Regenerate the original standalone vector illustrations. Python standard library only."""
from pathlib import Path
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]/'docs/source/_static/images/module-1.1'

def svg(name,title,w,h,desc,draw,dark):
    c=dict(bg='#1b1d21' if dark else '#fff', panel='#242a32' if dark else '#f3f6fb', text='#eef2f6' if dark else '#172334', muted='#b6c3d3' if dark else '#475569', line='#515d6c' if dark else '#cbd5e1', blue='#8bb3ff' if dark else '#2458bb', green='#78d59a' if dark else '#137c40', orange='#ffc16b' if dark else '#aa5907', red='#ff8a84' if dark else '#b83d38', ball='#dbe8fa')
    p=[]
    def rect(x,y,ww,hh,fill=None,stroke=None,rx=12,sw=1.5):
        p.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" rx="{rx}" fill="{fill or c["panel"]}" stroke="{stroke or c["line"]}" stroke-width="{sw}"/>')
    def circle(x,y,r,fill,stroke='none',sw=2):
        p.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def line(x,y,X,Y,col=None,sw=2.5,arr=False,dash=''):
        col=col or c['muted'];p.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"'+(f' marker-end="url(#m{col[1:]})"' if arr else '')+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def path(d,col,sw=3,arr=False,dash=''):
        p.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'+(f' marker-end="url(#m{col[1:]})"' if arr else '')+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def txt(x,y,s,z=20,col=None,anchor='middle',bold=False,mono=False):
        p.append(f'<text x="{x}" y="{y}" font-family="{"DejaVu Sans Mono, monospace" if mono else "DejaVu Sans, sans-serif"}" font-size="{z}" fill="{col or c["text"]}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{escape(str(s))}</text>')
    rect(1,1,w-2,h-2,c['bg'],c['line'],18)
    txt(w/2,42,title,26,bold=True)
    draw(c,rect,circle,line,path,txt)
    defs=''.join('<marker id="m'+col[1:]+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="'+col+'"/></marker>' for col in set(c.values()))
    out=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><defs>{defs}</defs>'+''.join(p)+'</svg>'
    target=ROOT/('dark' if dark else '')/(name+'.svg');target.parent.mkdir(parents=True,exist_ok=True);target.write_text(out)

def mission(c,r,ci,l,p,t):
    r(745,71,70,250,'#8794a6',rx=5)
    r(723,130,92,85,'#243041',rx=3)
    for x,y,s in [(735,141,18),(779,141,20),(735,180,24),(780,183,15)]:
        r(x,y,s,s,'#fff','none',rx=0)
    ci(420,174,67,c['ball'],c['blue'],3); r(471,154,28,40,'#36455a',rx=6)
    l(501,174,713,174,c['blue'],3,True,'8 6')
    l(420,258,745,258,c['muted'],2); l(420,248,420,268);l(745,248,745,268)
    t(582,247,'0.5 m',23,c['orange'],bold=True)
    ci(420,174,5,c['blue']);t(420,291,'Checkpoint: robot centre',18,bold=True)
    t(770,342,'Wall / AR marker',18,bold=True)
    t(85,102,'1. Arrive',19,c['green'],'start',True);t(85,140,'2. Aim camera',19,c['green'],'start',True)
    t(85,178,'3. Stabilize',19,c['green'],'start',True);t(85,216,'4. Report + hold',19,c['green'],'start',True)
    t(450,384,'Schematic, not to scale; the goal has special geometry.',17,c['muted'])
def funnel(c,r,ci,l,p,t):
    items=[('Local Docker / Gazebo','Unlimited development and debugging'),('JAXA web simulator','Limited tickets; confirmation under disturbances'),('Preliminary round','10 official simulator runs'),('ISS final (if selected)','Program flies the real Int-Ball2')]
    for i,(a,b) in enumerate(items):
        ww=740-i*110;x=(900-ww)/2;y=66+97*i
        r(x,y,ww,76,c['panel'],c['blue'] if i==1 else c['line'])
        t(450,y+29,a,22,bold=True);t(450,y+54,b,18,c['muted'])
        if i<3:l(450,y+77,450,y+94,c['muted'],2.5,True)
    t(450,469,'Practice environments support the competition funnel.',17,c['muted'])
def area(c,r,ci,l,p,t):
    x0,y0=95,105;w,h=725,179
    r(x0,y0,w,h,c['panel'],c['line'],rx=4)
    for j in range(1,7):
        xx=x0+w*j/7;l(xx,y0,xx,y0+h,c['line'],1,dash='3 5')
    pts=[(130,211),(260,148),(205,242),(345,225),(290,127),(405,246),(487,202),(414,146),(606,128),(592,246),(690,165),(775,243)]
    for i,(x,y) in enumerate(pts):
        ci(x,y,7,c['green'] if i==11 else c['blue']);t(x,y-13,'Goal' if i==11 else 'CP'+str(i+1),14,c['green'] if i==11 else c['text'],bold=i==11)
    ci(98,281,9,c['orange']);t(111,311,'Dock',15,c['orange'],'start',True)
    l(95,296,833,296,c['muted'],2,True);t(95,333,'0.2 m',16);t(820,333,'7.0 m',16)
    l(79,284,79,92,c['muted'],2,True);t(67,111,'1.68',15,c['muted'],'end');t(67,286,'0',15,c['muted'],'end')
    t(873,300,'x',17,c['muted']);t(78,78,'z (m)',17,c['muted'])
    t(450,371,'y bounds: −0.80 to +0.85 m; checkpoint locations illustrative.',17,c['muted'])
def levers(c,r,ci,l,p,t):
    for i,(head,val,note,col) in enumerate([('Accuracy','10 × N','Counted Lv3 checkpoints',c['blue']),('Completion','+30 × G','All passed + goal validated',c['green']),('Speed','× M','M = 2 − T/300',c['orange'])]):
        x=42+i*282;r(x,83,254,127,c['panel'],col,10,2)
        t(x+127,115,head,19,col,bold=True);t(x+127,152,val,31,bold=True);t(x+127,185,note,14,c['muted'])
    t(450,240,'Score = (10 × N + 30 × G) × (2 − T/300)',23,bold=True)
    r(80,267,740,65,c['panel'],c['line'])
    t(450,291,'Reliability protects every lever',20,c['green'],bold=True)
    t(450,316,'Prevent missed events, drift, collisions and failed reports.',17,c['muted'])
def score(c,r,ci,l,p,t):
    x0,y0=83,335; W,H=650,245
    for val in range(0,301,50):
        yy=y0-val/300*H;l(x0,yy,x0+W,yy,c['line'],1);t(x0-12,yy+6,val,15,c['muted'],'end')
    for tt in range(0,301,60):
        xx=x0+tt/300*W;t(xx,y0+27,tt,15,c['muted'])
    l(x0,y0,x0+W+12,y0,c['muted']);l(x0,y0,x0,76,c['muted'])
    for B,col,name in [(110,c['blue'],'Normal'),(130,c['orange'],'Hard'),(150,c['green'],'Very hard')]:
        y1=y0-2*B/300*H;y2=y0-B/300*H;l(x0,y1,x0+W,y2,col,4);t(x0+W+12,y2+6,f'{B}',15,col,'start',True)
    for i,(label,col) in enumerate([('Normal',c['blue']),('Hard',c['orange']),('Very hard',c['green'])]):
        xx=105+i*230;l(xx,68,xx+39,68,col,4);t(xx+48,74,label,16,c['text'],'start')
    t(408,392,'Finishing time (seconds)',18);t(83,62,'Points',14,c['muted'],'end')
def budget(c,r,ci,l,p,t):
    for i,(name,seconds,sc) in enumerate([('Normal',158.16,162.01),('Hard',200.81,172.98),('Very hard',223.72,188.14)]):
        y=105+i*93;t(40,y+18,name,19,bold=True,anchor='start');r(175,y,505,32,c['panel'],c['line'],5)
        r(175,y,505*seconds/300,32,c['blue'],'none',5);t(187,y+23,f'{seconds:.2f} s',17,'#fff' if c['bg']=='#fff' else '#172334','start',True)
        t(695,y+23,f'{sc:.2f} pt',19,c['green'],'start',True)
        t(175,y+53,f'{100*seconds/300:.1f}% spent · {300-seconds:.2f} s unused',15,c['muted'],'start')
    t(450,398,'All three runs: every checkpoint passed at Lv3.',18,c['muted'])
def ros(c,r,ci,l,p,t):
    r(260,76,380,80,c['panel'],c['blue']);t(450,107,'krpc_user',24,bold=True,mono=True);t(450,134,'Mission orchestration',18,c['muted'])
    r(30,211,256,80,c['panel'],c['line']);t(158,240,'Navigation topic',19,bold=True);t(158,267,'Pose + velocity',17,c['muted'])
    r(322,211,256,80,c['panel'],c['line']);t(450,240,'Autopilot action',19,bold=True);t(450,267,'/ctl/command',17,c['muted'],mono=True)
    r(614,211,256,80,c['panel'],c['line']);t(742,240,'Direct fan topic',19,bold=True);t(742,267,'/ctl/wrench',17,c['muted'],mono=True)
    p('M158 211 V 184 H 325 V 159',c['blue'],3,True);p('M450 156 V 205',c['orange'],3,True);p('M575 156 V 184 H742 V205',c['orange'],3,True)
    r(200,338,500,81,c['panel'],c['green']);t(450,367,'Judge services / checkpoint action',19,bold=True);t(450,395,'Start → checkpoint reports → finish',17,c['muted'])
    p('M640 115 H885 V378 H705',c['green'],3,True)
    t(450,452,'One navigation input, two alternative actuation paths.',17,c['muted'])
def compare(c,r,ci,l,p,t):
    vals=[('E1 baseline (local)',25.57,c['orange']),('W0 reference (web)',123.82,c['muted']),('W2-N v1.5 (web)',126.13,c['blue']),('W12-N v2.6 (web)',162.01,c['green'])]
    for i,(label,n,col) in enumerate(vals):
        y=91+68*i;t(42,y,label,18,c['text'],'start',True);r(42,y+9,755,22,c['panel'],'none',5);r(42,y+9,755*n/180,22,col,'none',5);t(810,y+28,f'{n:.1f}',20,col,'start',True)
    t(450,385,'E1: reconstructed approximate score under older local judge rules.',16,c['muted'])
def hardware(c,r,ci,l,p,t):
    ci(215,194,91,c['ball'],c['blue'],3)
    r(278,168,41,50,'#334155',rx=7);ci(304,193,12,'#141b24',c['blue'])
    t(215,312,'Robot body (schematic)',18,c['muted'])
    for i,(label,val) in enumerate([('Mass','3.216 kg'),('Diameter','20 cm'),('Fans','8 × 0.06 N'),('Cruise limit','0.25 m/s'),('Net thrust','0.071–0.181 N')]):
        y=92+56*i;t(395,y,label,18,c['muted'],'start');t(834,y,val,22,bold=True,anchor='end');l(395,y+13,834,y+13,c['line'],1)
    t(450,396,'Values describe the project simulation model.',17,c['muted'])
figs=[('checkpoint-geometry','A checkpoint is a pose, not just a location',900,410,'A robot centre 0.5 m from a wall marker, aiming its camera and reporting only after stabilization.',mission),('competition-funnel','The practice-to-competition ladder',900,490,'Local practice, web confirmation, official preliminary runs and conditional real ISS final.',funnel),('safe-area','Kibo safe-area side view',900,400,'Illustrative x-z corridor diagram showing dock and twelve example positions including goal.',area),('score-levers','Three score levers and one reliability lever',900,355,'The base checkpoint points and completion bonus multiplied by a time factor; reliability protects those points.',levers),('score-versus-time','Perfect mission score versus finishing time',900,415,'Three linear score curves for Normal, Hard and Very hard courses, each declining as duration increases.',score),('w12-time-budget','W12: budget usage and reconstructed scores',900,423,'Normal 158.16 seconds, Hard 200.81 seconds, Very hard 223.72 seconds, each out of 300.',budget),('ros-interfaces','The robot software: eyes, hands and judge',900,475,'Mission orchestrator receives navigation, uses either stock autopilot or direct fans and communicates with the judge.',ros),('score-evolution','Score evolution: baseline to v2.6',900,405,'Comparison of E1, W0, W2-N and W12-N; E1 is approximate due to older local judge rules.',compare),('robot-specifications','Int-Ball2: modeled capabilities',900,420,'Conceptual robot with mass, size, fans, cruise speed and thrust envelope.',hardware)]
if __name__=='__main__':
    for name,title,w,h,desc,draw in figs:
        for dark in (False,True): svg(name,title,w,h,desc,draw,dark)
