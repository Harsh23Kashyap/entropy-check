"""Validate the lossless public projection of all saved settings and paths."""
import json
from pathlib import Path
r=Path(__file__).resolve().parents[1]
d=json.loads((r/'website/evidence.json').read_text())
assert d['summary']==json.loads((r/'results/summary.json').read_text())
assert d['native']==json.loads((r/'results/first-native.json').read_text())
assert d['reference']==json.loads((r/'results/reference-trajectories.json').read_text())
assert len(d['summary']['rows'])==78
assert len(d['reference']['trajectories'])==18
assert len({row['id'] for row in d['native']['rows']})==78
for row in d['summary']['rows']:
    n=next(n for n in d['native']['rows'] if n['id']==row['id'])
    assert row['source_gradient']==n['source_expected_loss_gradient']
    assert row['corrected_gradient']==n['corrected_expected_loss_gradient']
for t in d['reference']['trajectories']:
    assert [s['step'] for s in t['steps']]==list(range(601))
print('78 native settings and 10,818 reference states are lossless public projections')
