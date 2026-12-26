"""Build offline navigation, workflow guides, case pages and downloads."""
from html import escape as e
import json
from pathlib import Path
import re

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
SKILLS = ROOT / '.agents' / 'skills'
GIT = 'https://github.com/likeastaraugust-bit/mechanical-product-studio'
NAV = {'index.html':'首页', 'workflows.html':'工作流', 'gallery.html':'案例库', 'resources.html':'资源中心'}
COMMON = ['assets/' + f for f in ('three.txt','fflate.txt','vendor.min.js')] + [
    'references/review.md','scripts/flow.py','scripts/render.py','scripts/media.py'
] + ['scripts/dwg/' + f for f in (
    'ACadSharp.LICENSE.txt','CSUtilities.LICENSE.txt','Bridge.csproj',
    'Program.cs','adapter.py','bootstrap.py')]


def read(name):
    return (SITE / name).read_text(encoding='utf8')


def save(path, text):
    dest = ROOT / path
    if dest.is_symlink():
        raise ValueError(path)
    if not dest.exists() or dest.read_text(encoding='utf8') != text:
        dest.write_text(text, encoding='utf8')


def verify(data):
    files = json.loads(read('files.json'))
    for key in ('workflows', 'cases'):
        ids = [r['id'] for r in data[key]]
        if (not ids or len(ids) != len(set(ids)) or
                not all(re.fullmatch('[a-z][a-z0-9-]*', i) for i in ids)):
            raise ValueError(f'Invalid or duplicate {key} IDs')
    for w in data['workflows']:
        if not re.fullmatch('[a-z][a-z0-9-]*', w['skill']):
            raise ValueError(w['skill'])
        folder = SKILLS / w['skill']
        if f"name: {w['skill']}\n" not in (folder / 'SKILL.md').read_text(encoding='utf8'):
            raise ValueError(f"Incorrect Skill name in {folder}")
        rows = [[p,*info] for p,info in files.items() if (folder/p).is_file()]
        actual = {p.relative_to(folder).as_posix() for p in folder.rglob('*')
                  if p.is_file() and not any(x.startswith('.') or x in {
                      '__pycache__','bin','obj','node_modules'} for x in p.relative_to(folder).parts)}
        described = {row[0] for row in rows}
        if missing := actual - described:
            raise ValueError(f"Add file descriptions to site/files.json: {sorted(missing)}")
        w['files'] = rows
        if len(w['stages']) != 5 or len(rows) == 0:
            raise ValueError(w['id'])
        for stage in w['stages']:
            if len(stage) != 7 or not (ROOT / stage[5]).is_file():
                raise ValueError(stage)
    used = {r[0] for w in data['workflows'] for r in w['files']}
    if stale := set(files) - used:
        raise ValueError(f"Stale Skill file descriptions: {sorted(stale)}")
    a = SKILLS / 'mechanical-product-studio'
    b = SKILLS / 'dexterous-hand-studio'
    for p in COMMON:
        if (a/p).read_bytes() != (b/p).read_bytes():
            raise ValueError('Shared Skill files differ: '+p)
    if (b/'assets/right.json').read_bytes() != (ROOT/'examples/dh16/sample/right.json').read_bytes():
        raise ValueError('R1 reference parameter mismatch')
    for c in data['cases']:
        if not c['modes'] or c['modes'][0][1].split('#')[0] != c['viewer'].split('#')[0]:
            raise ValueError('Missing initial mode: '+c['id'])


def page(filename, title, content, active=None, attrs=''):
    nav = ''.join('<a href="{}"{}>{}</a>'.format(path,
        ' aria-current="page"' if path == (active or filename) else '',name)
        for path,name in NAV.items())
    save(filename, f'''<!doctype html>
<html lang="zh-Hans"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · Mechanical Product Studio</title>
<meta name="description" content="机器人设计工作流与项目级 Codex 技能。浏览机械臂和灵巧手的三维拆装、关节驱动、模型、图纸与核验记录。">
<link rel="icon" href="site/mark.svg"><link rel="stylesheet" href="site/design.css">
<script src="site/catalog.js" defer></script><script src="site/app.js" defer></script></head>
<body {attrs}>
<header><div class="wrap nav"><a class="brand" href="index.html"><img src="site/mark.svg" alt="" width="36" height="36">Mechanical Product Studio</a>
<nav aria-label="主导航">{nav}</nav><a class="git" href="{GIT}">GitHub ↗</a></div></header>
<main>{content}</main>
<footer><div class="wrap"><b>Mechanical Product Studio</b><div><a href="workflows.html">技能目录</a><a href="NOTICE.md">许可与来源</a><a href="{GIT}">GitHub ↗</a></div></div></footer>
</body></html>
''')


