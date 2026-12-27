"""Generate the showcase, then verify a staged, allowlisted Pages artifact."""
import argparse
from html import escape
import os
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from checks import WEB_ASSETS, relative, source, validate
from stats import summarize, CASE, ROOT


BASE="https://github.com/likeastaraugust-bit/mechanical-product-studio"
P=CASE/"process"
def inline(line):
    line=escape(line)
    line=re.sub(r"`([^`]+)`",r"<code>\1</code>",line)
    line=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',line)
    return re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',line)

def render(cases):
    d=summarize()
    if (d != json.loads((P / "statistics.json").read_text(encoding="utf8"))
            or d['I1']['total_corrections'] != 193 or d['R1']['flagged_rows'] != 142
            or d['I1']['distances'] != 912):
        raise ValueError("Evidence changed: review counts and article before regenerating statistics")
    for case in cases:
        for guide in case.get("guides", []):
            path = source(ROOT, guide["page"])
            src = source(ROOT, guide["source"])
            if (src.parent != path.parent or path.suffix != '.html'
                    or src.suffix != '.md' or relative(guide["page"]).parts[0] != 'examples'
                    or path.name not in ('guide.html', 'whole.html') and path != P / 'index.html'):
                raise ValueError(f"Invalid guide paths: {guide}")
            render_article(src, path, d, case)


def render_article(src, path, d, case):
    up = os.path.relpath(ROOT, path.parent)
    back = up + '/' + case['page']
    lines=src.read_text(encoding='utf8').splitlines()
    title=escape(lines[0][2:])
    blocks=[]
    toc=[]
    i=1
    while i<len(lines):
        line=lines[i].strip()
        i+=1
        if not line:continue
        if line.startswith(('~~~','```')):
            buffer=[]
            while i<len(lines) and not lines[i].startswith(line[:3]):
                buffer.append(lines[i])
                i+=1
            i+=1
            blocks.append('<pre><code>'+escape('\n'.join(buffer))+'</code></pre>')
        elif line.startswith('- '):
            items=[line[2:]]
            while i<len(lines) and lines[i].startswith('- '):
                items.append(lines[i][2:])
                i+=1
            blocks.append('<ul>'+''.join('<li>'+inline(x)+'</li>' for x in items)+'</ul>')
        elif line.startswith('## '):
            label=line[3:]
            id='s'+str(len(toc)+1)
            blocks.append(f'<h2 id="{id}">{escape(label)}</h2>')
            toc.append(f'<a href="#{id}">{escape(label)}</a>')
        elif line.startswith('!['):
            caption,u=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',line).groups()
            blocks.append(f'<figure><a href="{escape(u)}" target="_blank" rel="noopener"><img loading="lazy" src="{escape(u)}" alt="{escape(caption)}"></a><figcaption>{escape(caption)}　↗</figcaption></figure>')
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
<title>{title} · Mechanical Product Studio</title><link href="{up}/site/design.css" rel="stylesheet"><link href="{up}/site/guide.css" rel="stylesheet"></head>
<body><header><div class="wrap nav"><a href="{up}/index.html" class="brand"><img width="36" height="36" src="{up}/site/mark.svg" alt="">Mechanical Product Studio</a>
<a href="{up}/resources.html#{case['id']}" class="git">图集与模型 ↗</a></div></header>
<main class="reading wrap"><aside><small>{escape(case['name'])}　/　制作笔记</small>{''.join(toc)}<a class="link" href="{back}">打开交互装配台 ↗</a></aside>
<article><div class="kicker">图文攻略　 /　 机械设计与数字验证</div><h1>{headline}</h1>{''.join(blocks)}</article></main>
<footer><div class="wrap"><a href="{back}">← 返回交互专题</a><a href="{BASE}">GitHub ↗</a></div></footer></body></html>'''
    if not path.exists() or path.read_text(encoding='utf8') != result:
        path.write_text(result,encoding='utf8')


MARKER = '.studio-build'
SIGNATURE = 'Generated by site/build.py\n'
PAGES = {'index.html', 'workflows.html', 'gallery.html', 'resources.html'}


def manifest():
    catalog = json.loads(source(ROOT, 'site/catalog.json').read_text(encoding='utf8'))
    workflows = {w['id'] for w in catalog['workflows']}
    pages = set(PAGES)
    publish = set()
    for case in catalog['cases']:
        page = relative(case['page'])
        if len(page.parts) != 1 or page.suffix != '.html' or page.name in pages:
            raise ValueError(f'Invalid or duplicate case page: {page}')
        if case['workflow'] not in workflows:
            raise ValueError(f"Unknown workflow for {case['id']}")
        pages.add(page.name)
        for entry in case['publish']:
            path = relative(entry)
            if len(path.parts) < 2 or path.parts[0] != 'examples':
                raise ValueError(f'Case assets must be inside examples/: {entry}')
            publish.add(path)
        relative(case['cover'])
        viewer = relative(case['viewer'].split('#', 1)[0])
        if viewer.suffix != '.html':
            raise ValueError(f'Invalid case viewer: {viewer}')

    # Check output paths before a generator can follow an existing symlink.
    for name in pages | {'site/catalog.js', 'examples/so101/process/index.html'}:
        source(ROOT, name)
    return catalog['cases'], pages, publish


def public_files(path):
    """Walk selected directories only. Never dereference a symlink while copying."""
    if path.is_symlink():
        raise ValueError(f'Symlink in publication tree: {path}')
    if path.name in {'.DS_Store', '__pycache__'} or path.suffix in {'.pyc', '.pyo'}:
        return
    rel = relative(path.relative_to(ROOT).as_posix())
    if path.is_dir():
        for child in sorted(path.iterdir()):
            yield from public_files(child)
    elif path.is_file():
        yield rel
    else:
        raise ValueError(f'Missing or invalid publication file: {rel}')


def package(stage, pages, publish):
    selected = {Path(page) for page in pages | {'LICENSE', 'NOTICE.md'}}
    selected.update(p.relative_to(ROOT) for p in (ROOT / 'site').iterdir()
                    if p.suffix in WEB_ASSETS)
    for entry in publish | {Path('LICENSES')}:
        selected.update(public_files(source(ROOT, entry)))
    for rel in sorted(selected):
        path = source(ROOT, rel)
        if not path.is_file():
            raise ValueError(f'Expected a regular file: {rel}')
        target = stage / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    (stage / MARKER).write_text(SIGNATURE, encoding='utf8')


def replace_site(stage, dest):
    marker = dest / MARKER
    if dest.is_symlink() or (dest.exists() and (
            marker.is_symlink() or not marker.is_file()
            or marker.read_text(encoding='utf8') != SIGNATURE)):
        raise ValueError('Refusing to replace unrelated _site')
    previous = stage.parent / 'previous'
    if dest.exists():
        dest.rename(previous)
    try:
        stage.rename(dest)
    except OSError:
        if previous.exists():
            previous.rename(dest)
        raise


def build(check=False, render_only=False):
    cases, pages, publish = manifest()
    from generate import generate
    generate()
    render(cases)
    if render_only:
        return
    with TemporaryDirectory(dir=ROOT, prefix='.studio-') as tmp:
        stage = Path(tmp) / 'public'
        stage.mkdir()
        package(stage, pages, publish)
        validate(stage, cases)
        if not check:
            replace_site(stage, ROOT / '_site')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--render-only', action='store_true', help='Regenerate source pages only')
    mode.add_argument('--check', action='store_true',
                      help='Regenerate and verify a temporary package without changing _site')
    build(**vars(parser.parse_args()))
