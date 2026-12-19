"""Hash cross-check scattered source folders and the separate prototype branch."""
import ast,collections,hashlib,json,subprocess
from pathlib import Path
out=Path(__file__).parent/'evidence';known=json.loads((out/'files.json').read_text());byhash=collections.defaultdict(list)
for r in known:byhash[r['sha256']].append(r['path'])
roots=[Path('C:/Users/jtani/.gemini/antigravity/scratch')/name for name in ['ampacity','soil_review_package','soil-heat-forecasting']]
roots.append(Path('C:/Users/jtani/Documents/Codex/2026-12-17/c-users-jtani-gemini-antigravity-scratch/work/soilsens-ui/soilsens_api'))
rows=[];summary=[];unmatched=[]
for root in roots:
    if not root.exists():summary.append(dict(root=str(root),exists=False));continue
    result=subprocess.run(['rg','--files','--hidden','-g','*.py','-g','!**/.git/**','-g','!**/.venv/**','-g','!**/venv/**','-g','!**/__pycache__/**','-g','!**/node_modules/**',str(root)],capture_output=True,text=True)
    paths=[Path(p) for p in result.stdout.splitlines()];same=0;unique=set();issues=[]
    for path in paths:
        data=path.read_bytes();sha=hashlib.sha256(data).hexdigest();matches=byhash.get(sha,[]);same+=bool(matches);unique.add(sha)
        row=dict(root=str(root),path=str(path),sha256=sha,identical_to_correction_branch=bool(matches),example_match=matches[0] if matches else None)
        rows.append(row)
        if not matches:
            try:
                source=data.decode('utf-8-sig');tree=ast.parse(source);n=sum(isinstance(v,ast.Constant) and not isinstance(v.value,bool) and isinstance(v.value,(int,float)) for v in ast.walk(tree));defs=[]
                for node in ast.walk(tree):
                    if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                        defs.append(dict(name=node.name,line=node.lineno,defaults=[ast.unparse(v) for v in node.args.defaults]))
                unmatched.append(dict(path=str(path),numeric_literals=n,functions=defs))
            except Exception as e:issues.append(dict(path=str(path),error=str(e)))
    summary.append(dict(root=str(root),exists=True,python_files=len(paths),unique_source_hashes=len(unique),identical_files_to_correction_branch=same,unmatched_files=len(paths)-same,parse_issues=issues))
(out/'scattered_source_comparison.json').write_text(json.dumps(dict(summary=summary,files=rows),indent=2),encoding='utf8')
(out/'scattered_unmatched_defaults.json').write_text(json.dumps(unmatched,indent=2),encoding='utf8')
print(json.dumps(summary,indent=2))
print('Unmatched paths:',*[v['path'] for v in unmatched[:25]],sep='\n')
