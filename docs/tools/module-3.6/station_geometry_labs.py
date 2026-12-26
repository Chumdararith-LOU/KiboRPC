"""Independent educational calculations; no production geometry or W10 replay.
Optional --mesh hashes a local file, but does not load it or validate NPZ geometry.
Python 3 standard library only.
"""
import argparse, hashlib, json, math, random, tempfile
from pathlib import Path
MASS=3.216
RADIUS=.100
INERTIA=(.0136245,.0139967,.0130568)
IMEAN=sum(INERTIA)/3
CONFIG={"schema":"station-teaching-fingerprint-v1","scale":1.0858,
        "D":[[-1,0,0],[0,1,0],[0,0,-1]],
        "tu":[10.9358938,-2.3364698,4.8505872],
        "M":[[0,-1,0],[-1,0,0],[0,0,-1]],
        "to":[-3.47656,10.935894,5.643621],
        "lo":[-.4,-1.3,-.6],"hi":[7.8,1.3,2.2],"step":.04,
        "node_field":"unsigned nearest surface distance",
        "storage":"float32","process":False,"load":"force=mesh",
        "query_library_version":"not supplied; teaching fingerprint only"}

def two_stage(v,scale=1.0858):
    x,y,z=(scale*a for a in v)
    u=(10.9358938-x,-2.3364698+y,4.8505872-z)
    return (-3.47656-u[1],10.935894-u[0],5.643621-u[2])

def composite(v,scale=1.0858):
    x,y,z=v
    return (-scale*y-1.1400902,scale*x+.0000002,scale*z+.7930338)

def grid_shape(lo,hi,s):
    if not math.isfinite(s) or s<=0:raise ValueError("invalid step")
    result=[]
    for a,b in zip(lo,hi):
        q=(b-a)/s
        if not math.isfinite(q) or q<=0 or not math.isclose(q,round(q),rel_tol=0,abs_tol=1e-7):
            raise ValueError("unaligned or invalid grid bounds")
        result.append(round(q)+1)
    return tuple(result)

def strict_index(p,config=CONFIG):
    lo,hi,s=config["lo"],config["hi"],config["step"]
    if len(p)!=3 or any(not math.isfinite(x) or x<a or x>b for x,a,b in zip(p,lo,hi)):
        raise ValueError("point outside valid grid or nonfinite")
    shape=grid_shape(lo,hi,s)
    idx=tuple(round((x-a)/s) for x,a in zip(p,lo))
    if any(i<0 or i>=n for i,n in zip(idx,shape)):raise ValueError("computed index out of range")
    return idx,tuple(a+i*s for a,i in zip(lo,idx))

def plane_clearance(p,plane_z=0.,radius=RADIUS):
    """A strict teaching clearance_field for a single known planar free-space half-space.
    Not a general mesh query. No clipping, no arbitrary normals when on wrong side.
    """
    strict_index(p)
    if p[2]<plane_z: raise ValueError("centre is on wrong side of known free-space plane")
    return p[2]-plane_z-radius,(0.,0.,1.)

