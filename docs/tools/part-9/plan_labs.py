"""Recompute every number the Part 9 lesson quotes. Standard library only."""
import math, random, statistics, sys, types
import evidence_model as m

def close(got, want, tol, label):
    assert abs(got - want) <= tol, f'{label}: {got} != {want}'

# clock recovery
close(12 + 5000 / 190, 38.3, .05, 'line 5000')
assert (60 - 12) * 190 == 9120
clean = m.clock_run()
assert clean['worst'] < 1e-9
close(m.clock_run(drop_at=100, drop=2)['worst'], m.drop_error(2, 100), .01, 'gap')
close(m.WINDOW / m.RATE, 21, .1, 'window')
close(m.clock_run(every=25)['worst'], 39, .6, 'sparse anchors')
bad = 0
for seed in range(1, 21):
    loc = m.path(seed=seed)
    ib2 = [(i / 190, tuple(round(v, 4) for v in loc[i])) for i in range(0, len(loc), 190)]
    rate, t_first, anchors = m.fit(loc, ib2)
    close(rate, 190, 1e-9, 'rate unchanged by bad middle anchors')
    bad += sum(abs(i / 190 - t) > 0.05 for t, i in anchors)
assert bad == 59, bad

# the mock judge's test poses
assert 3 * (6 + 8 + 10 + 12) == 108 and 108 * 60 == 6480
close(m.lv3_distance_share() * 6480, 79, .5, 'Lv3 by distance')

# the fake world
assert m.tick_plan(10, 30, 1) == (26, 25.0) and len(m.judge_samples(1.0, .01)) == 26
close(math.sqrt(2) * .0004 / .01 * 1000, 56.6, .05, 'wobble')

# batches
for n, se in ((3, 6.5), (10, 3.6), (128, 1.0)):
    close(8 * math.sqrt(2 / n), se, .05, 'SE')
close(m.power(128, 8, 2), .52, .005, 'power at 128')
assert m.n_for(8, 2) == 252 and m.n_for(15, 2) == 883
close(240 * 15 / 8 / 60, 7.5, 1e-9, 'batch lo'); close(240 * 30 / 8 / 60, 15, 1e-9, 'batch hi')
close(4.74 * 130 / 300, 2.05, .005, 'W10')
close(8 * math.sqrt(2 / 32), 2.0, 1e-9, 'lab b'); close(m.power(32, 8, 2), .17, .005, 'lab b power')

# noise floors
close(m.sigma_a(.25) * 1000, 33.3, .05, 'A'); close(m.sigma_a(.5) * 1000, 8.33, .005, 'A half')
close(m.sigma_b(1) * 1000, 2.40, .005, 'B'); close(m.estimator_noise('C', 1) * 1000, .58, .005, 'C')
close(m.sigma_a(.25) / m.sigma_b(1), 14, .15, 'A over B'); close(m.sigma_b(1) / m.sigma_a(1), 1.155, .001, 'same span')
close(m.sigma_a(.25) / math.sqrt(5) * 1000, 14.9, .05, 'five')
rng = random.Random(0); H = round(.25 * 190); offs = [round(d * 190) for d in (-.2, -.1, 0, .1, .2)]
assert len({200 + o + k for o in offs for k in (-H, 0, H)}) == 15
five = []
for _ in range(4000):
    x = [rng.gauss(0, m.SIGMA_P) for _ in range(400)]
    five.append(sum((x[200+o+H] - 2*x[200+o] + x[200+o-H]) / (H / 190)**2 for o in offs) / 5)
close(statistics.pstdev(five) * 1000, 14.9, .6, 'five, simulated')
close(m.lag_mean(1, .01) * 1000, 177.4, .05, 'lag')
for force, want in ((.181, 56), (.071, 22)):
    close(force / m.MASS * 1000, want, .5, 'own thrust')
close(.142 / m.MASS * 1000, 44, .3, 'pulse'); close(.0119 / m.MASS * 1000, 3.7, .01, 'baseline')
top = [max(math.sqrt(sum(rng.gauss(0, 1)**2 for _ in range(3))) for _ in range(40)) for _ in range(4000)]
close(statistics.mean(top) * 27, 87, 2, 'three-axis noise maximum')
close(27 * math.sqrt(2 * math.log(40)), 73, .5, 'notes maximum')

# leg_speed's restore loop: a crash ends it; a clean finish leaves the last override set
g = types.SimpleNamespace(V=1)
for over in (2, 3):
    g.V = 1
    g.V = over
assert g.V == 3
close(.1 + .5 / 50, .11, 1e-9, 'offset')
close(math.sqrt(6) * .85 / .25 * 3.216 / 1000 * 1000, 26.8, .05, 'lab c')

print('PASS: every quoted number recomputes.')
