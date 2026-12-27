import csv
import hashlib
import json
from math import cos, radians, sin
from pathlib import Path

import cadquery as cq

W = cq.Workplane
steel = "#87a0b1"
bright = "#c8d8de"
navy = "#294964"
ink = "#243444"
orange = "#e89548"
brass = "#cc9852"
aqua = "#289e98"
red = "#c4513c"


def box(a, b, c, x=0, y=0, z=0):
    return W("XY", origin=(x, y, z)).box(a, b, c, centered=(True, True, False))


def cyl(d, h, x=0, y=0, z=0):
    return W("XY", origin=(x, y, z)).circle(d / 2).extrude(h)


def tube(d, b, h, x=0, y=0, z=0):
    return W("XY", origin=(x, y, z)).circle(d / 2).circle(b / 2).extrude(h)


def rot(a, degrees, x=0, y=0):
    return a.rotate((x, y, 0), (x, y, 1), degrees)


def xy(r, a):
    return (r * cos(radians(a)), r * sin(radians(a)))


def polar(n, r, ang=0):
    return [xy(r, ang + i * 360 / n) for i in range(n)]


def read(f):
    return cq.importers.importStep(str(f))


class Unit:
    def __init__(self, key, cn, warning):
        self.key = key
        self.cn = cn
        self.warning = warning
        self.rows = []
        self.shapes = []
        self.p = Path(key)
        self.ass = cq.Assembly(name=key)
        for sub in ["parts", "print-fit"]:
            (self.p / sub).mkdir(parents=True, exist_ok=True)

    def put(
        self,
        code,
        name,
        obj,
        color,
        mat,
        info,
        move=(0, 0, 0),
        spin=None,
        kind="设计",
        printable=True,
        stage=1,
    ):
        s = obj.val() if isinstance(obj, W) else obj
        if not (s.isValid() and len(s.Solids()) == 1 and s.Volume() > 0):
            raise ValueError(code)
        f = self.p / "parts" / (code + ".step")
        cq.exporters.export(s, str(f))
        self.ass.add(s, name=code, color=cq.Color(color))
        b = s.BoundingBox()
        if printable:
            cq.exporters.export(
                s.translate((0, 0, -b.zmin)),
                str(self.p / "print-fit" / (code + ".stl")),
                tolerance=0.018,
                angularTolerance=0.09,
            )
        self.rows.append(
            dict(
                id=code,
                name=name,
                material=mat,
                info=info,
                grade=kind,
                color=color,
                printable=printable,
                move=move,
                spin=spin,
                stage=stage,
                volume=s.Volume(),
                bbox=[
                    round(getattr(b, i), 6)
                    for i in ["xmin", "ymin", "zmin", "xmax", "ymax", "zmax"]
                ],
                sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
            )
        )
        self.shapes.append(s)

    def dump(self, extra=None):
        self.ass.export(str(self.p / (self.key + ".step")), mode="default", unit="MM")
        (self.p / "items.json").write_text(
            json.dumps(
                dict(
                    unit=self.key,
                    title=self.cn,
                    warning=self.warning,
                    items=self.rows,
                    analysis=extra,
                ),
                indent=2,
                ensure_ascii=False,
            )
        )
        with (self.p / "BOM.csv").open("w", encoding="utf-8-sig", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(
                [
                    "ID",
                    "实例",
                    "数量",
                    "来源",
                    "候选材料或部件",
                    "设计定义与检验提示",
                    "几何体积 mm³",
                    "打印试形",
                    "确认采购",
                ]
            )
            for r in self.rows:
                wr.writerow(
                    [
                        r["id"],
                        r["name"],
                        1,
                        r["grade"],
                        r["material"],
                        r["info"],
                        round(r["volume"], 2),
                        "仅试形" if r["printable"] else "否",
                        0,
                    ]
                )
        print(self.key, len(self.rows), flush=True)


def collisions(inst):
    clashes = []
    for i, (na, a) in enumerate(inst):
        b1 = a.BoundingBox()
        for nb, b in inst[:i]:
            b2 = b.BoundingBox()
            if any(
                min(getattr(b1, k + "max"), getattr(b2, k + "max"))
                - max(getattr(b1, k + "min"), getattr(b2, k + "min"))
                < 1e-5
                for k in "xyz"
            ):
                continue
            v = a.intersect(b).Volume()
            if v > 1e-5:
                clashes.append([na, nb, v])
    return clashes
