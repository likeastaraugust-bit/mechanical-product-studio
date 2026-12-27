"""First-angle editable review sheet. Special tolerances and manufacturing definition need project work."""

import itertools

import ezdxf
import numpy as np
from flow import need
from projection import basis, cylinders, first_angle, iso, project, section


def print_pdf(doc, file):
    from ezdxf.addons.drawing import Frontend, RenderContext, config, layout, svg
    from ezdxf.math import BoundingBox2d
    from media import browser
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader

    backend = svg.SVGBackend()
    cfg = config.Configuration(
        color_policy=config.ColorPolicy.BLACK,
        background_policy=config.BackgroundPolicy.WHITE,
    )
    Frontend(RenderContext(doc), backend, config=cfg).draw_layout(
        doc.modelspace(), finalize=True
    )
    image = backend.get_string(
        layout.Page(420, 297),
        settings=layout.Settings(fit_page=False),
        render_box=BoundingBox2d([(0, 0), (420, 297)]),
        xml_declaration=False,
    )
    with sync_playwright() as pw:
        b = browser(pw)
        p = b.new_page(offline=True)
        p.set_content(
            "<style>@page{size:420mm 297mm;margin:0}body{margin:0}svg{display:block;width:420mm;height:297mm}</style>"
            + image
        )
        p.pdf(path=str(file), prefer_css_page_size=True, print_background=True)
        b.close()
    pages = PdfReader(file).pages
    need(
        len(pages) == 1 and abs(float(pages[0].mediabox.width) * 25.4 / 72 - 420) < 1,
        "PDF size",
    )


