# Numerical evidence for the contrast-pair article

- Main decision and ordering counts, Wilson intervals, ordering-minus-original paired bootstrap interval, category Wilson intervals: `../pair-threshold-followup/results/summary.json`, `arms.d1`.
- Original item accuracy (87/120), other-model pair counts and original paired comparison intervals: `../results/summary.json`; raw predictions under its `raw/` sibling directory.
- Global/original/task-specific repeated-split means and gain range: `../pair-split-stability/final-results/summary.json`, `repeated`.
- New size-one/five/nine means, endpoint gain, descriptive criterion, per-task counts and all-data cutoffs: `results/summary.json`, `curve`, `gain_first_to_last`, `rule_supported`, `by_type`, `totals`.
- Every interval plotted for checkboxes: `results/pairs.jsonl`, `yes_score`, `no_score`; cutoffs from summary.
- Every calibration allocation and held-out outcome: `results/splits.jsonl`.
- Thread limits, timing and memory: analysis source plus `pilot/summary.json` and `results/summary.json`.
- Pair count, task definitions, exact questions and backgrounds: `../data/pairs/manifest.jsonl`; font multipliers in `../code/gen_pairs.py`.
- Maximum image side and criteria: `../code/run_arms.py`; normalization, model aliases and inference options: `../_shared/vdec.py`.
- Original d1 predictions equal a score cutoff of 0.5 on all 120 outputs: `results/independent_validation.json`.

The optimistic ceiling has no generalization interval: it uses all labels to optimize and evaluate the same collection. Exhaustive curve means are finite-collection sensitivity calculations, not independent trials or population estimates. The article's confidence intervals belong to the preserved original-proportion and pair-bootstrap analyses, not to the calibration-size curve.
