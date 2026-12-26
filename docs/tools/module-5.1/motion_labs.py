"""Independent ideal scalar motion exercises; not live ROS or flight control."""
from dataclasses import dataclass
import math,random
@dataclass(frozen=True)
class Profile:
    distance:float
    cap:float
    acceleration:float
    ta:float
    tc:float
    peak:float
    duration:float

def profile(d,v,a):
    if not all(map(math.isfinite,(d,v,a))) or d<0 or v<=0 or a<=0:
        raise ValueError('Require finite d>=0 and v,a>0')
    if d<=v*v/a:
        ta=math.sqrt(d/a);tc=0.;vp=a*ta
    else:
        ta=v/a;tc=(d-v*v/a)/v;vp=v
    return Profile(d,v,a,ta,tc,vp,2*ta+tc)

def profile_time(d,v,a):return profile(d,v,a).duration

def need(d,v,t):
    if not all(map(math.isfinite,(d,v,t))) or d<0 or v<=0 or t<0:
        raise ValueError('Require finite d,t>=0 and v>0')
    if d==0:return 0.
    if t<=d/v:return math.inf
    if 2*d/t<=v:return 4*d/t**2
    return v/(t-d/v)

def sample(p,t):
    if not math.isfinite(t):raise ValueError('Require finite t')
    t=min(max(0.,t),p.duration)
    a,ta,tc,vp=p.acceleration,p.ta,p.tc,p.peak
    if t>=p.duration:return p.distance,0.,0.
    if t<ta:return .5*a*t*t,a*t,a
    if t<ta+tc:return .5*a*ta*ta+vp*(t-ta),vp,0.
    tr=p.duration-t
    return p.distance-.5*a*tr*tr,a*tr,-a

def close(x,y,rtol=1e-9,atol=1e-10):
    assert math.isclose(x,y,rel_tol=rtol,abs_tol=atol),(x,y)

def baseline(d,angle):
    return profile_time(d,.2,.01),profile_time(math.radians(angle),.4363,.18)

def tests():
    p=profile(3,.25,.034);close(p.ta,7.352941176470588);close(p.tc,4.647058823529412)
    close(p.duration,19.352941176470587)
    assert sample(p,0)==(0.,0.,.034)
    close(sample(p,p.ta)[0],.9191176470588235);close(sample(p,p.ta)[1],.25);assert sample(p,p.ta)[2]==0
    close(sample(p,p.ta+p.tc)[0],2.0808823529411766);close(sample(p,p.ta+p.tc)[1],.25);assert sample(p,p.ta+p.tc)[2]==-.034
    assert sample(p,p.duration+30)==(3,0.,0.)
    assert math.sqrt(.034*3)>.25
    close(profile_time(1,.25,.034),10.846522890932808)
    for d,ang,expected in [(1.67,104,35.42989295104614),(2.57,75,40.48655015691881),(6.39,179,64.5344191686731)]:
        tr,ro=baseline(d,ang);close(tr+ro+3,expected)
        print(f'CP d={d} angle={ang}: {tr:.6f}+{ro:.6f}+3={tr+ro+3:.6f}')
    tr,ro=baseline(6.39,179);close(max(25,min(100,1.5*(tr+ro)+15)),100)
    tr,ro=baseline(3,167);a=need(3,.25,28.1);close(a,.015197375919757852);close(a*3.216/.6,.0814579349299021)
    close(tr+ro+3-29.7,17.04539977056791)
    close(profile_time(2,.25,.0152),profile_time(2,.30,.0152));close((.3/.25)**2,1.44)
    for a,expected in [(0.6273,3.938659447787147),(.3251,4.679580964878627),(.2224,5.389794092438715),(.2195,5.419496981608017),(.5018,4.138005567101152)]:
        assert math.sqrt(a*math.pi/2)>.5;close(profile_time(math.pi/2,.5,a),expected)
    assert profile_time(0,.25,.034)==0 and need(0,.25,0)==0
    assert sample(profile(0,.25,.034),2)==(0,0,0)
    assert math.isinf(need(3,.25,12)) and math.isinf(need(3,.25,11))
    for args in [(-1,.25,.034),(1,0,.034),(1,.25,0),(1,.25,math.inf)]:
        try:profile(*args)
        except ValueError:pass
        else:raise AssertionError(args)
    rng=random.Random(51)
    for _ in range(500):
        # Bounded range avoids catastrophic cancellation near instantaneous-ramp lower bound.
        a=10**rng.uniform(-2,1);v=10**rng.uniform(-1,1);d=10**rng.uniform(-2,1)
        p=profile(d,v,a);close(need(d,v,p.duration),a,rtol=1e-9)
        close(p.peak*p.ta+p.peak*p.tc,d)
        assert p.peak<=v*(1+1e-12) and p.tc>=0
        assert sample(p,p.duration)==(d,0,0)
        old=-1.0
        for i in range(51):
            s,sd,sdd=sample(p,p.duration*i/50)
            assert s>=old-1e-9 and -1e-9<=s<=d+1e-9 and 0<=sd<=v*(1+1e-12)
            assert abs(sdd)<=a;old=s
        star=v*v/a;exact=2*v/a;close(2*math.sqrt(star/a),star/v+v/a)
        h=star*1e-6;l=profile_time(star-h,v,a);r=profile_time(star+h,v,a)
        close((exact-l)/h,1/v,rtol=1e-6)
        close((r-exact)/h,1/v,rtol=1e-6)
        # Values at distinct points differ as predicted to first order.
        close((r-l)/(2*h),1/v,rtol=1e-6)
        assert math.isinf(need(d,v,d/v))
    print('PASS: A–G worked checks, endpoints, caps, 500 seeded forward/inverse and C1 tests, 25,500 scalar samples. Synthetic ideal model only.')
if __name__=='__main__':tests()
