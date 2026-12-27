"""Structural checks for the Module 6.1 package. Standard library only (Pillow optional)."""
from pathlib import Path
import hashlib, html, json, re, subprocess, tempfile, xml.etree.ElementTree as ET

R = Path(__file__).resolve().parents[1]; S = R / 'docs/source'
P = S / 'part-06-flight-control/module-6.1.md'
page = P.read_text(); master = (R / 'reference/teaching-lesson.md').read_text()
manifest = json.loads((R / 'reference/placement-manifest.json').read_text())
sections = re.findall(r'^## (\d+)\.', page, re.M)
assert sections == [str(i) for i in range(1, 17)], sections
assert re.findall(r'\*\*Correction (C\d+)\.', page) == [f'C{i}' for i in range(1, 13)]
matches = re.findall(r'```\{raw\} html\n(.*?)\n```\n', page, re.S)
assert len(matches) == len(manifest)
restored = page
for fragment, m in zip(matches, manifest):
    assert m['local_asset'] in fragment and (P.parent / m['local_asset']).is_file(), m
    kind = 'VIS' if m['kind'] == 'visual' else 'WIDGET'
    restored = restored.replace('```{raw} html\n' + fragment + '\n```\n', f'[[{kind}:{m["name"]}]]\n', 1)
assert restored == master, 'Assembled lesson differs from the teaching master'
assert page.count('$$') % 2 == 0
D = S / '_static/images/module-6.1'
svgs = sorted(D.glob('*.svg'))
for p in svgs:
    root = ET.parse(p).getroot()
    assert root.find('{http://www.w3.org/2000/svg}title') is not None, p
    assert int(root.get('width')) <= 600, p
    assert min(float(x) for x in re.findall(r'font-size="([\d.]+)"', p.read_text())) >= 15, p
    assert p.stem in {m['name'] for m in manifest}, f'unused figure {p.name}'
jpgs = list((D / 'photos').glob('*.jpg'))
for p in jpgs:
    data = p.read_bytes(); assert data[:2] == b'\xff\xd8' and data[-2:] == b'\xff\xd9', p
widgets = list((S / '_static/interactive/module-6.1').glob('*.html'))
for p in widgets:
    h = p.read_text(); assert '<!doctype html>' in h.lower() and not re.search(r'<script[^>]*\bsrc=', h), p
    with tempfile.NamedTemporaryFile(suffix='.js', mode='w') as f:
        f.write(re.search(r'<script>(.*?)</script>', h, re.S)[1]); f.flush()
        subprocess.run(['node', '--check', f.name], check=True)
original = (R / 'reference/original-module-6.1.txt').read_bytes()
assert hashlib.sha256(original).hexdigest() == '5cf7a9d1983ed5b55d1e55107feaaa120456e2ced1fa4fc81d3299008a0b4639'
print(f'PASS: 16 sections, 12 corrections, {len(manifest)} placements, {len(svgs)} SVGs, {len(jpgs)} photos, '
      f'{len(widgets)} widgets, master restored, original checksum.')
