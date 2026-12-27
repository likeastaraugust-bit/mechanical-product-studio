"""Portable inventory, URDF tree/trajectory checks and local practice batch."""

import argparse
import csv
import hashlib
import math
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from flow import need, rows, write


def inside(root, name, base=None):
    need(
        name and ":" not in name and "\\" not in name and not Path(name).is_absolute(),
        f"unsafe reference {name}",
    )
    path = ((base or root) / name).resolve()
    need(
        path.is_relative_to(root) and path.is_file(),
        f"missing or external reference {name}",
    )
    return path


def file_hash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def number(s):
    v = float(s)
    need(math.isfinite(v), f"non-finite {s}")
    return v


def vector(s):
    v = [number(x) for x in s.split()]
    need(len(v) == 3, f"expected xyz: {s}")
    return v


def rotation(axis, q):
    x, y, z = axis
    skew = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(q) * skew + (1 - math.cos(q)) * (skew @ skew)


def pose(j, q):
    m = np.eye(4)
    for axis, angle in zip(np.eye(3), j["rpy_rad"]):
        m[:3, :3] = rotation(axis, angle) @ m[:3, :3]
    m[:3, 3] = j["xyz_m"]
    if j["type"] == "prismatic":
        m[:3, 3] += m[:3, :3] @ np.asarray(j["axis"]) * q
    elif j["type"] != "fixed":
        m[:3, :3] = m[:3, :3] @ rotation(j["axis"], q)
    return m


def kinematics(root, urdf, trajectory=None):
    path = inside(root, urdf)
    raw = path.read_text(encoding="utf-8-sig")
    need(
        "<!DOCTYPE" not in raw and "<!ENTITY" not in raw, "unsupported XML declaration"
    )
    xml = ET.fromstring(raw)
    links = [e.attrib["name"].strip() for e in xml.findall("link")]
    need(
        xml.tag == "robot" and links and all(links) and len(links) == len(set(links)),
        "invalid links",
    )

    def resolve_asset(uri):
        if uri.startswith("package://"):
            # Package paths are explicit children of the selected workspace.
            name = uri.removeprefix("package://")
            need(".." not in Path(name).parts, uri)
            return inside(root, name)
        return inside(root, uri, path.parent)

    textures = [
        resolve_asset(e.attrib["filename"]).relative_to(root).as_posix()
        for e in xml.iter("texture")
    ]
    meshes = []
    for link in xml.findall("link"):
        for use in ("visual", "collision"):
            for mesh in link.findall(f"{use}/geometry/mesh"):
                uri = mesh.attrib["filename"]
                ref = resolve_asset(uri)
                scale = vector(mesh.get("scale", "1 1 1"))
                need(all(scale), "zero mesh scale")
                meshes.append(
                    {
                        "link": link.attrib["name"],
                        "use": use,
                        "uri": uri,
                        "path": ref.relative_to(root).as_posix(),
                        "scale": scale,
                    }
                )
    need(len(meshes) == len(xml.findall(".//mesh")), "unexpected mesh location")
    parents = {}
    children = set()
    names = set()
    for e in xml.findall("joint"):
        name = e.attrib["name"].strip()
        kind = e.attrib["type"]
        parent = e.find("parent").attrib["link"]
        child = e.find("child").attrib["link"]
        need(
            name
            and name not in names
            and name != "time_s"
            and parent in links
            and child in links
            and child not in children,
            f"invalid joint {name}",
        )
        need(
            kind in ("fixed", "revolute", "prismatic", "continuous")
            and e.find("mimic") is None,
            f"unsupported joint {name}",
        )
        names.add(name)
        children.add(child)
        origin = e.find("origin")
        attr = {} if origin is None else origin.attrib
        j = {
            "name": name,
            "type": kind,
            "parent": parent,
            "child": child,
            "xyz_m": vector(attr.get("xyz", "0 0 0")),
            "rpy_rad": vector(attr.get("rpy", "0 0 0")),
        }
        if kind != "fixed":
            axis = e.find("axis")
            j["axis"] = vector(axis.attrib["xyz"] if axis is not None else "1 0 0")
            need(abs(math.hypot(*j["axis"]) - 1) < 1e-5, f"non-unit axis {name}")
            limit = e.find("limit")
            if kind != "continuous":
                need(limit is not None, f"missing limits {name}")
                lo, hi = [number(limit.attrib[k]) for k in ("lower", "upper")]
                need(lo <= hi, f"inverted limits {name}")
                j.update(lower=lo, upper=hi, zero_in_range=lo <= 0 <= hi)
            if limit is not None and "velocity" in limit.attrib:
                j["velocity"] = number(limit.attrib["velocity"])
                need(j["velocity"] >= 0, name)
        parents.setdefault(parent, []).append(j)
    roots = set(links) - children
    need(len(roots) == 1, "need one root link")
    base = roots.pop()
    walk = [base]
    joints = []
    for link in walk:
        for j in parents.get(link, []):
            joints.append(j)
            walk.append(j["child"])
    need(len(walk) == len(links), "disconnected tree or cycle")
    order = [j["name"] for j in joints if j["type"] != "fixed"]

    def frames(q):
        result = {base: np.eye(4)}
        for j in joints:
            result[j["child"]] = result[j["parent"]] @ pose(j, q.get(j["name"], 0))
        return result

    samples = []
    if trajectory:
        with inside(root, trajectory).open(encoding="utf-8-sig", newline="") as f:
            table = csv.DictReader(f)
            need(
                sorted(table.fieldnames or []) == sorted(["time_s", *order]),
                "trajectory columns must match movable joints",
            )
            for n, row in enumerate(table, 2):
                need(None not in row and None not in row.values(), f"row {n}")
                t = number(row.pop("time_s"))
                need(
                    t >= 0 and (not samples or t > samples[-1]["time_s"]),
                    f"time row {n}",
                )
                q = {k: number(row[k]) for k in order}
                for j in joints:
                    k = j["name"]
                    if "lower" in j:
                        need(
                            j["lower"] <= q[k] <= j["upper"],
                            f"position limit {k} row {n}",
                        )
                    if "velocity" in j and samples:
                        prev = samples[-1]
                        need(
                            abs(q[k] - prev["q"][k])
                            <= j["velocity"] * (t - prev["time_s"]) + 1e-10,
                            f"velocity limit {k} row {n}",
                        )
                tips = {
                    k: (v[:3, 3] * 1000).tolist()
                    for k, v in frames(q).items()
                    if k not in parents
                }
                samples.append({"time_s": t, "q": q, "tips_mm": tips})
        need(samples, "empty trajectory")
    return {
        "model": xml.attrib["name"],
        "urdf": urdf,
        "trajectory": trajectory,
        "root": base,
        "order": order,
        "joints": joints,
        "meshes": meshes,
        "textures": textures,
        "zero_transform_m": {k: v.tolist() for k, v in frames({}).items()},
        "samples": samples,
    }


