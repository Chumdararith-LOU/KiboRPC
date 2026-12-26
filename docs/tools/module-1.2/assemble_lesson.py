"""Convert visible lesson transcription to MyST. No prose rewriting."""
from pathlib import Path
import json,re,html
root=Path(__file__).resolve().parents[1]
source=(root/'reference/chat-lesson-transcription.md').read_text()
visual=json.loads((root/'reference/visual-fragments.json').read_text())
out=root/'docs/source/part-01-foundations/module-1.2.md'
# MyST math delimiter conversion. The equations themselves remain unchanged.
s=re.sub(r'\\\[\s*([\s\S]*?)\s*\\\]',lambda m:'$$\n'+m.group(1)+'\n$$',source)
s=re.sub(r'\\\((.*?)\\\)',lambda m:'$'+m.group(1)+'$',s)
# Preserve heading text but demote repeated Chat section H1s beneath the lesson's main H1.
lines=s.splitlines(); first=False; fenced=False
for i,line in enumerate(lines):
    if line.startswith('```'):fenced=not fenced
    if not fenced and re.match(r'^#{1,5} ',line):
        if not first:first=True
        else:lines[i]='#'+line
s='\n'.join(lines)+'\n'
# Preserve all labels in HTML, use vanilla JavaScript standalone widgets.
heights={'grading-calculator':550,'hold-simulator':740,'mission-strategy':720,'lab-a':1000,'lv1-strategies':390,'checkpoint-quiz':2000}
static=root/'docs/source/_static/visuals/module-1.2'
static.mkdir(parents=True,exist_ok=True)
for name,body in visual.items():
    standalone=body.replace('../_static/images/','../../images/')
    (static/(name+'.html')).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(name)}</title><link rel="stylesheet" href="../../module-1.2.css"><style>body{{font:16px/1.5 system-ui,sans-serif;margin:12px;background:var(--m12-card,#fff);color:var(--m12-text,#20252c)}}</style></head><body>{standalone}</body></html>')
def replace(m):
    kind,name=m.groups()
    if kind=='VIS':
        return '```{raw} html\n'+visual[name]+'\n```'
    return f'```{{raw}} html\n<iframe class="m12-frame" src="../_static/interactive/module-1.2/{name}.html" title="{name.replace("-"," ")}" width="100%" height="{heights[name]}" style="border:0; width:100%;" loading="lazy"></iframe>\n```'
s=re.sub(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]',replace,s)
out.write_text(s)
print('Assembled',out,'with',len(visual),'static visual blocks and',len(heights),'interactive widgets')
