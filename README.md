# Entropy Check

An independent source-component audit inspired by **Tuning Random Generators: Property-Based Testing as Probabilistic Programming** (Tjoa et al., OOPSLA 2025).

[Interactive review desk](https://harsh23kashyap.github.io/entropy-check/)

The complete pinned Alea.jl `SpecEntropy` method was executed with Julia 1.11.9, actual BDDs/autodiff and a deterministic single-outcome sampler replay adapter. Exact enumeration isolates the expected loss gradient. This is not the full original sampling pipeline or the paper's Etna benchmark.

On a designed 78-setting grid, the source matches all 39 all-valid controls and 1/39 partial-valid settings. Adding the conventional validity-mass derivative matches all 78. Five partial-valid source gradients point in the opposite direction. No claim about improved bug finding, speed or general framework validity follows. The tree model studies a depth feature, not full tree-value entropy.

Read [FINDINGS.md](FINDINGS.md), [PAPER_NOTES.md](PAPER_NOTES.md) and [study/PROTOCOL.md](study/PROTOCOL.md) for scope, reading coverage and limits. The first native results, append-only journal, fresh replay, independent checks and deterministic reference trajectories are preserved in `results/`.

## Inspect the recorded evidence

Python 3.12 is sufficient for the independent recorded-evidence checks; they do not install Julia or rerun native execution.

```sh
python3 study/check_seals.py
python3 study/check_results.py
python3 study/check_summary_details.py
python3 study/check_site.py
python3 -m http.server 8000 --directory website
```

Open http://localhost:8000. There is no build step, backend or external web dependency. Review notes stay in browser storage; exports include source-bound records and limits. Clear browser storage to remove local notes.

## Repeat the native component execution

The setup used the official macOS ARM64 Julia 1.11.9 binary (release hash in `environment/PROVENANCE.json`). Obtain the appropriate official Julia runtime for your platform. The manifest is an isolated dependency resolution from this study, not the paper's original environment. Native setup may compile hundreds of dependencies and take several minutes.

1. Clone `https://github.com/Tractables/Alea.jl` into `sources/Alea` and check out `fdc3ab864f4579918f2ef5a527e9c86b6866ab55`.
2. Create `sources/runtime-Alea`; copy the original source tree `sources/Alea/src` into it unchanged. Copy the committed `environment/Project.toml` and `environment/Manifest.toml` into that directory.
3. Copy `environment/RUNTIME_SOURCE_HASHES.json` to `sources/runtime-source-freeze.json` so the source-fidelity checker has its frozen comparison inventory. Set an isolated `JULIA_DEPOT_PATH` if desired. Run `julia --project=sources/runtime-Alea -e 'using Pkg; Pkg.instantiate()'`. The manifest includes the upstream dependency overrides. See `environment/PROVENANCE.json` and `environment/SOURCE_HASHES.json` for recorded configuration.
4. Run `python3 study/check_sources.py` to check the original pin, extracted methods and runtime source fidelity.
5. Run `julia --project=sources/runtime-Alea study/preflight.jl` and then `julia --project=sources/runtime-Alea study/native.jl /absolute/path/to/new-results.json`.

Use a new output path. The native runner refuses to overwrite an existing output or journal. `RUN_FREEZE.json` protects the original inputs, `FIRST_RESULTS.json` the first native artifacts, `ANALYSIS_SEAL.json` the first analysis and paths, and `EVIDENCE_SEAL.json` the later evidence. Do not rewrite a seal to make a failure disappear. The saved fresh native replay is byte-identical to the first result on the recorded environment; other platforms may differ numerically.

The optional `study/trajectories.py` produces deterministic Python exact-expectation paths, not measured native training. Its saved output is already sealed. Original stochastic training, Monte Carlo variance and Etna bug-finding evaluation were not run.

## Attribution

Paper: https://web.cs.ucla.edu/~todd/research/oopsla25a.pdf

Source: https://github.com/Tractables/Alea.jl/tree/fdc3ab864f4579918f2ef5a527e9c86b6866ab55

The two vendored source components retain Alea's Apache 2.0 license in `vendor/LICENSE`. `vendor/SOURCE.json` records their provenance. This independent audit is not affiliated with or endorsed by the paper's authors.
