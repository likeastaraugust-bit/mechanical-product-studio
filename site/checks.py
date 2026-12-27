"""Verify only the files that will actually be served by the static host."""
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import stat
from urllib.parse import parse_qs, unquote, urlsplit
from zipfile import ZipFile


WEB_ASSETS = {'.css', '.js', '.svg', '.jpg', '.png', '.webp', '.woff2'}
LOCAL_PATH = re.compile(
    r'file:/|/(?:Users|Volumes|private|home|tmp|var|root|mnt|opt|etc|usr|srv|Library|Applications)/'
    r'|\b[A-Z]:[\\/]', re.I
)
CSS_URL = re.compile(r'''(?:url\(\s*|@import\s+)(?:"([^"]+)"|'([^']+)'|([^\s)]+))''', re.I)
ARM = Path('examples/so101/results/arm')
ATLAS = Path('examples/so101/results/industrial/离线看图.html')
J1 = Path('examples/dh16/j1/index.html')


def relative(name):
    """A plain, repository-relative path. Catalog entries are paths, not URLs."""
    if (not isinstance(name, str) or not name or any(c in name for c in '\\:?#%\0')
            or any(not part or part.startswith('.') or part.casefold() in {
                'runs', 'work', 'private', '__pycache__', 'node_modules'
            } for part in name.split('/'))):
        raise ValueError(f'Unsafe publication path: {name!r}')
    return Path(name)


def source(root, path):
    """Check every component before reading or writing through it."""
    current = root
    for part in relative(str(path)).parts:
        current /= part
        if current.is_symlink():
            raise ValueError(f'Symlink in publication path: {current}')
    return current


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = set()
        self.links = []
        self.in_style = False

    def css(self, text):
        for match in CSS_URL.finditer(text):
            self.links.append(next(s for s in match.groups() if s))

    def handle_starttag(self, tag, attrs):
        if tag == 'base':
            raise ValueError('Use relative links without <base>')
        if tag == 'meta':
            meta = dict(attrs)
            if (meta.get('http-equiv') or '').lower() == 'refresh':
                _, sep, url = (meta.get('content') or '').partition(';')
                if sep:
                    self.links.append(re.sub(r'^\s*url\s*=\s*', '', url, flags=re.I).strip("'\""))
        self.in_style = tag == 'style'
        for key, value in attrs:
            if not value:
                continue
            if key == 'id' or (tag == 'a' and key == 'name'):
                self.anchors.add(value)
            elif key in ('src', 'href', 'poster', 'action', 'formaction', 'xlink:href') or (
                    tag == 'object' and key == 'data'):
                self.links.append(value)
            elif key in ('srcset', 'imagesrcset'):
                self.links.extend(re.findall(r'(?:^|,\s*)\s*([^\s,]+)', value))
            elif key == 'style':
                self.css(value)

    def handle_endtag(self, tag):
        if tag == 'style':
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            self.css(data)


def arm_route(target, fragment):
    """SO-101 stores its 3D view in the hash rather than a DOM id."""
    if target.parent != ARM or target.name not in {'index.html', 'SO101-3D自动演示.html'}:
        return False
    params = parse_qs(fragment, keep_blank_values=True, strict_parsing=True)
    return params.get('view', [''])[0] in {'overview', 'steps', 'explode', 'motion', 'draw'}


def check_link(page, url, files, anchors):
    link = urlsplit(url.strip())
    if link.scheme in {'http', 'https', 'data', 'blob', 'mailto', 'tel'}:
        return
    path = unquote(link.path)
    if link.scheme or link.netloc or path.startswith('/') or '\\' in path or '\0' in path:
        raise ValueError(f'Expected a relative URL in {page}: {url!r}')
    target = page
    if path:
        target = page.parent
        for part in path.split('/'):
            if part == '..':
                if not target.parts:
                    raise ValueError(f'Link escapes site in {page}: {url!r}')
                target = target.parent
            elif part not in ('', '.'):
                target /= part
        if path.endswith('/') or path in ('.', '..'):
            target /= 'index.html'
    if target not in files:
        raise ValueError(f'Missing link target in {page}: {url!r}')
    fragment = unquote(link.fragment)
    if (fragment and target in anchors and fragment not in anchors[target]
            and not arm_route(target, fragment)):
        raise ValueError(f'Missing fragment in {page}: {url!r}')


