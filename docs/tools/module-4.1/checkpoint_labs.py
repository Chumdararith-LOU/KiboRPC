"""Independent offline teaching implementation: no ROS, network or judge calls.
Quaternion examples use scalar-first wxyz and the local +X camera axis.
The strict rubric policy is illustrative, not a replacement for the course schema.
"""
import math
import random

DIST = [(0.1, 3), (0.2, 2), (0.3, 1)]
ANGLE = [(10, 3), (20, 2), (30, 1)]

def safe_get(d, keys, default=None):
    return next((d[k] for k in keys if k in d), default) if isinstance(d, dict) else default

def source_bands(objs, key):
    out = []
    if not isinstance(objs, list):
        return out
    for b in objs:
        if not isinstance(b, dict):
            continue
        thr = b.get(key, b.get("margin",
                    b.get("threshold" if key == "angle" else "distance")))
        lvl = b.get("level", b.get("score",
                    b.get("point", b.get("points"))))
        try:
            out.append((float(thr), int(lvl)))
        except (TypeError, ValueError):
            continue
    out.sort(key=lambda t: t[0])
    return out

def finite(x):
    if isinstance(x, bool) or not isinstance(x, (int, float, str)):
        raise ValueError("expected numeric value, not boolean")
    try:
        n = float(x)
    except (ValueError, OverflowError) as e:
        raise ValueError("invalid numeric conversion") from e
    if not math.isfinite(n):
        raise ValueError("nonfinite value")
    return n

def alias(row, keys):
    a = [finite(row[k]) for k in keys if k in row]
    if not a or any(x != a[0] for x in a):
        raise ValueError("missing or conflicting aliases: " + keys[0])
    return a[0]

def strict_bands(rows, key):
    if key not in ("radius", "angle") or not isinstance(rows, list):
        raise ValueError("expected metric-specific list")
    keys = [key, "margin", "threshold" if key == "angle" else "distance"]
    out = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("expected object")
        t = alias(row, keys)
        l = alias(row, ["level", "score", "point", "points"])
        if t <= 0 or (key == "angle" and t > 180) or l not in (1, 2, 3):
            raise ValueError("invalid threshold or grade")
        out.append((t, int(l)))
    out.sort()
    if [l for t,l in out] != [3,2,1] or any(a[0] >= b[0] for a,b in zip(out,out[1:])):
        raise ValueError("expected exactly three strictly ascending thresholds, levels 3,2,1")
    return out

def classify(x, bands):
    if not math.isfinite(x) or x < 0:
        raise ValueError("invalid measurement")
    return next((level for t,level in bands if x <= t), 0)

def dot(a,b):
    if len(a) != len(b):
        raise ValueError("dimension mismatch")
    return sum(x*y for x,y in zip(a,b))

def unit(a):
    n=math.hypot(*a)
    if not math.isfinite(n) or n < 1e-12:
        raise ValueError("invalid vector/quaternion")
    return tuple(x/n for x in a)

def sub(a,b):
    if len(a)!=3 or len(b)!=3:
        raise ValueError("expected 3D vector")
    return tuple(x-y for x,y in zip(a,b))

def qmul(q,p):
    w,x,y,z=q; W,X,Y,Z=p
    return (w*W-x*X-y*Y-z*Z, w*X+x*W+y*Z-z*Y,
            w*Y-x*Z+y*W+z*X, w*Z+x*Y-y*X+z*W)

def rotate(q,v):
    q=unit(q); w,x,y,z=q
    return qmul(qmul(q,(0,*v)),(w,-x,-y,-z))[1:]

def wrap_deg(a):
    return (a+180)%360-180

def angle(a,b):
    return math.degrees(math.acos(max(-1,min(1,dot(unit(a),unit(b))))))

def twist(q,v):
    q=unit(q); v=unit(v)
    p=dot(q[1:],v)
    if math.hypot(q[0],p)<1e-10:
        raise ValueError("singular twist projection")
    return math.degrees(2*math.atan2(p,q[0]))

def assess(c,m,p,q,target):
    d=math.hypot(*sub(p,c))
    view=unit(sub(m,p))
    cen=angle(rotate(q,(1,0,0)),view)
    roll=abs(wrap_deg(twist(q,view)-twist(target,view)))
    levels=(classify(d,DIST),classify(cen,ANGLE),classify(roll,ANGLE))
    return (d,cen,roll), levels, min(levels)

