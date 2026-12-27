"""A right handed model frame. In every view, U points right, V points up, W to the reader."""

import math

import cadquery as cq
import numpy as np
from OCP.BRepLib import BRepLib
from OCP.BRepTools import BRepTools
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape


def axis(v):
    if isinstance(v, str):
        return np.eye(3)["XYZ".index(v[-1])] * (-1 if v.startswith("-") else 1)
    return np.asarray(v, dtype=float) / np.linalg.norm(v)


def label(v):
    j = np.argmax(abs(v))
    return ("+" if v[j] > 0 else "-") + "XYZ"[j] if abs(v[j]) > 0.9999999 else "OBL"


def basis(u, v):
    u, v = axis(u), axis(v)
    if abs(u @ v) > 1.0e-8:
        raise ValueError("Not an orthogonal pair")
    return np.array([u, v, np.cross(u, v)])


def first_angle(view):
    u, v, w = view
    return view, basis(w, v), basis(u, -w)


def iso(view):
    u, v, w = view
    return basis(u - w, 2 * v - w - u)


def cylinders(shape):
    """Coalesce split STEP faces. A trimmed analytic cylinder need not be a drilled hole."""
    store = {}
    for i, f in enumerate(shape.Faces(), 1):
        if f.geomType() != "CYLINDER":
            continue
        c = f._geomAdaptor().Cylinder()
        u0, u1, v0, v1 = BRepTools.UVBounds_s(f.wrapped)
        loc = np.array(c.Location().Coord())
        vec = np.array(c.Axis().Direction().Coord())
        n, point = f.normalAt((u0 + u1) * 0.5, (v0 + v1) * 0.5)
        inward = n.dot(point - cq.Vector(*loc)) < 0
        start, end = loc + vec * v0, loc + vec * v1
        if vec[np.argmax(abs(vec))] < 0:
            vec = -vec
        a, b = sorted((float(start @ vec), float(end @ vec)))
        p = loc - vec * (vec @ loc)
        key = tuple(np.round([*p, *vec, a, b, c.Radius(), inward], 5))
        rec = store.setdefault(
            key,
            {
                "axis": label(vec).lstrip("+"),
                "p": p.tolist(),
                "vector": vec.tolist(),
                "start": a,
                "end": b,
                "dia": 2 * c.Radius(),
                "inward": inward,
                "sweep": 0.0,
                "faces": [],
                "area": 0.0,
            },
        )
        rec["sweep"] += math.degrees(u1 - u0)
        rec["faces"].append(i)
        rec["area"] += f.Area()
    entries = sorted(
        store.values(),
        key=lambda r: (r["axis"], *np.round(r["p"], 5), r["start"], r["dia"]),
    )
    for i, r in enumerate(entries, 1):
        r["id"] = f"C{i:03}"
        r["kind"] = (
            ("bore" if r["sweep"] > 359.98 else "inner arc")
            if r["inward"]
            else ("boss" if r["sweep"] > 359.98 else "outer arc")
        )
    return entries


def sample(edge, tol=0.008):
    c = edge._geomAdaptor()
    if edge.geomType() == "LINE":
        return np.array(
            [c.Value(t).Coord() for t in [c.FirstParameter(), c.LastParameter()]]
        )
    g = GCPnts_QuasiUniformDeflection(c, tol, c.FirstParameter(), c.LastParameter())
    if not g.IsDone():
        raise ArithmeticError("Curve discretization failed")
    return np.array([g.Value(j).Coord() for j in range(1, g.NbPoints() + 1)])


def project(shape, view, hidden=True, smooth=True, tol=0.008):
    alg = HLRBRep_Algo()
    alg.Add(shape.wrapped)
    alg.Projector(
        HLRAlgo_Projector(gp_Ax2(gp_Pnt(), gp_Dir(*view[2]), gp_Dir(*view[0])))
    )
    alg.Update()
    alg.Hide()
    hlr = HLRBRep_HLRToShape(alg)
    channels = []
    if hidden:
        channels.extend(
            [("HIDDEN", hlr.HCompound()), ("HIDDEN", hlr.OutLineHCompound())]
        )
    if smooth:
        channels.append(("TANGENT", hlr.Rg1LineVCompound()))
    channels.extend([("OBJECT", hlr.VCompound()), ("OBJECT", hlr.OutLineVCompound())])
    result = []
    for layer, comp in channels:
        if comp.IsNull():
            continue
        BRepLib.BuildCurves3d_s(comp, 1.0e-6)
        for e in cq.Shape.cast(comp).Edges():
            if e.Length() < 1.0e-5:
                continue
            pts = sample(e, tol)
            if len(pts) > 1:
                result.append((layer, pts[:, :2]))
    if not result:
        raise ValueError("Empty HLR projection")
    return result


def hatch_lines(outlines, step):
    """Intersect parallel scanlines with the entire boundary using the even/odd rule."""
    rot = np.array([[1.0, -1.0], [1.0, 1.0]]) / math.sqrt(2)
    seg = np.vstack([np.stack((a[:-1], a[1:]), axis=1) for a in outlines]) @ rot
    a, b = seg[:, 0], seg[:, 1]
    for h in np.arange(seg[:, :, 1].min() + 0.371 * step, seg[:, :, 1].max(), step):
        use = (a[:, 1] > h) != (b[:, 1] > h)
        d = (b - a)[use]
        x = np.sort(a[use, 0] + (h - a[use, 1]) * d[:, 0] / d[:, 1])
        if len(x) % 2:
            raise ValueError(f"Open section at {h}")
        for u, v in x.reshape(-1, 2):
            if v - u > 0.01:
                yield (np.array([[u, h], [v, h]]) @ rot.T)


def section(shape, view, ordinate, spacing=1.0):
    u, v, w = view
    plane = cq.Face.makePlane(basePnt=tuple(v * ordinate), dir=tuple(v))
    cut = shape.intersect(plane)
    outlines = []
    # A cut exactly coincident with a step can have multiple coplanar faces.
    # Edges shared by adjacent regions are not exterior section boundaries.
    from collections import Counter

    use = Counter(e for face in cut.Faces() for e in face.Edges())
    for e in cut.Edges():
        if not use[e] % 2:
            continue
        if e.Length() < 1.0e-6:
            continue
        q = sample(e, 0.002)
        if len(q) > 1:
            outlines.append(q @ np.array([u, w]).T)
    if not outlines or cut.Area() < 0.001:
        raise ValueError("Empty section")
    return outlines, list(hatch_lines(outlines, spacing)), cut.Area()

def dimension_bounds(shape, view, polylines):
    """Use analytic solid extrema, not the sampled polyline, on axial views."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    if not np.allclose(abs(view).max(0), 1, atol=1e-9, rtol=0):
        raise ValueError("Expected an axial view")
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, box, False, False)
    b = box.Get()
    points = np.array([[x,y,z] for x in [b[0],b[3]] for y in [b[1],b[4]]
                       for z in [b[2],b[5]]]) @ view[:2].T
    exact = np.array([points.min(0), points.max(0)])
    sampled = np.array([polylines.min(0), polylines.max(0)])
    if not np.allclose(sampled, exact, atol=0.025, rtol=0):
        raise ValueError("Projection and solid bounds differ; inspect the view")
    return exact
