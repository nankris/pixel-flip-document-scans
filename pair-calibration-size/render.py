"""Render publication figures from saved results."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[key]='2'
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.environ.get('TABLE_TOOLS', ''))  # optional table2png helper directory
from table2png import render_table
base=Path(__file__).resolve().parent; out=base/'figures'; out.mkdir(exist_ok=True)
s=json.loads((base/'results/summary.json').read_text())
labels={'amount_threshold':'Amounts','checkbox':'Checkboxes','confidential':'Confidential stamps','due_date':'Due dates','paid_stamp':'Paid stamps','signature':'Signatures'}
rows=[]
for key,v in s['by_type'].items():
 c=v['counts']; rows.append([labels[key],f"{c['original']}/10",f"{c['ordered']}/10",f"{c['oracle']}/10"])
rows.append(['Total']+[f"{s['totals'][k]}/60" for k in ('original','ordered','oracle')])
render_table(['Task','Original answers: both right','Correct score ordering','Best cutoff: fit AND test on all'],rows,str(out/'threshold_ceiling.png'),title='Useful ordering is not a shared decision boundary',footnote='The last column uses test labels: an optimistic ceiling, not held-out performance.',width=1050)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig,ax=plt.subplots(figsize=(9,4.8)); xs=list(range(1,10)); ax.plot(xs,[100*s['curve'][str(k)] for k in xs],marker='o',color='#136b80',lw=2.5,label='Task-specific cutoff: exhaustive held-out mean')
ax.axhline(45,color='#777777',ls='--',label='Original answers: 45.0%')
for k in [1,5,9]:ax.annotate(f"{100*s['curve'][str(k)]:.1f}%",(k,100*s['curve'][str(k)]),xytext=(0,10),textcoords='offset points',ha='center',weight='bold')
ax.set(xlim=(.65,9.35),ylim=(40,61),xticks=xs,xlabel='Calibration pairs per task (out of ten)',ylabel='Complete-pair accuracy (%)',title='More calibration only modestly improves this collection')
ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.18);ax.legend(loc='lower right',frameon=False,fontsize=10)
fig.text(.12,.015,'60 unique pairs reused across splits. Exact split averages; no population confidence band.',fontsize=10)
fig.tight_layout(rect=(0,.045,1,1));fig.savefig(out/'calibration_curve.png',dpi=160);plt.close(fig)
pairs=[r for r in map(json.loads,(base/'results/pairs.jsonl').read_text().splitlines()) if r['type']=='checkbox'];pairs.sort(key=lambda r:r['no_score'])
fig,ax=plt.subplots(figsize=(9,5.3))
cut=s['by_type']['checkbox']['oracle_threshold']
for i,r in enumerate(pairs,1):
 color='#136b80' if r['oracle'] else '#a64b29'
 ax.plot([r['no_score'],r['yes_score']],[i,i],color=color,lw=3)
 ax.plot(r['no_score'],i,'o',mfc='white',mec=color,ms=7);ax.plot(r['yes_score'],i,'o',color=color,ms=7)
ax.axvline(cut,color='#333333',ls='--',label=f'Best shared cutoff: {cut:.3f} (5/10)')
ax.set(xlabel='Saved score for “yes”',ylabel='Checkbox pair (sorted by no-image score)',yticks=range(1,11),title='Every pair has a useful interval. No cutoff crosses them all.')
ax.spines[['top','right']].set_visible(False);ax.legend(loc='upper left',frameon=False)
fig.text(.1,.015,'A successful cutoff must fall inside the line: above the open dot, at or below the filled dot.',fontsize=10)
fig.tight_layout(rect=(0,.045,1,1));fig.savefig(out/'checkbox_intervals.png',dpi=160);plt.close(fig)
print(out)
