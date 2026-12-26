"""Generate the assembly and portable viewer using B-rep tesselation."""
from common import *
import base64,zlib,sys,csv
import numpy as np
import joint,mount

def triangles(s):
    pts,faces=s.copy().tessellate(.014,.11)
    v=np.array([p.toTuple() for p in pts],dtype='<f4')
    f=np.array(faces,dtype='<u4')
    assert np.isfinite(v).all() and f.size and f.max()<len(v)
    blob=base64.b64encode(zlib.compress(v.tobytes()+f.tobytes())).decode()
    return dict(n=v.size,mesh=blob)

def pcfg(c):
    p=c['interfaces']
    mount.PCD=p['pcd'];mount.BITE=p['engagement'];mount.SHANK=p['pin_diameter'];mount.EAR_HOLE=p['ear_bore']
def build(c,output):
    pcfg(c)
    module=joint.build(c);links=mount.build();items=module+links
    assert len(set(x['id'] for x in items))==len(items)
    counts={}
    for name,rows in [('J1-module',module),('DH16-J1',items)]:
        assembly=cq.Assembly(name=name)
        for d in rows:
            col=cq.Color(*[int(d['color'][k:k+2],16)/255 for k in [1,3,5]])
            assembly.add(d['shape'],name=d['id'],color=col)
        model=output/(name+'.step')
        assembly.export(str(model))
        shapes=cq.importers.importStep(str(model)).solids().vals()
        assert len(shapes)==len(rows) and all(s.isValid() for s in shapes)
        assert abs(sum(s.Volume() for s in shapes)-sum(k['shape'].Volume() for k in rows))<.001
        counts[name]=len(shapes)
        print(name,len(shapes),'valid STEP solids',flush=True)
    copy={}
    table=[]
    with (output/'BOM.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['实例','名称','分组','跟随','件数','材料','状态'])
        for d in items:
            s=d['shape'];row={k:v for k,v in d.items() if k!='shape'}
            table.append(row)
            key=d['id'];copy[key]=triangles(s)
            if key in ('SHELL','STATOR','END1','END2','SEAT','BRGO','RING'):
                copy['slice_'+key]=triangles(s.cut(box(-12,12,-12,12,.05,12)))
            w.writerow([key,d['name'],d['group'],d['motion'],1,'待选','简化示意' if d['group']=='sensor' or key.startswith(('J','BRG','Z','U','K')) else '数字样件'])
    write(output/'cad-check.json',dict(solids=counts,STEP_reimport_valid=True,volume_delta_mm3_below=.001,reference='DH16 index MCP origin at [33,86,0], +X',parameters=c))
    write(output/'parts.json',table)
    return dict(parts=table,mesh=copy,cfg=c)

def html(data,dst):
    src=ROOT/'src'
    vend=(REF/'vendor.min.js').read_text()+'\n/*\n'+(REF/'three.txt').read_text()+(REF/'fflate.txt').read_text()+'*/'
    text=(src/'layout.html').read_text()
    text=text.replace('/*THREE*/',vend).replace('/*ENGINE*/',(src/'scene.js').read_text()).replace('/*MOVIE*/',(src/'movie.js').read_text())
    (dst/'index.html').write_text(text.replace('/*PAYLOAD*/',json.dumps(data,separators=(',',':'),ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')))
def viewer_model():
    # Reuse the delivered tessellation when rebuilding only the offline viewer.
    payload=(ROOT/'index.html').read_text().rsplit('const data=',1)[1]
    data=json.JSONDecoder().raw_decode(payload)[0]
    if data['cfg']!=read(ROOT/'parameters.json') or data['parts']!=read(ROOT/'parts.json'):
        raise ValueError('Viewer model differs from parameters.json or parts.json')
    return data

if __name__=='__main__':
    work=ROOT/'work'
    cache=work/'model.json'
    if '--variant' in sys.argv:
        c=read(Path(sys.argv[sys.argv.index('--variant')+1]))
        out=Path(sys.argv[sys.argv.index('--variant')+2])
        out.mkdir(parents=True,exist_ok=False)
        write(out/'parameters.json',c)
        build(c,out)
    else:
        c=read(ROOT/'parameters.json')
        if '--page' not in sys.argv:
            work.mkdir(exist_ok=True)
            write(cache,build(c,ROOT))
        if '--cad' not in sys.argv:
            obj=read(cache) if cache.is_file() else viewer_model()
            assert obj['cfg']==c
            html(obj,ROOT)

