"""Recalculate counts from published evidence, without CAD or network access."""
from pathlib import Path
import csv
import json
import collections

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "examples/so101"
EV = CASE / "process/evidence"
MANUAL = CASE / "results/arm/manual"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))[1:]

def summarize():
    stations = rows(MANUAL / "演示路径抽样.csv")
    flagged = [r for r in stations if int(r[6]) > 0]
    route = load(EV / "browser.json")
    motion = load(EV / "sweep.json")
    draws = {}
    for file in sorted((CASE / "results/industrial/图样").glob("*/drawing.json")):
        d = load(file)
        mapped = {}
        for k in ("dxf","dwg"):
            assert all(p['mapped']==p['svg_elements'] for p in d['plot'][k])
            mapped[k] = sum(p['mapped'] for p in d['plot'][k])
        assert mapped['dwg']==mapped['dxf']
        draws[d['file']] = dict(pages=len(d['sheets']), dimensions=d['exchange']['dimensions'], svg_elements=mapped['dxf'])
    diffs = [v for f in load(EV / 'CAD修订记录.json').values() for v in f['changes']]
    kinds=collections.Counter('open' if not r['closed'] else 'hex' if r['count']==6 else 'frame' if r['container']=='MODEL' else 'dimension' for r in diffs)
    gap=[pair['d_mm'] for r in motion['stations'] for ver in ('004','004P') for pair in r[ver].values()]
    check=load(EV/'interactions.json')
    return {
        'R1':{
            'STEP':{k:[v['components'],v['solid_count']] for k,v in load(EV/'roundtrip.json').items()},
            'routes':len(route['routes']),'holes':route['disc_bores'],
            'sheets':len(rows(EV/'图纸目录.csv')),'drawing_pages':route['pages'],
            'ui_checks':{k:len(check[k]) for k in ['desktop','touch','fallback']},
            'fastener_references':len(rows(MANUAL/'紧固点索引.csv')),
            'sample_groups':len({tuple(r[:2]) for r in stations}),
            'sample_rows':len(stations),'flagged_rows':len(flagged),
            'flagged_percent':round(len(flagged)*100/len(stations),1),
            'candidates':len(rows(MANUAL/'路径求交对照.csv')),
            'by_step':{k:[sum(row[0]==k for row in flagged), sum(row[0]==k for row in stations)] for k in sorted({r[0] for r in stations})}
        },
        'I1':{'sheets':draws, 'totals':{k:sum(v[k] for v in draws.values()) for k in ['pages','dimensions','svg_elements']},
              'corrections':dict(kinds),'total_corrections':len(diffs),'sweep_poses':len(motion['stations']),'distances':len(gap),'min_mm':min(gap)}
    }
if __name__ == '__main__':
    print(json.dumps(summarize(),indent=2,ensure_ascii=False))
