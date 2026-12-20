"""Independent check of theorem census and test-vector discrimination."""
from fractions import Fraction as Q
from pathlib import Path
import re
import sys

from acceptance import CASES

names = set(re.findall(r'^theorem (\w+)', Path('Adequacy.lean').read_text(), re.M))
seen = set()
for line in Path(sys.argv[1]).read_text().splitlines():
    m = re.fullmatch(r"'Curiosity\.(\w+)' depends on axioms: \[(.*)\]", line)
    if not m or set(m[2].split(', ')) - {'propext', 'Classical.choice', 'Quot.sound'}:
        raise SystemExit(f'unexpected audit record: {line}')
    seen.add(m[1])
if names != seen or len(names) != 9:
    raise SystemExit('theorem inventory mismatch')

r = Q(5, 2)
points = [(Q(x), Q(y)) for x, y, _ in CASES]
expected = tuple(bit for _, _, bit in CASES)
if expected != tuple(not (-r <= x <= r) for x, y in points):
    raise SystemExit('fixture disagrees with strip model')
controls = {
    'strip': lambda x, y: abs(x) > r,
    'positive': lambda x, y: x > r,
    'negative': lambda x, y: x < -r,
    'exclusive': lambda x, y: abs(x) >= r,
    'wrong-field': lambda x, y: abs(y) > r,
    'disk': lambda x, y: x*x+y*y > r*r,
    'box': lambda x, y: max(abs(x), abs(y)) > r,
    'silent': lambda x, y: False,
    'constant': lambda x, y: True,
}
results = {name: tuple(f(x, y) for x, y in points[:7]) for name, f in controls.items()}
results['latched'] = tuple(any(expected[:i+1]) for i in range(7))
for name, bits in results.items():
    print(name, ''.join(str(int(b)) for b in bits))
if len(set(results.values())) != 10 or results['strip'] != expected[:7]:
    raise SystemExit('indistinguishable control')
print(f'checked {len(names)} theorem profiles and {len(points)} fixtures')
