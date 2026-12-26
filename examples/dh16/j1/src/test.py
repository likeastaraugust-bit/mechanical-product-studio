"""Offline acceptance checks for the local J1 workbench and film."""
from movie import ROOT, launch, sync_playwright, media
import math, json, hashlib, subprocess
import numpy as np
import sys
def expect(b,d):
    if not b:raise RuntimeError(d)
def test():
    r=json.loads((ROOT/'review.json').read_text())
    for path,sig in r['sha256'].items():
        expect(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sig,path)
    expect(r['verdict']=='PASS','Review')
    cfg=json.loads((ROOT/'parameters.json').read_text())
    err=[];a=cfg['motion']['bend_deg']
    with sync_playwright() as pw:
        b=launch(pw)
        p=b.new_page(viewport={'width':1440,'height':900},offline=True)
        p.on('pageerror',lambda e:err.append(str(e)))
        p.on('console',lambda msg:err.append(msg.text) if msg.type=='error' else None)
        url=(ROOT/'index.html').as_uri()
        p.goto(url)
        p.wait_for_function('window.ready',timeout=10000)
        for el in p.locator('a').all():
            expect((ROOT/el.get_attribute('href')).is_file(),el.inner_text())
        state=lambda:p.evaluate('lab.state')
        def go(i):p.locator('#modes button').nth(i).click()
        def seek(t):p.evaluate('t=>lab.seek(t)',t)
        def mat(k):return np.array(state()['world'][k]).reshape(4,4).T
        def angle(k,d):
            m=mat(k)
            expect(np.allclose(m[1:3,1],[math.cos(math.radians(d)),math.sin(math.radians(d))]),k)
        routes=['section','gear','explode','hand','install']
        def check_mode(i):
            expect(state()['mode']==i,'mode '+routes[i])
            expect(p.locator('#cutaway').is_visible()==(i==3),'cutaway visibility')
            expect(p.locator('#modes button').nth(i).get_attribute('aria-pressed')=='true','selected tab')
        check_mode(3)
        expect(state()['visible']==92,'default hand')
        p.wait_for_function('pos=>lab.state.p!==pos',arg=state()['p'],timeout=5000)
        for t in (0,.4,.77,1):
            seek(t)
            s=state();inset=s['section']
            expect(len(inset)==47 and 'P3' not in inset and 'W2' not in inset,'cutaway parts')
            for key,m in inset.items():
                expect(np.allclose(m[:12]+m[13:],s['world'][key][:12]+s['world'][key][13:]),'pose '+key)
            for key,x in [('CAP',-8),('STATOR',-3.8),('RING',0),('FLANGE',8)]:
                expect(abs(inset[key][12]-x)<1e-8,key+' separation')
            for key in ('T1','L1','R1','M1','P3','FIXEAR','SHELL'):angle(key,0)
            for key in ('IF3','I2','I3','FLANGE'):angle(key,t*a)
            angle('SHAFT',t*4*a);angle('PL1',-t*2*a)
            if t==0:still=p.locator('#motorArea').screenshot()
            if t==.4:expect(still!=p.locator('#motorArea').screenshot(),'rendered inset motion')
        seek(.5);p.click('#cutaway');check_mode(0)
        expect(state()['angle']==a/2 and p.url.endswith('#section'),'enlarge at same angle')
        angle('SHAFT',a*2);angle('FLANGE',a/2)
        p.click('#cap');expect(state()['visible']==51,'cap');p.click('#cap')
        go(1)
        expect(state()['angle']==a/2,'maintain angular pose')
        for t in np.linspace(0,1,16):
            seek(float(t))
            angle('SUN',4*a*t);angle('PL1',-2*a*t);angle('RING',0);angle('PIN1',a*t)
            center=np.array([2,4.5,0,1.])
            expect(np.allclose(mat('PL1')@center,mat('PIN1')@center),'planet shaft orbit')
        go(3)
        expect(state()['visible']==92,'hand count')
        angle('IF3',a);angle('P3',0);angle('M1',0)
        p.select_option('#parts','IF3');expect(state()['selected']=='IF3','part selection')
        go(2);seek(1);expect(mat('CAP')[0,3]==-25,'explosion')
        go(4)
        for t,fix,xout,z in [(0,20,44,20),(.2,32,32,20),(.4,32,32,20),(.6,0,0,20),(.8,0,0,20),(1,0,0,0)]:
            seek(t)
            expect(np.allclose([mat('FIXEAR')[0,3],mat('IF3')[0,3],mat('Z1')[2,3]],[fix,xout,z]),'mount step '+str(t))
        seek(.4);p.click('#next');expect(abs(state()['p']-.6)<.001,'next')
        p.click('#prev');expect(abs(state()['p']-.4)<.001,'prev')
        p.click('#play');p.wait_for_function('lab.state.p>.402')
        p.click('#play');pos=state()['p'];p.wait_for_timeout(150);expect(pos==state()['p'],'pause')
        p.click('#reverse');p.wait_for_function('p=>lab.state.p<p',arg=pos)
        p.click('#play')
        for btn in ['#end','#auto','#face','#labels','#labels']:p.click(btn)
        for i,route in enumerate(routes):
            p.evaluate('r=>location.hash=r',route)
            p.wait_for_function('i=>lab.state.mode===i',arg=i,timeout=5000)
            check_mode(i)
        # Navigate away to force an independent initial load for each fragment.
        for i,route in enumerate(routes):
            p.goto('about:blank');p.goto(url+'#'+route)
            p.wait_for_function('window.ready',timeout=10000)
            check_mode(i)
        for w,h in [(320,685),(390,844),(820,980),(1024,768),(1440,900)]:
            p.set_viewport_size({'width':w,'height':h})
            for i in (0,3):
                go(i);seek(.4);p.wait_for_timeout(120)
                expect(p.evaluate('document.documentElement.scrollWidth')<=w,w)
            box=lambda selector:p.locator(selector).bounding_box()
            panel,buf,bar=box('#cutaway'),box('#motorArea'),box('.bar')
            expect(panel['x']<=buf['x'] and buf['x']+buf['width']<=panel['x']+panel['width'],'inset width')
            expect(panel['y']+panel['height']<=bar['y'],'control clearance')
        p.emulate_media(reduced_motion='reduce')
        p.goto('about:blank');p.goto(url)
        p.wait_for_function('window.ready',timeout=10000)
        check_mode(3);expect(not state()['playing'],'reduced motion')
        expect(not err,err)
        b.close()
    v=ROOT/'J1.mp4'
    reader=media.read_frames(str(v))
    info=next(reader);reader.close()
    expect(info['size']==(1920,1080) and info['fps']==30 and info['duration']==30,info)
    subprocess.run([media.get_ffmpeg_exe(),'-v','error','-xerror','-i',str(v),'-f','null','-'],check=True)
    print('OK: %d review fingerprints, 92-part hand, 47-part section, 5 routes, 16 planet poses, 5 assembly steps, links, controls, offline Chrome, 5 widths, 1080p30 video decoded.'%len(r['sha256']))
if __name__=='__main__':test()
