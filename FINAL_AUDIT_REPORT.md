# Final Audit Report: Turkey ISKUR Vocational Training Evaluation

Date: 2026-11-22  
Project: Employment Outcome Pathway Grouping After Skilling (INT396 CA-1, Group G24)

## Scope
This report documents the factual state and verification results of the CA-1 analytical deliverable. The primary analysis evaluates the historical Turkish ISKUR Vocational Training Program (2010–2013) public-use dataset (World Bank study 1973). The analysis groups trainees by observed three-point work sequences around training.

## Headline Results
All numbers are read from `outputs/turkey/summary.json`:
- Raw dataset: 5,902 rows and 1,535 columns (`data/raw/TurkeyPublicUseData.dta`).
- Baseline interviews: 5,278 valid, of which 3,385 occurred strictly before course start (393 working, 2,992 not working).
- Follow-up interviews: 5,521 valid, of which 5,499 occurred after course end.
- Attendee cohort: 1,623 baseline attendees, of whom 1,548 have verified post-course survey follow-up and 75 have unknown follow-up.
- Analytical clustering sample: 1,546 complete three-point sequences (baseline survey any work, post-course survey any work, August 2013 formal administrative employment).
- Model selection: Average-linkage agglomerative clustering with Hamming distance selected k = 4 pathways (silhouette 0.7483; candidate k = 5 had silhouette 0.7691 but smallest group was 2.8%, below the 5% floor).
- Pathway distribution: Pathway 1: 623 (40.3%), Pathway 2: 245 (15.8%), Pathway 3: 590 (38.2%), Pathway 4: 88 (5.7%).
- Stability: 100 deterministic 80% subsample refits yielded mean Adjusted Rand Index (ARI) of 0.6198 (SD 0.0804, min 0.5326).
- Follow-up work attrition bounds: 41.8% to 46.5% (observed rate 43.9%).

## Verification Performed
Commands executed on 2026-11-22:
1. `data/raw/TurkeyPublicUseData.dta` SHA-256 verification:
   - Hash: `1bb32513435d605f48c90dca4264b678b082814dc7ad2106ecb4a144b84e96fc` (matched expected).
2. `python -B dashboard/app.py --self-test`:
   - Result: Self-test passed (22 checks passed, including live validation of saved Turkey summary outputs).
3. `python -B -m pytest -q -p no:cacheprovider`:
   - Result: 153 passed, 3 warnings in test suite across 7 test modules.

## Known Limits
1. Robustness checks not run: The four checks not executed are: a second clustering method comparison (e.g. PAM/k-medoids); subsample fractions other than 80%; minimum group size floors other than 5%; and alternative weighting of the administrative milestone.
2. Population scope: The data reflect a specific historical Turkish unemployed cohort (2010–2013). Results do not transfer to Indian, Maharashtra, or contemporary skilling programs.
3. Methodological nature: The analysis is descriptive sequence clustering, not a causal estimate of training program impact.
4. Legacy routes: The legacy PLFS real-data route was removed from this repository. The legacy synthetic pipeline code remains as reference code.
