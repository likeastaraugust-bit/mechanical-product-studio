"""Portable integration tests, run with Python 3.12 and the skill's dependencies."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("robot_input.py").resolve()
FIXTURE = """<robot name="bench">
<link name="base"/><link name="elbow"/><link name="rail"/><link name="tcp"/>
<joint name="tip" type="fixed"><parent link="rail"/><child link="tcp"/><origin xyz=".03 0 0"/></joint>
<joint name="extend" type="prismatic"><parent link="elbow"/><child link="rail"/><axis xyz="1 0 0"/><limit lower="0" upper=".1" velocity=".2"/></joint>
<joint name="spin" type="revolute"><parent link="base"/><child link="elbow"/><axis xyz="0 0 1"/><limit lower="-2" upper="2"/></joint>
</robot>"""
TRACE = "time_s,spin,extend\n0,0,0\n1,1.5707963267948966,.05\n"


class Portable(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name) / "out"
        self.root = Path(tmp.name) / "robot"
        self.root.mkdir()

    def invoke(self, *args, ok=True):
        self.assertTrue(SCRIPT.is_file(), "missing portable CLI")
        result = subprocess.run(
            [sys.executable, "-B", SCRIPT, *args, "--out", self.out],
            check=False,
            cwd=self.root.parent,
            text=True,
            capture_output=True,
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("STOP:", result.stderr)
            self.assertFalse((self.out / "inventory.json").exists())

    def check_model(self, model=FIXTURE, trace=TRACE, ok=True):
        (self.root / "unit.urdf").write_text(model)
        (self.root / "q.csv").write_text(trace)
        self.invoke(
            "inspect", self.root, "--urdf", "unit.urdf", "--trajectory", "q.csv", ok=ok
        )
        if ok:
            return json.loads((self.out / "inventory.json").read_text())["kinematics"]

    def test_fk_maps_named_columns_and_child_first_xml(self):
        k = self.check_model()
        self.assertEqual(k["order"], ["spin", "extend"])
        self.assertAlmostEqual(k["samples"][0]["tips_mm"]["tcp"][0], 30)
        self.assertAlmostEqual(k["samples"][1]["tips_mm"]["tcp"][1], 80)

    def test_reject_bad_paths_tree_and_axis(self):
        for model in [
            FIXTURE.replace("0 0 1", "0 0 0"),
            FIXTURE.replace('link="rail"/><child', 'link="tcp"/><child'),
            FIXTURE.replace(
                '<link name="base"/>',
                '<link name="base"><visual><geometry><mesh filename="../outside.stl"/></geometry></visual></link>',
            ),
        ]:
            (self.root.parent / "outside.stl").write_text("external")
            self.check_model(model, ok=False)

    def test_reject_limits_missing_axes_speed_nonfinite(self):
        for trace in [
            TRACE.replace(".05", ".11"),
            TRACE.replace("1,1.", ".01,1."),
            TRACE.replace("spin", "other"),
            TRACE.replace(".05", "nan"),
        ]:
            self.check_model(trace=trace, ok=False)

    def test_preserve_equal_basenames_and_reject_texture_escape(self):
        for side in ("left", "right"):
            (self.root / side).mkdir()
            (self.root / side / "pad.obj").write_text("# " + side)
        mesh = '<visual><geometry><mesh filename="package://left/pad.obj"/></geometry></visual><collision><geometry><mesh filename="right/pad.obj"/></geometry></collision>'
        model = FIXTURE.replace(
            '<link name="rail"/>', f'<link name="rail">{mesh}</link>'
        )
        bad = model.replace(
            "</robot>",
            '<material name="m"><texture filename="../texture.png"/></material></robot>',
        )
        (self.root.parent / "texture.png").write_text("external")
        self.check_model(bad, ok=False)
        k = self.check_model(model)
        self.assertEqual(
            [m["path"] for m in k["meshes"]], ["left/pad.obj", "right/pad.obj"]
        )

    def test_inventory_counts_multiple_step_roots(self):
        import cadquery as cq
        from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer

        writer = STEPControl_Writer()
        for x in (0, 10):
            shape = cq.Workplane("XY").box(1, 2, 3).translate((x, 0, 0)).val()
            writer.Transfer(shape.wrapped, STEPControl_AsIs)
        writer.Write(str(self.root / "pair.step"))
        self.invoke("inspect", self.root)
        record = json.loads((self.out / "inventory.json").read_text())["files"][0]
        self.assertEqual(record["solids"], 2)
        self.assertAlmostEqual(record["size_mm"][0], 11)
        self.assertAlmostEqual(record["volume_mm3"], 12)

    def test_practice_rebuild(self):
        self.invoke("practice", "--length-mm", "52")
        unit = self.out / "out/P001/HINGE"
        self.assertTrue((unit / "assembly.step").stat().st_size > 1000)
        self.assertTrue((unit / "interactive.html").is_file())
        self.assertTrue((unit / "motion.html").is_file())
        self.assertTrue((unit / "arm.pdf").is_file())
        for name in ["hinge.urdf", "arm.stl", "base.stl"]:
            self.assertTrue((unit / name).is_file(), name)
        from quality import drawing

        self.assertEqual(drawing(unit / "arm.dxf", [68, 16, 52, 6]), 4)
        self.assertTrue((self.out / "qa/P001/HINGE/snapshot.json").is_file())
        k = json.loads((self.out / "source/P001/HINGE/inventory.json").read_text())[
            "kinematics"
        ]
        self.assertAlmostEqual(k["samples"][0]["tips_mm"]["tcp"][0], 52)
        self.assertAlmostEqual(k["samples"][1]["tips_mm"]["tcp"][1], 52)


if __name__ == "__main__":
    unittest.main()
