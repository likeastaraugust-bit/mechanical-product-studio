"""Export and read back a rigid-body, one-input URDF for the J1 study.
Run with Python, CadQuery, NumPy, SciPy and trimesh. CAD uses mm. URDF and STL use m.
"""
from collections import Counter
from functools import lru_cache
from io import BytesIO, StringIO
from math import pi, radians, cos, sin
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
import csv
import json
import numpy as np
from scipy.spatial.transform import Rotation
import trimesh
import common, joint, mount

ROOT = common.ROOT
OUTPUT = ROOT/'J1-robot.zip'
MASTER = 'J_IF3'
PL = ('PL1','PL2','PL3')
MOVING = {'IF3':1, 'SHAFT':4, **{i:-3 for i in PL}}


def setup():
    cfg = common.read(ROOT/'parameters.json')
    p = cfg['interfaces']
    mount.PCD = p['pcd']
    mount.EAR_HOLE = p['ear_bore']
    mount.SHANK = p['pin_diameter']
    mount.BITE = p['engagement']
    parts = joint.build(cfg)+mount.build()
    by_id = {p['id']:p for p in parts}
    assert len(by_id)==len(parts)==92
    return cfg, by_id


def connection(i, p):
    # All frames parallel at rest, with P3 centred on the new J1 axis.
    if i=='P3':
        return '', np.zeros(3)
    if i in PL:
        return 'IF3', np.array([0,*common.yz(4.5,120*PL.index(i))])
    if i in ('SHAFT','IF3'):
        return 'P3', np.zeros(3)
    return {'fixed':'P3','input':'SHAFT','output':'IF3'}[p['motion']], np.zeros(3)


def encode(values):
    return ' '.join(format(float(v),'.15g') for v in values)


def add_link(robot, i, p, parent, at, hi, cycle):
    sub=ET.SubElement
    link=sub(robot,'link',name=i)
    v=sub(link,'visual',name='V_'+i)
    sub(v,'origin',xyz='0 0 0',rpy='0 0 0')
    sub(sub(v,'geometry'),'mesh',filename='meshes/'+i+'.stl',scale='1 1 1')
    rgba=[int(p['color'][j:j+2],16)/255 for j in [1,3,5]]+[1.]
    sub(sub(v,'material',name='M_'+i),'color',rgba=encode(rgba))
    if not parent:
        return
    ratio=MOVING.get(i,0)
    j=sub(robot,'joint',name='J_'+i,type='revolute' if ratio else 'fixed')
    sub(j,'parent',link=parent)
    sub(j,'child',link=i)
    sub(j,'origin',xyz=encode(at/1000),rpy='0 0 0')
    if ratio:
        sub(j,'axis',xyz='1 0 0')
        # URDF revolute joints require effort and velocity. No drive torque specified.
        sub(j,'limit',lower=str(min(0.,ratio*hi)),upper=str(max(0.,ratio*hi)),
            effort='0',velocity=str(abs(ratio)*hi*pi/cycle))
        if i!='IF3':
            sub(j,'mimic',joint=MASTER,multiplier=str(ratio),offset='0')


def mesh_of(shape, at):
    vertices,faces=shape.tessellate(.0016,.10)
    raw=np.array([v.toTuple() for v in vertices])
    # Remove zero-area triangles at parametric seams, retaining CAD locations.
    solid=trimesh.Trimesh(np.round(raw,6),faces,process=False)
    solid.merge_vertices(digits_vertex=7)
    keep=solid.nondegenerate_faces(height=1.e-9)
    solid.update_faces(keep)
    solid.remove_unreferenced_vertices()
    assert solid.is_volume
    original=raw[np.asarray(faces)[keep]].reshape(-1,3)
    solid.apply_translation(-at)
    solid.apply_scale(.001)
    return solid.export(file_type='stl'), original


