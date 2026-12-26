from pathlib import Path
from html import escape
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
S=R/'docs/source';D=S/'_static/images/module-2.2';V=S/'_static/visuals/module-2.2'
M=R/'reference/teaching-lesson.md';A=S/'part-02-robot-physics/module-2.2.md'
photos={
'int-ball2-photo':('int-ball2-nasa-2024.jpg','The real Int-Ball2 floating inside Kibo, photographed 27 February 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA); reused from Module 2.1'),
'kibo-photo':('kibo-lindgren-nasa-2022.jpg','Astronaut Kjell Lindgren inside the ISS Kibo laboratory, 18 August 2022. The photo shows the real environment, not a coordinate-axis calibration.','NASA / Bob Hines','https://commons.wikimedia.org/wiki/File:ISS-67_NASA_astronaut_Kjell_Lindgren_poses_for_a_portrait.jpg','Public domain (NASA)'),
'ship-photo':('container-ship-dole-maya.jpg','The container ship Dole Maya underway in the Gulf of Mexico on 3 June 2024.','GuavaTrain','https://commons.wikimedia.org/wiki/File:Container_Ship_Dole_Maya.jpg','CC0 1.0 (public domain dedication)')
}
heights={'yaw-calculator':740,'quaternion-calculator':760,'angular-brake':630,'gravity-calculator':690,'pulse-calculator':690,'lab-a':160,'lab-b':160,'lab-c':160,'lab-d':160,'checkpoint-quiz':680}
out=[];blocks=[]
for line in M.read_text().splitlines(keepends=True):
 match=re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?',line)
 if not match:
  out.append(line);continue
 kind,name=match.groups()
 if kind=='VIS':
  if name in photos:
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-2.2/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   body=f'<figure class="m22-figure m22-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {escape(lic)}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-2.2/{fn}';root=ET.parse(D/fn).getroot();alt=root.find('{http://www.w3.org/2000/svg}title').text
   body=f'<figure class="m22-figure"><img src="{src}" alt="{escape(alt,quote=True)}" loading="lazy"></figure>'
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-2.2'/(name+'.html');label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m22-frame" title="{label}" src="../_static/interactive/module-2.2/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-2.2/{name}.html'})
 fence=chr(96)*3
 out.append(f'{fence}{{raw}} html\n{body}\n{fence}\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 2.2</title></head><body><h1>Module 2.2 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text(credits+'</ul><p>NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
