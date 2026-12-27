"""Swap [[VIS:x]] and [[WIDGET:x]] placeholders in the teaching master for HTML."""
from pathlib import Path
from html import unescape
import json, re

R = Path(__file__).resolve().parents[1]; S = R / 'docs/source'
V = S / '_static/visuals/module-6.2'
A = S / 'part-06-flight-control/module-6.2.md'
# Starting heights only; each widget resizes its own frame once loaded.
HEIGHTS = {'spring-damper': 860, 'one-tick': 860, 'map-follow': 700, 'bucket': 720,
           'knock-back': 860, 'orbit': 820, 'labs': 900, 'checkpoint-quiz': 2000}

def main():
    A.parent.mkdir(parents=True, exist_ok=True)
    out, blocks = [], []
    for line in (R / 'reference/teaching-lesson.md').read_text().splitlines(keepends=True):
        m = re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?', line)
        if not m:
            out.append(line); continue
        kind, name = m.groups()
        if kind == 'VIS':
            body = (V / f'{name}.html').read_text().rstrip('\n')
            blocks.append({'kind': 'visual', 'name': name, 'local_asset': f'../_static/visuals/module-6.2/{name}.html'})
        else:
            src = f'../_static/interactive/module-6.2/{name}.html'
            title = unescape(re.search(r'<title>(.*?)</title>', (A.parent / src).read_text())[1])
            body = f'<iframe class="m62-frame" title="{title}" src="{src}" height="{HEIGHTS[name]}" loading="lazy"></iframe>'
            blocks.append({'kind': 'widget', 'name': name, 'local_asset': src})
        out.append(f'```{{raw}} html\n{body}\n```\n')
    A.write_text(''.join(out))
    (R / 'reference/placement-manifest.json').write_text(json.dumps(blocks, indent=2) + '\n')
    print('Assembled', len(blocks), 'placements.')

if __name__ == '__main__':
    main()
