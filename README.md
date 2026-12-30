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
