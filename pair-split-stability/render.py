"""Render the split sensitivity table from saved results."""
import os
import argparse,json,sys
from pathlib import Path
sys.path.insert(0, os.environ.get('TABLE_TOOLS', ''))  # optional table2png helper directory
from table2png import render_table
p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args()
s=json.loads((Path(__file__).parent/'final-results/summary.json').read_text())
rows=[]
for k,label in [('original','Original answers'),('global','One fitted cutoff'),('per_type','Cutoff per fact type')]:
 d=s['repeated'][k];r=d['accuracy'];gain=d.get('gain');rows.append([label,f"{100*r['mean']:.1f}%",f"{100*r['split_range_95'][0]:.1f}–{100*r['split_range_95'][1]:.1f}%",'—' if gain is None else f"{100*gain['mean']:+.1f}",'—' if gain is None else f"{100*gain['split_range_95'][0]:+.1f} to {100*gain['split_range_95'][1]:+.1f}"])
render_table(['Decision rule','Mean accuracy','95% split range','Mean gain (pp)','95% gain range (pp)'],rows,a.out,title='Changing the calibration documents changes the gain',footnote='1,000 splits of the same 60 pairs · 30 fit / 30 test per split · ranges are NOT confidence intervals',width=1100)
