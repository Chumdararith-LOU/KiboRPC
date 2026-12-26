"""Assemble the single Sphinx lesson from the authored teaching lesson and local assets."""
from pathlib import Path
from html import escape
import json,re
R=Path(__file__).resolve().parents[1]
S=R/'docs/source'; D=S/'_static/images/module-2.1'; V=S/'_static/visuals/module-2.1'
M=R/'reference/teaching-lesson.md'
A=S/'part-02-robot-physics/module-2.1.md'
photos={
 'real-int-ball2':('int-ball2-nasa-2024.jpg','Int-Ball2 inside the Kibo laboratory aboard the ISS, photographed February 27, 2024.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Iss070e102490.jpg','Public domain (NASA)'),
 'astronaut-scale':('onishi-int-ball2-2025.jpg','Astronaut Takuya Onishi monitors the actual Int-Ball2 aboard the ISS, March 26, 2025.','NASA Johnson Space Center','https://commons.wikimedia.org/wiki/File:Astronaut_Takuya_Onishi_monitors_the_Japanese_Experiment_Module_Internal_Ball_Camera_2_(iss072e859359).jpg','Public domain (NASA)'),
 'air-hockey-photo':('air-hockey-puck.jpg','Real air-hockey table with an air-hockey puck and paddles.','N734LQ','https://commons.wikimedia.org/wiki/File:Air_hockey_table_with_puck_and_paddles.jpg','Author-released public domain')
}
alt={
 'robot-hardware':'Model sphere, mass, radius, eight fans, and camera +X.',
 'translation-rotation':'Translation moves the centre; rotation changes the camera heading.',
 'mass-weight':'The same 3.216 kg mass on Earth and during orbital free fall.',
 'coast-brake':'Constant coasting velocity versus slowing under opposing thrust.',
 'force-scale':'One fan, usable nose thrust, and installed scalar thrust compared.',
 'fan-geometry':'Schematic eight fan positions and three fixed diagonal direction components.',
 'fan-vector':'A diagonal 0.06 newton force decomposed into three components.',
 'fan-cancellation':'Four fan X components add, while the other components cancel.',
 'thrust-envelope':'Force capacity comparison for X, Y, Z and weak diagonal.',
 'acceleration-compare':'Direction-dependent acceleration under the same mass.',
 'car-stopping-distance':'Reaction distance and braking distance in the stopping-distance analogy.',
 'braking-distance':'Stopping distances at 0.25 metres per second for four directions.',
 'accel-brake-graph':'Equal triangular areas of the speed-time graph for acceleration and braking.',
 'speed-squared':'Quadratic relationship between speed and braking distance.',
 'braking-force-budget':'One-second stop force compared to achievable directional forces.',
 'door-torque':'A door illustrates the difference between a small and large lever arm.',
 'inertia-distribution':'Doubling distance from the rotation axis quadruples moment of inertia.',
 'rotation-axis':'Angular acceleration and ideal 90-degree turn time by axis.',
 'turn-times':'Turn times for three full axes and two Z torque shares.',
 'centre-of-mass':'Centre of mass offset and force lever arm measured from CG.',
 'acceleration-ladder':'Measured and modeled planning accelerations compared with full nose cap.',
 'three-metre-leg':'Trapezoidal and triangular ideal velocity profiles over three metres.',
 'disturbance-budget':'Airflow, gravity pulse, weak and nose force magnitudes.',
 'w11-slide':'Idealized 0.72 metre braking slide and observed 21-second delay.',
 'w11-phases':'Conceptual departure from the intended path, braking and return to the goal.',
 'navigation-delay':'2.5 cm distance between last reported and current position at constant speed.',
 'sensor-bias':'Estimate velocity bias while docked, then subtract from navigation readings.',
 'control-feedback-loop':'Planner to controller to fans to simulator to navigation feedback.',
 'complete-model':'Four constraints: thrust, direction, delayed estimation and disturbances.',
 'body-frame-rotation':'Forward direction changes with the camera after a 90-degree rotation.'
}
heights={'force-envelope-calculator':700,'newton-calculator':500,'braking-calculator':800,'rotation-calculator':800,'journey-calculator':800,'delay-calculator':500,'lab-a':160,'lab-b':160,'lab-c':160,'lab-d':160,'checkpoint-quiz':600}
out=[];blocks=[]
for line in M.read_text().splitlines(keepends=True):
 match=re.fullmatch(r'\[\[(VIS|WIDGET):([a-z0-9-]+)\]\]\n?',line)
 if not match:out.append(line);continue
 kind,name=match.groups()
 if kind=='VIS':
  if name in photos:
   fn,desc,credit,url,lic=photos[name];src=f'../_static/images/module-2.1/photos/{fn}'
   assert (D/'photos'/fn).is_file()
   body=f'<figure class="m21-figure m21-photo"><img src="{src}" alt="{escape(desc,quote=True)}" loading="lazy"><figcaption>{escape(desc)} Photo: <a href="{escape(url,quote=True)}">{escape(credit)}</a> · {escape(lic)}.</figcaption></figure>'
  else:
   fn=name+'.svg';src=f'../_static/images/module-2.1/{fn}';assert (D/fn).is_file()
   body=f'<figure class="m21-figure"><img src="{src}" alt="{escape(alt[name],quote=True)}" loading="lazy"></figure>'
  # Standalone copy with path relative to _static/visuals/module-2.1.
  (V/(name+'.html')).write_text(body.replace('../_static/images/','../../images/')+'\n')
  blocks.append({'kind':'visual','name':name,'local_asset':src,'photo':name in photos})
 else:
  p=S/'_static/interactive/module-2.1'/(name+'.html');assert p.is_file()
  label=re.search(r'<title>(.*?)</title>',p.read_text())[1]
  body=f'<iframe class="m21-frame" title="{label}" src="../_static/interactive/module-2.1/{name}.html" height="{heights[name]}" loading="lazy" style="width:100%;border:0;display:block"></iframe>'
  blocks.append({'kind':'widget','name':name,'local_asset':f'../_static/interactive/module-2.1/{name}.html'})
 out.append(f'```{{raw}} html\n{body}\n```\n')
A.write_text(''.join(out));(R/'reference/placement-manifest.json').write_text(json.dumps(blocks,indent=2)+'\n')
credits='<html lang="en"><head><meta charset="utf-8"><title>Photo credits — Module 2.1</title></head><body><h1>Module 2.1 — Real photograph credits</h1><p>These are genuine local JPEG photographs, not generated illustrations.</p><ul>'
for fn,desc,credit,url,lic in photos.values():
 credits+=f'<li><a href="{escape(url,quote=True)}">{escape(fn)}</a> — {escape(desc)} {escape(credit)}. {escape(lic)}.</li>'
(D/'photos/credits.html').write_text('<!doctype html>'+credits+'</ul><p>NASA attribution does not imply endorsement.</p></body></html>')
print('Assembled',len(blocks),'integrated placements.')
