"""Independent finite distribution and dual-number recurrence, no native imports."""
import math

def probabilities(model,logits):
 p=[1/(1+math.exp(-x)) for x in logits];n=len(p)
 def add(a,b):return a[0]+b[0],[x+y for x,y in zip(a[1],b[1])]
 def neg(a):return -a[0],[-x for x in a[1]]
 def mul(a,b):return a[0]*b[0],[x*b[0]+y*a[0] for x,y in zip(a[1],b[1])]
 def const(x):return x,[0.]*n
 weights=[(v,[v*(1-v) if i==j else 0. for j in range(n)]) for i,v in enumerate(p)]
 if model=='coin':return [add(const(1),neg(weights[0])),weights[0]]
 if model=='bits':
  out=[]
  for value in range(4):
   q=const(1)
   for i,w in enumerate(weights):q=mul(q,w if value&(1<<(1-i)) else add(const(1),neg(w)))
   out.append(q)
  return out
 if model=='tree-depth':
  previous=[const(1)]
  for d,w in enumerate(weights,1):
   current=[w]
   for k in range(1,d+1):
    hi=const(0);lo=const(0)
    for a in previous[:k]:hi=add(hi,a)
    for a in previous[:k-1]:lo=add(lo,a)
    diff=add(mul(hi,hi),neg(mul(lo,lo)));current.append(mul(add(const(1),neg(w)),diff))
   previous=current
  return previous
 raise ValueError(model)

def valid(model,value):return value==1 if model=='coin' else value in (1,2) if model=='bits' else value>=2

def metrics(model,logits,partial):
 distribution=probabilities(model,logits);n=len(logits);loss=0.;mass=0.;source=[0.]*n;corrected=[0.]*n;mass_gradient=[0.]*n
 for i,(p,dp) in enumerate(distribution):
  if partial and not valid(model,i):continue
  lp=math.log(p);loss+=p*lp;mass+=p
  for j in range(n):source[j]+=lp*dp[j];corrected[j]+=(lp+1)*dp[j];mass_gradient[j]+=dp[j]
 return {'loss':loss,'valid_mass':mass,'source_gradient':source,'corrected_gradient':corrected,'valid_mass_gradient':mass_gradient,'distribution':[x[0] for x in distribution]}

def finite_gradient(model,logits,partial,h=1e-6):
 out=[]
 for j in range(len(logits)):
  hi=logits.copy();lo=logits.copy();hi[j]+=h;lo[j]-=h;out.append((metrics(model,hi,partial)['loss']-metrics(model,lo,partial)['loss'])/(2*h))
 return out
