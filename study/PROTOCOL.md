# Prospective objective-gradient audit

## Question

Does the released specification-entropy estimator's expected gradient match the derivative of the paper's unnormalized restricted entropy objective? Does adding the exact validity-mass derivative reconcile it on small enumerable models? This is a numerical component audit, not the Etna bug-finding evaluation or a general claim about tuned-generator quality.

Use the unchanged produce_loss method for SpecEntropyLossMgr from Alea loaded-dice commit fdc3ab864f4579918f2ef5a527e9c86b6866ab55. Its own BDD probability and autodifferentiation machinery compute per-outcome gradients. A deterministic single-outcome replay adapter replaces only the sampler interface so all outcomes can be enumerated and weighted by their actual probabilities; it does not modify the method's loss arithmetic. This is not an unmodified end-to-end sampling pipeline run.

## Models and cases

Three finite distributions:

- Bernoulli, one symbolic logit; support false/true. Partial validity=true.
- Two independent symbolic bits encoded as DistUInt{2}; support0..3. Partial validity=exactly one set bit.
- Depth of the upstream demo's bounded tree generator at initial size3, with size-dependent leaf weights. Use its original depth and gen_bst functions and original register_weight! implementation. Numeric keys do not affect depth. Support0..3; partial validity=depth>=2. This audits entropy of the depth feature, not entropy of full tree values or BST invariant satisfaction.

For each logit parameter use probabilities .2,.5,.8, taking the full Cartesian product. Each setting runs both all-valid and partial-valid conditions. Total(3+9+27)*2=78 settings. No configuration selected by outcomes; these are a fixed designed grid, not a random population sample.

Before any primary grid execution, preflight must confirm official-runtime identity, source-component byte fidelity, distribution normalization, Bernoulli/bit probabilities and the tree demo's .5-weight depth histogram [.5,.125,.0703125,.3046875]. Validate a separate elementary autodiff derivative. If a model cannot pass, stop and retain the failure; resolve environment/adapter issues explicitly before scoring rather than silently omitting models.

## Registered primary comparison

We minimize negative specification entropy L=sum_valid p log p, using natural logarithms. For each outcome x, call the original method with a one-outcome replay batch and differentiate its returned loss. Weight these per-outcome gradients by p(x) to get the estimator's exact expectation. No Monte Carlo uncertainty or new source generation is involved.

Candidate correction: add grad Z(theta), where Z=sum_valid p(x), to the expected source loss gradient. This is a conventional missing-term correction hypothesis, not a novel optimizer. Obtain grad Z from the same native BDD/autodiff system.

Independent reference: implement the distribution formulas separately in Python and use centered finite differences of L with logit step1e-6. For tree depth, use the independent recurrence H_d(0)=q_d and H_d(k)=(1-q_d)*(CDF_{d-1}(k-1)^2-CDF_{d-1}(k-2)^2), H_0(0)=1. This enumerates the feature distribution, not full trees. Compare native probabilities with this reference at every setting.

Primary report all78 cases: source/corrected gradient errors against finite differences, counts passing abs tolerance1e-6 plus rel tolerance1e-5, counts with opposite gradient direction and complete all-valid versus partial-valid tables. Never omit zero-gradient settings; use absolute tolerance there. Report maximum errors, not just averages. Expected analytic identity to check independently: source-minus-reference=-grad Z. Use the same tolerances. No population confidence intervals.

## Secondary reference trajectories

After first native outputs are sealed, compute deterministic exact-expectation reference optimization paths for all three models, initialized with all probabilities .2,.5 or.8. Compare source-formula and corrected-formula updates for600 steps, learning rate.3, clipping logits to probabilities[.1,.9]. These are Python reference trajectories, not a new stochastic Loaded Dice benchmark or measured bug-finding result. Record every probability, objective, valid mass and update. Do not tune step count, learning rate or bounds after inspecting outcomes.

## Integrity and application

Freeze source, adapters, settings, primary runner and preflight before the first grid run. Refuse first-output overwrite; append each completed setting to a journal so an execution failure cannot erase completed outcomes; seal before aggregate analysis. Retain setup/control failures and document corrections. Independently verify probabilities, gradients, summary classifications and all reference trajectories from saved outputs. Fresh native execution should compare all numerical bodies at rel tolerance1e-10 and abs tolerance1e-12, keeping first results intact. Source/math changes require an explicit amendment; no result-driven tuning.

The application will display a source-bound gradient audit with all-valid controls, validity/entropy tradeoffs and clearly labeled small-model calculations. It will distinguish numerical consistency from bug-finding benefit. No full paper reproduction, real PR/workload gain, upstream report or email is authorized by this study.
