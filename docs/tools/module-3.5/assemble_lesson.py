from pathlib import Path
from html import escape
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
S=R/'docs/source';D=S/'_static/images/module-3.5';V=S/'_static/visuals/module-3.5'
M=R/'reference/teaching-lesson.md';A=S/'part-03-ros-and-jaxa-pipeline/module-3.5.md'
photos={
'int-ball2-photo':('int-ball2-nasa-2024.jpg','The real Int-Ball2 floating in Kibo, photographed 27 February 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA); resized copy'),
'whitson-photo':('whitson-kibo.jpg','NASA astronaut Peggy Whitson floating in Kibo, 22 June 2017. Real microgravity context, not a web simulator trial.','NASA Johnson Space Center, ISS052-E-006299','https://commons.wikimedia.org/wiki/File:ISS-52_Peggy_Whitson_floats_inside_Japan%E2%80%99s_Kibo_lab.jpg','Public domain (NASA); resized preview'),
'simulator-photo':('nasa-shuttle-simulator.jpg','Real Space Shuttle mission simulator training at NASA Johnson Space Center, 11 September 2009. Analogy for an instructor-controlled simulator, not Int-Ball2 training.','NASA / Robert Markowitz','https://commons.wikimedia.org/wiki/File:STS-131-Dutton_Sept09.jpg','Public domain (NASA); resized preview'),
'billiards-photo':('billiards-balls.jpg','Real billiards balls on a table: a familiar example of rolling and tangential contact. This is not an experimental robot collision.','Siddharth Patil','https://commons.wikimedia.org/wiki/File:Scattered_billiards_balls.JPG','CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/; resized preview')
}
heights={name:850 for name in ['nav-calculator','budget-calculator','fan-calculator','saturation-calculator','mass-calculator','euler-calculator','contact-calculator','spin-calculator','grid-calculator','cache-calculator','gravity-calculator','junction-calculator','pd-calculator']}
heights.update({'saturation-calculator':1100,'contact-calculator':1100,'checkpoint-quiz':1450,**{f'lab-{c}':450 for c in 'abcdef'}})

out=[];blocks=[]
for line in M.read_text().splitlines(keepends=True):
 match=re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?',line)
 if not match:
  out.append(line);continue
 kind,name=match.groups()
 if kind=='VIS':
  if name in photos:
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-3.5/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   lic_html=escape(lic)
   for link in ['https://creativecommons.org/publicdomain/zero/1.0/']:
    lic_html=lic_html.replace(link, f'<a href="{link}">license</a>')
   body=f'<figure class="m35-figure m35-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {lic_html}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-3.5/{fn}';root=ET.parse(D/fn).getroot();alt=root.find('{http://www.w3.org/2000/svg}title').text
   body=f'<figure class="m35-figure"><img src="{src}" alt="{escape(alt,quote=True)}" loading="lazy"></figure>'
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-3.5'/(name+'.html');label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m35-frame" title="{label}" src="../_static/interactive/module-3.5/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-3.5/{name}.html'})
 fence=chr(96)*3
 out.append(f'{fence}{{raw}} html\n{body}\n{fence}\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 3.5</title></head><body><h1>Module 3.5 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text(credits+'</ul><p>Billiards photo: <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
