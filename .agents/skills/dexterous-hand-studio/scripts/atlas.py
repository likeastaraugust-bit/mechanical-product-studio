"""Draw in part coordinates, with the pin bores facing the reader."""

from hand import *
from sheets import sheet
from pypdf import PdfWriter
from dwg.adapter import main as bridge


def draw(cfg, out, dwg):
    folder = out / "drawings"
    folder.mkdir(exist_ok=True)
    atlas = PdfWriter()
    result = []
    for file in sorted((out / "parts").glob("*.step")):
        key = file.stem
        s = cq.importers.importStep(str(file)).val()
        spec = {"rev": "R1"}
        pin = cfg["pin"]
        hole = cfg["hole"]
        fit = [
            f"Pin D{pin:g} +/-0.02  /  bore D{hole:g} +/-0.05",
            f"Diam. clearance {hole - pin - 0.07:.2f} to {hole - pin + 0.07:.2f} mm",
            "Proposed fit only. Verify by gauges.",
            "Axial retention not included.",
        ]
        if key == "P00":
            title = "PALM FRAME"
            notes = [
                "XYZ = part STEP axes",
                "PA12 / prototype candidate",
                "4 x D4.4 THRU / wrist test pattern",
                "Pitch of roots 22 / inspect by CMM",
                "10 lug bores in five coaxial pairs",
                "Check each pair with a gauge pin.",
            ]
            spec["section_y"] = 10
        elif key == "AX":
            title = "HINGE PIN"
            notes = [
                "XYZ = part STEP axes",
                "304 stainless / candidate",
                "L 16.60 +/-0.05 / axis X",
                "16 pcs / check OD by micrometer",
                "Deburr both ends.",
            ]
        else:
            s = s.rotate(O, (1, 1, 1), -120)
            title = {
                "A": "THUMB ROOT",
                "B": "THUMB CROSS LINK",
                "D": "DISTAL PAD",
                "F": "FINGER LINK",
            }[key[0]]
            spec["section_y"] = 0
            notes = [
                "XYZ = YZX of part STEP",
                "PA12 / ream after printing (trial)",
                "Tongue 7.40 +/-0.05 / base R6",
            ]
            if key.startswith("D"):
                notes += [
                    "Pad 15 x 13 / corner R3",
                    f"Axis to end {key[1:]} / pad starts X=7",
                ]
            else:
                notes += [
                    f"Pitch {key[1:]} +/-0.10 / check by CMM",
                    "Fork gap 8 +/-0.05 / ear 4 each",
                    "Axes at 90 deg"
                    if key[0] in "AB"
                    else "Parallel axes / verify alignment",
                ]
        spec["notes"] = notes + fit
        dxf = folder / (key + ".dxf")
        pdf = folder / (key + ".pdf")
        rec = sheet(dict(id=key, name=title, sheet=spec), s, dxf, pdf)
        if dwg:
            import tempfile

            with tempfile.TemporaryDirectory() as temp:
                log = Path(temp) / "dwg.json"
                bridge(dxf.resolve(), dxf.with_suffix(".dwg").resolve(), log)
                rec["AC1032_readback"] = read(log)["output"]["entity_count"]
        atlas.append(str(pdf))
        result.append(rec)
        print(key, rec, flush=True)
    atlas.write(str(out / "atlas.pdf"))
    write(out / "sheets.json", result)
    sync_links(out)


if __name__ == "__main__":
    draw(read(sys.argv[1]), Path(sys.argv[2]), "--dwg" in sys.argv)
