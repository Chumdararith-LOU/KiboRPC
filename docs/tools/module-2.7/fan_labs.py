"""Independent fan-allocation teaching model, not the production fans.py.

Geometry reconstructed from supplied Module 2.7 sign/column tables and
Module 2.3 POS0/POS4 dimensions. Use the repository's actual POS/VEC for
project-level verification. All wrench components use SI units.
"""
import math,itertools,random,csv,sys
FMAX=.06
CG=(.001489,.001363,.000249)
SIGNS=((-1,-1,-1),(-1,1,-1),(-1,1,1),(-1,-1,1),(1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1))
ABC=(3.016721/4,1.659196/4,2.036287/4)
POS=[tuple(-s[j]*d for j,d in enumerate((.045,.07,.0555))) for s in SIGNS]
VEC=[tuple(s[j]*ABC[j] for j in range(3)) for s in SIGNS]
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
CENTRE=[cross(p,v) for p,v in zip(POS,VEC)]
ARM=[cross(tuple(x-c for x,c in zip(p,CG)),v) for p,v in zip(POS,VEC)]
B=[v+t for v,t in zip(VEC,CENTRE)]
A=[v+t for v,t in zip(VEC,ARM)]
PARITY=[math.prod(s) for s in SIGNS]
PLUS=[[j for j,row in enumerate(B) if row[k]>0] for k in range(6)]
MINUS=[[j for j,row in enumerate(B) if row[k]<0] for k in range(6)]
WEIGHTS=[1/sum(B[j][k] for j in PLUS[k]) for k in range(6)]
CAP=[FMAX/w for w in WEIGHTS]
WP=[[WEIGHTS[k] if j in PLUS[k] else 0. for k in range(6)] for j in range(8)]
WM=[[WEIGHTS[k] if j in MINUS[k] else 0. for k in range(6)] for j in range(8)]
def wrench(f,geometry=A):
    return tuple(sum(x*row[k] for x,row in zip(f,geometry)) for k in range(6))
def allocate_raw(y):
    return [sum((wp[k]*x if x>0 else -wm[k]*x) for k,x in enumerate(y)) for wp,wm in zip(WP,WM)]
def allocate(y):
    raw=allocate_raw(y);m=min(raw)
    return [x-m for x in raw]
def load(y):
    return max(allocate(y))/FMAX
def saturate(f):
    if sum(x>FMAX for x in f)>=4:
        keep=set(sorted(range(8),key=lambda j:(-f[j],j))[:4])
        return [FMAX if j in keep else 0. for j in range(8)]
    return [min(x,FMAX) for x in f]
def correction(y):
    F=y[:3];t=cross(CG,F)
    return tuple(F)+tuple(y[k+3]+t[k] for k in range(3))
def vecnorm(v):
    return math.hypot(*v)
def normalized(v):
    return tuple(x/c for x,c in zip(v,CAP))
def dist(f,g):
    return vecnorm(normalized(tuple(a-b for a,b in zip(f,g))))/vecnorm(normalized(g))
def scale(y,s):
    return tuple(x*s for x in y)
def limit(y,cap=.95):
    F=y[:3];T=y[3:]
    tl=load((0.,0.,0.,*T))
    ts=min(1.,cap*.6/tl) if tl else 1.
    T=scale(T,ts)
    if load((*F,*T))<=cap:return tuple(F)+T,1.,ts
    lo,hi=0.,1.
    for _ in range(20):
        mid=(lo+hi)/2
        if load((*scale(F,mid),*T))<=cap:lo=mid
        else:hi=mid
    return (*scale(F,lo),*T),lo,ts
def other_null_shift(f):
    out=list(f)
    for g in (-1,1):
        group=[j for j,p in enumerate(PARITY) if p==g]
        low=min(out[j] for j in group)
        for j in group:out[j]-=low
    return out
def relative_error_at(f, s, mode, selected):
    # f was normalized to load = 1. Piecewise mode:
    # selected = clipped set for gentle, surviving set for cliff.
    expected=scale(wrench(f),s)
    if mode=='cliff':actual=wrench([FMAX if j in selected else 0. for j in range(8)])
    else:actual=wrench([FMAX if j in selected else s*f[j] for j in range(8)])
    return dist(actual,expected)
