"""Check every persisted fit against raw predictions and scalar scoring."""
import hashlib, itertools, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]; base=Path(__file__).resolve().parent
s=json.loads((base/'results/summary.json').read_text())
for p,h in s['input_sha256'].items(): assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
raw=[json.loads(x) for x in (root/'results/raw/d1.jsonl').read_text().splitlines()]
assert len(raw)==len({r['id'] for r in raw})==120
assert all(r['pred']==('yes' if r['probs']['yes']>=.5 else 'no') for r in raw)
records={r['id']:r for r in raw}; pairs={r['pair']:r for r in map(json.loads,(base/'results/pairs.jsonl').read_text().splitlines())}
for key,r in pairs.items():
 y=records[key+'_A_yes'];n=records[key+'_B_no']
 assert r['yes_score']==y['probs']['yes'] and r['no_score']==n['probs']['yes']
 assert r['original']==int(y['pred']=='yes' and n['pred']=='no')
seen=set();count=0
for line in (base/'results/splits.jsonl').read_text().splitlines():
 r=json.loads(line);train=r['train'];test=r['test'];typ=r['type'];k=r['k']
 assert len(train)==k and len(test)==10-k and not set(train)&set(test)
 assert set(train+test)=={key for key,v in pairs.items() if v['type']==typ}
 key=(typ,k,tuple(sorted(train)));assert key not in seen;seen.add(key)
 scores=sorted({pairs[i][j] for i in train for j in ['yes_score','no_score']})
 candidates=set([0,.5,1]+[(x+y)/2 for x,y in zip(scores,scores[1:])])
 def successes(t,ids):return [int(pairs[i]['no_score']<t<=pairs[i]['yes_score']) for i in ids]
 best=min(candidates,key=lambda t:(-sum(successes(t,train)),abs(t-.5),t))
 assert best==r['threshold'] and successes(best,test)==r['outcomes'];count+=1
assert count==6132
report={'status':'PASS','checked_splits':count,'raw_images':120,'distinct_pairs':60,'original_equals_half_cutoff':True,'checks':['input hashes','raw-score equality','unique complete subset enumeration','train/test separation','scalar optimum and tie rule','every saved held-out outcome']}
(base/'results/independent_validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
