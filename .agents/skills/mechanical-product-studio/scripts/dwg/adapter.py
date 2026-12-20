"""Create a local AC1032 DWG and validate the independent LibreDWG readback."""

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import ezdxf
from ezdxf.math import Vec2, Vec3

if __package__:
    from . import bootstrap
else:
    import bootstrap

ABS_TOL = 1e-8
FIELDS = {
    "LINE": "start end",
    "CIRCLE": "center radius",
    "ARC": "center radius start_angle end_angle",
    "LWPOLYLINE": "flags const_width elevation",
    "SOLID": "vtx0 vtx1 vtx2 vtx3",
    "POINT": "location",
    "INSERT": "name insert xscale yscale zscale rotation column_count row_count column_spacing row_spacing",
    "TEXT": "text insert style height width rotation oblique halign valign text_generation_flag",
    "MTEXT": "insert style char_height width attachment_point",
    "DIMENSION": "geometry dimstyle text defpoint defpoint2 defpoint3 angle text_midpoint text_rotation",
}
DIM_FIELDS = [
    "dimlfac",
    "dimscale",
    "dimdec",
    "dimdsep",
    "dimzin",
    "dimatfit",
    "dimtxt",
    "dimtxsty",
    "dimblk",
    "dimblk1",
    "dimblk2",
    "dimasz",
    "dimtsz",
    "dimexo",
    "dimexe",
    "dimgap",
    "dimtad",
    "dimtih",
    "dimtoh",
    "dimpost",
    "dimtol",
    "dimtp",
    "dimtm",
    "dimtdec",
]


def text_content(entity):
    return entity.text if entity.dxftype() == "MTEXT" else entity.dxf.text


def dimension(entity):
    d = entity.dxf
    if d.dimtype & 7 not in (0, 1):
        raise ValueError(f"#{d.handle} requires a linear or aligned dimension")
    block = entity.get_geometry_block()
    if not block or not d.geometry.startswith("*D"):
        raise ValueError(f"DIMENSION #{d.handle} has no rendered anonymous block")
    measured = float(entity.get_measurement())
    factor = float(entity.override().get("dimlfac", 1.0))
    return {
        "handle": d.handle,
        "block": d.geometry,
        "style": d.dimstyle,
        "text": d.text,
        "display": [text_content(t) for t in block.query("TEXT MTEXT")],
        "measured_mm": measured,
        "dimlfac": factor,
        "scaled_mm": measured * factor,
    }


def attributes(dxf, keys):
    return {key: getattr(dxf, key) for key in keys.split()}


def record(entity):
    kind = entity.dxftype()
    d = entity.dxf
    values = attributes(d, "layer color true_color lineweight ltscale invisible")
    values.update(attributes(d, FIELDS[kind]))
    values.update(
        kind=kind,
        linetype=d.linetype.upper(),
        extrusion=d.extrusion,
        thickness=getattr(d, "thickness", 0.0),
    )
    if kind == "LWPOLYLINE":
        values["vertices"] = entity.get_points("xyseb")
    elif kind == "TEXT":
        values["placement"] = entity.get_placement()
    elif kind == "MTEXT":
        angle = math.radians(entity.get_rotation())
        values.update(
            text=entity.text, width=d.width or 0.0, axis=(math.cos(angle), math.sin(angle))
        )
    elif kind == "DIMENSION":
        style, override = entity.get_dim_style().dxf, entity.override()
        values.update(
            dimtype=d.dimtype & 7,
            measurement=dimension(entity),
            settings={k: override.get(k, getattr(style, k)) for k in DIM_FIELDS},
        )
    return values


def tables(doc):
    view = doc.viewports.get("*Active")[0].dxf
    model = doc.modelspace().dxf
    return {
        "view": attributes(view, "center height aspect_ratio"),
        "extents": [list(doc.header[key]) for key in ("$EXTMIN", "$EXTMAX")],
        "model_extents": [list(model.extmin), list(model.extmax)],
        "dimstyle": doc.header["$DIMSTYLE"],
        "ltscale": doc.header["$LTSCALE"],
        "layers": {
            layer.dxf.name: {
                **attributes(layer.dxf, "color true_color lineweight plot flags"),
                "linetype": layer.dxf.linetype.upper(),
            }
            for layer in doc.layers
        },
        "styles": {s.dxf.name: attributes(s.dxf, "font width height oblique") for s in doc.styles},
        "linetypes": {
            t.dxf.name.upper(): [v.value for v in t.pattern_tags.tags if v.code == 49]
            for t in doc.linetypes
        },
        "blocks": {b.name: b.block.dxf.base_point for b in doc.blocks},
    }