def first_distortion_boundary(y,threshold=.10):
    """Infimum load for relative distortion > threshold.
    Compare delivered CG wrench to unprotected CG wrench, not centre-vs-CG bias.
    Scale each force/torque component by its own single-axis capacity.
    Work over all saturation intervals, including the right-hand cliff limit;
    do not assume global monotonicity of error.
    """
    ell=load(y)
    if ell==0:raise ValueError('zero direction')
    f=[x/ell for x in allocate(y)]
    # first breakpoints; strict > triggers after the breakpoint.
    bp=sorted(set([1.]+[FMAX/x for x in f if x>1e-15 and FMAX/x>1+1e-12]))
    bp.append(max(bp[-1]*2,2.))
    bp.append(float('inf'))
    for lo,hi in zip(bp,bp[1:]):
        mid=(lo+hi)/2 if math.isfinite(hi) else lo*2
        hot=[j for j,x in enumerate(f) if mid*x>FMAX]
        if len(hot)>=4:
            mode='cliff';subset=set(sorted(range(8),key=lambda j:(-f[j],j))[:4])
        else:
            mode='clip';subset=set(hot)
        er=lambda s:relative_error_at(f,s,mode,subset)
        if er(lo)>threshold:return lo,mode
        # In interval, ||b/s - a|| is convex in 1/s. If both
        # endpoints are under threshold no interior point is above.
        right=hi
        if not math.isfinite(right):
            right=lo*2
            while er(right)<=threshold:right*=2
        if er(right)<=threshold:continue
        left=lo
        for _ in range(40):
            mid=(left+right)/2
            if er(mid)>threshold:right=mid
            else:left=mid
        return right,mode
    raise RuntimeError('zero delivered direction?')
def rank(matrix):
    rows=[list(r) for r in matrix];n=len(rows);m=len(rows[0]);r=0
    for c in range(m):
        k=max(range(r,n),key=lambda j:abs(rows[j][c]),default=r)
        if r==n or abs(rows[k][c])<1e-10:continue
        rows[r],rows[k]=rows[k],rows[r];q=rows[r][c]
        rows[r]=[v/q for v in rows[r]]
        for j in range(n):
            if j==r:continue
            k=rows[j][c];rows[j]=[a-k*b for a,b in zip(rows[j],rows[r])]
        r+=1
        if r==n:break
    return r
def run_lab_e(n=100,seed=27):
    rng=random.Random(seed);max_force=max_torque=0.
    for _ in range(n):
        y=tuple(rng.uniform(-1,1)*c for c in CAP)
        y=scale(y,.9/load(y))
        f=allocate(y)
        F=wrench(f);bias=cross(CG,y[:3]);expected=tuple(y[:3])+tuple(t-b for t,b in zip(y[3:],bias))
        max_force=max(max_force,vecnorm(tuple(a-b for a,b in zip(F[:3],expected[:3]))))
        max_torque=max(max_torque,vecnorm(tuple(a-b for a,b in zip(F[3:],expected[3:]))))
        assert max(f)<=.9*FMAX+1e-12
        assert max(abs(a-b) for a,b in zip(wrench(allocate(correction(y))),y))<1e-12
    return max_force,max_torque
def run_lab_f(n=5000,seed=270):
    rng=random.Random(seed);rows=[]
    for k in range(n):
        y=tuple(rng.gauss(0,1)*c for c in CAP)
        boundary,mode=first_distortion_boundary(y)
        assert boundary>=1-1e-12
        rows.append((k,boundary,mode))
    return rows
if __name__=='__main__':
    print('Derived positive and negative columns, contribution, reciprocal, cap')
    for k,name in enumerate(('Fx','Fy','Fz','Tx','Ty','Tz')):
        print(name,PLUS[k],MINUS[k],f'{1/WEIGHTS[k]:.9f}',f'{WEIGHTS[k]:.9f}',f'{CAP[k]:.9f}')
    assert rank(list(zip(*A)))==6 and max(map(abs,wrench([1]*8)))<1e-14 and max(map(abs,wrench(PARITY)))<1e-14
    print('Rank 6, nullity 2 (ones and parity); all sums verified.')
    y=(.03,.02,.02,.0005,.0005,.0005);raw=allocate_raw(y);f=allocate(y)
    print('Worked raw:',raw,'shifted:',f,'load',max(raw)/FMAX,'→',load(y),'total',sum(raw),'→',sum(f),'wrench',wrench(f))
    vee=(.1,.1,0.,0.,0.,0.);print('Veer:',allocate(vee),saturate(allocate(vee)),wrench(saturate(allocate(vee))))
    result={tuple(round(x,11) for x in wrench([FMAX if j in c else 0. for j in range(8)])) for c in itertools.combinations(range(8),4)}
    print('70 candidate four-fan sets, distinct wrenches in reconstructed symmetries:',len(result))
    e=run_lab_e();print('Lab E 100 seeded wrenches: max force, torque residual after correcting expected CG bias:',e)
    assert max(e)<1e-12
    rows=run_lab_f()
    import statistics
    values=[v for _,v,_ in rows]
    print('Lab F 5000 boundaries: min, median, max',min(values),statistics.median(values),max(values),'cliff intervals',sum(m=='cliff' for _,_,m in rows))
    for y in [(1.,0,0,0,0,0),vee]:print('Boundary for',y,first_distortion_boundary(y))
    if '--csv' in sys.argv:
        with open('lab-f-boundaries.csv','w',newline='') as f:
            writer=csv.writer(f);writer.writerow(('sample','load_at_error_above_10_percent','regime'));writer.writerows(rows)
