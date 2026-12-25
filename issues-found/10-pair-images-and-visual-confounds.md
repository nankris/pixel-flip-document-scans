# Missing contrast-pair images and unresolved visibility confound

**What.** Historical input PNGs are missing. Font prominence varies with task, so the original experiment cannot isolate visual size from reasoning difficulty.

**Evidence.** `data/pairs/` contains the manifest without its referenced PNGs. `code/gen_pairs.py` uses twice the base font size for paid stamps and 1.6 times for confidentiality. Its pixel-diff comment is not an implemented assertion. The generator needs a local RVL-CDIP cache.

**Impact.** Saved-score reproduction remains possible, but pixel-level validation and causal claims about visibility are unsupported. The threshold ablation cannot explain the visual origin of scores. The original source backgrounds are distinct in the manifest, but near-duplicate content is not checked.

**Fix/status.** The follow-up explicitly scopes itself to saved outputs and the article discloses absent images and task-size confounding. Image restoration and an equal-prominence intervention remain future work; no such inference was run or claimed. No GPU work is required to reproduce the published saved-score findings.
