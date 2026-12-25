"""Independently check held-out decisions against original raw scores."""
import json,itertools
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'pair-split-stability/final-results'
raw={r['id']:r for r in map(json.loads,(root/'results/raw/d1.jsonl').read_text().splitlines())}
man=list(map(json.loads,(root/'data/pairs/manifest.jsonl').read_text().splitlines()));types={r['pair']:r['type'] for r in man}
def scores(k):return raw[k+'_A_yes']['probs']['yes'],raw[k+'_B_no']['probs']['yes']
def original(k):return int(raw[k+'_A_yes']['pred']=='yes' and raw[k+'_B_no']['pred']=='no')
def fit(keys):
 s=sorted(set(v for k in keys for v in scores(k)));c=[0,.5,1]+[(a+b)/2 for a,b in zip(s,s[1:])]
 return min(c,key=lambda t:(-sum(scores(k)[0]>=t>scores(k)[1] for k in keys),abs(t-.5),t))
counts={}
for name in ('exhaustive','repeated'):
 rr=list(map(json.loads,(out/(name+'.jsonl')).read_text().splitlines()));counts[name]=len(rr)
 for r in rr:
  train=r['train'];test=r['test'];assert set(train).isdisjoint(test)
  assert len(train)==len(test)==(5 if name=='exhaustive' else 30)
  assert r['threshold']==fit(train)
  pred=[int(scores(k)[0]>=r['threshold']>scores(k)[1]) for k in test]
  assert pred==r['outcomes'] and sum(pred)==r['correct']
  assert sum(original(k) for k in test)==r['original_correct']
  if name=='repeated':
   cuts=r['per_type_thresholds']
   for t,cut in cuts.items():assert cut==fit([k for k in train if types[k]==t])
   pred=[int(scores(k)[0]>=cuts[types[k]]>scores(k)[1]) for k in test]
   assert pred==r['per_type_outcomes'] and sum(pred)==r['counts']['per_type']
 assert len({tuple(sorted(r['train'])) for r in rr})==len(rr)
assert counts=={'exhaustive':1512,'repeated':1000}
print(json.dumps({'status':'PASS','checked_splits':counts,'source':'original d1 raw predictions','checks':['disjoint membership','exact fitting objective and tie rule','all held-out decisions','original baseline counts','unique splits']},indent=2))
