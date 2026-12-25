# Number audit: contrast-pair article (2026-10-26)

53 claims traced to saved raw outputs by `number_audit_pairs_2026-10-26.py` (recomputed from raw d1/Qwen/d1-omni predictions; bootstrap rows use a fresh seed, so endpoints can differ by up to ~2 points (the d1-versus-Qwen upper bound differs 20.7 vs 19.0)). The figures and table PNG sources were checked against the same rows (`pair-calibration-size/results`).

| claim | value in post | source file | recomputed | status |
|---|---|---|---|---|
| pairs built | 60 | data/pairs/manifest.jsonl | 60 | OK |
| pairs per task (6 tasks) | 10 | manifest | [10] | OK |
| distinct background scans | 60 | manifest bg_source | 60 | OK |
| background classes named (budget,form,invoice,letter,memo) | listed | manifest bg_class | ['budget', 'form', 'invoice', 'letter', 'memo'] | OK |
| complete-pair accuracy d1 | 27/60 = 45.0% | results/raw/d1.jsonl | 27/60 = 45.0% | OK |
|   Wilson 95% CI | 33.1-57.5% | recomputed | 33.1-57.5% | OK |
| correct ordering d1 | 49/60 = 81.7% | raw d1 | 49/60 = 81.7% | OK |
|   Wilson 95% CI | 70.1-89.4% | recomputed | 70.1-89.4% | OK |
| ordering minus complete-pair gap | 36.7 pts | pair-threshold-followup/results/summary.json | 36.7 pts | OK |
|   paired bootstrap 95% CI (fresh seed 777) | 25.0-48.3 | summary.json (seed 20261024) | 25.0-48.3 | OK |
| individual images right | 87/120 = 72.5% | raw d1 | 87/120 = 72.5% | OK |
| unsuccessful pairs | 33 | derived | 33 | OK |
| correct images in unsuccessful pairs (each exactly one) | 33 | raw d1 | 33 | OK |
| all d1 preds equal (yes score >= 0.5) | all agree | results/independent_validation.json | True | OK |
| amount_threshold: original / ordered / ceiling | 7/9/7 | results/pairs.jsonl; raw d1 | 7/9/7 | OK |
| checkbox: original / ordered / ceiling | 0/10/5 | results/pairs.jsonl; raw d1 | 0/10/5 | OK |
| confidential: original / ordered / ceiling | 10/10/10 | results/pairs.jsonl; raw d1 | 10/10/10 | OK |
| due_date: original / ordered / ceiling | 0/3/2 | results/pairs.jsonl; raw d1 | 0/3/2 | OK |
| paid_stamp: original / ordered / ceiling | 10/10/10 | results/pairs.jsonl; raw d1 | 10/10/10 | OK |
| signature: original / ordered / ceiling | 0/7/6 | results/pairs.jsonl; raw d1 | 0/7/6 | OK |
| sum of per-task ceilings | 40/60 | derived | 40/60 | OK |
| ordering minus ceiling | 9 | derived | 9 | OK |
| Wilson 10/10 | 72.2-100% | recomputed | 72.2-100% | OK |
| Wilson 0/10 | 0-27.8% | recomputed | 0-27.8% | OK |
| checkbox best shared cutoff | ~0.889 | pair-calibration-size/results/summary.json | 0.889 (crosses 5) | OK |
| total fits | 6,132 | results/splits.jsonl | 6132 | OK |
| held-out mean, 1 calibration pair(s)/task | 51.9% | results/summary.json curve | 51.9% | OK |
| held-out mean, 5 calibration pair(s)/task | 54.4% | results/summary.json curve | 54.4% | OK |
| held-out mean, 9 calibration pair(s)/task | 55.0% | results/summary.json curve | 55.0% | OK |
| endpoint gain | 3.1 pts | summary.json | 3.1 pts | OK |
| curve declines after 7 | yes | recomputed | k7=55.23%, k8=55.19%, k9=55.00% | OK |
| criterion: never decreases AND gain>=5 pts | neither held | recomputed | nondecreasing=False, gain>=5=False | OK |
| k=9 held-out checkbox | 30.0% | results/summary.json | 30.0% | OK |
| k=9 held-out signature | 40.0% | results/summary.json | 40.0% | OK |
| k=9 held-out due_date | 0.0% | results/summary.json | 0.0% | OK |
| k=9 held-out amount_threshold | 60.0% | results/summary.json | 60.0% | OK |
| k=9 held-out paid_stamp | 100.0% | results/summary.json | 100.0% | OK |
| k=9 held-out confidential | 100.0% | results/summary.json | 100.0% | OK |
| dates held-out stays 0 at every k | 0% | results/summary.json | True | OK |
| amount original | 70.0% | raw d1 | 70.0% | OK |
| repeated splits count | 1,000 | pair-split-stability/final-results/repeated.jsonl | 1000 | OK |
| 5 calibration + 5 evaluation pairs per task | 5/5 | repeated.jsonl row 0 | (30, 30) | OK |
| repeated: original / global / per-task mean | 45.2 / 43.4 / 54.6% | final-results/summary.json repeated | 45.2% / 43.4% / 54.6% | OK |
| repeated: task-specific gain mean and 95% split range | 9.4 pts, 0-16.7 | summary.json | 9.4 pts, 0-16.7 | OK |
| Qwen complete pairs | 21/58 = 36.2% | results/raw/qwen3-vl-2b.jsonl | 21/58 = 36.2% | OK |
| d1-omni complete pairs | 1/60 | raw d1-omni.jsonl | 1/60 | OK |
| Qwen pair-bootstrap CI | 24.1-48.3% | results/summary.json arms.qwen3-vl-2b.pair_acc | saved 24.1-48.3; fresh 24.1-48.3 | OK |
| d1 lead over Qwen on 58 pairs | 6.9 pts [-5.2, 19.0] | results/summary.json verdicts.H3 | 6.9 [-5.2, 20.7] (fresh) | OK |
| max side 768 px | 768 | code/run_arms.py (MS = 768) | True | OK |
| Qwen temperature 0, seed 0 | 0 / 0 | _shared/vdec.py | False | OK |
| paid stamp font x2.0; confidential x1.6 | 2.0 / 1.6 | code/gen_pairs.py | True | OK |
| pixel-diff check not implemented | comment only | gen_pairs.py | [] | OK |
| control: checkbox R, 95% CI, between-pair variance | 2.50 [0.90, 5.29], 93% | document-shift-control/summary.json | 2.50 [0.90, 5.29], 93% | OK |
