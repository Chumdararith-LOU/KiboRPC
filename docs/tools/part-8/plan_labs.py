"""Recompute every number the Part 8 lesson quotes. Standard library only."""
import math
import shove_model as m

def close(got, want, tol, label):
    assert abs(got - want) <= tol, f'{label}: {got} != {want}'

# fan capacities from JAXA's public matrices
for name, u in (('nose', (1, 0, 0)), ('z', (0, 0, 1)), ('y', (0, 1, 0))):
    close(m.force_capacity(u), m.CAP[name], .0005, 'capacity ' + name)
close(m.weakest_force(1.0)[0], m.CAP['weak'], .0002, 'weakest')
for name, ratio in (('z', 1.16), ('y', 1.43), ('weak', 2.0)):
    close(m.PEAK / m.CAP[name], ratio, .006, 'ratio ' + name)
close(m.capacity([0, 0, 0, 0, 0, 1]), .00819, .00001, 'Tz')
close(m.capacity([0, 0, 0, 1, 0, 0]), .00303, .00001, 'Tx')
assert [i for i, f in enumerate(m.allocate([0, 0, 0, 0, 0, 1])) if f > 0] == [0, 3, 6, 7]
close(1 / m.share_that_holds(), 180, 6, 'one direction in 180')
# every direction that holds is within 9 degrees of the nose or tail
for i in range(-90, 91):
    for j in range(0, 360, 2):
        a, b = math.radians(i), math.radians(j)
        u = (math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a))
        if m.LOAD_MAX * m.force_capacity(u) >= m.PEAK:
            assert math.degrees(math.acos(min(1, abs(u[0])))) <= 9, u

# gravity
close(math.sqrt(2 * 6.754 ** 2 + 7.075 ** 2), 11.9, .05, 'baseline norm')
assert 39 + 27 + 35 == 101
close(101 / 15, 6.7, .04, 'per run')
close(101 / 15 * 4 / 200, .13, .006, 'active share')
close(.02 * m.MASS * 1000, 64.3, .05, 'integral')
close(64.3 / 11.9, 5.4, .01, 'integral ratio')
close(math.sqrt(3) * m.PEAK, .25, .006, 'three axes')

# draft and clocks
close(m.drag_square(.25) * 1000, 1.4, .01, 'square')
close(m.drag_table(.25) * 1000, 3.8, .001, 'table')
close(m.PEAK / m.drag_table(1.1), 5.2, .05, 'margin worst')
close(m.PEAK / m.drag_table(.25), 37, .5, 'margin typical')
close(300 / .36, 833, .5, 'wall s')
close(m.clock(.36, 12)[0], 13.9, .05, 'wall min')
close(m.clock(.36, 12)[1], 259, .3, 'sim s')
close(22 / 30, .73, .005, 'hold lo'); close(27 / 30, .90, .005, 'hold hi')

# noise and excursion
close(.017 / m.MASS * math.sqrt(.002 * 3) * 1000, .41, .005, 'noise')
close(.14 * 3 / m.MASS * 1000, 131, .6, 'pulse dv')
during, v, after, total = m.excursion(.14, 16, 'y')
close(during, 1.81, .006, 'during'); close(v, .23, .005, 'speed'); close(after, .87, .005, 'after'); close(total, 2.67, .005, 'total')
for d, t in (('z', 21), ('y', 14), ('weak', 9)):
    close(m.longest_survived(.14, d), t, .3, 'longest ' + d)
close(m.braking(.25, 'weak')[0], 11.9, .05, 'brake max')
close(m.excursion(.14, 16, 'weak')[1], .36, .005, 'long speed')
close(m.braking(.36, 'weak')[0], 17, .25, 'long stop')
close(m.braking(.17, 'weak')[0], 8.1, .02, 'w11 t'); close(m.braking(.17, 'weak')[1], .69, .005, 'w11 d')
close(m.excursion(.14, 3, 'weak')[1], .07, .003, 'w11 added')

# caps and margins
close(math.sqrt(.95), .9747, .00005, 'duty')
close(.95 * m.CAP['y'] * 1000, 94.6, .05, 'y at cap')
close(.38 * m.CAP['weak'] * 1000, 27, .05, 'push share'); close(27 / 11.9, 2.3, .04, 'times baseline')
close(12 + 1.05 * 274 + 15, 314.7, .01, 'w4'); close(1.03 * 274 + 6, 288.2, .03, 'v18')

# spin
close(m.spin_drift(.05, 'x'), .57, .01, 'spin x'); assert m.spin_drift(.05, 'x') < .6
close(m.spin_drift(.163, 'x'), 6, .02, 'gate')
close(.05 - m.ALPHA['x'] * .1, .037, .0005, 'safe bound')
close(.57 * .00819 / m.ALPHA['z'], .01304, .00002, 'implied inertia')
close(1 - .01304 / .0136, .04, .002, 'inertia gap')

# budget, judge, money
close(.9 / (6 / 200), 30, 1e-6, 'per hand-back')
close(15 / 3.7, 4, .06, 'wait margin')
loss, net, be = m.fix_value(200, 55, 1.5)
close(loss, .275, 1e-9, 'loss'); close(net, -1.2, .03, 'net'); close(be, 37, .4, 'break-even')
close(200 / be, 5.4, .06, 'times too rare')
close(1 / m.upper95(1, 200), 36, .5, 'upper bound')
close(.005 * 59, .295, 1e-9, 'extra loss')
close(1 - .995 ** 10, .05, .002, 'round risk'); close(1 - .99 ** 10, .10, .005, 'round risk 2')

# new evidence
for base, t, want in ((110, 105.21, 181.42), (130, 120.25, 207.89), (150, 157.54, 221.23)):
    close(m.score(base, t), want, .006, 'score')
close(937 / (105.21 + 120.25 + 157.54), 2.4, .06, 'solve rate')
assert 256 + 295 + 386 == 937
close(.43 ** 2 / (2 * .021), 4.4, .005, 'stop distance')
assert sum((0, 0, 2, 2, 1, 1, 1, 4, 3, 2, 2, 3, 4, 2, 0)) == 27
close((157.9 + 175.9 + 187.6) / 3, 173.8, .05, 'v26 mean'); close((159.0 + 172.7 + 185.6) / 3, 172.4, .05, 'fly mean')

# the worked labs
_, v10, after10, total10 = m.excursion(.14, 10, 'y')
close(total10, 1.04, .006, 'lab a'); close(v10, .14, .002, 'lab a v'); close(after10, .34, .008, 'lab a slide')
close(.17 / .036, 4.7, .03, 'lab b'); close(.17 ** 2 / .072, .40, .002, 'lab b d'); close(.34 ** 2 / .072, 1.60, .01, 'lab b2')
close(math.degrees(.105), 6.0, .02, 'lab c')
assert m.fix_value(400, 40, .4)[0] == .1 and round(m.fix_value(400, 40, .4)[1], 3) == -.3 and round(m.fix_value(400, 40, .4)[2]) == 100

print('PASS: every quoted number recomputes; capacities match the public fan matrices.')
