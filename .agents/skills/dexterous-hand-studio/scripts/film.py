"""Deterministic offline walkthrough, rendered from the same CAD viewer."""

from pathlib import Path
import subprocess, sys
import imageio_ffmpeg
from playwright.sync_api import sync_playwright
from media import browser


def movie(out):
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    with sync_playwright() as pw:
        b = browser(pw)
        p = b.new_page(viewport={"width": 1280, "height": 840}, offline=True)
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.goto((out / "index.html").as_uri())
        p.wait_for_function("document.querySelectorAll('#s option').length===33")
        p.evaluate("""() => {
          window.seek=t=>{
            stop()
            const wave=f=>(1-Math.cos(f*2*Math.PI))/2
            if(t<6){
              const n=Math.min(8,Math.floor(t*1.5))
              assembly(n);select(data.parts.find(r=>r.step===n).id)
            }else if(t<10){
              mode='spread';value=0;step=8;spread=wave((t-6)/4);select('I1p')
            }else{
              const q=(t-10)/4
              motion([0,2,1,3][Math.min(3,Math.floor(q))],wave(q))
              select(pose===2?'T4':'I1')
            }
            camera(.28+.49*wave(t/13),.21,1)
            paint()
          }
        }""")
        proc = subprocess.Popen(
            [
                ff,
                "-loglevel",
                "error",
                "-y",
                "-f",
                "image2pipe",
                "-framerate",
                "15",
                "-i",
                "-",
                "-vcodec",
                "libx264",
                "-crf",
                "17",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(out / "demo.mp4"),
            ],
            stdin=subprocess.PIPE,
        )
        try:
            for i in range(390):
                p.evaluate("t=>seek(t)", i / 15)
                proc.stdin.write(p.screenshot(type="jpeg", quality=94))
        finally:
            proc.stdin.close()
            rc = proc.wait()
            b.close()
        if rc or errors:
            raise ValueError((rc, errors))
    subprocess.run(
        [ff, "-v", "error", "-xerror", "-i", str(out / "demo.mp4"), "-f", "null", "-"],
        check=True,
    )


if __name__ == "__main__":
    movie(Path(sys.argv[1]).resolve())
