"""Duke Humanoid V2 local transfer test. Requires the source CSVs and three CAD files."""

import argparse
import shutil
import sys
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("skill", "inputs", "out"):
        parser.add_argument("--" + name, required=True, type=Path)
    a = parser.parse_args()
    sys.path.insert(0, str(a.skill.resolve() / "scripts"))
    from flow import need, rows, write
    from quality import mesh
    from render import load
    from robot_input import file_hash, inside, inventory
    from sheets import sheet

    root = a.inputs.resolve()
    out = a.out.resolve()
    need(
        not out.exists() and not out.is_relative_to(root),
        "use a new, separate output directory",
    )
    out.mkdir(parents=True)
    records = []
    with tempfile.TemporaryDirectory(dir=out) as td:
        src = Path(td)
        for name in ["cad-files.csv", "printed-parts.csv", "cnc-parts.csv"]:
            shutil.copyfile(inside(root, name), src / name)
        cad = list(rows(src / "cad-files.csv"))
        for code, bom, title, formats in [
            (
                "3DP_legP11_ankle_cover_a",
                "printed-parts.csv",
                "踝部护罩 A",
                ["STEP", "STL"],
            ),
            (
                "CNC_leg16_ankle_roll_output_shaft",
                "cnc-parts.csv",
                "踝滚转输出轴",
                ["STEP"],
            ),
        ]:
            matches = [(n, r) for n, r in rows(src / bom) if r["part_id"] == code]
            need(
                len(matches) == 1 and matches[0][1]["qty_per_robot"] == "2",
                code + " BOM",
            )
            ref, part = matches[0]
            record = {
                "part_id": code,
                "bom": bom,
                "row": ref,
                "qty_per_robot": 2,
                "source_notes": part["notes"],
                "cad": [],
            }
            for fmt in formats:
                refs = [
                    (n, r)
                    for n, r in cad
                    if r["part_id"] == code and r["rev"] == "01" and r["format"] == fmt
                ]
                need(len(refs) == 1, code + " " + fmt)
                line, r = refs[0]
                name = Path(r["path"]).name
                file = inside(root, r["path"] if (root / r["path"]).is_file() else name)
                need(
                    file.stat().st_size == int(r["bytes"])
                    and file_hash(file) == r["sha256"],
                    name + " digest",
                )
                shutil.copyfile(file, src / name)
                record["cad"].append(dict(row=line, **r))
                if fmt == "STL":
                    record["cover_mesh_assuming_mm"] = mesh(src / name)
                if fmt == "STEP":
                    shape = load(src / name)
                    need(len(shape.Solids()) == 1, name)
                    # A near-tangent view of the cover misses an extremum. The
                    # shaft has a spurious HLR curve at the original orientation.
                    # Reorient rigidly and retain the common solid/projection guard.
                    center = shape.BoundingBox().center.toTuple()
                    angle = 15 if code.startswith("3DP") else 90
                    local = shape.translate(tuple(-x for x in center)).rotate(
                        (0, 0, 0), (1, 0, 0), angle
                    )
                    record["drawing_frame"] = {
                        "origin_step_mm": center,
                        "active_rotation_x_deg": angle,
                    }
                    notes = [
                        "原坐标先减去下列中心 (mm)",
                        "X / Y / Z",
                        "  ".join(f"{n:.5f}" for n in center),
                        f"再绕 X 轴右手旋转 +{angle} 度",
                        "仅复核外形与可识别圆孔",
                        "单机用量 2，来源行 " + str(ref),
                        "护罩上下对应待核"
                        if code.startswith("3DP")
                        else "材料及配合要求待核",
                    ]
                    record["sheet"] = sheet(
                        {
                            "id": code,
                            "name": title,
                            "sheet": {"rev": "01", "notes": notes},
                        },
                        local,
                        out / (code + ".dxf"),
                        out / (code + ".pdf"),
                    )
            records.append(record)
        info = inventory(src)
        solids = [f for f in info["files"] if "solids" in f]
        need(len(solids) == 2 and all(r["valid"] for r in solids), "invalid topology")
        write(
            out / "duke.json",
            {
                "model": "Duke Humanoid V2",
                "scope": "两件 STEP 与 BOM 匹配及参考图读回。护罩 STL 按 mm 假设检查闭合、绕序与体积。未验证整机或生产适用性。",
                "parts": records,
                "inputs": [
                    {k: v for k, v in f.items() if k != "rows"} for f in info["files"]
                ],
                "drawings": {
                    f.name: file_hash(f) for f in out.glob("*.*") if f.is_file()
                },
            },
        )
    print(out / "duke.json")


if __name__ == "__main__":
    main()