def compare_drawings(source, actual):
    stats = {
        "entities_checked": 0,
        "numbers_checked": 0,
        "max_abs_delta": 0.0,
        "absolute_tolerance": ABS_TOL,
    }

    def compare(a, b, path):
        if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
            for key in a:
                compare(a[key], b[key], f"{path}.{key}")
            return
        sequences = (list, tuple, Vec2, Vec3)
        if isinstance(a, sequences) and isinstance(b, sequences) and len(a) == len(b):
            for i, (left, right) in enumerate(zip(a, b)):
                compare(left, right, f"{path}[{i}]")
            return
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            delta = abs(a - b)
            if delta <= ABS_TOL:
                stats["numbers_checked"] += 1
                stats["max_abs_delta"] = max(stats["max_abs_delta"], delta)
                return
        elif a == b:
            return
        raise ValueError(f"Readback differs at {path} ({str(a)[:160]} vs {str(b)[:160]})")

    compare(tables(source), tables(actual), "tables")
    for block in source.blocks:
        result = actual.blocks[block.name]
        compare(len(block), len(result), f"{block.name}.count")
        for expected, observed in zip(block, result):
            path = f"{block.name}.{expected.dxftype()}#{expected.dxf.handle}"
            compare(expected.dxf.handle, observed.dxf.handle, f"{path}.handle")
            compare(record(expected), record(observed), path)
            stats["entities_checked"] += 1
    return stats


def inspect_dxf(path):
    doc = ezdxf.readfile(path, errors="strict")
    if doc.dxfversion != "AC1032" or doc.units != 4:
        raise ValueError(f"Expected AC1032 and $INSUNITS=4, got {doc.dxfversion}, {doc.units}")
    if not doc.modelspace():
        raise ValueError("Empty model space")
    style = doc.header.get("$DIMSTYLE", "")
    if style not in doc.dimstyles:
        raise ValueError(f"Missing current DIMSTYLE {style!r}. Create the DXF with setup=True.")
    if any(b.name.lower().startswith("*paper_space") and len(b) for b in doc.blocks):
        raise ValueError("Only model-space drawings are supported")
    for block in doc.blocks:
        if block.block.is_xref or block.block.dxf.xref_path:
            raise ValueError(f"Unsupported external reference in block {block.name}")
        for entity in block:
            if entity.dxftype() not in FIELDS:
                raise ValueError(f"Unsupported {entity.dxftype()} #{entity.dxf.handle}")
            if entity.dxftype() == "INSERT" and entity.attribs:
                raise ValueError(f"Unsupported attributes on INSERT {entity.dxf.name}")
    audit = doc.audit()
    if audit.errors or audit.fixes:
        raise ValueError("DXF audit: " + (audit.errors + audit.fixes)[0].message)
    return doc, {"errors": len(audit.errors), "fixes": len(audit.fixes)}


def summary(doc, audit, path, name):
    model = doc.modelspace()
    metadata = tables(doc)
    texts = [text_content(t) for t in model.query("TEXT MTEXT")]
    dims = [dimension(d) for d in model.query("DIMENSION")]
    return {
        "file": name,
        "sha256": bootstrap.digest(path),
        "bytes": path.stat().st_size,
        "audit": audit,
        "extents_mm": metadata["extents"],
        "model_extents_mm": metadata["model_extents"],
        "layer_properties": metadata["layers"],
        "linetype_patterns": metadata["linetypes"],
        "entity_count": len(model),
        "entity_counts": dict(Counter(e.dxftype() for e in model)),
        "layers": sorted(l.dxf.name for l in doc.layers),
        "layer_counts": dict(Counter(e.dxf.layer for e in model)),
        "text_count": len(texts),
        "texts": texts,
        "dimension_count": len(dims),
        "dimensions": dims,
        "blocks": {b.name: len(b) for b in doc.blocks if not b.name.startswith("*Model")},
        "fonts": {s.dxf.name: s.dxf.font for s in doc.styles},
    }


def command(args):
    result = subprocess.run(args, capture_output=True, text=True, timeout=180, check=False)
    if result.returncode:
        raise RuntimeError(
            f"{Path(args[0]).name} exited {result.returncode}. {result.stderr[:1200]}"
        )
    return result


