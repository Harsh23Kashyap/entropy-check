"""Independent enumeration audit, without the analyzer or dual-number reference."""
from pathlib import Path
import itertools,json,math,hashlib
ROOT=Path(__file__).resolve().parents[1]
def trees(depth):
 if depth==0:return [None]
 smaller=trees(depth-1);return [None]+[(a,b) for a in smaller for b in smaller]
SHAPES=trees(3);assert len(SHAPES)==26
height=lambda t:0 if t is None else 1+max(height(t[0]),height(t[1]))
def distribution(model,logits):
 p=[1/(1+math.exp(-x)) for x in logits]
 if model=='coin':return [1-p[0],p[0]]
 if model=='bits':return [math.prod(p[j] if v&(1<<(1-j)) else 1-p[j] for j in range(2)) for v in range(4)]
 def tree_probability(t,d):
  if d==0:assert t is None;return 1.
  return p[d-1] if t is None else (1-p[d-1])*tree_probability(t[0],d-1)*tree_probability(t[1],d-1)
 out=[0.]*4
 for t in SHAPES:out[height(t)]+=tree_probability(t,3)
 return out

def included(model,i,partial):return not partial or (i==1 if model=='coin' else i in [1,2] if model=='bits' else i>=2)
def values(model,logits,partial):
 ps=distribution(model,logits);mask=[included(model,i,partial) for i in range(len(ps))];return sum(p*math.log(p) for p,v in zip(ps,mask) if v),sum(p for p,v in zip(ps,mask) if v),ps

def numerical(model,logits,partial):
 h=1e-6;gradient=[];zgradient=[];pgrad=[]
 for j in range(len(logits)):
  hi=logits.copy();lo=logits.copy();hi[j]+=h;lo[j]-=h;a=values(model,hi,partial);b=values(model,lo,partial);gradient.append((a[0]-b[0])/(2*h));zgradient.append((a[1]-b[1])/(2*h));pgrad.append([(x-y)/(2*h) for x,y in zip(a[2],b[2])])
 return gradient,zgradient,pgrad

def near(a,b):return abs(a-b)<=1e-6+1e-5*abs(b)
if __name__=='__main__':
 for seal in ['RUN_FREEZE.json','FIRST_RESULTS.json','ANALYSIS_SEAL.json']:
  for name,digest in json.loads((ROOT/seal).read_text()).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,(seal,name)
 raw=json.loads((ROOT/'results/first-native.json').read_text());summary=json.loads((ROOT/'results/summary.json').read_text());settings=json.loads((ROOT/'data/settings.json').read_text());assert len(raw['rows'])==len(summary['rows'])==len(settings)==78
 checked=0
 for setting,native,row in zip(settings,raw['rows'],summary['rows']):
  assert setting['id']==native['id']==row['id'];model=setting['model'];partial=setting['partial'];logits=[math.log(p/(1-p)) for p in setting['probabilities']];loss,mass,ps=values(model,logits,partial);grad,zgrad,pgrad=numerical(model,logits,partial);assert abs(sum(ps)-1)<1e-12
  expected=[0.]*len(logits)
  for i,outcome in enumerate(native['outcomes']):
   assert near(outcome['probability'],ps[i]);assert outcome['valid']==included(model,i,partial);score=[pgrad[j][i]/ps[i] for j in range(len(logits))];assert all(near(a,b) for a,b in zip(outcome['score_gradient'],score));source=[math.log(ps[i])*x if outcome['valid'] else 0. for x in score];assert all(near(a,b) for a,b in zip(outcome['source_loss_gradient'],source));expected=[a+ps[i]*b for a,b in zip(expected,source)];checked+=1
  assert all(near(a,b) for a,b in zip(native['source_expected_loss_gradient'],expected));assert all(near(a,b) for a,b in zip(native['valid_mass_gradient'],zgrad));assert near(native['valid_mass'],mass)
  source_ok=all(near(a,b) for a,b in zip(native['source_expected_loss_gradient'],grad));corrected_ok=all(near(a,b) for a,b in zip(native['corrected_expected_loss_gradient'],grad));assert row['source_pass']==source_ok and row['corrected_pass']==corrected_ok;assert near(row['negative_spec_entropy'],loss)
 for label,subset in [('all',summary['rows']),('all_valid',[r for r in summary['rows'] if not r['partial']]),('partial_valid',[r for r in summary['rows'] if r['partial']])]:
  block=summary[label];assert block['settings']==len(subset)
  for field in ['source_pass','corrected_pass','source_opposite_direction','corrected_opposite_direction','missing_term_identity_pass']:assert block[field]==sum(r[field] for r in subset)
 trajectories=json.loads((ROOT/'results/reference-trajectories.json').read_text())['trajectories'];assert len(trajectories)==18;states=0
 for trajectory in trajectories:
  steps=trajectory['steps'];assert len(steps)==601
  for i,step in enumerate(steps):
   assert step['step']==i;model=trajectory['model'];logits=step['logits'];loss,mass,ps=values(model,logits,True);g,z,pgrad=numerical(model,logits,True);source=[sum(math.log(p)*pgrad[j][v] for v,p in enumerate(ps) if included(model,v,True)) for j in range(len(logits))];expected=source if trajectory['arm']=='source' else g;assert all(near(a,b) for a,b in zip(step['gradient'],expected));assert near(step['spec_entropy'],-loss) and near(step['valid_mass'],mass)
   if i<600:
    update=[min(math.log(9),max(-math.log(9),x-.3*d)) for x,d in zip(logits,step['gradient'])];assert max(abs(a-b) for a,b in zip(update,steps[i+1]['logits']))<1e-12
   states+=1
 (ROOT/'results/verification.json').write_text(json.dumps({'passed':True,'settings':78,'outcome_gradient_records':checked,'tree_shapes_independently_enumerated':26,'reference_trajectory_states':states,'method':'Independent explicit tree enumeration and finite differences; no analyzer or dual-number reference imports'},indent=2)+'\n');print('Independent settings, native source gradients and',states,'reference states checked')
