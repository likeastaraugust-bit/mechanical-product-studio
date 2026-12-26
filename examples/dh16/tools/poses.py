"""Generate DH16-R2 six-channel demonstration poses and check their CAD samples.

Run with the project CadQuery environment: python examples/dh16/tools/poses.py
The browser traverses these same angle segments with a monotonic time warp.
"""
from itertools import combinations, product
from pathlib import Path
import math
import sys

import numpy as np
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "v2"
SOURCE = ROOT / "sample/output"
sys.path.insert(0, str(ROOT.parents[1] / ".agents/skills/dexterous-hand-studio/scripts"))
from hand import cq, design, forward, need, place, read, write
from drives import build as drive_parts, SPOOL_RADIUS

# Fixed ratios are a kinematic design target. No claim of force-controlled closure.
LONG = (44.1, 64.8, 36.0)
THUMB = (46.8, 40.5, 36.0)
# L / R / M / I amplitudes, T1 opposition (degrees), T2..4 amplitude
CHANNELS = {
    "open":  (.17, .14, .105, .08, 33, .36),
    "curl":  (1.32, 1.31, 1.30, 1.29, 89, .87),
    "point": (1.30, 1.30, 1.30, 0, 88, 1.04),
    "pinch": (.25, .36, .49, 1., 75.6, 1.),
    "pen":   (.30, .40, .50, .935, 83, .81475),
    "cup":   (.78362, .90953, .96927, .90953, 80, .805),
}
PROPS = {
    "pen": dict(center=[4, 88, 70], axis=[1, 0, 0], radius=4.5, length=131),
    "cup": dict(center=[-10, 77, 40], axis=[1, 0, 0], radius=26, length=108),
}
ARM = 4.5
EPS_VOLUME = 1e-4


def angles(channels):
    def scaled(ratio, scale):
        return [round(a * scale, 7) for a in ratio]
    return [scaled(LONG, q) for q in channels[:4]] + [
        [channels[4], *scaled(THUMB, channels[5])]
    ]


def generate():
    poses = {label: dict(angles=angles(q)) for label, q in CHANNELS.items()}
    for label, prop in PROPS.items():
        poses[label]["prop"] = prop
    return poses


def cylinder(center, axis, radius, length):
    start = np.array(center) - np.array(axis) * length / 2
    return cq.Solid.makeCylinder(radius, length, tuple(start), tuple(axis))


def box_gap(a, b):
    """Lower bound on separation of two solids from their world-space AABBs."""
    return math.hypot(*(
        max(0, getattr(a, k+'min')-getattr(b, k+'max'),
             getattr(b, k+'min')-getattr(a, k+'max')) for k in 'xyz'
    ))


def nominal_stroke(q):
    sums = [sum(a) for a in q[:4]] + [q[4][0], sum(q[4][1:])]
    return [round(math.radians(a)*ARM, 4) for a in sums]


