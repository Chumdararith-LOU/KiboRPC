"""Independent educational model, not ib2sim or official recordings."""
import math,random,argparse,json
MASS=3.216
BASE=(.0022,.0021,.0021)
CAPS=(.181,.122,.0996,.071)
# Rounded sample bins derived ONLY from nine supplied plateau summaries.
# Half-open intervals. Not raw data; baseline on other axes is assumed.
PULSES=[(27,3,1,.019796),(32,5,0,-.039497),(68,5,0,.044100),
        (97,2,0,-.033503),(143,3,2,-.018620),(148,2,1,-.040817),
        (176,1,2,.042316),(240,1,2,-.033516),(275,2,2,-.018620)]
def force(g,mass=MASS,scale=1.):
    x,y,z=g
    return (-y*mass*scale,-x*mass*scale,-z*mass*scale)
def replay_bin(t):
    g=list(BASE)
    for s,d,k,v in PULSES:
        if s<=t<s+d:g[k]=v
    return g
def excursion(f,c,h,mass=MASS,limit=.95):
    oppose=min(f,c*limit);net=max(0.,f-oppose);a=net/mass
    return net,a,a*h,.5*a*h*h
def braking(v,a):
    return (0.,0.) if v==0 else (math.inf,math.inf) if a==0 else (v/a,v*v/(2*a))
def diagnostics(rows,baseline=BASE,threshold=.01):
    """Per-axis activity relative to assumed baseline, plus union segments.
    Counts samples not elapsed durations; only interpretable as occupancy at
    equal sampling intervals. Treat each original run separately."""
    states=[tuple(abs(float(r[k+1])-baseline[k])>threshold for k in range(3)) for r in rows]
    active=[any(s) for s in states]
    starts=sum(val and (i==0 or not active[i-1]) for i,val in enumerate(active))
    axis_starts=[sum(s[k] and (i==0 or not states[i-1][k]) for i,s in enumerate(states)) for k in range(3)]
    return {'samples':len(rows),'active_samples':sum(active),'union_segments':starts,'axis_segments':axis_starts,
            'occupancy':sum(active)/len(rows) if rows else 0.}
def verify():
    rng=random.Random(334)
    assert abs(force((-.039497,.0021,.0021))[1]-.127022352)<1e-12
    assert abs(excursion(.14,.0996,16)[3]-1.8061691542288563)<1e-10
    assert abs(excursion(.14,.071,16)[3]-2.887562189054727)<1e-10
    assert force(replay_bin(176))[2]<0
    rows=[[i,*replay_bin(i)] for i in range(300)]
    assert diagnostics(rows)['union_segments']==9
    assert diagnostics(rows)['active_samples']==24
    for _ in range(1000):
        g=[rng.uniform(-.05,.05) for _ in range(3)]
        m=rng.uniform(.1,10);sc=rng.uniform(0,6);f=force(g,m,sc)
        assert math.isclose(math.hypot(*f),math.hypot(*g)*m*sc,abs_tol=1e-11)
        a=force(g,m,1)
        assert all(math.isclose(x*sc,y,abs_tol=1e-11) for x,y in zip(a,f))
        F,C,T=[rng.uniform(0,.2),rng.uniform(0,.3),rng.uniform(0,20)]
        _,acc,v,d=excursion(F,C,T,m)
        assert 0<=d<=.5*F/m*T*T+1e-10
        assert math.isclose(d,.5*v*T,abs_tol=1e-10)
    print('PASS: 1,000 seeded norm, scaling, excursion identities + deterministic cases.')
def main():
    p=argparse.ArgumentParser();p.add_argument('--recording',help='Optional authorized local JSON; expects list of runs with series or object with runs list.');args=p.parse_args()
    verify()
    print('TEACHING PLATEAU SUMMARY ONLY; bin-aligned timing and nonpulse baseline assumed, NOT raw web_gravity.json.')
    for t in [30,33,70,176]:
        g=replay_bin(t);f=force(g);print(t,'g=',g,'force mN=',[round(1000*x,4) for x in f],'6x mN=',[round(6000*x,4) for x in f])
    print('Illustrative 300 equal bins:',diagnostics([[i,*replay_bin(i)] for i in range(300)]))
    for c in CAPS:print('Capacity',c,'net, a, v, d:',excursion(.14,c,16))
    net,a,v,d=excursion(.14,.0996,16);bt,bd=braking(v,.95*.0996/MASS)
    print('Y pulse + ideal brake',d,bt,bd,d+bd)
    print('Drag at .25 m/s (N):',.027*(.25/1.1)**2)
    print('Wall seconds incl 12 sim-s startup:',312/.5,312/.36)
    if args.recording:
        data=json.load(open(args.recording,encoding='utf-8'))
        runs=data['runs'] if isinstance(data,dict) else data
        if not isinstance(runs,list): raise ValueError('Expected runs list; adapt schema to verified actual source.')
        for i,run in enumerate(runs):
            rows=run['series'];assert all(len(r)==4 for r in rows)
            gaps=[b[0]-a[0] for a,b in zip(rows,rows[1:])]
            print('Run',i,'sample-based threshold diagnostics',diagnostics(rows),
                  'spacing min/max', (min(gaps),max(gaps)) if gaps else None)
        print('These are threshold segments with assumed baseline; inspect each recording before treating as pulse catalogue.')
if __name__=='__main__':main()