def inventory(root, urdf=None, trajectory=None):
    need(root.is_dir(), "missing input directory")
    files = []
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), f"symlink {path}")
        if not path.is_file() or path.name == ".DS_Store":
            continue
        row = {
            "path": path.relative_to(root).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": file_hash(path),
            "status": "archive",
        }
        ext = path.suffix.lower()
        if ext in (".step", ".stp"):
            import cadquery as cq

            shapes = cq.importers.importStep(str(path)).vals()
            need(shapes, f"STEP contains no transferable shape: {path}")
            shape = shapes[0] if len(shapes) == 1 else cq.Compound.makeCompound(shapes)
            solids = shape.Solids()
            box = shape.BoundingBox()
            row.update(
                status="readback",
                solids=len(solids),
                faces=len(shape.Faces()),
                valid=bool(solids)
                and shape.isValid()
                and all(s.isValid() and s.Volume() > 0 for s in solids),
                volume_mm3=sum(s.Volume() for s in solids),
                size_mm=[box.xlen, box.ylen, box.zlen],
            )
        elif ext in (".csv", ".tsv", ".xlsx"):
            row.update(
                status="table",
                rows=[
                    {
                        "origin": i,
                        "fields": {
                            str(k): str(v) for k, v in r.items() if v is not None
                        },
                    }
                    for i, r in rows(path)
                ],
            )
        files.append(row)
    need(files, "empty input")
    result = {"files": files}
    if urdf:
        result["kinematics"] = kinematics(root, urdf, trajectory)
    else:
        need(not trajectory, "trajectory needs --urdf")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("inspect")
    scan.add_argument("root", type=Path)
    scan.add_argument("--urdf")
    scan.add_argument("--trajectory")
    demo = sub.add_parser("practice")
    demo.add_argument("--length-mm", type=number, default=40)
    for action in (scan, demo):
        action.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    need(not out.exists(), f"use a new directory: {out}")
    if args.command == "inspect":
        root = args.root.resolve()
        need(not out.is_relative_to(root), "keep output outside inputs")
        data = inventory(root, args.urdf, args.trajectory)
        write(out / "inventory.json", data)
        print(out / "inventory.json", len(data["files"]), "files")
    else:
        from robot_input_practice import practice

        practice(out, args.length_mm)


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        TypeError,
        OSError,
        ET.ParseError,
        KeyError,
        AttributeError,
    ) as err:
        raise SystemExit(f"STOP: {err}")
