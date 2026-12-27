"""One-axis lever practice batch. All dimensions in mm; zero frame is the pivot."""

import math
import shutil
import subprocess
import sys
from contextlib import chdir
from pathlib import Path

import cadquery as cq
import media
from flow import ASSETS, need, read, write
from render import load
from robot_input import inventory

KIT = ASSETS / "practice"
FLOW = Path(__file__).with_name("flow.py").resolve()
UNIT = "P001/HINGE"


def batch(*cmd):
    subprocess.run([sys.executable, "-B", FLOW, *cmd], check=True)


def motion(src, parts, shapes, samples, length):
    from playwright.sync_api import sync_playwright

    data = media.prepare(
        parts, shapes, {"title": f"摇臂运动 · 孔距 {length:g} mm", "warning": ""}
    )
    data.update(
        samples=samples, note="设计轨迹 · 分段匀速 · 仅作机构练习", view=[0, -0.55, 1]
    )
    for part in data["parts"]:
        part["move"] = [-length, 0, 0]
    target = src / "motion.html"
    media.page(data, target)
    html = target.read_text().replace("</body>", "").replace("</html>", "")
    target.write_text(
        html + "<script>" + (KIT / "motion.js").read_text() + "</script></html>"
    )
    with sync_playwright() as pw:
        browser = media.browser(pw)
        p = browser.new_page(offline=True)
        p.goto(target.as_uri())
        p.wait_for_function(
            "document.querySelector('#time')?.value > 0.02", timeout=6000
        )
        p.click("#zero")
        for s in samples:
            angle = p.evaluate(
                "(t)=>{show(t);return meshes[1].rotation.z}", s["time_s"]
            )
            need(math.isclose(angle, s["q"]["swing"], abs_tol=1e-10), "motion angle")
        browser.close()


def practice(out, length):
    need(24 <= length <= 80, "length must be 24–80 mm")
    out.mkdir(parents=True)
    with chdir(out):
        src = out / "source" / UNIT
        src.mkdir(parents=True)
        batch("intake", KIT / "catalog.csv")
        catalog = read("catalog.json")
        warning = "教学设计，未验证防脱、受力及制造条件。"
        catalog["products"][0].update(
            scores=[3, 4, 3],
            reason="内置单轴练习件",
            effort="两件",
            sources=["hinge.urdf", "trace.csv", "parameters.json"],
            gaps=warning,
            units=[{"id": "HINGE", "name": "摇臂", "parts": ["base", "arm"]}],
        )
        formats = [
            "urdf",
            "step",
            "pdf",
            "dxf",
            "interactive",
            "lesson",
            "bom",
            "report",
        ]
        catalog["formats"] = formats
        write("catalog.json", catalog)
        batch("menu")
        write(
            "selection.json",
            {
                "products": [{"id": "P001", "units": [{"id": "HINGE"}]}],
                "formats": formats,
                "sample": UNIT,
            },
        )
        batch("select", "selection.json")
        batch("check", UNIT)
        base = (
            cq.Workplane("XY")
            .circle(17)
            .extrude(4)
            .faces(">Z")
            .workplane()
            .circle(4)
            .extrude(8)
        )
        arm = (
            cq.Workplane("XY", origin=(length / 2, 0, 4))
            .box(length + 16, 16, 6, centered=(True, True, False))
            .edges("|Z")
            .fillet(5)
        )
        for x, radius in [(0, 4.1), (length, 2)]:
            arm = arm.cut(
                cq.Workplane("XY", origin=(x, 0, 3)).circle(radius).extrude(9)
            )
        parts = []
        shapes = []
        for code, wp, name, color, move, info in [
            ("base", base, "带轴底座", "#376587", 0, "轴径 8 mm，轴线沿 Z"),
            ("arm", arm, "摇臂", "#e6933b", 20, f"孔距 {length:g} mm，直径间隙 0.2 mm"),
        ]:
            wp.val().exportStep(str(src / (code + ".step")))
            wp.val().exportStl(str(src / (code + ".stl")))
            shapes.append(load(src / (code + ".step")))
            parts.append(
                {
                    "id": code,
                    "file": code + ".step",
                    "name": name,
                    "kind": "自制",
                    "grade": "设计",
                    "color": color,
                    "info": info,
                    "stage": int(bool(move)),
                    "move": [0, 0, move],
                    "action": "沿 +Z 提离枢轴" if move else "固定底座",
                    "drawing": code + ".pdf",
                    "sheet": {
                        "rev": "L" + f"{length:g}",
                        "notes": [info, "同 STEP 坐标，单位 mm", "材料与公差待定"],
                    },
                }
            )
        (src / "hinge.urdf").write_text(
            (KIT / "hinge.urdf.in").read_text().format(length_m=length / 1000)
        )
        shutil.copyfile(KIT / "trace.csv", src / "trace.csv")
        write(
            src / "parameters.json",
            {"length_mm": length, "python": sys.version, "cadquery": cq.__version__},
        )
        data = inventory(src, "hinge.urdf", "trace.csv")
        samples = data["kinematics"]["samples"]
        write(src / "inventory.json", data)
        overlaps = {}
        for i in range(-6, 7):
            moved = shapes[1].rotate((0, 0, 0), (0, 0, 1), i * 15)
            overlaps[f"{i * 15} deg"] = shapes[0].intersect(moved).Volume()
        for i in range(1, 11):
            overlaps[f"{i * 2} mm"] = (
                shapes[0].intersect(shapes[1].translate((0, 0, i * 2))).Volume()
            )
        need(max(map(abs, overlaps.values())) < 1e-6, "solid interference")
        write(src / "overlap_mm3.json", overlaps)
        motion(src, parts, shapes, samples, length)
        write(
            src / "assembly.json",
            {
                "unit": UNIT,
                "title": f"单轴摇臂 · 孔距 {length:g} mm",
                "warning": warning,
                "evidence": ["parameters.json", "inventory.json", "overlap_mm3.json"],
                "parts": parts,
                "prepared": {
                    "urdf": ["hinge.urdf", "arm.stl", "base.stl"],
                    "lesson": ["motion.html"],
                },
                "verification": "STEP 实体交集抽查：旋转 −90° 至 90° 每 15°，拆装 +Z 0 至 20 mm 每 2 mm，交叠体积低于 1e-6 mm³。运动网页四个关键帧核对角度，未作连续碰撞分析。",
            },
        )
        batch("build", UNIT)
        batch("seal", UNIT)