def check_archive(path):
    with ZipFile(path) as archive:
        for member in archive.infolist():
            relative(member.filename.rstrip('/'))
            if stat.S_ISLNK(member.external_attr >> 16):
                raise ValueError(f'Symlink inside {path}: {member.filename}')
        bad = archive.testzip()
        if bad is not None:
            raise ValueError(f'ZIP integrity check failed: {path} / {bad}')


def validate(base, cases):
    files = set()
    size = 0
    for item in base.rglob('*'):
        if item.is_symlink():
            raise ValueError(f'Symlink in artifact: {item}')
        if item.is_dir():
            continue
        length = item.stat().st_size
        if not item.is_file() or length >= 100 * 1024**2:
            raise ValueError(f'Invalid or oversized file: {item}')
        files.add(item.relative_to(base))
        size += length
    if size >= 1_000_000_000:
        raise ValueError(f'Artifact too large: {size:,} bytes')

    links = []
    anchors = {}
    for rel in sorted(files):
        path = base / rel
        if rel.name == 'drawing.json':
            for name, expected in json.loads(path.read_text(encoding='utf8'))['files'].items():
                item = rel.parent / relative(name)
                if (item.parent != rel.parent or item not in files
                        or sha256((base / item).read_bytes()).hexdigest() != expected):
                    raise ValueError(f'Drawing checksum failed: {item}')
        ext = rel.suffix.lower()
        if rel.name.endswith('.zip.sha256'):
            archive = rel.with_suffix('')
            if (archive not in files or path.read_text().split() !=
                    [sha256((base/archive).read_bytes()).hexdigest(), archive.name]):
                raise ValueError(f'Archive checksum mismatch: {rel}')
        if ext == '.zip':
            check_archive(path)
        if ext not in {'.html', '.htm', '.css', '.js', '.svg'}:
            continue
        text = path.read_text(encoding='utf8')
        if LOCAL_PATH.search(text):
            raise ValueError(f'Local filesystem path in {rel}')
        parser = Links()
        if ext == '.css':
            parser.css(text)
        elif ext in {'.html', '.htm', '.svg'}:
            parser.feed(text)
            parser.close()
            if rel == ATLAS:
                # The atlas navigates to sheet IDs in its embedded JSON.
                parser.anchors.update(re.findall(r'"id":"([^"]+)","n":', text))
            elif rel.as_posix() == 'examples/rp1/body/web/index.html':
                parser.anchors.update({'pose','explode','walk','work','tour'})
            elif rel == J1:
                parser.anchors.update({'hand', 'section', 'gear', 'explode', 'install'})
            anchors[rel] = parser.anchors
        links.extend((rel, value) for value in parser.links)

    reviewed = 0
    for case in cases:
        for record in case.get('reviews', []):
            report = relative(record['report'])
            if report not in files:
                raise ValueError(f"Unpublished review: {report}")
            expected = json.loads((base/report).read_text(encoding='utf8'))[record.get('field','sha256')]
            if len(expected) != record['count']:
                raise ValueError(f"Review scope changed: {report}")
            if "approval" in record:
                review = json.loads((base/relative(record["approval"])).read_text(encoding="utf8"))
                snapshot = json.loads((base/relative(record["seal"])).read_text(encoding="utf8"))
                digest = snapshot.pop("digest")
                if (review["verdict"] != "PASS" or review["blockers"] or not review["evidence"]
                        or review["maker"] == review["reviewer"] or review["digest"] != digest
                        or sha256(json.dumps(snapshot, sort_keys=True).encode()).hexdigest() != digest
                        or snapshot["files"] != {**expected, report.name: sha256((base/report).read_bytes()).hexdigest()}
                        or set(review["scores"]) != set(expected)
                        or not all(90 <= n <= 100 for n in review["scores"].values())):
                    raise ValueError(f"Stale review: {report}")
            for name,digest in expected.items():
                asset = relative(record['base']) / relative(name)
                if asset not in files or sha256((base/asset).read_bytes()).hexdigest()!=digest:
                    raise ValueError(f"Review mismatch: {asset}")
                reviewed += 1
        page = Path(case['page'])
        links.extend((page, url) for _,url,_ in case['modes'])
        links.extend([(page, case['viewer']), (page, case['cover'])])
    catalog = json.loads((base/'site/catalog.js').read_text(encoding='utf8').split('window.MPS = ',1)[1])
    for flow in catalog['workflows']:
        links.extend((Path('workflows.html'),step[5]) for step in flow['stages'])
    for page, url in links:
        check_link(page, url, files, anchors)
    print(f'{len(files)} files / {size:,} bytes • {len(links)} links, {reviewed} reviewed files, drawing hashes and ZIP integrity OK')
