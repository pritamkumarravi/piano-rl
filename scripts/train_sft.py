"""Bounded SFT pilot: 256 examples, 2 epochs, batch 16, 32 optimizer steps."""
import asyncio, json
from pathlib import Path
import chz
from tinker_cookbook import model_info
from tinker_cookbook.supervised import train
from tinker_cookbook.supervised.data import FromConversationFileBuilder
from tinker_cookbook.supervised.types import SupervisedDatasetBuilder, ChatDatasetBuilderCommonConfig
from tinker_cookbook.renderers import TrainOnWhat
from pilot_tokenizer import register
register()
ROOT=Path(__file__).resolve().parents[1]
MODEL='Qwen/Qwen3.5-4B'

@chz.chz
class PilotData(SupervisedDatasetBuilder):
    common: ChatDatasetBuilderCommonConfig
    def __call__(self):
        from datasets import Dataset
        from tinker_cookbook.supervised.data import SupervisedDatasetFromHFDataset, conversation_to_datum
        from tinker_cookbook import renderers
        from tinker_cookbook.tokenizer_utils import get_tokenizer
        renderer=renderers.get_renderer(self.common.renderer_name,get_tokenizer(MODEL))
        def convert(row):
            return conversation_to_datum(row['messages'],renderer,self.common.max_length,TrainOnWhat.LAST_ASSISTANT_MESSAGE)
        def build(split):
            rows=[json.loads(line) for line in (ROOT/'data'/f'{split}.jsonl').read_text().splitlines()]
            return SupervisedDatasetFromHFDataset(Dataset.from_list(rows),batch_size=self.common.batch_size,map_fn=convert)
        return build('train'),build('validation')

async def main():
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--launch',action='store_true'); args=parser.parse_args()
    renderer='qwen3_5_disable_thinking'
    common=ChatDatasetBuilderCommonConfig(model_name_for_tokenizer=MODEL,renderer_name=renderer,max_length=1024,batch_size=16,train_on_what=TrainOnWhat.LAST_ASSISTANT_MESSAGE)
    builder=PilotData(common=common)
    training,validation=builder()
    lengths=[d.model_input.length for i in range(len(training)) for d in training.get_batch(i)]
    summary={'model':MODEL,'renderer':renderer,'train_examples':len(lengths),'validation_examples':32,'epochs':2,'batch_size':16,'max_steps':32,'max_sequence_length':max(lengths),'lora_rank':16,'learning_rate':0.0002,'train_sequence_tokens_per_epoch':sum(lengths)}
    print(json.dumps(summary,indent=2),flush=True)
    (ROOT/'runs').mkdir(exist_ok=True)
    (ROOT/'runs/pilot_config.json').write_text(json.dumps(summary,indent=2))
    if not args.launch: return
    config=train.Config(log_path=str(ROOT/'runs/qwen35-4b-sft-pilot'),model_name=MODEL,recipe_name='piano_sft_pilot',renderer_name=renderer,dataset_builder=builder,learning_rate=2e-4,lr_schedule='linear',lora_rank=16,num_epochs=2,max_steps=32,save_every=16,eval_every=8,session_name='piano-qwen35-4b-sft-pilot',wandb_project='piano-rl',wandb_name='qwen35-4b-sft-pilot')
    await train.main(config)

if __name__=='__main__': asyncio.run(main())
