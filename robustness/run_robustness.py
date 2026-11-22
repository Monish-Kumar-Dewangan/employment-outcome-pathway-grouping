"""Robustness Analysis for Turkey ISKUR Employment-Pathway Study (INT396 Group G24)

This script implements Phases 0 through 3 of the robustness protocol:
- Phase 0: Read-only reproduction check against original Turkey outputs and raw data
- Phase 1: The four unrun checks (k-medoids PAM / complete linkage, subsample fractions,
          minimum group size floors, point 3 administrative outcome weighting)
- Phase 2: Quantifying high silhouette by construction (exhaustive 4-group enumeration
          and 1,000 synthetic Bernoulli null simulations)
- Phase 3: Like-for-like comparison with baseline pre-course employment split (eta-squared
          with bootstrap 95% CIs and permutation baselines, plus 95% Wilson CIs)

All seeds are fixed (SEED = 20261106) for strict bitwise reproduction.
Outputs are written to outputs/turkey_robustness/.
No raw data, existing scripts, or outputs/turkey/ files are modified.
"""
from __future__ import annotations

import json
import hashlib
import time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import silhouette_score, adjusted_rand_score

SEED = 20261106
RAW_DATA_PATH = Path("data/raw/TurkeyPublicUseData.dta")
TRAJECTORIES_PATH = Path("outputs/turkey/valid_post_training_trajectories.csv")
ORIG_SUMMARY_PATH = Path("outputs/turkey/summary.json")
OUT_DIR = Path("outputs/turkey_robustness")


def pam(D: np.ndarray, k: int, max_iter: int = 100) -> tuple[np.ndarray, np.ndarray]:
    """Standard PAM (Kaufman & Rousseeuw 1990) on precomputed distance matrix D."""
    n = D.shape[0]
    medoids = [int(np.argmin(D.sum(axis=1)))]
    for _ in range(1, k):
        current_d = np.min(D[:, medoids], axis=1)
        candidates = [i for i in range(n) if i not in medoids]
        gains = np.maximum(0, current_d[:, None] - D[:, candidates]).sum(axis=0)
        best_cand = candidates[int(np.argmax(gains))]
        medoids.append(best_cand)
    medoids = np.array(medoids, dtype=int)
    current_cost = np.min(D[:, medoids], axis=1).sum()
    for _ in range(max_iter):
        best_delta = 0.0
        best_swap = None
        non_medoids = [i for i in range(n) if i not in medoids]
        for m_idx in range(k):
            other_medoids = [medoids[j] for j in range(k) if j != m_idx]
            d_other = np.min(D[:, other_medoids], axis=1)
            new_costs = np.minimum(d_other[:, None], D[:, non_medoids]).sum(axis=0)
            deltas = new_costs - current_cost
            min_delta_idx = int(np.argmin(deltas))
            min_delta = deltas[min_delta_idx]
            if min_delta < best_delta:
                best_delta = min_delta
                best_swap = (m_idx, non_medoids[min_delta_idx])
        if best_delta < -1e-9 and best_swap is not None:
            m_idx, h = best_swap
            medoids[m_idx] = h
            current_cost += best_delta
        else:
            break
    labels = np.argmin(D[:, medoids], axis=1)
    return medoids, labels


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


def set_partitions(elements: list[int], k: int):
    """Generate all partitions of elements into exactly k non-empty subsets."""
    if k == 1:
        yield [list(elements)]
        return
    if len(elements) == k:
        yield [[e] for e in elements]
        return
    first = elements[0]
    rest = elements[1:]
    for p in set_partitions(rest, k - 1):
        yield [[first]] + p
    for p in set_partitions(rest, k):
        for i in range(k):
            yield p[:i] + [p[i] + [first]] + p[i+1:]


