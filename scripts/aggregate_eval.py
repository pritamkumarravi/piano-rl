"""Combine nonoverlapping pilot evaluation shards without resampling."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for name in ['baseline','after-sft']:
 paths=[ROOT/'runs'/part for part in [name,name+'-remaining']]
 summaries=[json.loads((p/'summary.json').read_text()) for p in paths]
 rows=[json.loads(line) for p in paths for line in (p/'outputs.jsonl').read_text().splitlines()]
 test=[json.loads(line) for line in (ROOT/'data/test.jsonl').read_text().splitlines()]
 assert len({r['id'] for r in rows})==len(rows)==len(test)==32
 assert {r['id'] for r in rows}=={r['id'] for r in test}
 for key in ['model','checkpoint','temperature','max_tokens']:
  assert all(s[key]==summaries[0][key] for s in summaries)
 result={k:summaries[0][k] for k in ['model','checkpoint','temperature','max_tokens','scope']}
 result.update(n=len(rows),valid=sum(r['execution']['ok'] for r in rows),correct=sum(r['correct'] for r in rows),output_tokens=sum(r['output_tokens'] for r in rows),sources=[p.name for p in paths])
 for family in sorted({r['family'] for r in rows}):
  members=[r for r in rows if r['family']==family];result[family]={'n':len(members),'correct':sum(r['correct'] for r in members)}
 dest=ROOT/'runs'/(name+'-full');dest.mkdir(exist_ok=True)
 (dest/'outputs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
 (dest/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
 print(name,json.dumps(result))
