"""Independent teaching calculations, not the actual KiboRPC simulator.
Python standard library only. Run directly for Lab A, E and F results.
"""
from math import sqrt, exp, hypot
from random import Random
M=3.216
I=(.0136245,.0139967,.0130568)
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def gyro(w,i=I):
    return cross(w,tuple(x*j for x,j in zip(w,i)))
def acceleration(w,torque=(0,0,0),i=I):
    return tuple((t-g)/j for t,g,j in zip(torque,gyro(w,i),i))
def add(a,b,k=1):
    return tuple(x+k*y for x,y in zip(a,b))
def rk4(w,dt,i=I):
    a=acceleration(w,i=i)
    b=acceleration(add(w,a,dt/2),i=i)
    c=acceleration(add(w,b,dt/2),i=i)
    d=acceleration(add(w,c,dt),i=i)
    return tuple(x+dt*(aa+2*bb+2*cc+dd)/6 for x,aa,bb,cc,dd in zip(w,a,b,c,d))
def energy(w,i=I):
    return .5*sum(j*x*x for x,j in zip(w,i))
def momentum(w,i=I):
    return hypot(*(x*j for x,j in zip(w,i)))
def translate(a,dt,n,semi=True):
    p=v=0.
    for _ in range(n):
        if not semi:p+=v*dt
        v+=a*dt
        if semi:p+=v*dt
    return p,v
def lag(force,command,dt,tau):
    return command+(force-command)*exp(-dt/tau)
def noise_trials(trials=200,seed=26,dt=.002,T=3):
    rng=Random(seed)
    n=round(T/dt)
    assert abs(n*dt-T)<1e-10
    # Scalar aligned independent channels; remove nominal force.
    final=[]
    for _ in range(trials):
        dv=0.
        for _ in range(n):
            delta=sum(max(0.,.03+rng.gauss(0,.006))-.03 for _ in range(8))
            dv+=delta*dt/M
        final.append(dv)
    rms=sqrt(sum(v*v for v in final)/len(final))
    theoretical=sqrt(8)*.006/M*sqrt(dt*T)
    pulse=.14*T/M
    return rms,theoretical,pulse
def simulate_spin(w=(.5,0,.01),T=400,dt=.02):
    n=round(T/dt);dt=T/n
    start=w;E0=energy(w);L0=momentum(w);peak=hypot(w[1],w[2]);peak_E=peak_L=0.
    samples=[]
    for k in range(n+1):
        peak=max(peak,hypot(w[1],w[2]))
        peak_E=max(peak_E,abs(energy(w)-E0)/E0 if E0 else 0)
        peak_L=max(peak_L,abs(momentum(w)-L0)/L0 if L0 else 0)
        if k%max(1,n//200)==0 or k==n:samples.append((k*dt,*w))
        if k<n:w=rk4(w,dt)
    return w,peak,peak_E,peak_L,samples
if __name__=='__main__':
    a=.05/M
    print("Lab A: step, v(mm/s), semi(mm), exact(mm), explicit(mm)")
    for n in range(11):
        p,v=translate(a,.1,n)
        ep,_=translate(a,.1,n,False)
        print(f"{n:2} {1000*v:9.3f} {1000*p:9.3f} {500*a*(.1*n)**2:9.3f} {1000*ep:9.3f}")
    p,v=translate(.056,.002,10000)
    print(f"20 s / 2 ms lead: {1000*(p-.5*.056*20**2):.6f} mm")
    print("Lab B gyro, alpha:",gyro((.5,0,.3)),acceleration((.5,0,.3)))
    print("Lab E: 200 seeded trials")
    rms,theoretical,pulse=noise_trials()
    print(f"Monte Carlo RMS {1000*rms:.6f} mm/s; analytic {1000*theoretical:.6f} mm/s; pulse {1000*pulse:.6f} mm/s; analytic ratio {pulse/theoretical:.3f}")
    assert .75<rms/theoretical<1.25
    print("Lab F: filter / constant force / spin")
    f=0
    for n in range(1,26):
        f=lag(f,.03,.002,.01)
        if n in (1,2,5,10,15,25):print(f"{n:2}: {100*f/.03:.4f}%")
    for dt in [.04,.02,.01]:
        w,peak,e,l,samples=simulate_spin(dt=dt)
        print(f"RK4 dt {dt:g}: final rate {w}; peak off-X {peak:.6f}; max relative E drift {e:.3e}; max relative |L| drift {l:.3e}")
        assert peak>.3 and e<1e-7 and l<1e-7
    # Export optional plotting data (only when explicitly requested via flag).
    import sys
    if '--csv' in sys.argv:
        import csv
        with open('lab-f-spin.csv','w',newline='') as f:
            writer=csv.writer(f);writer.writerow(['time_s','omega_x','omega_y','omega_z']);writer.writerows(samples)