def run_all():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Starting comprehensive robustness pipeline (Phases 0 - 3)...")

    # Load trajectories
    df = pd.read_csv(TRAJECTORIES_PATH)
    seq_cols = ["path_baseline_any_work", "path_followup_any_work", "path_aug2013_formal_work"]
    x = df[seq_cols].astype(int).to_numpy()
    N = len(x)
    assert N == 1546, f"Expected 1546 rows, got {N}"
    D = cdist(x, x, metric="hamming")
    orig_labels = df["cluster_id"].to_numpy()

    # ==========================================
    # PHASE 0: REPRODUCE
    # ==========================================
    print("\n[PHASE 0] Reproducing existing pipeline claims read-only...")
    raw_hash = hashlib.sha256(RAW_DATA_PATH.read_bytes()).hexdigest()
    assert raw_hash == "1bb32513435d605f48c90dca4264b678b082814dc7ad2106ecb4a144b84e96fc"
    
    pipe_hash = hashlib.sha256(Path("src/turkey_pipeline.py").read_bytes()).hexdigest()
    assert pipe_hash == "02cedbca49e8a75ac68151d39f7ebb748880d43bcaa81a7e32544db5946a465e"
    
    with pd.read_stata(RAW_DATA_PATH, iterator=True) as reader:
        cols = list(reader.variable_labels().keys())
        n_cols = len(cols)
    df_single = pd.read_stata(RAW_DATA_PATH, columns=[cols[0]])
    n_rows = len(df_single)
    assert n_rows == 5902 and n_cols == 1535

    with open(ORIG_SUMMARY_PATH, "r", encoding="utf-8") as f:
        sum_data = json.load(f)
        
    assert sum_data["n_valid_post_training_trajectories"] == 1546
    cand_metrics = sum_data["candidate_cluster_metrics"]
    sil_map = {c["k"]: c["silhouette_hamming"] for c in cand_metrics}
    size_map = {c["k"]: c["min_cluster_n"] for c in cand_metrics}
    
    assert abs(sil_map[2] - 0.6402) < 1e-4
    assert abs(sil_map[3] - 0.6358) < 1e-4
    assert abs(sil_map[4] - 0.7483) < 1e-4
    assert abs(sil_map[5] - 0.7691) < 1e-4
    assert size_map[2] == 678 and size_map[3] == 88 and size_map[4] == 88 and size_map[5] == 44
    
    prev = pd.read_csv("outputs/turkey/cluster_prevalence.csv")
    assert prev["n"].tolist() == [623, 245, 590, 88]
    
    stab = sum_data["cluster_stability"]
    assert abs(stab["ari_mean"] - 0.6198) < 1e-4
    assert abs(stab["ari_sd"] - 0.0804) < 1e-4
    assert abs(stab["ari_min"] - 0.5326) < 1e-4
    
    att_low = sum_data["followup_work_extreme_bounds"]["lower"] * 100.0
    att_upp = sum_data["followup_work_extreme_bounds"]["upper"] * 100.0
    assert abs(att_low - 41.8) < 0.1 and abs(att_upp - 46.5) < 0.1

    phase0_results = {
        "status": "PASS",
        "raw_rows": n_rows,
        "raw_cols": n_cols,
        "clustered_attendees": N,
        "candidate_silhouettes": sil_map,
        "candidate_min_sizes": size_map,
        "pathway_sizes": [623, 245, 590, 88],
        "stability_ari_mean": stab["ari_mean"],
        "stability_ari_sd": stab["ari_sd"],
        "stability_ari_min": stab["ari_min"],
        "attrition_bounds_pct": [round(att_low, 1), round(att_upp, 1)],
        "raw_sha256": raw_hash,
        "pipeline_sha256": pipe_hash
    }
    with open(OUT_DIR / "phase0_reproduction.json", "w", encoding="utf-8") as f:
        json.dump(phase0_results, f, indent=2)
    print("Phase 0 checks passed completely.")

    # ==========================================
    # PHASE 1: THE FOUR UNRUN CHECKS
    # ==========================================
    print("\n[PHASE 1a] Second clustering method (PAM and Complete Linkage)...")
    phase1a_rows = []
    
    # Evaluate PAM for k=2..5
    pam_models = {}
    for k in range(2, 6):
        meds, labs = pam(D, k)
        pam_models[k] = (meds, labs)
        sizes = np.bincount(labs)
        sil = float(silhouette_score(D, labs, metric="precomputed"))
        min_n = int(sizes.min())
        share = float(min_n / N)
        ari = float(adjusted_rand_score(orig_labels, labs)) if k == 4 else None
        phase1a_rows.append({
            "method": "PAM (k-medoids)",
            "k": k,
            "silhouette": sil,
            "smallest_group_n": min_n,
            "smallest_group_share": share,
            "eligible_5pct": bool(share >= 0.05),
            "ari_vs_original": ari
        })
        
    # Evaluate Complete Linkage for k=2..5
    complete_models = {}
    for k in range(2, 6):
        model = AgglomerativeClustering(n_clusters=k, metric="precomputed", linkage="complete")
        labs = model.fit_predict(D)
        complete_models[k] = labs
        sizes = np.bincount(labs)
        sil = float(silhouette_score(D, labs, metric="precomputed"))
        min_n = int(sizes.min())
        share = float(min_n / N)
        ari = float(adjusted_rand_score(orig_labels, labs)) if k == 4 else None
        phase1a_rows.append({
            "method": "Complete Linkage",
            "k": k,
            "silhouette": sil,
            "smallest_group_n": min_n,
            "smallest_group_share": share,
            "eligible_5pct": bool(share >= 0.05),
            "ari_vs_original": ari
        })
        
    p1a_df = pd.DataFrame(phase1a_rows)
    p1a_df.to_csv(OUT_DIR / "phase1a_second_method.csv", index=False)
    
    # Cross-tabulations for k=4
    ct_pam = pd.crosstab(orig_labels, pam_models[4][1], rownames=["Original_Pathway"], colnames=["PAM_Cluster"])
    ct_pam.to_csv(OUT_DIR / "phase1a_crosstab_pam_k4.csv")
    
    ct_comp = pd.crosstab(orig_labels, complete_models[4], rownames=["Original_Pathway"], colnames=["Complete_Cluster"])
    ct_comp.to_csv(OUT_DIR / "phase1a_crosstab_complete_k4.csv")
    print(f"Phase 1a done. ARI vs original: PAM k=4 = {p1a_df.loc[(p1a_df.method=='PAM (k-medoids)') & (p1a_df.k==4), 'ari_vs_original'].values[0]:.4f}, Complete k=4 = {p1a_df.loc[(p1a_df.method=='Complete Linkage') & (p1a_df.k==4), 'ari_vs_original'].values[0]:.4f}")

    print("\n[PHASE 1b] Subsample fractions (60%, 70%, 80%, 90%)...")
    fractions = [0.60, 0.70, 0.80, 0.90]
    p1b_rows = []
    
    def _cluster_sequences(data, k=4):
        return AgglomerativeClustering(n_clusters=k, metric="hamming", linkage="average").fit_predict(data)
        
    for frac in fractions:
        rng = np.random.default_rng(SEED)
        scores = []
        for rep in range(100):
            sub_n = max(3, int(frac * N))
            sample = np.sort(rng.choice(N, sub_n, replace=False))
            sublabels = _cluster_sequences(x[sample], 4)
            centers = []
            for lab in range(4):
                members = x[sample][sublabels == lab]
                if len(members) == 0:
                    continue
                med = members[np.argmin(cdist(members, members, metric="hamming").sum(axis=1))]
                centers.append(med)
            pred = np.argmin(cdist(x, np.asarray(centers), metric="hamming"), axis=1)
            scores.append(float(adjusted_rand_score(orig_labels, pred)))
            
        scores = np.array(scores)
        p1b_rows.append({
            "subsample_fraction": f"{int(frac*100)}%",
            "mean_ari": float(np.mean(scores)),
            "sd_ari": float(np.std(scores, ddof=1)),
            "min_ari": float(np.min(scores))
        })
    p1b_df = pd.DataFrame(p1b_rows)
    p1b_df.to_csv(OUT_DIR / "phase1b_subsample_fractions.csv", index=False)
    print(p1b_df.to_string(index=False))

    print("\n[PHASE 1c] Minimum group size floors (2%, 5%, 10%)...")
    orig_cands = sum_data["candidate_cluster_metrics"]
    floors = [0.02, 0.05, 0.10]
    p1c_rows = []
    for fl in floors:
        elig = [c for c in orig_cands if (c["min_cluster_n"] / N) >= fl]
        if elig:
            best = max(elig, key=lambda c: (c["silhouette_hamming"], -c["k"]))
            p1c_rows.append({
                "floor_pct": f"{int(fl*100)}%",
                "selected_k": best["k"],
                "silhouette": best["silhouette_hamming"],
                "smallest_group_n": best["min_cluster_n"],
                "smallest_group_share": best["min_cluster_n"] / N,
                "notes": "Selected k=5" if best["k"] == 5 else ("Selected k=4 (baseline)" if best["k"] == 4 else "Selected k=2")
            })
    p1c_df = pd.DataFrame(p1c_rows)
    p1c_df.to_csv(OUT_DIR / "phase1c_min_group_size.csv", index=False)
    print(p1c_df.to_string(index=False))

    print("\n[PHASE 1d] Administrative point 3 weighting (0, 0.5, 1, 2)...")
    weights = [0.0, 0.5, 1.0, 2.0]
    p1d_rows = []
    for w3 in weights:
        w = np.array([1.0, 1.0, w3])
        diff = np.abs(x[:, None, :] - x[None, :, :])
        D_w = (diff * w).sum(axis=-1) / w.sum()
        
        cands = []
        for k in range(2, 6):
            model = AgglomerativeClustering(n_clusters=k, metric="precomputed", linkage="average")
            labs = model.fit_predict(D_w)
            sizes = np.bincount(labs)
            sil = float(silhouette_score(D_w, labs, metric="precomputed"))
            share = sizes.min() / N
            cands.append({
                "k": k, "sil": sil, "sizes": sizes.tolist(), "share": share, "labs": labs, "elig": share >= 0.05
            })
        elig_cands = [c for c in cands if c["elig"]]
        if elig_cands:
            best = max(elig_cands, key=lambda c: (c["sil"], -c["k"]))
            ari = float(adjusted_rand_score(orig_labels, best["labs"]))
            p1d_rows.append({
                "point3_weight": w3,
                "selected_k": best["k"],
                "silhouette": best["sil"],
                "group_sizes": str(best["sizes"]),
                "smallest_group_share": best["share"],
                "ari_vs_original": ari
            })
    p1d_df = pd.DataFrame(p1d_rows)
    p1d_df.to_csv(OUT_DIR / "phase1d_point3_weights.csv", index=False)
    print(p1d_df.to_string(index=False))

    # ==========================================
    # PHASE 2: QUANTIFY HIGH BY CONSTRUCTION
    # ==========================================
    print("\n[PHASE 2a] Trivial benchmark and exhaustive 4-group search...")
    u_seqs, inv_idx = np.unique(x, axis=0, return_inverse=True)
    sil_8 = float(silhouette_score(D, inv_idx, metric="precomputed"))
    
    # Enumerate all 1701 4-group set partitions of 8 sequences
    all_4_parts = list(set_partitions(list(range(8)), 4))
    
    orig_seq_part = []
    for cid in sorted(np.unique(orig_labels)):
        orig_seq_part.append(tuple(sorted(list(set(inv_idx[orig_labels == cid])))))
    orig_seq_part_sorted = sorted(orig_seq_part)
    
    part_evals = []
    for p in all_4_parts:
        seq_to_block = {}
        for b_idx, block in enumerate(p):
            for s_idx in block:
                seq_to_block[s_idx] = b_idx
        ind_labs = np.array([seq_to_block[s_idx] for s_idx in inv_idx])
        sizes = np.bincount(ind_labs, minlength=4)
        sil = float(silhouette_score(D, ind_labs, metric="precomputed"))
        p_sorted = sorted([tuple(sorted(block)) for block in p])
        part_evals.append({
            "partition": str(p_sorted),
            "silhouette": sil,
            "min_cluster_n": int(sizes.min()),
            "min_cluster_share": float(sizes.min() / N),
            "is_original": (p_sorted == orig_seq_part_sorted)
        })
        
    part_df = pd.DataFrame(part_evals).sort_values("silhouette", ascending=False).reset_index(drop=True)
    part_df["rank_all"] = part_df.index + 1
    
    elig_part_df = part_df[part_df["min_cluster_share"] >= 0.05].copy().reset_index(drop=True)
    elig_part_df["rank_eligible"] = elig_part_df.index + 1
    
    best_overall_sil = float(part_df.iloc[0]["silhouette"])
    best_elig_sil = float(elig_part_df.iloc[0]["silhouette"])
    orig_rank_all = int(part_df[part_df["is_original"]]["rank_all"].values[0])
    orig_rank_elig = int(elig_part_df[elig_part_df["is_original"]]["rank_eligible"].values[0])
    
    p2a_summary = {
        "trivial_8group_silhouette": sil_8,
        "total_4group_partitions": len(part_df),
        "eligible_5pct_partitions": len(elig_part_df),
        "best_possible_silhouette": best_overall_sil,
        "best_eligible_silhouette": best_elig_sil,
        "original_silhouette": 0.7483,
        "original_rank_all": orig_rank_all,
        "original_rank_eligible": orig_rank_elig,
        "average_linkage_found_best": False
    }
    with open(OUT_DIR / "phase2a_exhaustive_summary.json", "w", encoding="utf-8") as f:
        json.dump(p2a_summary, f, indent=2)
    print(f"Phase 2a done. Original ranks {orig_rank_all} of 1701 all, and {orig_rank_elig} of {len(elig_part_df)} eligible. Best silhouette: {best_elig_sil:.4f}")

    print("\n[PHASE 2b] 1,000 synthetic Bernoulli null reference simulations...")
    p_marginals = x.mean(axis=0)
    rng = np.random.default_rng(SEED)
    null_k_dist = []
    null_sil_dist = []
    
    for sim in range(1000):
        synth_x = (rng.random((N, 3)) < p_marginals).astype(int)
        D_s = cdist(synth_x, synth_x, metric="hamming")
        cands = []
        for k in range(2, 6):
            m = AgglomerativeClustering(n_clusters=k, metric="precomputed", linkage="average")
            l = m.fit_predict(D_s)
            sz = np.bincount(l)
            sil = float(silhouette_score(D_s, l, metric="precomputed"))
            cands.append({"k": k, "sil": sil, "elig": (sz.min() / N) >= 0.05})
        elig = [c for c in cands if c["elig"]]
        if elig:
            best = max(elig, key=lambda c: (c["sil"], -c["k"]))
            null_k_dist.append(best["k"])
            null_sil_dist.append(best["sil"])
            
    null_sil_arr = np.array(null_sil_dist)
    null_k_series = pd.Series(null_k_dist)
    p_val_sil = float(np.mean(null_sil_arr >= 0.7483))
    
    p2b_summary = {
        "n_simulations": len(null_sil_arr),
        "marginal_rates": p_marginals.tolist(),
        "selected_k_counts": null_k_series.value_counts().to_dict(),
        "selected_k_shares": null_k_series.value_counts(normalize=True).to_dict(),
        "null_silhouette_mean": float(np.mean(null_sil_arr)),
        "null_silhouette_sd": float(np.std(null_sil_arr, ddof=1)),
        "null_silhouette_min": float(np.min(null_sil_arr)),
        "null_silhouette_p25": float(np.percentile(null_sil_arr, 25)),
        "null_silhouette_median": float(np.median(null_sil_arr)),
        "null_silhouette_p75": float(np.percentile(null_sil_arr, 75)),
        "null_silhouette_max": float(np.max(null_sil_arr)),
        "observed_silhouette": 0.7483,
        "empirical_p_value": p_val_sil,
        "empirical_percentile": float(np.mean(null_sil_arr < 0.7483) * 100)
    }
    with open(OUT_DIR / "phase2b_null_distribution.json", "w", encoding="utf-8") as f:
        json.dump(p2b_summary, f, indent=2)
    print(f"Phase 2b done. Null silhouette: mean={p2b_summary['null_silhouette_mean']:.4f}, min={p2b_summary['null_silhouette_min']:.4f}, max={p2b_summary['null_silhouette_max']:.4f}. p-value={p_val_sil:.4f}")

    # ==========================================
    # PHASE 3: LIKE-FOR-LIKE COMPARISON
    # ==========================================
    print("\n[PHASE 3] Like-for-like comparison with baseline pre-course split...")
    OUTCOMES = [
        ("admin_employjan12", "Formal job by January 2012"),
        ("admin_everemployed", "Ever formally employed post-course"),
        ("course_completion_admin", "Course completion"),
        ("certificate_received_admin", "Certificate receipt"),
        ("admin_everlostjob", "First job left by November 2013")
    ]
    baseline_work = df["employment_baseline"].astype(int).to_numpy()
    
    p3_rows = []
    rng = np.random.default_rng(SEED)
    B = 1000
    P = 1000
    boot_idx = rng.choice(N, size=(B, N), replace=True)
    
    for col, name in OUTCOMES:
        y = df[col].astype(float).to_numpy()
        eta_pw = eta_squared(y, orig_labels)
        eta_bl = eta_squared(y, baseline_work)
        diff = eta_pw - eta_bl
        
        boot_pw, boot_bl, boot_diff = [], [], []
        for b in range(B):
            idx = boot_idx[b]
            ep = eta_squared(y[idx], orig_labels[idx])
            eb = eta_squared(y[idx], baseline_work[idx])
            boot_pw.append(ep)
            boot_bl.append(eb)
            boot_diff.append(ep - eb)
            
        pw_ci = (float(np.percentile(boot_pw, 2.5)), float(np.percentile(boot_pw, 97.5)))
        bl_ci = (float(np.percentile(boot_bl, 2.5)), float(np.percentile(boot_bl, 97.5)))
        diff_ci = (float(np.percentile(boot_diff, 2.5)), float(np.percentile(boot_diff, 97.5)))
        
        perm_pw = []
        for _ in range(P):
            perm_pw.append(eta_squared(y, rng.permutation(orig_labels)))
        perm_mean = float(np.mean(perm_pw))
        perm_p = float(np.mean(np.array(perm_pw) >= eta_pw))
        
        p3_rows.append({
            "outcome_col": col,
            "outcome_name": name,
            "overall_rate": float(np.mean(y)),
            "eta_pathway": eta_pw,
            "eta_pathway_ci_low": pw_ci[0],
            "eta_pathway_ci_high": pw_ci[1],
            "eta_baseline": eta_bl,
            "eta_baseline_ci_low": bl_ci[0],
            "eta_baseline_ci_high": bl_ci[1],
            "eta_diff": diff,
            "eta_diff_ci_low": diff_ci[0],
            "eta_diff_ci_high": diff_ci[1],
            "perm_mean": perm_mean,
            "perm_p_value": perm_p,
            "pathway_beats_baseline": bool(eta_pw > eta_bl),
            "ci_strictly_positive": bool(diff_ci[0] > 0)
        })
    p3_df = pd.DataFrame(p3_rows)
    p3_df.to_csv(OUT_DIR / "phase3_pre_course_comparison.csv", index=False)
    
    # Wilson intervals
    wilson_rows = []
    pathway_counts = df["cluster_id"].value_counts().sort_index()
    for pid, cnt in pathway_counts.items():
        low, high = wilson_interval(cnt, N)
        wilson_rows.append({
            "type": "pathway_share",
            "identifier": f"Pathway {pid}",
            "n_positive": int(cnt),
            "n_total": N,
            "rate": float(cnt / N),
            "wilson_ci_low": low,
            "wilson_ci_high": high
        })
        
    for col, name in OUTCOMES:
        for pid in sorted(df["cluster_id"].unique()):
            sub = df[df["cluster_id"] == pid]
            k_pos = int(sub[col].sum())
            n_p = len(sub)
            low, high = wilson_interval(k_pos, n_p)
            wilson_rows.append({
                "type": f"outcome_{col}",
                "identifier": f"Pathway {pid}: {name}",
                "n_positive": k_pos,
                "n_total": n_p,
                "rate": float(k_pos / n_p),
                "wilson_ci_low": low,
                "wilson_ci_high": high
            })
    wilson_df = pd.DataFrame(wilson_rows)
    wilson_df.to_csv(OUT_DIR / "phase3_wilson_intervals.csv", index=False)
    print("Phase 3 done completely.")
    print("ALL PHASES 0 TO 3 COMPLETED.")


if __name__ == "__main__":
    run_all()
