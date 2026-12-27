"""Original schematic RP1 linkage, mm. No upstream mesh is embedded."""

import base64
import json
import zlib
from collections import defaultdict
from pathlib import Path
import numpy as np
import trimesh as tm

HERE = Path(__file__).resolve().parent
WEB = HERE.parent / "web"
model = json.loads((WEB / "data/model.json").read_text())
P = np.array([j["pivot"] for j in model["j"]])
white, blue, navy, steel, dark, teal = (
    "#eef4fa",
    "#1862bf",
    "#20364f",
    "#8aa3be",
    "#0c2136",
    "#4ce1dc",
)
parts = defaultdict(list)


def add(i, m, c):
    m.apply_translation(-P[i])
    parts[i, c].append(m)


def shell(i, pos, size, c, taper=1, bevel=0.18, shift=0):
    # Bevel the corners and shoulder edges of the cover.
    x, y, z = size
    ring = np.array(
        [
            (1, 1 - bevel),
            (1 - bevel, 1),
            (bevel - 1, 1),
            (-1, 1 - bevel),
            (-1, bevel - 1),
            (bevel - 1, -1),
            (1 - bevel, -1),
            (1, bevel - 1),
        ]
    )
    points = []
    for h, k in [(0, 0.9), (0.07, 1), (0.93, 1), (1, 0.9)]:
        for a, b in ring * np.array([x / 2, y / 2]) * k * (taper + h * (1 - taper)):
            points.append([a + shift * (h - 0.5), b, (h - 0.5) * z])
    m = tm.convex.convex_hull(np.array(points) + pos)
    add(i, m, c)


def cyl(i, pos, r, h, c, axis=(0, 0, 1), n=28):
    m = tm.creation.cylinder(radius=r, height=h, sections=n)
    m.apply_transform(tm.geometry.align_vectors([0, 0, 1], axis))
    m.apply_translation(pos)
    add(i, m, c)


def bar(i, start, end, r, c):
    a, b = np.array(start), np.array(end)
    cyl(i, (a + b) / 2, r, np.linalg.norm(a - b), c, b - a)


def motor(i, r, width, axis, accent=blue):
    a = np.array(axis, dtype=float)
    a /= np.linalg.norm(a)
    c = P[i]
    cyl(i, c, r, width, navy, a)
    u = np.eye(3)[np.argmin(np.abs(a))]
    v = np.cross(a, u)
    for side in [-1, 1]:
        p = c + a * side * (width / 2)
        cyl(i, p, r * 1.015, 5, steel, a)
        cyl(i, p + side * a * 3, r * 0.89, 5, accent, a)
        cyl(i, p + side * a * 6, r * 0.65, 3, white, a)
        cyl(i, p + side * a * 8, r * 0.42, 3, navy, a)
        for angle in np.arange(6) * np.pi / 3:
            q = p + side * a * 6 + r * 0.76 * (u * np.cos(angle) + v * np.sin(angle))
            cyl(i, q, r * 0.054, 2, dark, a, 6)


