# Open-Release Package — Federated Medical Imaging Protocol Audit

Companion derived open-science package for a protocol-audit manuscript on federated skin lesion classification and three-dimensional prostate MRI segmentation (target journal: *Computerized Medical Imaging and Graphics*).

## What is in this package (and what is NOT)

This repository distributes **protocol manifests, per-patient de-identified benchmark summary metrics, normalized result JSONs, and standalone verification code** so reviewers and readers can independently verify split disjointness, overlap percentages, and reported summary statistics **without access to model weights or raw images**.

- **Included**: public `ISIC_...` image identifiers with their group identifiers and client indices for derived clean splits; fixed reference test list; three-arm training image lists; prostate annotation-patient lists; de-identified per-patient out-of-fold Dice/HD95 values; all normalized result tables and CIs; legacy-to-public key mapping.
- **NOT included** (by design): original medical images, raw imaging volumes, feature tensor caches, model weight files, local prediction array files, or local absolute filesystem paths. No model training or inference is required for offline verification.

## Quick start — offline verification (pure standard library)

Requires only Python 3.10+ (no `numpy`, no `torch`, no internet access, no GPU):

```bash
python scripts/reproduce_offline.py
```

A successful run ends with `OPEN_RELEASE_OFFLINE_VERIFICATION_PASSED` and exit code `0`.

## Directory structure

- `splits/` — Derived dermoscopy split manifests:
  - `dermoscopy_clean_global_disjoint_seed{0,1,42}.csv` — Globally group-disjoint re-splits over the 23,247-image prepackaged pool (train + original test pooled and re-partitioned with `frac_test=0.20`, seed-specific RNG `default_rng(seed*1000+7)`). Note: because test groups are re-drawn per seed, each clean split has its own test partition size (4,578 / 4,768 / 4,624 images for seeds 0 / 1 / 42) and zero cross-split group overlap (`train_groups ∩ test_groups = ∅`).
  - `dermoscopy_three_arm_{official,purged,mixed_seed0,mixed_seed1,mixed_seed42}_train.csv` — Training image lists for the three fixed-test-set arms on the identical 4,650-image reference test set (`T_off`).
  - `dermoscopy_official_test_reference.csv` — Reference fixed test list (4,650 public `ISIC_...` IDs, `group_id`, `client_id`) enabling independent recomputation of test-group overlap percentages from CSV files alone.
  - `dermoscopy_three_arm_balance_verified.json` — Per-client and total balance statistics verified against sealed experimental records.
- `lowlabel_prostate/` — Low-label (K = 1 and K = 2 labeled patients per site) manifests and de-identified per-patient metrics:
  - `selected_labeled_patients.csv` — Selected labeled patient IDs per fold and site for each seed (3-fold out-of-fold protocol; seeds 0, 1, 42 change both patient subset draw and network initialization simultaneously).
  - `oof_patient_metrics.csv` — Per-patient out-of-fold Dice and HD95 (mm) values for the 6 methods whose per-patient OOF predictions were saved in the source runs across all 6 (K, seed) settings (6 × 116 × 6 = 4,176 rows). Note: the full-label reference arm (`6_Centralized-Pooled-Full-Reference`) has its aggregate metrics preserved in the normalized JSONs and strict CI files, but per-patient OOF predictions for that arm were not cached in the source JSONs.
  - `lowlabel_oof_reference_summary.json` — Reference per-seed and 3-seed mean±SD summaries computed from full-precision OOF records (sample SD, ddof=1, rounded to 2 decimals for 3-seed summaries).
- `results/normalized_json/` — Complete normalized versions of all 20 sealed result files, with legacy internal key names mapped to descriptive public names (see `LEGACY_KEY_MAPPING.md`) and local filesystem path fields removed. Every numeric and textual metric value is preserved unmodified.
- `LEGACY_KEY_MAPPING.md` — Human-readable table mapping legacy internal JSON key names to public names in this release.
- `scripts/reproduce_offline.py` — Standalone offline verifier.

## Important interpretive and licensing notes

