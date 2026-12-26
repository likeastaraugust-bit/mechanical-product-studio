"""Independent output audit. No imports from the project's CAD generators."""
import csv
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import cadquery as cq
import ezdxf
import numpy as np
from pypdf import PdfReader
from scipy.spatial.transform import Rotation

V = Path(__file__).resolve().parents[1] / 'v2'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stl(blob):
    # The project's exports are binary STL. Read the triangle soup directly.
    n = int.from_bytes(blob[80:84], 'little')
    require(n > 0 and len(blob) == 84+50*n, 'invalid triangle count')
    dtype = np.dtype([('n', '<3f4'), ('vertices', '<f4', (3,3)), ('tag','<u2')])
    vertices = np.frombuffer(blob, dtype=dtype, offset=84)['vertices'].astype(float)
    require(np.isfinite(vertices).all(), 'nonfinite STL coordinates')
    return vertices


def numbers(element, key):
    return np.fromstring(element.get(key, '0 0 0'), sep=' ')


def transforms(joints, angles):
    out = {'P': np.eye(4)}
    for name, j in joints.items():
        local = np.eye(4)
        origin = j.find('origin')
        local[:3, 3] = 1000 * numbers(origin, 'xyz')
        orientation = Rotation.from_euler('xyz', numbers(origin, 'rpy'))
        if j.get('type') != 'fixed':
            axis = numbers(j.find('axis'), 'xyz')
            require(np.allclose(axis, (1,0,0)), name+' axis')
            q = angles.get(name, 0)
            if j.get('type') == 'revolute':
                limit = j.find('limit')
                require(float(limit.get('lower')) <= q <= float(limit.get('upper')), name+' limit')
            orientation *= Rotation.from_rotvec(axis*q)
        local[:3,:3] = orientation.as_matrix()
        out[name] = out[j.find('parent').get('link')] @ local
    return out


def distance_metrics(solid, mesh, frame):
    tris = mesh @ frame[:3, :3].T + frame[:3, 3]
    v = np.linalg.det(tris) / 6
    volume = v.sum()
    center = (tris.sum(axis=1) * v[:,None]).sum(0) / (4*volume)
    box = solid.BoundingBox()
    bbox = np.array([[box.xmin,box.ymin,box.zmin],[box.xmax,box.ymax,box.zmax]])
    bounds = np.stack((tris.min(axis=(0,1)),tris.max(axis=(0,1))))
    return [np.abs(bounds-bbox).max(), np.linalg.norm(center-solid.Center().toTuple()),
            abs(1-volume/solid.Volume())]


DRIVER = ('L1','R1','M1','I1','T1','T2')


def expand(joints, inputs):
    result = dict(inputs)
    sources = {joints[k].get('name'):k for k in DRIVER}
    for name,j in joints.items():
        if j.get('type')=='fixed':
            continue
        rel = j.find('mimic')
        if name in DRIVER:
            require(rel is None, name+' must be independent')
        else:
            require(rel is not None and rel.get('joint') in sources, name+' missing source')
            master = sources[rel.get('joint')]
            result[name] = inputs[master]*float(rel.get('multiplier','1')) + float(rel.get('offset','0'))
    require(len(result)==28, 'mimic count')
    return result


def pose_check(joints, solids, frames):
    reference = json.loads((V/'pose-check.json').read_text())['endpoints']
    poses = json.loads((V/'poses.json').read_text())
    gaps, errors, ratio_errors = {}, [], []
    for attr in ['lower','upper']:
        limits={k:float(joints[k].find('limit').get(attr)) for k in DRIVER}
        transforms(joints, expand(joints,limits))
    for key, pose in poses.items():
        angles = pose['angles']
        radians = {digit+str(j): np.deg2rad(q) for digit,row in zip('LRMIT', angles)
                   for j,q in enumerate(row,1)}
        # Supply six inputs only. The other 22 rotations must come from the URDF itself.
        q = expand(joints, {k:radians[k] for k in DRIVER})
        strokes = np.deg2rad([sum(row) for row in angles[:4]]+[angles[4][0],sum(angles[4][1:])])*4.5
        for i,mm in enumerate(strokes,1):
            for part in ('S','W'):
                radians['V'+str(i)+part] = mm/4
        ratio_errors.extend(abs(q[k]-v) for k,v in radians.items())
        moved = transforms(joints, q)
        tips = {}
        for name in ['L3','R3','M3','I3','T4']:
            delta = moved[name] @ np.linalg.inv(frames[name])
            rot = Rotation.from_matrix(delta[:3,:3]).as_rotvec()
            tip = solids[name]
            if np.linalg.norm(rot)>1.e-10:
                tip = tip.rotate((0,0,0), tuple(rot), np.rad2deg(np.linalg.norm(rot)))
            tips[name] = tip.translate(tuple(delta[:3,3]))
        gap = tips['I3'].distance(tips['T4'])
        gaps[key] = {'index_thumb_mm': round(gap,5)}
        errors.append(abs(gap-reference[key]['index_thumb_mm']))
        if 'prop' in pose:
            p = pose['prop']
            start = np.array(p['center']) - np.array(p['axis'])*p['length']/2
            tool = cq.Solid.makeCylinder(p['radius'], p['length'], tuple(start), tuple(p['axis']))
            d = {k: tip.distance(tool) for k,tip in tips.items()}
            require(min(d.values())>0, key+' nonpositive tip gap')
            gaps[key]['prop_mm'] = {k:round(x,5) for k,x in d.items()}
            errors.extend(abs(x-reference[key]['tip_to_prop_mm'][k]) for k,x in d.items())
    require(max(errors)<.0001, ('endpoint mismatch', errors))
    require(max(ratio_errors)<1.e-7, ('rotation mismatch',max(ratio_errors)))
    return gaps, dict(reference_links=DRIVER, followers=22, endpoints=len(poses),
                      max_angle_error_rad=round(max(ratio_errors),12), coupled_limit_check=True)


