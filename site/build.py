"""Render the case notes, verify the evidence and assemble the public site with stdlib."""
from html import escape
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
import json,sys,re,shutil,hashlib,zipfile
from stats import summarize,CASE,ROOT

BASE="https://github.com/likeastaraugust-bit/mechanical-product-studio"
P=CASE/"process"
def inline(line):
    line=escape(line)
    line=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',line)
    return re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',line)

def render():
    d=summarize()
    assert d==json.loads((P/"statistics.json").read_text()),"Evidence changed: review counts and article before regenerating statistics"
    assert d['I1']['total_corrections']==193 and d['R1']['flagged_rows']==142 and d['I1']['distances']==912
    lines=(P/'README.md').read_text().splitlines()
    title=lines[0][2:]
    blocks=[]
    toc=[]
    i=1
    while i<len(lines):
        line=lines[i].strip()
        i+=1
        if not line:continue
        if line.startswith('## '):
            label=line[3:]
            id='s'+str(len(toc)+1)
            blocks.append(f'<h2 id="{id}">{escape(label)}</h2>')
            toc.append(f'<a href="#{id}">{escape(label)}</a>')
        elif line.startswith('!['):
            caption,u=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',line).groups()
            blocks.append(f'<figure><a href="{u}" target="_blank" rel="noopener"><img loading="lazy" src="{u}" alt="{escape(caption)}"></a><figcaption>{escape(caption)}　↗</figcaption></figure>')
        elif line.startswith('> '):blocks.append('<blockquote>'+inline(line[2:])+'</blockquote>')
        elif line.startswith('|'):
            table=[line]
            while i<len(lines) and lines[i].startswith('|'):
                table.append(lines[i]);i+=1
            block='<div class="table"><table>'
            for j,row in enumerate(table):
                if j==1:continue
                tag='th' if not j else 'td'
                block+='<tr>'+''.join(f'<{tag}>{inline(val)}</{tag}>' for val in row[1:-1].split('|'))+'</tr>'
            blocks.append(block+'</table></div>')
            if '提示站' in line:
                chart='<figure class="chart"><b>抽样站中触发提示的比例</b>'
                for step in ('F02','F03','F04','F05-A','F05-B'):
                    n,m=d['R1']['by_step'][step]
                    chart+=f'<div>{step}<span><i style="width:{100*n/m:.3f}%"></i></span>{n} / {m}</div>'
                blocks.append(chart+'<figcaption>按工序逐站计数。同一站出现多对交叠只算一次。</figcaption></figure>')
        elif re.match(r'^\d+\. ',line):
            ol='<ol><li>'+inline(line[3:])+'</li>'
            while i<len(lines) and re.match(r'^\d+\. ',lines[i]):
                ol+='<li>'+inline(lines[i][3:])+'</li>';i+=1
            blocks.append(ol+'</ol>')
        else:blocks.append('<p>'+inline(line)+'</p>')
    headline=title.replace('走完 SO-101','走完<br>SO-101')
    result=f'''<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Mechanical Product Studio</title><link href="../../../site/design.css" rel="stylesheet"><link href="../../../site/guide.css" rel="stylesheet"></head>
<body><header><div class="wrap nav"><a href="../../../index.html" class="brand"><img width="36" height="36" src="../../../site/mark.svg" alt="">Mechanical Product Studio</a>
<a href="../../../resources.html#downloads" class="git">图集与模型 ↗</a></div></header>
<main class="reading wrap"><aside><small>SO-101　/　制作笔记</small>{''.join(toc)}<a class="link" href="../results/arm/index.html">打开交互装配台 ↗</a></aside>
<article><div class="kicker">图文攻略　 /　 机械设计与数字验证</div><h1>{headline}</h1>{''.join(blocks)}</article></main>
<footer><div class="wrap"><a href="../../../studio.html">← 返回交互专题</a><a href="{BASE}">GitHub ↗</a></div></footer></body></html>'''
    (P/'index.html').write_text(result,encoding="utf8")

class Links(HTMLParser):
    def __init__(self,path):
        super().__init__()
        self.path=path
        self.links=[]
    def handle_starttag(self,tag,attrs):
        for key,url in attrs:
            if key in ('src','href','poster') and url and not url.startswith(('data:','http:','https:','blob:','#')):
                self.links.append(unquote(urlsplit(url).path))
def validate(base):
    paths=[p for p in base.rglob("*") if p.is_file()]
    for p in paths:
        assert not p.is_symlink() and p.stat().st_size<100*1024**2,p
        if p.name == "drawing.json":
            for n, sha in json.loads(p.read_text())["files"].items():
                item=p.parent/n
                assert item.parent==p.parent and hashlib.sha256(item.read_bytes()).hexdigest()==sha,item
        if p.suffix=='.html':
            parser=Links(p)
            parser.feed(p.read_text())
            for link in parser.links:
                a=(p.parent/link).resolve()
                assert a.is_relative_to(base.resolve()) and a.is_file(),(p,link)
        if p.suffix==".zip":
            with zipfile.ZipFile(p) as z:assert z.testzip() is None
    size=sum(p.stat().st_size for p in paths)
    assert size<1_000_000_000
    print(f"{len(paths)} files / {size:,} bytes • local links and ZIP integrity OK")

def build():
    skill=ROOT/'.agents/skills/mechanical-product-studio'
    actual={f.relative_to(skill).as_posix() for f in skill.rglob('*')
            if f.is_file() and f.name!='.DS_Store' and '__pycache__' not in f.parts}
    js=(ROOT/'site/app.js').read_text()
    tree=js.split('const directory = [',1)[1].split('const stages =',1)[0]
    listed=re.findall(r"^  \['([^']+)'",tree,re.M)
    assert len(listed)==len(actual)==23 and set(listed)==actual, ("Update Skill directory",actual ^ set(listed))
    render()
    dest=ROOT/"_site"
    if dest.exists():
        if not (dest/".studio-build").is_file() or dest.is_symlink():
            raise SystemExit("Refusing to replace unrelated _site")
        shutil.rmtree(dest)
    dest.mkdir()
    (dest/".studio-build").write_text("Generated by site/build.py\n")
    for f in ['index.html','studio.html','resources.html','site/workflow.svg','site/assembly.svg','site/selection.svg','NOTICE.md','LICENSE','site/app.js','site/design.css','site/guide.css','site/mark.svg']:
        (dest/f).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/f,dest/f)
    for name in ['examples/so101','LICENSES']:
        shutil.copytree(ROOT/name,dest/name,ignore=shutil.ignore_patterns('.DS_Store','__pycache__','*.pyc'))
    validate(dest)

if __name__=='__main__':
    if '--render-only' in sys.argv:render()
    else:build()
