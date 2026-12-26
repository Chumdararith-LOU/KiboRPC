from pathlib import Path
from html import escape
import json,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1]
S=R/'docs/source';D=S/'_static/images/module-5.4';V=S/'_static/visuals/module-5.4'
M=R/'reference/teaching-lesson.md';A=S/'part-05-planning-and-motion/module-5.4.md'
photos={
'intball-photo':('int-ball2-nasa-2024.jpg','Actual Int-Ball2 floating in Kibo, 27 February 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA); resized copy'),
'kibo-photo':('kibo-pm-interior.jpg','Real Kibo pressurized module interior, 7 June 2008. Environment context, not competition route geometry.','NASA S124-E-07017','https://commons.wikimedia.org/wiki/File:Kibo_PM_interior.jpg','Public domain (NASA); resized copy'),
'photographer-photo':('photographer.jpg','Real photographer framing a shot; analogy for the portfolio objective, not competition footage.','Joseph Chan','https://commons.wikimedia.org/wiki/File:Photographer_focusing_camera_(Unsplash).jpg','CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/; resized preview'),
'race-photo':('race-finish.jpg','Alonzo Babers crossing the Olympic 400 m finish line, 9 August 1984. Race strategy and measured finish analogy.','Don Sutherland, U.S. Air Force','https://commons.wikimedia.org/wiki/File:Alonzo_Babers_finish.JPEG','Public domain (U.S. federal government); resized preview'),
'clock-photo':('stop-clock.jpg','Real laboratory stop clock, 21 February 2023; clock-origin analogy, not the simulator or judge clock.','SAHAYA RAJAN S','https://commons.wikimedia.org/wiki/File:Stop_clock.jpg','CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/; resized JPEG'),
'trophy-photo':('trophy.jpg','Anthony Cup trophy, 12 May 2002; general award analogy, not a KiboRPC prize.','Polomad','https://commons.wikimedia.org/wiki/File:Anthony_Cup.jpg','CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/; resized JPEG'),
}
heights={name:1450 for name in ['mission-score','cliff-calculator','time-value','compare-routes','tie-calculator','deadline-threshold','detour-calculator','gate-score','ranking-calculator','matrix-solver','epsilon-calculator','epsilon-chain','home-calculator','w4-ledger','edge-calculator']}
heights.update({'matrix-solver':2450,'w4-ledger':1750,'checkpoint-quiz':1950,**{f'lab-{c}':600 for c in 'abcdefg'}})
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
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-5.4/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   lic_html=escape(lic)
   for link in ['https://creativecommons.org/publicdomain/zero/1.0/','https://creativecommons.org/licenses/by-sa/4.0/','https://creativecommons.org/licenses/by/2.0/']:
    lic_html=lic_html.replace(link, f'<a href="{link}">license</a>')
   body=f'<figure class="m54-figure m54-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {lic_html}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-5.4/{fn}';root=ET.parse(D/fn).getroot();alt=root.find('{http://www.w3.org/2000/svg}title').text
   body=f'<figure class="m54-figure"><img src="{src}" alt="{escape(alt,quote=True)}" loading="lazy"></figure>'
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-5.4'/(name+'.html');label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m54-frame" title="{label}" src="../_static/interactive/module-5.4/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-5.4/{name}.html'})
 fence=chr(96)*3
 out.append(f'{fence}{{raw}} html\n{body}\n{fence}\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 5.4</title></head><body><h1>Module 5.4 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text(credits+'</ul><p>Photographer, laboratory stop clock and trophy photographs: <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
