"""Regenerate the R42 pilot in a new revision. Never copy a review or approve a batch."""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).resolve().parent
UNIT = "P001/R42"
SKILL = HERE.parents[1] / ".agents/skills/humanoid-robot-studio"
if (HERE.parents[1] / "skills/humanoid-robot-studio").is_dir():
    SKILL = HERE.parents[1] / "skills/humanoid-robot-studio"
UNITS = [
    (
        "R42",
        "腕部快换看样",
        "M000330、M000331 接口依据，19 个安装实例，A02 对照，六张图",
    ),
    ("BODY", "RP1.3.4 原机", "整机树、配置物料、运动与接口"),
    ("PARTS", "原机分件与制造图", "逐件核对历史 140 份同号 STEP、两项缺件及待核项"),
    ("INSERT", "精密插轴工位", "底板、轴套、阶梯轴"),
    ("G9", "两级传动台架", "齿轮、轴系、传动比与避空"),
    ("CELL", "双臂协同", "快换、定位、夹爪与作业空间"),
]
FORMATS = ["step", "stl", "interactive", "pdf", "dxf", "bom", "report"]


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def write(p, obj):
    Path(p).write_text(
        json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def brief(data, origin):
    d = data["depth_mm"]
    return f"""# R42 腕部快换 · 数字样件

RP1.3.4 双七轴臂配置。以两份原厂 CAD 为依据，研究自研 Q3 旋锁在腕端的安装空间。局部工程复原目标 L3，运动分析 L2。审阅状态按本批 qa 记录，实物未测，禁止带载。

## 对照实验

1. 在 [工作台](index.html) 查看[上游版本]({origin["repository"]})的 M000330 与 M000331。两孔中心 X = ±21、Y = 0 mm，直径与 Z 范围见 checks.json。原始哈希见复建包 source/origin.json。RP330 是前者沿 Z 平移 17 mm 的安装实例。后者仅作对照。
2. 切到 A02 平盖。右孔 Ø5.5 × 3 mm 圆柱头包络与 T10 相交 {data["flat_head_without_counterbore_interference_mm3"]:.5f} mm³。此处比较项目试配方案，不能推断原厂存在干涉。
3. A03 在反面开两处 Ø6.2 深 {d:g} mm 的沉座，头顶退入 {d - 3:.2f} mm，盖板余厚 {6 - d:.2f} mm，M3×8 候选伸入固定件 {2 + d:.2f} mm。U01 与 T10 无正体积交集。A02 与 M000331 均不计入 [19 件安装清单](BOM.csv)。停靠叉仅见 Q3 源方案。
4. 先转 −45°，再抬 26 mm。对读回的 STEP 逐对检查装配位，再核对两个刚体组间 {len(data["angle_deg_lift_mm"])} 个离散位姿，未发现超过 0.00001 mm³ 的相交。采样详见 checks.json。爆炸图仅解释层次，未校核连续扫掠、工具可达性或带线拆装。

## 复核与试形

[六页图册](R42.pdf)配套同号 DXF，覆盖总装与五种关键件。螺纹、六角孔和紧固件按图示包络理解。图中自定尺寸、公差、材料及处理均为设计候选。外购件内部、有效旋合、孔底余量、预紧、防松、防倒转、防坠及真实载荷尚缺证据。先核对实物孔系和工具空间，再确定公差链、热处理变形、硬度与终加工量。未经验证不得用于生产。

A03.stl 按 mm 导入，{data["mesh"]["triangles"]} 个三角面，已检查闭合、绕序与正体积。可用 PLA 试形，沉座朝上，先打印孔径试片核对收缩和配合。切片复核桥接和支撑，去毛刺后用深度规和塞规测量并记录。尚无切片、全网格自交专项或实物检验结论。打印件仅用于空间核对。

复建时在副本内修改 --depth。重新比对 A03、U00、U01、局部装配、图纸、BOM、工作台与碰撞结果。任何改版都须重新封存和审阅。其余原机、原机分件、精密插轴、G9 与 CELL 等待看样后的批量授权。
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--skill", default=SKILL, type=Path)
    parser.add_argument("--depth", type=float, default=3.2)
    a = parser.parse_args()
    skill = a.skill.resolve()
    out = a.out.resolve()
    sys.path[:0] = [str(HERE / "tools"), str(skill / "scripts")]
    import drawings
    import model
    import viewer
    from quality import sha

    def flow(*args):
        subprocess.run(
            [sys.executable, "-B", skill / "scripts/flow.py", *args],
            check=True,
            cwd=out,
        )

    out.mkdir(parents=True)
    os.chdir(out)
    Path("products.csv").write_text(
        "name,model\nRoboParty,RP1.3.4 28DOF\n", encoding="utf-8"
    )
    flow("intake", "products.csv")
    catalog = read("catalog.json")
    origin = read(HERE / "source/origin.json")
    catalog["products"][0].update(
        scores=[4, 5, 5],
        sources=[origin["repository"]],
        effort="先做一个总成，再分批",
        reason="有同版原件与孔系，试配可复现，工艺实测缺失",
        gaps="螺纹、承载、工艺与实物检验待核",
        units=[
            dict(id=k, name=n, parts=p, pilot=k == "R42", recommend=True)
            for k, n, p in UNITS
        ],
    )
    catalog["formats"] = FORMATS
    write("catalog.json", catalog)
    flow("menu")
    write(
        "selection.json",
        dict(
            sample=UNIT,
            formats=FORMATS,
            products=[dict(id="P001", units=[dict(id=k) for k, _, _ in UNITS])],
        ),
    )
    flow("select", "selection.json")
    flow("check", UNIT)
    src = out / "source" / UNIT
    src.mkdir(parents=True)
    os.chdir(src)
    shutil.copytree(HERE / "source", "original")
    shutil.copytree(
        HERE / "tools",
        "recipe/tools",
        ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc"),
    )
    shutil.copyfile(__file__, "recipe/rebuild.py")
    write(
        "parameters.json",
        dict(
            depth_mm=a.depth,
            python=platform.python_version(),
            platform=platform.platform(),
            packages={
                name: version(name)
                for name in [
                    "cadquery",
                    "cadquery-ocp",
                    "ezdxf",
                    "trimesh",
                    "pypdf",
                    "playwright",
                    "numpy",
                ]
            },
            skill={
                str(p.relative_to(skill)): sha(p)
                for p in sorted(skill.rglob("*"))
                if p.is_file() and p.suffix in [".py", ".js", ".html", ".txt"]
            },
        ),
    )
    u, data = model.build(src / "original", a.depth)
    drawings.build(src)
    viewer.build(src, skill / "assets/vendor.min.js")
    Path("report.md").write_text(brief(data, origin), encoding="utf-8")
    parts = [
        dict(
            r,
            kind="接口"
            if r["id"] == "RP330"
            else "紧固"
            if r["grade"] == "候选"
            else "自制",
        )
        for r in u.rows
    ]
    prepared = dict(
        interactive=["R42/index.html"],
        bom=["R42/BOM.csv"],
        report=["report.md"],
        step=["R42/R42.step", "R42/A02.step", "R42/M000331.step"]
        + ["R42/parts/" + r["id"] + ".step" for r in parts],
        pdf=["R42.pdf"],
        dxf=sorted(p.name for p in src.glob("*.dxf")),
        stl=["R42/print-fit/A03.stl"],
    )
    if len(prepared["dxf"]) != 6:
        raise ValueError("Missing DXF")
    write(
        "assembly.json",
        dict(
            unit=UNIT,
            title=u.cn,
            warning=u.warning,
            evidence=[origin],
            parts=parts,
            verification=data,
            prepared=prepared,
        ),
    )
    flow("build", UNIT)
    flow("seal", UNIT)


if __name__ == "__main__":
    main()
