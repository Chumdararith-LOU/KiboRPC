from pathlib import Path
from html import escape
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
S=R/'docs/source';D=S/'_static/images/module-3.3';V=S/'_static/visuals/module-3.3'
M=R/'reference/teaching-lesson.md';A=S/'part-03-ros-and-jaxa-pipeline/module-3.3.md'
photos={
'int-ball2-photo':('int-ball2-nasa-2024.jpg','The real Int-Ball2 floating in Kibo, photographed 27 February 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA); resized copy'),
'onishi-photo':('onishi-intball2.jpg','JAXA astronaut Takuya Onishi monitors Int-Ball2 inside Kibo, 26 March 2025; not a photograph of the reported L1/E5 trials.','NASA Johnson Space Center, iss072e859359','https://commons.wikimedia.org/wiki/File:Astronaut_Takuya_Onishi_monitors_the_Japanese_Experiment_Module_Internal_Ball_Camera_2_(iss072e859359).jpg','Public domain (NASA); resized copy'),
'gps-photo':('gps-receiver.jpg','A real vehicle GPS receiver, illustrating that navigation is an estimate; the ISS cabin uses different sensing.','Ankooshgawande','https://commons.wikimedia.org/wiki/File:GPS_Receiver.JPG','Public domain; resized preview'),
'chessboard-photo':('chessboard-views.jpg','Real camera images of a checkerboard from different angles, an example of calibration using known geometry; not actual Int-Ball2 markers.','Brian moore81','https://commons.wikimedia.org/wiki/File:Multiple_chessboard_views.png','CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/; resized preview converted to JPEG; image remains CC BY-SA 4.0')
}
heights={name:720 for name in ['bias-calculator','delay-calculator','age-calculator','average-calculator','frame-calculator','window-calculator','predictor-calculator','residual-calculator','control-price','judge-calculator','stale-calculator','clock-calculator']}
heights.update({'stillness-calculator':920,'control-price':870,'checkpoint-quiz':1000,**{f'lab-{c}':300 for c in 'abcdef'}})

out=[];blocks=[]
for line in M.read_text().splitlines(keepends=True):
 match=re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?',line)
 if not match:
  out.append(line);continue
 kind,name=match.groups()
 if kind=='VIS':
  if name in photos:
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-3.3/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   lic_html=escape(lic)
   for link in ['https://creativecommons.org/licenses/by-sa/4.0/']:
    lic_html=lic_html.replace(link, f'<a href="{link}">license</a>')
   body=f'<figure class="m33-figure m33-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {lic_html}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-3.3/{fn}';root=ET.parse(D/fn).getroot();alt=root.find('{http://www.w3.org/2000/svg}title').text
   body=f'<figure class="m33-figure"><img src="{src}" alt="{escape(alt,quote=True)}" loading="lazy"></figure>'
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-3.3'/(name+'.html');label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m33-frame" title="{label}" src="../_static/interactive/module-3.3/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-3.3/{name}.html'})
 fence=chr(96)*3
 out.append(f'{fence}{{raw}} html\n{body}\n{fence}\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 3.3</title></head><body><h1>Module 3.3 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text(credits+'</ul><p>Checkerboard photographs: <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
