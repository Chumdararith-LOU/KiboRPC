from pathlib import Path
from html import escape
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
S=R/'docs/source';D=S/'_static/images/module-2.7';V=S/'_static/visuals/module-2.7'
M=R/'reference/teaching-lesson.md';A=S/'part-02-robot-physics/module-2.7.md'
photos={
'int-ball2-photo':('int-ball2-nasa-2024.jpg','The real Int-Ball2 floating in Kibo, photographed 27 February 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA); reused for continuity'),
'fan-photo':('axial-fans.jpg','Real computer cooling fans. Analogy for individual fixed-direction actuators; not Int-Ball2 internal hardware.','Hannes Grobe/AWI','https://commons.wikimedia.org/wiki/File:Delta-fan_hg.jpg','CC BY 3.0 https://creativecommons.org/licenses/by/3.0/; reduced preview converted to JPEG'),
'wrench-photo':('adjustable-wrench.jpg','Real adjustable wrench, photographed 11 April 2015; its handle illustrates a lever arm.','Raysonho @ Open Grid Scheduler / Grid Engine','https://commons.wikimedia.org/wiki/File:AdjustableWrenchWhiteBackground.jpg','CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/; resized copy'),
'onishi-photo':('onishi-intball2.jpg','JAXA astronaut Takuya Onishi monitors Int-Ball2 inside Kibo, 26 March 2025; not the simulated W6 event.','NASA Johnson Space Center, iss072e859359','https://commons.wikimedia.org/wiki/File:Astronaut_Takuya_Onishi_monitors_the_Japanese_Experiment_Module_Internal_Ball_Camera_2_(iss072e859359).jpg','Public domain (NASA); resized copy')
}
heights={name:850 for name in ['fan-calculator','axis-calculator','column-calculator','allocation-calculator','pwm-calculator','protector-calculator','cliff-calculator','cg-calculator','envelope-calculator','limiter-calculator']}
heights.update({'allocation-calculator':1450,'protector-calculator':1080,'limiter-calculator':1050,'checkpoint-quiz':1000,**{f'lab-{c}':180 for c in 'abcdef'}})
out=[];blocks=[]
for line in M.read_text().splitlines(keepends=True):
 match=re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?',line)
 if not match:
  out.append(line);continue
 kind,name=match.groups()
 if kind=='VIS':
  if name in photos:
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-2.7/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   lic_html=escape(lic)
   for link in ['https://creativecommons.org/publicdomain/zero/1.0/','https://creativecommons.org/licenses/by/3.0/']:
    lic_html=lic_html.replace(link, f'<a href="{link}">license</a>')
   body=f'<figure class="m27-figure m27-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {lic_html}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-2.7/{fn}';root=ET.parse(D/fn).getroot();alt=root.find('{http://www.w3.org/2000/svg}title').text
   body=f'<figure class="m27-figure"><img src="{src}" alt="{escape(alt,quote=True)}" loading="lazy"></figure>'
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-2.7'/(name+'.html');label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m27-frame" title="{label}" src="../_static/interactive/module-2.7/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-2.7/{name}.html'})
 fence=chr(96)*3
 out.append(f'{fence}{{raw}} html\n{body}\n{fence}\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 2.7</title></head><body><h1>Module 2.7 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text(credits+'</ul><p>Adjustable wrench: <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Axial fan image: <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>. NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
