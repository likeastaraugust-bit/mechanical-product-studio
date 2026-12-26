"""Parametric clevis hand. All geometry is local, units mm, right-handed XYZ."""

from pathlib import Path
import csv, json, sys, math, subprocess, tempfile
from xml.etree import ElementTree as ET
import cadquery as cq
import numpy as np
from scipy.spatial.transform import Rotation
from flow import need, write, read
from media import prepare
from render import native

HERE = Path(__file__).resolve().parent
O = (0, 0, 0)


def box(w, l, h, x, y, z, r=0):
    b = cq.Workplane().box(w, l, h)
    if r:
        b = b.edges().fillet(r)
    return b.val().translate((x, y, z))


def axle(r, x, y, n):
    return cq.Solid.makeCylinder(r, n, (x, y, 0), (1, 0, 0))


def ears(hole):
    a = []
    for x in [-8, 4]:
        e = (
            box(4, 10, 12, x + 2, -5, 0)
            .fuse(axle(6, x, 0, 4))
            .cut(axle(hole / 2, x - 1, 0, 6))
        )
        a.append(e.clean())
    return cq.Compound.makeCompound(a)


def roll(s, angle):
    return s.rotate(O, (0, 1, 0), angle)


def digit(length, twist, tip, hole):
    tongue = (
        box(7.4, 10, 12, 0, 5, 0)
        .fuse(axle(6, -3.7, 0, 7.4))
        .cut(axle(hole / 2, -5, 0, 10))
    )
    if tip:
        end = box(15, length - 7, 13, 0, (length + 7) / 2, 0, 3)
        return tongue.fuse(end).clean()
    end = roll(ears(hole), twist).translate((0, length, 0))
    body = box(15.6, length - 15, 12, 0, length / 2, 0, 1.5)
    return tongue.fuse(body, end).clean()


def palm(cfg):
    p = box(90, 75, 18, 0, 37.5, 0, 5)
    # Palm windows and wrist interface
    for x in [-24, 0, 24]:
        p = p.cut(box(12, 33, 30, x, 41, 0, 5))
    for x in [-28, -14, 14, 28]:
        p = p.cut(cq.Solid.makeCylinder(2.2, 24, (x, 10, -12)))
    for code, _, x, _ in cfg["fingers"]:
        e = ears(cfg["hole"])
        if code == "T":
            e = e.rotate(O, (0, 0, 1), -90).translate((x, 45, 0))
        else:
            e = e.translate((x, 86, 0))
        # Bridge the gap between the knuckle and the palm
        if code == "T":
            block = box(9, 16, 12, 44, 45, 0)
        else:
            block = box(16, 10, 12, x, 73, 0)
        p = p.fuse(block, e)
    return p.clean()


def mat(offset, rx=0, ry=0, rz=0):
    a = np.eye(4)
    a[:3, :3] = Rotation.from_euler("xyz", [rx, ry, rz], degrees=True).as_matrix()
    a[:3, 3] = offset
    return a


def place(sh, m):
    axis = Rotation.from_matrix(m[:3, :3]).as_rotvec()
    theta = np.linalg.norm(axis)
    if theta > 1e-9:
        sh = sh.rotate(O, tuple(axis / theta), math.degrees(theta))
    return sh.translate(tuple(m[:3, 3]))


