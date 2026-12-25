# Does the threshold gain depend on the calibration documents?

This continues the [saved-score contrast-pair study](../pair-threshold-followup/). The dated calibration-split section in [PLAN.md](../PLAN.md) freezes the rules. No new images or inference are involved.

For each fact type, enumerate all 252 five-of-ten training subsets and evaluate the remaining five pairs. Separately compare original, global and task-specific decisions on 1,000 seeded stratified splits. Both images always remain in the same partition. Fitting maximizes complete-pair accuracy; tied optima prefer proximity to 0.5, then the smaller cutoff. See the plan for candidate thresholds and decision rules inherited from the first follow-up.

These are sensitivity experiments. The sample remains 60 distinct pairs, not thousands of independent observations. Central 95% split ranges describe calibration sensitivity on this collection, not population confidence intervals. The original study's Wilson and paired bootstrap intervals remain separately reported.

Reproduce from the repository root (Python 3 and NumPy):

```bash
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false \
  python pair-split-stability/analyze.py --out pair-split-stability/reproduced
```

The output directory must not exist. Add `--pilot` to run one exhaustive type and ten repeated splits. `exhaustive.jsonl` and `repeated.jsonl` save membership, cutoffs and held-out decisions; `combined_splits.npz` saves aggregate sensitivity draws. `summary.json` includes the source SHA256, runtime and peak RSS. All earlier results are preserved. No GPU is required.

## Results and interpretation

Authoritative outputs are in `final-results/`. Mean accuracy across 1,000 splits: original 45.2%, global cutoff 43.4%, task-specific cutoffs 54.6%. The task-specific mean gain is 9.4 points; its central 95% split range is 0–16.7 points. Neither learned rule satisfies the frozen strictly-positive lower-percentile criterion. Exhaustive category splits expose an amount-task regression (70.0% to 61.7%) as well as checkbox and signature recovery. The article keeps these ranges separate from the original statistical confidence intervals.

`results/` and `validated-results/` preserve preliminary runs with a floating-point tie-counting issue in the combined diagnostic only. See [the issue note](../issues-found/11-pair-calibration-split-sensitivity.md). Use `final-results/` for all reporting. Full scoring took under one second and under 110 MiB; the initial full run used the shared CPU wrapper. The corrected short run stayed below the wrapper's time and memory triggers.

Render with `python pair-split-stability/render.py --out PATH.png`; rendering requires the shared table2png tool. The published table lives with the article's image assets.
