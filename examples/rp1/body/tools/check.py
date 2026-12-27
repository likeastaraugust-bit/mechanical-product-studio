"""Verify the archived configuration, linkage, viewer, video and manufacturing index."""

import csv
import hashlib
import json
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from pypdf import PdfReader
import trimesh

WEB = Path(__file__).resolve().parent.parent / "web"
DATA = WEB / "data"
FACTORY = WEB.parents[1] / "factory/web"


def require(test, reason):
    if not test:
        raise ValueError(reason)


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.reader(file))


def main():
    links = json.loads((DATA / "model.json").read_text())["j"]
    require(
        len(links) == 29
        and all(
            j["i"] == i and (i == 0 or 0 <= j["parent"] < i)
            for i, j in enumerate(links)
        ),
        "tree",
    )
    require(
        len(rows(DATA / "links.csv")) == 30 and len(rows(DATA / "BOM.csv")) == 461,
        "configuration",
    )
    models = json.loads((DATA / "visuals.json").read_text())
    require(
        len(models) == 33
        and [(m["link"], m["name"]) for m in models]
        == [(j["i"], v) for j in links for v in j["visual"]],
        "visual index",
    )
    scene = trimesh.load_scene(WEB / "RP1-schematic.glb")
    for j in links:
        xyz = scene.graph[j["id"]][0][:3, 3] * 1000
        np.testing.assert_allclose(xyz, np.array(j["pivot"])[[1, 2, 0]], atol=0.001)
    motion = json.loads((DATA / "motion.json").read_text())
    for key in ["walk", "work"]:
        data = rows(DATA / (key + ".csv"))
        require(
            len(data) == 122
            and len(motion[key]) == 121
            and data[0][1:29] == [j["joint"] + " rad" for j in links[1:]],
            key,
        )
        t = np.array([float(r[0]) for r in data[1:]])
        q = np.asarray(motion[key])[:, :28]
        np.testing.assert_allclose(
            q, np.array([r[1:29] for r in data[1:]], dtype=float), atol=1e-6
        )
        lo, hi = np.asarray([j["limits"] for j in links[1:]]).T
        require(
            np.all((q >= lo) & (q <= hi)) and np.all(np.diff(t) > 0), "position or time"
        )
        speed = np.abs(np.diff(q, axis=0)) / np.diff(t)[:, None]
        require(
            np.all(speed <= np.array([j["speed"] for j in links[1:]]) + 1e-5),
            "velocity",
        )
    require(len(PdfReader(WEB / "views.pdf").pages) == 1, "views")
    require(
        imageio_ffmpeg.count_frames_and_secs(str(WEB / "RP1.mp4"))[0] == 864, "film"
    )
    book = FACTORY / "RP1-28DOF.pdf"
    require(
        len(PdfReader(book).pages) == 140
        and hashlib.sha256(book.read_bytes()).hexdigest()
        == (FACTORY / "book.sha256").read_text().split()[0],
        "book",
    )
    parts = rows(FACTORY / "parts.csv")
    require(
        len(parts) == 143
        and sum(int(r[3]) for r in parts[1:]) == 201
        and len(rows(FACTORY / "held.csv")) == 25,
        "parts",
    )
    print(
        "29 links, 33 references, 242 poses, 864 frames, 140 sheets, 142 SKUs, 201 occurrences, 24 holds"
    )


if __name__ == "__main__":
    main()
