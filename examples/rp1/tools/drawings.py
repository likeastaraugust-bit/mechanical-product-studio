"""RP1 R42 digital review drawings. All primary views are full size in DXF."""

import json
import math
from html import escape
from pathlib import Path

import cadquery as cq
import ezdxf
import numpy as np
from ezdxf.enums import TextEntityAlignment
from playwright.sync_api import sync_playwright
from projection import basis, cylinders, first_angle, hatch_lines, project, section
from pypdf import PdfReader

INK, TEAL, GREY, AMBER = "#142f43", "#00756b", "#607787", "#a94d1a"
PENS = {
    "OBJECT": (INK, 0.42, 7),
    "HIDDEN": (GREY, 0.18, 8),
    "CENTER": (TEAL, 0.18, 4),
    "SECTION": (TEAL, 0.22, 4),
    "DIM": (INK, 0.23, 7),
    "FRAME": (GREY, 0.22, 8),
    "INDEX": (AMBER, 0.32, 30),
    "NOTES": (INK, 0.25, 7),
}
FRONT = basis("X", "Y")
IDS = ["R42", "A03", "A01", "T01", "A10", "T10"]


def num(n):
    return f"{n:.4f}".rstrip("0").rstrip(".")


class Sheet:
    def __init__(self, code, s):
        self.code, self.s = code, s
        self.svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297">']
        d = self.doc = ezdxf.new("R2018", units=4, setup=True)
        self.m = d.modelspace()
        d.linetypes.add("DASH_R", [3 / s, 2 / s, -1 / s])
        d.linetypes.add("AXIS_R", [10 / s, 6 / s, -1.5 / s, 1 / s, -1.5 / s])
        for layer, (_, weight, color) in PENS.items():
            d.layers.add(
                layer,
                color=color,
                lineweight=min(
                    ezdxf.lldxf.const.VALID_DXF_LINEWEIGHTS,
                    key=lambda n: abs(n - 100 * weight),
                ),
                linetype={"CENTER": "AXIS_R", "HIDDEN": "DASH_R"}.get(
                    layer, "CONTINUOUS"
                ),
            )
        d.styles.add("CN", font="Arial Unicode.ttf")
        d.dimstyles.new(
            "R42-MM",
            dxfattribs={
                "dimtxt": 2.65 / s,
                "dimasz": 1.8 / s,
                "dimdec": 4,
                "dimzin": 8,
                "dimtad": 1,
                "dimdsep": 46,
                "dimgap": 0.7 / s,
            },
        )
        d.set_modelspace_vport(height=305 / s, center=(210 / s, 148.5 / s))

    def xy(self, p):
        return (p[0] / self.s, (297 - p[1]) / self.s)

    def text(self, x, y, t, h=3.45, c=INK, anchor="start", cad=True, vert=False):
        rot = f' transform="rotate(-90 {x} {y})"' if vert else ""
        self.svg.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{h}" font-weight="{600 if h >= 4 else 400}" fill="{c}"{rot}>{escape(str(t))}</text>'
        )
        if cad:
            self.m.add_text(
                str(t),
                height=h * 0.73 / self.s,
                dxfattribs={"layer": "NOTES", "style": "CN"},
            ).set_placement(
                self.xy((x, y)),
                align={
                    "start": TextEntityAlignment.LEFT,
                    "middle": TextEntityAlignment.CENTER,
                    "end": TextEntityAlignment.RIGHT,
                }[anchor],
            )

    def line(self, pts, l="FRAME", cad=True):
        c, w, _ = PENS[l]
        dash = {"CENTER": "6 1.5 1 1.5", "HIDDEN": "2 1"}.get(l, "none")
        data = " ".join(f"{x:.4f},{y:.4f}" for x, y in pts)
        self.svg.append(
            f'<polyline points="{data}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}" fill="none"/>'
        )
        if not cad:
            return
        p = np.array([self.xy(v) for v in pts])
        attr = {"layer": l}
        if len(p) == 2:
            self.m.add_line(*p, dxfattribs=attr)
            return
        if l in ("OBJECT", "HIDDEN") and len(p) > 5:
            # Restore exact circular entities when an orthographic HLR curve is circular.
            a, b, c = np.linalg.lstsq(
                np.c_[2 * p, np.ones(len(p))], (p * p).sum(axis=1), rcond=None
            )[0]
            r = math.sqrt(max(0, c + a * a + b * b))
            if r > 0 and np.abs(np.linalg.norm(p - [a, b], axis=1) - r).max() < 1e-7:
                t = np.degrees(np.unwrap(np.arctan2(p[:, 1] - b, p[:, 0] - a)))
                if abs(abs(t[-1] - t[0]) - 360) < 1e-5:
                    self.m.add_circle((a, b), r, dxfattribs=attr)
                else:
                    self.m.add_arc(
                        (a, b), r, min(t[0], t[-1]), max(t[0], t[-1]), dxfattribs=attr
                    )
                return
        self.m.add_lwpolyline(p, dxfattribs=attr)

    def dim(self, start, end, offset, vertical=False, prefix=""):
        # Extension points in sheet coordinates; native dimension in model millimetres.
        def point(u, v):
            return (v, u) if vertical else (u, v)

        i = int(vertical)
        a, b = sorted((start, end), key=lambda p: p[i])
        lo, hi = a[i], b[i]
        self.m.add_linear_dim(
            base=self.xy(point(lo, offset)),
            p1=self.xy(a),
            p2=self.xy(b),
            angle=90 * i,
            dimstyle="R42-MM",
            text=prefix + "<>",
            dxfattribs={"layer": "DIM"},
        ).render()

        def mark(*q):
            self.line([point(*p) for p in q], "DIM", False)

        for p in (a, b):
            sign = 1 if offset > p[1 - i] else -1
            mark((p[i], p[1 - i] + sign), (p[i], offset + sign * 1.6))
        outside = hi - lo < 12
        for u, w in [(lo, 1), (hi, -1)]:
            v = u + w * (-2 if outside else 2)
            mark((v, offset - 0.4), (u, offset), (v, offset + 0.4))
        ext = 4 if outside else 0
        mark((lo - ext, offset), (hi + ext, offset))
        self.text(
            *point((lo + hi) / 2, offset - 1.3),
            prefix + num((hi - lo) / self.s),
            3.6,
            INK,
            "middle",
            False,
            vertical,
        )

    def frame(self, title, material, depth):
        self.line([(8, 8), (412, 8), (412, 289), (8, 289), (8, 8)], "OBJECT")
        for y in (30, 259):
            self.line([(8, y), (412, y)])
        self.line([(313, 30), (313, 289)])
        self.line([(196, 259), (196, 289)])
        self.text(
            15,
            16,
            "RP1.3.4     /     R42     •     腕部快换      /      接口改进设计",
            3.25,
            TEAL,
        )
        self.text(15, 25, title, 6.1)
        self.text(405, 24, self.code, 8, INK, "end")
        self.text(15, 271, "数字评审图     /     实物待测，未放行", 4.45, AMBER)
        self.text(
            15,
            282,
            "来源    "
            + (
                "R42 / parts   ·   装配坐标系"
                if self.code == "R42"
                else f"R42 / parts / {self.code}.step"
            )
            + "      ·      公差及材料为设计建议",
        )
        self.text(203, 271, material, 4.2)
        self.text(
            203,
            282,
            f"A3      /      第一角法      /      mm      /      {self.s:g} : 1",
        )
        self.text(320, 271, f"R42   ·   D{num(depth)}", 4.35, TEAL)
        self.text(405, 271, f"0{IDS.index(self.code) + 1}    /    06", 4.1, INK, "end")
        self.text(320, 282, "按标注读数，未注要求待定")

    def notes(self, groups, top=43):
        for heading, lines in groups:
            self.text(320, top, heading, 4.05, TEAL)
            top += 10
            for line in lines:
                self.text(320, top, line, 3.35)
                top += 7.7
            top += 4
            if (heading, lines) != groups[-1]:
                self.line([(320, top - 5), (405, top - 5)])
            top += 6
        if top > 273:
            raise ValueError((self.code, top))

    def save(self, root):
        path = root / (self.code + ".dxf")
        self.doc.saveas(path)
        doc = ezdxf.readfile(path)
        if doc.audit().has_errors or len(doc.modelspace().query("DIMENSION")) < 3:
            raise ValueError(f"{self.code} DXF failed readback")
        return "".join(self.svg) + "</svg>"