def sheet(part, shape, dxf, pdf):
    spec = part["sheet"]
    doc = ezdxf.new("R2018", setup=True, units=4)
    doc.styles.add("ARM", font=spec.get("font", "Arial Unicode.ttf"))
    m = doc.modelspace()
    doc.linetypes.add("HID", [3, 2, -1])
    doc.linetypes.add("CTR", [9, 5, -1, 2, -1])
    doc.layers.add("CENTER", color=7, lineweight=18, linetype="CTR")
    for name, w in (
        ("OBJECT", 50),
        ("HIDDEN", 18),
        ("DIM", 20),
        ("NOTE", 25),
        ("BORDER", 35),
        ("HATCHING", 18),
    ):
        doc.layers.add(
            name,
            color=7,
            lineweight=w,
            linetype="HID" if name == "HIDDEN" else "CONTINUOUS",
        )

    def path(q, layer="BORDER"):
        for a, b in itertools.pairwise(q):
            if np.linalg.norm(np.subtract(a, b)) > 1e-7:
                m.add_line(a, b, dxfattribs={"layer": layer})

    def text(x, y, s, h=3.1):
        need(
            x + sum(1.4 if ord(c) > 127 else 0.98 for c in s) * h < 415 and y >= 7,
            f"shorten or split note {s}",
        )
        m.add_text(
            s, height=h, dxfattribs={"layer": "NOTE", "style": "ARM"}
        ).set_placement((x, y))

    path([(7, 7), (413, 7), (413, 290), (7, 290), (7, 7)])
    for a, b in [
        ((287, 7), (287, 290)),
        ((7, 37), (413, 37)),
        ((7, 268), (413, 268)),
        ((287, 153), (413, 153)),
    ]:
        path([a, b])
    front = basis("X", "Y")
    views = [project(shape, v, smooth=False) for v in first_angle(front)]
    labels = [
        "01   FRONT   /   +Z",
        "02   LEFT   /   -X",
        "03   TOP   /   +Y",
        "04   ISO",
    ]
    if "section_y" in spec:
        y = float(spec["section_y"])
        q, h, _area = section(shape, front, y, spec.get("hatch", 1.5))
        views.append(
            [("HATCHING", l * np.array([1, -1])) for l in h]
            + [("OBJECT", l * np.array([1, -1])) for l in q]
        )
        labels[3] = f"04   A-A   /   Y = {y:g}   (+Y)"
    else:
        views.append(project(shape, iso(front), hidden=False, smooth=False))
    pts = [np.vstack([q for _, q in v]) for v in views]
    from projection import dimension_bounds
    for i, frame in enumerate(first_angle(front)):
        pts[i] = dimension_bounds(shape, frame, pts[i])
    scale = max(
        (
            v
            for v in (10, 5, 4, 2.5, 2, 1.5, 1, 0.5, 0.25, 0.2, 0.1, 0.05, 0.02, 0.01)
            if all(np.all(np.ptp(p, axis=0) * v <= [98, 70]) for p in pts)
        ),
        default=0,
    )
    need(scale > 0, "use custom sheet")
    doc.dimstyles.new(
        "MEASURE",
        dxfattribs={
            "dimtxsty": "ARM",
            "dimlfac": 1 / scale,
            "dimtxt": 3,
            "dimdec": 2,
            "dimdsep": 46,
            "dimzin": 0,
            "dimasz": 2.4,
            "dimexe": 1,
            "dimexo": 0.8,
            "dimgap": 0.8,
            "dimtad": 1,
            "dimscale": 1.0,
        },
    )
    checks = []

    def dim(a, b, base, angle):
        d = m.add_linear_dim(
            base=base,
            p1=a,
            p2=b,
            angle=angle,
            dimstyle="MEASURE",
            dxfattribs={"layer": "DIM"},
        )
        if angle == 0 and abs(b[0] - a[0]) < 14:
            d.set_location((b[0] + 14, base[1] + 3), leader=False, relative=False)
        d.render()
        checks.append(abs(b[angle // 90] - a[angle // 90]) / scale)

    bores = [r for r in cylinders(shape) if r["kind"] == "bore"]
    for j, (v, pc, (x, y)) in enumerate(
        zip(views, pts, [(80, 204), (216, 204), (80, 92), (216, 92)])
    ):
        offset = np.array([x, y]) - scale * (pc.min(0) + pc.max(0)) / 2
        for layer, q in v:
            path(q * scale + offset, layer)
        text(x - 62, y + 52, labels[j], 3)
        (l, b), (r, t) = pc.min(0) * scale + offset, pc.max(0) * scale + offset
        if j in (0, 1):
            # Tessellated circular arcs can miss a true extremum by the chord tolerance.
            bb = shape.BoundingBox()
            x0, x1 = (bb.xmin, bb.xmax) if j == 0 else (bb.zmin, bb.zmax)
            l, r = np.array([x0, x1]) * scale + offset[0]
            b, t = np.array([bb.ymin, bb.ymax]) * scale + offset[1]
            dim((l, b), (r, b), (l, b - 10), 0)
        if j == 0:
            dim((l, b), (l, t), (l - 10, b), 90)
            centers = {}
            for bore in bores:
                if bore["axis"] == "Z":
                    xy = tuple(np.round(np.array(bore["p"][:2]) * scale + offset, 6))
                    centers[xy] = max(centers.get(xy, 0), scale * bore["dia"] / 2 + 2)
            for (cx, cy), radius in centers.items():
                path([(cx - radius, cy), (cx + radius, cy)], "CENTER")
                path([(cx, cy - radius), (cx, cy + radius)], "CENTER")
            if (
                len(centers) > 1
                and len({c[1] for c in centers}) == 1
                and max(centers)[0] - min(centers)[0] > 18
            ):
                dim(min(centers), max(centers), (l, t + 10), 0)
            if "section_y" in spec:
                a = spec["section_y"] * scale + offset[1]
                for u in (l - 5, r + 5):
                    path(
                        [(u, a + 6), (u, a), (u - 1, a + 2), (u + 1, a + 2), (u, a)],
                        "DIM",
                    )
                    text(u - 1, a - 5, "A", 2.6)
    text(14, 276, part["id"] + "    /    " + part["name"], 5)
    text(293, 276, "REVIEW    /    " + spec["rev"], 4)
    text(293, 257, "INTERFACES   /   mm", 3.5)
    need(len(bores) <= 14, "more than fourteen cylindrical segments: use separate table")
    text(293, 246, "AX   DIA      U        V       START  /  END", 2.6)
    for i, r in enumerate(bores):
        need(r["axis"] in ("X", "Y", "Z"), "oblique feature requires project sheet")
        u, v = [n for k, n in zip("XYZ", r["p"]) if k != r["axis"]]
        text(
            293,
            238 - 5.5 * i,
            f"{r['axis']}   {r['dia']:.2f}   {u:.2f}   {v:.2f}   {r['start']:.2f} / {r['end']:.2f}",
            2.5,
        )
    text(293, 160, "U,V = YZ / XZ / XY for X / Y / Z", 2.8)
    text(293, 141, "DESIGN NOTES", 3.4)
    need(0 < len(spec["notes"]) <= 10, "1 to 10 lines")
    for i, n in enumerate(spec["notes"]):
        text(293, 130 - i * 9, n, 2.8)
    text(14, 23, "REFERENCE ONLY    /    NOMINAL MODEL    /    NOT FOR PRODUCTION", 3.3)
    text(
        14,
        13,
        "Local drawing coordinates. See design notes for STEP axes.",
        2.8,
    )
    text(293, 24, "A3    /   mm    /   FIRST ANGLE", 3.2)
    text(293, 13, f"SCALE   {scale:g} : 1    /    1 OF 1", 3.2)
    m.dxf.extmin = doc.header["$EXTMIN"] = (0, 0, 0)
    m.dxf.extmax = doc.header["$EXTMAX"] = (420, 297, 0)
    doc.set_modelspace_vport(height=320, center=(210, 148.5))
    doc.saveas(dxf)
    re = ezdxf.readfile(dxf)
    audit = re.audit()
    need(not (audit.errors or audit.fixes), "DXF audit")
    for e, w in zip(re.modelspace().query("DIMENSION"), checks, strict=True):
        need(
            abs(e.get_measurement() * float(e.override().get("dimlfac")) - w) < 1e-6,
            "dimension drift",
        )
    from quality import drawing
    drawing(dxf, checks)
    if pdf:
        print_pdf(re, pdf)
    return {
        "id": part["id"],
        "linear_dimensions_mm": checks,
        "cylinders": len(bores),
        "scale": scale,
        "sheet": "reference only",
    }
