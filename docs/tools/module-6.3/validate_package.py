"""Structural checks for the Module 6.3 package. Standard library only."""
from pathlib import Path
import hashlib, json, re, xml.etree.ElementTree as ET

R = Path(__file__).resolve().parents[1]; S = R / 'docs/source'
P = S / 'part-06-flight-control/module-6.3.md'
page = P.read_text(); master = (R / 'reference/teaching-lesson.md').read_text()
manifest = json.loads((R / 'reference/placement-manifest.json').read_text())

sections = re.findall(r'^## (\d+)\.', page, re.M)
assert sections == [str(i) for i in range(1, 16)], sections
fragments = re.findall(r'```\{raw\} html\n(.*?)\n```\n', page, re.S)
assert len(fragments) == len(manifest)
restored = page
for fragment, item in zip(fragments, manifest):
    assert (P.parent / item['local_asset']).is_file(), item
    kind = 'VIS' if item['kind'] == 'visual' else 'WIDGET'
    restored = restored.replace('```{raw} html\n' + fragment + '\n```\n', f'[[{kind}:{item["name"]}]]\n', 1)
assert restored == master, 'Assembled lesson differs from the teaching master'
assert page.count('$$') % 2 == 0

D = S / '_static/images/module-6.3'
used = set()
for src in re.findall(r'<img [^>]*src="([^"]+)"', page):
    assert (P.parent / src).is_file(), src
    used.add(Path(src).name)
svgs = sorted(D.glob('*.svg'))
for p in svgs:
    root = ET.parse(p).getroot()
    assert root.find('{http://www.w3.org/2000/svg}title') is not None, p
    assert int(root.get('width')) <= 340, p
    sizes = [float(x) for x in re.findall(r'font-size="([\d.]+)"', p.read_text())]
    assert not sizes or (min(sizes) >= 9 and max(sizes) <= 13), (p, sizes)
    assert p.name in used, f'unused figure {p.name}'
assert all(len(a) > 40 for a in re.findall(r'<img [^>]*alt="([^"]*)"', page)), 'alt text too short'
photos = D / 'photos'
credits = (photos / 'credits.html').read_text()
for p in photos.glob('*.jpg'):
    assert f'photos/{p.name}' in page and p.name in credits, f'photo not shown or not credited: {p.name}'
widgets = sorted((S / '_static/interactive/module-6.3').glob('*.html'))
for p in widgets:
    h = p.read_text()
    assert h.startswith('<!doctype html>') and not re.search(r'<script[^>]*\bsrc=|<link ', h), p
original = (R / 'reference/original-module-6.3.txt').read_bytes()
assert hashlib.sha256(original).hexdigest() == 'b0330f0500392b534a6a5b5946d5feda543bfadcb1a64ba196f4e7e8c37efedb'
print(f'PASS: 15 sections, {len(manifest)} placements, {len(svgs)} SVGs, {len(widgets)} widgets, '
      'master restored, original notes unchanged.')