def callout(sheet, start, end, text):
    x, y = end
    sheet.line([start, end, (x + len(text) * 2.1, y)], "DIM")
    direction = np.subtract(end, start)
    dx, dy = direction / np.linalg.norm(direction)
    sheet.line(
        [
            start + np.array([2 * dx - 0.5 * dy, 2 * dy + 0.5 * dx]),
            start,
            start + np.array([2 * dx + 0.5 * dy, 2 * dy - 0.5 * dx]),
        ],
        "DIM",
    )
    sheet.text(x + 1, y - 1.4, text, 3.35)


def render(sheet, shapes):
    code = sheet.code
    assembly = code == "R42"
    shape = (
        cq.Compound.makeCompound(list(shapes.values())) if assembly else shapes[code]
    )
    bb = shape.BoundingBox()
    center = np.array(bb.center.toTuple())
    s = sheet.s
    a, b, c = np.array([bb.xlen, bb.ylen, bb.zlen]) * s / 2
    x, y, z, t = (85, 105, 227, 211) if assembly else (88, 122, 230, 230)
    if code == "A10":
        x, y, z, t = 79, 108, 225, 219
    if code == "T10":
        x, y, z, t = 79, 89, 225, 194
    lower = {"A10": 172, "T10": 130, "R42": 164}.get(code, 204)
    if code == "A03":
        z = 195
    for (px, py), view, label in zip(
        [(x, y), (z, y), (x, t)],
        first_angle(FRONT),
        ["主视   /   +Z", "左视   /   −X", "俯视   /   +Y"],
    ):
        sheet.text(px, 37 if py == y else lower, label, 3.45, TEAL, "middle")
        projected = project(shape, view, hidden=not assembly, smooth=False, tol=0.003)
        # Coincident front and back edges are common in through holes. HLR
        # delivers hidden edges first, so keep the visible instance on overlap.
        unique = {}
        for layer, q in projected:
            rounded = np.rint(q * 1e6).astype("int64")
            key = min(rounded.tobytes(), rounded[::-1].tobytes())
            unique[key] = (layer, q)
        for layer, q in sorted(unique.values(), key=lambda item: item[0]):
            sheet.line((q - view[:2] @ center) * [s, -s] + [px, py], layer)
    # Section A-A is a true planar cut, seen from -Y (+Z upwards).
    sx = 235 if code == "A03" else z
    sheet.text(sx, lower, "A — A     /     断面", 3.45, TEAL, "middle")
    for k, part in shapes.items() if assembly else [(code, shape)]:
        box = part.BoundingBox()
        if not box.ymin < center[1] < box.ymax:
            continue
        reverse = assembly and k in ("A01", "RP330")
        outlines, hatch, _ = section(part, FRONT, center[1], 2.2 / s)
        if reverse:
            # Flip hatch direction while leaving the boundary in the original view.
            hatch = [
                q * [-1, 1]
                for q in hatch_lines([q * [-1, 1] for q in outlines], 2.2 / s)
            ]

        for layer, lines in [("SECTION", hatch), ("OBJECT", outlines)]:
            if layer == "SECTION" and assembly and k.startswith(("A2", "U", "V", "T1")):
                continue
            for q in lines:
                sheet.line((q - center[[0, 2]]) * [s, -s] + [sx, t], layer)
    for u in [x - a - 6, x + a + 6]:
        sheet.line([(u, y + 6), (u, y - 3)], "INDEX")
        sheet.line([(u - 0.9, y), (u, y - 3), (u + 0.9, y)], "INDEX")
        sheet.text(u, y + 11, "A", 3.5, AMBER, "middle")
    sheet.line([(x - a - 6, y), (x + a + 6, y)], "CENTER")
    sheet.line([(x, y - b - 3), (x, y + b + 3)], "CENTER")
    for px, py, half in [(x, t, c), (sx, t, c)]:
        sheet.line([(px, py - half - 3), (px, py + half + 3)], "CENTER")
    sheet.line([(z - c - 3, y), (z + c + 3, y)], "CENTER")
    sheet.dim(
        (x - a, y),
        (x + a, y),
        y - b - 7,
        False,
        "Ø" if code not in ("T01", "R42") else "",
    )
    if code != "A10":
        left_edge = {"T10": 1.99 * s, "R42": 10 * s}.get(code, b)
        right_edge = {"T01": 9.99 * s, "R42": 6 * s}.get(code, b)
        sheet.dim((z - c, y - left_edge), (z + c, y - right_edge), y - b - 7)
    if code == "T10":
        sheet.dim(
            (x - 2.5 * s, t - c + 8 * s),
            (x + 2.5 * s, t - c + 8 * s),
            t - c - 8,
            False,
            "Ø",
        )
    if code == "A10":
        sheet.dim((x - a, t - c), (x - a, t + c), x - a - 9, True)

    if assembly:
        sheet.dim((x, y - b), (x, y + b), x - a - 14, True)

        # Index leaders touch the actual instances in the section or plan.
        def flag(k, tx, ty, xx, yy):
            sign = 1 if tx > xx else -1
            sheet.line([(xx, yy), (tx - sign * 6, ty), (tx + sign * 6, ty)], "INDEX")
            sheet.text(tx, ty - 1.6, k, 3.55, AMBER, "middle")
            sheet.line([(xx - 0.5, yy), (xx + 0.5, yy)], "INDEX")

        def at_cut(k, tx, ty, xx, zz):
            flag(k, tx, ty, sx + xx * s, t - (zz - center[2]) * s)

        at_cut("01", 291, 174, 19, 24.5)
        at_cut("02", 291, 189, 21, 16)
        at_cut("03", 291, 204, 31, 14)
        at_cut("04", 163, 221, -31, 8.5)
        at_cut("05", 163, 187, -28, 19)
        at_cut("06", 163, 237, -31, 3)
        at_cut("07", 291, 219, 24, 7.5)
        at_cut("08", 291, 241, 28, -5)
        flag("09", 138, 169, x + 15 * s, t - (center[2] + 14) * s)
        return
    if code in ("A01", "A03", "T01"):
        for r in cylinders(shape):
            if (
                r["inward"]
                and r["sweep"] > 179
                and not (code == "T01" and abs(r["dia"] - 4.5) < 1e-5)
            ):
                u = x + r["p"][0] * s
                v = y - r["p"][1] * s
                h = r["dia"] * s / 2 + 1.5
                if abs(u - x) < 0.01 or (code == "A03" and abs(r["dia"] - 3.4) < 1e-5):
                    continue
                if abs(v - y) > 0.01:
                    sheet.line([(u - h, v), (u + h, v)], "CENTER")
                sheet.line([(u, v - h), (u, v + h)], "CENTER")
    if code == "A03":
        callout(sheet, (x + 16.25 * s, y - 24.24871 * s), (159, 65), "3 × Ø4.5")
        callout(sheet, (x + 22.7 * s, y), (159, 104), "2 × Ø3.4")
        sheet.dim((x - 21 * s, y), (x + 21 * s, y), y + b + 8)
        d = next(r for r in cylinders(shape) if abs(r["dia"] - 6.2) < 0.0001)
        dep = d["end"] - d["start"]
        sheet.dim(
            (sx + 24.1 * s, t + c - dep * s), (sx + 24.1 * s, t + c), sx + a + 7, True
        )
        sheet.dim((sx - 8 * s, t - c), (sx + 8 * s, t - c), t - c - 8, False, "Ø")
        sheet.dim(
            (sx + 17.9 * s, t + c), (sx + 24.1 * s, t + c), t + c + 10, False, "Ø"
        )
    if code == "A01":
        callout(
            sheet, (x + 15.65 * s, y - 24.24871 * s), (168, 64), "3 × Ø3.3   /   PCD 56"
        )
        callout(
            sheet,
            (x + (21 / math.sqrt(2) + 5.3) * s, y - 21 / math.sqrt(2) * s),
            (168, 86),
            "3 × Ø10.6   入口",
        )
        callout(sheet, (x + 23.8 * s, y), (168, 110), "槽宽 5.6   /   R21")
        sheet.dim(
            (sx - 10.04 * s, t - c), (sx + 10.04 * s, t - c), t - c - 10, False, "Ø"
        )
    if code == "T01":
        callout(sheet, (x + 19 * s, y - 9 * s), (164, 78), "4 × Ø4.5   /   Ø8 深 4.5")
        callout(sheet, (x + 23 * s, y), (164, 96), "3 × Ø4   /   PCD 42")
        sheet.dim((sx - 6 * s, t + c), (sx + 6 * s, t + c), t + c + 8, False, "Ø")
        sheet.dim((x + 15 * s, y - 9 * s), (x + 15 * s, y + 9 * s), x + a + 14, True)
        sheet.dim((x - 15 * s, y + 9 * s), (x + 15 * s, y + 9 * s), y + b + 8)
        sheet.dim((x, y - b), (x, y + b), x - a - 14, True, "Ø")
        sheet.dim((sx - 9.99 * s, t - c), (sx + 9.99 * s, t - c), t - c - 6, False, "Ø")
        sheet.dim((sx + a, t + c), (sx + a, t + c - 9 * s), sx + a + 8, True)
    if code == "A10":
        sheet.dim((sx - 2.25 * s, t - c), (sx + 2.25 * s, t - c), t - c - 8, False, "Ø")
    if code == "T10":
        sheet.dim((sx - 1.99 * s, t + c), (sx + 1.99 * s, t + c), t + c + 8, False, "Ø")
        for start, end, r in [(0, 3, 4.8), (3, 9.25, 2.5), (9.25, 17.25, 1.99)]:
            sheet.dim(
                (sx + r * s, t - c + s * start),
                (sx + r * s, t - c + s * end),
                sx + a + 10,
                True,
            )