def design(cfg):
    pin, hole = cfg["pin"], cfg["hole"]
    need(0 < pin and pin + 0.07 < hole < 6, "check diameters")
    rows = cfg["fingers"]
    need(
        [(c, x, len(ls)) for c, _, x, ls in rows]
        == [("L", -33, 3), ("R", -11, 3), ("M", 11, 3), ("I", 33, 3), ("T", 56, 4)],
        "DH16 mounting pattern",
    )
    shapes = {"P00": palm(cfg), "AX": axle(pin / 2, -8.3, 0, 16.6)}
    data = []

    def add(id, name, key, parent, offset, twist, rz, limit, group, step):
        data.append(
            dict(
                id=id,
                name=name,
                key=key,
                parent=parent,
                offset=offset,
                twist=twist,
                rz=rz,
                limit=limit,
                group=group,
                step=step,
            )
        )

    add("P", "掌架", "P00", "", [0, 0, 0], 0, 0, 0, -1, 0)
    for i, (code, name, x, ls) in enumerate(rows):
        t = code == "T"
        par = "P"
        twist = 0
        for j, L in enumerate(ls):
            need(isinstance(L, int) and 21 <= L <= 52, "link length 21..52 mm")
            tip = j == len(ls) - 1
            out = [-90, 90, 0, 0][j] if t else 0
            key = ("D" if tip else "A" if out < 0 else "B" if out else "F") + str(L)
            if key not in shapes:
                shapes[key] = digit(L, out, tip, hole)
            id = code + str(j + 1)
            pos = [x, 45 if t else 86, 0] if not j else [0, ls[j - 1], 0]
            add(
                id,
                name + str(j + 1) + " 段",
                key,
                par,
                pos,
                twist,
                -90 if t and j == 0 else 0,
                90,
                i,
                1 + j * 2,
            )
            add(
                id + "p",
                name + str(j + 1) + " 销",
                "AX",
                id,
                [0, 0, 0],
                0,
                0,
                0,
                i,
                2 + j * 2,
            )
            twist = out
            par = id
    for k, s in shapes.items():
        need(
            s.isValid() and len(s.Solids()) == 1 and s.Volume() > 0, "disconnected " + k
        )
    return shapes, data