def aim(m,p,target):
    v=unit(sub(m,p))
    if v[0]<=-1+1e-12:
        raise ValueError("opposite-axis shortest-arc singular; explicit basis needed")
    q0=unit((1+v[0],0,-v[2],v[1]))
    half=math.radians(wrap_deg(twist(target,v)-twist(q0,v)))/2
    t=(math.cos(half),*(x*math.sin(half) for x in v))
    return unit(qmul(t,q0))

def pure_roll(a):
    h=math.radians(a)/2
    return (math.cos(h), math.sin(h),0,0)

def rejects(fn,*a):
    try:fn(*a)
    except ValueError:return
    raise AssertionError("invalid case accepted")

def main():
    for values,expected in [((.05,15,5),(3,2,3)),((.25,5,5),(1,3,3)),((.08,8,35),(3,3,0)),((.1,10,10),(3,3,3))]:
        lv=tuple(classify(x,b) for x,b in zip(values,(DIST,ANGLE,ANGLE)))
        assert lv==expected
        print(values, "→", lv, "final", min(lv))
    assert classify(math.nextafter(.1,math.inf),DIST)==2
    assert classify(math.nextafter(30,math.inf),ANGLE)==0
    assert [wrap_deg(x) for x in (350,-190,358,180)]==[-10,170,-2,-180]
    assert math.isclose(abs(wrap_deg(twist(pure_roll(25),(1,0,0))-twist(pure_roll(5),(1,0,0)))),20)
    rejects(twist,(0,0,1,0),(1,0,0))
    good=[{"margin":"0.20","score":"2"},{"radius":.1,"level":3},{"distance":.3,"points":1}]
    assert source_bands(good,"radius")==strict_bands(good,"radius")==DIST
    assert safe_get({"threshold":.3},["radius","margin","threshold","distance"])==.3
    assert source_bands([{"threshold":.3,"points":1}],"radius")==[]
    assert source_bands([{"threshold":30,"points":1}],"angle")==[(30,1)]
    null=[{"radius":None,"margin":.1,"level":3},*good[::2]]
    conflict=[{"radius":.1,"margin":.15,"level":3},*good[::2]]
    assert len(source_bands(null,"radius"))==2 and source_bands(conflict,"radius")==DIST
    for rows in (null,conflict,[{"margin":"nan","level":3}],[{"radius":.1,"level":True}], [{"radius":.1,"level":3},{"margin":.1,"level":2},{"distance":.3,"level":1}], {}, [None]):
        rejects(strict_bands,rows,"radius")
    assert math.isnan(source_bands([{"radius":"nan","level":3}],"radius")[0][0])
    assert source_bands([{"radius":.2,"level":2.9}],"radius")==[(.2,2)]
    try:source_bands([{"radius":.1,"level":float("inf")}],"radius")
    except OverflowError:pass
    else:raise AssertionError("expected uncaught source OverflowError")
    c=(0,0,0);m=(.5,0,0);p=(0,.09,0);t=pure_roll(0)
    before=assess(c,m,p,t,t)
    after=assess(c,m,p,aim(m,p,t),t)
    print("9 cm drift",before,"→ ideal aim",after)
    assert before[2]==2 and after[2]==3
    assert math.isclose(before[0][1],math.degrees(math.atan2(.09,.5)))
    rng=random.Random(41)
    for _ in range(1000):
        a,b=(rng.uniform(-360,360) for _ in range(2))
        assert math.isclose(wrap_deg(a-b),wrap_deg(a-b+360*rng.randint(-10,10)),abs_tol=1e-9)
        p=(rng.uniform(-.1,.1),rng.uniform(-.3,.3),rng.uniform(-.3,.3))
        t=pure_roll(rng.uniform(-179,179))
        q=aim(m,p,t)
        metrics,lv,g=assess(c,m,p,q,t)
        neg,lv2,g2=assess(c,m,p,tuple(-x for x in q),tuple(-x for x in t))
        assert all(math.isclose(x,y,abs_tol=3e-6) for x,y in zip(metrics,neg))
        assert lv==lv2 and g==g2 and metrics[1]<3e-6 and metrics[2]<1e-9
        assert g==classify(metrics[0],DIST)
    print("PASS: explicit boundaries, alias/source quirks, strict validation, singularities, 1,000 seeded wrap and ideal-aim/sign invariance cases.")
if __name__=="__main__":main()
