"""Offline viewer generation and real browser checks."""

import base64
import json
import shutil
import subprocess
import zlib
from pathlib import Path

import numpy as np
from flow import ASSETS, need


def prepare(parts, shapes, meta):
    data = []
    for p, shape in zip(parts, shapes):
        v, f = shape.copy().tessellate(0.035, 0.18)
        v = np.array([x.toTuple() for x in v], dtype="<f4")
        f = np.asarray(f, dtype="<u4")
        need(f.size and f.max() < len(v) and np.isfinite(v).all(), "bad tessellation")
        b = shape.BoundingBox()
        err = np.max(
            np.abs(
                np.r_[v.min(axis=0), v.max(axis=0)]
                - [b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax]
            )
        )
        need(err < 0.15, f"mesh limits {p['id']} {err:g} mm")
        data.append(
            dict(
                **{
                    k: p[k]
                    for k in (
                        "id",
                        "name",
                        "color",
                        "info",
                        "grade",
                        "move",
                        "action",
                        "stage",
                    )
                },
                reverse=p.get("reverse"),
                drawing=p.get("drawing"),
                n=v.size,
                mesh=base64.b64encode(
                    zlib.compress(v.tobytes() + f.tobytes())
                ).decode(),
            )
        )
    return {
        "title": meta["title"],
        "parts": data,
        "note": "示意拆装 · 未验证实机路径　" + meta["warning"],
        "view": meta.get("view"),
    }


def page(data, target, auto=False):
    payload = json.dumps(
        dict(data, auto=auto), ensure_ascii=False, allow_nan=False
    ).replace("<", r"\u003c")
    src = (ASSETS / "studio.html").read_text()
    vendor = (
        (ASSETS / "vendor.min.js").read_text()
        + "\n/*\n"
        + "\n".join((ASSETS / f).read_text() for f in ["three.txt", "fflate.txt"])
        + "\n*/"
    )
    target.write_text(
        src.replace("/*VENDOR*/", vendor).replace("/*DATA*/", payload), encoding="utf8"
    )


def browser(pw):
    opts = (
        {"channel": "chrome"}
        if Path("/Applications/Google Chrome.app").exists()
        else {}
    )
    return pw.chromium.launch(
        headless=True,
        args=[
            "--disable-background-networking",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
        ],
        **opts,
    )


def inspect(path, data, film=None):
    from playwright.sync_api import sync_playwright

    errors = []
    with sync_playwright() as pw:
        b = browser(pw)
        p = b.new_page(offline=True, viewport={"width": 1280, "height": 720})
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.on(
            "request",
            lambda req: errors.append(req.url) if req.url.startswith("http") else None,
        )
        p.goto(path.resolve().as_uri())
        if path.name == "autoplay.html":
            for width, height in ((390, 844), (1280, 720)):
                p.set_viewport_size({"width": width, "height": height})
                p.reload()
                p.wait_for_function(
                    "window.studio && studio.positions().some(v=>v.some(x=>Math.abs(x)>1e-5))",
                    timeout=6000,
                )
        n = p.evaluate("()=>{studio.stop();studio.seek(0);return studio.steps}")
        p.click("#play")
        p.wait_for_function(
            "Number(document.querySelector('#seek').value)>0.04", timeout=6000
        )
        p.click("#play")
        paused = p.locator("#seek").input_value()
        p.wait_for_timeout(120)
        need(paused == p.locator("#seek").input_value(), "pause failed")
        p.click("#end")
        need(
            np.allclose(
                p.evaluate("studio.positions()"), [i["move"] for i in data["parts"]]
            ),
            "explode mismatch",
        )
        p.click("#back")
        p.wait_for_function(
            "Number(document.querySelector('#seek').value)<studio.steps-.04",
            timeout=6000,
        )
        p.click("#home")
        need(np.allclose(p.evaluate("studio.positions()"), 0), "reset mismatch")
        p.click("#next")
        need(float(p.locator("#seek").input_value()) == 1, "step mismatch")
        p.click("#prev")
        need(float(p.locator("#seek").input_value()) == 0, "reverse mismatch")
        for i, a in enumerate(data["parts"]):
            p.locator("nav button").nth(i).click()
            need(
                p.locator("strong").text_content().startswith(a["id"] + "　")
                and p.locator("a").get_attribute("href") == a.get("drawing"),
                "selection link",
            )
        p.click("#home")
        if film:
            exe = shutil.which("ffmpeg")
            if not exe:
                import imageio_ffmpeg

                exe = imageio_ffmpeg.get_ffmpeg_exe()
            fps = 24
            frames = (n * 2 + 2) * fps
            with subprocess.Popen(
                [
                    exe,
                    "-loglevel",
                    "error",
                    "-y",
                    "-f",
                    "image2pipe",
                    "-vcodec",
                    "mjpeg",
                    "-r",
                    str(fps),
                    "-i",
                    "-",
                    "-pix_fmt",
                    "yuv420p",
                    "-vcodec",
                    "libx264",
                    "-crf",
                    "18",
                    "-movflags",
                    "+faststart",
                    str(film),
                ],
                stdin=subprocess.PIPE,
            ) as proc:
                for i in range(frames):
                    t = min(n, max(0, n + 0.5 - abs(i / fps - n - 1)))
                    p.evaluate("([v,back])=>studio.seek(v,back)", [t, i / fps > n + 1])
                    proc.stdin.write(p.screenshot(type="jpeg", quality=92))
                proc.stdin.close()
                need(proc.wait() == 0, "encoding failed")
            subprocess.run(
                [exe, "-v", "error", "-xerror", "-i", str(film), "-f", "null", "-"],
                check=True,
            )
        p.set_viewport_size({"width": 390, "height": 844})
        need(
            p.evaluate(
                "document.documentElement.scrollWidth<=innerWidth && document.querySelector('canvas').height>0"
            ),
            "mobile",
        )
        b.close()
    need(not errors, str(errors))
    return {
        "viewer": path.name,
        "steps": n,
        "offline": True,
        "positions_and_links": len(data["parts"]),
        "video_frames": frames if film else 0,
    }
