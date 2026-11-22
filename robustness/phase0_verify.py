import json
import hashlib
from pathlib import Path
import pandas as pd

def check_phase0():
    print("=== PHASE 0 VERIFICATION ===")
    
    # 1. Input raw data SHA-256
    raw_path = Path("data/raw/TurkeyPublicUseData.dta")
    assert raw_path.exists(), "Raw data file missing!"
    h_raw = hashlib.sha256()
    with open(raw_path, "rb") as f:
        while chunk := f.read(65536):
            h_raw.update(chunk)
    raw_hash = h_raw.hexdigest()
    expected_raw_hash = "1bb32513435d605f48c90dca4264b678b082814dc7ad2106ecb4a144b84e96fc"
    print(f"Input raw hash: {raw_hash}")
    assert raw_hash == expected_raw_hash, f"Raw hash mismatch: {raw_hash} != {expected_raw_hash}"
    
    # 2. Pipeline script SHA-256
    pipe_path = Path("src/turkey_pipeline.py")
    assert pipe_path.exists(), "Pipeline script missing!"
    h_pipe = hashlib.sha256()
    with open(pipe_path, "rb") as f:
        while chunk := f.read(65536):
            h_pipe.update(chunk)
    pipe_hash = h_pipe.hexdigest()
    expected_pipe_hash = "02cedbca49e8a75ac68151d39f7ebb748880d43bcaa81a7e32544db5946a465e"
    print(f"Pipeline script hash: {pipe_hash}")
    assert pipe_hash == expected_pipe_hash, f"Pipeline hash mismatch: {pipe_hash} != {expected_pipe_hash}"
    
    # 3. Raw data shape (5,902 rows and 1,535 columns)
    with pd.read_stata(raw_path, iterator=True) as reader:
        labels = reader.variable_labels()
        cols = list(labels.keys())
        n_cols = len(cols)
    df_single = pd.read_stata(raw_path, columns=[cols[0]])
    n_rows = len(df_single)
    print(f"Raw data shape: {n_rows} rows, {n_cols} columns")
    assert n_rows == 5902, f"Row count mismatch: {n_rows} != 5902"
    assert n_cols == 1535, f"Column count mismatch: {n_cols} != 1535"
    
    # 4. summary.json checks
    sum_path = Path("outputs/turkey/summary.json")
    with open(sum_path, "r", encoding="utf-8") as f:
        sum_data = json.load(f)
        
    n_clustered = sum_data["n_valid_post_training_trajectories"]
    print(f"Clustered attendees: {n_clustered}")
    assert n_clustered == 1546, f"Clustered count mismatch: {n_clustered} != 1546"
    
    eval_candidates = sum_data["candidate_cluster_metrics"]
    silhouettes = {c["k"]: c["silhouette_hamming"] for c in eval_candidates}
    smallest_sizes = {c["k"]: c["min_cluster_n"] for c in eval_candidates}
    
    print("Candidate silhouettes:", silhouettes)
    print("Candidate smallest sizes:", smallest_sizes)
    
    assert abs(silhouettes[2] - 0.6402) < 1e-4, f"k=2 silhouette mismatch: {silhouettes[2]}"
    assert abs(silhouettes[3] - 0.6358) < 1e-4, f"k=3 silhouette mismatch: {silhouettes[3]}"
    assert abs(silhouettes[4] - 0.7483) < 1e-4, f"k=4 silhouette mismatch: {silhouettes[4]}"
    assert abs(silhouettes[5] - 0.7691) < 1e-4, f"k=5 silhouette mismatch: {silhouettes[5]}"
    
    assert smallest_sizes[2] == 678, f"k=2 smallest mismatch: {smallest_sizes[2]}"
    assert smallest_sizes[3] == 88, f"k=3 smallest mismatch: {smallest_sizes[3]}"
    assert smallest_sizes[4] == 88, f"k=4 smallest mismatch: {smallest_sizes[4]}"
    assert smallest_sizes[5] == 44, f"k=5 smallest mismatch: {smallest_sizes[5]}"
    
    # Pathway sizes
    prev = pd.read_csv("outputs/turkey/cluster_prevalence.csv")
    pathway_sizes = prev["n"].tolist()
    print("Pathway sizes:", pathway_sizes)
    assert pathway_sizes == [623, 245, 590, 88], f"Pathway sizes mismatch: {pathway_sizes}"
    
    # ARI stability
    stab = sum_data["cluster_stability"]
    ari_mean = stab["ari_mean"]
    ari_sd = stab["ari_sd"]
    ari_min = stab["ari_min"]
    print(f"ARI mean: {ari_mean:.4f}, sd: {ari_sd:.4f}, min: {ari_min:.4f}")
    assert abs(ari_mean - 0.6198) < 1e-4, f"ARI mean mismatch: {ari_mean}"
    assert abs(ari_sd - 0.0804) < 1e-4, f"ARI sd mismatch: {ari_sd}"
    assert abs(ari_min - 0.5326) < 1e-4, f"ARI min mismatch: {ari_min}"
    
    # Attrition bounds
    att_lower = sum_data["followup_work_extreme_bounds"]["lower"] * 100.0
    att_upper = sum_data["followup_work_extreme_bounds"]["upper"] * 100.0
    print(f"Attrition bounds: {att_lower:.1f}% to {att_upper:.1f}%")
    assert abs(att_lower - 41.8) < 0.1, f"Lower bound mismatch: {att_lower}"
    assert abs(att_upper - 46.5) < 0.1, f"Upper bound mismatch: {att_upper}"
    
    print("PHASE 0: ALL EXACT CHECKS PASSED.")

if __name__ == "__main__":
    check_phase0()
