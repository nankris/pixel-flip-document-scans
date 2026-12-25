# Does the answer flip when the pixel flips?

This experiment tests whether vision models change their answers when a decision-relevant fact changes in a scanned document.

**Write-up:** A write-up is planned (not yet published) on [Tech in General](https://nandigamharikrishna.substack.com).

## Question

When a single overlaid fact changes, does the predicted yes/no answer flip, and does the probability assigned to yes move in the expected direction?

## Setup

The manifest in `data/pairs/manifest.jsonl` describes 60 pairs of RVL-CDIP test scans, with 10 pairs for each of six fact types: paid stamp, checkbox, amount threshold, due date, signature and confidentiality. The overlays use three font sizes (18, 22 and 26 pixels). Images were sent with a maximum side of 768 pixels. The A image has a yes label and the B image a no label. The generator records seed 20261022. Background-only, blank-page and label-only controls are recorded alongside the main responses.

The recorded arms are `d1:3b`, `d1-omni:600m` and `qwen3-vl:2b-instruct`. The first two used System One choice probabilities; Qwen used yes/no output and log probabilities. The original hardware and complete inference settings are not recorded in this repository.

Pair accuracy requires both answers to be correct. Flip rate counts pairs with different predicted answers. ΔP is P(yes | A) minus P(yes | B). Confidence intervals are pair bootstraps with 2,000 resamples and seed 0, as implemented in `code/stats.py`.

## Results

The table is copied from `results/summary.md`; brackets are 95% bootstrap intervals.

| Model | Complete pairs | Item accuracy | Pair accuracy | Flip rate | Mean ΔP |
|---|---:|---:|---:|---:|---:|
| d1 | 60 | 72.5% [66.7, 79.2] | 45.0% [33.3, 58.3] | 45.0% [33.3, 58.3] | 0.42 [0.32, 0.53] |
| d1-omni | 60 | 49.2% [45.8, 51.7] | 1.7% [0.0, 5.0] | 5.0% [0.0, 11.7] | 0.00 [-0.01, 0.02] |
| qwen3-vl-2b | 58 | 68.1% [62.1, 74.1] | 36.2% [24.1, 48.3] | 36.2% [24.1, 48.3] | 0.33 [0.23, 0.44] |

The full tables, hypothesis verdicts and control summaries are in `results/summary.md` and `results/summary.json`. The recorded decision rules are implemented in `code/score.py`.

## Reproduce

To rebuild the tables and chart from the committed manifest and raw responses, using CPU only:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python code/score.py
```

This overwrites `results/summary.json`, `results/summary.md` and `figures/deltaP_by_type.png`. Installation requires access to the listed packages; scoring itself requires no network, models or GPU.

The image generation and inference stages are incomplete as a fresh-clone workflow. `code/gen_pairs.py` requires locally obtained RVL-CDIP test parquet files, the original exclusion CSV (with a `source` column), and the exact font files. Set `RVL_PARQUET_DIR`, `EXCLUSION_MANIFEST`, `FONT_MONO`, `FONT_SERIF` and `FONT_SANS` to those local paths before running `python code/gen_pairs.py`. The original exclusion CSV is not included, so the original selection cannot be independently reconstructed from this repository. Generated images are excluded from Git.

`code/run_arms.py` also requires the original `vdec` inference helper, which is not included, plus model serving infrastructure and model access. Its availability, hardware needs and any service charges depend on that external setup; the original runs cannot be reproduced from this clone alone. Do not assume the generated images match the manifest hashes without checking them.

## Repository layout

- `code/`: pair generation, inference entry point and scoring.
- `data/pairs/manifest.jsonl`: pair metadata, prompts and image hashes.
- `results/raw/`: recorded model responses and controls.
- `results/`: summary tables and analysis output.
- `figures/`: generated chart.

## Licences

Code is under the [MIT licence](LICENSE). The dataset is RVL-CDIP (the `chainyo/rvl-cdip` distribution); the model identifiers are `d1:3b`, `d1-omni:600m` and `qwen3-vl:2b-instruct`. Their exact model and dataset card licences are not recorded here and could not be verified offline. Check the relevant original cards and applicable terms before obtaining or using them. Scans, generated pair images, model weights and the external inference helper are not redistributed.

## Caveats

This is a small, single-seed sample of constructed overlays on scans, not a representative test of naturally occurring document changes. The original exclusion list, inference helper, full inference settings and hardware details are unavailable. The two Qwen errors in `results/raw/qwen3-vl-2b.jsonl` leave 58 complete pairs; the scoring excludes incomplete pairs, so model comparisons use the intersection. The claimed pixel-difference restriction is not independently checked by the generator, and the underlying images are unavailable here for verification. The original image generation and inference stages remain unfinished as a reproducible public workflow. These gaps and unverified model and dataset licences need resolution before publication.

## Follow-up analyses

Saved-score CPU follow-ups of the contrast-pair results, with no new images or inference:

- [`pair-threshold-followup/`](pair-threshold-followup/): whether a different threshold or within-pair ordering rescues decisions.
- [`pair-split-stability/`](pair-split-stability/): whether the threshold gain depends on which calibration documents are used.
- [`pair-calibration-size/`](pair-calibration-size/): calibration size from one to nine pairs, an optimistic threshold ceiling, and a document-shift control.

Frozen rules are in [`PLAN.md`](PLAN.md); limits are in [`issues-found/`](issues-found/); the number audit is in [`verification/`](verification/).
