from pathlib import Path
import re,json
R=Path(__file__).resolve().parents[1];P=R/'docs/source/part-01-foundations/module-1.3.md'
src=(R/'reference/approved-lesson-transcription.md').read_text(encoding='utf-8')
visuals=json.loads((R/'reference/visual-fragments.json').read_text()); widgets=json.loads((R/'reference/widget-contents.json').read_text())
out=[];inside=False;seen_title=False;blocks=[]
for line in src.splitlines(keepends=True):
    if line.startswith('```'):inside=not inside;out.append(line);continue
    if not inside and re.fullmatch(r'\[\[(VIS|WIDGET):[a-z0-9-]+\]\]\n?',line):
        k,name=re.match(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]',line).groups();blocks.append({'kind':k,'name':name})
        if k=='VIS':
            body=visuals[name]
        else:
            ref=widgets[name];label=ref.get('title',ref.get('show',name))
            height={'ticket-budget':580,'score-audit':540,'lab-a':130,'lab-b':130,'lab-c':130,'lab-d':130,'quiz':1500}[name]
            from html import escape
            body=f'<iframe class="m13-frame" title="{escape(label,quote=True)}" src="../_static/interactive/module-1.3/{name}.html" height="{height}" loading="lazy"></iframe>'
        out.append(f'```{{raw}} html\n{body}\n```\n')
        continue
    if not inside:
        if line.startswith('# '):
            if seen_title:line='#'+line
            else:seen_title=True
        elif line.startswith('### Understanding how professional'):line='##'+line[3:]
        elif re.match(r'^#{2,3} ',line):line='#'+line
        # Translate display and inline math delimiters only, preserve exact formulas.
        line=re.sub(r'\\\[',lambda m:'$$',line);line=re.sub(r'\\\]',lambda m:'$$',line)
        line=re.sub(r'\\\(',lambda m:'$',line);line=re.sub(r'\\\)',lambda m:'$',line)
    out.append(line)
assert len(blocks)==40
assert len([b for b in blocks if b['kind']=='VIS'])==len(visuals)==33
assert len([b for b in blocks if b['kind']=='WIDGET'])==len(widgets)==7
P.write_text(''.join(out),encoding='utf-8')
(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2))
print('Assembled one Sphinx lesson with all',len(blocks),'inline placements in approved order.')
