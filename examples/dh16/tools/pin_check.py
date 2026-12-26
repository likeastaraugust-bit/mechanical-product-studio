"""Nominal CAD check for the isolated straight index-finger assembly sequence."""
from itertools import combinations
from math import ceil, dist

from poses import OUT, SOURCE, box_gap, cq, forward, need, place, read, write

# World frame (mm), absolute offsets relative to mounted zero-angle placements.
FINGER = ("I1", "I1p", "I2", "I2p", "I3", "I3p")
START = {k: (30 if k.endswith("p") else 0, 21*int(k[1]), 0) for k in FINGER}
START["P"] = (0, 0, 0)
STEPS = [
    (FINGER, (0, -21, 0)),
    (("I1p",), (-30, 0, 0)),
    (FINGER[2:], (0, -21, 0)),
    (("I2p",), (-30, 0, 0)),
    (FINGER[4:], (0, -21, 0)),
    (("I3p",), (-30, 0, 0)),
]
PITCH = .15


def check():
    rows = read(SOURCE / "kinematics.json")["parts"]
    zero = forward(rows, [[0]*4]*5)
    parts = {}
    for row in rows:
        k = row["id"]
        if k in START:
            local = cq.importers.importStep(str(SOURCE / "parts" / (row["key"]+".step"))).val()
            need(local.isValid(), k)
            parts[k] = place(local, zero[k])
    need(set(parts) == set(START), "Check instance IDs")
    pairs = list(combinations(parts, 2))
    base = dict(START)
    report = []
    cache = {}
    exact = 0
    # Cache a body pair in the frame of the first. All motions are translations.
    for step, (moving, shift) in enumerate(STEPS, 1):
        length = dist((0, 0, 0), shift)
        n = ceil(length/PITCH)
        least = float("inf")
        hits = []
        for i in range(n+1):
            loc = dict(base)
            for k in moving:
                loc[k] = tuple(round(v+d*i/n, 8) for v,d in zip(base[k],shift))
            for a,b in pairs:
                delta = tuple(round(y-x, 8) for x,y in zip(loc[a],loc[b]))
                key = (a,b,delta)
                if key not in cache:
                    r = parts[b].translate(delta)
                    lb = box_gap(parts[a].BoundingBox(), r.BoundingBox())
                    # Keep the lower bound only for clearly distant solids.
                    if lb > .5:
                        cache[key] = (lb, 0)
                    else:
                        exact += 1
                        gap = parts[a].distance(r)
                        volume = parts[a].intersect(r).Volume() if gap < 1e-6 else 0
                        cache[key] = (gap, volume)
                gap, volume = cache[key]
                if gap < least:
                    least, nearest = gap, (a,b,i)
                if gap < 1e-6:
                    hits.append(dict(pair=[a,b], station=i, overlap_mm3=round(volume,7)))
        base = loc
        # At any intermediate station a relative translation differs from the
        # nearest sample by at most half the pitch. Pair distance is 1-Lipschitz.
        bound = least-length/(2*n)
        report.append(dict(step=step, moving=moving, shift_mm=shift,
                           samples=n+1, closest_pair_and_station=nearest,
                           min_sampled_separation_or_lower_bound_mm=round(least,6),
                           estimated_path_lower_bound_mm=round(bound,6),
                           contacts_or_intersections=hits))
        print(step, least, nearest, len(hits), flush=True)
    need(all(p == (0,0,0) for p in base.values()), "Assembly did not return to datum")
    ok = all(not r["contacts_or_intersections"] and r["estimated_path_lower_bound_mm"]>0
             for r in report)
    write(OUT / "pin-check.json", dict(
        passed=ok, offsets_at_start_mm=START, zero_angle_end=True, steps=report,
        station_pitch_mm=PITCH, samples_with_shared_endpoints=sum(r["samples"] for r in report),
        distinct_stations_in_order=1+sum(r["samples"]-1 for r in report),
        pairs_per_station=len(pairs), distinct_pair_offsets=len(cache),
        occ_distance_queries=exact,
        method="All pairs, relative translation cache, conservative AABB separation if >0.5 mm, OCC B-rep distance otherwise. Check common volume at zero distance. Subtract half station pitch from sampled minimum to bound gaps for straight translations.",
        limits="Isolated P, I1..3, I1p..3p, nominal STEP only. Excludes other fingers, drive, tools, handling, tolerances, pin retention and access in a complete hand. Lower bounds are numerical estimates, not certified metrology."))
    need(ok, "See pin-check.json")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    check()
