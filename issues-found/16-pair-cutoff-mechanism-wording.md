# "The cutoff moves between documents" was a mechanism claim without a test

**What.** The article attributed the checkbox cutoff conflict to document-level score movement. The saved intervals only show that they do not overlap.

**Evidence.** `pair-calibration-size/document-shift-control/summary.json`: checkbox shift ratio R = 2.50, 95% bootstrap interval 0.90 to 5.29, 93% of score variance between pairs. The frozen rule (lower bound above 1) is not met. Amounts and signatures have conflicts with R below 1.

**Fix/status.** Article reworded to "consistent with, not established". Number audit of the full article (`verification/number_audit_pairs_2026-10-26.md`): 53 claims, 0 numeric mismatches. Minor: a fresh-seed bootstrap upper bound for the d1-versus-Qwen difference is 20.7 versus 19.0 saved (seed variation; saved value kept). No earlier result changed.
