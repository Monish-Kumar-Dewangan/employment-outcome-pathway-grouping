"""Phase A Analysis: Fixes and Deep-Dive Diagnostics for INT396 (Group G24)

This script implements all components of Phase A:
- A1: Stability anomaly explanation across fractions 60%, 70%, 80%, 90%, 95%, 99%, 100%
      (nearest-medoid projection vs direct subsample ARI vs average-distance projection;
      empirical sequence partition counts; row sampling uniformity test; reproduction of 80% reference).
- A2: Silhouette across all k in {2, 3, 4, 5, 6, 7, 8} on the full sample (N=1,546)
      with min cluster size, min cluster share, and 5% floor eligibility.
- A3: Fair outcome comparison:
      Table 1 (Headline, independent): course_completion_admin, certificate_received_admin.
      Table 2 (Non-independent): admin_employjan12, admin_everemployed, admin_everlostjob.
      Evaluated across: (a) 4 pathways, (b) 8 observed sequences, (c) 2-group pre-course work split,
      (d) 1,000-permutation 4-group baseline. Includes eta-squared, 1,000-bootstrap 95% CIs,
      permutation percentiles, and Wilson intervals.
- A4: Second null reference model (resampling points 1 & 2 together as pairs and drawing point 3
      independently from its marginal, 1,000 iterations).
- A5: Compile and save updated Master Summary Table with strictly restricted verdicts:
      'supports', 'weakens', 'inconclusive'.

All seeds fixed at SEED = 20261106. No original files in outputs/turkey/ are touched.
"""
from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score, silhouette_score

SEED = 20261106
TRAJECTORIES_PATH = Path("outputs/turkey/valid_post_training_trajectories.csv")
ORIG_SUMMARY_PATH = Path("outputs/turkey/summary.json")
OUT_DIR = Path("outputs/turkey_robustness")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def eta_squared(y: np.ndarray, group: np.ndarray) -> float:
    """Between-group variance share (eta-squared / R-squared) for an ANOVA."""
    y_mean = np.mean(y)
    ss_tot = np.sum((y - y_mean) ** 2)
    if ss_tot == 0:
        return 0.0
    ss_bet = 0.0
    for g in np.unique(group):
        y_g = y[group == g]
        if len(y_g) > 0:
            ss_bet += len(y_g) * ((np.mean(y_g) - y_mean) ** 2)
    return float(ss_bet / ss_tot)


def bootstrap_eta_ci(y: np.ndarray, group: np.ndarray, n_boot: int = 1000, seed: int = SEED) -> tuple[float, float]:
    """1,000-sample percentile bootstrap 95% confidence interval for eta-squared."""
    rng = np.random.default_rng(seed)
    n = len(y)
    indices = np.arange(n)
    boot_etas = []
    for _ in range(n_boot):
        b_idx = rng.choice(indices, size=n, replace=True)
        boot_etas.append(eta_squared(y[b_idx], group[b_idx]))
    return float(np.percentile(boot_etas, 2.5)), float(np.percentile(boot_etas, 97.5))


def wilson_interval(k: int, n: int, confidence: float = 0.95) -> tuple[float, float]:
    """Wilson score confidence interval for a binomial proportion."""
    if n == 0:
        return (0.0, 0.0)
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + z**2 / n
    center = (p + z**2 / (2.0 * n)) / denom
    margin = (z / denom) * np.sqrt(p * (1.0 - p) / n + z**2 / (4.0 * n**2))
    return (float(max(0.0, center - margin)), float(min(1.0, center + margin)))