def fingerprint(path,config=CONFIG):
    """Hash mesh bytes + canonical config. For real DAE, also hash referenced assets,
    processing settings, exact library versions, metadata/schema, cache data checks.
    This demo returns identity only; it does not regenerate or accept a real NPZ.
    """
    h=hashlib.sha256()
    h.update(json.dumps(config,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
    h.update(b'\0')
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def contact(vn,slip,mu=.5,m=MASS,r=RADIUS,I=IMEAN):
    if not all(math.isfinite(x) for x in (vn,slip,mu,m,r,I)) or min(vn,slip,mu)<0 or min(m,r,I)<=0:
        raise ValueError("invalid inputs")
    eff=1/(1/m+r*r/I);jn=m*vn
    coul=mu*jn;stop=eff*slip;j=min(coul,stop)
    return eff,jn,coul,stop,j,j/m,r*j/I,max(0,slip-j/eff)

def pulse(force,opposition,seconds,gap,m=MASS):
    if not all(math.isfinite(x) for x in (force,opposition,seconds,gap,m)) or min(force,opposition,seconds,gap)<0 or m<=0:
        raise ValueError("invalid inputs")
    a=max(0.,force-opposition)/m
    t=0. if gap==0 else math.sqrt(2*gap/a) if a else math.inf
    return a,.5*a*seconds**2,t,math.sqrt(2*a*gap) if t<=seconds else None,a*seconds

def self_test():
    rng=random.Random(36)
    assert grid_shape(CONFIG["lo"],CONFIG["hi"],CONFIG["step"])==(206,66,71)
    assert math.prod((206,66,71))==965316
    assert strict_index((.053,0,0))[0][0]==11
    for p in [(8.2,0,0),(.2,0,float("nan"))]:
        try:strict_index(p)
        except ValueError:pass
        else:raise AssertionError("invalid bounds accepted")
    assert abs(plane_clearance((.2,0,.104))[0]-.004)<1e-12
    try:plane_clearance((.2,0,-.01))
    except ValueError:pass
    else:raise AssertionError("wrong side of plane accepted")
    assert math.dist(two_stage((1,2,.5)),(-3.3116902,1.0858002,1.3359338))<1e-12
    assert abs(contact(.1,.1)[6]-.7034)<.0001
    assert abs(contact(.02,.1)[7]-.06628)<.0001
    for _ in range(1000):
        v=tuple(rng.uniform(-10,10) for _ in range(3))
        s=rng.uniform(.1,3)
        assert math.dist(two_stage(v,s),composite(v,s))<1e-12
        p=tuple(rng.uniform(a,b) for a,b in zip(CONFIG["lo"],CONFIG["hi"]))
        _,q=strict_index(p)
        assert math.dist(p,q)<=.04*math.sqrt(3)/2+1e-12
        # Distance to arbitrary fixed nonempty point set is also 1-Lipschitz.
        points=[tuple(rng.uniform(-3,3) for _ in range(3)) for _ in range(10)]
        dp=min(math.dist(p,c) for c in points);dq=min(math.dist(q,c) for c in points)
        assert abs(dp-dq)<=math.dist(p,q)+1e-12
        vn=rng.random();slip=rng.random();mu=rng.random()
        me,jn,c,st,j,dv,dw,res=contact(vn,slip,mu)
        assert j<=c+1e-12 and j<=st+1e-12
        assert abs((dv+RADIUS*dw)+res-slip)<1e-12
        assert (0<=res<=slip+1e-12)
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/"example.mesh";p.write_bytes(b"teaching mesh content")
        a=fingerprint(p);b=fingerprint(p,{**CONFIG,"step":.02});assert a!=b
        p.write_bytes(b"changed content");assert fingerprint(p)!=a
    print("PASS: 1,000 seeded transform, nearest-node/Lipschitz and impulse identities; strict bounds and fingerprint checks.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mesh",help="optional local authorized mesh; teaching hash only")
    args=ap.parse_args()
    self_test()
    print("Composed vertex (1,2,.5):",composite((1,2,.5)))
    n=math.prod(grid_shape(CONFIG["lo"],CONFIG["hi"],CONFIG["step"]))
    print(f"Grid: {n:,} nodes; {4*n:,} bytes, {4*n/1048576:.6f} MiB; {math.ceil(n/20000)} batches")
    print("Grid error (mm):",.04*math.sqrt(3)/2*1000)
    print("Teaching planar gap (mm):",plane_clearance((.2,0,.104))[0]*1000)
    print("\nFriction sweep: Δω rad/s (strong, light)")
    for mu in [.25,.5,.75]: print(mu,contact(.1,.1,mu)[6],contact(.02,.1,mu)[6])
    print("\nPulse scenario: acceleration, free sink, hit time, contact speed IF hit during pulse, free end speed:")
    for opp in [.122*.95,0]:
        for gap in [.004,.110]:print(f"opposition={opp:.4f} N; gap={gap*1000:.0f} mm",pulse(.131,opp,3,gap))
    if args.mesh:print("Teaching fingerprint:",fingerprint(args.mesh),"— not production cache validation")
    else:print("Actual mesh and W10 course not supplied; no actual geometry or event claims.")
if __name__=="__main__":main()
