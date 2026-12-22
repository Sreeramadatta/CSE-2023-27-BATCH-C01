"""Offline, revision-aware CPU inference. No truncation or overlapping tokens."""
import hashlib
import json
import math
import os
from nlp_assets import ASSETS, OUT, LABELS, MODEL, REVISION, sha, register_snapshot


def probabilities(mapping, vector):
    if len(vector)!=3 or set(mapping.values())!=set(LABELS) or set(map(int,mapping))!={0,1,2}:
        raise ValueError("Expected exactly three financial sentiment labels")
    result={name:float(vector[int(idx)]) for idx,name in mapping.items()}
    if not all(math.isfinite(x) and 0<=x<=1 for x in result.values()) or abs(sum(result.values())-1)>1e-5:
        raise ValueError("Invalid probabilities")
    return dict(**result,label=max(result,key=result.get))


def split_ids(ids,limit):
    if limit<=0: raise ValueError("Invalid token budget")
    return [ids[start:start+limit] for start in range(0,len(ids),limit)]


def aggregate(rows):
    n=len(rows)
    out={"chunk_count":n}
    for name in LABELS:
        out["mean_"+name]=sum(r[name] for r in rows)/n if n else None
        out[name+"_share"]=sum(r["label"]==name for r in rows)/n if n else None
    out["polarity"]=out["mean_positive"]-out["mean_negative"] if n else None
    return out


class Finbert:
    def __init__(self,limit=192,batch=4,threads=4):
        os.environ["HF_HUB_OFFLINE"]="1"
        os.environ["TOKENIZERS_PARALLELISM"]="false"
        import torch
        from transformers import AutoTokenizer,AutoModelForSequenceClassification
        self.torch=torch
        torch.set_num_threads(threads)
        register_snapshot()
        meta=json.loads((ASSETS/"checkpoint.json").read_text("utf8"))
        if (meta["model"]!=MODEL or meta["revision"]!=REVISION or
            meta["license"]!="cc-by-nc-sa-4.0" or meta["weight"]!="model.safetensors" or
            sha(ASSETS/meta["weight"])!=meta["sha256"]):
            raise ValueError("Unexpected model")
        self.revision=meta["revision"]
        self.tokenizer=AutoTokenizer.from_pretrained(ASSETS,local_files_only=True,trust_remote_code=False)
        self.model=AutoModelForSequenceClassification.from_pretrained(
            ASSETS,local_files_only=True,trust_remote_code=False,use_safetensors=True).to("cpu").eval()
        self.mapping=self.model.config.id2label
        self.limit=min(limit,self.tokenizer.model_max_length,self.model.config.max_position_embeddings)
        self.batch=batch
        if batch<1 or self.limit<=self.tokenizer.num_special_tokens_to_add(False):
            raise ValueError("Invalid batch or sequence length")
        self.cache=OUT/"inference"
        self.cache.mkdir(exist_ok=True)
        self.hits=0

    def chunks(self,text):
        enc=self.tokenizer(text,add_special_tokens=False,return_offsets_mapping=True,truncation=False)
        pos=0
        for ids in split_ids(enc.input_ids,self.limit-self.tokenizer.num_special_tokens_to_add(False)):
            start=enc.offset_mapping[pos][0]
            pos+=len(ids)
            end=enc.offset_mapping[pos-1][1]
            yield text[start:end],self.tokenizer.build_inputs_with_special_tokens(ids)

    def infer(self,batch):
        inputs=self.tokenizer.pad([{"input_ids":x} for x in batch],padding=True,return_tensors="pt")
        if inputs["input_ids"].size(1)>self.limit:
            raise ValueError("Token limit exceeded")
        with self.torch.inference_mode():
            vectors=self.model(**inputs).logits.softmax(dim=1).tolist()
        return [probabilities(self.mapping,v) for v in vectors]

    def predict(self,inputs):
        paths=[self.cache/(hashlib.sha256(json.dumps([MODEL,self.revision,ids]).encode()).hexdigest()+".json") for ids in inputs]
        missing={p:ids for p,ids in zip(paths,inputs) if not p.exists()}
        self.hits+=len(paths)-len(missing)
        todo=list(missing)
        for i in range(0,len(todo),self.batch):
            group=todo[i:i+self.batch]
            values=self.infer([missing[p] for p in group])
            for p,v in zip(group,values,strict=True):
                temp=p.with_suffix(".tmp")
                temp.write_text(json.dumps(v),"utf8")
                temp.replace(p)
        output=[]
        for path in paths:
            saved=json.loads(path.read_text("utf8"))
            output.append(probabilities(self.mapping,[saved[self.mapping[i]] for i in range(3)]))
        return output
