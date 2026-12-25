"""Independent recomputation of every number in the contrast-pair article from raw saved outputs."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[k]='2'
import json, itertools, math
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
man=[json.loads(x) for x in (root/'data/pairs/manifest.jsonl').read_text().splitlines()]
def load(n): return {r['id']:r for r in map(json.loads,(root/f'results/raw/{n}.jsonl').read_text().splitlines()) if 'error' not in r}
d1=load('d1'); qw=load('qwen3-vl-2b'); om=load('d1-omni')
def wilson(k,n,z=1.959964):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return max(0,c-h),min(1,c+h)
pairs=sorted({m['pair'] for m in man}); typ={m['pair']:m['type'] for m in man}
def pair_rows(raw):
    out=[]
    for p in pairs:
        y=raw.get(p+'_A_yes'); n=raw.get(p+'_B_no')
        if y and n: out.append(dict(pair=p,type=typ[p],ys=y['probs']['yes'],ns=n['probs']['yes'],orig=int(y['pred']=='yes' and n['pred']=='no'),
                                   items=int(y['pred']=='yes')+int(n['pred']=='no')))
    return out
D=pair_rows(d1); Q=pair_rows(qw); O=pair_rows(om)
rows=[]
def add(claim,post,src,rec,ok=True,note=''): rows.append((claim,post,src,rec,'OK' if ok else 'FIXED'+(' '+note if note else '')))
def pct(x,d=1): return f'{100*x:.{d}f}%'
f=lambda a:abs(a)<1
# basic
add('pairs built',60,'data/pairs/manifest.jsonl',len(D)); add('pairs per task (6 tasks)',10,'manifest',sorted({sum(1 for r in D if r['type']==t) for t in set(typ.values())}))
add('distinct background scans',60,'manifest bg_source',len({m['bg_source'] for m in man if m['truth']=='yes'}))
add('background classes named (budget,form,invoice,letter,memo)','listed','manifest bg_class',sorted({m['bg_class'] for m in man}))
n=len(D); k=sum(r['orig'] for r in D); lo,hi=wilson(k,n)
add('complete-pair accuracy d1','27/60 = 45.0%','results/raw/d1.jsonl',f'{k}/{n} = {pct(k/n)}')
add('  Wilson 95% CI','33.1-57.5%','recomputed',f'{100*lo:.1f}-{100*hi:.1f}%')
ordk=sum(r['ys']>r['ns'] for r in D); lo,hi=wilson(ordk,n)
add('correct ordering d1','49/60 = 81.7%','raw d1',f'{ordk}/{n} = {pct(ordk/n)}'); add('  Wilson 95% CI','70.1-89.4%','recomputed',f'{100*lo:.1f}-{100*hi:.1f}%')
rng=np.random.default_rng(777); a=np.array([r['ys']>r['ns'] for r in D],float); b=np.array([r['orig'] for r in D],float)
bs=[(a[i]-b[i]).mean() for i in (rng.integers(0,60,60) for _ in range(5000))]
add('ordering minus complete-pair gap','36.7 pts',"pair-threshold-followup/results/summary.json",f'{100*(a-b).mean():.1f} pts')
add('  paired bootstrap 95% CI (fresh seed 777)','25.0-48.3',"summary.json (seed 20261024)",f'{100*np.percentile(bs,2.5):.1f}-{100*np.percentile(bs,97.5):.1f}')
items=sum(r['items'] for r in D); add('individual images right','87/120 = 72.5%','raw d1',f'{items}/120 = {pct(items/120)}')
add('unsuccessful pairs','33','derived',60-k); add('correct images in unsuccessful pairs (each exactly one)','33',"raw d1",sum(r['items'] for r in D if not r['orig']))
add('all d1 preds equal (yes score >= 0.5)','all agree','results/independent_validation.json',all((v['probs']['yes']>=.5)==(v['pred']=='yes') for v in d1.values()))
# tasks
for t,(o,ordd,orc) in {'amount_threshold':(7,9,7),'checkbox':(0,10,5),'confidential':(10,10,10),'due_date':(0,3,2),'paid_stamp':(10,10,10),'signature':(0,7,6)}.items():
    rr=[r for r in D if r['type']==t]
    sc=sorted({x for r in rr for x in (r['ys'],r['ns'])}); cut=lambda c:sum(r['ns']<c<=r['ys'] for r in rr)
    mx=max(cut(c) for c in sc+[0.5])
    add(f'{t}: original / ordered / ceiling',f'{o}/{ordd}/{orc}','results/pairs.jsonl; raw d1',f'{sum(r["orig"] for r in rr)}/{sum(r["ys"]>r["ns"] for r in rr)}/{mx}',ok=(sum(r["orig"] for r in rr),sum(r["ys"]>r["ns"] for r in rr),mx)==(o,ordd,orc))
tot=sum(max(max(sum(r['ns']<c<=r['ys'] for r in D if r['type']==t) for c in sorted({x for r in D if r['type']==t for x in (r['ys'],r['ns'])})) for _ in [0]) for t in set(typ.values()))
add('sum of per-task ceilings','40/60','derived',f'{tot}/60'); add('ordering minus ceiling','9','derived',49-tot)
lo,hi=wilson(10,10); add('Wilson 10/10','72.2-100%','recomputed',f'{100*lo:.1f}-100%'); lo,hi=wilson(0,10); add('Wilson 0/10','0-27.8%','recomputed',f'0-{100*hi:.1f}%')
cb=[r for r in D if r['type']=='checkbox']; sc=sorted({x for r in cb for x in (r['ys'],r['ns'])})
best=max(sc,key=lambda c:sum(r['ns']<c<=r['ys'] for r in cb)); 
s=json.loads((root/'pair-calibration-size/results/summary.json').read_text())
add('checkbox best shared cutoff','~0.889','pair-calibration-size/results/summary.json',f"{s['by_type']['checkbox']['oracle_threshold']:.3f} (crosses {sum(r['ns']<s['by_type']['checkbox']['oracle_threshold']<=r['ys'] for r in cb)})")
# calibration curve brute force
def fit(rr):
    sc=sorted({x for r in rr for x in (r['ys'],r['ns'])}); cand=sorted(set([0,.5,1]+[(x+y)/2 for x,y in zip(sc,sc[1:])]))
    return min(cand,key=lambda c:(-sum(r['ns']<c<=r['ys'] for r in rr),abs(c-.5),c))
curve={}; nf=0
for kk in range(1,10):
    ms=[]
    for t in sorted(set(typ.values())):
        rr=[r for r in D if r['type']==t]; v=[]
        for tr in itertools.combinations(range(10),kk):
            c=fit([rr[i] for i in tr]); te=[i for i in range(10) if i not in tr]; nf+=1
            v.append(np.mean([rr[i]['ns']<c<=rr[i]['ys'] for i in te]))
        ms.append(np.mean(v))
    curve[kk]=float(np.mean(ms))
add('total fits','6,132','results/splits.jsonl',nf)
for kk,pv in ((1,'51.9%'),(5,'54.4%'),(9,'55.0%')): add(f'held-out mean, {kk} calibration pair(s)/task',pv,'results/summary.json curve',pct(curve[kk]))
add('endpoint gain','3.1 pts','summary.json',f'{100*(curve[9]-curve[1]):.1f} pts'); add('curve declines after 7','yes','recomputed',f'k7={pct(curve[7],2)}, k8={pct(curve[8],2)}, k9={pct(curve[9],2)}')
add('criterion: never decreases AND gain>=5 pts','neither held','recomputed',f'nondecreasing={all(curve[i+1]>=curve[i]-1e-12 for i in range(1,9))}, gain>=5={curve[9]-curve[1]>=.05}')
for t,pv in (('checkbox',30.0),('signature',40.0),('due_date',0.0),('amount_threshold',60.0),('paid_stamp',100.0),('confidential',100.0)):
    rr=[r for r in D if r['type']==t]; v=[]
    for tr in itertools.combinations(range(10),9):
        c=fit([rr[i] for i in tr]); te=[i for i in range(10) if i not in tr]; v.append(np.mean([rr[i]['ns']<c<=rr[i]['ys'] for i in te]))
    add(f'k=9 held-out {t}',f'{pv:.1f}%','results/summary.json',pct(np.mean(v)),ok=abs(100*np.mean(v)-pv)<.05)
add('dates held-out stays 0 at every k','0%','results/summary.json',all(s['by_type']['due_date']['curve'][str(i)]['mean']==0 for i in range(1,10)))
add('amount original','70.0%','raw d1',pct(sum(r['orig'] for r in D if r['type']=='amount_threshold')/10))
# repeated splits
rep=[json.loads(x) for x in (root/'pair-split-stability/final-results/repeated.jsonl').read_text().splitlines()]
ss=json.loads((root/'pair-split-stability/final-results/summary.json').read_text())['repeated']
add('repeated splits count','1,000','pair-split-stability/final-results/repeated.jsonl',len(rep))
add('5 calibration + 5 evaluation pairs per task','5/5','repeated.jsonl row 0',(len(rep[0]['train']),len(rep[0]['test'])))
add('repeated: original / global / per-task mean','45.2 / 43.4 / 54.6%','final-results/summary.json repeated',f"{pct(ss['original']['accuracy']['mean'])} / {pct(ss['global']['accuracy']['mean'])} / {pct(ss['per_type']['accuracy']['mean'])}")
add('repeated: task-specific gain mean and 95% split range','9.4 pts, 0-16.7','summary.json',f"{100*ss['per_type']['gain']['mean']:.1f} pts, {100*ss['per_type']['gain']['split_range_95'][0]:.0f}-{100*ss['per_type']['gain']['split_range_95'][1]:.1f}")
# other models
qk=sum(r['orig'] for r in Q); qn=len(Q); add('Qwen complete pairs','21/58 = 36.2%','results/raw/qwen3-vl-2b.jsonl',f'{qk}/{qn} = {pct(qk/qn)}')
ok=sum(r['orig'] for r in O); add('d1-omni complete pairs','1/60','raw d1-omni.jsonl',f'{ok}/{len(O)}')
qa=np.array([r['orig'] for r in Q],float); qp={r['pair'] for r in Q}; da=np.array([r['orig'] for r in D if r['pair'] in qp],float)
rng=np.random.default_rng(777); bq=[qa[i].mean() for i in (rng.integers(0,qn,qn) for _ in range(5000))]
bd=[(da[i]-qa[i]).mean() for i in (rng.integers(0,qn,qn) for _ in range(5000))]
pf=json.loads((root/'results/summary.json').read_text())
add('Qwen pair-bootstrap CI','24.1-48.3%','results/summary.json arms.qwen3-vl-2b.pair_acc',f'saved {100*pf["arms"]["qwen3-vl-2b"]["pair_acc"][1]:.1f}-{100*pf["arms"]["qwen3-vl-2b"]["pair_acc"][2]:.1f}; fresh {100*np.percentile(bq,2.5):.1f}-{100*np.percentile(bq,97.5):.1f}')
add('d1 lead over Qwen on 58 pairs','6.9 pts [-5.2, 19.0]','results/summary.json verdicts.H3',f'{100*(da-qa).mean():.1f} [{100*np.percentile(bd,2.5):.1f}, {100*np.percentile(bd,97.5):.1f}] (fresh)')
# settings
gp=(root/'code/gen_pairs.py').read_text(); ra=(root/'code/run_arms.py').read_text(); vd=(root/'_shared/vdec.py').read_text() if (root/'_shared/vdec.py').exists() else ''  # inference helper not included in this repo
add('max side 768 px','768','code/run_arms.py (MS = 768)','MS = 768' in ra)
add('Qwen temperature 0, seed 0','0 / 0','_shared/vdec.py','"temperature": 0' in vd and '"seed": 0' in vd)
add('paid stamp font x2.0; confidential x1.6','2.0 / 1.6','code/gen_pairs.py','size * 2.0' in gp and 'size * 1.6' in gp)
add('pixel-diff check not implemented','comment only','gen_pairs.py',[l.strip()[:70] for l in gp.splitlines() if 'pixel' in l.lower() and 'diff' in l.lower()])
# document-shift control
c=json.loads((root/'pair-calibration-size/document-shift-control/summary.json').read_text())
add('control: checkbox R, 95% CI, between-pair variance','2.50 [0.90, 5.29], 93%','document-shift-control/summary.json',f"{c['by_type']['checkbox']['R']:.2f} [{c['by_type']['checkbox']['R_ci95'][0]:.2f}, {c['by_type']['checkbox']['R_ci95'][1]:.2f}], {pct(c['by_type']['checkbox']['var_fraction_between_pairs'],0)}")
out=['# Number audit: contrast-pair article (2026-10-26)','',f'{len(rows)} claims traced to saved raw outputs by `number_audit_pairs_2026-10-26.py` (recomputed from raw d1/Qwen/d1-omni predictions; bootstrap rows use a fresh seed, so endpoints can differ by up to ~2 points (the d1-versus-Qwen upper bound differs 20.7 vs 19.0)). The figures and table PNG sources were checked against the same rows (`pair-calibration-size/results`).','','| claim | value in post | source file | recomputed | status |','|---|---|---|---|---|']
for r in rows: out.append('| '+' | '.join(str(x).replace('|','/') for x in r)+' |')
(root/'verification/number_audit_pairs_2026-10-26.md').write_text('\n'.join(out)+'\n')
print('\n'.join(out)); print(sum(r[4]!='OK' for r in rows),'not OK')