def annotate(p, d, f):
    k = p.code
    if k == "R42":
        p.text(320, 41, "明细表    /    19 实例", 4, TEAL)
        for i, row in enumerate(
            [
                ("图号", "名称", "数量", "类别"),
                ("RP330", "原机固定件", 1, "资料"),
                ("U00–01", "M3×8", 2, "候选"),
                ("A03", "沉座盖板", 1, "设计"),
                ("A10–12", "支承套", 3, "设计"),
                ("A20–22", "M4", 3, "候选"),
                ("A01", "腕侧槽盘", 1, "设计"),
                ("T10–12", "锁销", 3, "设计"),
                ("T01", "工具盘", 1, "设计"),
                ("V00–03", "M4", 4, "候选"),
            ]
        ):
            p.text(320, 51 + i * 8, f"{i:02}" if i else "序", 3.3, AMBER)
            for x, v in zip([330, 350, 377, 393], row):
                p.text(x, 51 + i * 8, v, 3.35, GREY if i == 0 else INK)
        p.line([(320, 54), (405, 54)])
        p.line([(320, 128), (405, 128)])
        p.notes(
            [
                (
                    "试装次序    /    仅作几何评审",
                    [
                        "沿 +Z 装 U 组，连接 A03 与 RP330。",
                        "垫等长套，沿 −Z 装 A2 组至 A01。",
                        "V 组从上装入 T01，工具端未示。",
                        "装三销，对入口插入，腕侧转 +45°。",
                        "从 +Z 观察，图示为旋锁终位。",
                    ],
                ),
                (
                    "尚待验证",
                    [
                        "包络件不计入确认采购。核对螺纹、",
                        "工具空间、润滑与防松。未验证防坠、",
                        "防倒转和额定负载，禁止带载。",
                    ],
                ),
            ],
            139,
        )
        return
    specs = {
        "A03": (
            [
                "外径 Ø66，内孔 Ø16，板厚 6。",
                "2 × Ø3.4 通孔，X ±21，Y 0。",
                f"从 Z11 面沉座 Ø6.2，深 {num(d)}。",
                "3 × Ø4.5 通孔，分布圆 Ø56。",
                "角位 60°、180°、300°。",
            ],
            [
                f"余厚 {num(6 - d)}，头高 3，退入 {num(f)}。",
                f"M3×8 候选，名义伸入 {num(2 + d)}。",
                "M000330 底孔 Ø2.5，有效牙深待测。",
                "替换 A02，打印件只作试形。",
            ],
            [
                "板坯轻夹，先精车两端面和内孔。",
                "以孔定心，铣孔组，翻面加工沉座。",
                "去毛刺，深度尺复测两座及余厚。",
                "三坐标复核孔距，实装测头部退入量。",
            ],
        ),
        "A01": (
            [
                "外径 Ø66，板厚 6。",
                "定位孔 Ø20.08 ±0.01。",
                "3 × Ø3.3 通孔，分布圆 Ø56。",
                "角位 60°、180°、300°。",
                "M4 为候选，螺纹要求待定。",
            ],
            [
                "槽中心半径 21，宽 5.6，贯通。",
                "锁止端角位 0°、120°、240°。",
                "入口 Ø10.6，较锁止端增加 45°。",
                "销颈与槽宽名义差 0.6。",
            ],
            [
                "预硬圆料，车端面与外圆，留磨量。",
                "定位孔找正，铣槽，清理入口毛刺。",
                "试磨配合面，内径表测定位孔。",
                "三坐标扫槽，配 T10 组试转。",
            ],
        ),
        "T01": (
            [
                "外圆 Ø68，对边 60，基体厚 9。",
                "止口 Ø19.98 ±0.005，高 5.5。",
                "通线孔 Ø12，贯通。",
                "配 A01，名义直径差 0.10。",
            ],
            [
                "3 × Ø4 通孔，分布圆 Ø42。",
                "角位 0°、120°、240°。",
                "4 × Ø4.5 通孔，X ±15，Y ±9。",
                "从 Z0 面沉座 Ø8，深 4.5。",
            ],
            [
                "圆坯同装夹车止口、端面及内孔。",
                "以止口定心，铣两平面，钻铣孔组。",
                "表处方案及止口遮蔽待定，精修后",
                "用千分尺测外径，三坐标查销孔。",
            ],
        ),
        "A10": (
            [
                "外径 Ø8，通孔 Ø4.5，长 5。",
                "同图加工 A10、A11、A12。",
                "每套三件，配 A20 至 A22。",
            ],
            [
                "分布圆 Ø56，角位 60°、180°、300°。",
                "下端贴 A01，上端贴 A03。",
                "三件同组等长，控制支承面平行。",
                "等长差与端面公差待定。",
            ],
            [
                "不锈钢牌号及供货状态待定。",
                "棒料车外圆，钻扩内孔后切断。",
                "软爪夹外圆，精车端面，去毛刺。",
                "塞规查孔，比较仪同批测长配组。",
            ],
        ),
        "T10": (
            [
                "头部 Ø9.6，长 3。",
                "颈部 Ø5，长 6.25。",
                "尾部 Ø3.98，长 8。",
                "同图加工 T10、T11、T12。",
            ],
            [
                "配 T01 的 Ø4 销孔，直径差 0.02。",
                "销头穿过 A01 的 Ø10.6 入口。",
                "颈长比槽盘厚度大 0.25。",
                "固定与防松待设计，不作压配认定。",
            ],
            [
                "圆棒粗车各阶，调质后复核变形。",
                "以轴线定位，磨削轴颈，清理锐边。",
                "千分尺测各径，高度规查台阶。",
                "核实根部圆角、强度与磨损。",
            ],
        ),
    }
    a, b, c = specs[k]
    p.notes(
        [
            ("01    名义尺寸", a),
            (
                "02    "
                + {"A03": "接口复核", "A01": "三组弧槽", "T01": "安装孔组"}.get(
                    k, "装配关系"
                ),
                b,
            ),
            ("03    试制建议与检验", c),
            (
                "04    待定项目",
                [
                    "形位、粗糙度、硬度与表处要求待核。",
                    "从 +Z 观察，角度自 +X 逆时针计。",
                ],
            ),
        ]
    )
    if k == "A03":
        p.text(257, 61, "沉座尺寸链    /    mm", 3.7, TEAL, "middle")
        for j, (label, val) in enumerate(
            [("座深", d), ("余厚", 6 - d), ("头部退入", f), ("螺杆伸入", 2 + d)]
        ):
            p.line([(222, 70 + j * 22), (292, 70 + j * 22)])
            p.text(222, 84 + j * 22, label, 3.65)
            p.text(292, 84 + j * 22, num(val), 6.6, TEAL, "end")
        p.text(222, 169, "以 Z11 为沉座加工起始面", 3.35, GREY)


