"""Isolated teaching solver and experiments; no production source, network, robot or judge."""
import itertools, math, random, time, argparse
from dataclasses import dataclass
INF=float('inf')
C0=[[0,10,15,20,30],[10,0,12,18,25],[15,12,0,11,14],[20,18,11,0,16],[30,25,14,16,0]]
W=[.3315,.6027,.4911,19.8198,13.1935,7.3257]
POS=[{4,5,6,7},{1,2,6,7},{2,3,4,7},{1,3,4,6},{2,3,5,6},{0,3,6,7}]
@dataclass
class Result:
    total:float
    order:tuple|None
    best:list
    parent:list
    relaxations:int
    scans:int
    membership_checks:int
    improvements:int

def verify_matrix(c):
    if len(c)<2 or any(len(row)!=len(c) for row in c):
        raise ValueError('Require square matrix with start/goal')
    if any(math.isnan(x) or x<0 for row in c for x in row):
        raise ValueError('Use nonnegative finite costs or +inf unavailable edges')

def held_karp(c):
    verify_matrix(c);n=len(c)-2;rows=1<<n;full=rows-1
    best=[[INF]*n for _ in range(rows)];parent=[[-1]*n for _ in range(rows)]
    relax=scans=checks=improvements=0
    if n==0:return Result(c[0][1],() if math.isfinite(c[0][1]) else None,best,parent,0,0,0,0)
    for k in range(n):best[1<<k][k]=c[0][k+1]
    for mask in range(1,rows):
        for last,base in enumerate(best[mask]):
            scans+=1
            if not math.isfinite(base):continue
            for nxt in range(n):
                checks+=1;bit=1<<nxt
                if mask&bit:continue
                relax+=1;m2=mask|bit;val=base+c[last+1][nxt+1]
                if val<best[m2][nxt]:
                    best[m2][nxt]=val;parent[m2][nxt]=last;improvements+=1
    total,last=min((best[full][k]+c[k+1][n+1],k) for k in range(n))
    if not math.isfinite(total):return Result(INF,None,best,parent,relax,scans,checks,improvements)
    mask=full;order=[]
    while last>=0:
        order.append(last);prev=parent[mask][last];mask^=1<<last;last=prev
    order.reverse()
    assert mask==0
    return Result(total,tuple(order),best,parent,relax,scans,checks,improvements)

def route_time(c,order):
    if order is None:return INF
    nodes=(0,)+tuple(k+1 for k in order)+(len(c)-1,)
    return sum(c[i][j] for i,j in zip(nodes,nodes[1:]))

def brute_force(c):
    n=len(c)-2
    return min((route_time(c,p),p) for p in itertools.permutations(range(n)))

def profile_time(d,v,a):
    if d<0 or v<=0 or a<=0:raise ValueError('Invalid profile')
    return 2*math.sqrt(d/a) if d<=v*v/a else d/v+v/a

def line_matrix(xs,a=.01,v=.2,settle=3):
    return [[0 if i==j else profile_time(abs(x-y),v,a)+settle for j,y in enumerate(xs)] for i,x in enumerate(xs)]

def greedy(c):
    n=len(c)-2;remaining=set(range(n));order=[];last=0
    while remaining:
        nxt=min(remaining,key=lambda k:(c[last][k+1],k))
        if not math.isfinite(c[last][nxt+1]):return None
        order.append(nxt);remaining.remove(nxt);last=nxt+1
    return tuple(order) if math.isfinite(route_time(c,order)) else None

def raw(y):
    return [sum(W[k]*abs(x) for k,x in enumerate(y) if x!=0 and ((i in POS[k])==(x>0))) for i in range(8)]

def load(y,fmax=.06):
    a=raw(y);return (max(a)-min(a))/fmax

def counts(n):
    cells=n*2**n;states=n*2**(n-1) if n else 0
    relax=n*(n-1)*2**(n-2) if n>=2 else 0
    return states,relax,cells

def toy_reversible_leg(p0,q0,p1,q1):
    """2D illustrative motion with yaw; assumes global symmetric sign and attitude samples.
    Not fanctl.Leg or a physical feasibility model."""
    dx=p1[0]-p0[0];dy=p1[1]-p0[1];d=math.hypot(dx,dy)
    delta=(q1-q0+math.pi)%(2*math.pi)-math.pi
    u=(dx/d,dy/d) if d else (0.,0.)
    zsign=1 if delta>=0 else -1
    loads=[]
    for j in range(9):
        q=q0+(q1-q0 if abs(q1-q0)<math.pi else delta)*j/8
        body=(math.cos(q)*u[0]+math.sin(q)*u[1],-math.sin(q)*u[0]+math.cos(q)*u[1])
        for sf,st in itertools.product((-1,1),repeat=2):
            loads.append(load((sf*.03*body[0],sf*.03*body[1],0,0,0,st*.0003*zsign)))
    peak=max(loads);a=.01/max(1,peak);alpha=.18/max(1,peak)
    return max(profile_time(d,.25,a),profile_time(abs(delta),.5,alpha))+1.6

