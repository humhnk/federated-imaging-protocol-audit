#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone offline verification script for the open-release package.
Uses ONLY the Python standard library (csv, json, math, statistics, pathlib).
No GPU, no PyTorch, no NumPy, no original images or model weights required.
Run from anywhere:
    python scripts/reproduce_offline.py
"""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def read_csv(rel):
    with open(BASE / rel, "r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def read_json(rel):
    with open(BASE / rel, "r", encoding="utf-8") as fh:
        return json.load(fh)


def balance_table_from_rows(rows, ref_rows):
    te_g = [r["group_id"] for r in ref_rows]
    te_c = [int(r["client_id"]) for r in ref_rows]
    te_g_set = set(te_g)
    sel_g = [r["group_id"] for r in rows]
    sel_c = [int(r["client_id"]) for r in rows]
    sel_g_set = set(sel_g)
    out = {}
    for k in range(6):
        gk = [g for g, c in zip(sel_g, sel_c) if c == k]
        ek_g = [g for g, c in zip(te_g, te_c) if c == k]
        n_img = len(gk)
        n_grp = len(set(gk))
        n_lk = sum(1 for g in gk if g in te_g_set)
        te_ov = (sum(1 for g in ek_g if g in sel_g_set) / len(ek_g) * 100.0) if ek_g else 0.0
        out[f"C{k}"] = {
            "n_train": n_img, "n_unique_groups": n_grp, "imgs_per_group": round(n_img / max(1, n_grp), 2),
            "n_leaked_train_imgs": n_lk, "leaked_train_pct": round(n_lk / max(1, n_img) * 100.0, 1),
            "test_group_overlap_pct": round(te_ov, 2),
        }
    n_tot = len(rows)
    n_gt = len(sel_g_set)
    n_lt = sum(1 for g in sel_g if g in te_g_set)
    tot_ov = sum(1 for g in te_g if g in sel_g_set) / len(te_g) * 100.0
    out["Total"] = {
        "n_train": n_tot, "n_unique_groups": n_gt, "imgs_per_group": round(n_tot / max(1, n_gt), 2),
        "n_leaked_train_imgs": n_lt, "leaked_train_pct": round(n_lt / max(1, n_tot) * 100.0, 1),
        "test_group_overlap_pct": round(tot_ov, 2),
    }
    return out


def main():
    checks = []
    failures = []

    def verify(name, ok, detail=""):
        checks.append({"name": name, "passed": bool(ok), "detail": detail})
        if not ok:
            failures.append({"name": name, "detail": detail})

    ref_rows = read_csv("splits/dermoscopy_official_test_reference.csv")
    ref_groups = {r["group_id"] for r in ref_rows}
    verify("official_reference_test_count", len(ref_rows) == 4650, f"count={len(ref_rows)}")
    verify("official_reference_unique_groups", len(ref_groups) == 3762, f"unique_groups={len(ref_groups)}")

    # 1. Clean global group-disjoint re-splits: group_id overlap == 0, test sizes match manifest summary
    clean_sum = read_json("splits/dermoscopy_clean_global_disjoint_summary.json")
    for seed in (0, 1, 42):
        rows = read_csv(f"splits/dermoscopy_clean_global_disjoint_seed{seed}.csv")
        verify(f"clean_seed{seed}_row_count_23247", len(rows) == 23247, f"rows={len(rows)}")
        tr_g = {r["group_id"] for r in rows if r["split"] == "train"}
        te_g = {r["group_id"] for r in rows if r["split"] == "test"}
        n_te = sum(1 for r in rows if r["split"] == "test")
        n_tr = sum(1 for r in rows if r["split"] == "train")
        sinfo = clean_sum["seeds"][str(seed)]
        verify(f"clean_seed{seed}_zero_global_group_overlap", len(tr_g & te_g) == 0, f"overlap={len(tr_g & te_g)}")
        verify(f"clean_seed{seed}_split_sizes_match_summary",
               n_tr == sinfo["n_train"] and n_te == sinfo["n_test"],
               f"tr={n_tr}/{sinfo['n_train']}, te={n_te}/{sinfo['n_test']}")

    # 2. Three-arm lists on fixed T_off: independently recompute full balance tables from CSVs
    three_arm_ref = read_json("splits/dermoscopy_three_arm_balance_verified.json")["arms"]
    arm_files = {
        "Official_Leaky": "dermoscopy_three_arm_official_train.csv",
        "Purged_Clean": "dermoscopy_three_arm_purged_train.csv",
        "SizeMatched_Mixed_seed0": "dermoscopy_three_arm_mixed_seed0_train.csv",
        "SizeMatched_Mixed_seed1": "dermoscopy_three_arm_mixed_seed1_train.csv",
        "SizeMatched_Mixed_seed42": "dermoscopy_three_arm_mixed_seed42_train.csv",
    }
    for arm, fn in arm_files.items():
        rows = read_csv("splits/" + fn)
        bt = balance_table_from_rows(rows, ref_rows)
        verify(f"three_arm_{arm}_balance_matches_sealed_reference", bt == three_arm_ref[arm],
               f"Total n_train={bt['Total']['n_train']}, leaked={bt['Total']['leaked_train_pct']}%, overlap={bt['Total']['test_group_overlap_pct']}%")
    purged_rows = read_csv("splits/dermoscopy_three_arm_purged_train.csv")
    verify("purged_clean_global_disjoint_from_Toff",
           not ({r["group_id"] for r in purged_rows} & ref_groups), "Purged training groups intersect T_off groups")

    # 3. Low-label OOF per-patient metrics -> per-seed and 3-seed mean/sd recomputation
    oof_rows = read_csv("lowlabel_prostate/oof_patient_metrics.csv")
    ref_low = read_json("lowlabel_prostate/lowlabel_oof_reference_summary.json")
    grouped = {}
    for r in oof_rows:
        key = (int(r["k_lab"]), int(r["seed"]), r["method"])
        grouped.setdefault(key, []).append((r["site"], float(r["dice"]), float(r["hd95"])))
    verify("oof_rows_total_4176", len(oof_rows) == 4176, f"rows={len(oof_rows)}")
    per_seed_vals = {}
    for (klab, seed, method), vals in sorted(grouped.items()):
        sites = sorted({s for s, _, _ in vals})
        site_d = [statistics.mean([d for s, d, _ in vals if s == site]) for site in sites]
        site_h = [statistics.mean([h for s, _, h in vals if s == site]) for site in sites]
        mac, wst, h95 = statistics.mean(site_d), min(site_d), statistics.mean(site_h)
        ref_entry = ref_low["per_seed"][f"K{klab}"][str(seed)][method]
        ok = (abs(mac - ref_entry["macro_dice"]) < 1e-9 and abs(wst - ref_entry["worst_dice"]) < 1e-9
              and abs(h95 - ref_entry["macro_hd95"]) < 1e-9)
        verify(f"oof_K{klab}_seed{seed}_{method}_matches_reference", ok, f"macro={mac:.6f}, worst={wst:.6f}")
        per_seed_vals.setdefault((klab, method), []).append((mac, wst, h95))

    for (klab, method), triples in sorted(per_seed_vals.items()):
        ref3 = ref_low["summary_3seed_from_full_precision"][f"K{klab}"][method]
        ok_all = True
        for idx, mk in enumerate(("macro_dice", "worst_dice", "macro_hd95")):
            arr = [t[idx] for t in triples]
            mean_r = round(statistics.mean(arr), 2)
            sd_r = round(statistics.stdev(arr), 2) if len(arr) > 1 else 0.0
            if mean_r != ref3[f"{mk}_mean"] or sd_r != ref3[f"{mk}_sd"]:
                ok_all = False
        verify(f"three_seed_mean_sd_K{klab}_{method}", ok_all, f"n_seeds={len(triples)}")

    # 4. Low-label 3-seed strict CIs vs primary/supplement strict files consistency presence check
    ci_p = read_json("results/normalized_json/strict_paired_ci_primary.json")
    ci_s = read_json("results/normalized_json/strict_paired_ci_supplement.json")
    verify("strict_ci_stage3_K1_K2_present", "stage3" in ci_p and "K1" in ci_p["stage3"] and "K2" in ci_p["stage3"], "stage3 CI sections present")
    verify("strict_ci_stage2B_3_rungs_present", all(r in ci_p.get("stage2B", {}) for r in ("scratch_unet", "resnet34_unet", "dinov2_lora")), "3 rungs present in strict CI")

    # 5. Selected labeled patients file integrity
    sp_rows = read_csv("lowlabel_prostate/selected_labeled_patients.csv")
    expected_sp_rows = 0
    for klab, k_exp in ((1, 1), (2, 2)):
        for seed in (0, 1, 42):
            doc = read_json(f"results/normalized_json/prostate_lowlabel_K{klab}_seed{seed}.json")
            n_fold_rows = 0
            for fold_dict in doc["selected_labeled_patients"].values():
                for site, pids in fold_dict.items():
                    n_fold_rows += len(pids)
            expected_sp_rows += n_fold_rows
    verify("selected_labeled_patients_csv_matches_json_manifests", len(sp_rows) == expected_sp_rows,
           f"csv_rows={len(sp_rows)}, expected={expected_sp_rows}")

    # 6. Cross-script DiD anchor strict two-decimal check (6/8 exact, 8/8 within 0.01 pp, 8/8 CI bounds identical)
    did_doc = read_json("results/normalized_json/dermoscopy_did_interaction_ci.json")
    ac_list = did_doc.get("anchor_checks", [])
    n_ex = sum(1 for a in ac_list if a["got"] == a["ref"] and a["exact_match"] is True)
    n_ci_eq = sum(1 for a in ac_list if a["got"][1:] == a["ref"][1:])
    max_pt_diff = max(abs(round(a["got"][0] - a["ref"][0], 4)) for a in ac_list) if ac_list else 999.0
    verify("did_anchor_strict_6_of_8_and_ci_exact",
           len(ac_list) == 8 and n_ex == 6 and did_doc.get("anchor_exact_matches") == "6/8"
           and n_ci_eq == 8 and max_pt_diff <= 0.0101,
           f"exact={did_doc.get('anchor_exact_matches')}, ci_eq={n_ci_eq}/8, max_pt_diff={max_pt_diff:.2f}")

    summary = {
        "passed": len(failures) == 0,
        "total_checks": len(checks),
        "passed_checks": sum(1 for c in checks if c["passed"]),
        "failed_checks": len(failures),
        "failures": failures,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if failures:
        print("OPEN_RELEASE_OFFLINE_VERIFICATION_FAILED")
        sys.exit(1)
    print("OPEN_RELEASE_OFFLINE_VERIFICATION_PASSED")
    sys.exit(0)


if __name__ == "__main__":
    main()
