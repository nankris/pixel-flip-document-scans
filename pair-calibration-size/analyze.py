"""Exhaustive saved-score calibration curves; no inference."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[key]='2'
os.environ['TOKENIZERS_PARALLELISM']='false'
import argparse, hashlib, itertools, json, resource, time
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser(); p.add_argument('--out',required=True); p.add_argument('--pilot',action='store_true'); a=p.parse_args()
start=time.perf_counter(); root=Path(__file__).resolve().parents[1]; out=Path(a.out); out.mkdir(exist_ok=False)
paths=[root/'data/pairs/manifest.jsonl',root/'results/raw/d1.jsonl']
meta=[json.loads(x) for x in paths[0].read_text().splitlines()]
raw={r['id']:r for r in map(json.loads,paths[1].read_text().splitlines()) if 'error' not in r}
rows=[]
for m in sorted((m for m in meta if m['truth']=='yes'),key=lambda m:m['pair']):
 yes=raw[m['pair']+'_A_yes']; no=raw[m['pair']+'_B_no']
 assert yes['label']=='yes' and no['label']=='no'
 rows.append(dict(pair=m['pair'],type=m['type'],yes_score=yes['probs']['yes'],no_score=no['probs']['yes'],original=int(yes['pred']=='yes' and no['pred']=='no')))
assert len(rows)==60 and len({m['bg_source'] for m in meta if m['truth']=='yes'})==60

def fit(rr):
 scores=sorted({r[key] for r in rr for key in ('yes_score','no_score')})
 candidates=sorted(set([0,.5,1]+[(x+y)/2 for x,y in zip(scores,scores[1:])]))
 count=lambda t:sum(r['no_score']<t<=r['yes_score'] for r in rr)
 t=min(candidates,key=lambda t:(-count(t),abs(t-.5),t))
 # Independent sweep: each observed upper endpoint represents every nonempty success region.
 maximum=max(count(t) for t in scores)
 assert count(t)==maximum
 return t
summary={'input_sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'distinct_pairs':60,'by_type':{},'curve':{},'pilot':a.pilot}
types=sorted({r['type'] for r in rows}); fits=0
with (out/'splits.jsonl').open('w') as f, (out/'pairs.jsonl').open('w') as pf:
 for typ in (types[:1] if a.pilot else types):
  rr=[r for r in rows if r['type']==typ]; assert len(rr)==10
  oracle=fit(rr); counts={'original':sum(r['original'] for r in rr),'ordered':sum(r['yes_score']>r['no_score'] for r in rr),'oracle':sum(r['no_score']<oracle<=r['yes_score'] for r in rr)}
  s={'counts':counts,'oracle_threshold':oracle,'curve':{}}
  for r in rr: pf.write(json.dumps(dict(**r,ordered=int(r['yes_score']>r['no_score']),oracle=int(r['no_score']<oracle<=r['yes_score'])))+'\n')
  for k in ([1,9] if a.pilot else range(1,10)):
   rates=[]
   for train in itertools.combinations(range(10),k):
    test=[i for i in range(10) if i not in train]; assert not set(train)&set(test)
    t=fit([rr[i] for i in train]); outcomes=[int(rr[i]['no_score']<t<=rr[i]['yes_score']) for i in test]
    rates.append(sum(outcomes)/len(test)); fits+=1
    f.write(json.dumps(dict(type=typ,k=k,train=[rr[i]['pair'] for i in train],test=[rr[i]['pair'] for i in test],threshold=t,outcomes=outcomes))+'\n')
   s['curve'][str(k)]={'mean':float(np.mean(rates)),'split_range_95':np.quantile(rates,[.025,.975]).tolist(),'splits':len(rates)}
  summary['by_type'][typ]=s
for k in ([1,9] if a.pilot else range(1,10)):
 summary['curve'][str(k)]=float(np.mean([s['curve'][str(k)]['mean'] for s in summary['by_type'].values()]))
summary['totals']={key:sum(s['counts'][key] for s in summary['by_type'].values()) for key in ('original','ordered','oracle')}
v=list(summary['curve'].values()); summary['nondecreasing']=bool(np.all(np.diff(v)>=-1e-12)); summary['gain_first_to_last']=v[-1]-v[0]; summary['rule_supported']=summary['nondecreasing'] and summary['gain_first_to_last']>=.05
validation={'all_training_optima_checked':True,'all_partitions_disjoint':True,'fits':fits}
if not a.pilot:
 old=json.loads((root/'pair-split-stability/final-results/summary.json').read_text())
 for typ,s in summary['by_type'].items(): assert abs(s['curve']['5']['mean']-old['by_type'][typ]['accuracy']['mean'])<1e-12
 validation['prior_five_pair_means_match']=True
summary.update(elapsed_seconds=time.perf_counter()-start,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,fits=fits)
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n'); (out/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
print(json.dumps(summary,indent=2))