def verify(poses, n=12):
    cfg = read(ROOT / "sample/right.json")
    originals, rows = design(cfg)
    saved = read(SOURCE / "kinematics.json")["parts"]
    for row in saved:
        row.pop("color", None)
    need(saved == rows, "Regenerate reference parts before checking motion")
    ref = {}
    for key, original in originals.items():
        step = cq.importers.importStep(str(SOURCE / "parts" / (key+".step"))).val()
        need(step.isValid() and abs(step.Volume()-original.Volume()) < .001, key)
        ref[key] = step
    drives = {p["id"]: p["shape"] for p in drive_parts()}
    drive_boxes = {i:s.BoundingBox() for i,s in drives.items()}
    keys = {r['id']: r['key'] for r in rows}
    pairs = list(combinations(keys, 2)) + list(product(list(keys)[1:], drives))
    cache = {}
    samples = []
    endpoints = {}
    zero = angles((0,)*6)
    for label, pose in poses.items():
        start = zero if label == "open" else poses["open"]["angles"]
        obj = cylinder(**pose["prop"]) if "prop" in pose else None
        obj_box = obj.BoundingBox() if obj is not None else None
        for i in range(n+1):
            u = i/n
            q = [(1-u)*np.array(a)+u*np.array(b) for a,b in zip(start, pose["angles"])]
            w = forward(rows, q)
            actual = {k:place(ref[keys[k]], w[k]) for k in keys}
            boxes = {k:s.BoundingBox() for k,s in actual.items()} | drive_boxes
            actual.update(drives)
            hits = []
            for a,b in pairs:
                if box_gap(boxes[a],boxes[b]) > 0:
                    continue
                rel = np.linalg.inv(w[a]) @ w[b] if b in keys else np.linalg.inv(w[a])
                key = (keys[a], keys.get(b, b), tuple(rel.round(8).ravel()))
                if key not in cache:
                    cache[key] = actual[a].intersect(actual[b]).Volume()
                if cache[key] > EPS_VOLUME:
                    hits.append([a,b,round(cache[key],6)])
            sample = dict(pose=label, fraction=round(u,8), overlaps_mm3=hits)
            if obj is not None:
                # Exact closest distance with AABB pruning. Zero is rejected,
                # even for a tangency, since these are explicitly near-grasps.
                best = math.inf
                for lower, k in sorted((box_gap(box,obj_box),k) for k,box in boxes.items()):
                    if lower >= best:
                        break
                    gap = actual[k].distance(obj)
                    if gap < best:
                        best, closest = gap, k
                sample.update(prop_min_mm=round(best,5), nearest=closest)
            if i == n:
                ep = dict(index_thumb_mm=round(actual["I3"].distance(actual["T4"]),5),
                          ideal_stroke_mm_from_zero=nominal_stroke(q))
                if label == "pinch":
                    d = BRepExtrema_DistShapeShape(actual["I3"].wrapped, actual["T4"].wrapped)
                    need(d.IsDone() and d.NbSolution()>0, "Missing pinch point")
                    ep["closest_points_mm"] = {
                        k:[round(v, 6) for v in point.Coord()]
                        for k,point in (("I3",d.PointOnShape1(1)), ("T4",d.PointOnShape2(1)))
                    }
                if obj is not None:
                    ep["tip_to_prop_mm"] = {k:round(actual[k].distance(obj),5)
                                            for k in ("L3","R3","M3","I3","T4")}
                endpoints[label] = ep
            if hits or sample.get('prop_min_mm',1) <= 0:
                print("Conflict", sample, flush=True)
            samples.append(sample)
        print(label, endpoints[label], flush=True)
    near = {
        "pinch": 0 < endpoints["pinch"]["index_thumb_mm"] < 1.5,
        "cup": all(0 < g < 1 for g in endpoints["cup"]["tip_to_prop_mm"].values()),
        "pen": all(0 < endpoints["pen"]["tip_to_prop_mm"][k] < 1 for k in ("I3","T4"))
    }
    passed = all(near.values()) and all(
        not s["overlaps_mm3"] and s.get("prop_min_mm",1)>0 for s in samples)
    report = dict(
        passed=passed, hand_instances=len(keys), drive_instances=len(drives),
        channel_order=["L","R","M","I","T1","T2–4"],
        amplitudes=CHANNELS, long_ratio_deg=LONG, thumb_flex_ratio_deg=THUMB,
        moment_arm_mm=ARM, spool_radius_mm=SPOOL_RADIUS,
        method="Reference STEP solids + stationary drive B-reps. AABB rejection, OCC common volume, relative-transform cache. OCC closest distances to fixed solid cylinder envelopes.",
        scope="Zero to open, open to each other target. Uniform angle fractions including endpoints. Reverse follows the same path. Props present only on their own open-to-target segments.",
        limits="Discrete nominal samples only. Excludes drive internal pairs, palm-to-drive fit (drive-check.json), spool motion, tendons, loads, tolerances, assembly paths and continuous collision guarantees. Fixed coupling and constant moment arm are targets, not a solved transmission. Gaps do not establish grip or stability.",
        intervals_per_segment=n, samples_checked=len(samples), pairs_per_sample=len(pairs),
        unique_intersections=len(cache), common_volume_threshold_mm3=EPS_VOLUME,
        near_target_checks=near,
        target_definition="Positive gaps: pinch I3–T4 below 1.5 mm, pen I3 and T4 below 1 mm, cup all five tips below 1 mm. Visualization targets only.",
        endpoints=endpoints, samples=samples)
    write(OUT / "pose-check.json", report)
    need(passed, "See pose-check.json")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    poses = generate()
    write(OUT / "poses.json", poses)
    verify(poses)
