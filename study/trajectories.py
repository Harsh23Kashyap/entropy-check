from pathlib import Path
import json,math
from reference import metrics
ROOT=Path(__file__).resolve().parents[1];out=[];lo=math.log(.1/.9);hi=-lo
for model,n in [('coin',1),('bits',2),('tree-depth',3)]:
 for initial in [.2,.5,.8]:
  for arm in ['source','corrected']:
   logits=[math.log(initial/(1-initial))]*n;steps=[]
   for k in range(601):
    m=metrics(model,logits,True);gradient=m[arm+'_gradient'];steps.append({'step':k,'logits':logits.copy(),'probabilities':[1/(1+math.exp(-x)) for x in logits],'spec_entropy':-m['loss'],'valid_mass':m['valid_mass'],'gradient':gradient})
    if k<600:logits=[min(hi,max(lo,x-.3*g)) for x,g in zip(logits,gradient)]
   out.append({'model':model,'initial_probability':initial,'arm':arm,'steps':steps})
p=ROOT/'results/reference-trajectories.json';assert not p.exists();p.write_text(json.dumps({'scope':'Deterministic Python exact-expectation reference trajectories, not stochastic native training or Etna bug finding','learning_rate':.3,'steps':600,'probability_bounds':[.1,.9],'trajectories':out},indent=2)+'\n');print('Saved18 registered reference trajectories with601 states each')
