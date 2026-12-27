"""Build a selected unit from aligned STEP occurrences and a reviewed project manifest."""

import csv
import functools
import html
import json
import operator
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from flow import PLAN, digest, names, need, read, snapshot, write

HERE = Path(__file__).resolve().parent


def load(file):
    import cadquery as cq

    need(file.suffix.lower() in (".stp", ".step") and file.is_file(), str(file))
    parts = cq.importers.importStep(str(file)).solids().vals()
    need(parts and all(x.isValid() and x.Volume() > 0 for x in parts), str(file))
    return parts[0] if len(parts) == 1 else cq.Compound.makeCompound(parts)


def native(src, target, tmp):
    root = Path(
        os.environ.get(
            "FREECAD_RESOURCES",
            Path.home() / "Applications/FreeCAD.app/Contents/Resources",
        )
    )
    env = dict(
        os.environ,
        PYTHONPATH=str(root / "lib"),
        HOME=str(tmp.resolve()),
        FREECAD_USER_HOME=str(tmp.resolve()),
        QT_QPA_PLATFORM="offscreen",
        PYTHONNOUSERSITE="1",
    )
    subprocess.run(
        [
            str(root / "bin/python"),
            "-B",
            str(HERE / "native.py"),
            str(src.resolve()),
            str(target.resolve()),
        ],
        env=env,
        check=True,
    )


