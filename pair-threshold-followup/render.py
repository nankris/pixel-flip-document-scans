"""Render publication tables from saved summary; does not rescore."""
import os
import json,sys
from pathlib import Path
sys.path.insert(0, os.environ.get('TABLE_TOOLS', ''))  # optional table2png helper directory
from table2png import render_table
root=Path(__file__).parent;s=json.loads((root/'results/summary.json').read_text())
out=root/'figures'; out.mkdir(exist_ok=True)
def rate(r):return f"{r['count']}/{r['n']} ({100*r['rate']:.1f}%)"
def ci(r):return f"{100*r['ci'][0]:.1f}–{100*r['ci'][1]:.1f}%"
rows=[]
for t,d in s['arms']['d1']['by_type'].items(): rows.append([t.replace('_',' ').title(),rate(d['original']),ci(d['original']),rate(d['ordered'])])
render_table(['Edited fact','Both correct','95% Wilson CI','Score order correct'],rows,str(out/'pair_ordering_followup.png'),title='A useful score change can still produce a wrong decision',footnote='Liquid d1 · 10 pairs per fact · ordering compares both images together',width=1000)
rows=[]
for name,label in [('original','Original answers'),('global','One fitted threshold'),('per_type','Threshold per fact type')]:
 r=s['heldout'][name];g=r['gain'];rows.append([label,rate(r),ci(r),f"{100*g['difference']:+.1f} [{100*g['ci'][0]:+.1f}, {100*g['ci'][1]:+.1f}]"])
render_table(['Decision rule','Both correct','95% Wilson CI','Gain, points [95% CI]'],rows,str(out/'threshold_holdout_followup.png'),title='A single new cutoff did little on held-out pairs',footnote='Fit on 30 pairs; evaluate on 30 different pairs · gain CI: 5,000 paired, type-stratified bootstrap draws',width=1100)
(root/'results/tables.json').write_text(json.dumps({'heldout_table':rows},indent=2))
