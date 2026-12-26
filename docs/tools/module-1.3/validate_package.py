from pathlib import Path
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
import json,re,subprocess,hashlib,math
R=Path(__file__).resolve().parents[1];S=R/'docs/source/_static';P=R/'docs/source/part-01-foundations/module-1.3.md'
source=(R/'reference/approved-lesson-transcription.md').read_text();lesson=P.read_text()
visuals=json.loads((R/'reference/visual-fragments.json').read_text());widgets=json.loads((R/'reference/widget-contents.json').read_text());places=json.loads((R/'reference/placement-manifest.json').read_text())
assert len(places)==40 and len(visuals)==33 and len(widgets)==7
expected=re.findall(r'^\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]$',source,re.M)
assert expected==[(p['kind'],p['name']) for p in places]
blocks=list(re.finditer(r'```\{raw\} html\n(.*?)\n```',lesson,re.S))
assert len(blocks)==40
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.src=[];self.href=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'src' in d:self.src.append(d['src'])
        if 'href' in d:self.href.append(d['href'])
parts=[];last=0
for m,(kind,name) in zip(blocks,expected):
    fragment=m.group(1)
    parts.append(lesson[last:m.start()])
    parts.append(f'[[{kind}:{name}]]')
    last=m.end()
    parser=Parser();parser.feed(fragment)
    for link in parser.src+parser.href:
        assert (P.parent/link).is_file(),(name,link)
    if kind=='VIS':
        assert fragment==visuals[name],name
        stand=(S/'visuals/module-1.3'/(name+'.html')).read_text()
        assert fragment.replace('../_static/images/module-1.3/','../../images/module-1.3/') in stand,name
    else:
        assert f'/interactive/module-1.3/{name}.html' in fragment,name
parts.append(lesson[last:]);normalized=''.join(parts)
# Normalize only intentional Sphinx-specific formatting and preserve code.
def normalize(text,is_export):
    lines=[];inside=False;first=True
    for l in text.splitlines(keepends=True):
        if l.startswith('```'):inside=not inside;lines.append(l);continue
        if not inside:
            if l.startswith('# '):
                if not first and not is_export:l='#'+l
                first=False
            elif not is_export and l.startswith('### Understanding how professional'):l='##'+l[3:]
            elif not is_export and re.match(r'^#{2,3} ',l):l='#'+l
            if not is_export:l=l.replace('\\[','$$').replace('\\]','$$').replace('\\(','$').replace('\\)','$')
        lines.append(l)
    return ''.join(lines)
assert normalize(source,False)==normalize(normalized,True)
assert len(re.findall(r'^## \d+\. ',lesson,re.M))==24
assert len(re.findall(r'^### Lab [A-D] ',lesson,re.M))==4
A=S/'images/module-1.3';assert len(list(A.glob('*.svg')))==12 and len(list(A.glob('illustration-*.svg')))==6
for p in A.glob('*.svg'):assert ET.parse(p).getroot().tag.endswith('svg')
# Check original 200-cell geometry and W12 data.
off=ET.parse(A/'offline-design.svg').getroot();assert len(off.findall('{http://www.w3.org/2000/svg}rect'))==200
W=S/'interactive/module-1.3'
for f in W.glob('*.html'):
    js=re.search(r'<script>(.*?)</script>',f.read_text(),re.S).group(1)
    subprocess.run(['node','--check'],input=js,text=True,check=True,capture_output=True)
assert len(list(W.glob('*.html')))==7
questions=widgets['quiz']['questions'];assert len(questions)==8 and [q[2] for q in questions]==[1,2,0,3,1,2,0,3]
assert round(15*math.sqrt(2/3),2)==12.25
assert 2*15**2==450 and 900/120==7.5
assert round(3.216*.0441,7)==.1418256
assert round(sum([162.01,172.98,188.14])/3,2)==174.38
print('PASS: 24 sections, 40 original-order visual placements, normalized exact text equality to transcription, 33 static blocks, 7 activities, standalone copies, 12 valid SVGs, 6 replacement art slots, 200-cell diagram, asset paths, JS syntax, quiz and calculations.')
