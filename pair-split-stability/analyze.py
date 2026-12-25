"""Calibration sensitivity on preserved scores; no model inference."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[key]='2'
os.environ['TOKENIZERS_PARALLELISM']='false'
import argparse, hashlib, itertools, json, resource, time
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true');p.add_argument('--out',required=True);args=p.parse_args()
start=time.perf_counter();root=Path(__file__).resolve().parents[1];out=Path(args.out);out.mkdir(exist_ok=False)
source=root/'pair-threshold-followup/results/pair_outputs.jsonl'
rows=[json.loads(x) for x in source.read_text().splitlines() if json.loads(x)['arm']=='d1']
assert len(rows)==60 and len({r['pair'] for r in rows})==60
y=np.array([r['yes_score'] for r in rows]);n=np.array([r['no_score'] for r in rows]);original=np.array([r['original'] for r in rows]);types=sorted({r['type'] for r in rows});groups={t:np.array([i for i,r in enumerate(rows) if r['type']==t]) for t in types}
assert all(len(g)==10 for g in groups.values())
def fit(ids):
 s=np.unique(np.r_[y[ids],n[ids]]);c=np.unique(np.r_[0,.5,1,(s[:-1]+s[1:])/2]);acc=((y[ids,None]>=c)&(n[ids,None]<c)).sum(0)
 return float(min(zip(c,acc),key=lambda z:(-z[1],abs(z[0]-.5),z[0]))[0])
def evaluate(train,test,cut):
 assert not set(train)&set(test)
 pred=((y[test]>=cut)&(n[test]<cut)).astype(int)
 return dict(train=[rows[i]['pair'] for i in train],test=[rows[i]['pair'] for i in test],threshold=cut,outcomes=pred.tolist(),correct=int(pred.sum()),original_correct=int(original[test].sum()))
def describe(values):
 a=np.asarray(values,float);return dict(mean=float(a.mean()),split_range_95=np.quantile(a,[.025,.975]).tolist(),minimum=float(a.min()),maximum=float(a.max()))
summary={'seed':20261025,'distinct_pairs':60,'input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'range_definition':'central 95% variation across calibration splits, NOT a confidence interval','by_type':{}}
cache={};allresults={}
with (out/'exhaustive.jsonl').open('w') as f:
 for t in (types[:1] if args.pilot else types):
  g=groups[t];records=[]
  for train_tuple in itertools.combinations(g,5):
   train=np.array(train_tuple);test=np.array([i for i in g if i not in train]);cut=fit(train);r=evaluate(train,test,cut);records.append(r);cache[tuple(train)]=cut;f.write(json.dumps(dict(type=t,**r))+'\n')
  a=np.array([r['correct']/5 for r in records]);b=np.array([r['original_correct']/5 for r in records]);allresults[t]=(a,b)
  summary['by_type'][t]={'splits':len(records),'accuracy':describe(a),'gain':describe(a-b),'positive_gain_fraction':float(np.mean(a>b))}
rng=np.random.default_rng(20261025);combined=[]
if not args.pilot:
 draws=[rng.integers(0,252,10000) for t in types]
 a=np.sum([np.rint(allresults[t][0][d]*5).astype(int) for t,d in zip(types,draws)],axis=0)/30;b=np.sum([np.rint(allresults[t][1][d]*5).astype(int) for t,d in zip(types,draws)],axis=0)/30
 np.savez(out/'combined_splits.npz',accuracy=a,original=b)
 summary['combined_exhaustive']={'accuracy':describe(a),'gain':describe(a-b),'positive_gain_fraction':float(np.mean(a>b))}
rng=np.random.default_rng(20261025);values={k:[] for k in ('original','global','per_type')};gains={k:[] for k in ('global','per_type')}
with (out/'repeated.jsonl').open('w') as f:
 for split in range(10 if args.pilot else 1000):
  train=[];test=[];cuts={}
  for t,g in groups.items():
   perm=rng.permutation(g);tr=sorted(perm[:5]);train.extend(tr);test.extend(perm[5:]);cuts[t]=cache.get(tuple(tr))
   if cuts[t] is None:cuts[t]=fit(np.array(tr))
  train=np.array(train);test=np.array(test);cut=fit(train);glob=evaluate(train,test,cut);pt=np.array([cuts[rows[i]['type']] for i in test]);pred=((y[test]>=pt)&(n[test]<pt)).astype(int)
  counts={'original':int(original[test].sum()),'global':glob['correct'],'per_type':int(pred.sum())}
  for k,v in counts.items():values[k].append(v/30)
  for k in gains:gains[k].append((counts[k]-counts['original'])/30)
  f.write(json.dumps(dict(split=split,**glob,per_type_thresholds=cuts,per_type_outcomes=pred.tolist(),counts=counts))+'\n')
summary['repeated']={k:dict(accuracy=describe(v)) for k,v in values.items()}
for k,g in gains.items():summary['repeated'][k].update(gain=describe(g),positive_gain_fraction=float(np.mean(np.array(g)>0)),split_stable=bool(np.quantile(g,.025)>0))
summary['elapsed_seconds']=time.perf_counter()-start;summary['peak_rss_mib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
