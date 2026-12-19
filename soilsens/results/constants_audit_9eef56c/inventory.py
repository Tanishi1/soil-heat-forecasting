"""Read-only inventory of numeric choices; never imports or mutates research code."""
import argparse, ast, collections, csv, hashlib, json, subprocess
from pathlib import Path

p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
paths=subprocess.check_output(['git','ls-files','-z'],cwd=a.repo).decode().split('\0')
rows=[];files=[];errors=[]
def scope(path):
    if path.startswith(('research/','results/','soilsens/results/','proposal/results/')):return 'historical_or_evidence'
    if '/tests/' in path or Path(path).name.startswith('test_'):return 'test'
    if path.startswith(('soilsens/src/','src/')):return 'scientific_library'
    if path.startswith(('soilsens/scripts/','soilsens/experiments/','scripts/','proposal/code/','SoilSens_Ampacity_Dataset/scripts/')):return 'runner_or_research'
    return 'other'
for rel in paths:
    if not rel.endswith('.py'):continue
    path=a.repo/rel
    try:
        source=path.read_text(encoding='utf-8-sig');tree=ast.parse(source)
    except Exception as e:errors.append({'path':rel,'error':str(e)});continue
    parents={child:node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    lines=source.splitlines();count=0
    for node in ast.walk(tree):
        if not isinstance(node,ast.Constant) or isinstance(node.value,bool) or not isinstance(node.value,(int,float,complex)):continue
        count+=1;parent=parents.get(node);stmt=parent;ctx=[];fn=''
        while stmt is not None:
            if isinstance(stmt,(ast.FunctionDef,ast.AsyncFunctionDef)) and not fn:fn=stmt.name
            if isinstance(stmt,ast.stmt) and not isinstance(stmt,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                if not ctx:ctx=[stmt.lineno,stmt.end_lineno]
            stmt=parents.get(stmt)
        lo,hi=ctx or [node.lineno,node.end_lineno]
        rows.append(dict(path=rel,scope=scope(rel),line=node.lineno,function=fn,value=repr(node.value),literal=ast.get_source_segment(source,node),statement='\n'.join(lines[lo-1:min(hi,lo+9)])))
    files.append(dict(path=rel,scope=scope(rel),lines=len(lines),numeric_literals=count,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
with (a.out/'numeric_literals.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(a.out/'files.json').write_text(json.dumps(files,indent=2),encoding='utf-8')
counts={s:{'files':sum(f['scope']==s for f in files),'lines':sum(f['lines'] for f in files if f['scope']==s),'numeric_literals':sum(f['numeric_literals'] for f in files if f['scope']==s)} for s in sorted({f['scope'] for f in files})}
summary=dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=a.repo,text=True).strip(),counts=counts,parse_errors=errors,method='Every tracked Python source parsed, numeric literals with statement/function context. Inventory is not evidence that each choice is justified; historical snapshots are distinguished from executable libraries/runners.')
(a.out/'inventory_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
