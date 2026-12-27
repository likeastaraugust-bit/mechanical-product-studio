"""Non-destructive geometry and traceability checks. No fabrication approval."""

import argparse
import hashlib
import json
from pathlib import Path


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def step(path):
    import cadquery as cq

    shapes = cq.importers.importStep(str(path)).vals()
    require(shapes, f"Empty STEP: {path}")
    solid = shapes[0] if len(shapes) == 1 else cq.Compound.makeCompound(shapes)
    parts = solid.Solids()
    require(
        parts
        and solid.isValid()
        and all(x.Volume() > 0 and x.isValid() for x in parts),
        f"Invalid solid: {path}",
    )
    return solid


def mesh(path):
    import trimesh
    import numpy as np

    obj = trimesh.load_mesh(str(path), process=True)
    require(
        len(obj.faces)
        and np.isfinite(obj.vertices).all()
        and obj.is_volume
        and obj.area_faces.min() > 0,
        f"Invalid print mesh: {path}",
    )
    return dict(
        triangles=len(obj.faces),
        volume_mm3=float(obj.volume),
        closed=True,
        consistent_winding=True,
        components=int(obj.body_count),
        size_mm=obj.extents.tolist(),
        limit="No slicing or physical print verified",
    )


def measure(path):
    path = Path(path)
    data = {"file": path.name, "sha256": sha(path)}
    if path.suffix.lower() == ".stl":
        return {**data, **mesh(path)}
    require(path.suffix.lower() in {".step", ".stp"}, "Expected STEP/STP/STL")
    obj = step(path)
    b = obj.BoundingBox()
    return dict(
        **data,
        volume_mm3=obj.Volume(),
        solids=len(obj.Solids()),
        size_mm=[b.xlen, b.ylen, b.zlen],
    )


def evidence(items):
    """Missing claims and conflicting source values are explicit holds."""
    results = []
    for item in items:
        issues = []
        for field in item.get("required", []):
            refs = item["facts"].get(field, [])
            values = set()
            for r in refs:
                require(
                    r.get("source")
                    and r.get("basis") in {"资料", "模型", "设计", "实测"},
                    "Untraceable claim",
                )
                if r.get("value") is not None and str(r["value"]).strip():
                    values.add(str(r["value"]).strip())
            if len(values) != 1:
                issues.append(
                    {"field": field, "values": sorted(values), "records": refs}
                )
        result = dict(id=item["id"], issues=issues, facts=item["facts"])
        if "repair" in item:
            original, candidate = map(Path, (item["original"], item["repair"]))
            require(
                not original.samefile(candidate) and sha(original) != sha(candidate),
                "A repair must be a separate, changed file",
            )
            result.update(
                original=sha(original),
                repair=measure(candidate),
                status="候选，仅供几何复核",
            )
        results.append(result)
    return results


def drawing(path, expected, tolerance=1e-5):
    import ezdxf

    doc = ezdxf.readfile(path)
    auditor = doc.audit()
    require(
        doc.units == 4 and not auditor.errors and not auditor.fixes,
        f"DXF units or audit failed: {path}",
    )
    dims = list(doc.modelspace().query("DIMENSION"))
    require(expected and len(dims) == len(expected), "Missing or extra dimensions")
    for entity, nominal in zip(dims, expected):
        scale = float(entity.override().get("dimlfac", 1))
        require(
            abs(entity.get_measurement() * scale - nominal) <= tolerance,
            f"DXF dimension inconsistent: {path}",
        )
    return len(dims)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", type=Path, nargs="+")
    for f in ap.parse_args().files:
        print(
            json.dumps(
                evidence(json.loads(f.read_text()))
                if f.suffix == ".json"
                else measure(f),
                ensure_ascii=False,
            )
        )


def robot_files(root, paths):
    import xml.etree.ElementTree as ET

    models = [root / n for n in paths if n.lower().endswith(".urdf")]
    require(models, "Missing URDF")
    files = {(root / n).resolve() for n in paths}
    for model in models:
        robot = ET.parse(model).getroot()
        require(robot.tag == "robot", "Expected robot root")
        for node in robot.findall(".//mesh") + robot.findall(".//texture"):
            ref = node.get("filename")
            if not ref and node.tag == "texture":
                continue
            require(
                ref
                and not Path(ref).is_absolute()
                and (model.parent / ref).resolve() in files,
                "Unresolved URDF reference: " + str(ref),
            )
    return {"offline_urdf_models": len(models), "files": len(files)}
