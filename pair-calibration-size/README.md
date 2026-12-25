# How much can threshold calibration recover?

Two retrospective CPU experiments continue the contrast-pair analyses: exhaustive calibration sizes from one to nine pairs per task, and an optimistic threshold ceiling fitted and scored on all ten pairs per task. Rules were recorded in the dated contrast-pair section of [PLAN.md](../PLAN.md) before scoring. No new images or inference.

## Results

The 6,132 exhaustive fits reuse 60 distinct pairs. Mean held-out complete-pair accuracy is 51.9% with one calibration pair/task, 54.4% with five, and 55.0% with nine. The curve is not nondecreasing and its endpoint gain is only 3.1 percentage points; the recorded descriptive criterion is not met. Split ranges are sensitivity ranges, never population confidence intervals.

All-data optimized task thresholds reach 40/60, versus 49/60 correctly ordered pairs and 27/60 original correct pairs. Checkboxes have 10/10 correct orderings but a best shared cutoff can solve only 5/10. This ceiling uses evaluation labels and must never be reported as held-out accuracy. It applies only to one monotone threshold per task on these saved scores.

## Reproduce

From the repository root, with Python and NumPy:

```bash
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false \
  python pair-calibration-size/analyze.py --out pair-calibration-size/reproduced
python pair-calibration-size/validate.py
python pair-calibration-size/render.py
```

The analysis requires a new output directory; `--pilot` tests one task at sizes one and nine. Validation checks the preserved `results/` against the original raw predictions. Rendering requires Matplotlib and the shared `table2png` utility; its absolute tool path is an environment dependency, not needed for numerical reproduction.

`results/splits.jsonl` saves every partition, cutoff and held-out outcome. `pairs.jsonl` saves original scores and ordering/ceiling outcomes. `summary.json` includes hashes, per-task curves, aggregate means, runtime and peak RSS. `validation.json` checks training optima using an independent endpoint sweep and matches the earlier five-pair means. `independent_validation.json` records a separate scalar check of all persisted splits and tie rules. `figures/` contains the table, interval plot and calibration curve.

Pilot: 20 fits, 0.012 seconds, 130.5 MiB peak RSS. Full analysis: 6,132 fits, 0.139 seconds, 116.7 MiB. Both used two numerical threads and stayed below the time/memory triggers for the CPU wrapper. No GPU required. Historical images and pinned model revisions remain unavailable; these results diagnose decisions rather than a causal visual mechanism.
