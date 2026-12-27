"""Swap [[VIS:x]] and [[WIDGET:x]] placeholders in the teaching master for HTML."""
from pathlib import Path
from html import escape, unescape
import json, re, xml.etree.ElementTree as ET

R = Path(__file__).resolve().parents[1]; S = R / 'docs/source'
D = S / '_static/images/module-6.1'; V = S / '_static/visuals/module-6.1'
A = S / 'part-06-flight-control/module-6.1.md'
CC0 = 'https://creativecommons.org/publicdomain/zero/1.0/'
PHOTOS = {
    'intball-photo': ('int-ball2-airlock.jpg', 'Int-Ball2 floating in front of the Kibo airlock. Context, not a flight from this lesson.',
        '©JAXA/NASA', 'https://github.com/jaxa/int-ball2_simulator/blob/main/docs/image/ib2.png', 'from JAXA’s simulator repository (Apache 2.0); the image also carries its own © mark'),
    'fans-graphic': ('int-ball2-front-labels.jpg', 'JAXA’s labelled drawing of Int-Ball2’s front, naming its eight propeller fans. A graphic, not a photograph.',
        'JAXA', 'https://github.com/jaxa/int-ball2_simulator/blob/main/docs/image/ib2_hw.png', 'from JAXA’s simulator repository (Apache 2.0); cropped to the front view, with the neighbouring view’s text painted out'),
    'bench-photo': ('astrobee-test-bench.jpg', 'NASA’s Astrobee electronics on a test bench. An example of ground work before flight, not this team’s computer. Taken 30 November 2016.',
        'NASA', 'https://github.com/nasa/astrobee/blob/master/doc/images/hw/pico-setup.jpg', 'from NASA’s Astrobee repository (Apache 2.0)'),
}
HEIGHTS = {'leg-race': 1000, 'fan-direction': 950, 'lever-splitter': 700, 'braking-calculator': 650, 'course-budget': 750,
           'watchdog-simulator': 750, 'lab-a': 450, 'lab-b': 420, 'lab-c': 420, 'lab-d': 380, 'checkpoint-quiz': 850}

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
                fn, desc, who, url, lic = PHOTOS[name]; src = f'../_static/images/module-6.1/photos/{fn}'
                assert (D / 'photos' / fn).is_file(), fn
                body = (f'<figure class="m61-figure m61-photo"><img src="{src}" alt="{escape(desc)}" loading="lazy">'
                        f'<figcaption>{escape(desc)} Photo: <a href="{url}">{escape(who)}</a> · {escape(lic)}.</figcaption></figure>')
            else:
                src = f'../_static/images/module-6.1/{name}.svg'
                alt = ET.parse(D / f'{name}.svg').getroot().find('{http://www.w3.org/2000/svg}title').text
                body = f'<figure class="m61-figure"><img src="{src}" alt="{escape(alt)}" loading="lazy"></figure>'
            (V / f'{name}.html').write_text(body.replace('../_static/images/', '../../images/') + '\n')
            blocks.append({'kind': 'visual', 'name': name, 'local_asset': src, 'photo': name in PHOTOS})
        else:
            src = f'../_static/interactive/module-6.1/{name}.html'
            title = unescape(re.search(r'<title>(.*?)</title>', (A.parent / src).read_text())[1])
            body = (f'<iframe class="m61-frame" title="{escape(title)}" src="{src}" height="{HEIGHTS[name]}" loading="lazy" '
                    'style="width:100%;border:0;display:block"></iframe>')
            blocks.append({'kind': 'widget', 'name': name, 'local_asset': src})
        out.append(f'```{{raw}} html\n{body}\n```\n')
    A.write_text(''.join(out))
    (R / 'reference/placement-manifest.json').write_text(json.dumps(blocks, indent=2) + '\n')
    items = ''.join(f'<li><a href="{u}">{escape(f)}</a> — {escape(d)} {escape(w)}. {escape(l)}.</li>' for f, d, w, u, l in PHOTOS.values())
    (D / 'photos/credits.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 6.1</title></head>'
        '<body><h1>Module 6.1 — Real photograph credits</h1><p>Images copied from the public JAXA and NASA repositories linked below, resized or cropped as noted. NASA Astrobee images: Copyright © 2017 United States Government, as represented by the Administrator of NASA. JAXA images: Copyright © 2023 Japan Aerospace Exploration Agency. Licence text: LICENSE-Apache-2.0.txt (JAXA) and LICENSE-NASA-Astrobee.txt.</p>'
        f'<ul>{items}</ul><p>NASA attribution does not imply endorsement.</p></body></html>\n')
    print('Assembled', len(blocks), 'placements.')

if __name__ == '__main__':
    main()