1. `Centralized-Pooled` (and its public aliases such as `Full_Centralized_Pooled` or `6_Centralized-Pooled-Full-Reference`) denotes an **empirical reference under centralized pooled data access**, not a theoretical maximum or guaranteed upper limit.
2. Confidence intervals crossing zero indicate absence of a statistically significant detected difference at the tested sample size and seeds, not proof that two methods perform identically.
3. Paired intervals in the primary and supplementary strict CI files use 3-seed shared-cluster-index paired stratified bootstrap with 2,000 replicates; legacy intervals stored inside split-audit or Stage 2A summary subfields average per-seed bootstrap limits across three seeds and are labeled accordingly in the manuscript.
4. Original benchmark data must be obtained directly from their original distributors (FLamby / ISIC 2019 and Fed-Prostate) under their original licenses (including non-commercial terms where applicable, e.g., CC-BY-NC 4.0 for ISIC/FLamby distributed assets). Code in `scripts/` is released under the MIT License (see `LICENSE`); derived result JSONs and split manifests remain subject to upstream dataset terms and attribution requirements.

## Metric, architecture, and audit clarifications

- **Image-level vs. unique-group overlap naming**: In `dermoscopy_three_arm_balance_verified.json` and normalized JSONs, the preserved key `test_group_overlap_pct` measures **test-image group overlap** (fraction of test images whose `group_id` appears in training: `3,072/4,650 = 66.06%` on Official-Leaky, of which `3,066` [99.80%] overlap within the same client's training split and `6` [0.13% of `T_off`] overlap exclusively across Vienna clients C1--C2; `51.61--52.90%` across seeds on `SizeMatched_Mixed`). Corresponding unique test-group overlap rates are `2,304/3,762 = 61.24%` (Official-Leaky) and `47.29--48.17%` (`SizeMatched_Mixed`). Client C0 holds `5,180/6,114` (`84.7%`) of leaked training images.
- **Exact client-by-class parity (`Mixed` vs. `Purged`)**: Across all three seeds, `SizeMatched_Mixed` and `Purged_Clean` (`12,483` training images each) have identical counts in all 48 `(client_id, class)` cells (including `1,576` MEL images [12.63%] in both arms vs. `3,332` [17.92%] in Official-Leaky), while `SizeMatched_Mixed` contains `9,134--9,211` unique training groups vs. `8,071` in `Purged_Clean` (`+13.2--14.1%`).
- **Frozen-backbone Fed-ISIC classifier and schedule**: Feature-based Fed-ISIC audits use a two-layer MLP (`Linear(d->256) -> LayerNorm -> GELU -> Dropout(0.1) -> Linear(256->8)`) trained with SGD (`momentum=0.9`, base `lr=0.05`, `wd=1e-3`, `bs=256`; `FedProx mu=0.1`, `Ditto lambda=0.5`). Epochs: `Local-Only` 45 ep (per-client standardization and local BalSoft priors); federated arms 40 rounds x 2 local ep = 80 ep; `Local-FT` 80 + 15 ep (FT cosine `lr=0.01`); `Centralized-Pooled` 45 ep (global standardization and pooled BalSoft priors). End-to-end `resnet34.a1_in1k` uses `AdamW` (`lr=3e-4`, `wd=1e-4`, `bs=128`, `FedProx mu=0.01` with sensitivity `0.001`, `Ditto lambda=0.01`).
- **Prostate 3D HD95 and empty-mask rule**: 3D HD95 is computed in physical millimeters after nearest-neighbor resampling to `1.0 mm^3` isotropic resolution using NIfTI header voxel spacings. Under the pre-registered empty-mask rule, an empty prediction against a non-empty ground truth receives `Dice = 0.0%` and `HD95` equal to the 3D physical volume diagonal (mm), triggered twice across all runs (both in `Local-Only`: Rung 1 seed 42 `UCL Case35` `265.63 mm`, and `K=1` seed 42 `RUNMC Case06` `291.86 mm`).
- **Cross-script DiD anchor check**: In `dermoscopy_did_interaction_ci.json`, strict two-decimal comparison matches `6/8` point estimates identically (`8/8` within `0.01 pp`) and `8/8` 95% CI lower and upper bounds identically.
