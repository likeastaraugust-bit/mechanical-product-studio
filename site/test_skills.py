"""Regression tests for the three standalone Skill folders. Requires CAD dependencies."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from hashlib import sha256
from sync_skills import sync, SKILLS


class Shared(unittest.TestCase):
    def test_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            for name in ["a", "b", "c"]:
                (root / name).mkdir()
                (root / name / "part").write_bytes(b"old")
            ledger = root / "ledger.json"
            ledger.write_text(
                json.dumps(
                    {
                        "part": {
                            "sha256": sha256(b"old").hexdigest(),
                            "source": "a",
                            "targets": ["b", "c"],
                        }
                    }
                )
            )
            (root / "a/part").write_bytes(b"new")
            self.assertTrue(sync(root, ledger))
            with self.assertRaises(ValueError):
                sync(root, ledger, check=True)
            (root / "c/part").write_bytes(b"local")
            with self.assertRaises(ValueError):
                sync(root, ledger, apply=True)
            self.assertEqual((root / "b/part").read_bytes(), b"old")
            (root / "c/part").write_bytes(b"old")
            sync(root, ledger, apply=True)
            self.assertFalse(sync(root, ledger, check=True))
            self.assertEqual((root / "b/part").read_bytes(), b"new")

    def test_each_skill(self):
        sync(check=True)
        for folder in sorted(SKILLS.glob("*-studio")):
            with self.subTest(skill=folder.name), tempfile.TemporaryDirectory() as d:
                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        Path(__file__).resolve(),
                        folder / "scripts",
                    ],
                    check=True,
                    cwd=d,
                )


def geometry():
    sys.path.insert(0, sys.argv[1])
    import numpy as np
    import cadquery as cq
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
    import quality as q
    import projection as p
    from sheets import sheet

    # +Z is on the reader's right in the left view. Only the +Y,+Z corner is cut.
    shape = (
        cq.Workplane("XY")
        .box(41.123, 18, 12)
        .edges("|X and >Y and >Z")
        .chamfer(2)
        .val()
    )
    left = p.first_angle(p.basis("X", "Y"))[1]
    assert np.allclose(left[2], [-1, 0, 0])
    outline = np.vstack(
        [xy for layer, xy in p.project(shape, left) if layer == "OBJECT"]
    )
    assert any(np.allclose(x, [4, 9]) for x in outline)
    assert any(np.allclose(x, [6, 7]) for x in outline)
    assert not any(np.allclose(x, [6, 9]) for x in outline)
    np.testing.assert_allclose(
        p.dimension_bounds(shape, left, outline), [[-6, -9], [6, 9]]
    )
    try:
        p.dimension_bounds(shape, left, outline + 1)
    except ValueError:
        pass
    else:
        raise AssertionError("stale projection accepted")
    sheet(
        {"id": "T1", "name": "chamfer", "sheet": {"rev": "A", "notes": ["test"]}},
        shape,
        "sample.dxf",
        None,
    )
    assert q.drawing("sample.dxf", [41.123, 18, 12]) == 3
    writer = STEPControl_Writer()
    for x in (0, 100):
        writer.Transfer(shape.translate((x, 0, 0)).wrapped, STEPControl_AsIs)
    writer.Write("pair.step")
    assert q.measure("pair.step")["solids"] == 2
    v = [{"basis": "资料", "source": r, "value": r} for r in ["A", "B"]]
    assert (
        len(
            q.evidence([dict(id="x", required=["mat", "hard"], facts={"mat": v})])[0][
                "issues"
            ]
        )
        == 2
    )
    root = Path("parts")
    for hand in ("left", "right"):
        folder = root / hand
        folder.mkdir(parents=True)
        (folder / "mesh.stl").write_text(hand)
    (root / "robot.urdf").write_text(
        '<robot><mesh filename="left/mesh.stl"/><mesh filename="right/mesh.stl"/></robot>'
    )
    paths = ["robot.urdf", "left/mesh.stl", "right/mesh.stl"]
    assert q.robot_files(root, paths)["files"] == 3
    try:
        q.robot_files(root, paths[:-1])
    except ValueError:
        pass
    else:
        raise AssertionError("missing right mesh accepted")


if __name__ == "__main__":
    if len(sys.argv) == 2 and Path(sys.argv[1]).is_dir():
        geometry()
    else:
        unittest.main()
