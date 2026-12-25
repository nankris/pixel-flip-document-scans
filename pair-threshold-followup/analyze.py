"""Saved-score experiments; no inference or network calls."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[k]='2'
os.environ['TOKENIZERS_PARALLELISM']='false'
import json, hashlib, argparse, time, resource
from pathlib import Path
import numpy as np
start=time.perf_counter()
ROOT=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--draws',type=int,default=5000);a.add_argument('--out',default='results');args=a.parse_args()
out=Path(__file__).parent/args.out;out.mkdir(exist_ok=False)
paths=[ROOT/'data/pairs/manifest.jsonl']+list((ROOT/'results/raw').glob('*.jsonl'))
hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
man=[json.loads(s) for s in paths[0].read_text().splitlines()]; meta={m['pair']:m for m in man if m['truth']=='yes'}
assert len(meta)==60 and len({m['bg_source'] for m in meta.values()})==60

def wilson(x):
 n=len(x);p=float(np.mean(x));z=1.95996398454;den=1+z*z/n;c=(p+z*z/(2*n))/den;h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return {'n':n,'count':int(sum(x)),'rate':p,'ci':[float(c-h),float(c+h)]}
def boot(x,groups=None):
 x=np.asarray(x);rng=np.random.default_rng(20261024)
 if groups is None: idx=rng.integers(0,len(x),(args.draws,len(x)))
 else: idx=np.concatenate([rng.choice(g,(args.draws,len(g))) for g in groups],axis=1)
 vals=x[idx].mean(1)
 return {'difference':float(x.mean()),'ci':np.quantile(vals,[.025,.975]).tolist()},vals
rows={};summ={'input_sha256':hashes,'draws':args.draws,'seed':20261024,'arms':{}}
for arm in ['d1','d1-omni','qwen3-vl-2b']:
 records={}
 for line in (ROOT/f'results/raw/{arm}.jsonl').read_text().splitlines():
  r=json.loads(line)
  if 'error' in r:continue
  assert r['pred'] in ('yes','no') and abs(sum(r['probs'].values())-1)<1e-5
  records[r['id']]=r
 rr=[]
 for key,m in sorted(meta.items()):
  x=records.get(key+'_A_yes');y=records.get(key+'_B_no')
  if x is None or y is None:continue
  assert x['label']=='yes' and y['label']=='no'
  rr.append(dict(pair=key,type=m['type'],yes_score=x['probs']['yes'],no_score=y['probs']['yes'],original=int(x['pred']=='yes' and y['pred']=='no'),ordered=int(x['probs']['yes']>y['probs']['yes']),tie=int(x['probs']['yes']==y['probs']['yes'])))
 rows[arm]=rr
 s={'original':wilson([r['original'] for r in rr]),'ordered':wilson([r['ordered'] for r in rr]),'ties':sum(r['tie'] for r in rr),'by_type':{}}
 for t in sorted({r['type'] for r in rr}):
  group=[r for r in rr if r['type']==t];s['by_type'][t]={k:wilson([r[k] for r in group]) for k in ['original','ordered']}
 s['ordering_gain'],draws=boot([r['ordered']-r['original'] for r in rr]);np.save(out/f'{arm}-ordering-bootstrap.npy',draws)
 correct=s['original']['count'];s['all_target_bounds']=[correct/60,(correct+60-len(rr))/60]
 summ['arms'][arm]=s
rng=np.random.default_rng(20261024);rr=rows['d1'];types=sorted({r['type'] for r in rr});cal=[];test=[]
for t in types:
 ids=np.array([i for i,r in enumerate(rr) if r['type']==t]);rng.shuffle(ids);cal.extend(ids[:5]);test.extend(ids[5:])
assert not set(cal)&set(test)
def fit(indices):
 scores=sorted({rr[i][k] for i in indices for k in ['yes_score','no_score']});candidates=[0,.5,1]+[(x+y)/2 for x,y in zip(scores,scores[1:])]
 return min(candidates,key=lambda v:(-sum(rr[i]['yes_score']>=v and rr[i]['no_score']<v for i in indices),abs(v-.5),v))
global_t=fit(cal);type_t={t:fit([i for i in cal if rr[i]['type']==t]) for t in types}
for i,r in enumerate(rr):
 r['split']='calibration' if i in cal else 'evaluation'
 for name,t in [('global',global_t),('per_type',type_t[r['type']])]:r[name]=int(r['yes_score']>=t and r['no_score']<t)
evalrows=[rr[i] for i in test];groups=[np.array([i for i,r in enumerate(evalrows) if r['type']==t]) for t in types]
summ['thresholds']={'global':global_t,'per_type':type_t};summ['heldout']={}
for name in ['original','global','per_type']:
 s=wilson([r[name] for r in evalrows]);s['gain'],draws=boot([r[name]-r['original'] for r in evalrows],groups);summ['heldout'][name]=s;np.save(out/f'{name}-gain-bootstrap.npy',draws)
summ['calibration']={name:wilson([rr[i][name] for i in cal]) for name in ['original','global','per_type']}
with (out/'pair_outputs.jsonl').open('w') as f:
 for arm,rr in rows.items():
  for r in rr:f.write(json.dumps(dict(arm=arm,**r))+'\n')
summ['elapsed_seconds']=time.perf_counter()-start;summ['max_rss_mb']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
(out/'summary.json').write_text(json.dumps(summ,indent=2)+'\n')
print(json.dumps({'heldout':summ['heldout'],'thresholds':summ['thresholds'],'ordering':summ['arms']['d1']['ordered'],'elapsed_seconds':summ['elapsed_seconds'],'max_rss_mb':summ['max_rss_mb']},indent=2))