def cards(cases):
    return '<div class="cards">' + ''.join(f'''
<a class="case" href="{c['page']}" data-line="{c['workflow']}">
<div class="shot"><img loading="lazy" src="{c['cover']}" alt="{e(c['name'])}预览"><span aria-hidden="true">↗</span></div>
<div class="copy"><small>{e(c['version'])}</small><h3>{e(c['name'])}</h3><p>{e(c['summary'])}</p></div></a>'''
        for c in cases) + '</div>'


def overview(lines, cases):
    tiles = ''.join(f'''
<a class="route" href="workflows.html?line={w['id']}">
<div><small>{w['tag']}　/　{len(w['files'])} 个文件</small><span aria-hidden="true">↗</span></div>
<h3>{e(w['name'])}</h3><p>{e(w['summary'])}</p><b>{e(w['focus'])}</b>
<code>&#36;{w['skill']}</code></a>''' for w in lines)
    return f'''
<section class="hero"><div class="wrap intro">
<div><div class="kicker">CODEX SKILLS　 /　 机器人机械设计</div>
<h1>从产品资料到<br><span>可评审的工程样件</span></h1>
<p>先选一个功能总成，再用同一套零件数据生成模型、拆装动画与工程图。逐项核验后，由你决定是否批量制作。</p>
<div class="actions"><a class="btn" href="#workflow">了解工作流　↓</a><a class="btn alt" href="gallery.html">探索交互案例　→</a></div></div>
<figure><img fetchpriority="high" width="660" height="524" src="site/assembly.svg" alt="同一套法兰与紧固件生成装配模型、拆装动画和工程图"><figcaption>FIG. 01　 /　 法兰总成示意</figcaption></figure>
</div></section>
{read('use.html')}
<section class="band" id="workflow"><div class="wrap block">
<div class="kicker">01　 /　 WORKFLOWS</div><h2>按设计任务选技能</h2>
<p class="lead">各条工作流共用选品、建模、拆装、出图、评审五个步骤。选一条，查看每一步的输入、操作、产物和参与的文件。</p>
<div class="routes" id="structure">{tiles}</div>
<div class="next"><a href="workflows.html#workflow">逐步了解制作过程　→</a><a id="downloads" href="resources.html">使用说明与下载　→</a></div>
</div></section>
<section class="wrap block" id="studio">
<div class="kicker">02　 /　 CASES</div><div class="head"><h2>在样件上看设计结果</h2><a class="link" href="gallery.html">全部案例　→</a></div>
{cards(cases[:3])}</section>'''


def selector(lines, all_label=''):
    options = ([('all',all_label)] if all_label else []) + [(w['id'],w['name']) for w in lines]
    return '<div class="filters" aria-label="选择工作流">' + ''.join(
        f'<button data-select="{key}" aria-pressed="false">{e(label)}</button>'
        for key,label in options) + '</div>'


def workflows(lines):
    return f'''
<section class="wrap sub">
<div class="kicker">WORKFLOWS　 /　 工作流</div>
<h1>一个样件，五个步骤</h1>
{selector(lines)}
<p class="lead" id="line-summary"></p><div class="refs" id="line-links"></div></section>
<section class="band" id="structure"><div class="wrap block">
<div class="kicker">01　 /　 SKILL FILES</div><h2 id="line-title">技能目录</h2>
<p class="lead">展开文件夹，点击文件查看用途。选择高亮步骤，可直接跳到对应的输入和产物。</p>
{read('explorer.html')}'''


def gallery(lines, cases):
    return f'''
<section class="wrap sub"><div class="kicker">CASE LIBRARY　 /　 案例库</div>
<h1>交互样件与拆装演示</h1>
<p class="lead">按工作流筛选。进入样件可操作三维模型、观看演示，或打开同一版本的图纸与核验记录。</p>
{selector(lines,'全部案例')}{cards(cases)}
<div class="next"><a href="workflows.html">了解各步怎样做　→</a><a href="resources.html#downloads">浏览所有下载　→</a></div></section>'''


def links(entries, download=False):
    output = ''
    for label, url, info in entries:
        dl = ' download' if download and url.lower().endswith((
            '.mp4','.zip','.csv','.step','.fcstd','.dxf')) else ''
        output += f'<a href="{e(url)}"{dl}>{e(label)}<span>{e(info)}</span></a>\n'
    return output


