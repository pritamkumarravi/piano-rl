"""Backfill a completed pilot into W&B without retraining. Safe to rerun."""
import json
from pathlib import Path
import wandb
ROOT=Path(__file__).resolve().parents[1]
RUN_DIR=ROOT/'runs/qwen35-4b-sft-pilot'
config=json.loads((ROOT/'runs/pilot_config.json').read_text())
state_path=ROOT/'runs/wandb_sync.json'
state=json.loads(state_path.read_text()) if state_path.exists() else {}
run=wandb.init(project='piano-rl',name='qwen35-4b-sft-pilot',id=state.get('id'),resume='allow',config=config,settings=wandb.Settings(disable_git=True))
last=state.get('last_step',-1)
for line in (RUN_DIR/'metrics.jsonl').read_text().splitlines():
 metrics=json.loads(line);step=metrics.pop('step')
 if step>last: run.log(metrics,step=step);last=step
for name in ['baseline','after-sft']:
 path=ROOT/'runs'/name/'summary.json'
 if path.exists():
  result=json.loads(path.read_text());run.summary[f'{name}/execution_valid_rate']=result['valid']/result['n'];run.summary[f'{name}/exact_event_accuracy']=result['correct']/result['n'];run.summary[f'{name}/n']=result['n']
  for family in ['sequence','reverse','transpose','midi_to_strudel']:
   run.summary[f'{name}/{family}/accuracy']=result[family]['correct']/result[family]['n']
checkpoints=[json.loads(l) for l in (RUN_DIR/'checkpoints.jsonl').read_text().splitlines()]
run.summary['final_sampler_checkpoint']=checkpoints[-1]['sampler_path']
run.summary['evaluation_scope']='Small IID procedural Strudel pilot, not a musical quality benchmark'
state={'id':run.id,'url':run.url,'last_step':last}
state_path.write_text(json.dumps(state,indent=2));print(json.dumps(state),flush=True)
run.finish()
