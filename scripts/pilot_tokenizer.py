"""Load the official text tokenizer backend without importing all Transformers models."""
from functools import cache
import json
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer
from tinker_cookbook.tokenizer_utils import register_tokenizer
MODEL='Qwen/Qwen3.5-4B'
REVISION='851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a'
class TextTokenizer:
 def __init__(self):
  path=hf_hub_download(MODEL,'tokenizer.json',revision=REVISION)
  self.backend_tokenizer=Tokenizer.from_file(path)
  cfg=json.load(open(hf_hub_download(MODEL,'tokenizer_config.json',revision=REVISION)))
  eos=cfg['eos_token']; eos=eos['content'] if isinstance(eos,dict) else eos
  self.eos_token_id=self.backend_tokenizer.token_to_id(eos)
  self.name_or_path=MODEL
 def encode(self,text,add_special_tokens=False,**kwargs):return self.backend_tokenizer.encode(text,add_special_tokens=add_special_tokens).ids
 def decode(self,tokens,skip_special_tokens=False,**kwargs):return self.backend_tokenizer.decode(list(tokens),skip_special_tokens=skip_special_tokens)
 def get_vocab(self):return self.backend_tokenizer.get_vocab()
 def convert_tokens_to_ids(self,token):return self.backend_tokenizer.token_to_id(token)
 def __len__(self):return self.backend_tokenizer.get_vocab_size()
@cache
def load():return TextTokenizer()
def register():register_tokenizer(MODEL,load)
