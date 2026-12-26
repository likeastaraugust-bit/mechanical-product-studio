"""Build the DH16 R2 static digital assembly and self-contained motion workbench."""
from pathlib import Path
import base64,csv,json,sys,zlib,zipfile
import xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
S=ROOT.parents[1]/'.agents/skills/dexterous-hand-studio'
sys.path.insert(0,str(S/'scripts'))
from hand import cq,place,forward,design,read,write,need
O=ROOT/'v2'
V1=ROOT/'sample/output'
def compress(s):
    verts,idx=s.copy().tessellate(.022,.14)
    v=np.array([x.toTuple() for x in verts],dtype='<f4')
    f=np.asarray(idx,dtype='<u4')
    need(f.size and f.max()<len(v) and np.isfinite(v).all(),'invalid mesh')
    return dict(n=v.size,mesh=base64.b64encode(zlib.compress(v.tobytes()+f.tobytes())).decode())
def build():
    from drives import build as drive
    extra=drive()
    model=read(V1/'kinematics.json')['parts']
    world=forward(model,[[0]*4]*5)
    assembly=cq.Assembly(name='DH16_R2')
    mesh={}
    ids=set()
    urdf=ET.parse(V1/'hand.urdf')
    robot=urdf.getroot()
    robot.set('name','DH16_R2')
    out=ROOT/'work/urban'
    out.mkdir(parents=True,exist_ok=True)
    with (O/'BOM.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ID','名称','参考图号或类别','通道','数量','状态'])
        for r in model+extra:
            i=r['id']
            need(i not in ids and i.isascii(),i)
            ids.add(i)
            if 'shape' in r:
                s=r.pop('shape')
                need(s.isValid() and s.Volume()>0,i)
                mesh[i]=compress(s)
                k=r['kind']
                ch=r['channel']
                w.writerow([i,r['name'],k,ch+1 if ch>=0 else '',1,'分段包络，同通道合计一套动力总成' if k in ('motor','encoder','gear') else '设计占位'])
                pivot=r.get('spin',[0,0,0])
                rel=s.translate(tuple(-x for x in pivot))
                rel.exportStl(str(out/(i+'.stl')),tolerance=.035,angularTolerance=.18)
                link=ET.SubElement(robot,'link',name=i)
                for tag in ('visual','collision'):
                    geom=ET.SubElement(link,tag)
                    ET.SubElement(ET.SubElement(geom,'geometry'),'mesh',filename='parts/'+i+'.stl',scale='0.001 0.001 0.001')
                    if tag=='visual':
                        ET.SubElement(ET.SubElement(geom,'material',name='mat_'+i),'color',rgba=' '.join(str(int(r['color'][j:j+2],16)/255) for j in [1,3,5])+' 1')
                pivoting=k=='rotor' and 'spin' in r
                joint=ET.SubElement(robot,'joint',name='J_'+i,type='continuous' if pivoting else 'fixed')
                ET.SubElement(joint,'parent',link='P')
                ET.SubElement(joint,'child',link=i)
                ET.SubElement(joint,'origin',xyz=' '.join(str(v/1000) for v in pivot))
                if pivoting:
                    ET.SubElement(joint,'axis',xyz='1 0 0')
                    ET.SubElement(joint,'limit',effort='0',velocity='0')
            else:
                k=r['key']
                local=cq.importers.importStep(str(V1/'parts'/(k+'.step'))).val()
                if k not in mesh:mesh[k]=compress(local)
                s=place(local,world[i])
                w.writerow([i,r['name'],k,'',1,'R1 实体沿用'])
            assembly.add(s,name=i,color=cq.Color(*[int(r['color'][j:j+2],16)/255 for j in [1,3,5]]))
    # Encode six virtual input coordinates, not 28 independent actuators.
    from poses import LONG, THUMB, ARM, SPOOL_RADIUS
    joints={j.get('name'):j for j in robot.findall('joint')}
    for i,(first,weights) in enumerate(zip(('L1','R1','M1','I1','T1','T2'),[LONG]*4+[(1,),THUMB]),1):
        master='J_'+first
        rel=[w/weights[0] for w in weights]
        upper=min(np.pi/2/r for r in rel)
        joints[master].find('limit').set('upper',str(upper))
        for k,r in enumerate(rel[1:],1):
            j='J_'+first[0]+str(int(first[1])+k)
            ET.SubElement(joints[j],'mimic',joint=master,multiplier=str(r),offset='0')
        for suffix in ('S','W'):
            ET.SubElement(joints[f'J_V{i}{suffix}'],'mimic',joint=master,multiplier=str(sum(rel)*ARM/SPOOL_RADIUS),offset='0')
    ET.indent(urdf)
    urdf.write(out/'DH16-R2.urdf',encoding='utf-8',xml_declaration=True)
    with zipfile.ZipFile(O/'robot.zip','w',zipfile.ZIP_DEFLATED) as z:
        z.write(out/'DH16-R2.urdf','DH16-R2.urdf')
        for fn in sorted({m.get('filename') for m in robot.iter('mesh')}):
            f=V1/fn
            if not f.is_file():f=out/Path(fn).name
            z.write(f,fn)
        z.write(ROOT/'LICENSE','LICENSE')
    assembly.export(str(O/'DH16-R2.step'))
    reimport=cq.importers.importStep(str(O/'DH16-R2.step')).solids().vals()
    count=sum(len(x.obj.Solids()) for x in assembly.children)
    need(len(reimport)==count and all(x.isValid() for x in reimport),'STEP topology')
    print(len(ids),'instances;',count,'STEP solids',flush=True)
    write(O/'drives.json',extra)
    write(ROOT/'work/digital.json',dict(parts=model,extra=extra,mesh=mesh))
def page():
    a=S/'assets'
    data=read(ROOT/'work/digital.json')
    data['poses']=read(O/'poses.json')
    lib=(a/'vendor.min.js').read_text()+'\n/*'+(a/'three.txt').read_text()+(a/'fflate.txt').read_text()+'*/'
    text=(ROOT/'tools/studio.html').read_text()
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    (O/'index.html').write_text(text.replace('/*LIB*/',lib).replace('/*DATA*/',payload).replace('/*ENGINE*/',(ROOT/'tools/view.js').read_text().replace('/*FILM*/',(ROOT/'tools/cinema.js').read_text())))
if __name__=='__main__':
    if '--page' not in sys.argv:build()
    if '--cad' not in sys.argv:page()
