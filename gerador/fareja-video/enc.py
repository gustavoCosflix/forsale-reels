import torch,sys,json
from transformers import AutoTokenizer,UMT5EncoderModel
P=json.load(open('prompts.json'));t=AutoTokenizer.from_pretrained('tok')
m=UMT5EncoderModel.from_pretrained('te',dtype=torch.bfloat16,low_cpu_mem_usage=True).eval()
import os
print('shared',m.get_input_embeddings().weight.float().std().item(),m.encoder.embed_tokens.weight.float().std().item())
with torch.no_grad():
  for k,p in P.items():
    x=t(p,padding='max_length',max_length=512,truncation=True,return_tensors='pt');n=int(x.attention_mask.sum())
    e=m(x.input_ids,attention_mask=x.attention_mask).last_hidden_state;e[:,n:]=0;torch.save(e,f'e_{k}.pt');print(k,n,e.std().item())
