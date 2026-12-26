from pathlib import Path
from html import escape
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
S=R/'docs/source';D=S/'_static/images/module-3.1';V=S/'_static/visuals/module-3.1'
M=R/'reference/teaching-lesson.md';A=S/'part-03-ros-and-jaxa-pipeline/module-3.1.md'
photos={
'int-ball2-photo':('int-ball2-nasa-2024.jpg','The real Int-Ball2 floating in Kibo, photographed 27 February 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA); reused for continuity'),
'onishi-photo':('onishi-intball2.jpg','JAXA astronaut Takuya Onishi monitors Int-Ball2 in Kibo, 26 March 2025. This is not a photograph of the W6 test.','NASA Johnson Space Center, iss072e859359','https://commons.wikimedia.org/wiki/File:Astronaut_Takuya_Onishi_monitors_the_Japanese_Experiment_Module_Internal_Ball_Camera_2_(iss072e859359).jpg','Public domain (NASA); resized copy'),
'radio-photo':('radio-studio.jpg','A real radio broadcast studio; a late listener cannot hear a past unrecorded broadcast.','Limsj','https://commons.wikimedia.org/wiki/File:Radio_Studio.jpg','CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/; resized preview'),
'phone-photo':('telephone.jpg','A real Model 500 desk telephone from 1967, photographed in 2024; analogy for a request and response.','Starbucks Guy','https://commons.wikimedia.org/wiki/File:Model_500_Telephone.jpg','CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/; resized preview'),
'taxi-photo':('taxis.jpg','Taxis lined up in Seattle; analogy for ordering and tracking a long-running job.','Jan Tik','https://commons.wikimedia.org/wiki/File:Taxis_lining_up.jpg','CC BY 2.0 https://creativecommons.org/licenses/by/2.0/; resized preview')
}
heights={name:700 for name in ['primitive-picker','loop-budget','gate-simulator','publisher-simulator','queue-simulator','bag-counter','clock-calculator','fake-clock-simulator','mini-ros']}
heights.update({'publisher-simulator':900,'mini-ros':850,'checkpoint-quiz':1000,**{f'lab-{c}':220 for c in 'abcdef'}})
out=[];blocks=[]
for line in M.read_text().splitlines(keepends=True):
 match=re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?',line)
 if not match:
  out.append(line);continue
 kind,name=match.groups()
 if kind=='VIS':
  if name in photos:
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-3.1/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   lic_html=escape(lic)
   for link in ['https://creativecommons.org/licenses/by-sa/4.0/','https://creativecommons.org/licenses/by/2.0/']:
    lic_html=lic_html.replace(link, f'<a href="{link}">license</a>')
   body=f'<figure class="m31-figure m31-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {lic_html}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-3.1/{fn}';root=ET.parse(D/fn).getroot();alt=root.find('{http://www.w3.org/2000/svg}title').text
   body=f'<figure class="m31-figure"><img src="{src}" alt="{escape(alt,quote=True)}" loading="lazy"></figure>'
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-3.1'/(name+'.html');label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m31-frame" title="{label}" src="../_static/interactive/module-3.1/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-3.1/{name}.html'})
 fence=chr(96)*3
 out.append(f'{fence}{{raw}} html\n{body}\n{fence}\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 3.1</title></head><body><h1>Module 3.1 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text(credits+'</ul><p>Radio studio and telephone: <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> (resized previews remain under the same license). Taxi photo: <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>. NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
