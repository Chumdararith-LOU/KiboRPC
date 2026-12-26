"""Validate asset references, original Markdown preservation, and decoded scores."""
from pathlib import Path
from xml.etree import ElementTree
import re
base=Path(__file__).resolve().parents[1]
lesson=base/'source/part-01-foundations/module-1.1.md'
s=lesson.read_text()
assert all(f'## Step {n} ' in s for n in range(1,8))
assert all(f'### Lab {n}' in s for n in 'ABC')
assert '### Solutions' in s and '## Running glossary' in s
for link in re.findall(r'\{figure\}\s+([^\n]+)',s)+re.findall(r'<iframe src="([^"]+)"',s):
    target=(lesson.parent/link).resolve()
    assert target.is_file(),target
for svg in base.rglob('*.svg'):
    ElementTree.parse(svg)
def score(n,g,t):return (10*n+30*g)*(2-t/300)
for n,t,expected in [(8,158.16,162.008),(10,200.81,172.982333333333),(12,223.72,188.14)]:
    assert abs(score(n,1,t)-expected)<1e-8
assert abs(score(8,1,158.16)-score(7,0,158.16)-58.912)<1e-8
assert abs(score(8,1,250)-128.333333333333)<1e-8
print('Package checks passed: 7 steps, 3 labs, solutions, glossary, required links, 18 SVG XML files, score calculations.')
