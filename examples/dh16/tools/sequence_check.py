"""Sample nominal drive extraction in the open-hand pose. Run after poses.py."""
from itertools import combinations, product
import math

from poses import ROOT, OUT, SOURCE, EPS_VOLUME, cq, forward, place, read, write, need
from drives import build

# The controller leads and tendons have been unplugged. Each stage starts
# where the previous one ended. No palm mounting screws are removed.
STAGES = ('remove_lid_screws', 'lift_lid', 'lift_drive_bank', 'spread_modules')
ZERO = (0., 0., 0.)


def stage_delta(part, stage):
    key = part['id']
    if stage == 0 and key.startswith('VLock'):
        return (0., 0., -90.)
    if stage == 1 and key == 'VLid':
        return (0., 0., -57.)
    if stage == 2 and (part['channel'] >= 0 or key.startswith('VIO')):
        return (0., 0., -24.)
    if stage == 3:
        if key.startswith('VIO'):
            return (math.copysign(34., part['shape'].Center().x), 0., 0.)
        if part['channel'] >= 0:
            return (part['move'][0], 0., 0.)
    return ZERO


def check():
    parts = build()
    rows = read(SOURCE/'kinematics.json')['parts']
    matrices = forward(rows, read(OUT/'poses.json')['open']['angles'])
    reference = {r['key'] for r in rows}
    ref_shapes = {k:cq.importers.importStep(str(SOURCE/'parts'/(k+'.step'))).val()
                  for k in reference}
    fixed = {r['id']:place(ref_shapes[r['key']], matrices[r['id']]) for r in rows}
    extra = {p['id']:p['shape'] for p in parts}
    shapes = {**fixed, **extra}
    pairs = list(combinations(extra, 2)) + list(product(extra, fixed))
    bounds = {k:s.BoundingBox() for k,s in shapes.items()}
    cache = {}
    fractions = [1/240, 1/60, 1/24] + [i/12 for i in range(1,13)]
    summary = dict(pose='v2/poses.json open', units='mm',
                   motion='Cumulative stage offsets. All active parts share the same fraction within each stage.',
                   method='All added/added and added/hand pairs. Cache by relative translation, AABB then exact B-rep common volume. Tangency allowed.',
                   exclusions='Disconnected leads and tendons, tooling, screw thread engagement, tolerances and continuous sweeps. Drive shafts held at nominal CAD orientation.',
                   volume_threshold_mm3=EPS_VOLUME, samples=0, pairs_per_sample=len(pairs),
                   exact_checks=0, fractions=fractions, stages=[], interferences=[])

    def measure(a, b, d):
        # Relative translation d = T(a) - T(b) keeps b fixed at CAD origin.
        x, y = bounds[a], bounds[b]
        for k, dx in zip('xyz', d):
            if (getattr(x,k+'max')+dx <= getattr(y,k+'min')+1e-7 or
                getattr(y,k+'max') <= getattr(x,k+'min')+dx+1e-7):
                return 0.
        summary['exact_checks'] += 1
        volume = shapes[a].translate(d).intersect(shapes[b]).Volume()
        need(math.isfinite(volume) and volume >= -EPS_VOLUME, (a,b,d,volume))
        return volume

    def sample(offsets, name, progress):
        summary['samples'] += 1
        for a,b in pairs:
            d = tuple(i-j for i,j in zip(offsets[a],offsets[b]))
            key = a,b,d
            if key not in cache:
                cache[key] = measure(a,b,d)
            volume = cache[key]
            if volume > EPS_VOLUME:
                hit = dict(stage=name, fraction=progress, pair=[a,b], common_mm3=round(volume,6))
                summary['interferences'].append(hit)
                print(hit, flush=True)

    offsets = dict.fromkeys(shapes, ZERO)
    sample(offsets, 'installed', 0.)
    for i,stage in enumerate(STAGES):
        delta = {p['id']:stage_delta(p, i) for p in parts}
        delta = {k:v for k,v in delta.items() if v != ZERO}
        need(len(delta)==[6,1,50,44][i], (stage,len(delta)))
        for progress in fractions:
            frame = offsets.copy()
            for k,v in delta.items():
                frame[k] = tuple(a+progress*b for a,b in zip(offsets[k], v))
            sample(frame, stage, progress)
        offsets = frame
        summary['stages'].append(dict(name=stage, delta_mm=delta))
        print(stage, summary['exact_checks'], 'cumulative exact tests', flush=True)
    summary['distinct_relative_checks'] = len(cache)
    summary['passed'] = not summary['interferences']
    write(OUT/'sequence-check.json', summary)
    need(summary['passed'], 'See v2/sequence-check.json')
    print(summary['samples'], 'samples passed')


if __name__ == '__main__':
    check()
