"""Offline educational score-optimal planning and gate tests. Python 3.10+, stdlib only."""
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
    return (10*(k+1)+(30 if k==n else 0))*(1+(300-finish)/300)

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

EPS = 1e-9

def mission_score(n_passed,all_passed,finish_s,cp_points=10.0,goal_bonus=30.0,limit=300.0):
    """Raw source-model formula. Calling code must validate finish and qualification."""
    return (cp_points*n_passed+(goal_bonus if all_passed else 0.0))*(1.0+(limit-finish_s)/limit)

def crossing(base_b,score_a,limit=300):
    if base_b<=0 or limit<=0:raise ValueError("positive base and limit required")
    return limit*(2-score_a/base_b)

def chain_course():
    """9 nodes: S, 7 ordinary, G. No other non-diagonal edges available."""
    c=[[0 if i==j else None for j in range(9)] for i in range(9)]
    for i in range(6):
        c[i][i+1]=5
    for i in range(7):
        c[i][8]=30
    c[6][7]=210;c[7][8]=40
    return c

@dataclass(frozen=True)
class Candidate:
    name: str
    score: float
    finish: float

def pairwise(candidates,eps=EPS):
    if not candidates or eps<0:raise ValueError("empty candidates or negative epsilon")
    best=candidates[0]
    for x in candidates[1:]:
        if x.score>best.score+eps or (abs(x.score-best.score)<=eps and x.finish<best.finish):
            best=x
    return best

def global_band(candidates,eps=EPS):
    if not candidates or eps<0:raise ValueError("empty candidates or negative epsilon")
    mx=max(x.score for x in candidates)
    return min((x for x in candidates if mx-x.score<=eps),key=lambda x:(x.finish,x.name))

def validate_route(costs,p,a):
    c=matrix(costs);t=p.t0;i=0;g=len(c)-1
    assert len(a.route)==len(set(a.route))
    for j in a.route:
        assert 1<=j<g
        assert t+p.pad*(c[i][j]+p.effective_gf*c[j][g])+p.reserve<=p.limit+1e-8
        t+=c[i][j];i=j
    finish=t+p.effective_gf*c[i][g]
    assert abs(finish-a.finish)<1e-7
    assert finish<=p.limit+1e-8
    if p.mode=="score" or not a.route:
        assert p.t0+p.pad*(finish-p.t0)+p.reserve<=p.limit+1e-8
    assert abs(mission_score(len(a.route)+1,len(a.route)==g-1,finish)-a.score)<1e-7

def tests():
    from math import isclose,ulp
    close=lambda x,y:isclose(x,y,abs_tol=1e-9,rel_tol=1e-12)
    A=mission_score(7,False,200);B=mission_score(8,True,240)
    assert close(A,93.33333333333333) and close(B,132) and close(B-A,38.66666666666667)
    assert close(crossing(110,A),345.45454545454544)
    assert close(mission_score(8,False,200),106.66666666666667)
    assert close(mission_score(9,True,240),144)
    assert close(crossing(120,mission_score(8,False,200)),333.3333333333333)
    assert mission_score(8,True,300)==110
    f1=mission_score(8,True,150);f2=mission_score(8,True,150.0000000001)
    assert f1==165.0 and f2==164.99999999996334 and 0<f1-f2<EPS
    assert ulp(f1)==2.842170943040401e-14
    a=Candidate("A",f1,150);b=Candidate("B",f2,150.0000000001)
    assert pairwise([a,b])==a and pairwise([b,a])==a
    z=[Candidate("A",100,100),Candidate("B",100-.7e-9,90),Candidate("C",100-1.4e-9,80)]
    assert pairwise(z).name=="C" and pairwise(z[::-1]).name=="A" and global_band(z).name=="B"
    assert global_band(z[::-1]).name=="B"
    assert close(12+1.03*(268-12)+6,281.68)
    assert close(mission_score(8,True,268),121.73333333333333)
    assert close(mission_score(8,True,281.68),116.71733333333333)
    assert mission_score(8,True,285)>mission_score(7,False,110)
    assert mission_score(8,True,299.55)<mission_score(7,False,119.3)
    c=chain_course();p=Params(pad=1.03,gf=1,reserve=6)
    s=solve(c,p);b=solve(c,Params(pad=1.03,gf=1,reserve=6,mode="count"))
    assert s.route==(1,2,3,4,5,6) and s.finish==60 and s.score==126
    assert b.route==(1,2,3,4,5,6,7) and b.finish==280 and close(b.score,117.33333333333333)
    assert close(crossing(110,126),256.3636363636364)
    for p0,a0 in [(p,s),(Params(pad=1.03,gf=1,reserve=6,mode="count"),b)]:
        validate_route(c,p0,a0);q,f,sc,ok=oracle(c,p0);assert ok and close(f,a0.finish) and close(sc,a0.score)
    s=solve(C0);assert s.route==(1,2) and s.score==36
    assert solve([[0,100],[100,0]]).score==mission_score(1,True,100)
    assert not solve([[0,None],[None,0]]).feasible
    assert not solve([[0,20],[20,0]],Params(t0=290,gf=1.15,pad=1.03)).feasible
    assert close(290+1.03*23+6,319.69)
    assert close(12+1.05*274+15,314.7) and close(1.05*274+15,302.7)
    assert close(1.03*274+6,288.22) and close(1.03*280+6,294.4)
    assert close(mission_score(7,False,225.8),87.31333333333333)
    assert close(mission_score(8,True,280),117.33333333333333)
    rng=Random(54)
    for case in range(400):
        n=rng.randrange(0,8);c=random_matrix(rng,n,case%3==0,case%3==1)
        p=Params(limit=rng.randrange(30,301),pad=rng.choice([1,1.03,1.05,1.15]),gf=rng.choice([1,1.15,1.2]),reserve=rng.randrange(0,20),t0=rng.randrange(0,55),mode=rng.choice(["count","score"]))
        res=solve(c,p);q,f,sc,feasible=oracle(c,p)
        assert res.feasible==feasible,(c,p,res,q,f,sc)
        if not feasible:assert res.score is None;continue
        assert abs(res.finish-f)<1e-7 and abs(res.score-sc)<1e-7,(c,p,res,q,f,sc)
        if p.mode=="count":assert len(res.route)==len(q)
        validate_route(c,p,res)
    print("PASS: score/threshold arithmetic, binary64 and epsilon, global band, ranking reversal, chain course, direct-home fallback, W4 ledger and 400 randomized independent oracle/route checks.")

if __name__=="__main__":
    tests()
    print("Chain course:",solve(chain_course(),Params(pad=1.03)).route,"score-first; count-first:",solve(chain_course(),Params(pad=1.03,mode="count")).route)
