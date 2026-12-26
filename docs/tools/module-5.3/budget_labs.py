"""Offline educational orienteering and gate tests. Python 3.10+, stdlib only."""
from dataclasses import dataclass
from itertools import permutations
from math import inf, isfinite, comb
from random import Random
import argparse

C0 = [[0,80,140,120,100],[80,0,100,90,80],[140,100,0,70,60],[120,90,70,0,90],[100,80,60,90,0]]
C_SCORE = [[0,10,None,None,40],[None,0,200,None,20],[None,None,0,None,50],[None,None,None,0,None],[None,None,None,None,0]]

@dataclass(frozen=True)
class Params:
    limit: float = 300
    pad: float = 1.05
    gf: float = 1.0
    reserve: float = 6
    t0: float = 0
    mode: str = "score"
    def __post_init__(self):
        if not all(isfinite(x) for x in (self.limit,self.pad,self.gf,self.reserve,self.t0)):
            raise ValueError("nonfinite parameters")
        if not (0 < self.limit <= 300 and self.pad >= 1 and self.gf >= 1 and self.reserve>=0 and self.t0>=0 and self.mode in ("count","score")):
            raise ValueError("require 0<L<=300, p>=1, gf>=1, reserve/t0>=0")
    @property
    def effective_gf(self):
        return 1.0 if self.mode=="count" else self.gf

def matrix(c):
    n=len(c)
    if not 2<=n<=15 or any(len(r)!=n for r in c):
        raise ValueError("square matrix: 2..15 nodes")
    result=[]
    for r in c:
        row=[]
        for x in r:
            if x is None: row.append(inf)
            elif isinstance(x,(int,float)) and not isinstance(x,bool) and isfinite(x) and x>=0: row.append(float(x))
            else: raise ValueError("finite nonnegative times or None")
        result.append(row)
    return result

def score(k,n,finish):
    if not isfinite(finish) or finish<0 or finish>300: return None
    return (10*(k+1)+(30 if k==n else 0))*(2-finish/300)

def gate(t,c,i,j,p):
    return t+p.pad*(c[i][j]+p.effective_gf*c[j][-1])+p.reserve

def whole(finish,p):
    return p.t0+p.pad*(finish-p.t0)+p.reserve

@dataclass
class Result:
    route: tuple
    finish: float
    score: float|None
    feasible: bool
    states: dict
    initial_attempts: int
    attempts: int
    rejected: int

def better(k,f,bk,bf,n,p):
    if p.mode=="count":
        return (k,-f)>(bk,-bf)
    s=score(k,n,f);bs=score(bk,n,bf)
    assert s is not None and bs is not None
    return s>bs+1e-9 or (abs(s-bs)<=1e-9 and f<bf)

def solve(costs,p=Params()):
    c=matrix(costs);n=len(c)-2;g=n+1;best={};attempts=reject=0
    for k in range(n):
        if gate(p.t0,c,0,k+1,p)<=p.limit:
            best[1<<k,k]=(p.t0+c[0][k+1],-1)
        else: reject+=1
    for m in range(1,1<<n):
        for l in range(n):
            if (m,l) not in best:continue
            t=best[m,l][0]
            for k in range(n):
                if m&(1<<k): continue
                attempts+=1
                if gate(t,c,l+1,k+1,p)>p.limit:
                    reject+=1;continue
                key=m|1<<k,k;v=t+c[l+1][k+1]
                if key not in best or v<best[key][0]:best[key]=(v,l)
    base=p.t0+p.effective_gf*c[0][g];feasible=whole(base,p)<=p.limit
    winner=None;finish=base;count=0
    for (m,l),(t,_) in best.items():
        f=t+p.effective_gf*c[l+1][g];k=m.bit_count()
        if not isfinite(f) or f>p.limit:continue
        if p.mode=="score" and whole(f,p)>p.limit:continue
        if not feasible or better(k,f,count,finish,n,p):
            feasible=True;winner=(m,l);finish=f;count=k
    route=[]
    if winner is not None:
        m,l=winner
        while l>=0:
            route.append(l+1);prev=best[m,l][1];m^=1<<l;l=prev
        route.reverse()
    return Result(tuple(route),finish,score(count,n,finish) if feasible else None,feasible,best,n,attempts,reject)

