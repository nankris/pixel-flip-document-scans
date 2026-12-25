# Correct ordering need not admit a shared cutoff

**What.** Pair ordering is an optimistic diagnostic. Even task-specific thresholds cannot necessarily convert that ordering into correct answers across documents. More calibration pairs do not guarantee monotonically improving transfer.

**Evidence.** `pair-calibration-size/results/summary.json`: 49/60 correct orderings versus a 40/60 all-data threshold ceiling. Checkboxes contribute 10 correct orderings but at most five simultaneous complete-pair successes. Exhaustive calibration-size means increase from 51.9% at one pair/task to 55.0% at nine, with a small decline after seven. The recorded criterion (nondecreasing curve and at least five percentage points endpoint gain) fails. At nine pairs/task, amounts score 60%, versus 70% original accuracy.

**Impact.** A calibration-only explanation is incomplete. The all-data ceiling is fitted using test labels, not a usable evaluation result. The exhaustive fits still contain just 60 independent candidate units, not thousands. There is no evidence here about learning curves beyond nine examples per task or on new sources.

**Fix/status.** Added interval geometry, exhaustive curves, raw split outcomes, input hashes, scalar validation of every persisted fit, and explicitly labelled optimistic ceiling. Rewrote the article around the decision-stage mechanism and retained missing-image, prominence and unpinned-model limitations. No earlier result changed; no fresh inference or GPU work required. The first interval plot's legend overlapped a point; moved it and visually rechecked the final image.
