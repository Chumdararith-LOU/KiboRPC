"""Synthetic, offline startup-race teaching exercises.
No ROS libraries, simulator, network access, live judge or official data.
All clocks and events here are ideal model quantities.
"""
from dataclasses import dataclass
from datetime import datetime
from math import ceil, isclose, isfinite
import random

TOPIC='/gs/data'
JUDGE='/kibo_rpc_judge'
RECORDER='/krpc_flight_recorder'

@dataclass
class World:
    registration: float=0.0
    connection: float=3.7
    disconnect: float=float('inf')
    time: float=0.0
    def connected(self):
        return self.registration<=self.time+1e-9 and self.connection<=self.time+1e-9 and self.time<self.disconnect

class Master:
    """Synthetic unwrapped rosgraph-like methods."""
    def __init__(self,world):self.w=world
    def getSystemState(self):
        listeners=[RECORDER]+([JUDGE] if self.w.time+1e-9>=self.w.registration else [])
        return ([ [TOPIC,['/krpc_api_node']] ], [[TOPIC,listeners]], [])
    def lookupNode(self,name):
        assert name=='/krpc_api_node'
        return 'synthetic://api'

class FakeProxy:
    def __init__(self,world,uri):
        assert uri=='synthetic://api'
        self.w=world
    def getBusInfo(self,caller):
        bus=[[1,RECORDER,'o','TCPROS',TOPIC,True]]
        if self.w.connected():bus.append([2,JUDGE,'o','TCPROS',TOPIC,True])
        return 1,'synthetic bus info',bus

def judge_names(state):
    _,subs,_=state
    listeners=[n for topic,names in subs if topic==TOPIC for n in names]
    return {n for n in listeners if 'judge' in n.lower()}

def connected_source(bus):
    return {e[1] for e in bus if len(e)>4 and e[4]==TOPIC}

def connected_strict(bus):
    """Six-field NAME-based fixture only; not universal ROS bus schema."""
    return {e[1] for e in bus if isinstance(e,(list,tuple)) and len(e)>=6
            and isinstance(e[1],str) and e[2] in ('o','b') and e[4]==TOPIC and e[5] is True}

def judge_listening(world,strict=True,fail_code=False):
    master=Master(world)
    judges=judge_names(master.getSystemState())
    if not judges:return False,False,'no registered judge'
    code,_,bus=FakeProxy(world,master.lookupNode('/krpc_api_node')).getBusInfo('/synthetic_user')
    if fail_code or code!=1:return False,True,'non-success bus code'
    connected=(connected_strict if strict else connected_source)(bus)
    missing=judges-connected
    return not missing,True,'ready' if not missing else 'missing connection'

def adaptive_wait(world,entry=0,period=.2,error_at=None,code_error=False):
    """Ready check precedes the adaptive timeout, matching supplied order.
    Elapsed time is since entry, not registration. Error applied near a poll.
    No actual sleeps/RPCs, so this is NOT a wall-time guarantee.
    """
    if not all(map(isfinite,(world.registration,world.connection,entry,period))) or period<=0 or period<.01 or world.connection<world.registration:
        raise ValueError('invalid synthetic timestamps')
    records=[]
    for i in range(ceil(45/period)+3):
        dt=i*period;world.time=entry+dt
        err=error_at is not None and abs(dt-error_at)<period/2-1e-10
        try:
            if err and not code_error:raise RuntimeError('synthetic query exception')
            ready,seen,detail=judge_listening(world,fail_code=err and code_error)
        except RuntimeError:
            ready,seen,detail=False,False,'query exception'
        limit=45 if seen else 5
        records.append((dt,seen,ready,limit,detail))
        if ready or dt>=limit-1e-9:
            return world.time,ready,limit,records
    raise AssertionError('unexpected unbounded teaching loop')

def register_only(world,entry=0,period=.2):
    for i in range(ceil(5/period)+3):
        dt=i*period;world.time=entry+dt
        if judge_names(Master(world).getSystemState()) or dt>=5-1e-9:return world.time
    raise AssertionError('invalid loop')

class ToyTopic:
    """Latest-item latch illustration; event IDs A/B, not mission messages."""
    def __init__(self,latched=False):
        self.latched=latched;self.last=None;self.live=False;self.observed=[]
    def publish(self,item):
        if self.latched:self.last=item
        if self.live:self.observed.append(item)
    def connect(self):
        self.live=True
        if self.latched and self.last is not None:self.observed.append(self.last)

