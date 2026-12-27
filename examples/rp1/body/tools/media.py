"""Render only the project-designed linkage. Network disabled for every shot."""

from pathlib import Path
import subprocess, base64, sys
from playwright.sync_api import sync_playwright
import imageio_ffmpeg

HERE = Path(__file__).resolve().parent
WEB = HERE.parent / "web"


def video(p):
    p.add_script_tag(content=(HERE / "capture.js").read_text())
    cmd = [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-loglevel",
        "error",
        "-y",
        "-f",
        "image2pipe",
        "-r",
        "24",
        "-c:v",
        "mjpeg",
        "-i",
        "-",
        "-vcodec",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(WEB / "RP1.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as ff:
        for i in range(864):
            ff.stdin.write(base64.b64decode(p.evaluate("s=>buildFrame(s)", i / 24)))
            if not i % 144:
                print("frame", i, flush=True)
        ff.stdin.close()
        if ff.wait():
            raise ValueError("video encoding")


def run():
    with sync_playwright() as pw:
        br = pw.chromium.launch(
            channel=None if Path(pw.chromium.executable_path).exists() else "chrome",
            args=["--enable-unsafe-swiftshader"],
        )
        p = br.new_page(offline=True, viewport=dict(width=1440, height=950))
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.goto((WEB / "index.html").as_uri())
        p.wait_for_function(
            'typeof J!=="undefined" && J.length===29 && $("failure").hidden',
            timeout=4000,
        )
        p.evaluate("""() => {playing=false;mode='explode';selected=-1;paint();document.querySelector('main').hidden=true;document.querySelector('header').hidden=true;document.body.prepend(view);
            view.style='width:1202px;height:900px;max-height:none;position:relative;background:#edf4fa';
            for(const el of document.querySelectorAll('#view>*:not(canvas)'))el.hidden=true;
            resize();dirty=false}""")
        p.wait_for_timeout(200)
        if "video" in sys.argv:
            video(p)
        else:
            for name, sec in [
                ("cover", 1),
                ("exploded", 10),
                ("walk", 19.6),
                ("work", 25.2),
            ]:
                p.evaluate("s=>movie(s)", sec)
                p.locator("#view").screenshot(path=WEB / (name + ".jpg"), quality=94)
            views = []
            for label, cam in [
                ("正视 · 沿 −X", [1, 0, 0]),
                ("左视 · 沿 −Y", [0, 1, 0]),
                ("俯视 · 沿 −Z", [0.0001, 0, 1]),
            ]:
                data = p.evaluate(
                    """d=>{phase="pose";shade=false;setView(d,[35,0,-115],1460);frame("pose",0);return canvas.toDataURL()}""",
                    cam,
                )
                views.append(
                    f'<figure><img src="{data}"><figcaption>{label}</figcaption></figure>'
                )
            sheet = br.new_page(offline=True)
            sheet.set_content(
                """<style>@page{size:A3 landscape;margin:0}body{margin:12mm;font:16px "PingFang SC",sans-serif;color:#183653}article{border:1px solid #8398a7;padding:8mm}small{color:#20659a;letter-spacing:2px}h1{margin:2mm 0;font-size:26px}main{display:grid;grid-template-columns:1fr 1fr;gap:3mm}figure{position:relative;margin:0;height:104mm;overflow:hidden;background:#f0f5fa;text-align:center}figcaption{position:absolute;left:3mm;top:3mm}img{height:100%}section{padding:4mm;line-height:1.85}p{margin:3mm 0}</style>
            <article><small>RP1.3.4　 /　 28 DOF　 /　 K-01</small><h1>整机零位　·　运动链三视图</h1><main>"""
                + "".join(views)
                + """<section><b>示意模型　 /　 第一角布置　 /　 无比例</b><p>以骨盆 R00 为原点。X 向前，Y 向机器人左侧，Z 向上。29 个连杆，双腿各 6 轴，腰部 2 轴，双臂各 7 轴。</p><p>采用项目自绘外观与公开关节参数。仅用于核对连杆层级及视向，省略隐藏边、内部件和线束。不能量取尺寸或作为制造图。图中不含工具、手和插轴工位。</p><p>依据　RoboParty / rp1_description · 93cf6cd<br>绘制　Mechanical Product Studio</p></section></main></article>"""
            )
            sheet.pdf(
                path=WEB / "views.pdf", prefer_css_page_size=True, print_background=True
            )
        br.close()
        if errors:
            raise ValueError(errors)


if __name__ == "__main__":
    run()