def forward(data, angles):
    world = {"": np.eye(4)}
    for r in data:
        q = angles[r["group"]][r["step"] // 2] if r["limit"] else 0
        need(0 <= q <= r["limit"], r["id"] + " angle")
        world[r["id"]] = (
            world[r["parent"]] @ mat(r["offset"], 0, r["twist"], r["rz"]) @ mat(O, q)
        )
    return world


def sync_links(out):
    html = out / "index.html"
    if not html.exists():
        return
    import re

    keys = {r["key"] for r in read(out / "kinematics.json")["parts"]}
    formats = [
        ext
        for ext in ("pdf", "dwg", "dxf")
        if all((out / "drawings" / (k + "." + ext)).is_file() for k in keys)
    ]
    text = html.read_text()
    text = re.sub(
        r"const fileTypes=.*? // formats",
        "const fileTypes=" + json.dumps(formats + ["step"]) + " // formats",
        text,
    )
    text = text.replace('id="atlas" href=', 'id="atlas" hidden href=')
    if "pdf" in formats and (out / "atlas.pdf").is_file():
        text = text.replace('id="atlas" hidden href=', 'id="atlas" href=')
    html.write_text(text)


def assemble(cfg, shapes, data, out):
    parts = out / "parts"
    parts.mkdir(exist_ok=True, parents=True)
    robot = ET.Element("robot", name="DH16")
    colors = ["#c6d5df", "#98b7ce", "#107f87", "#354b64"]
    mesh = {}
    for key, s in shapes.items():
        s.exportStep(str(parts / (key + ".step")))
        s.exportStl(str(parts / (key + ".stl")), tolerance=0.035, angularTolerance=0.15)
        p = dict.fromkeys("id name color info grade move action stage".split(), key)
        info = prepare([p], [s], dict(title=key, warning=""))["parts"][0]
        mesh[key] = {k: info[k] for k in ("n", "mesh")}
    zero = [[0] * len(ls) for _, _, _, ls in cfg["fingers"]]
    world = forward(data, zero)
    assembly = cq.Assembly(name="DH16")
    with (out / "BOM.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["实例", "名称", "图号", "上级", "数量", "参考材料", "来源"])
        for r in data:
            id, key = r["id"], r["key"]
            color = (
                "#ed9035"
                if key == "AX"
                else "#234761"
                if key == "P00"
                else "#008780"
                if key.startswith("D")
                else colors[r["step"] // 2]
            )
            r["color"] = color
            w.writerow(
                [
                    id,
                    r["name"],
                    key,
                    r["parent"],
                    1,
                    "304" if key == "AX" else "PA12",
                    "原创设计候选",
                ]
            )
            assembly.add(
                place(shapes[key], world[id]),
                name=id,
                color=cq.Color(*[int(color[j : j + 2], 16) / 255 for j in [1, 3, 5]]),
            )
            link = ET.SubElement(robot, "link", name=id)
            for tag in ("visual", "collision"):
                geom = ET.SubElement(link, tag)
                ET.SubElement(
                    ET.SubElement(geom, "geometry"),
                    "mesh",
                    filename="parts/" + key + ".stl",
                    scale="0.001 0.001 0.001",
                )
                if tag == "visual":
                    ET.SubElement(
                        ET.SubElement(geom, "material", name="mat_" + id),
                        "color",
                        rgba=" ".join(
                            str(int(color[j : j + 2], 16) / 255) for j in [1, 3, 5]
                        )
                        + " 1",
                    )
            if id == "P":
                continue
            joint = ET.SubElement(
                robot,
                "joint",
                name="J_" + id,
                type="revolute" if r["limit"] else "fixed",
            )
            ET.SubElement(joint, "parent", link=r["parent"])
            ET.SubElement(joint, "child", link=id)
            ET.SubElement(
                joint,
                "origin",
                xyz=" ".join(str(v / 1000) for v in r["offset"]),
                rpy=f"0 {math.radians(r['twist'])} {math.radians(r['rz'])}",
            )
            if r["limit"]:
                ET.SubElement(joint, "axis", xyz="1 0 0")
                ET.SubElement(
                    joint,
                    "limit",
                    lower="0",
                    upper=str(math.radians(r["limit"])),
                    effort="0",
                    velocity="0",
                )
    ET.indent(robot)
    ET.ElementTree(robot).write(
        out / "hand.urdf", encoding="utf-8", xml_declaration=True
    )
    assembly.export(str(out / "hand.step"))
    check = cq.importers.importStep(str(out / "hand.step")).solids().vals()
    need(len(check) == len(data) and all(q.isValid() for q in check), "STEP readback")
    write(out / "kinematics.json", dict(parts=data, poses=cfg["poses"]))
    a = HERE.parent / "assets"
    if (a / "hand.html").exists():
        lib = (
            (a / "vendor.min.js").read_text()
            + "\n/*"
            + (a / "three.txt").read_text()
            + (a / "fflate.txt").read_text()
            + "*/"
        )
        payload = json.dumps(
            dict(parts=data, poses=cfg["poses"], mesh=mesh), ensure_ascii=False
        ).replace("<", r"\u003c")
        (out / "index.html").write_text(
            (a / "hand.html")
            .read_text()
            .replace("/*LIB*/", lib)
            .replace("/*DATA*/", payload)
        )
    sync_links(out)


def freecad(shapes, data, out):
    world = forward(data, [[0] * 4] * 5)
    with tempfile.TemporaryDirectory() as t:
        p = Path(t)
        for r in data:
            place(shapes[r["key"]], world[r["id"]]).exportStep(
                str(p / (r["id"] + ".step"))
            )
        write(
            p / "assembly.json",
            dict(
                license="MIT",
                parts=[
                    dict(**r, file=r["id"] + ".step", grade="设计", info=r["key"])
                    for r in data
                ],
            ),
        )
        native(p, (out / "hand.FCStd").resolve(), p)


if __name__ == "__main__":
    cfg = read(sys.argv[1])
    out = Path(sys.argv[2]).resolve()
    need(
        not (out / "kinematics.json").exists(),
        "Choose a new output directory for each revision",
    )
    shapes, data = design(cfg)
    assemble(cfg, shapes, data, out)
    if "--freecad" in sys.argv:
        freecad(shapes, data, out)
    print(len(data), list(shapes))
