"""Independent mathematical teaching tools. No official ROS/Gazebo execution."""
import math, random
from fan_geometry import allocate, load, saturate, wrench, B, CG, cross, FMAX
MASS=3.216
TAU=.01
def straight(force, mass, distance):
    a=force/mass
    return a, math.sqrt(2*distance/a) if a>0 else math.inf
def rotating(force,mass,omega,t):
    a=force/mass
    if omega == 0: return (.5*a*t*t,0.,a*t,0.)
    z=omega*t
    if abs(z)<1e-4:
        # stable small-angle expansions
        x=a*t*t*(.5-z*z/24+z**4/720)
        y=a*t*t*(z/6-z**3/120+z**5/5040)
    else:
        x=a*(1-math.cos(z))/omega**2
        y=a*(z-math.sin(z))/omega**2
    return x,y,a/omega*math.sin(z),a/omega*(1-math.cos(z))
def lag(initial,target,t,tau):
    return target+(initial-target)*math.exp(-t/tau)
def phases(omega,rate,nav,tau):
    return tuple(math.degrees(x) for x in (omega*nav,omega/(2*rate),math.atan(omega*tau)))
def predict(p,v,segments):
    for a,dt in segments:
        p+=v*dt+.5*a*dt*dt
        v+=a*dt
    return p,v
def trace(y,yaw_deg=90,elapsed=.02):
    raw=allocate(y)
    protected=saturate(raw)
    duty=[math.sqrt(x/FMAX) for x in protected]
    target=[FMAX*d*d for d in duty]
    w=wrench(target)
    wt=wrench([lag(0,x,elapsed,TAU) for x in target])
    a=math.radians(yaw_deg)
    acc=((math.cos(a)*w[0]-math.sin(a)*w[1])/MASS,(math.sin(a)*w[0]+math.cos(a)*w[1])/MASS,w[2]/MASS)
    return raw,duty,w,wt,acc
def near(a,b,tol=1e-11):
    return abs(a-b)<=tol
def main():
    y=(.06,0.,0.,0.,0.,.001)
    f,d,w,wt,acc=trace(y)
    print('Lab A: forces mN:',[round(x*1000,6) for x in f])
    print('duty:',[round(x,6) for x in d],'load:',load(y))
    print('CG wrench:',w,'at 20 ms:',wt,'world acceleration:',acc)
    assert near(load(y),.4535799162234132)
    assert near(w[0],.06) and near(w[4],-.00001494) and near(w[5],.00108178)
    assert near(acc[1],.06/MASS)
    a,t=straight(.05,MASS,7)
    x,yy,vx,vy=rotating(.05,MASS,.3,60)
    print(f'Lab B: acceleration = {a:.9f}, t = {t:.6f} s; exact drift x,y = {x:.8f},{yy:.8f}; mean = {a/.3*60:.8f}')
    assert near(t,30.00799893361768)
    assert near(yy,3.2391838112858755)
    print('Lab C:',math.degrees(.5),'degrees')
    print('Lab D:',.4*.181/MASS,.4*.082/MASS)
    for rate in (50,100):
        p=phases(2.5,rate,.1,.01)
        print(f'Lab E: {rate} Hz:',p,'sum=',sum(p))
    assert near(sum(phases(2.5,50,.1,.01))-sum(phases(2.5,100,.1,.01)),math.degrees(.0125))
    assert near(lag(0,1,.02,.01),1-math.exp(-2))
    p,v=predict(0,0,[(.02,.04),(-.01,.06)])
    assert near(p,.000046) and near(v,.0002)
    print('Lab F: nominal 4*(2+.5) =',4*(2+.5),'seconds')
    rng=random.Random(32)
    for _ in range(1000):
        y=tuple(rng.uniform(-k,k) for k in (.11,.11,.11,.002,.002,.002))
        f,d,w,wt,acc=trace(y,elapsed=.02)
        protected=saturate(f)
        assert all(0<=x<=1+1e-12 for x in d)
        assert all(near(FMAX*q*q,x) for q,x in zip(d,protected))
        assert all(near(x,y*(1-math.exp(-2))) for x,y in zip(wt,w))
        if max(f)<=FMAX:
            expected=wrench(f,B)
            assert all(near(a,b) for a,b in zip(expected,y))
            bias=cross(CG,y[:3])
            assert all(near(w[j+3],y[j+3]-bias[j]) for j in range(3))
        a,b,t1,t2,tau=rng.random()*.06,rng.random()*.06,rng.random()*.1,rng.random()*.1,.001+rng.random()*.1
        assert near(lag(lag(a,b,t1,tau),b,t2,tau),lag(a,b,t1+t2,tau))
    print('PASS: 1,000 seeded fan/duty/lag/CG model cases and worked-example checks.')
if __name__=='__main__':main()
