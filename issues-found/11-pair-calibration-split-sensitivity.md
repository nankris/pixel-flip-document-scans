# Threshold gains depend on calibration membership

**What.** The first threshold analysis conditions on one five-pair-per-type fitting set. Its positive task-specific gain interval omits calibration variation.

**Evidence.** `pair-split-stability/final-results/summary.json`: across 1,000 splits, original/global/task-specific mean pair accuracy is 45.2%/43.4%/54.6%. Task-specific gains average 9.4 points, with a central 95% split range of 0–16.7 points; 93.3% of splits improve. Exhaustive five-of-ten splits show amount accuracy declines from 70.0% to 61.7%, while dates remain at zero.

**Impact.** A positive conditional bootstrap interval is insufficient evidence of a reliable calibration policy. Repeated splits do not increase the number of independent documents. Neither fitted rule meets the frozen positive-lower-split-percentile criterion.

**Fix/status.** Added exhaustive category splits and a paired repeated-split global baseline. Article reports sensitivity separately from confidence intervals and acknowledges regressions. No historical outputs changed.

**Implementation correction.** An initial combined-split diagnostic averaged floating-point rates before comparing them. Roundoff classified some exact ties as positive, yielding 95.13% positive draws. Summing integer success counts first corrects this to 94.07%; the repeated-split primary result (93.3%) was unaffected. `results/` and `validated-results/` preserve the preliminary outputs; `final-results/` is authoritative. An attempted edit used an unavailable `python` executable and made no change; the corrected run used the explicit environment interpreter. No inference failed or was repeated.
