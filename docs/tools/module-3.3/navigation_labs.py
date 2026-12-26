"""Reproducible educational simulation, not the official simulator."""
import math,random,statistics
BV=(-5.6,-4.3,.24);BP=(-2.1,-1.8,-.07)
def norm(v):return math.sqrt(sum(x*x for x in v))
def meanvec(rows):return tuple(statistics.mean(col) for col in zip(*rows))
def hover(bhat=0,b=norm(BV),dt=.002,duration=10):
    p=v=0.;out=[(0,p,v)]
    for i in range(1,round(duration/dt)+1):
        a=-1.44*p-2.16*(v+b-bhat)
        # Constant acceleration over short numerical step.
        p+=v*dt+.5*a*dt*dt;v+=a*dt
        if i%max(1,round(.02/dt))==0:out.append((i*dt,p,v))
    return out
def replay(v,segments,p=0):
    for a,h in segments:
        p+=v*h+.5*a*h*h;v+=a*h
    return p,v
def residual(a,tau,h,force,mass):
    return a*tau*h,a*tau*(h+tau*math.expm1(-h/tau)),force*h/mass,.5*force/mass*h*h
def simulate():
    rng=random.Random(133)
    p=[tuple(b+rng.gauss(0,.85) for b in BP) for _ in range(200)]
    v=[tuple(b+rng.gauss(0,1.5) for b in BV) for _ in range(200)]
    diffs=[tuple((x-y)/.5 for x,y in zip(p[i],p[i-10])) for i in range(10,len(p))]
    print("Stationary 200 samples; seed 133; all linear quantities in mm or mm/s")
    print("Raw velocity mean vector:",meanvec(v),"mean speed:",statistics.mean(map(norm,v)))
    print("0.5 s difference mean vector:",meanvec(diffs),"per-axis SD:",tuple(statistics.stdev(col) for col in zip(*diffs)))
    print("Difference mean speed:",statistics.mean(map(norm,diffs)),"theoretical mean norm:",math.sqrt(2)*.85/.5*math.sqrt(8/math.pi))
    print("Last 100 estimated bias:",meanvec(v[-100:]))
    for n in [10,100,200]:
        # Each trial is an independent batch for a single component.
        means=[statistics.mean(rng.gauss(0,1.5) for _ in range(n)) for _ in range(1500)]
        print("N",n,"Monte Carlo SE",statistics.stdev(means),"theoretical",1.5/math.sqrt(n))
    projected=sum(x*y for x,y in zip(meanvec(v[-100:]),BV))/norm(BV)
    # The scalar hover axis is aligned with the nominal velocity bias.
    for name,cal in [('uncalibrated',0),('exact calibration',norm(BV)),('finite sample projected onto bias axis',projected)]:
        print("PD hover:",name,"final p and v",hover(cal)[-1][1:],"expected p",-2.16/1.44*(norm(BV)-cal))
    print("Two interval example:",replay(250,[(34,.04),(-20,.06)]))
    print("Lag approximate, exact, pulse dv, dp (SI):",residual(.034,.01,.1,.14,3.216))
def verify():
    rng=random.Random(333)
    assert abs(norm(BV)-7.0645311)<1e-5
    assert abs(hover()[-1][1]+1.5*norm(BV))<.001
    assert hover(norm(BV))[-1][1]==0
    assert abs(replay(250,[(34,.04),(-20,.06)])[0]-25.0728)<1e-9
    for _ in range(1000):
        x,y,b,a,v,t,u=[rng.uniform(-100,100) for _ in range(7)]
        t,u=abs(t),abs(u)
        assert abs(((x+b)-(y+b))-(x-y))<1e-10
        p1,v1=replay(v,[(a,t),(a,u)]);p2,v2=replay(v,[(a,t+u)])
        assert math.isclose(p1,p2,abs_tol=1e-7,rel_tol=1e-10) and math.isclose(v1,v2,abs_tol=1e-8)
        r,e,_,dp=residual(abs(a),.01,t,abs(b),3.216)
        assert -1e-10<=e<=r and dp>=0
    print("PASS: 1,000 randomized cancellation/replay/lag checks + deterministic examples.")
if __name__=='__main__':verify();simulate()
