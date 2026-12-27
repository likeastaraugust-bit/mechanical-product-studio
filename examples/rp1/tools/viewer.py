"""Generate R42's offline workbench, including true solid sections at Y=0."""
import base64
import json
from pathlib import Path
import zlib

import cadquery as cq
import numpy as np


def mesh(shape):
    vertices, faces = shape.tessellate(.012, .10)
    xyz = np.asarray([point.toTuple() for point in vertices], dtype="<f4")
    indices = np.asarray(faces, dtype="<u4")
    if not len(indices):
        raise ValueError("Empty STEP mesh")
    packed = zlib.compress(xyz.tobytes() + indices.tobytes())
    return [xyz.size, base64.b64encode(packed).decode("ascii")]


def build(root, vendor):
    root, vendor = Path(root), Path(vendor)
    folder = root / "R42"
    data = json.loads((folder / "items.json").read_text(encoding="utf-8"))
    report = data["analysis"]
    depth = float(report.get("depth_mm", 3.2))
    clearance = float(report.get("flush_mm", depth - 3))
    parts = data["items"]
    shapes = {p["id"]: cq.importers.importStep(str(folder / "parts" / (p["id"] + ".step"))).val()
              for p in parts}
    shapes["A02"] = cq.importers.importStep(str(root / "Q3/parts/A02.step")).val()
    reference = folder / "M000331.step"
    if reference.is_file():
        shapes["M000331"] = cq.importers.importStep(str(reference)).val()

    # Cylindrical head envelope for the flat-plate trial. No hex recess in that test.
    head = cq.Solid.makeCylinder(2.75, 3, (21, 0, 8))
    clip = cq.Solid.makeBox(20, 12, 18, (11, 0, 1))
    section = {key: mesh(shapes[key].intersect(clip))
               for key in ("A01", "A02", "A03", "T10", "U01", "RP330")}
    section["head"] = mesh(head.intersect(clip))
    volumes = {}
    for key, screw in (("A02", head), ("A03", shapes["U01"])):
        common = screw.intersect(shapes["T10"])
        volumes[key] = round(common.Volume(), 5)
        if volumes[key] > 1e-5:
            section[key + "_overlap"] = mesh(common.intersect(clip))
    payload = dict(parts=parts, geometry={k: mesh(v) for k, v in shapes.items()},
                   section=section, volumes=volumes, depth=depth, clearance=clearance,
                   holes=[s.get("holes", []) for s in report.get("source", [])],
                   samples=report.get("angle_deg_lift_mm", []), warning=data["warning"])
    source = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    bundle = vendor.read_text(encoding="utf-8")
    for filename in ("three.txt", "fflate.txt"):
        notice = vendor.with_name(filename)
        if notice.is_file():
            bundle += "\n/*\n" + notice.read_text(encoding="utf-8") + "\n*/"
    inline = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    page = source.replace("/*VENDOR*/", bundle).replace("/*DATA*/", inline.replace("<", r"\u003c"))
    output = folder / "index.html"
    output.write_text(page, encoding="utf-8")
    return output