def run():
    data = {'scope':'Readback of DH16-R2 STEP, BOM, robot.zip, poses and review drawings. No project generator imports.'}
    assembly = cq.Assembly.load(str(V/'DH16-R2.step'))
    solids = {name.split('/')[-1]:s.moved(loc) for s,name,loc,_ in assembly}
    with (V/'BOM.csv').open(encoding='utf-8-sig', newline='') as f:
        ids = [row['ID'] for row in csv.DictReader(f)]
    require(len(ids)==len(solids)==99 and set(ids)==set(solids), 'CAD vs BOM')
    require(all(s.isValid() and len(s.Solids())==1 for s in solids.values()), 'invalid CAD')
    with ZipFile(V/'robot.zip') as z:
        require(z.testzip() is None, 'ZIP CRC')
        robot = ET.fromstring(z.read('DH16-R2.urdf'))
        links = {node.get('name'):node for node in robot.findall('link')}
        joints = {j.find('child').get('link'):j for j in robot.findall('joint')}
        require(len(links)==len(robot.findall('link'))==99 and set(links)==set(ids), 'links')
        require(len(joints)==len(robot.findall('joint'))==98 and set(joints)==set(ids)-{'P'}, 'joints')
        counts = Counter(j.get('type') for j in joints.values())
        require(counts == {'fixed':70,'revolute':16,'continuous':12}, counts)
        frames = transforms(joints,{})
        stats = {}
        meshes = {}
        for name,link in links.items():
            visual = link.find('visual/geometry/mesh')
            collision = link.find('collision/geometry/mesh')
            require(visual.attrib==collision.attrib and not link.findall('*/origin'), name+' origins')
            require(np.allclose(numbers(visual,'scale'),.001), name+' STL scale')
            file = visual.get('filename')
            if file not in meshes:
                meshes[file] = stl(z.read(file))
            stats[name] = distance_metrics(solids[name],meshes[file],frames[name])
        require(set(meshes)=={f for f in z.namelist() if f.endswith('.stl')}, 'mesh set')
    data.update(instances=len(ids), stl_files=len(meshes), joints=counts)
    checks = [('bounds_component_mm',.04), ('centroid_norm_mm',.02), ('relative_volume',.005)]
    data['zero_pose_step_vs_stl'] = {}
    for i,(what,lim) in enumerate(checks):
        k = max(stats, key=lambda name:stats[name][i])
        err = stats[k][i]
        require(err<lim, (what,k,err))
        data['zero_pose_step_vs_stl'][what] = dict(maximum=round(err,7),link=k,limit=lim)
    diameters,clearances = [],[]
    for i in range(1,7):
        prefix = 'V'+str(i)
        xyz = np.array([32*(-1 if i<=3 else 1), 66.25-11.5*(i-1), -17.5])
        for part in ('S','W'):
            require(np.allclose(xyz,frames[prefix+part][:3,3]),prefix+' spindle origin')
        for part in ('B1','B2'):
            clearances.append(solids[prefix+part].distance(solids[prefix+'S']))
        g = cq.Compound.makeCompound([solids[prefix+c] for c in 'EMG']).BoundingBox()
        diameters.append([g.xlen,g.ylen,g.zlen])
    require(np.allclose(diameters,[51,10,10],atol=.00001), diameters)
    require(np.allclose(clearances,.01,atol=.00001), clearances)
    pin = [solids[k].distance(solids[k[:-1]]) for k in ids if k.endswith('p')]
    require(len(pin)==16 and np.allclose(pin,.1,atol=.00001), pin)
    gaps, coupling = pose_check(joints,solids,frames)
    data.update(channel_envelope_mm=[51,10,10], spindle_bushing_radial_gap_mm=.01,
                pin_to_child_radial_gap_mm=.1, mimic=coupling, endpoint_recheck_from_urdf_and_step=gaps)
    pages = PdfReader(V/'drive.pdf').pages
    require(len(pages)==3 and all('DH16' in p.extract_text() and
            np.allclose([float(p.mediabox.width)*25.4/72,float(p.mediabox.height)*25.4/72],
                        [420,297],atol=1) for p in pages),'PDF format')
    doc=ezdxf.readfile(V/'interfaces.dxf')
    require(doc.dxfversion=='AC1032' and doc.units==4 and not doc.audit().has_errors, 'DXF')
    dims=sorted(round(float(e.get_measurement()),3) for e in doc.modelspace().query('DIMENSION'))
    require(dims==sorted([86,72,11.5,48,18.25,51,6,10,10.6]),dims)
    data.update(a3_pages=len(pages),dxf_r2018_dimensions_mm=dims,
                limitations='Geometric readback. Mesh metrics compare bounds, centroid and signed volume, not pointwise identity. Endpoints only. Kinematic URDF omits dynamics and tendon solver. No proof of fit to vendor hardware, motion under load, retention, temperature or manufacture.',
                passed=True)
    text=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    (V/'audit.json').write_text(text,encoding='utf-8')
    print(text)


if __name__ == '__main__':
    run()
