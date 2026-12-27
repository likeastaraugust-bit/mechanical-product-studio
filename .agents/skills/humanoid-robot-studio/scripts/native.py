"""Run only under FreeCAD Python with its lib on PYTHONPATH."""

# isort: off
# FreeCAD resets __main__ during initialization. Import it before the other modules.
import FreeCAD as App
import json, sys
from pathlib import Path
import Part

src, target = map(Path, sys.argv[1:])
d = App.newDocument("Sample")
meta = json.loads((src / "assembly.json").read_text())
if meta.get("license") == "MIT":
    d.License = "MIT"
    d.LicenseURL = "https://opensource.org/license/mit"
parts = meta["parts"]
for rec in parts:
    item = d.addObject("Part::Feature", "Item_" + rec["id"])
    item.Label = rec["id"] + " " + rec["name"]
    item.Shape = Part.read(str(src / rec["file"]))
    item.addProperty("App::PropertyString", "Evidence", "Review")
    item.Evidence = rec["grade"] + " / " + rec["info"]
d.recompute()
d.saveAs(str(target))
App.closeDocument(d.Name)
d = App.openDocument(str(target))
if len(d.Objects) != len(parts) or not all(
    x.Shape.isValid() and x.Shape.Volume > 0 for x in d.Objects
):
    raise ValueError("FCStd readback failed")
App.closeDocument(d.Name)