def demo(c):
    buttons = ''.join(f'<button data-mode="{e(url)}" aria-pressed="false">{e(name)}</button>'
                      for name,url,_ in c['modes'])
    return f'''
<section class="wrap sub bench" id="studio">
<div class="kicker"><a href="gallery.html?line={c['workflow']}">← 案例库</a>　 /　 {e(c['version'])}</div>
<div class="head"><h1>{e(c['name'])}</h1><a class="link" href="resources.html#{c['id']}">模型、图纸与核验　↗</a></div>
<div id="player">
<div class="controls"><div id="modes" aria-label="工作台视图">{buttons}</div>
<div><button id="full">全屏 ⛶</button><a id="open" href="{e(c['viewer'])}" target="_blank" rel="noopener">独立打开 ↗</a></div></div>
<div id="frame"><button id="load"><img src="{c['cover']}" alt="{e(c['name'])}预览"><span class="btn">载入 3D 工作台　→</span></button></div>
</div>
<p id="tip" aria-live="polite">{e(c['modes'][0][2])}</p>
<p class="hint">{e(c['note'])} 交互需要 WebGL 2，也可以<a class="link" href="#film">直接观看视频</a>。</p>
</section>
<section class="band" id="film"><div class="wrap block">
<div class="kicker">DEMO　 /　 {e(c['version'])}</div>
<h2>演示与设计记录</h2>
<div class="viewer"><video controls playsinline preload="none" poster="{c['cover']}" src="{c['video']}" aria-label="{e(c['name'])}演示"></video>
<div>{links(c['links'])}</div></div>
<div class="next"><a href="workflows.html?line={c['workflow']}#workflow">回看这条工作流　→</a><a href="resources.html#{c['id']}">下载本例资料　→</a></div>
</div></section>'''


def resources(lines, cases):
    prompts = ''
    for w in lines:
        path = f".agents/skills/{w['skill']}"
        prompts += f'''
<div class="prompt" id="use-{w['id']}"><div><span>{e(w['name'])}</span><button class="copy-btn">复制指令</button></div>
<code>&#36;{w['skill']} {e(w['prompt'])}<br><br>等我勾选交付项后，先做一套完整的功能总成，附独立评审记录。等我看过样件并明确批准后再制作整批。</code>
<div class="prompt-links"><a href="{GIT}/tree/main/{path}">GitHub 源码 ↗</a><a href="{GIT}/blob/main/{path}/references/run.md">环境与运行 ↗</a><a href="{GIT}/blob/main/{path}/references/review.md">评审规则 ↗</a></div></div>'''
    jumps = ''.join(f'<a href="#{c["id"]}">{e(c["name"])} ↓</a>' for c in cases)
    shelves = ''
    for c in cases:
        groups = ''.join(f'<div><h3>{e(k)}</h3>{links(rows,True)}</div>'
                         for k,rows in c['groups'].items())
        guides = ''.join(f'<a href="{g["page"]}">{e(g["title"])} ↗</a>' for g in c.get('guides',[]))
        shelves += f'''
<section class="download" id="{c['id']}"><div class="kicker">{e(c['version'])}</div>
<div class="head"><h2>{e(c['name'])}</h2><a class="link" href="{c['page']}">打开工作台　→</a></div>
<p class="lead">{e(c['note'])}</p>
<div class="refs">{guides}</div><div class="shelf">{groups}</div><div class="next"><a href="workflows.html?line={c['workflow']}">查看工作流 →</a><a href="#downloads">返回资料索引 ↑</a></div></section>'''
    return f'''
<section class="wrap sub"><div class="kicker">RESOURCES　 /　 资源中心</div>
<div class="head"><h1>在项目中使用技能</h1><a class="link" href="#downloads">直接下载案例资料　↓</a></div>
<p class="lead">从 <a class="link" href="{GIT}">GitHub 仓库 ↗</a> 获取项目，保留隐藏目录 <code>.agents/</code>，用 Codex 打开项目根目录。准备好产品名录、版本信息、CAD 或手册，选择对应指令。</p>
<div class="start">{prompts}</div>
<p class="hint">按交付格式准备 Python 3.12、FreeCAD、浏览器、FFmpeg 等工具。内置 DWG 转换工具面向 Apple Silicon Mac，其他平台需另行验证。</p></section>
<section class="band" id="downloads"><div class="wrap block">
<div class="kicker">DOWNLOADS　 /　 资料索引</div><h2>模型、图集与核验记录</h2>
<p>按样件与版本取用。所有案例用于数字评审，尚未经过实物验证和生产放行。</p>
<div class="refs">{jumps}</div>
{shelves}</div></section>'''


def generate():
    data = json.loads(read('catalog.json'))
    verify(data)
    lines, cases = data['workflows'], data['cases']
    # Keep the file:// version usable without fetch, a local server or a JS bundler.
    save('site/catalog.js', '// Generated from catalog.json and files.json\nwindow.MPS = '
         + json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    page('index.html','机器人设计技能',overview(lines,cases),attrs='data-home')
    page('workflows.html','工作流',workflows(lines))
    page('gallery.html','案例库',gallery(lines,cases))
    page('resources.html','资源中心',resources(lines,cases))
    for c in cases:
        page(c['page'],c['name'],demo(c),'gallery.html',f'data-case="{c["id"]}"')