def usage(cfg):
    q=cfg['motion']['bend_deg']
    return f"""# J1 食指根部关节 · 运动学模型

解压并保留相对目录，用能解析 URDF 相对路径与 mimic 关节的查看器打开 J1.urdf。
meshes/*.stl 的数值已换算为米。若查看器需要资源根目录，指定 J1.urdf 所在目录。
links.csv 列出全部零件、中文名和父子关系。模型由本地 DH16 R1 数字样件改装。

## 控制食指屈伸

P3 根坐标原点在食指根部轴线上，对应基准掌架坐标 (33, 86, 0) mm。
轴向为 +X，张开时食指指向 +Y，屈曲转向 +Z。只需驱动 J_IF3，从 0 到 {radians(q):.9f} rad（{q:g}°）。
其余手指保持基准开掌姿态，食指中节和末节保持伸直，作为刚体随近节转动。

设 J_IF3 的角度为 a。输出法兰和行星架刚接 IF3，输入轴 J_SHAFT 及转子、太阳轮转 4a。
J_PL1、J_PL2、J_PL3 分别相对 IF3 转 −3a，因此公转 a、自转 −2a。
若软件忽略 mimic，请将这四个从动关节按上述相对角分别赋值。

## 适用范围

模型仅含视觉网格及名义运动学。未定义碰撞体、惯量、控制器或驱动能力。
effort 以 0 占位，velocity 按 {cfg['motion']['cycle_s']:g} s 正弦往返演示的峰值填写，均不代表硬件额定值。
robot-check.json 记录压缩包内网格和关节的回读校验。许可证见 LICENSE。
"""


def export(z, cfg, parts):
    robot=ET.Element('robot',name='J1_index')
    table=StringIO()
    wr=csv.writer(table)
    wr.writerow(['link','中文名','group','motion','parent','joint','type','mimic','multiplier'])
    hi=radians(cfg['motion']['bend_deg'])
    originals={}
    # Parent links precede their children, even for readers that parse sequentially.
    order=['P3','IF3','SHAFT']+[k for k in parts if k not in ('P3','IF3','SHAFT')]
    for i in order:
        p=parts[i]
        parent,at=connection(i,p)
        add_link(robot,i,p,parent,at,hi,cfg['motion']['cycle_s'])
        data,originals[i]=mesh_of(p['shape'],at)
        z.writestr('meshes/'+i+'.stl',data)
        wr.writerow([i,p['name'],p['group'],p['motion'],parent,'J_'+i if parent else '',
                     'revolute' if i in MOVING else ('fixed' if parent else 'root'),
                     MASTER if i in MOVING and i!='IF3' else '',MOVING.get(i,'') if i!='IF3' else ''])
    ET.indent(robot)
    z.writestr('J1.urdf',ET.tostring(robot,encoding='utf-8',xml_declaration=True))
    z.writestr('links.csv',table.getvalue().encode('utf-8-sig'))
    z.writestr('README.md',usage(cfg))
    z.writestr('LICENSE',(ROOT/'LICENSE').read_bytes())
    return originals


def vector(text):
    v=np.fromstring(text,sep=' ')
    assert v.shape==(3,) and np.isfinite(v).all()
    return v


def origin(element):
    o=element.find('origin')
    T=np.eye(4)
    if o is not None:
        T[:3,3]=vector(o.get('xyz'))
        T[:3,:3]=Rotation.from_euler('xyz',vector(o.get('rpy'))).as_matrix()
    return T


def forward(edges,q):
    """Parse actual URDF transforms, independent of the CAD assembly equations."""
    @lru_cache(None)
    def pose(i):
        if i=='P3':
            return np.eye(4)
        edge=edges[i]
        T=pose(edge.find('parent').get('link'))@origin(edge)
        if edge.get('type')=='revolute':
            mimic=edge.find('mimic')
            t=q
            if mimic is not None:
                assert mimic.get('joint')=='J_IF3'
                t=q*float(mimic.get('multiplier'))+float(mimic.get('offset'))
            else:
                assert edge.get('name')=='J_IF3'
            lim=edge.find('limit')
            assert float(lim.get('lower'))-1.e-12<=t<=float(lim.get('upper'))+1.e-12
            axis=vector(edge.find('axis').get('xyz'))
            assert np.array_equal(axis,[1.,0.,0.])
            T[:3,:3]=T[:3,:3]@Rotation.from_rotvec(t*axis).as_matrix()
        else:
            assert edge.get('type')=='fixed'
        return T
    return pose


def expected(id,kind,pts,q):
    # Direct complex-plane motion in global CAD coordinates. No URDF hierarchy.
    yz=pts[:,1]+1j*pts[:,2]
    if kind=='planet':
        angle=radians((int(id[-1])-1)*120)
        c=4.5*complex(cos(angle),sin(angle))
        yz=(yz-c)*np.exp(-2j*q)+c*np.exp(1j*q)
    else:
        yz=yz*np.exp(1j*{'input':4,'fixed':0,'output':1}[kind]*q)
    return np.column_stack([pts[:,0],yz.real,yz.imag])


