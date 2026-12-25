"""Document-level score shift versus edit effect, from saved d1 scores. No inference."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[key]='2'
os.environ['TOKENIZERS_PARALLELISM']='false'
import json, time, resource
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
start=time.perf_counter(); here=Path(__file__).resolve().parent; root=here.parents[1]
src=root/'pair-calibration-size/results/pairs.jsonl'
rows=[json.loads(x) for x in src.read_text().splitlines()]; assert len(rows)==60
lg=lambda p:np.log(np.clip(p,1e-6,1-1e-6)/(1-np.clip(p,1e-6,1-1e-6)))
rng=np.random.default_rng(20261026); out={'source':str(src.relative_to(root)),'draws':5000,'seed':20261026,'by_type':{}}
def stats(y,n):
    m=(y+n)/2; d=y-n
    return m.std(ddof=1)/abs(d.mean()), m, d
for t in sorted({r['type'] for r in rows}):
    rr=[r for r in rows if r['type']==t]; assert len(rr)==10
    y=lg(np.array([r['yes_score'] for r in rr])); n=lg(np.array([r['no_score'] for r in rr]))
    R,m,d=stats(y,n)
    boots=[]
    for _ in range(5000):
        i=rng.integers(0,10,10); b=stats(y[i],n[i])[0]; boots.append(b)
    boots=np.array(boots)
    allv=np.concatenate([y,n]); grand=allv.mean()
    ss_between=2*((m-grand)**2).sum(); ss_total=((allv-grand)**2).sum()
    ordered=sum(r['ordered'] for r in rr); oracle=sum(r['oracle'] for r in rr)
    lo,hi=np.nanpercentile(boots[np.isfinite(boots)],[2.5,97.5])
    conflict=oracle<ordered
    out['by_type'][t]=dict(ordered=ordered,ceiling=oracle,mean_edit_effect_logit=float(d.mean()),sd_level_logit=float(m.std(ddof=1)),
        R=float(R),R_ci95=[float(lo),float(hi)],finite_boot_draws=int(np.isfinite(boots).sum()),var_fraction_between_pairs=float(ss_between/ss_total),
        conflict=bool(conflict),shift_explanation_supported=bool(conflict and lo>1))
ts=list(out['by_type'].values())
rho=spearmanr([x['R'] for x in ts],[x['ordered']-x['ceiling'] for x in ts])
out['spearman_R_vs_gap']={'rho':float(rho.statistic),'p_descriptive_only':float(rho.pvalue),'n_types':6}
out.update(elapsed_seconds=time.perf_counter()-start,peak_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
(here/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
