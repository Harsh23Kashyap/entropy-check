# Entropy Check: account for the valid probability mass

The released Loaded Dice specification-entropy estimator matched the exact objective gradient in all39 all-valid controls, but not in38 of39 partial-validity settings. Adding the derivative of valid probability mass reconciled all78 settings with an independent finite-difference reference.

This is a numerical component audit on small enumerable distributions, not a reproduction of Etna bug-finding results or a claim of improved bug-finding speed.

## What was checked

The paper defines unnormalized specification entropy over valid outcomes. Writing its negative as a loss,

`L(theta) = sum over valid x of p_theta(x) * log p_theta(x)`

its derivative is

`grad L = sum over valid x of p_theta(x) * (log p_theta(x) + 1) * grad log p_theta(x)`.

Let `Z(theta)` be the total probability of valid outcomes. The added `+1` term sums to `grad Z`. It vanishes when all outcomes are valid, but need not vanish over a subset whose probability changes with the parameters. This is the derivative of the stated unnormalized objective; conditional entropy normalized by valid mass would be a different objective.

The pinned source method multiplies each accepted sample's symbolic log probability by its current numeric log probability. The audit calls that complete, unchanged method through a deterministic one-outcome sampler adapter, then weights every outcome's derivative by its exact native probability. This computes the estimator's expectation without Monte Carlo error. Its loss arithmetic is unchanged, but this is not the original end-to-end sampler pipeline.

## Registered result

| Condition | Settings | Source gradient passes | Corrected gradient passes | Source opposite direction |
|---|---:|---:|---:|---:|
| Every outcome valid |39|39|39|0|
| Only selected outcomes valid |39|1|39|5|

A pass uses absolute tolerance1e-6 plus relative tolerance1e-5 against centered finite differences with logit step1e-6. No population confidence interval is assigned to this fixed grid. The largest source error was0.250000000012 per logit coordinate; the largest corrected error across all settings was1.78e-10. The source-minus-reference difference matched `-grad Z` in all78 settings.

Partial-validity results by model:

| Model | Valid subset | Source passes | Corrected passes | Source opposite direction |
|---|---|---:|---:|---:|
| Bernoulli |true|0/3|3/3|2|
| Two independent bits |exactly one bit set|1/9|9/9|0|
| Upstream bounded tree's depth |depth at least2|0/27|27/27|3|

The tree model uses the upstream demo's original type, depth, generator and size-dependent weight-registration definitions, at maximum depth3. It audits the distribution of the depth feature, not full tree-value entropy or BST invariant satisfaction. An independent checker explicitly enumerates all26 binary tree shapes rather than using the native BDD or the main reference's CDF recurrence.

## A concrete sign disagreement

For a Bernoulli outcome with probability.5 and only `true` valid, the negative specification entropy is−0.34657359. With respect to the probability's logit:

- Native source expected gradient:−0.1732867951.
- Finite-difference reference:+0.0767132049.
- Native validity-mass derivative:+0.25.
- Corrected gradient:+0.0767132049.

Since optimization minimizes the loss, the source and reference point in opposite update directions here. This example concerns the restricted-entropy objective; maximizing validity alone is a separate goal.

## Secondary exact-expectation paths

All18 registered Python reference paths were retained: three models, three initial probabilities and source/corrected updates,600 steps at learning rate.3, bounded to probabilities[.1,.9]. These are deterministic reference calculations, not native stochastic training runs.

For the single-valid-outcome Bernoulli, corrected paths approach probability `1/e`, maximizing the stated objective, whereas source-formula paths reach the upper bound. For the tree-depth feature, corrected final restricted entropy was about.735759 versus.720425 for the source-formula paths, with lower valid mass. The two-bit paths provide a useful negative control: both formulas approach essentially the same entropy. The correction does not imply a universal optimization or bug-finding advantage.

## Evidence and limits

- Full28-page author-hosted paper read, all1604 extracted layout lines, plus appendices A–E of the earlier35-page arXiv version, lines1540–1819.
- Pinned Alea loaded-dice branch `fdc3ab864f4579918f2ef5a527e9c86b6866ab55`, Apache2.0. This is the branch's known-relevant revision, not a claim to have rerun the original Zenodo artifact.
- Protocol commit015b301, implementation commitsb78c23b/95b8b1d, complete execution freeze fbe7607, all before the first primary grid run.
- Official Julia1.11.9 archive SHA256 verified; dependency resolution and source hashes recorded. The private depot, Python environment and runtime copy do not alter the original source checkout.
- Native controls checked all three distributions and an elementary derivative before scoring. The tree's initial histogram matched[.5,.125,.0703125,.3046875].
- All78 native settings and300 outcome-gradient records completed; an append-only journal equals the final output. First outputs sealed before analysis. Fresh native execution reproduced the complete output byte for byte: all3390 numeric fields matched exactly, within the preregistered tolerance.
- Independent explicit-enumeration/finite-difference checker verified all settings and10,818 reference trajectory states. A supplementary checker verified all78 detailed rows and nine aggregate blocks, including directions and maximum errors.

No Etna bug-finding task, Monte Carlo variance comparison, full upstream sampler pipeline, runtime speedup or maintainer validation has run. The all-valid controls passing and the two-bit reference paths tying are part of the result. A useful next experiment would test a preregistered correction within the full sampling workflow on natural benchmark generators, including training variance, validity and actual bug-finding cost.

## Application under construction

The planned review tool will expose the native gradient evidence, all-valid controls and reference trajectories, with source-bound exports. Live small-model calculations must be labeled separately from saved native observations. The website and public repository have not yet been published.

Sources: Ryan Tjoa, Poorva Garg, Harrison Goldstein, Todd Millstein, Benjamin C. Pierce and Guy Van den Broeck, *Tuning Random Generators*, OOPSLA2025. [Paper](https://web.cs.ucla.edu/~todd/research/oopsla25a.pdf), [appendices in arXiv v1](https://arxiv.org/abs/2508.14394v1), [original code](https://github.com/Tractables/Alea.jl/tree/loaded-dice). Retain the Apache license and original attribution when reusing source components.
