# Contrast-pair scores and decisions answer different questions

**What.** The original aggregate pair score does not distinguish reversed score ordering from useful ordering that fails to cross a decision threshold. Perfect/zero category counts also need nondegenerate uncertainty.

**Evidence.** `pair-threshold-followup/results/summary.json`: d1 ordering is correct on 49/60 pairs, original decisions on 27/60. All ten checkbox pairs have correct ordering but incorrect pair decisions. Thirty held-out pairs yield 12 original, 13 globally thresholded and 16 per-type thresholded successes. The global gain interval includes zero.

**Impact.** Ordering must not be sold as standalone image accuracy; it uses both members and the knowledge that exactly one is yes. Per-type gains are exploratory, conditional on one small split, not proof of a general calibration fix. Wilson intervals avoid zero-width intervals for ten successes or ten failures.

**Fix/status.** Added a frozen saved-score experiment, held-out fitting, raw derived outcomes, input hashes and bootstrap draws. The article distinguishes ordering, decisions and transfer. No historical prediction was changed.