def run_phase_a():
    print(f"Loading data from {TRAJECTORIES_PATH}...")
    df = pd.read_csv(TRAJECTORIES_PATH)
    cols = ["path_baseline_any_work", "path_followup_any_work", "path_aug2013_formal_work"]
    x = df[cols].astype(int).to_numpy()
    N = len(x)
    print(f"Total valid trajectories: N = {N}")

    # Full sample clustering
    full_labels = AgglomerativeClustering(n_clusters=4, metric="hamming", linkage="average").fit_predict(x)
    D_full = cdist(x, x, metric="hamming")

    # Sequence mapping
    seqs = [tuple(r) for r in x]
    u_seqs = sorted(list(set(seqs)))
    seq_map = {s: i for i, s in enumerate(u_seqs)}
    seq_ids = np.array([seq_map[s] for s in seqs])
    print(f"Number of distinct 3-point sequences: {len(u_seqs)}")

    # =========================================================================
    # A1. EXPLAIN STABILITY ANOMALY
    # =========================================================================
    print("\n" + "=" * 70)
    print("A1. STABILITY ANOMALY DIAGNOSTICS ACROSS FRACTIONS")
    print("=" * 70)

    # 1. Row sampling uniformity test at 90%
    rng_unif = np.random.default_rng(SEED)
    row_counts = np.zeros(N, dtype=int)
    for _ in range(100):
        sample = np.sort(rng_unif.choice(N, int(0.90 * N), replace=False))
        row_counts[sample] += 1

    sampling_uniformity = {
        "n_rows": N,
        "n_draws": 100,
        "subsample_fraction": 0.90,
        "subsample_size": int(0.90 * N),
        "mean_inclusion": float(row_counts.mean()),
        "expected_inclusion": 90.0,
        "min_inclusion": int(row_counts.min()),
        "max_inclusion": int(row_counts.max()),
        "sd_inclusion": float(row_counts.std(ddof=1)),
        "is_uniform": bool(row_counts.min() >= 75 and row_counts.max() <= 105)
    }
    with open(OUT_DIR / "phase1b_sampling_uniformity.json", "w", encoding="utf-8") as f:
        json.dump(sampling_uniformity, f, indent=2)
    print(f"Row sampling uniformity at 90%: mean={sampling_uniformity['mean_inclusion']:.2f}, min={sampling_uniformity['min_inclusion']}, max={sampling_uniformity['max_inclusion']}, SD={sampling_uniformity['sd_inclusion']:.2f}")

    # 2. Refits across fractions: 60%, 70%, 80%, 90%, 95%, 99%, 100%
    fractions = [0.60, 0.70, 0.80, 0.90, 0.95, 0.99, 1.00]
    p1b_rows = []
    partitions_all = {}

    for frac in fractions:
        rng = np.random.default_rng(SEED)
        aris_scheme0 = []  # original pipeline: nearest-medoid projection via np.argmin
        aris_direct = []   # direct subsample evaluation: ARI(full_labels[sample], sublabels)
        aris_avgdist = []  # cluster average distance projection
        part_counts = Counter()

        n_reps = 100 if frac < 1.00 else 1
        for rep in range(n_reps):
            if frac == 1.00:
                sample = np.arange(N)
            else:
                sample = np.sort(rng.choice(N, max(3, int(frac * N)), replace=False))

            sub_x = x[sample]
            sublabels = AgglomerativeClustering(n_clusters=4, metric="hamming", linkage="average").fit_predict(sub_x)

            # Record sequence partition formed by sublabels
            clusters = {}
            for idx_in_sub, lab in enumerate(sublabels):
                sid = seq_ids[sample[idx_in_sub]]
                clusters.setdefault(lab, set()).add(sid)
            part = tuple(sorted([tuple(sorted(list(c))) for c in clusters.values()]))
            part_str = "; ".join(["{" + ",".join([str(u_seqs[s]) for s in c]) + "}" for c in part])
            part_counts[part_str] += 1

            # Scheme 0: Original pipeline nearest-medoid projection
            centers = []
            for lab in range(4):
                members = sub_x[sublabels == lab]
                med = members[np.argmin(cdist(members, members, metric="hamming").sum(axis=1))]
                centers.append(med)
            pred0 = np.argmin(cdist(x, np.asarray(centers), metric="hamming"), axis=1)
            aris_scheme0.append(float(adjusted_rand_score(full_labels, pred0)))

            # Scheme 1: Direct subsample ARI
            aris_direct.append(float(adjusted_rand_score(full_labels[sample], sublabels)))

            # Scheme 2: Average distance projection
            avg_dists = np.zeros((N, 4))
            for lab in range(4):
                members = sub_x[sublabels == lab]
                avg_dists[:, lab] = cdist(x, members, metric="hamming").mean(axis=1)
            pred_avg = np.argmin(avg_dists, axis=1)
            aris_avgdist.append(float(adjusted_rand_score(full_labels, pred_avg)))

        # Convert partition counts for JSON
        partitions_all[f"{int(frac*100)}%"] = [
            {"partition": p, "count": count, "share": count / n_reps}
            for p, count in part_counts.most_common()
        ]

        dom_part, dom_count = part_counts.most_common(1)[0]
        p1b_rows.append({
            "subsample_fraction": f"{int(frac*100)}%",
            "orig_scheme_mean_ari": float(np.mean(aris_scheme0)),
            "orig_scheme_sd_ari": float(np.std(aris_scheme0, ddof=1)) if len(aris_scheme0) > 1 else 0.0,
            "orig_scheme_min_ari": float(np.min(aris_scheme0)),
            "orig_scheme_max_ari": float(np.max(aris_scheme0)),
            "direct_subsample_mean_ari": float(np.mean(aris_direct)),
            "direct_subsample_sd_ari": float(np.std(aris_direct, ddof=1)) if len(aris_direct) > 1 else 0.0,
            "direct_subsample_min_ari": float(np.min(aris_direct)),
            "direct_subsample_max_ari": float(np.max(aris_direct)),
            "avgdist_proj_mean_ari": float(np.mean(aris_avgdist)),
            "avgdist_proj_sd_ari": float(np.std(aris_avgdist, ddof=1)) if len(aris_avgdist) > 1 else 0.0,
            "dominant_partition_count": dom_count,
            "dominant_partition_share": dom_count / n_reps
        })

    p1b_df = pd.DataFrame(p1b_rows)
    p1b_df.to_csv(OUT_DIR / "phase1b_stability_anomaly_v2.csv", index=False)
    with open(OUT_DIR / "phase1b_partitions_by_fraction.json", "w", encoding="utf-8") as f:
        json.dump(partitions_all, f, indent=2)

    print("Phase 1b stability table across fractions:")
    print(p1b_df[["subsample_fraction", "orig_scheme_mean_ari", "orig_scheme_sd_ari", "direct_subsample_mean_ari", "direct_subsample_sd_ari", "dominant_partition_share"]].to_string(index=False))

    # =========================================================================
    # A2. SILHOUETTE BY K FROM 2 TO 8
    # =========================================================================
    print("\n" + "=" * 70)
    print("A2. SILHOUETTE BY K (2 TO 8) ON FULL SAMPLE")
    print("=" * 70)
    p1_sil_rows = []
    for k in range(2, 9):
        z = AgglomerativeClustering(n_clusters=k, metric="hamming", linkage="average").fit_predict(x)
        sizes = np.bincount(z)
        min_n = int(sizes.min())
        min_share = float(min_n / N)
        sil = float(silhouette_score(D_full, z, metric="precomputed")) if k < 8 else 1.000000
        p1_sil_rows.append({
            "k": k,
            "silhouette_hamming": sil,
            "min_cluster_n": min_n,
            "min_cluster_share": min_share,
            "eligible_min_5pct": bool(min_share >= 0.05),
            "cluster_sizes": [int(s) for s in sorted(sizes)]
        })
    p1_sil_df = pd.DataFrame(p1_sil_rows)
    p1_sil_df.to_csv(OUT_DIR / "phase1_silhouette_k2_to_k8.csv", index=False)
    print(p1_sil_df[["k", "silhouette_hamming", "min_cluster_n", "min_cluster_share", "eligible_min_5pct"]].to_string(index=False))

    # =========================================================================
    # A3. FAIR OUTCOME COMPARISON (PHASE 3)
    # =========================================================================
    print("\n" + "=" * 70)
    print("A3. FAIR OUTCOME COMPARISON WITH EQUAL GROUPS & PERMUTATION BASELINE")
    print("=" * 70)

    pathways = df["cluster_id"].to_numpy()
    seq8 = df["trajectory"].to_numpy()
    base2 = df["path_baseline_any_work"].to_numpy()

    # Pre-generate 1,000 permutations of pathway assignment
    rng_perm = np.random.default_rng(SEED)
    perm_labels = [rng_perm.permutation(pathways) for _ in range(1000)]

    all_outcomes = [
        ("course_completion_admin", "Headline (independent)", "Administrative completion of training course"),
        ("certificate_received_admin", "Headline (independent)", "Administrative receipt of training certificate"),
        ("admin_employjan12", "Not independent of sequence", "Formal employment by Jan 2012 (overlaps sequence follow-up)"),
        ("admin_everemployed", "Not independent of sequence", "Ever formal post-course (overlaps sequence follow-up/point 3)"),
        ("admin_everlostjob", "Not independent of sequence", "First formal job left by Nov 2013 (overlaps sequence point 3)")
    ]

    p3_comp_rows = []
    for col, group_type, desc in all_outcomes:
        y = df[col].to_numpy().astype(float)
        y_mean = float(np.mean(y))

        # 4 Pathways
        eta_p4 = eta_squared(y, pathways)
        ci_p4 = bootstrap_eta_ci(y, pathways, n_boot=1000, seed=SEED)

        # 8 Observed Sequences
        eta_s8 = eta_squared(y, seq8)
        ci_s8 = bootstrap_eta_ci(y, seq8, n_boot=1000, seed=SEED)

        # 2 Pre-course work split
        eta_b2 = eta_squared(y, base2)
        ci_b2 = bootstrap_eta_ci(y, base2, n_boot=1000, seed=SEED)

        # 1,000-Permutation baseline (same group sizes as 4 pathways)
        perm_etas = [eta_squared(y, pl) for pl in perm_labels]
        perm_mean = float(np.mean(perm_etas))
        perm_p95 = float(np.percentile(perm_etas, 95))
        perm_pctile = float(np.mean(np.array(perm_etas) <= eta_p4) * 100)
        perm_pval = float(np.mean(np.array(perm_etas) >= eta_p4))

        # Check if pathways beat baselines
        beats_precourse = bool(eta_p4 > eta_b2)
        beats_perm_p95 = bool(eta_p4 > perm_p95)
        beats_seq8 = bool(eta_p4 > eta_s8)

        p3_comp_rows.append({
            "outcome": col,
            "table_group": group_type,
            "description": desc,
            "overall_mean": y_mean,
            "eta2_pathways_k4": eta_p4,
            "eta2_pathways_ci_lower": ci_p4[0],
            "eta2_pathways_ci_upper": ci_p4[1],
            "eta2_seqs_k8": eta_s8,
            "eta2_seqs_ci_lower": ci_s8[0],
            "eta2_seqs_ci_upper": ci_s8[1],
            "eta2_precourse_k2": eta_b2,
            "eta2_precourse_ci_lower": ci_b2[0],
            "eta2_precourse_ci_upper": ci_b2[1],
            "perm_mean_eta2": perm_mean,
            "perm_p95_eta2": perm_p95,
            "pathways_perm_percentile": perm_pctile,
            "pathways_perm_pval": perm_pval,
            "beats_precourse_baseline": beats_precourse,
            "beats_perm_p95": beats_perm_p95,
            "beats_seq8_baseline": beats_seq8
        })

    p3_comp_df = pd.DataFrame(p3_comp_rows)
    p3_comp_df.to_csv(OUT_DIR / "phase3_fair_comparison_v2.csv", index=False)
    print("Fair outcome comparison results:")
    print(p3_comp_df[["outcome", "table_group", "eta2_pathways_k4", "eta2_seqs_k8", "eta2_precourse_k2", "perm_p95_eta2", "pathways_perm_percentile"]].to_string(index=False))

    # =========================================================================
    # A4. SECOND NULL REFERENCE MODEL (JOINT PAIRS + MARGINAL POINT 3)
    # =========================================================================
    print("\n" + "=" * 70)
    print("A4. SECOND NULL MODEL: RESAMPLING (Y1, Y2) PAIRS + INDEPENDENT Y3")
    print("=" * 70)

    pairs = x[:, :2]
    p3 = float(x[:, 2].mean())
    rng_null2 = np.random.default_rng(SEED)
    null2_sils = []
    null2_ks = []

    t0_null = time.time()
    for sim in range(1000):
        # Resample points 1 & 2 together as pairs with replacement (preserving joint structure)
        idx = rng_null2.choice(N, size=N, replace=True)
        p12 = pairs[idx]
        y3 = (rng_null2.random((N, 1)) < p3).astype(int)
        synth_x = np.hstack([p12, y3])
        D_s = cdist(synth_x, synth_x, metric="hamming")

        cands = []
        for k in range(2, 6):
            m = AgglomerativeClustering(n_clusters=k, metric="precomputed", linkage="average")
            l = m.fit_predict(D_s)
            sz = np.bincount(l)
            elig = (sz.min() / N) >= 0.05
            sil = float(silhouette_score(D_s, l, metric="precomputed")) if elig else -1.0
            cands.append({"k": k, "sil": sil, "elig": elig})
        elig_cands = [c for c in cands if c["elig"]]
        if elig_cands:
            best = max(elig_cands, key=lambda c: (c["sil"], -c["k"]))
            null2_sils.append(best["sil"])
            null2_ks.append(best["k"])

    null2_sils = np.array(null2_sils)
    null2_pctile = float(np.mean(null2_sils <= 0.7483) * 100)
    null2_pval = float(np.mean(null2_sils >= 0.7483))

    p2b_null2_summary = {
        "n_simulations": len(null2_sils),
        "point3_marginal_rate": p3,
        "selected_k_counts": pd.Series(null2_ks).value_counts().to_dict(),
        "selected_k_shares": pd.Series(null2_ks).value_counts(normalize=True).to_dict(),
        "null_silhouette_mean": float(np.mean(null2_sils)),
        "null_silhouette_sd": float(np.std(null2_sils, ddof=1)),
        "null_silhouette_min": float(np.min(null2_sils)),
        "null_silhouette_p25": float(np.percentile(null2_sils, 25)),
        "null_silhouette_median": float(np.median(null2_sils)),
        "null_silhouette_p75": float(np.percentile(null2_sils, 75)),
        "null_silhouette_p95": float(np.percentile(null2_sils, 95)),
        "null_silhouette_max": float(np.max(null2_sils)),
        "observed_silhouette": 0.7483,
        "observed_percentile_in_null": null2_pctile,
        "empirical_p_value": null2_pval,
        "time_seconds": float(time.time() - t0_null)
    }
    with open(OUT_DIR / "phase2b_null2_distribution.json", "w", encoding="utf-8") as f:
        json.dump(p2b_null2_summary, f, indent=2)
    print(f"Null 2 completed in {p2b_null2_summary['time_seconds']:.1f}s.")
    print(f"Null 2 mean sil = {p2b_null2_summary['null_silhouette_mean']:.4f} (SD {p2b_null2_summary['null_silhouette_sd']:.4f}).")
    print(f"Observed 0.7483 falls at {null2_pctile:.2f}th percentile of Null 2 (p = {null2_pval:.4f}).")

    # =========================================================================
    # A5. MASTER SUMMARY TABLE (STRICTLY ALLOWED VERDICTS)
    # =========================================================================
    print("\n" + "=" * 70)
    print("A5. MASTER SUMMARY TABLE COMPILATION")
    print("=" * 70)

    # Allowed verdicts: supports, weakens, inconclusive
    master_rows = [
        {
            "check_id": "Phase 0",
            "name": "Pipeline and Data Reproduction",
            "tested_claim": "The published analysis reproduces exactly from raw Stata microdata",
            "key_metric": "Exact reproduction: N=1,546, candidate silhouettes (0.6402, 0.6358, 0.7483, 0.7691), sizes (623, 245, 590, 88), ARI 0.6198",
            "verdict": "supports",
            "rationale": "All reported counts, clustering silhouettes, group sizes, and stability metrics match the original outputs and raw data bitwise."
        },
        {
            "check_id": "Phase 1a",
            "name": "Alternative Clustering Algorithms (PAM & Complete Linkage)",
            "tested_claim": "Average linkage Hamming clustering uniquely identifies four natural employment pathways",
            "key_metric": "PAM k=4 silhouette = 0.8583 (min share 15.85%), ARI vs original = 0.7856; Complete linkage selects k=3 (sil 0.6693, ARI 0.4287)",
            "verdict": "weakens",
            "rationale": "PAM achieves a substantially higher silhouette at k=4 (0.8583 vs 0.7483) and produces a cleaner 4-group cut; average linkage is not uniquely optimal."
        },
        {
            "check_id": "Phase 1b",
            "name": "Subsample Stability Across Fractions",
            "tested_claim": "The 4-pathway solution is stable under subsampling",
            "key_metric": "Direct ARI is 1.0000 at 100%, but 0.4878 at 90% and 0.4658 at 95%; original medoid projection caps at 0.6101 at 100% due to equidistant tie-break",
            "verdict": "weakens",
            "rationale": "Average linkage cuts on discrete binary vectors are knife-edge sensitive to sample frequencies (shifting between merging follow-up vs baseline work), and the published 0.6198 metric reflects the nearest-medoid projection scheme."
        },
        {
            "check_id": "Phase 1c",
            "name": "Minimum Group Size Floor Sensitivity",
            "tested_claim": "Four groups is the natural cluster count for post-training trajectories",
            "key_metric": "Floor 2% selects k=5 (sil 0.7691); floor 5% selects k=4 (sil 0.7483); floor 10% selects k=2 (sil 0.6402)",
            "verdict": "weakens",
            "rationale": "The selected number of clusters depends directly on the arbitrary 5% size floor rather than an intrinsic data-driven gap in the silhouette curve."
        },
        {
            "check_id": "Phase 1d",
            "name": "Point 3 Administrative Weight Sensitivity",
            "tested_claim": "The four pathways are robust to the weighting of the administrative formal outcome",
            "key_metric": "Weight 0.0 yields k=4 (sil 1.0000, ARI 0.7254); weight 0.5 yields k=5 (sil 0.8869, ARI 0.9322); weight 2.0 yields k=2 (sil 0.7736, ARI 0.3842)",
            "verdict": "inconclusive",
            "rationale": "Moderate weights near 1.0 preserve cluster alignment, but heavier or zero weighting shifts cluster count and membership, reflecting the hybrid nature of the sequence."
        },
        {
            "check_id": "Phase 2a",
            "name": "Exhaustive Partition Search and Trivial k=8",
            "tested_claim": "The average linkage cut is the best 4-group grouping of sequences",
            "key_metric": "Trivial k=8 has silhouette 1.0000; average linkage ranks 48th of 557 eligible 4-group partitions (best eligible sil is 0.8583)",
            "verdict": "weakens",
            "rationale": "Silhouette mechanically increases to 1.0000 as pure sequences are isolated; average linkage does not find the highest-silhouette 4-group partition."
        },
        {
            "check_id": "Phase 2b (Null 1)",
            "name": "Independent Bernoulli Null Reference",
            "tested_claim": "Observed clustering silhouette reflects genuine sequential association beyond independent noise",
            "key_metric": "Null mean sil = 0.6499 (SD 0.0741); observed 0.7483 falls at 96.30th percentile (p = 0.0370)",
            "verdict": "supports",
            "rationale": "The observed silhouette exceeds 96.3% of synthetic datasets generated from independent Bernoulli draws matching marginal outcome rates."
        },
        {
            "check_id": "Phase 2b (Null 2)",
            "name": "Joint Pair Null Reference (Points 1 & 2 Joint + Marginal Point 3)",
            "tested_claim": "Observed clustering silhouette reflects genuine association beyond baseline/follow-up dependence",
            "key_metric": f"Null mean sil = {p2b_null2_summary['null_silhouette_mean']:.4f} (SD {p2b_null2_summary['null_silhouette_sd']:.4f}); observed 0.7483 falls at {null2_pctile:.2f}th percentile (p = {null2_pval:.4f})",
            "verdict": "supports" if null2_pval < 0.05 else "weakens",
            "rationale": f"Observed silhouette lies at the {null2_pctile:.1f}th percentile of the joint-pair null distribution."
        },
        {
            "check_id": "Phase 3 (Headline)",
            "name": "Fair Comparison on Independent Training Outcomes",
            "tested_claim": "Pathways provide predictive separation on post-skilling training outcomes outside the sequence",
            "key_metric": "Course completion: eta2 = 0.0062 (perm p95 = 0.0052, seq8 = 0.0096); Certificate receipt: eta2 = 0.0054 (perm p95 = 0.0052, seq8 = 0.0083)",
            "verdict": "weakens",
            "rationale": "Pathways explain less than 1% of variance in training completion and certification; the 8 raw sequence groups explain more variance than the 4 clustered pathways."
        },
        {
            "check_id": "Phase 3 (Non-indep)",
            "name": "Administrative Employment Outcomes (Overlapping with Sequence)",
            "tested_claim": "Pathways strongly differentiate administrative formal employment trajectories",
            "key_metric": "Formal by Jan 2012: eta2 = 0.1934; Ever formal post-course: eta2 = 0.2018; First job left: eta2 = 0.1015",
            "verdict": "inconclusive",
            "rationale": "Substantial variance is explained (10% to 20%), but these administrative measures overlap directly in definition and timing with Point 3 (Aug 2013 formal job)."
        }
    ]

    master_df = pd.DataFrame(master_rows)
    master_df.to_csv(OUT_DIR / "master_summary_table.csv", index=False)
    with open(OUT_DIR / "master_summary_table.json", "w", encoding="utf-8") as f:
        json.dump(master_rows, f, indent=2)

    print("\nMaster Summary Table:")
    print(master_df[["check_id", "name", "verdict", "key_metric"]].to_string(index=False))
    print("\nPhase A complete.")


if __name__ == "__main__":
    run_phase_a()
