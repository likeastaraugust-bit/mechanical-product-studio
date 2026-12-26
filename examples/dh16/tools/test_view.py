"""Smoke tests for the standalone DH16-R2 viewer. No network requests required."""
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse
import json, sys, subprocess
from film_v2 import ROOT, media, launch, sync_playwright

def need(b, detail):
    if not b:raise ValueError(detail)

class Links(HTMLParser):
    def __init__(self,base):
        super().__init__()
        self.base=base;self.checked=0
    def handle_starttag(self,tag,attrs):
        for a,v in attrs:
            # The site build checks the link back to the DH16 topic separately.
            if a=='href' and v=='../index.html':continue
            if a in ('href','src','poster') and v and not v.startswith(('#','https:','data:')):
                need((self.base/unquote(urlparse(v).path)).is_file(),v)
                self.checked+=1

def test(root):
    out=root/'v2'
    work=root/'work'/'view-check'
    if '--screens' in sys.argv:work.mkdir(parents=True,exist_ok=True)
    def shot(p,name):
        if '--screens' in sys.argv:p.screenshot(path=str(work/(name+'.jpg')),quality=92)
    viewer=out/'index.html'
    links=Links(out)
    links.feed(viewer.read_text())
    errors=[]
    report=json.loads((out/'pose-check.json').read_text())
    with sync_playwright() as pw:
        b=launch(pw)
        p=b.new_page(viewport={'width':1440,'height':910},offline=True)
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.on('console',lambda e:errors.append(e.text[:120]) if e.type=='error' else None)
        p.goto(viewer.as_uri())
        p.locator('#bom option').first.wait_for(state='attached')
        p.wait_for_function('window.ready')
        shot(p,'initial')
        click=lambda sel:p.locator(sel).click()
        state=lambda:p.evaluate('lab.state')
        def seek(v):p.evaluate('v=>lab.seek(v)',v)
        need(state()['visible']==99,'initial')
        click('#reset');click('#play')
        p.wait_for_function('lab.state.p>.025')
        click('#play');f=state()['p'];p.wait_for_timeout(190)
        need(not state()['playing'] and state()['p']==f,'pause')
        click('#play');p.wait_for_function('v=>lab.state.p>v',arg=f)
        seek(.5);click('#rev');p.wait_for_function('lab.state.p<.49')
        seek(.5);click('#prev');need(state()['p']==.25,'step back')
        click('#next');need(state()['p']==.5,'step forward')
        click('#cover');need(state()['visible']==92,'cover')
        click('#cover');click('#reset')
        for i,k in enumerate(['open','curl','point','pinch','pen','cup','open','curl','pinch','open']):
            click('#actions button:nth-child(%d)'%(['open','curl','point','pinch','pen','cup'].index(k)+1))
            for t in [.1,.35,.5,.85,1]:seek(t)
            s=state();need(s['mode']==k,k)
            a=report['endpoints'][k]['ideal_stroke_mm_from_zero']
            need(max(abs(x-y) for x,y in zip(s['mm'],a))<.0001,k+' mm')
            if i in (0,2,4,5):shot(p,k)
        for i,k in enumerate(['drive','pins','wire','macro','motor','drive']):
            click('#engineering button:nth-child(%d)'%(i+1))
            if i==5:need(state()['dir']==-1,'assembly playback')
            seek(.55);seek(1);s=state()
            need(s['visible']==[99,7,92,99,8,99][i],(k,s))
            if i<5:shot(p,k)
        for i in range(6):
            click('#channels button:nth-child(%d)'%(i+1));seek(.58)
            need(state()['selected']==i and state()['mode']=='wire',str(i))
        for cam in ('#back','#side','#palm','#iso'):click(cam)
        shot(p,'isolated')
        for id in ['I1','T4','V4W']:
            p.select_option('#bom',id)
            need(p.locator('#inspect').inner_text().startswith(id),'picker')
            for link in p.locator('#docs a').all():
                need((out/link.get_attribute('href')).is_file(),id)
        for width,height in [(390,844),(320,682),(768,940),(1024,768)]:
            p.set_viewport_size({'width':width,'height':height})
            p.evaluate('()=>{lab.choose("drive");lab.seek(.515);window.scrollTo(0,0)}')
            p.wait_for_timeout(150)
            shot(p,str(width))
            need(p.evaluate('document.documentElement.scrollWidth')<=width,'horizontal overflow '+str(width))
        need(not errors,errors[:5])
        b.close()
    ff=media.get_ffmpeg_exe()
    reader=media.read_frames(str(out/'demo.mp4'),pix_fmt='rgb24')
    meta=next(reader);reader.close()
    need(meta['size']==(1920,1080) and meta['fps']==30 and abs(meta['duration']-34)<.05,meta)
    subprocess.run([ff,'-v','error','-xerror','-i',str(out/'demo.mp4'),'-f','null','-'],check=True)
    print('OK offline Chrome: R2 links',links.checked,'12 buttons, playback, reverse, 6 traces, pose targets, 99 parts, drawings, 5 widths, decoded 1080p30 34s')
if __name__=='__main__':test(ROOT)