def deliver(world,time):
    world.time=time
    return world.connected()

def relative_seconds(a,b):
    return (datetime.fromisoformat(b)-datetime.fromisoformat(a)).total_seconds()

def score(B,T,budget=300):
    if not 0<=T<=budget or budget<=0 or B<0:raise ValueError('invalid illustrative valid-run input')
    return B*(1+(budget-T)/budget)

def main():
    print('Synthetic gate delay sweep (registration present at gate entry):')
    for con,expected,ready in [(0,0,True),(3.7,3.8,True),(10,10,True),(30,30,True),(60,45,False)]:
        w=World(connection=con);t,r,limit,trace=adaptive_wait(w)
        assert isclose(t,expected) and r==ready and limit==45
        assert deliver(w,t)==ready
        print(f' delay={con:>4} s | returned {t:5.1f} | {trace[-1][-1]:>18} | toy delivery={deliver(w,t)}')
    assert isclose(relative_seconds('2026-01-01T16:11:18.996','2026-01-01T16:11:22.656'),3.66)
    assert isclose(relative_seconds('2026-01-01T16:35:42.705','2026-01-01T16:35:48.044'),5.339)
    assert isclose(score(90,256.3),103.11)
    assert isclose(225.4-222.3,3.1)
    assert isclose(1.8-(-2.4),4.2)
    assert isclose(45/.36,125) and isclose(180*.36,64.8)
    t,ready,limit,trace=adaptive_wait(World(4,20))
    assert t==20 and ready and trace[0][3]==5 and next(r for r in trace if r[1])[0]==4
    assert adaptive_wait(World(4,20),error_at=10)[:3]==(10,False,5)
    assert adaptive_wait(World(4,20),error_at=10,code_error=True)[:3]==(20,True,45)
    assert adaptive_wait(World(6,7))[:3]==(5,False,5)
    assert adaptive_wait(World(4,48))[:3]==(45,False,45)
    assert adaptive_wait(World(5,5))[:3]==(5,True,45) # ready before timeout
    assert adaptive_wait(World(0,45))[:3]==(45,True,45)
    assert adaptive_wait(World(0,3.7),entry=4)[:3]==(4,True,45)
    w=World(0,3.7);assert not deliver(w,register_only(w))
    w=World(0,3.7,disconnect=3.9);t,ready,_,_=adaptive_wait(w)
    assert ready and not deliver(w,t+.2) # non-atomic check and send
    rows=[[1,JUDGE,'i','TCPROS',TOPIC,True],[2,JUDGE,'o','TCPROS',TOPIC,False],
          [3,JUDGE,'o','TCPROS',TOPIC]]
    assert JUDGE in connected_source(rows) and JUDGE not in connected_strict(rows)
    assert JUDGE in connected_strict([[1,JUDGE,'o','TCPROS',TOPIC,True]])
    for latch,expected in [(False,[]),(True,['A'])]:
        q=ToyTopic(latch);q.publish('A');q.connect();assert q.observed==expected
    q=ToyTopic(True);q.publish('A');q.publish('B');q.connect();assert q.observed==['B']
    assert isclose(score(150,157.54),221.23) and isclose(score(150,147.6),226.2)
    assert isclose(score(150,147.6)-score(150,157.54),4.97)
    assert isclose((226.2-221.23)/.5,157.54-147.6)
    assert isclose(10/(226.2-197.7)*100,35.087719298)
    print('PASS: discrete boundaries, thrown vs non-success, deadline counterexamples, stale-check race, fixture bus rows, toy latching, score arithmetic.')
    rng=random.Random(43)
    for _ in range(1000):
        r=rng.uniform(0,8);c=r+rng.uniform(0,60);e=rng.uniform(0,4);step=.2
        w=World(r,c);t,ok,limit,trace=adaptive_wait(w,entry=e,period=step)
        assert ok==deliver(w,t) # only in stable instantaneous ideal model
        assert t-e<=45+step+1e-9
        assert all(not z[2] and z[0]<z[3] for z in trace[:-1])
        if not ok:assert trace[-1][0]>=limit-1e-9
        if ok:assert t>=c-1e-9
    print('PASS: 1,000 seeded ideal timing cases. These are synthetic tests, not source-reported flight results.')
if __name__=='__main__':main()
