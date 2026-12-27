"""Portable checksum verification, environment check and semantic R42 comparison."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[2]
UNIT = "P001/R42"


def require(test, reason):
    if not test:
        raise ValueError(reason)


def environment():
    import cadquery as cq
    import imageio_ffmpeg
    import ezdxf
    from playwright.sync_api import sync_playwright

    require(cq.Workplane("XY").box(1, 1, 1).val().isValid(), "CAD kernel")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel=None if Path(pw.chromium.executable_path).exists() else "chrome"
        )
        page = browser.new_page(offline=True)
        page.set_content('<meta charset="UTF-8"><p>腕部快换</p>')
        chrome = browser.version
        session = page.context.new_cdp_session(page)
        session.send("DOM.enable")
        session.send("CSS.enable")
        root = session.send("DOM.getDocument")["root"]["nodeId"]
        node = session.send("DOM.querySelector", {"nodeId": root, "selector": "p"})[
            "nodeId"
        ]
        fonts = session.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]
        browser.close()
    require(fonts, "Check CJK font installation")
    return dict(
        python=platform.python_version(),
        system=platform.platform(),
        cadquery=cq.__version__,
        ezdxf=ezdxf.__version__,
        chrome=chrome,
        fonts=fonts,
        ffmpeg=imageio_ffmpeg.get_ffmpeg_version(),
    )


def verify():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    for name, r in manifest.items():
        p = ROOT / name
        require(
            p.resolve().is_relative_to(ROOT)
            and not p.is_symlink()
            and p.stat().st_size == r["bytes"]
            and hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"],
            name,
        )
    subprocess.run(
        [
            sys.executable,
            "-B",
            ROOT / "skills/humanoid-robot-studio/scripts/flow.py",
            "status",
            UNIT,
        ],
        cwd=ROOT / "batch",
        check=True,
    )
    return dict(files=len(manifest))


def probe(batch):
    import cadquery as cq
    import ezdxf
    from pypdf import PdfReader
    from playwright.sync_api import sync_playwright

    root = batch.resolve() / "out" / UNIT
    checks = json.loads((root / "checks.json").read_text())
    for name, h in checks["outputs"].items():
        require(hashlib.sha256((root / name).read_bytes()).hexdigest() == h, name)
    v = checks["tests"][0]["project_verification"]
    d = v["depth_mm"]
    steps = {}

    def geom(s):
        return [round(x, 4) for x in (*s.Center().toTuple(), s.Volume())]

    for f in root.glob("*.step"):
        ss = cq.importers.importStep(str(f)).solids().vals()
        require(ss and all(s.isValid() and s.Volume() > 0 for s in ss), f)
        steps[f.stem] = sorted(map(geom, ss))
    require(len(steps["R42"]) == 19 and len(steps) == 22, "STEP count")
    dims = {}
    for f in root.glob("*.dxf"):
        doc = ezdxf.readfile(f)
        dims[f.stem] = [
            round(e.get_measurement() * e.override().get("dimlfac", 1), 5)
            for e in doc.modelspace().query("DIMENSION")
        ]
    require(len(dims) == 6 and dims["A03"] == [66, 6, 42, d, 16, 6.2], "A03 dimensions")
    require(len(PdfReader(root / "R42.pdf").pages) == 6, "Drawing count")
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel=None if Path(pw.chromium.executable_path).exists() else "chrome",
            args=["--enable-unsafe-swiftshader"],
        )
        page = browser.new_page(offline=True)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((root / "index.html").as_uri())
        page.wait_for_function("!!window.viewer")
        page.evaluate("viewer.select('T10');viewer.switchMode('explode')")
        require("T10" in page.locator("#part").inner_text(), "lost selection")
        for mode, expected in [("flat", "29.70"), ("seat", "0.00")]:
            page.evaluate("(m)=>viewer.switchMode(m)", mode)
            require(expected in page.locator("#measure").inner_text(), mode)
        require(f"{d:.2f}" in page.locator("#lesson").inner_text(), "stale depth")
        poses = page.evaluate("""()=>['explode','motion'].map(m=>{
          viewer.switchMode(m);return [0,.5,1].map(t=>{viewer.set(t);return viewer.positions()})})""")
        browser.close()
    require(not errors, errors)
    return dict(
        steps=steps,
        dims=dims,
        poses=poses,
        depth=d,
        overlap=v["flat_head_without_counterbore_interference_mm3"],
        angles=v["angle_deg_lift_mm"],
        static=v["static_overlaps"],
    )


def compare(before, after):
    a, b = probe(before), probe(after)
    for k in ["poses", "overlap", "angles", "static"]:
        require(a[k] == b[k], k)
    changed = [k for k in sorted(a["steps"]) if a["steps"][k] != b["steps"][k]]
    changed_dims = [k for k in sorted(a["dims"]) if a["dims"][k] != b["dims"][k]]
    diff = a["depth"] != b["depth"]
    require(changed == (["A03", "R42", "U00", "U01"] if diff else []), changed)
    require(changed_dims == (["A03"] if diff else []), changed_dims)
    return dict(
        geometry_changes=changed,
        dimension_changes=changed_dims,
        poses_checked=len(a["angles"]),
        trial_overlap_mm3=a["overlap"],
        results=[
            dict(
                depth_mm=r["depth"],
                remaining_mm=round(6 - r["depth"], 5),
                recess_mm=round(r["depth"] - 3, 5),
                insert_mm=round(2 + r["depth"], 5),
                A03_volume_mm3=r["steps"]["A03"][0][-1],
                U01_center_z_mm=r["steps"]["U01"][0][2],
            )
            for r in (a, b)
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group()
    args.add_argument("--environment", action="store_true")
    args.add_argument("--compare", nargs=2, type=Path, metavar=("BASE", "NEW"))
    a = parser.parse_args()
    result = (
        compare(*a.compare)
        if a.compare
        else environment()
        if a.environment
        else verify()
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
