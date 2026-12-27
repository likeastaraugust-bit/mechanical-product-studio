"""Build the two R42 trial configurations in millimetres. Run in an empty revision."""

import json
import math
import shutil

from projection import cylinders
from quality import measure, require, sha, step
from quickchange import changer
from r42_common import Unit, W, collisions, cyl, ink, orange, steel


def trial(depth, fixed, base):
    """Reuse the original measured interface. Only the candidate head is recessed."""
    u = Unit(
        "R42",
        "腕部快换 · 沉座试配",
        "局部工程复原与设计评审。底孔螺纹、有效旋合、线束、防倒转及防坠未验证。禁止带载。",
    )
    u.put(
        "RP330",
        "RP1 转接板固定件",
        fixed,
        steel,
        "RoboParty 原始 STEP",
        "M000330 沿 Z 平移 17 mm，未改形。",
        (0, 0, 45),
        None,
        "资料",
        False,
    )
    cap = step("Q3/parts/A02.step")
    for j, x in enumerate((-21, 21)):
        cap = cap.cut(cyl(6.2, depth, x, 0, 11).val())
        head = cyl(5.5, 3, x, 0, 8 + depth).cut(
            W("XY", origin=(x, 0, 8 + depth)).polygon(6, 2.88675).extrude(1.6)
        )
        screw = head.union(cyl(2.45, 8, x, 0, 11 + depth))
        u.put(
            "U0" + str(j),
            "沉座螺钉包络",
            screw,
            ink,
            "M3×8 候选",
            f"沿 +Z 旋入 {2 + depth:g} mm，螺纹底径包络，底孔有效深度待核。",
            (0, 0, -26),
            None,
            "候选",
            False,
        )
    u.put(
        "A03",
        "沉座版腕侧盖板",
        cap,
        orange,
        "7075-T6 设计",
        f"外径 Ø66、内径 Ø16、厚 6，X±21 两处 Ø3.4，反面沉座 Ø6.2 深 {depth:g}。替换 A02。",
        (0, 0, 29),
    )
    for r in base.rows:
        k = r["id"]
        if k not in ("D01", "A02"):
            u.put(
                k,
                r["name"],
                step(f"Q3/parts/{k}.step"),
                r["color"],
                r["material"],
                r["info"],
                r["move"],
                r["spin"],
                r["grade"],
                False,
                r["stage"],
            )
    return u


def evaluate(rows):
    parts = {r["id"]: step("R42/parts/" + r["id"] + ".step") for r in rows}
    for r in rows:
        k = r["id"]
        require(
            sha("R42/parts/" + k + ".step") == r["sha256"]
            and abs(parts[k].Volume() - r["volume"]) < 0.001,
            k + " readback",
        )
    hits = collisions(list(parts.items()))
    require(not hits, str(hits))
    poses = [(a, 0) for a in [0, -2.5, -17.5, -30, -37.5, -45]]
    poses += [(-45, z) for z in [1.5, 4.5, 6.25, 9, 10, 26]]
    samples = []
    for angle, z in poses:
        scene = []
        for k, shape in parts.items():
            if k.startswith(("A", "U", "RP")):
                shape = shape.rotate((0, 0, 0), (0, 0, 1), angle).translate((0, 0, z))
            scene.append((k, shape))
        # Rigid groups are checked internally at the seated position only.
        cross = []
        for k, s in scene:
            if k.startswith(("A", "U", "RP")):
                bb = s.BoundingBox()
                for n, t in scene:
                    if not n.startswith(("T", "V")):
                        continue
                    b = t.BoundingBox()
                    if any(
                        min(getattr(bb, a + "max"), getattr(b, a + "max"))
                        - max(getattr(bb, a + "min"), getattr(b, a + "min"))
                        <= 1e-6
                        for a in "xyz"
                    ):
                        continue
                    vol = s.intersect(t).Volume()
                    if vol > 1e-5:
                        cross.append([k, n, vol])
        require(not cross, str((angle, z, cross)))
        samples.append([angle, z])
    return samples


def build(source, depth):
    require(math.isfinite(depth) and 3 <= depth <= 4, "Demo range is 3.0 to 4.0 mm")
    origin = json.loads((source / "origin.json").read_text())
    inputs = []
    for name in ["M000330.step", "M000331.step"]:
        f = source / name
        require(sha(f) == origin["files"][name]["sha256"], "Source changed " + name)
        obj = step(f)
        holes = [
            dict(
                diameter=r["dia"],
                x=r["p"][0],
                y=r["p"][1],
                start=r["start"],
                end=r["end"],
            )
            for r in cylinders(obj)
            if r["axis"] == "Z"
            and r["inward"]
            and r["sweep"] > 300
            and abs(abs(r["p"][0]) - 21) < 1e-4
            and abs(r["p"][1]) < 0.001
        ]
        require(len(holes) == 2, "Wrong interface")
        inputs.append(dict(file=name, sha256=sha(f), holes=holes))
        if name == "M000330.step":
            fixed = obj.translate((0, 0, 17))
    base = changer()
    u = trial(depth, fixed, base)
    samples = evaluate(u.rows)
    overlap = cyl(5.5, 3, 21, 0, 8).val().intersect(step("Q3/parts/T10.step")).Volume()
    require(overlap > 0, "Expected interference on flat trial")
    data = dict(
        source=inputs,
        scope="Independent trial, not OEM assembly",
        depth_mm=depth,
        flush_mm=round(depth - 3, 6),
        static_overlaps=[],
        flat_head_without_counterbore_interference_mm3=overlap,
        angle_deg_lift_mm=samples,
        mesh=measure("R42/print-fit/A03.stl"),
    )
    u.dump(data)
    assembly = step("R42/R42.step")

    def key(s):
        return tuple(round(x, 4) for x in (*s.Center().toTuple(), s.Volume()))

    require(
        sorted(map(key, assembly.Solids())) == sorted(map(key, u.shapes)),
        "Assembly mismatch",
    )
    shutil.copyfile(source / "M000331.step", "R42/M000331.step")
    shutil.copyfile("Q3/parts/A02.step", "R42/A02.step")
    return u, data
