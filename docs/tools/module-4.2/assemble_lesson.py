from pathlib import Path
from html import escape
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
S=R/'docs/source';D=S/'_static/images/module-4.2';V=S/'_static/visuals/module-4.2'
M=R/'reference/teaching-lesson.md';A=S/'part-04-scoring-and-judge/module-4.2.md'
photos={
'intball-photo':('int-ball2-nasa-2024.jpg','Actual Int-Ball2 floating in Kibo, 27 February 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA); resized copy'),
'photographer-photo':('photographer.jpg','A photographer framing a shot. Burst-photography analogy; not KiboRPC footage.','Joseph Chan','https://commons.wikimedia.org/wiki/File:Photographer_focusing_camera_(Unsplash).jpg','CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/; resized preview'),
'race-photo':('race-finish.jpg','Alonzo Babers crossing the 1984 Olympic 400 m finish line, 9 August 1984. Analogy for evidence-based judging, not an actual hold.','Don Sutherland, U.S. Air Force','https://commons.wikimedia.org/wiki/File:Alonzo_Babers_finish.JPEG','Public domain (U.S. federal government); resized preview'),
'surveyor-photo':('surveyor.jpg','Surveyors using a total station and target on a street in Kolkata, India, 13 May 2020. Analogy for tolerance and repeated measurements.','Indrajit Das','https://commons.wikimedia.org/wiki/File:Surveying_with_total_station_01.jpg','CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/; resized preview, image remains CC BY-SA 4.0'),
'kibo-photo':('kibo-pm-interior.jpg','Real Kibo pressurized module interior, 7 June 2008. Environment context, not course geometry.','NASA S124-E-07017','https://commons.wikimedia.org/wiki/File:Kibo_PM_interior.jpg','Public domain (NASA); cropped preview as published')
}
heights={name:1100 for name in ['drift-calculator','grade-calculator','equivalence-calculator','population-calculator','timeline-calculator','hold-sampler','ledger-calculator','angular-calculator','stillness-calculator','overlap-calculator','flythrough-calculator','risk-calculator']}
heights.update({'hold-sampler':1600,'ledger-calculator':1600,'risk-calculator':1500,'stillness-calculator':1350,'flythrough-calculator':1450,'checkpoint-quiz':1450,**{f'lab-{c}':450 for c in 'abcdef'}})
V.mkdir(parents=True,exist_ok=True)
A.parent.mkdir(parents=True,exist_ok=True)

out=[];blocks=[]
for line in M.read_text().splitlines(keepends=True):
 match=re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?',line)
 if not match:
  out.append(line);continue
 kind,name=match.groups()
 if kind=='VIS':
  if name in photos:
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-4.2/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   lic_html=escape(lic)
   for link in ['https://creativecommons.org/publicdomain/zero/1.0/','https://creativecommons.org/licenses/by-sa/4.0/']:
    lic_html=lic_html.replace(link, f'<a href="{link}">license</a>')
   body=f'<figure class="m42-figure m42-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {lic_html}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-4.2/{fn}';root=ET.parse(D/fn).getroot();alt=root.find('{http://www.w3.org/2000/svg}title').text
   body=f'<figure class="m42-figure"><img src="{src}" alt="{escape(alt,quote=True)}" loading="lazy"></figure>'
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-4.2'/(name+'.html');label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m42-frame" title="{label}" src="../_static/interactive/module-4.2/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-4.2/{name}.html'})
 fence=chr(96)*3
 out.append(f'{fence}{{raw}} html\n{body}\n{fence}\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 4.2</title></head><body><h1>Module 4.2 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text(credits+'</ul><p>Photographer photo: <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Surveyor photo: <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
