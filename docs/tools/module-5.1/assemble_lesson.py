from pathlib import Path
from html import escape
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
S=R/'docs/source';D=S/'_static/images/module-5.1';V=S/'_static/visuals/module-5.1'
M=R/'reference/teaching-lesson.md';A=S/'part-05-planning-and-motion/module-5.1.md'
photos={
'intball-photo':('int-ball2-nasa-2024.jpg','Actual Int-Ball2 floating in Kibo, 27 February 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA); resized copy'),
'elevator-photo':('elevator.jpg','Real elevator doors in a southern New Hampshire hospital, 29 July 2017. Short/long travel analogy, no measured acceleration.','Khrystinasnell','https://commons.wikimedia.org/wiki/File:Elevator_Doors.jpg','CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/; resized preview'),
'train-photo':('train.jpg','Real train at a station in Romania, 20 July 2013. Inter-station analogy, not measured rail speed.','Pedalito','https://commons.wikimedia.org/wiki/File:Train_station_in_Romania.jpg','CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/; resized preview'),
'stopwatch-photo':('stopwatch.jpg','Real mechanical stopwatch, 7 October 2007. Analogy for measurement and calibration.','Ulfbastel','https://commons.wikimedia.org/wiki/File:Stoppuhr.jpg','Public domain (author dedication)'),
'speedometer-photo':('speedometer.jpg','Real car speedometer, 5 December 2015. Speed-bound analogy, not a robot measurement.','freestocks.org, Olsztyn, Poland','https://commons.wikimedia.org/wiki/File:Speedometer_(23332656190).jpg','CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/; resized preview'),
'kibo-photo':('kibo-pm-interior.jpg','Real Kibo pressurized module interior, 7 June 2008. Context, not E3 course geometry.','NASA S124-E-07017','https://commons.wikimedia.org/wiki/File:Kibo_PM_interior.jpg','Public domain (NASA); cropped preview as published')
}
heights={name:1200 for name in ['profile-calculator','turn-calculator','phase-calculator','switch-calculator','sampler-calculator','overlap-calculator','inverse-calculator','calibration-calculator','cap-calculator','notebook-calculator','saving-calculator','reserve-calculator','timeout-calculator']}
heights.update({'profile-calculator':1600,'phase-calculator':1600,'sampler-calculator':1600,'notebook-calculator':1550,'saving-calculator':1800,'checkpoint-quiz':1650,**{f'lab-{c}':450 for c in 'abcdefg'}})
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
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-5.1/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   lic_html=escape(lic)
   for link in ['https://creativecommons.org/publicdomain/zero/1.0/','https://creativecommons.org/licenses/by-sa/4.0/']:
    lic_html=lic_html.replace(link, f'<a href="{link}">license</a>')
   body=f'<figure class="m51-figure m51-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {lic_html}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-5.1/{fn}';root=ET.parse(D/fn).getroot();alt=root.find('{http://www.w3.org/2000/svg}title').text
   body=f'<figure class="m51-figure"><img src="{src}" alt="{escape(alt,quote=True)}" loading="lazy"></figure>'
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-5.1'/(name+'.html');label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m51-frame" title="{label}" src="../_static/interactive/module-5.1/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-5.1/{name}.html'})
 fence=chr(96)*3
 out.append(f'{fence}{{raw}} html\n{body}\n{fence}\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 5.1</title></head><body><h1>Module 5.1 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text(credits+'</ul><p>Elevator, train and speedometer photographs: <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
