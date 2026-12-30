# Legacy to Public Key Mapping (`LEGACY_KEY_MAPPING.md`)

This document is the single human-readable reference inside `open_release/` listing historical internal key names.
All normalized JSON files under `results/normalized_json/` and CSV manifests use only the public names below (right column).
Internal method-step and CI number values were never changed; local machine filesystem path fields (`preds_npz`) were removed entirely.

| Legacy internal key | Public key in this release | Measured occurrences in 20 sealed JSONs | Where it appeared | Replacement rule |
|---|---|---|---|---|
| `6_Centralized-Oracle(Full)` | `6_Centralized-Pooled-Full-Reference` | **6** | `/summaries` in low-label K1/K2 JSONs | Exact key rename only; values unchanged |
| `paired_bootstrap_oracle_minus_method` | `paired_bootstrap_centralized_pooled_minus_method` | **6** | top-level in low-label K1/K2 JSONs | Exact key rename only; values unchanged |
| `oracle_macro_dice` | `centralized_pooled_macro_dice` | **6** | `/diagnostics` in low-label K1/K2 JSONs | Exact key rename only; values unchanged |
| `gap_oracle_minus_ft` | `gap_centralized_pooled_minus_ft` | **6** | `/diagnostics` in low-label K1/K2 JSONs | Exact key rename only; values unchanged |
| `gap_oracle_minus_fedsemi` | `gap_centralized_pooled_minus_fedsemi` | **6** | `/diagnostics` in low-label K1/K2 JSONs | Exact key rename only; values unchanged |
| `has_3pp_headroom_vs_oracle` | `exceeds_centralized_pooled_by_3pp_flag` | **6** | `/diagnostics` in low-label K1/K2 JSONs | Exact key rename only; values unchanged |
| `delta_size_Off_minus_Matched` | `delta_composite_vs_mixed_Off_minus_Mixed` | **10** | `/summary/{method}` in three-arm audit JSON (composite vs size-matched mixed contrast; NOT pure single-factor size effect) | `Official_Leaky − SizeMatched_Mixed` composite difference (volume + composition + leakage); public name avoids causal single-factor mislabeling |
| `SizeMatched_Leaky` | `SizeMatched_Mixed` | **0** | 0 observed in 20 sealed JSONs (pre-specified alias guard) | Exact key rename only; values unchanged |
| `SizeEffect` | `CompositeVsMixedDifference` | **0** | 0 observed in 20 sealed JSONs (pre-specified alias guard) | Exact key rename only; values unchanged |
| `boot_vs_oracle` | `boot_vs_centralized_pooled` | **0** | 0 observed in 20 sealed JSONs (pre-specified alias guard) | Exact key rename only; values unchanged |

## Removed local filesystem path fields (not renamed)

- Removed field name: `preds_npz` — Measured occurrences: **1** (top-level of `exitA_fixB_same_testset_mel_scc_clinical.json`, holding a local Windows absolute path to a cached `.npz` prediction archive).
- This field is a local machine cache pointer, not an experimental metric; it is omitted completely from public files.

## Public JSON filename mapping

| Original internal JSON filename | Public filename in `results/normalized_json/` |
|---|---|
| `table1_verified_23papers.json` | `table1_23papers_literature_audit.json` |
| `exitA_step1_fedisic_global_disjoint_results.json` | `dermoscopy_global_resplit_3seed.json` |
| `exitA_same_testset_controlled_audit.json` | `dermoscopy_same_testset_three_arm.json` |
| `exitA_fixB_same_testset_mel_scc_clinical.json` | `dermoscopy_clinical_safety_three_arm_ci.json` |
| `exitA_fixB_did_interaction_ci.json` | `dermoscopy_did_interaction_ci.json` |
| `exitA_fixB_ditto_supplement_ci.json` | `dermoscopy_ditto_supplement_ci.json` |
| `exitA_stage2A_resnet34_fedisic_results.json` | `dermoscopy_resnet34_end_to_end.json` |
| `exitA_stage2A_fedprox_mu0001_sensitivity.json` | `dermoscopy_fedprox_mu0001_sensitivity.json` |
| `stage2B_scratch_unet_3seed_results.json` | `prostate_scratch_unet_3seed.json` |
| `stage2B_resnet34_unet_3seed_results.json` | `prostate_resnet34_unet_3seed.json` |
| `stage2B_dinov2_lora_3seed_results.json` | `prostate_dinov2_lora_3seed.json` |
| `patch3_prostate_protocol_pitfalls_seed42_pilot.json` | `prostate_slice_protocol_pilot_seed42.json` |
| `strict_3seed_paired_ci.json` | `strict_paired_ci_primary.json` |
| `strict_3seed_supplement_ci.json` | `strict_paired_ci_supplement.json` |
| `cand2_lowlabel_k1_seed0.json` | `prostate_lowlabel_K1_seed0.json` |
| `cand2_lowlabel_k1_seed1.json` | `prostate_lowlabel_K1_seed1.json` |
| `cand2_lowlabel_k1_seed42.json` | `prostate_lowlabel_K1_seed42.json` |
| `cand2_lowlabel_k2_seed0.json` | `prostate_lowlabel_K2_seed0.json` |
| `cand2_lowlabel_k2_seed1.json` | `prostate_lowlabel_K2_seed1.json` |
| `cand2_lowlabel_k2_seed42.json` | `prostate_lowlabel_K2_seed42.json` |
