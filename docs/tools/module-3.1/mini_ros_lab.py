"""Independent tiny ROS teaching model. Not a ROS implementation."""
from dataclasses import dataclass, field
from collections import Counter, deque
import math
import random

@dataclass
class Master:
    registered: dict = field(default_factory=dict)
    def subscribe(self, subscriber):
        self.registered.setdefault(subscriber.topic, {})[subscriber.name] = subscriber
    def get_system_state(self, topic):
        return set(self.registered.get(topic, {}))

@dataclass
class Subscriber:
    name: str
    topic: str
    received: list = field(default_factory=list)
    def callback(self, publisher, message):
        self.received.append((self.topic, publisher, message))

class Publisher:
    def __init__(self, master, name, topic, latched=False):
        self.master, self.name, self.topic = master, name, topic
        self.latched, self.last, self.live = latched, None, set()
    def get_bus_info(self):
        return set(self.live)
    def connect(self, name):
        if name not in self.master.get_system_state(self.topic):
            raise ValueError("Register first")
        if name in self.live:
            return
        self.live.add(name)
        if self.latched and self.last is not None:
            self.master.registered[self.topic][name].callback(self.name, self.last)
    def disconnect(self, name):
        self.live.discard(name)
    def publish(self, message):
        if self.latched:
            self.last = message
        for name in sorted(self.live):
            self.master.registered[self.topic][name].callback(self.name, message)
        return len(self.live)
    def gated_publish(self, required, message):
        if required and required <= self.get_bus_info():
            return self.publish(message)
        return 0

def gate(registered, delay, long=45., short=5.):
    budget = long if registered else short
    return min(budget, delay), delay <= budget

def queue(n, capacity):
    q = deque(maxlen=capacity)
    for i in range(1, n+1):
        q.append(i)
    return list(q)

def setup(latched=False):
    m = Master()
    sub = Subscriber('/judge', '/gs/data')
    m.subscribe(sub)
    pub = Publisher(m, '/krpc_api_node', '/gs/data', latched)
    return m, pub, sub

def main():
    m,p,s = setup()
    assert m.get_system_state('/gs/data') == {'/judge'}
    assert not p.get_bus_info()
    assert p.publish('Mission Start') == 0
    p.connect('/judge')
    assert s.received == []
    assert p.gated_publish({'/judge'}, 'Mission Start') == 1
    assert s.received == [('/gs/data','/krpc_api_node','Mission Start')]
    print('Lab E: early unlatched publish lost; connection-gated publish delivered.')
    p.disconnect('/judge')
    assert p.publish('other') == 0 and len(s.received) == 1

    m,p,s = setup(True)
    p.publish('older state')
    p.publish('Mission Start')
    p.connect('/judge')
    assert s.received == [('/gs/data','/krpc_api_node','Mission Start')]
    print('Lab E: hypothetical latching replays only the latest message.')

    other = Publisher(m, '/other_example', '/gs/data')
    other.connect('/judge')
    other.publish('demo')
    assert Counter((topic,caller) for topic,caller,_ in s.received) == {
        ('/gs/data','/krpc_api_node'): 1, ('/gs/data','/other_example'): 1}
    print('Two publishers: both received; callerid grouping verified.')

    for delay in (0,3.7,10,30,60):
        t,ok = gate(True,delay)
        print(f'Gate (registered): delay={delay:4.1f} s, send={t:4.1f} s, delivered={ok}')
        assert ok == (delay <= 45)
    assert gate(False,10) == (5.,False)
    assert queue(5,1) == [5] and queue(5,3) == [3,4,5]
    assert math.isclose(22.656-18.996,3.660)
    assert math.isclose(50*1,50) and math.isclose(1000/50,20)
    assert math.isclose(100/.36,277.77777777777777)
    assert math.isclose(30*.36,10.8)
    rng = random.Random(31)
    for _ in range(1000):
        registered = rng.choice([False,True])
        delay = rng.uniform(0,120)
        t,ok = gate(registered,delay)
        budget = 45 if registered else 5
        assert 0 <= t <= budget
        assert ok == (delay <= budget)
        n,c = rng.randrange(1,150),rng.randrange(1,30)
        q = queue(n,c)
        assert q == list(range(max(1,n-c+1),n+1))
    print('PASS: 1,000 seeded gate/queue model cases, timing arithmetic and race tests.')

if __name__ == '__main__':
    main()
