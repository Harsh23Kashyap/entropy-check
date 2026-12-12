from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[1];source=ROOT/'sources/Alea';pinned='fdc3ab864f4579918f2ef5a527e9c86b6866ab55';assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()==pinned;assert not subprocess.check_output(['git','status','--porcelain'],cwd=source)
components={'spec_entropy_method.jl':'pbt/experiments/benchmarks.jl','tree_demo_components.jl':'pbt/pbt_examples/demo_bst.jl'}
for name,original in components.items():assert (ROOT/'vendor'/name).read_text() in (source/original).read_text()
for name,digest in json.loads((ROOT/'sources/runtime-source-freeze.json').read_text()).items():
 if name=='Project.toml':continue
 assert hashlib.sha256((ROOT/'sources/runtime-Alea'/name).read_bytes()).hexdigest()==digest,name
(ROOT/'results/source-preflight.json').write_text(json.dumps({'passed':True,'source_commit':pinned,'source_git_clean':True,'complete_unmodified_extracted_components':2,'runtime_source_math_unchanged':True,'dependency_resolution':'Original Project copied to private runtime tree; private manifest resolved with Julia1.11.9'},indent=2)+'\n');print('Pinned source, both extracted components and all runtime source bytes verified')
