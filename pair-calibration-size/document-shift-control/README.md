# Document-level score shift versus edit effect (saved d1 scores)

**Question.** Is the cutoff conflict among correctly ordered pairs explained by large document-to-document differences in the score level, relative to the size of the edit effect?

**Method.** From the saved d1 yes-scores (`../results/pairs.jsonl`), take logits (clipped at 1e-6). Per pair: level = mean of the two logits, edit effect = yes-logit minus no-logit. Per fact type: shift ratio R = SD(level) / |mean edit effect|, with a 5,000-draw pair bootstrap (seed 20261026), plus the share of score variance lying between pairs. The decision rule was frozen in `../../PLAN.md` (section "2026-10-26 second pass — contrast pairs") before scoring: the shift explanation counts as supported for a type only if a cutoff conflict exists and the lower 95% bound of R exceeds 1.

**Run.** `analyze.py`, CPU, 0.4 s, 96 MiB, two threads, no model calls. Output: `summary.json`.

**Result.** Under the frozen rule the shift explanation is supported only for due dates, where the mean edit effect is about zero (negative), so R is huge and unstable (CI 1.7 to 108) and "conflict" is mostly a failure to respond to the edit. For checkboxes the point estimate is R = 2.5 and 93% of score variance lies between pairs, but the interval [0.90, 5.29] reaches below 1, so the rule is not met. Amounts (R = 0.31) and signatures (R = 0.65 [0.26, 1.70]) have conflicts that the shift ratio does not explain; there a few pairs with weak or reversed edits drive the gap. Spearman correlation of R with (ordered minus ceiling) across the six types: 0.65, descriptive only, n = 6.

**Reading.** Consistent with a document-level shift for checkboxes, not established. Ten pairs per type; R depends on the logit scale; one model's saved outputs.
