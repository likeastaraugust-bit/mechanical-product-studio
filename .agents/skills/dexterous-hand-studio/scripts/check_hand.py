"""Read back STEP, compare URDF transforms and sample solid interference."""

from hand import *
from itertools import combinations
from xml.etree import ElementTree as ET


def test(cfg, out, n=4):
    need(n >= 1, "At least one station per trajectory is required")
    shapes, data = design(cfg)
    saved=read(out/"kinematics.json")
    for entry in saved["parts"]:
        entry.pop("color",None)
    need(saved==dict(parts=data,poses=cfg["poses"]), "Config differs from exported revision")
    for k, s in shapes.items():
        b = cq.importers.importStep(str(out / "parts" / (k + ".step"))).val()
        need(abs(b.Volume() - s.Volume()) < 0.001 and b.isValid(), k)
        shapes[k] = b
    root = ET.parse(out / "hand.urdf")
    nodes = {j.find("child").get("link"): j for j in root.findall("joint")}
    need(
        len(nodes) == 32
        and all((out / m.get("filename")).is_file() for m in root.iter("mesh")),
        "urdf",
    )
    cache = {}
    samples = []
    for label, q in {"zero": [[0] * 4] * 5, **cfg["poses"]}.items():
        for i in range(1, (1 if label == "zero" else n) + 1):
            angles = [np.array(b) * i / n for b in q]
            world = forward(data, angles)
            u = {"P": np.eye(4)}
            for r in data[1:]:
                id = r["id"]
                j = nodes[id]
                o = j.find("origin")
                t = np.eye(4)
                t[:3, 3] = np.fromstring(o.get("xyz"), sep=" ") * 1000
                t[:3, :3] = Rotation.from_euler(
                    "xyz", np.fromstring(o.get("rpy"), sep=" ")
                ).as_matrix()
                if j.get("type") == "revolute":
                    rad = math.radians(angles[r["group"]][r["step"] // 2])
                    need(0 <= rad <= float(j.find("limit").get("upper")), "limit")
                    t[:3, :3] = (
                        t[:3, :3]
                        @ Rotation.from_rotvec(
                            rad * np.fromstring(j.find("axis").get("xyz"), sep=" ")
                        ).as_matrix()
                    )
                u[id] = u[j.find("parent").get("link")] @ t
                need(np.allclose(u[id], world[id], atol=1e-7), id)
            solids = {r["id"]: place(shapes[r["key"]], world[r["id"]]) for r in data}
            boxes = {k: s.BoundingBox() for k, s in solids.items()}
            hits = []
            for a, b in combinations(data, 2):
                l, r = a["id"], b["id"]
                x, y = boxes[l], boxes[r]
                if any(
                    getattr(x, d + "min") >= getattr(y, d + "max")
                    or getattr(x, d + "max") <= getattr(y, d + "min")
                    for d in "xyz"
                ):
                    continue
                key = (
                    a["key"],
                    b["key"],
                    tuple(np.round(np.linalg.inv(world[l]) @ world[r], 6).ravel()),
                )
                if key not in cache:
                    cache[key] = solids[l].intersect(solids[r]).Volume()
                if cache[key] > 0.0001:
                    hits.append((l, r, round(cache[key], 4)))
            gap = solids["I3"].distance(solids["T4"])
            print(label, i, round(gap, 3), hits, flush=True)
            samples.append(
                dict(
                    pose=label,
                    fraction=0 if label == 'zero' else i / n,
                    index_thumb_gap_mm=round(gap, 4),
                    overlaps_mm3=hits,
                )
            )
    write(
        out / "verification.json",
        dict(
            instances=len(data),
            unique_parts=len(shapes),
            urdf_transforms="matched",
            pairs_per_pose=528,
            samples=samples,
        ),
    )
    need(not any(s["overlaps_mm3"] for s in samples), "interference")


if __name__ == "__main__":
    test(
        read(sys.argv[1]),
        Path(sys.argv[2]),
        int(sys.argv[3]) if len(sys.argv) > 3 else 4,
    )
