from pathlib import Path
import json,math
from reference import metrics,finite_gradient
ROOT=Path(__file__).resolve().parents[1]
raw=json.loads((ROOT/'results/first-native.json').read_text());settings=json.loads((ROOT/'data/settings.json').read_text());assert len(raw['rows'])==len(settings)==78
rows=[]
def good(a,b):return all(abs(x-y)<=1e-6+1e-5*abs(y) for x,y in zip(a,b))
def norm(x):return math.sqrt(sum(a*a for a in x))
for s,r in zip(settings,raw['rows']):
 assert s['id']==r['id'];logits=[math.log(p/(1-p)) for p in s['probabilities']];ref=metrics(s['model'],logits,s['partial']);finite=finite_gradient(s['model'],logits,s['partial']);probs=[a['probability'] for a in r['outcomes']];assert len(probs)==len(ref['distribution']);assert max(abs(x-y) for x,y in zip(probs,ref['distribution']))<=1e-9
 source=r['source_expected_loss_gradient'];corrected=r['corrected_expected_loss_gradient'];z=r['valid_mass_gradient'];assert good(source,ref['source_gradient']) and good(corrected,ref['corrected_gradient']) and good(z,ref['valid_mass_gradient']);assert abs(r['valid_mass']-ref['valid_mass'])<1e-10
 opposite=lambda g:norm(g)>1e-8 and norm(finite)>1e-8 and sum(x*y for x,y in zip(g,finite))<0
 rows.append({'id':s['id'],'model':s['model'],'partial':s['partial'],'probabilities':s['probabilities'],'negative_spec_entropy':ref['loss'],'valid_mass':ref['valid_mass'],'finite_gradient':finite,'source_gradient':source,'corrected_gradient':corrected,'valid_mass_gradient':z,'source_max_abs_error':max(abs(x-y) for x,y in zip(source,finite)),'corrected_max_abs_error':max(abs(x-y) for x,y in zip(corrected,finite)),'source_pass':good(source,finite),'corrected_pass':good(corrected,finite),'source_opposite_direction':opposite(source),'corrected_opposite_direction':opposite(corrected),'missing_term_identity_pass':good([x-y for x,y in zip(source,finite)],[-x for x in z])})
def aggregate(rs):return {'settings':len(rs),'source_pass':sum(r['source_pass'] for r in rs),'corrected_pass':sum(r['corrected_pass'] for r in rs),'source_opposite_direction':sum(r['source_opposite_direction'] for r in rs),'corrected_opposite_direction':sum(r['corrected_opposite_direction'] for r in rs),'source_max_abs_error':max(r['source_max_abs_error'] for r in rs),'corrected_max_abs_error':max(r['corrected_max_abs_error'] for r in rs),'missing_term_identity_pass':sum(r['missing_term_identity_pass'] for r in rs)}
summary={'scope':'Fixed designed grid of enumerable source-component models; no bug-finding performance claim','all':aggregate(rows),'all_valid':aggregate([r for r in rows if not r['partial']]),'partial_valid':aggregate([r for r in rows if r['partial']]),'by_model':{m:{'all_valid':aggregate([r for r in rows if r['model']==m and not r['partial']]),'partial_valid':aggregate([r for r in rows if r['model']==m and r['partial']])} for m in ['coin','bits','tree-depth']},'rows':rows}
p=ROOT/'results/summary.json';assert not p.exists();p.write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:summary[k] for k in ['all_valid','partial_valid']},indent=2))