def build(unit, scope, product, u, src, out, qa):
    inputs = snapshot(src)
    meta = read(src / "assembly.json")
    need(
        meta["unit"] == unit and meta["title"] and meta["warning"] and meta["evidence"],
        "missing unit or evidence",
    )
    asked = set(scope["formats"])
    held = meta.get("held", {})
    need(set(held) <= asked and all(held.values()), "unknown hold")
    want = asked - set(held)
    need(want, "all outputs blocked")
    geometry = bool(
        want.difference(meta.get("prepared", {}))
        & {"step", "fcstd", "dxf", "pdf", "dwg", "interactive", "autoplay", "mp4"}
    )
    parts = meta["parts"]
    names(parts)
    need(
        all(
            p["grade"] in ["实测", "资料", "设计", "示意", "候选"]
            and p["name"]
            and p["info"]
            and p["kind"] in ["自制", "外购", "紧固", "接口"]
            and (not geometry or p["file"] in inputs)
            for p in parts
        ),
        "part definition",
    )
    tests = []
    shapes = []
    if not geometry:
        need(
            meta.get("verification"),
            "document verification for prepared/illustrative outputs",
        )
        tests.append(
            {"project_verification": meta["verification"], "instances": len(parts)}
        )
    else:
        import cadquery as cq
        import numpy as np

        shapes = [load(src / p["file"]) for p in parts]
        tests.append(
            {
                "solid_count": sum(len(s.Solids()) for s in shapes),
                "volumes_mm3": {p["id"]: s.Volume() for p, s in zip(parts, shapes)},
            }
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        tmp = Path(td)
        dest = tmp / "product"
        dest.mkdir()
        files = {}

        seen = set()

        def add(fmt, name, nested=False):
            need(
                (nested or Path(name).name == name)
                and not Path(name).is_absolute() and ".." not in Path(name).parts
                and name == Path(name).as_posix() and chr(92) not in name
                and name.casefold() not in seen
                and name not in ("checks.json", ".", "..")
                and not (dest / name).exists(),
                "duplicate or unsafe name",
            )
            seen.add(name.casefold())
            (dest / name).parent.mkdir(parents=True, exist_ok=True)
            files.setdefault(fmt, []).append(name)
            return dest / name

        # Bespoke, already generated manufacturing sheets and richer media take precedence.
        for fmt, paths in meta.get("prepared", {}).items():
            if fmt not in want:
                continue
            for path in paths:
                need(
                    path in inputs
                    and Path(path).suffix.lower()
                    in {
                        "urdf": [".urdf", ".dae", ".obj", ".stl", ".mtl", ".png", ".jpg"],
                        "interactive": [".html"],
                        "autoplay": [".html"],
                        "lesson": [".html"],
                        "report": [".md", ".pdf"],
                        "bom": [".csv", ".xlsx"],
                    }.get(fmt, ["." + fmt]),
                    "prepared input",
                )
                if fmt == "urdf":
                    target = add(fmt, path, nested=True)
                else:
                    target = add(fmt, Path(path).name)
                shutil.copyfile(src / path, target)
                if fmt == "stl":
                    from quality import measure
                    tests.append(measure(target))
            if fmt == "urdf":
                from quality import robot_files
                tests.append(robot_files(dest, paths))
        todo = want - set(files)
        if "step" in todo:
            assembly = cq.Assembly(name="Assembly_" + u["id"])
            for p, s in zip(parts, shapes):
                assembly.add(s, name=p["id"], color=cq.Color(p["color"]))
            path = add("step", "assembly.step")
            assembly.export(str(path), mode="default", unit="MM")
            copy = load(path)
            need(
                len(copy.Solids()) == sum(len(s.Solids()) for s in shapes)
                and np.isclose(
                    copy.Volume(), sum(s.Volume() for s in shapes), rtol=2e-5
                ),
                "STEP round trip",
            )
            tests.append("STEP volume and solid count")
        if "fcstd" in todo:
            native(src, add("fcstd", "assembly.FCStd"), tmp)
            tests.append("FreeCAD solids and occurrence count, no feature history")
        if "bom" in todo:
            with add("bom", "bom.csv").open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(
                    [
                        "实例",
                        "名称",
                        "类别",
                        "装配数量",
                        "依据",
                        "已确认采购数量",
                        "位置 / 规格 / 方向",
                    ]
                )
                for p in parts:
                    verified = (
                        p.get("purchase_ref")
                        and p["grade"] in ("资料", "实测")
                        and p["kind"] in ("外购", "紧固")
                    )
                    row = [
                        p["id"],
                        p["name"],
                        p["kind"],
                        1,
                        p["grade"],
                        1 if verified else 0,
                        p["info"] + " " + p.get("purchase_ref", ""),
                    ]
                    w.writerow(
                        [
                            "'" + v
                            if isinstance(v, str)
                            and v.lstrip().startswith(("=", "+", "-", "@"))
                            else v
                            for v in row
                        ]
                    )
        if todo & {"dxf", "pdf", "dwg"}:
            from sheets import sheet

            for p, s in zip(parts, shapes):
                if not p.get("sheet"):
                    continue
                code = p["id"]
                dxf = (
                    add("dxf", code + ".dxf")
                    if "dxf" in todo
                    else tmp / (code + ".dxf")
                )
                pdf = add("pdf", code + ".pdf") if "pdf" in todo else None
                tests.append(sheet(p, s, dxf, pdf))
                if "dwg" in todo:
                    rep = tmp / (code + ".json")
                    subprocess.run(
                        [
                            sys.executable,
                            str(HERE / "dwg/adapter.py"),
                            str(dxf),
                            str(add("dwg", code + ".dwg")),
                            str(rep),
                        ],
                        check=True,
                    )
                    r = read(rep)
                    tests.append(
                        {
                            "dwg": code,
                            "readback": r["status"],
                            "software": r["software"],
                            "entities": r["output"]["entity_count"],
                        }
                    )
        for p in parts:
            if p.get("drawing"):
                need(
                    p["drawing"]
                    in functools.reduce(
                        operator.iadd,
                        (files.get(x, []) for x in ("pdf", "dwg", "dxf")),
                        [],
                    ),
                    "invalid drawing link",
                )
        if todo & {"interactive", "autoplay", "mp4"}:
            import media

            stages = {p["stage"] for p in parts}
            need(
                all(type(i) is int for i in stages)
                and max(stages) > 0
                and stages == set(range(max(stages) + 1)),
                "stages must be contiguous from fixed 0",
            )
            for p in parts:
                move = np.asarray(p["move"], dtype=float)
                need(
                    move.shape == (3,)
                    and np.isfinite(move).all()
                    and (np.linalg.norm(move) > 0) == bool(p["stage"])
                    and p["action"],
                    "motion definition",
                )
            data = media.prepare(parts, shapes, meta)
            movie = add("mp4", "demo.mp4") if "mp4" in todo else None
            for fmt in ("interactive", "autoplay", "mp4"):
                if fmt not in todo or (fmt == "mp4" and not movie):
                    continue
                target = (
                    add(fmt, fmt + ".html") if fmt != "mp4" else tmp / "render.html"
                )
                media.page(data, target, fmt == "autoplay")
                tests.append(media.inspect(target, data, movie))
                movie = None
        if "lesson" in todo:
            esc = html.escape
            lesson = (
                '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>body{max-width:760px;margin:5% auto;padding:20px;font:17px/1.7 system-ui;color:#193344}h2{color:#007267}</style><h1>'
                + esc(meta["title"])
                + "</h1><p>"
                + esc(meta["warning"])
                + "</p>"
            )
            for x in meta["lesson"]:
                lesson += (
                    "<h2>" + esc(x["heading"]) + "</h2><p>" + esc(x["body"]) + "</p>"
                )
            for p in parts:
                if p.get("drawing"):
                    lesson += (
                        '<p><a href="'
                        + esc(p["drawing"])
                        + '">'
                        + esc(p["name"])
                        + "</a></p>"
                    )
            add("lesson", "lesson.html").write_text(lesson)
        if "report" in todo:
            add("report", "report.md").write_text(
                "# "
                + meta["title"]
                + "\n\n"
                + meta["warning"]
                + "\n\n"
                + meta["verification"]
                + "\n\n~~~json\n"
                + json.dumps(tests, ensure_ascii=False, indent=2)
                + "\n~~~\n"
            )
        need(set(files) == want, "missing outputs " + str(want - set(files)))
        need(snapshot(src) == inputs, "inputs changed during build")
        write(
            dest / "checks.json",
            {
                "unit": unit,
                "outputs": snapshot(dest),
                "scope": digest(PLAN.read_bytes()),
                "inputs": inputs,
                "files": files,
                "held": held,
                "evidence": meta["evidence"],
                "limits": meta["warning"],
                "tests": tests,
            },
        )
        if out.exists():
            import time

            old = Path("history") / unit / str(time.time_ns())
            old.parent.mkdir(exist_ok=True, parents=True)
            out.rename(old)
        dest.rename(out)
        print(out, files)