def build():
    shell(0, [-37, -3, -8], [119, 143, 118], white, 0.83)
    shell(0, [-36, -3, -15], [124, 146, 41], navy)
    shell(0, [22, -3, 6], [9, 70, 23], blue)
    motor(13, 44, 66, [1, 0, 0])
    cyl(13, [-38, -3, 98], 50, 32, steel)
    motor(14, 66, 40, [0, 0, 1])
    shell(14, [-42, -3, 233], [155, 211, 209], white, 0.62, shift=15)
    shell(14, [-120, -3, 253], [76, 156, 219], navy, 0.84)
    shell(14, [-153, -3, 265], [44, 136, 184], steel)
    shell(14, [-29, -3, 317], [157, 241, 93], white, 0.87, 0.3)
    shell(14, [46, -3, 319], [23, 174, 53], navy, 0.81)
    shell(14, [59, -3, 319], [5, 80, 10], teal)
    for z in [187, 205, 223, 241]:
        shell(14, [34 + (z - 225) * 0.135, -3, z], [8, 81, 7], navy)
    for s in [-1, 1]:
        shell(14, [32, -3 + 83 * s, 273], [26, 20, 88], blue, 0.6, shift=12)
        for z in [240, 267, 294]:
            shell(14, [-64, -3 + 103 * s, z], [70, 10, 11], navy)
    cyl(14, [-38, -3, 382], 39, 63, navy)
    cyl(14, [-38, -3, 396], 48, 15, blue)
    shell(14, [-28, -3, 465], [149, 150, 126], white, 0.84, 0.33, shift=-11)
    shell(14, [29, -3, 471], [58, 150, 67], dark, 0.94, 0.43)
    shell(14, [58, -3, 470], [5, 99, 10], teal)
    for s in [-1, 1]:
        cyl(14, [-38, -3 + s * 74, 466], 35, 14, navy, [0, 1, 0])
        cyl(14, [-38, -3 + s * 83, 466], 26, 9, blue, [0, 1, 0])
        cyl(14, [56, -3 + s * 39, 472], 12, 10, steel, [1, 0, 0])
        cyl(14, [61, -3 + s * 39, 472], 8, 5, dark, [1, 0, 0])
        cyl(14, [65, -3 + s * 39, 472], 4, 4, teal, [1, 0, 0])
    for s, l, a in [(1, 1, 15), (-1, 7, 22)]:
        y = P[l + 1, 1]
        motor(l, 46, 74, [0, 1, 0])
        bar(l, P[l], P[l + 1], 32, steel)
        motor(l + 1, 44, 75, [1, 0, 0])
        shell(l + 1, [-16, y, -178], [89, 88, 105], white, 0.82, shift=12)
        motor(l + 2, 51, 47, [0, 0, 1])
        shell(l + 2, [-39, y, -320], [104, 91, 124], white, 0.71, shift=24)
        shell(l + 2, [-38, y + 41 * s, -305], [60, 12, 86], blue, 0.63, shift=17)
        bar(l + 2, [-55, y, -339], P[l + 3], 32, steel)
        motor(l + 3, 49, 76, [0, 1, 0])
        shell(l + 3, [-35, y, -531], [93, 81, 176], white, 0.59, shift=-20)
        shell(l + 3, [9, y, -491], [14, 41, 77], blue, 0.55)
        for k in [-1, 1]:
            bar(l + 3, [-44, y + 26 * k, -512], [-30, y + 21 * k, -692], 9, steel)
            bar(l + 3, [-44, y + 26 * k, -508], [-40, y + 25 * k, -573], 13, navy)
        shell(l + 3, [-29, y, -657], [50, 52, 103], navy, 0.78, shift=-8)
        motor(l + 4, 24, 42, [0, 1, 0])
        motor(l + 5, 21, 52, [1, 0, 0])
        shell(l + 5, [16, y, -766], [215, 87, 19], navy, 1, 0.26)
        shell(l + 5, [15, y, -751], [204, 83, 18], white, 1, 0.22)
        shell(l + 5, [67, y, -740], [91, 77, 13], blue, 1, 0.22)
        y = P[a + 1, 1]
        motor(a, 44, 74, [0, 1, 0])
        bar(a, P[a], P[a + 1], 29, steel)
        motor(a + 1, 37, 64, [1, 0, 0])
        shell(a + 1, [-22, y, 249], [68, 66, 79], white, 0.81, shift=14)
        motor(a + 2, 36, 33, [0, 0, 1])
        shell(a + 2, [-15, y, 144], [69, 65, 81], white, 0.81, shift=-12)
        bar(a + 2, [-8, y, 130], P[a + 3], 24, navy)
        motor(a + 3, 35, 57, [0, 1, 0])
        bar(a + 3, P[a + 3], P[a + 4], 25, steel)
        shell(a + 3, [54, y, 82], [86, 63, 64], white, 0.95)
        motor(a + 4, 33, 40, [1, 0, 0])
        bar(a + 4, P[a + 4], P[a + 5], 21, steel)
        motor(a + 5, 29, 49, [0, 0, 1])
        bar(a + 5, P[a + 5], P[a + 6], 21, navy)
        motor(a + 6, 28, 45, [0, 1, 0])
        cyl(a + 6, [259, y, 72], 22, 65, steel, [1, 0, 0])
        cyl(a + 6, [290, y, 72], 30, 12, blue, [1, 0, 0])
        cyl(a + 6, [297, y, 72], 16, 5, dark, [1, 0, 0])
    surfaces = []
    scene = tm.Scene(base_frame="world")
    for j in model["j"]:
        m = np.eye(4)
        m[:3, 3] = np.array(j.get("xyz", [0, 0, 0])) * 0.001
        scene.graph.update(
            frame_to=j["id"],
            frame_from=model["j"][j["parent"]]["id"] if j["i"] else "world",
            matrix=m,
        )

    def encode(data):
        return base64.b64encode(zlib.compress(data.tobytes(), 9)).decode()

    for (i, c), objects in parts.items():
        m = tm.util.concatenate(objects)
        # Preserve crisp planar facets at the edges.
        m.unmerge_vertices()
        if len(m.vertices) >= 65536:
            raise ValueError(i)
        surfaces.append(
            dict(
                i=i,
                color=c,
                v=encode(np.rint(m.vertices * 50).astype("<i2")),
                n=encode(np.rint(m.vertex_normals * 127).astype("i1")),
                f=encode(m.faces.astype("<u2")),
            )
        )
        m.visual.face_colors = tm.visual.color.hex_to_rgba(c)
        scene.add_geometry(
            m.apply_scale(0.001),
            parent_node_name=f"R{i:02}",
            geom_name=f"R{i:02}-{c[1:]}",
        )
    scene.graph.update(
        frame_to="R00", frame_from="world", matrix=np.eye(4)[[1, 2, 0, 3]]
    )
    scene.export(WEB / "RP1-schematic.glb")
    return surfaces + json.loads((HERE / "station.json").read_text())


if __name__ == "__main__":
    print(len(build()))