def oracle(costs,p=Params()):
    """Independent enumeration of every length, including zero. No DP, no shared gate/score helpers."""
    c=matrix(costs);n=len(c)-2;g=n+1;gf=1 if p.mode=="count" else p.gf
    selected=None;besttime=inf;bestpoints=None
    for k in range(n+1):
        for q in permutations(range(1,n+1),k):
            t=p.t0;i=0;allowed=True
            for j in q:
                if t+p.pad*c[i][j]+p.pad*gf*c[j][g]+p.reserve>p.limit:
                    allowed=False;break
                t+=c[i][j];i=j
            if not allowed:continue
            f=t+gf*c[i][g]
            if not isfinite(f) or f>p.limit:continue
            if k==0 or p.mode=="score":
                if p.t0+p.pad*(f-p.t0)+p.reserve>p.limit:continue
            points=(10*(k+1)+(30 if k==n else 0))*(2-f/300)
            if selected is None:
                win=True
            elif p.mode=="count":win=k>len(selected) or k==len(selected) and f<besttime
            else:win=points>bestpoints+1e-9 or abs(points-bestpoints)<=1e-9 and f<besttime
            if win:selected=q;besttime=f;bestpoints=points
    if selected is None:return (),p.t0+gf*c[0][g],None,False
    return selected,besttime,bestpoints,True

def full(costs):
    c=matrix(costs);n=len(c)-2;best=inf;qbest=None
    for q in permutations(range(1,n+1)):
        v=sum(c[i][j] for i,j in zip((0,)+q,q+(n+1,)))
        if v<best:best=v;qbest=q
    return qbest,best

def simulate(costs,order,p=Params(),policy="break",actual=None):
    """Predicted gate evaluated against synthetic realized raw durations; always try modeled goal.
    No physical navigation, judge, or timing guarantee.
    """
    if policy not in ("break","continue"):raise ValueError("invalid policy")
    c=matrix(costs);a=matrix(actual) if actual is not None else c
    g=len(c)-1
    if len(a)!=len(c) or len(set(order))!=len(order) or any(not 1<=j<g for j in order):raise ValueError("invalid simulation")
    t=p.t0;i=0;visited=[];checks=[]
    for j in order:
        v=gate(t,c,i,j,p);passed=v<=p.limit and isfinite(a[i][j])
        checks.append((j,v,passed))
        if not passed:
            if policy=="break":break
            continue
        t+=a[i][j];visited.append(j);i=j
    finish=t+a[i][g];in_time=isfinite(finish) and finish<=p.limit
    return {"route":tuple(visited),"finish":finish,"goal_in_time":in_time,"score":score(len(visited),g-1,finish) if in_time else None,"checks":checks}

def proxy(n):
    return n*2**n+(n*(n-1)*2**(n-2) if n>=2 else 0)

def random_matrix(rng,n,sparse=False,symmetric=False):
    c=[[0 if i==j else (None if sparse and rng.random()<.2 else rng.randrange(0,105)) for j in range(n+2)] for i in range(n+2)]
    if symmetric:
        for i in range(len(c)):
            for j in range(i+1,len(c)):c[j][i]=c[i][j]
    return c

