from pathlib import Path
import hashlib,re,json,xml.etree.ElementTree as ET,subprocess,tempfile,html
R=Path(__file__).resolve().parents[1]; S=R/'docs/source'
P=S/'part-05-planning-and-motion/module-5.3.md'
page=P.read_text();source=(R/'reference/teaching-lesson.md').read_text()
assert len(re.findall(r'^## \d+\.',page,re.M))==25
assert page.count('<figure class="m53-figure')==59
assert page.count('<iframe class="m53-frame"')==23
assert not list(S.rglob('*visual-companion.md'))
manifest=json.loads((R/'reference/placement-manifest.json').read_text())
assert len(manifest)==82 and sum(x.get('photo',False) for x in manifest)==7
matches=re.findall(r'```\{raw\} html\n(.*?)\n```\n',page,re.S)
assert len(matches)==82
restored=page
for fragment,m in zip(matches,manifest):
 assert m['local_asset'] in fragment
 asset=(P.parent/m['local_asset']).resolve()
 assert asset.is_file(),asset
 kind='VIS' if m['kind']=='visual' else 'WIDGET'
 restored=restored.replace('```{raw} html\n'+fragment+'\n```\n',f'[[{kind}:{m["name"]}]]\n',1)
assert restored==source,'Authored teaching text differs from assembled lesson'
assert not re.search(r'\[\[(VIS|WIDGET):',page)
assert page.count('$$')%2==0
for m in re.finditer(r'<(?:img|iframe)[^>]*?\bsrc="([^"]+)"',page):
 assert (P.parent/html.unescape(m[1])).is_file(),m[1]
D=S/'_static/images/module-5.3'
svgs=list(D.glob('*.svg')); assert len(svgs)==52
for p in svgs: ET.parse(p)
jpgs=list((D/'photos').glob('*.jpg')); assert len(jpgs)==7
for p in jpgs:
 data=p.read_bytes();assert data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9'
 try:
  from PIL import Image
  with Image.open(p) as im:im.verify()
 except ImportError: pass
widgets=list((S/'_static/interactive/module-5.3').glob('*.html'));assert len(widgets)==23
for p in widgets:
 h=p.read_text();assert '<!doctype html>' in h.lower()
 ids=re.findall(r'\bid="([^"]+)"',h);assert len(set(ids))==len(ids),(p,'duplicate ids')
 assert not re.search(r'<script[^>]*\bsrc=',h)
 js=re.search(r'<script>(.*?)</script>',h,re.S)[1]
 with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as f:
  f.write(js);f.flush();subprocess.run(['node','--check',f.name],check=True)
assert hashlib.sha256((R/'reference/original-module-5.3.txt').read_bytes()).hexdigest()=='1939aa41a098067f0728538fdc22eae348060c5c68728746d8d73857e9c7d518'
print('PASS: 25 numbered sections, exact authored text, 82 inline placements, 52 valid SVGs, 7 real JPEG files, 23 syntax-checked widgets, source checksum, local references.')
