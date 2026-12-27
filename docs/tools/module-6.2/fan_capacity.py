"""How hard can Int-Ball2's eight fans push in each direction?

Linear program: largest pure force (zero torque about the body origin) with every fan in 0..0.06 N.
Fan positions, thrust vectors, fan limit, mass and inertia are copied from JAXA's public simulator
(github.com/jaxa/int-ball2_simulator, commit e88db9d, sim.yaml and ctl.yaml).
This is an upper bound: a real allocator can deliver less. Needs numpy and scipy.
"""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import linprog

FMAX, MASS, INERTIA = 0.06, 3.216, 0.0136
a, b, c = 0.754180198, 0.414799109, 0.509071634
POS_SIGN = [(1,1,1),(1,-1,1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,1,1),(-1,-1,1),(-1,-1,-1)]
VEC_SIGN = [(-1,-1,-1),(-1,1,-1),(-1,1,1),(-1,-1,1),(1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)]
POS = np.array([(0.045*x, 0.070*y, 0.0555*z) for x, y, z in POS_SIGN])
VEC = np.array([(a*x, b*y, c*z) for x, y, z in VEC_SIGN])
TRQ = np.cross(POS, VEC)

def capacity(direction, torque=False):
    """Largest force (N) along direction, or torque (N·m) about it with zero net force."""
    d = np.asarray(direction, float); d /= np.linalg.norm(d)
    A = np.zeros((6, 9)); A[:3, :8] = VEC.T; A[3:, :8] = TRQ.T
    A[3:6 if torque else 3, 8] = -d if torque else 0
    if not torque:
        A[:3, 8] = -d
    r = linprog([0]*8 + [-1], A_eq=A, b_eq=[0]*6, bounds=[(0, FMAX)]*8 + [(0, None)], method='highs')
    assert r.success, r.message
    return float(r.x[8])

def direction(az, el):
    az, el = np.radians(az), np.radians(el)
    return (np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el))

def main():
    grid = [[round(capacity(direction(az, el)), 5) for az in range(0, 360, 5)] for el in range(-90, 91, 5)]
    rng = np.random.default_rng(1)
    D = rng.normal(size=(20000, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
    C = np.array([capacity(d) for d in D])
    need = 0.034 * MASS
    out = {
        'mass_kg': MASS,
        'axis_N': {k: capacity(v) for k, v in (('x', (1,0,0)), ('y', (0,1,0)), ('z', (0,0,1)))},
        'torque_Nm': {k: capacity(v, True) for k, v in (('x', (1,0,0)), ('y', (0,1,0)), ('z', (0,0,1)))},
        'min_N': float(C.min()), 'median_N': float(np.median(C)), 'max_N': float(C.max()),
        'need_N': need, 'share_at_full': float((C >= need).mean()), 'share_at_80pct': float((0.8*C >= need).mean()),
        'xy_ring_N': [round(capacity(direction(az, 0)), 5) for az in range(0, 360, 3)],
        'grid_el_az_N': grid,
    }
    Path(__file__).resolve().parents[1].joinpath('reference/fan-capacity.json').write_text(json.dumps(out) + '\n')
    print('axis N', {k: round(v, 3) for k, v in out['axis_N'].items()})
    print('turn accel at full torque', {k: round(v/INERTIA, 3) for k, v in out['torque_Nm'].items()})
    print('min/median/max N', round(out['min_N'], 3), round(out['median_N'], 3), round(out['max_N'], 3))
    print('directions able to give', round(need, 3), 'N: full', round(out['share_at_full'], 3), '80%', round(out['share_at_80pct'], 3))

if __name__ == '__main__':
    main()
