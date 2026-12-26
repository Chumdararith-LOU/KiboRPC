"""Swap [[VIS:x]] and [[WIDGET:x]] placeholders in the teaching master for HTML."""
from pathlib import Path
from html import escape, unescape
import json, re, xml.etree.ElementTree as ET

R = Path(__file__).resolve().parents[1]; S = R / 'docs/source'
D = S / '_static/images/module-5.5'; V = S / '_static/visuals/module-5.5'
A = S / 'part-05-planning-and-motion/module-5.5.md'
CC0 = 'https://creativecommons.org/publicdomain/zero/1.0/'
PHOTOS = {
 'intball-photo': ('int-ball2-nasa-2024.jpg', 'Actual Int-Ball2 floating in Kibo, 27 February 2024. Context, not a flight from this lesson.',
                   'NASA Johnson Space Center', 'https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg', 'Public domain (NASA); resized copy'),
 'kibo-photo': ('kibo-pm-interior.jpg', 'Real Kibo pressurized module interior, 7 June 2008. Context, not competition course geometry.',
                'NASA S124-E-07017', 'https://commons.wikimedia.org/wiki/File:Kibo_PM_interior.jpg', 'Public domain (NASA); resized copy'),
 'stopwatch-photo': ('stopwatch.jpg', 'Real mechanical stopwatch, 7 October 2007. Measurement analogy, not actual run timing.',
                     'Ulfbastel', 'https://commons.wikimedia.org/wiki/File:Stoppuhr.jpg', 'Public domain (author dedication); resized copy'),
}
HEIGHTS = {'slack-calculator': 1150, 'arrival-simulator': 1100, 'geometry-calculator': 900, 'fits-calculator': 700,
           'score-calculator': 800, 'audit-stepper': 850, 'lab-a': 420, 'lab-b': 450, 'lab-c': 400, 'lab-d': 430, 'checkpoint-quiz': 900}

def main():
    V.mkdir(parents=True, exist_ok=True); A.parent.mkdir(parents=True, exist_ok=True)
    out, blocks = [], []
    for line in (R / 'reference/teaching-lesson.md').read_text().splitlines(keepends=True):
        m = re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?', line)
        if not m:
            out.append(line); continue
        kind, name = m.groups()
        if kind == 'VIS':
            if name in PHOTOS:
                fn, desc, who, url, lic = PHOTOS[name]; src = f'../_static/images/module-5.5/photos/{fn}'
                assert (D / 'photos' / fn).is_file(), fn
                body = (f'<figure class="m55-figure m55-photo"><img src="{src}" alt="{escape(desc)}" loading="lazy">'
                        f'<figcaption>{escape(desc)} Photo: <a href="{url}">{escape(who)}</a> · {escape(lic)}.</figcaption></figure>')
            else:
                src = f'../_static/images/module-5.5/{name}.svg'
                alt = ET.parse(D / f'{name}.svg').getroot().find('{http://www.w3.org/2000/svg}title').text
                body = f'<figure class="m55-figure"><img src="{src}" alt="{escape(alt)}" loading="lazy"></figure>'
            (V / f'{name}.html').write_text(body.replace('../_static/images/', '../../images/') + '\n')
            blocks.append({'kind': 'visual', 'name': name, 'local_asset': src, 'photo': name in PHOTOS})
        else:
            src = f'../_static/interactive/module-5.5/{name}.html'
            title = unescape(re.search(r'<title>(.*?)</title>', (A.parent / src).read_text())[1])
            body = (f'<iframe class="m55-frame" title="{escape(title)}" src="{src}" height="{HEIGHTS[name]}" loading="lazy" '
                    'style="width:100%;border:0;display:block"></iframe>')
            blocks.append({'kind': 'widget', 'name': name, 'local_asset': src})
        out.append(f'```{{raw}} html\n{body}\n```\n')
    A.write_text(''.join(out))
    (R / 'reference/placement-manifest.json').write_text(json.dumps(blocks, indent=2) + '\n')
    items = ''.join(f'<li><a href="{u}">{escape(f)}</a> — {escape(d)} {escape(w)}. {escape(l)}.</li>' for f, d, w, u, l in PHOTOS.values())
    (D / 'photos/credits.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 5.5</title></head>'
        '<body><h1>Module 5.5 — Real photograph credits</h1><p>Local JPEG photographs reused from the Module 5.1–5.3 packages, with their credits as recorded there.</p>'
        f'<ul>{items}</ul><p>NASA attribution does not imply endorsement.</p></body></html>\n')
    print('Assembled', len(blocks), 'placements.')

if __name__ == '__main__':
    main()
