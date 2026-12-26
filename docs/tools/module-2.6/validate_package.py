from pathlib import Path
import hashlib,re,json,xml.etree.ElementTree as ET,subprocess,tempfile,html
R=Path(__file__).resolve().parents[1]; S=R/'docs/source'
P=S/'part-02-robot-physics/module-2.6.md'
page=P.read_text();source=(R/'reference/teaching-lesson.md').read_text()
assert len(re.findall(r'^## \d+\.',page,re.M))==32
assert page.count('<figure class="m26-figure')==42
assert page.count('<iframe class="m26-frame"')==16
assert not list(S.rglob('*visual-companion.md'))
manifest=json.loads((R/'reference/placement-manifest.json').read_text())
assert len(manifest)==58 and sum(x.get('photo',False) for x in manifest)==4
matches=re.findall(r'```\{raw\} html\n(.*?)\n```\n',page,re.S)
assert len(matches)==58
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
D=S/'_static/images/module-2.6'
svgs=list(D.glob('*.svg')); assert len(svgs)==38
for p in svgs: ET.parse(p)
jpgs=list((D/'photos').glob('*.jpg')); assert len(jpgs)==4
for p in jpgs:
 data=p.read_bytes();assert data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9'
 try:
  from PIL import Image
  with Image.open(p) as im:im.verify()
 except ImportError: pass
widgets=list((S/'_static/interactive/module-2.6').glob('*.html'));assert len(widgets)==16
for p in widgets:
 h=p.read_text();assert '<!doctype html>' in h.lower()
 assert not re.search(r'<script[^>]*\bsrc=',h)
 js=re.search(r'<script>(.*?)</script>',h,re.S)[1]
 with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as f:
  f.write(js);f.flush();subprocess.run(['node','--check',f.name],check=True)
assert hashlib.sha256((R/'reference/original-module-2.6.md').read_bytes()).hexdigest()=='5b9411b18e8b07f93d15235eaceac2feb57e3aa8363677a291f70706ca0502d4'
print('PASS: 32 teaching sections, exact authored text, 58 inline placements, 38 valid SVGs, 4 real JPEG files, 16 syntax-checked widgets, source checksum, local references.')
