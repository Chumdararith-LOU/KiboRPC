from pathlib import Path
from html import escape
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
S=R/'docs/source';D=S/'_static/images/module-2.4';V=S/'_static/visuals/module-2.4'
M=R/'reference/teaching-lesson.md';A=S/'part-02-robot-physics/module-2.4.md'
photos={
'int-ball2-photo':('int-ball2-nasa-2024.jpg','The real Int-Ball2 floating in Kibo, photographed 27 February 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA); reused for continuity'),
'mastif-photo':('mastif-nasa.jpg','NASA’s historic MASTIF multiple-axis training rig. The nested rings enabled spacecraft attitude training; this is not a demonstration of gimbal lock.','NASA on The Commons, GPN-2000-000596','https://commons.wikimedia.org/wiki/File:GPN-2000-000596_(5554020684).jpg','No known copyright restrictions, as marked on Commons; resized copy'),
'globe-photo':('globe-axis.jpg','A real cutaway teaching globe showing the Earth’s physical axis, photographed 1 October 2022.','Beat Ruest','https://commons.wikimedia.org/wiki/File:Globus_mit_Erdachse_02.jpg','CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/); resized copy')
}
heights={name:700 for name in ['axis-calculator','composition-calculator','rotate-calculator','frame-calculator','distance-calculator','rotvec-calculator','arc-calculator','twist-calculator','wrap-calculator','integration-calculator']}
heights.update({'slerp-calculator':850,'checkpoint-quiz':800,**{f'lab-{c}':170 for c in 'abcdef'}})
out=[];blocks=[]
for line in M.read_text().splitlines(keepends=True):
 match=re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?',line)
 if not match:
  out.append(line);continue
 kind,name=match.groups()
 if kind=='VIS':
  if name in photos:
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-2.4/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   lic_html=escape(lic).replace('https://creativecommons.org/licenses/by-sa/4.0/', '<a href="https://creativecommons.org/licenses/by-sa/4.0/">license</a>')
   body=f'<figure class="m24-figure m24-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {lic_html}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-2.4/{fn}';root=ET.parse(D/fn).getroot();alt=root.find('{http://www.w3.org/2000/svg}title').text
   body=f'<figure class="m24-figure"><img src="{src}" alt="{escape(alt,quote=True)}" loading="lazy"></figure>'
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-2.4'/(name+'.html');label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m24-frame" title="{label}" src="../_static/interactive/module-2.4/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-2.4/{name}.html'})
 fence=chr(96)*3
 out.append(f'{fence}{{raw}} html\n{body}\n{fence}\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 2.4</title></head><body><h1>Module 2.4 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text(credits+'</ul><p>The globe image is licensed under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; changes: resized only. NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
