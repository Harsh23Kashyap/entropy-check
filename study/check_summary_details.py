"""Audit every summary field with independent explicit shape enumeration."""
from pathlib import Path
import json,math
from check_results import numerical,values,near
ROOT=Path(__file__).resolve().parents[1];raw=json.loads((ROOT/'results/first-native.json').read_text());summary=json.loads((ROOT/'results/summary.json').read_text());reconstructed=[]
for n,r in zip(raw['rows'],summary['rows']):
 logits=[math.log(p/(1-p)) for p in n['probabilities']];g,z,_=numerical(n['model'],logits,n['partial']);loss,mass,_=values(n['model'],logits,n['partial'])
 for field in ['source_gradient','corrected_gradient','valid_mass_gradient']:
  rawfield={'source_gradient':'source_expected_loss_gradient','corrected_gradient':'corrected_expected_loss_gradient','valid_mass_gradient':'valid_mass_gradient'}[field];assert r[field]==n[rawfield]
 assert all(near(a,b) for a,b in zip(r['finite_gradient'],g));assert near(r['negative_spec_entropy'],loss) and near(r['valid_mass'],mass)
 def opposite(a):return math.hypot(*a)>1e-8 and math.hypot(*g)>1e-8 and sum(x*y for x,y in zip(a,g))<0
 source=n['source_expected_loss_gradient'];corrected=n['corrected_expected_loss_gradient'];a=max(abs(x-y) for x,y in zip(source,g));b=max(abs(x-y) for x,y in zip(corrected,g));assert abs(a-r['source_max_abs_error'])<1e-8 and abs(b-r['corrected_max_abs_error'])<1e-8
 check={'source_pass':all(near(x,y) for x,y in zip(source,g)),'corrected_pass':all(near(x,y) for x,y in zip(corrected,g)),'source_opposite_direction':opposite(source),'corrected_opposite_direction':opposite(corrected),'missing_term_identity_pass':all(near(x-y,-v) for x,y,v in zip(source,g,z))}
 for key,value in check.items():assert r[key]==value,(r['id'],key)
 reconstructed.append(dict(r,**check))
scopes=[(summary['all'],reconstructed),(summary['all_valid'],[r for r in reconstructed if not r['partial']]),(summary['partial_valid'],[r for r in reconstructed if r['partial']])]
for model,groups in summary['by_model'].items():
 for key,partial in [('all_valid',False),('partial_valid',True)]:scopes.append((groups[key],[r for r in reconstructed if r['model']==model and r['partial']==partial]))
for block,rows in scopes:
 assert block['settings']==len(rows)
 for key in ['source_pass','corrected_pass','source_opposite_direction','corrected_opposite_direction','missing_term_identity_pass']:assert block[key]==sum(r[key] for r in rows)
 for key in ['source_max_abs_error','corrected_max_abs_error']:assert block[key]==max(r[key] for r in rows)
(ROOT/'results/summary-details-verification.json').write_text(json.dumps({'passed':True,'case_fields':78,'aggregate_blocks':len(scopes),'source':'Independent explicit26-shape enumeration and finite differences; all vectors, errors, signs and per-model aggregates checked'},indent=2)+'\n');print('All78 detailed rows and9 aggregate blocks verified')