def close(a,b,tol=1e-9):
    assert a==b or math.isclose(a,b,rel_tol=tol,abs_tol=tol),(a,b)
def make_matrix(rng,n,symmetric):
    m=n+2;c=[[0]*m for _ in range(m)]
    for i in range(m):
        for j in range(m):
            if i==j:continue
            c[i][j]=c[j][i] if symmetric and j<i else rng.randint(1,100)
    return c

def tests():
    z=held_karp(C0);assert z.total==49 and z.order==(0,1,2)
    assert z.best[7]==[43,39,33] and z.best[3]==[27,22,INF]
    assert [route_time(C0,p) for p in itertools.permutations(range(3))]==[49,53,61,69,64,68]
    for xs,g,b,gv,bv in [([0,.4,-.5,3],(0,1),(1,0),78.03935046942321,74.36483257793543),
                          ([0,-1,-.9,.2,1.2,3],(2,3,1,0),(2,1,0,3),119.25158072271479,107.74261387211908)]:
        c=line_matrix(xs);assert greedy(c)==g and held_karp(c).order==b
        close(route_time(c,g),gv);close(route_time(c,b),bv)
    assert (5|2)==7 and (7^2)==5
    for n in range(1,12):
        assert sum(m.bit_count() for m in range(1<<n))==counts(n)[0]
        assert sum(m.bit_count()*(n-m.bit_count()) for m in range(1<<n))==counts(n)[1]
    assert counts(11)==(11264,56320,22528)
    assert math.factorial(11)*12/(56320+22528)==6075
    # Independent explicit expected angular-only price to expose a dropped turn term.
    close(profile_time(math.pi/2,.4363,.18)+3,math.pi/2/.4363+.4363/.18+3)
    assert profile_time(math.pi/2,.4363,.18)>0
    assert held_karp([[0,7],[9,0]]).order==() and held_karp([[0,7],[9,0]]).total==7
    assert held_karp([[0,INF],[9,0]]).order is None
    blocked=[r[:] for r in C0]
    for i in range(1,4):blocked[i][4]=INF
    assert held_karp(blocked).order is None
    ties=[[0 if i==j else 1 for j in range(5)] for i in range(5)]
    assert held_karp(ties).total==4 and held_karp(ties).order==held_karp(ties).order
    rng=random.Random(52)
    for symmetrical in (True,False):
        for _ in range(200):
            n=rng.randint(1,7);c=make_matrix(rng,n,symmetrical);z=held_karp(c);b,_=brute_force(c)
            assert z.total==b==route_time(c,z.order)
            assert sorted(z.order)==list(range(n))
            assert z.relaxations==counts(n)[1]
            assert z.scans==n*((1<<n)-1) and z.membership_checks==n*counts(n)[0]
    for _ in range(50):
        n=rng.randint(1,6);c=make_matrix(rng,n,False)
        for i in range(n+2):
            for j in range(n+2):
                if i!=j and rng.random()<.3:c[i][j]=INF
        z=held_karp(c);b,_=brute_force(c);assert z.total==b==route_time(c,z.order)
    for k,group in enumerate(POS):
        assert len(group)==4 and len(set(range(8))-group)==4
        for i in range(8):assert (W[k] if i in group else 0)+(0 if i in group else W[k])==W[k]
    close(load((.04,.03,0,0,0,0)),.52235,1e-12)
    for _ in range(200):
        y=[rng.uniform(-.1,.1) for _ in range(3)]+[rng.uniform(-.001,.001) for _ in range(3)]
        r=tuple(-x for x in y);C=sum(w*abs(x) for w,x in zip(W,y))
        for a,b in zip(raw(y),raw(r)):close(a+b,C,1e-12)
        close(load(y),load(r),1e-12)
    for _ in range(50):
        p0=(rng.random(),rng.random());p1=(rng.random(),rng.random());q0=rng.uniform(-1.3,1.3);q1=rng.uniform(-1.3,1.3)
        close(toy_reversible_leg(p0,q0,p1,q1),toy_reversible_leg(p1,q1,p0,q0))
    print('PASS: notebook, two greedy counterexamples, counts, zero/ties/unreachable, 200 symmetric + 200 directed + 50 sparse finite/infinite matrices against exhaustive oracle, 200 rounded wrench inversions, 50 toy reversible pose pairs.')
    print('All results are synthetic; no actual fanctl.Leg or flight reproduction.')
def benchmark(n=11):
    if not 1<=n<=15:raise ValueError('Benchmark range 1..15')
    c=make_matrix(random.Random(52),n,False)
    t=time.perf_counter();z=held_karp(c);elapsed=time.perf_counter()-t
    print(f'One local synthetic run n={n}: {elapsed:.6f}s; {z.relaxations} relaxations; cost {z.total}. Hardware/runtime-dependent.')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--benchmark',type=int,nargs='?',const=11);args=parser.parse_args()
    tests()
    if args.benchmark is not None:benchmark(args.benchmark)
