"""Execution-based pilot evaluation with fixed prompts and identical decoding settings."""
import argparse,asyncio,json,subprocess
from pathlib import Path
import tinker
from tinker_cookbook import renderers
from tinker_cookbook.tokenizer_utils import get_tokenizer
from pilot_tokenizer import register
register()
ROOT=Path(__file__).resolve().parents[1]
MODEL='Qwen/Qwen3.5-4B'

async def main():
 p=argparse.ArgumentParser();p.add_argument('--checkpoint');p.add_argument('--name',required=True);p.add_argument('--limit',type=int,default=16);p.add_argument('--offset',type=int,default=0);args=p.parse_args()
 if args.offset<0 or args.limit<1: p.error('offset must be nonnegative and limit must be positive')
 tokenizer=get_tokenizer(MODEL);renderer=renderers.get_renderer('qwen3_5_disable_thinking',tokenizer)
 service=tinker.ServiceClient()
 client=await service.create_sampling_client(base_model=MODEL,model_path=args.checkpoint)
 rows=[json.loads(l) for l in (ROOT/'data/test.jsonl').read_text().splitlines()][args.offset:args.offset+args.limit]
 if not rows: p.error('Requested test slice is empty')
 sem=asyncio.Semaphore(4)
 async def sample(row):
  async with sem:
   prompt=renderer.build_generation_prompt(row['messages'][:-1])
   result=await client.sample_async(prompt=prompt,num_samples=1,sampling_params=tinker.SamplingParams(max_tokens=256,temperature=0,stop=renderer.get_stop_sequences()))
   msg,_=renderer.parse_response(result.sequences[0].tokens)
   content=msg['content']
   if not isinstance(content,str): content=str(content)
   return {'id':row['id'],'family':row['family'],'response':content,'expected':row['expected'],'output_tokens':len(result.sequences[0].tokens)}
 outputs=await asyncio.gather(*(sample(row) for row in rows))
 # Do not silently fix invalid generations; code fences and unsupported code count as failures.
 proc=subprocess.run(['node',str(ROOT/'scripts/execute.mjs')],input=''.join(json.dumps({'code':r['response']})+'\n' for r in outputs),text=True,capture_output=True,timeout=60,check=True)
 graded=[json.loads(l) for l in proc.stdout.splitlines()]
 assert len(graded)==len(outputs)
 for row,g in zip(outputs,graded):
  row['execution']=g; row['correct']=g.get('ok',False) and g.get('events')==row['expected']
 summary={'model':MODEL,'checkpoint':args.checkpoint,'n':len(outputs),'valid':sum(g.get('ok',False) for g in graded),'correct':sum(r['correct'] for r in outputs),'output_tokens':sum(r['output_tokens'] for r in outputs),'temperature':0,'max_tokens':256,'scope':'IID procedural pilot; no aesthetic quality claim','offset':args.offset}
 for family in sorted(set(r['family'] for r in outputs)):
  members=[r for r in outputs if r['family']==family];summary[family]={'correct':sum(r['correct'] for r in members),'n':len(members)}
 dest=ROOT/'runs'/args.name;dest.mkdir(parents=True,exist_ok=False)
 (dest/'outputs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in outputs))
 (dest/'summary.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':asyncio.run(main())
