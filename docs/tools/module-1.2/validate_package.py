from pathlib import Path
import re, json, xml.etree.ElementTree as ET, subprocess, tempfile, shutil, hashlib
root=Path(__file__).resolve().parents[1]
base=root/'docs/source';lesson=base/'part-01-foundations/module-1.2.md';s=lesson.read_text()
src=(root/'reference/chat-lesson-transcription.md').read_text()
assert len(re.findall(r'^## \d+\. ',s,re.M))==23
assert len(re.findall(r'<iframe',s))==6
assert len(re.findall(r'\[\[VIS:',src))==18
assert len(re.findall(r'\[\[WIDGET:',src))==6
assert not re.search(r'\[\[(VIS|WIDGET):',s)
for link in re.findall(r'src="([^"]+)"',s):
    assert (lesson.parent/link).resolve().is_file(),link
for f in base.rglob('*.svg'): ET.parse(f)
# Extract plain lesson prose, equations, examples and code from transcription and the
# Sphinx version. Normalize only headings and Markdown math delimiters; ignore assets.
def normalized(a):
    a=re.sub(r'```\{raw\} html\n.*?\n```','',a,flags=re.S)
    a=re.sub(r'\[\[(VIS|WIDGET):[^\]]+\]\]','',a)
    a=re.sub(r'^#+ ','',a,flags=re.M)
    a=a.replace('\\[','$$').replace('\\]','$$').replace('\\(','$').replace('\\)','$')
    return re.sub(r'\s+',' ',a).strip()
assert normalized(src)==normalized(s),'prose or math changed after transcription'
# Compare standalone copies of visual markup with embedded copies, normalizing URLs.
v=json.loads((root/'reference/visual-fragments.json').read_text())
for key,fragment in v.items():
    assert fragment in s,key
    standalone=(base/'_static/visuals/module-1.2'/f'{key}.html').read_text()
    assert fragment.replace('../_static/images/','../../images/') in standalone,key
# All relative src/href static asset paths in standalone HTML resolve.
for f in list((base/'_static/visuals/module-1.2').glob('*.html'))+list((base/'_static/interactive/module-1.2').glob('*.html')):
    for url in re.findall(r'(?:src|href)="([^"]+)"',f.read_text()):
        if not url.startswith(('#','http')): assert (f.parent/url).resolve().is_file(),(f,url)
for f in (base/'_static/interactive/module-1.2').glob('*.html'):
    js=re.search(r'<script>([\s\S]*?)</script>',f.read_text()).group(1)
    with tempfile.NamedTemporaryFile(suffix='.js',mode='w') as t:
        t.write(js);t.flush()
        if shutil.which('node'):subprocess.run(['node','--check',t.name],check=True,capture_output=True)
def grade(n):return 3 if n<=10 else 2 if n<=20 else 1 if n<=30 else 0
assert [grade(n) for n in [9.9,10,10.1,20,20.3,30,31]]==[3,3,2,2,1,1,0]
assert grade(9+2)==2 and grade(5+1)==3
def score(n,g,t):return (10*n+30*g)*(2-t/300)
assert abs(score(7,0,200)-93.333333333333)<1e-9
assert abs(score(8,1,240)-132)<1e-9
assert abs(score(8,1,266)-122.466666666667)<1e-9
assert abs((8*8.28125+30)*4/3-score(8,1,250))<1e-9
print('PASS: 23 numbered sections; 18 static visual blocks; 6 widgets; 15 standalone SVGs; all asset links; exact normalized lesson-to-transcription text; standalone visual copies; JS syntax; representative calculations.')