def run_tests():
    p=Params();q,f=full(C0);assert q==(1,3,2) and f==300
    s=solve(C0,p);assert s.route==(1,2) and s.finish==240 and s.score==36 and len(s.states)==6 and s.attempts==9 and s.rejected==6
    exact={(1,0):(80,-1),(2,1):(140,-1),(4,2):(120,-1),(3,1):(180,0),(5,2):(170,0),(6,1):(190,2)}
    assert s.states==exact
    assert solve(C0,Params(mode="count")).route==(1,2)
    live=simulate(C0,q);assert live["route"]==(1,3) and live["finish"]==260 and live["score"]==34 and live["checks"][-1]==(2,312.5,False)
    u=solve(C0,Params(pad=1,reserve=0));assert u.route==q and u.finish==300 and u.score==70
    assert proxy(11)==78848 and sum(comb(11,k)*proxy(k) for k in range(12))==3464208
    assert solve(C_SCORE,p).route==(1,) and solve(C_SCORE,Params(mode="count")).route==(1,2)
    assert solve([[0,7],[9,0]]).score==40*(2-7/300)
    assert not solve([[0,None],[1,0]]).feasible
    assert not solve([[0,299],[0,0]]).feasible
    assert solve(C0,Params(reserve=48)).route==(1,2)
    assert solve(C0,Params(reserve=48.01)).route==(1,)
    assert abs((40+1.05*(285-40)+6)-(200+1.05*85+6)-8)<1e-9
    rng=Random(53)
    for case in range(360):
        n=rng.randrange(0,8);c=random_matrix(rng,n,case%3==0,case%3==1)
        p=Params(limit=rng.randrange(30,301),pad=rng.choice([1,1.03,1.05,1.15]),gf=rng.choice([1,1.15,1.2]),reserve=rng.randrange(0,20),t0=rng.randrange(0,55),mode=rng.choice(["count","score"]))
        a=solve(c,p);q,f,sc,feasible=oracle(c,p)
        assert a.feasible==feasible,(c,p,a,q,f,sc)
        if not feasible:assert a.score is None;continue
        assert abs(a.finish-f)<1e-7 and abs(a.score-sc)<1e-7,(c,p,a,q,f,sc)
        if p.mode=="count":assert len(a.route)==len(q)
        # independently verify every parent route, actual model gate, final adjusted time
        t=p.t0;i=0;assert len(a.route)==len(set(a.route));g=n+1
        for j in a.route:
            assert c[i][j] is not None and c[j][g] is not None
            assert t+p.pad*(c[i][j]+p.effective_gf*c[j][g])+p.reserve<=p.limit
            t+=c[i][j];i=j
        assert c[i][g] is not None and abs(t+p.effective_gf*c[i][g]-a.finish)<1e-7
        if p.mode=="score" or not a.route:assert whole(a.finish,p)<=p.limit+1e-8
    print("PASS: boundary table, no-margin route, score/count tradeoff, all proxy counts, empty and unavailable cases, margin boundary, nonzero-start stage gap, 360 seeded subset-and-order oracle/reconstruction cases.")

def toy_experiments():
    rng=Random(5301);print("Lab E: static synthetic cost matrices, not JAXA course generator")
    for n in (5,8,11):
        c=random_matrix(rng,n,symmetric=True);a=solve(c,Params(gf=1.15))
        print(f"n={n}, states={len(a.states)}/{n*2**(n-1)}, attempts={a.attempts}, chosen={a.route}, finish={a.finish:.2f}, feasible={a.feasible}")
    print("Lab F: paired synthetic perturbations; no physical safety conclusions")
    gains=miss_b=miss_c=0;totalb=totalc=0
    for _ in range(20):
        c=random_matrix(rng,5,symmetric=True);q,_=full(c)
        actual=[[x*(.85+.5*rng.random()) for x in r] for r in c]
        b=simulate(c,q,policy="break",actual=actual);a=simulate(c,q,policy="continue",actual=actual)
        gains+=len(a["route"])-len(b["route"]);miss_b+=not b["goal_in_time"];miss_c+=not a["goal_in_time"];totalb+=b["finish"];totalc+=a["finish"]
    print(f"20 paired runs: net extra stops {gains}, mean finish break {totalb/20:.2f}, continue {totalc/20:.2f}, modeled late goals {miss_b}/{miss_c}.")

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--experiments",action="store_true");args=parser.parse_args()
    run_tests()
    if args.experiments:toy_experiments()
