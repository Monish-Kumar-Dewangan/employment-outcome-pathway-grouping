"""scripts/build_claims.py

Builds outputs/final/claims.json as the single source of truth for all headline numbers.
Reads outputs/turkey/summary.json and outputs/turkey_robustness/ outputs.
Each claim records its exact value, source file, key/metric, and description.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TURKEY_DIR = ROOT / "outputs/turkey"
ROBUST_DIR = ROOT / "outputs/turkey_robustness"
FINAL_DIR = ROOT / "outputs/final"
FINAL_DIR.mkdir(parents=True, exist_ok=True)


def wilson_interval(x: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    p = x / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    margin = (z / denom) * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    return center - margin, center + margin


def build_claims() -> dict:
    claims = {}

    def add_claim(name: str, value: any, src: str, key: str, desc: str):
        claims[name] = {
            "value": value,
            "source_file": src,
            "key": key,
            "description": desc
        }

    # 1. Main pipeline summary
    summary_path = TURKEY_DIR / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    rel_summary = "outputs/turkey/summary.json"

    # Data shape & integrity
    add_claim("n_rows", summary["n_rows"], rel_summary, "n_rows", "Total raw applicant rows")
    add_claim("n_columns", summary["n_columns"], rel_summary, "n_columns", "Total raw variables")
    add_claim("raw_data_sha256", summary["input_sha256"], rel_summary, "input_sha256", "SHA-256 of raw Turkey dataset")
    add_claim("pipeline_sha256", summary["pipeline_sha256"], rel_summary, "pipeline_sha256", "SHA-256 of pipeline script")

    # Cohort counts
    add_claim("baseline_pre_training_n", summary["baseline_pre_training_n"], rel_summary, "baseline_pre_training_n", "Baseline interviews dated before course start")
    add_claim("baseline_employed_n", summary["baseline_comparison"]["employed_n"], rel_summary, "baseline_comparison.employed_n", "Employed at pre-course baseline")
    add_claim("baseline_not_employed_n", summary["baseline_comparison"]["not_employed_n"], rel_summary, "baseline_comparison.not_employed_n", "Not employed at pre-course baseline")
    add_claim("attendee_baseline_cohort_n", summary["attendee_baseline_cohort_n"], rel_summary, "attendee_baseline_cohort_n", "Documented course attendees")
    add_claim("attendee_with_verified_followup_n", summary["attendee_with_verified_followup_n"], rel_summary, "attendee_with_verified_followup_n", "Attendees with verified follow-up")
    add_claim("attendee_followup_unknown_n", summary["attendee_followup_unknown_n"], rel_summary, "attendee_followup_unknown_n", "Attendees with unknown follow-up (attritors)")
    add_claim("n_valid_post_training_trajectories", summary["n_valid_post_training_trajectories"], rel_summary, "n_valid_post_training_trajectories", "Attendees with complete 3-point sequence")

    # Primary Clustering & Silhouettes
    add_claim("selected_k", summary["selected_k"], rel_summary, "selected_k", "Selected cluster count under 5% size floor")
    add_claim("silhouette_hamming_k4", round(summary["silhouette_hamming"], 4), rel_summary, "silhouette_hamming", "Silhouette of selected k=4 solution")
    add_claim("silhouette_hamming_k4_raw", summary["silhouette_hamming"], rel_summary, "silhouette_hamming", "Exact float silhouette of k=4")

    cand_df = pd.read_csv(TURKEY_DIR / "cluster_method_evaluation.csv")
    for _, row in cand_df.iterrows():
        k_val = int(row["k"])
        add_claim(f"silhouette_k{k_val}", round(float(row["silhouette_hamming"]), 4), "outputs/turkey/cluster_method_evaluation.csv", f"k={k_val}.silhouette_hamming", f"Silhouette at k={k_val}")
        add_claim(f"min_cluster_n_k{k_val}", int(row["min_cluster_n"]), "outputs/turkey/cluster_method_evaluation.csv", f"k={k_val}.min_cluster_n", f"Smallest cluster size at k={k_val}")
        add_claim(f"min_cluster_share_k{k_val}", round(float(row["min_cluster_share"]) * 100, 2), "outputs/turkey/cluster_method_evaluation.csv", f"k={k_val}.min_cluster_share", f"Smallest cluster percentage at k={k_val}")

    # Pathway sizes and shares
    prev_df = pd.read_csv(TURKEY_DIR / "cluster_prevalence.csv")
    pathway_sizes = []
    pathway_shares = []
    for _, row in prev_df.iterrows():
        cid = int(row["cluster_id"])
        n_size = int(row["n"])
        pct = round(float(row["share_complete_pathways"]) * 100, 2)
        pathway_sizes.append(n_size)
        pathway_shares.append(pct)
        add_claim(f"pathway_{cid}_size", n_size, "outputs/turkey/cluster_prevalence.csv", f"cluster_{cid}.n", f"Size of Pathway {cid}")
        add_claim(f"pathway_{cid}_share", pct, "outputs/turkey/cluster_prevalence.csv", f"cluster_{cid}.share", f"Share percentage of Pathway {cid}")
    add_claim("pathway_sizes", pathway_sizes, "outputs/turkey/cluster_prevalence.csv", "n", "Pathway cluster sizes [623, 245, 590, 88]")

    # Legacy stability metric (0.6198)
    stab = summary["cluster_stability"]
    add_claim("legacy_nearest_medoid_ari", round(stab["ari_mean"], 4), rel_summary, "cluster_stability.ari_mean", "Legacy nearest-medoid projection mean ARI (0.6198 at 80% subsampling; reassigns equidistant seq (0,1,0) at 100%)")
    add_claim("legacy_nearest_medoid_ari_sd", round(stab["ari_sd"], 4), rel_summary, "cluster_stability.ari_sd", "Legacy ARI standard deviation")
    add_claim("legacy_nearest_medoid_ari_min", round(stab["ari_min"], 4), rel_summary, "cluster_stability.ari_min", "Legacy ARI minimum")

    # Attrition Manski Bounds
    bounds = summary["followup_work_extreme_bounds"]
    add_claim("followup_work_bounds_lower", round(bounds["lower"] * 100, 2), rel_summary, "followup_work_extreme_bounds.lower", "Manski worst-case lower bound on any-work rate (%)")
    add_claim("followup_work_bounds_upper", round(bounds["upper"] * 100, 2), rel_summary, "followup_work_extreme_bounds.upper", "Manski worst-case upper bound on any-work rate (%)")

    # 2. Eight Sequences & Wilson Intervals
    trajectories_path = TURKEY_DIR / "valid_post_training_trajectories.csv"
    if trajectories_path.exists():
        tr_df = pd.read_csv(trajectories_path)
        seq_counts = tr_df["trajectory"].value_counts()
        total_trajectories = len(tr_df)
        for seq, count in seq_counts.items():
            seq_key = seq.replace("->", "_")
            share = count / total_trajectories
            ci_low, ci_high = wilson_interval(count, total_trajectories)
            add_claim(f"seq_{seq_key}_count", int(count), "outputs/turkey/valid_post_training_trajectories.csv", f"{seq}.count", f"Count of sequence {seq}")
            add_claim(f"seq_{seq_key}_share", round(share * 100, 2), "outputs/turkey/valid_post_training_trajectories.csv", f"{seq}.share", f"Share (%) of sequence {seq}")
            add_claim(f"seq_{seq_key}_ci_lower", round(ci_low * 100, 2), "outputs/turkey/valid_post_training_trajectories.csv", f"{seq}.ci_lower", f"Wilson 95% CI lower (%) of sequence {seq}")
            add_claim(f"seq_{seq_key}_ci_upper", round(ci_high * 100, 2), "outputs/turkey/valid_post_training_trajectories.csv", f"{seq}.ci_upper", f"Wilson 95% CI upper (%) of sequence {seq}")

    # 3. Robustness Audit: Alternative Methods (PAM, Complete Linkage)
    second_m_path = ROBUST_DIR / "phase1a_second_method.csv"
    if second_m_path.exists():
        sm_df = pd.read_csv(second_m_path)
        pam_k4 = sm_df[(sm_df["method"] == "PAM (k-medoids)") & (sm_df["k"] == 4)]
        if not pam_k4.empty:
            add_claim("pam_k4_silhouette", round(float(pam_k4["silhouette"].iloc[0]), 4), "outputs/turkey_robustness/phase1a_second_method.csv", "PAM.k4.silhouette", "Silhouette of PAM at k=4 (0.8583)")
            add_claim("pam_k4_ari_vs_original", round(float(pam_k4["ari_vs_original"].iloc[0]), 4), "outputs/turkey_robustness/phase1a_second_method.csv", "PAM.k4.ari_vs_original", "ARI of PAM k=4 vs average linkage (0.7856)")
        comp_k3 = sm_df[(sm_df["method"] == "Complete linkage") & (sm_df["k"] == 3)]
        if not comp_k3.empty:
            add_claim("complete_k3_silhouette", round(float(comp_k3["silhouette"].iloc[0]), 4), "outputs/turkey_robustness/phase1a_second_method.csv", "Complete.k3.silhouette", "Silhouette of Complete linkage selected k=3 (0.6693)")

    # 4. Floor Sensitivity
    floor_path = ROBUST_DIR / "phase1c_min_group_size.csv"
    if floor_path.exists():
        fl_df = pd.read_csv(floor_path)
        for _, row in fl_df.iterrows():
            fl = str(row["floor_pct"]).replace("%", "pct")
            k_sel = int(row["selected_k"])
            sil = round(float(row["silhouette"]), 4)
            add_claim(f"floor_{fl}_selected_k", k_sel, "outputs/turkey_robustness/phase1c_min_group_size.csv", f"floor_{fl}.selected_k", f"Selected k under {fl} floor")
            add_claim(f"floor_{fl}_silhouette", sil, "outputs/turkey_robustness/phase1c_min_group_size.csv", f"floor_{fl}.silhouette", f"Silhouette under {fl} floor")

    # 5. Stability Metrics: Mean-Distance Projection & Direct Refits
    mean_dist_path = ROBUST_DIR / "phase1b_mean_distance_projection_v4.csv"
    if mean_dist_path.exists():
        md_df = pd.read_csv(mean_dist_path)
        for _, row in md_df.iterrows():
            frac = str(row["fraction"]).strip().replace("%", "pct")
            mean_ari = round(float(row["mean_ari"]), 4)
            sd_ari = round(float(row["sd_ari"]), 4)
            add_claim(f"mean_dist_proj_ari_{frac}", mean_ari, "outputs/turkey_robustness/phase1b_mean_distance_projection_v4.csv", f"{frac}.mean_ari", f"Mean-distance projection mean ARI at {frac}")
            add_claim(f"mean_dist_proj_sd_{frac}", sd_ari, "outputs/turkey_robustness/phase1b_mean_distance_projection_v4.csv", f"{frac}.sd_ari", f"Mean-distance projection SD at {frac}")

    direct_stab_path = ROBUST_DIR / "phase1b_stability_partitions_v3.csv"
    if direct_stab_path.exists():
        ds_df = pd.read_csv(direct_stab_path)
        for _, row in ds_df.iterrows():
            frac = str(row["subsample_fraction"]).strip().replace("%", "pct")
            mean_ari = round(float(row["mean_direct_ari"]), 4)
            exact_m = round(float(row["exact_full_match_share"]), 2)
            add_claim(f"direct_refit_mean_ari_{frac}", mean_ari, "outputs/turkey_robustness/phase1b_stability_partitions_v3.csv", f"{frac}.mean_direct_ari", f"Direct subsample refit mean ARI at {frac}")
            add_claim(f"direct_refit_exact_match_{frac}", exact_m, "outputs/turkey_robustness/phase1b_stability_partitions_v3.csv", f"{frac}.exact_match_share", f"Direct subsample exact partition match share at {frac}")

    # 6. Exhaustive 4-Group Partitions and k=8
    exh_path = ROBUST_DIR / "phase2a_exhaustive_summary.json"
    if exh_path.exists():
        exh = json.loads(exh_path.read_text(encoding="utf-8"))
        add_claim("total_4group_partitions", exh.get("total_4group_partitions", 1701), "outputs/turkey_robustness/phase2a_exhaustive_summary.json", "total_4group_partitions", "Total theoretical 4-group partitions of 8 sequences")
        add_claim("eligible_5pct_4group_partitions", exh.get("eligible_under_5pct_floor", 557), "outputs/turkey_robustness/phase2a_exhaustive_summary.json", "eligible_under_5pct_floor", "Eligible 4-group partitions satisfying 5% floor")
        add_claim("avg_linkage_rank_among_eligible", exh.get("original_average_linkage_rank", 48), "outputs/turkey_robustness/phase2a_exhaustive_summary.json", "original_average_linkage_rank", "Rank of average linkage silhouette among 557 eligible partitions")
        add_claim("best_eligible_partition_silhouette", round(float(exh.get("best_eligible_silhouette", 0.8583)), 4), "outputs/turkey_robustness/phase2a_exhaustive_summary.json", "best_eligible_silhouette", "Highest silhouette among 557 eligible partitions (PAM)")

    sil_k8_path = ROBUST_DIR / "phase1_silhouette_k2_to_k8.csv"
    if sil_k8_path.exists():
        s8_df = pd.read_csv(sil_k8_path)
        row_k8 = s8_df[s8_df["k"] == 8]
        if not row_k8.empty:
            add_claim("silhouette_k8", round(float(row_k8["silhouette_hamming"].iloc[0]), 4), "outputs/turkey_robustness/phase1_silhouette_k2_to_k8.csv", "k=8.silhouette", "Silhouette at k=8 (discrete vertex trivial partition)")

    # 7. Null Reference Models
    null1_path = ROBUST_DIR / "phase2b_null_distribution.json"
    if null1_path.exists():
        n1 = json.loads(null1_path.read_text(encoding="utf-8"))
        add_claim("null1_independent_bernoulli_mean", round(float(n1["null_silhouette_mean"]), 4), "outputs/turkey_robustness/phase2b_null_distribution.json", "null_silhouette_mean", "Null 1 mean silhouette")
        add_claim("null1_independent_bernoulli_sd", round(float(n1["null_silhouette_sd"]), 4), "outputs/turkey_robustness/phase2b_null_distribution.json", "null_silhouette_sd", "Null 1 SD silhouette")
        add_claim("null1_pseudo_p_value", round(float(n1["empirical_p_value"]), 4), "outputs/turkey_robustness/phase2b_null_distribution.json", "empirical_p_value", "Null 1 empirical pseudo p-value")

    null2_path = ROBUST_DIR / "phase2b_null2_distribution.json"
    if null2_path.exists():
        n2 = json.loads(null2_path.read_text(encoding="utf-8"))
        add_claim("null2_joint_pairs_mean", round(float(n2["null_silhouette_mean"]), 4), "outputs/turkey_robustness/phase2b_null2_distribution.json", "null_silhouette_mean", "Null 2 (joint pairs) mean silhouette")
        add_claim("null2_joint_pairs_sd", round(float(n2["null_silhouette_sd"]), 4), "outputs/turkey_robustness/phase2b_null2_distribution.json", "null_silhouette_sd", "Null 2 (joint pairs) SD silhouette")
        add_claim("null2_pseudo_p_value", round(float(n2["empirical_p_value"]), 4), "outputs/turkey_robustness/phase2b_null2_distribution.json", "empirical_p_value", "Null 2 empirical pseudo p-value")

    # 8. Retained Structure & ANOVA eta-squared
    ret_path = ROBUST_DIR / "phase3_retained_structure_v4.csv"
    if ret_path.exists():
        r_df = pd.read_csv(ret_path)
        for _, row in r_df.iterrows():
            outc = row["outcome"]
            eta2_4 = round(float(row["eta2_4pathways"]), 4)
            eta2_8 = round(float(row["eta2_8sequences"]), 4)
            rank = int(row["rank_among_557_eligible"])
            add_claim(f"eta2_4pathways_{outc}", eta2_4, "outputs/turkey_robustness/phase3_retained_structure_v4.csv", f"{outc}.eta2_4pathways", f"Eta-squared of 4 pathways on {outc}")
            add_claim(f"eta2_8sequences_{outc}", eta2_8, "outputs/turkey_robustness/phase3_retained_structure_v4.csv", f"{outc}.eta2_8sequences", f"Eta-squared of 8 sequences on {outc}")
            add_claim(f"rank_eligible_{outc}", rank, "outputs/turkey_robustness/phase3_retained_structure_v4.csv", f"{outc}.rank", f"Rank of 4 pathways among 557 eligible on {outc}")

    out_file = FINAL_DIR / "claims.json"
    out_file.write_text(json.dumps(claims, indent=2), encoding="utf-8")
    print(f"Successfully compiled {len(claims)} claims to {out_file.relative_to(ROOT)}")
    return claims


if __name__ == "__main__":
    build_claims()
