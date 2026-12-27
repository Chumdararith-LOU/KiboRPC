"""Recompute the numbers quoted in the Part 7 lesson and run each logic model."""
import math
import flow_model as f

def close(got, want, tol, what):
    assert abs(got - want) <= tol, f'{what}: got {got}, lesson says {want}'

def main():
    close(f.still_noise() * 1000, 2.40, .005, 'stillness noise')
    close(f.still_noise_mc() * 1000, 2.40, .02, 'stillness noise, Monte Carlo')
    close(30 / (f.still_noise() * 1000), 12.5, .05, 'margin')
    close(12 / 300, .04, 1e-12, 'old startup share')
    # go-home, lab A
    close(f.go_home(230, 30, 28, 'fan')[0], 296.9, 1e-9, 'lab A fan')
    close(f.go_home(230, 30, 28, 'jaxa')[0], 300.07, .005, 'lab A jaxa')
    assert not f.go_home(230, 30, 28, 'fan')[1] and f.go_home(230, 30, 28, 'jaxa')[1]
    # start
    assert 10 + 10 + 30 + 45 + 30 == 125
    close(720 * .36, 259, .5, 'simulated seconds in 12 min')
    close(f.startup(.5), 190, 1e-9, 'lab D')
    # stillness lab and stock move
    close(12 / .5, 24, 1e-9, 'lab B')
    close(f.profile_time(6.39, .2, .01) + math.radians(179) / .4363 + .4363 / .18, 61.5, .05, 'goal leg estimate')
    close(1.5 * 61.534 + 15, 107.3, .05, 'goal timeout before clamp')
    assert f.move_timeout(61.534) == 100 and f.move_timeout(f.profile_time(4, .2, .01)) == 75
    close(0.9 * 200 / 6, 30, 1e-9, 'points per hand-back')
    assert 100 * 99 // 10000 == 0
    close(1.5 / .1, 15, 1e-9, 'teaser ratio')
    # logic models
    assert f.stop_race('between', False) == 'push' and f.stop_race('between', False, True) == 'zero'
    assert f.stop_race('between', True) == 'jaxa'
    assert f.stop_race('before', False) == 'zero' and f.stop_race('after', False) == 'zero'
    assert f.stop_race_threads(False) == 'push' and f.stop_race_threads(True) == 'zero'
    assert f.finish_twice((False, True)) == 0 and f.finish_twice((True, True)) == 1
    pause, err, abort = f.guards(.08, .40, 5)
    assert not pause and not abort
    close(err, .41, .005, 'sideways example')
    lost = f.pending('rejected', flyback_aborts=True)
    assert lost['logged'] == 3 and not lost['recorded']
    assert f.pending('silent') == {'logged': 0, 'flown_back': False, 'recorded': True}
    assert f.pending('rejected', 'already')['flown_back'] is False
    assert f.arrival(0, 1.5, 0) <= 5 < f.arrival(4, 1.5, 0) <= 8
    print('PASS: every quoted number recomputes; logic models behave as the lesson says.')

if __name__ == '__main__':
    main()
