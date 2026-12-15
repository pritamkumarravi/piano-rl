import json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
rows=[json.loads(l) for p in sorted((root/'data').glob('*.jsonl')) for l in p.read_text().splitlines()]
p=subprocess.run(['node',str(root/'scripts/execute.mjs')],input=''.join(json.dumps({'code':r['messages'][-1]['content']})+'\n' for r in rows),text=True,capture_output=True,check=True,timeout=60)
results=[json.loads(l) for l in p.stdout.splitlines()]
assert len(results)==len(rows)
for row,out in zip(rows,results):
 assert out['ok'],(row['id'],out)
 assert out['events']==row['expected'],(row['id'],out,row['expected'])
print(f'PASS: {len(rows)} programs execute and match independent expected pitch/onset/duration events.')