def check_geometry(parts, depth, flush):
    """Stop when a revised model would invalidate this drawing family's design notes."""
    expected = {
        "A01",
        "T01",
        "A03",
        "RP330",
        "U00",
        "U01",
        *[f"A{i}" for i in [10, 11, 12, 20, 21, 22]],
        *[f"V0{i}" for i in range(4)],
        *[f"T1{i}" for i in range(3)],
    }
    if set(parts) != expected or abs(depth - 3 - flush) > 1e-5:
        raise ValueError("Unexpected R42 configuration")
    faces = {k: cylinders(v) for k, v in parts.items()}

    def check(code, diam, x, y, z0, z1, inside=True):
        if not any(
            r["axis"] == "Z"
            and r["inward"] == inside
            and np.allclose(
                [r["dia"], *r["p"][:2], r["start"], r["end"]],
                [diam, x, y, z0, z1],
                rtol=0,
                atol=1e-5,
            )
            for r in faces[code]
        ):
            raise ValueError(f"{code}: expected Ø{diam} at {x},{y} from Z{z0} to Z{z1}")

    check("A01", 20.08, 0, 0, 0, 6)
    check("A01", 66, 0, 0, 0, 6, False)
    check("A03", 16, 0, 0, 11, 17)
    check("A03", 66, 0, 0, 11, 17, False)
    check("T01", 68, 0, 0, -9, 0, False)
    check("T01", 12, 0, 0, -9, 5.5)
    check("T01", 19.98, 0, 0, 0, 5.5, False)
    for x in (-15, 15):
        for y in (-9, 9):
            check("T01", 4.5, x, y, -9, -4.5)
            check("T01", 8, x, y, -4.5, 0)
    for i, x in enumerate((-21, 21)):
        check("RP330", 2.5, x, 0, 17, 23.5)
        check("A03", 6.2, x, 0, 11, 11 + depth)
        check("A03", 3.4, x, 0, 11 + depth, 17)
        check(f"U0{i}", 5.5, x, 0, 8 + depth, 11 + depth, False)
        check(f"U0{i}", 2.45, x, 0, 11 + depth, 19 + depth, False)
    for i in range(3):

        def polar(r, offset, i=i):
            a = math.radians(120 * i + offset)
            return r * math.cos(a), r * math.sin(a)

        x, y = polar(28, 60)
        check("A01", 3.3, x, y, 0, 6)
        check("A03", 4.5, x, y, 11, 17)
        check(f"A1{i}", 8, x, y, 6, 11, False)
        check(f"A1{i}", 4.5, x, y, 6, 11)
        check("A01", 10.6, *polar(21, 45), 0, 6)
        x, y = polar(21, 0)
        check("A01", 5.6, x, y, 0, 6)
        check("T01", 4, x, y, -9, 0)
        for diam, z0, z1 in [(3.98, -8, 0), (5, 0, 6.25), (9.6, 6.25, 9.25)]:
            check(f"T1{i}", diam, x, y, z0, z1, False)