def raw_styles(dwg, doc):
    # The DXF export of LibreDWG omits some zero values, e.g. DIMZIN=0.
    # Recover those values from LibreDWG's direct JSON reading of the same DWG.
    raw = command([bootstrap.READER, "-O", "minJSON", dwg])
    data = json.loads(raw.stdout)
    if data["created_by"] != "LibreDWG 0.15" or raw.stderr.strip() != "SUCCESS":
        raise ValueError("Unexpected LibreDWG version or diagnostic in raw readback")
    if data["FILEHEADER"]["version"] != "AC1032" or data["HEADER"]["INSUNITS"] != 4:
        raise ValueError("LibreDWG found incompatible version or units")
    styles = {o["name"]: o for o in data["OBJECTS"] if o.get("object") == "DIMSTYLE"}
    result = {}
    for name in sorted({d.dxf.dimstyle for d in doc.modelspace().query("DIMENSION")}):
        style = doc.dimstyles.get(name).dxf
        for field in DIM_FIELDS:
            value = styles[name].get(field.upper())
            if isinstance(value, (int, float)) and not style.hasattr(field):
                setattr(style, field, value)
        result[name] = {
            key: styles[name][key] for key in ("DIMLFAC", "DIMDEC", "DIMZIN", "DIMATFIT")
        }
    return result


def convert(source, target, tmp, report):
    report["stage"] = "input DXF"
    snapshot = tmp / "source.dxf"
    shutil.copyfile(source, snapshot)
    original, audit = inspect_dxf(snapshot)
    report["input"] = summary(original, audit, snapshot, source.name)
    report["stage"] = "build"
    bootstrap.ensure_tools()
    dwg, dxf = tmp / "output.dwg", tmp / "independent.dxf"
    report["stage"] = "ACadSharp"
    bridge = command([bootstrap.DOTNET, bootstrap.BRIDGE, snapshot, dwg])
    if bridge.stderr.strip():
        report["notifications"] = dict(Counter(bridge.stderr.splitlines()))
    direct = json.loads(bridge.stdout)
    report["acadsharp_readback"] = direct
    with dwg.open("rb") as file:
        if file.read(6) != b"AC1032" or direct["version"] != "AC1032":
            raise ValueError("Invalid DWG header")
    report["stage"] = "LibreDWG"
    external = command([bootstrap.READER, "-O", "DXF", "-o", dxf, dwg])
    report["libredwg"] = external.stderr.strip()
    if report["libredwg"] != "SUCCESS":
        raise ValueError("LibreDWG returned diagnostics. " + report["libredwg"][:500])
    reread, audit = inspect_dxf(dxf)
    report["dwg_dimension_styles"] = raw_styles(dwg, reread)
    report["stage"] = "comparison"
    result = summary(reread, audit, dwg, target.name)
    report["output"] = result
    report["verification"] = compare_drawings(original, reread)
    direct["layers"].sort()
    for key in ("entity_counts", "layers", "text_count", "dimension_count"):
        if direct[key] != result[key]:
            raise ValueError(f"Independent DWG readers differ at {key}")
    for value, dim in zip(direct["dimensions_mm"], result["dimensions"], strict=True):
        if not math.isclose(value, dim["measured_mm"], rel_tol=0, abs_tol=ABS_TOL):
            raise ValueError(f"Readers disagree on dimension #{dim['handle']}")
    if bootstrap.digest(source) != report["input"]["sha256"]:
        raise ValueError("Source changed during conversion")
    return dwg


def publish(path, data):
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        staged = Path(temp) / "report.json"
        staged.write_text(
            json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        staged.replace(path)


def main(source, target, report_path):
    if [p.suffix.lower() for p in (source, target, report_path)] != [".dxf", ".dwg", ".json"]:
        raise ValueError("Expected separate .dxf, .dwg and .json paths")
    if target.is_symlink() or report_path.is_symlink():
        raise ValueError("Output and report must not be symbolic links")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "status": "FAIL",
        "version": "AC1032",
        "units": "mm",
        "stage": "prepare",
        "software": {
            "writer": "ACadSharp 3.8.67 + DIMATFIT fix",
            "readers": ["ACadSharp 3.8.67 + DIMATFIT fix", "LibreDWG 0.15"],
            "dxf": f"ezdxf {ezdxf.__version__}",
            "autocad_tested": False,
        },
    }
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".dwg-", dir=target.parent) as folder:
            tmp = Path(folder)
            staged = convert(source, target, tmp, report)
            report["stage"] = "publish"
            old = tmp / "previous.dwg"
            if target.exists():
                os.link(target, old)
            staged.replace(target)
            try:
                publish(report_path, {**report, "status": "PASS", "stage": "complete"})
            except Exception:
                if old.exists():
                    old.replace(target)
                else:
                    target.unlink()
                raise
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
        publish(report_path, report)
        raise
    print(f"PASS AC1032 {target} ({report['output']['entity_count']} model-space entities)")


if __name__ == "__main__":
    try:
        main(*(Path(p).absolute() for p in sys.argv[1:]))
    except (
        OSError,
        ValueError,
        RuntimeError,
        subprocess.SubprocessError,
        ezdxf.DXFError,
    ) as error:
        sys.exit(f"DWG export failed. {error}")
