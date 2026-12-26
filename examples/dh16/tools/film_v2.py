"""Render DH16 film directly from the offline page, at a fixed simulation step."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import imageio_ffmpeg as media
import base64, sys, subprocess, time
ROOT=Path(__file__).resolve().parents[1]
O=ROOT/'v2'
def launch(pw):
    opts=['--enable-gpu']
    if sys.platform=='darwin':opts.append('--use-angle=metal')
    try:return pw.chromium.launch(channel='chrome',headless=True,args=opts)
    except Exception:return pw.chromium.launch(headless=True)
def main():
    check='--test' in sys.argv
    with sync_playwright() as pw:
        b=launch(pw)
        p=b.new_page(viewport={'width':1440,'height':900},offline=True)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda e:errors.append(str(e.text)[:250]) if e.type=='error' else None)
        p.goto((O/'index.html').as_uri())
        p.wait_for_function('window.ready')
        def frame(t,hero=False):
            return base64.b64decode(p.evaluate('([t,h])=>filmFrame(t,h)',[t,hero]))
        (O/'cover.jpg').write_bytes(frame(6.5,True))
        if check:
            from PIL import Image
            import io
            im=Image.new('RGB',(3*552,4*311))
            for j,t in enumerate([2,6.52,8.62,10.2,14.6,17,21,24,26.1,29.5,31,33.5]):
                x=Image.open(io.BytesIO(frame(t)));im.paste(x.resize((552,311)),(j%3*552,j//3*311))
            im.save(ROOT/'work/shots.jpg',quality=96)
            b.close()
        else:
            ff=media.get_ffmpeg_exe()
            proc=subprocess.Popen([ff,'-v','error','-y','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(O/'demo.mp4')],stdin=subprocess.PIPE)
            start=time.time()
            try:
                for i in range(34*30):
                    proc.stdin.write(frame(i/30))
                    if i%120==0:print(i,round(time.time()-start,2),flush=True)
            finally:
                proc.stdin.close()
                if proc.wait():raise RuntimeError('encode')
                b.close()
            subprocess.run([ff,'-v','error','-xerror','-i',str(O/'demo.mp4'),'-f','null','-'],check=True)
        if errors:raise RuntimeError(errors[:4])
if __name__=='__main__':main()