def verify(z,cfg,parts,originals):
    assert z.testzip() is None
    root=ET.fromstring(z.read('J1.urdf'))
    links={n.get('name'):n for n in root.findall('link')}
    edges={n.find('child').get('link'):n for n in root.findall('joint')}
    assert len(root.findall('link'))==len(links)==92 and set(links)==set(parts)
    assert len(root.findall('joint'))==len(edges)==len({e.get('name') for e in edges.values()})==91
    assert set(edges)==set(links)-{'P3'}
    independent=[e.get('name') for e in edges.values() if e.get('type')!='fixed' and e.find('mimic') is None]
    assert independent==['J_IF3']
    assert sum(e.find('mimic') is not None for e in edges.values())==4
    limit=edges['IF3'].find('limit')
    hi=radians(cfg['motion']['bend_deg'])
    assert float(limit.get('lower'))==0 and abs(float(limit.get('upper'))-hi)<1.e-10
    n=16
    degrees=np.linspace(0.,cfg['motion']['bend_deg'],n)
    poses=[forward(edges,radians(a)) for a in degrees]
    errors=np.zeros(n)
    checks={}
    for i,link in links.items():
        p=parts[i]
        visual=link.find('visual')
        mesh=visual.find('geometry/mesh')
        assert mesh.get('filename')=='meshes/'+i+'.stl'
        assert np.array_equal(vector(mesh.get('scale')),[1.,1.,1.])
        data=z.read(mesh.get('filename'))
        tri=trimesh.load(BytesIO(data),file_type='stl',process=False)
        pts=tri.triangles.reshape(-1,3).copy()
        assert np.isfinite(pts).all()
        tri.merge_vertices(digits_vertex=11)
        assert tri.is_volume and tri.is_watertight and tri.is_winding_consistent
        volume=p['shape'].Volume()
        vol_error=abs(tri.volume*1.e9/volume-1.)
        assert vol_error<.005,(i,vol_error)
        src=originals[i]
        assert len(pts)==len(src)
        # Compare every exported triangle corner to its CAD tessellation, in mm.
        errs=[]
        for idx,(a,world) in enumerate(zip(degrees,poses)):
            T=world(i)@origin(visual)
            actual=(pts@T[:3,:3].T+T[:3,3])*1000
            reference=expected(i,p['motion'],src,radians(a))
            err=float(np.linalg.norm(actual-reference,axis=1).max())
            assert err<2.e-5,(i,a,err)
            errs.append(err)
            errors[idx]=max(errors[idx],err)
        checks[i]={'triangles':len(tri.faces),'watertight_oriented':True,
                   'volume_abs_relative_error':round(vol_error,10),
                   'zero_error_mm':round(errs[0],10),'max_pose_error_mm':round(max(errs),10)}
    return {'scope':'米制可视网格和运动链。逐件比较解包后的 STL 与 CAD 三角化顶点，各姿态由 URDF 层级变换和独立解析公式交叉校验。误差不表示机械公差。未测试外部模拟器。',
            'root':'P3','links':len(links),'joints':len(edges),'independent_joints':independent,
            'axis':[1,0,0], 'range_rad':[0.,hi], 'mesh_units':'m',
            'joint_counts':dict(Counter(e.get('type') for e in edges.values())),
            'mimic':{e.get('name'):float(e.find('mimic').get('multiplier')) for e in edges.values() if e.find('mimic') is not None},
            'triangles':sum(v['triangles'] for v in checks.values()),
            'max_volume_abs_relative_error':max(v['volume_abs_relative_error'] for v in checks.values()),
            'max_pose_error_mm':round(float(errors.max()),10),'zero_error_mm':round(float(errors[0]),10),
            'samples_deg_max_vertex_error_mm':[[float(a),round(float(e),10)] for a,e in zip(degrees,errors)],
            'per_link':checks}


def main():
    cfg,parts=setup()
    archive=BytesIO()
    with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
        originals=export(z,cfg,parts)
    with ZipFile(archive,'r') as z:
        report=verify(z,cfg,parts,originals)
    text=json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
    with ZipFile(archive,'a',compression=ZIP_DEFLATED) as z:
        z.writestr('robot-check.json',text)
    OUTPUT.write_bytes(archive.getvalue())
    with ZipFile(OUTPUT,'r') as z:
        assert z.testzip() is None and len(z.namelist())==97
        assert json.loads(z.read('robot-check.json'))==report
    (ROOT/'robot-check.json').write_text(text,encoding='utf-8')
    print({k:v for k,v in report.items() if k not in ('per_link','samples_deg_max_vertex_error_mm')})


if __name__=='__main__':
    main()
