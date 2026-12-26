"""Independent teaching experiments, not IB2Sim or an official simulator.
Python 3 standard library only. Optional --recording accepts local authorized JSON.
"""
import argparse, bisect, collections, json, math, random
M=3.216
I=sum([.0136245,.0139967,.0130568])/3
R=.1
BV=math.hypot(-.0056,-.0043,.00024)

def contact(m,r,I,mu,vn,slip):
    if min(m,r,I)<=0 or min(mu,vn,slip)<0: raise ValueError("invalid contact input")
    me=1/(1/m+r*r/I); Jn=m*vn
    c=mu*Jn; s=me*slip; J=min(c,s)
    return me,Jn,c,s,J,J/m,r*J/I

def euler(a,h,n):
    p=v=0.
    for _ in range(n):
        v+=a*h;p+=v*h
    return p,v

def crossing_count(lengths,window):
    """Count uniform integer start indices in a cyclic sequence that cross any join.
    W samples contain W-1 transitions. Each starting row has distance L-j to
    its current run's next boundary. Inclusive crossing iff W-1 >= L-j.
    This partitions starts by their run, so summing cannot double-count.
    """
    if not lengths or any(type(n) is not int or n<=0 for n in lengths) or type(window) is not int or window<=0:
        raise ValueError("positive integer lengths and window required")
    return sum(min(n,window-1) for n in lengths)

def locate(lengths,idx):
    n=sum(lengths); i=idx%n
    ends=list(__import__('itertools').accumulate(lengths))
    run=bisect.bisect_right(ends,i)
    return run,i-(ends[run-1] if run else 0)

def audit(lengths, rows=None, window=220):
    n=sum(lengths); idx=545%n; run,local=locate(lengths,idx)
    count=crossing_count(lengths,window)
    print("Run lengths:",lengths,"total:",n)
    print(f"Window: {window} samples ({100*window/n:.4f}% of chain length)")
    print("Five approximate integer phases:",[i*n//5 for i in range(5)])
    print(f"Row 545 mod {n}={idx}: zero-based run {run}, local row {local}")
    print("Acceleration:",rows[idx] if rows is not None else "unavailable: illustrative lengths only")
    print(f"Any junction: {count}/{n} = {100*count/n:.4f}% of integer starts; includes wrap")
    print(f"Specified junction: {min(n,window-1)}/{n} = {100*min(n,window-1)/n:.4f}%")

def load_recording(path):
    root=json.load(open(path,encoding='utf-8'))
    runs=root if isinstance(root,list) else root.get("runs")
    if not isinstance(runs,list) or not runs: raise ValueError("expected list of runs or object with runs list")
    lengths=[];rows=[]
    for k,r in enumerate(runs):
        series=r.get("series")
        if not isinstance(series,list) or not series: raise ValueError(f"run {k}: empty or missing series")
        times=[]
        for row in series:
            if not isinstance(row,list) or len(row)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in row):
                raise ValueError(f"run {k}: expected finite [t,gx,gy,gz] row")
            times.append(row[0]);rows.append(row[1:])
        if any(b<=a for a,b in zip(times,times[1:])): raise ValueError(f"run {k}: nonincreasing timestamps")
        if any(abs(b-a-1)>.05 for a,b in zip(times,times[1:])):
            print(f"Warning: run {k} intervals are not all within 0.05 s of 1 s. Index audit is sample-based.")
        lengths.append(len(series))
    return lengths,rows

def teaching_pd(learn: bool, duration=40.0):
    """One-axis pedagogical plant, no station, no noise, no position bias.
    2 ms semi-implicit ticks, command every 10 ticks, 100 ms nav age,
    10 ms first-order acceleration lag, scalar cap .056 m/s².
    PD gains are illustrative acceleration-form gains, NOT FanController.
    Controller corrects known/learned scalar estimate (idealized), no truth.
    """
    dt=.002;lag=-math.expm1(-dt/.01);p=.2;v=a=cmd=0.;target=1.
    history=collections.deque([(p,v)]*51,maxlen=51)
    bias=BV;estimate=bias if learn else 0.
    peak=0.
    for k in range(round(duration/dt)):
        if k%10==0:
            p_old,v_old=history[0]
            p_nav=p_old;v_nav=v_old+bias
            request=1.44*(target-p_nav)-2.16*(v_nav-estimate)
            cmd=max(-.056,min(.056,request));peak=max(peak,abs(cmd))
        a+=lag*(cmd-a);v+=a*dt;p+=v*dt
        history.append((p,v))
    return p-target,v,peak

def self_test():
    me,jn,c,s,j,dv,dw=contact(M,R,I,.5,.02,.1)
    assert abs(j-.03216)<1e-12 and abs(dv-.01)<1e-12
    assert abs(dw-.2371794)<1e-5 and .953<me<.955
    assert crossing_count([220]*15,220)==3285
    assert locate([220]*15,545)==(2,105)
    rng=random.Random(35)
    for _ in range(1000):
        a=rng.uniform(-1,1);h=rng.uniform(.001,.02);n=rng.randint(1,1000)
        p,v=euler(a,h,n);t=h*n
        assert math.isclose(p,.5*a*t*t+.5*a*h*t,rel_tol=1e-10,abs_tol=1e-10)
        assert math.isclose(v,a*t,rel_tol=1e-10,abs_tol=1e-10)
        m=rng.uniform(.5,10);r=rng.uniform(.05,.2);I0=rng.uniform(.005,.05);mu=rng.random();vn=rng.random();slip=rng.random()
        me,jn,c,s,j,dv,dw=contact(m,r,I0,mu,vn,slip)
        assert 0<me<m and j<=c+1e-12 and j<=s+1e-12
        assert j/m+r*r*j/I0<=slip+1e-12
        lengths=[rng.randint(1,12) for _ in range(rng.randint(1,7))]
        N=sum(lengths);w=rng.randint(1,2*N)
        joins={x%N for x in __import__('itertools').accumulate(lengths)}
        brute=sum(any((start+k)%N in joins for k in range(1,w)) for start in range(N))
        assert crossing_count(lengths,w)==brute
    a=teaching_pd(False);b=teaching_pd(True)
    assert abs(a[0]+2.16*BV/1.44)<.0001 and abs(b[0])<.0001
    print("PASS: 1,000 seeded Euler, impulse and junction checks; deterministic PD teaching examples.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--recording',help="local authorized JSON (not bundled)")
    ap.add_argument('--window',type=int,default=220)
    args=ap.parse_args()
    if args.window<=0:ap.error("window must be positive")
    self_test()
    print("\nTeaching PD, signed final position error (mm), velocity (m/s), peak requested accel (m/s²):")
    for flag in (False,True):
        e,v,peak=teaching_pd(flag)
        print(f"bias learned={flag}: {e*1000:.4f} mm; {v:.8f}; {peak:.4f}")
    print("Analytic isolated offset magnitude:",1000*2.16*BV/1.44,"mm")
    print("\nGravity-chain audit:")
    if args.recording:
        audit(*load_recording(args.recording),window=args.window)
    else:
        print("Illustrative equal-length runs; no actual recording bundled.")
        audit([220]*15,window=args.window)
if __name__=='__main__': main()