def build(root):
    root = Path(root)
    data = json.loads((root / "R42/items.json").read_text(encoding="utf-8"))
    rows = {r["id"]: r for r in data["items"]}
    parts = {
        k: cq.importers.importStep(str(root / "R42/parts" / f"{k}.step")).val()
        for k in rows
    }
    d = data["analysis"].get("depth_mm", 3.2)
    f = data["analysis"].get("flush_mm", d - 3)
    check_geometry(parts, d, f)
    pages = []
    for code in IDS:
        p = Sheet(code, {"R42": 1.5, "A10": 10, "T10": 5}.get(code, 2))
        row = rows.get(
            code, {"name": "腕部快换总装", "material": "组合件    /    见明细表"}
        )
        p.frame(row["name"], row["material"], d)
        render(p, parts)
        annotate(p, d, f)
        pages.append(p.save(root))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel=None if Path(pw.chromium.executable_path).exists() else "chrome"
        )
        page = browser.new_page(offline=True)
        page.set_content(
            """<meta charset="UTF-8"><style>@page{size:420mm 297mm;margin:0}body{margin:0;font-family:"PingFang SC","Noto Sans CJK SC",sans-serif}svg{display:block;width:420mm;height:296.9mm;break-after:page}svg:last-of-type{break-after:auto}</style>"""
            + "".join(pages)
        )
        page.evaluate("document.fonts.ready")
        bad = page.evaluate(
            """()=>[...document.querySelectorAll('text')].filter(e=>{let b=e.getBBox();return !e.hasAttribute('transform')&&(b.x<8||b.x+b.width>412||b.y<8||b.y+b.height>289)}).map(e=>e.textContent)"""
        )
        if bad:
            raise ValueError(f"Outside drawing frame: {bad}")
        page.pdf(
            path=str(root / "R42.pdf"), prefer_css_page_size=True, print_background=True
        )
        browser.close()
    if len(PdfReader(root / "R42.pdf").pages) != len(IDS):
        raise ValueError("Unexpected pagination")
