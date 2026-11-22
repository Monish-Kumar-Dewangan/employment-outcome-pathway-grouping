REPRODUCIBILITY GUIDE: TURKEY ISKUR ROBUSTNESS ANALYSIS
INT396 Unsupervised Learning | Group G24 | Problem Statement: SIH26135
Environment: Windows 11 | Python 3.13.1 | Architecture: AMD64
Random Seed: 20261106 (Bitwise deterministic reproduction)

================================================================================
REPRODUCTION COMMANDS (EXECUTE IN ORDER FROM PROJECT ROOT)
================================================================================

1. Step 0 and Phases 1 to 3 Baseline Run:
   python -u robustness/run_robustness.py
   Runtime: ~12 minutes (includes 1,000 independent Bernoulli null simulations)

2. Phase A Deep-Dive Analyses (Fractions 60%-100%, Silhouette k=2..8, Null 2, Fair ANOVA):
   python -u robustness/run_phase_a.py
   Runtime: ~4.5 minutes (includes 1,000 joint-pair Null 2 simulations)

3. Phase A3 Follow-up (Stability Partitions, Retained Structure, Monthly Check):
   python -u robustness/run_phase_a3.py
   Runtime: ~25 seconds

4. Final Pipeline and Verification (Steps 1 to 6):
   python -u robustness/run_final_pipeline.py
   Runtime: ~35 seconds

Total Pipeline Execution Time: ~17.5 minutes

================================================================================
REQUIRED DEPENDENCIES
================================================================================
- numpy >= 1.24.0
- pandas >= 2.0.0
- scipy >= 1.10.0
- scikit-learn >= 1.2.0

================================================================================
SHA-256 HASHES OF GENERATED ROBUSTNESS OUTPUTS
================================================================================
master_summary_table.csv                      SHA256: 45b83cf9ea7db89be1ba6cbc86c748325bf7f7768540aac6e93456cd2121d363
master_summary_table.json                     SHA256: 43c9bc3af593dbe05d2f0e95398a90ea1201aeed7a87c63a8047b7e14b9a07e4
master_summary_table_v3.csv                   SHA256: e8f85fbc6fa95b2df9c051b0ab9e871b6455c3225392e4a5a040a201d814d8d2
master_summary_table_v3.json                  SHA256: 7ced1cf1290bbda654a0912c13ab0f5ca9e24f6b43c6ca6190390c574f97b75b
master_summary_table_v4.csv                   SHA256: 1abc07e685d223b7527249eb5011f1d601d8dbac9baa767a2456f5787471c34e
master_summary_table_v4.json                  SHA256: bac3d58708dccdda4c0809fb09676fb8ab68fdf8efc0f3af300faa8252fee885
phase0_reproduction.json                      SHA256: 580b79071481f38ce9c95eb0a6cf2a4b3a6ef62f679a1e2bee76b67764aabcbf
phase1_silhouette_k2_to_k8.csv                SHA256: ec9feb9e83b9c0c62cf36015d72070f5d5851332f9adcc933e5420046c3d02f1
phase1a_crosstab_complete_k4.csv              SHA256: 310fde2c2952b595a062c424fa75e7fdf446b578a6c736ad66e67e9ced88f720
phase1a_crosstab_pam_k4.csv                   SHA256: 66ba11c2b4301f2ef189e8bffcdc75e5fc20baa3a9e09e70fa72b481fabdfef8
phase1a_second_method.csv                     SHA256: 100cf33ae560ee7493335fc81de32f0606d178b7e3b6d5ac47c5613417ac92ca
phase1b_mean_distance_projection_v4.csv       SHA256: 0a6be68a729104a997858f1ea419d807a54e13c909f094a6529f74e2ac10eb62
phase1b_partitions_by_fraction.json           SHA256: 4f3559529b83816d58dd9851b70f059d77a7cc78f87dc4b0ec3cab218241e9a6
phase1b_partitions_details_v3.json            SHA256: 11ca073411c512f36415fba1c236e1c70e7b8d4fa43f70e0194f88d8d923075b
phase1b_sampling_uniformity.json              SHA256: 085b128c71633ec461404b02b5d4e9fe9d0c7a4d9b73ec81c28c2c3b542bd40d
phase1b_stability_anomaly_v2.csv              SHA256: dd93583ed02535449f886db35f25fd4160ca3267b3170a9af60684395d6161da
phase1b_stability_partitions_v3.csv           SHA256: 1a69207eda90157a4f5e67e82659c71bd2ae42dd805777fdd22a57050cc5f3f5
phase1b_subsample_fractions.csv               SHA256: 7b14bae9fbfddcecb75831cbf18345c9cbde706e4fcd1bdd41644256ba2655fc
phase1b_tie_rule_larger_group_v3.json         SHA256: 1b0e5e502e4fb0f7b6bb49df7034a15690de84a5e0ed4b6392ec83310e48d049
phase1c_min_group_size.csv                    SHA256: dcf592dd8b4d8927819ba8196c55b008b23948be2795bbc7abd8dca77412041c
phase1d_point3_weights.csv                    SHA256: a9c3258e7d0f64b912c7869377e263a24023a6d48433a311657d3e1e2ad66869
phase2a_exhaustive_summary.json               SHA256: 16b6bd6171b250e8b8fa08dd2129219d4413cf3acf5219da36712c365faf3fa6
phase2b_null2_distribution.json               SHA256: 46543fbe636145cd7066fc2633bedd5331dad19310ac422cf5566d74b0d9c73a
phase2b_null_distribution.json                SHA256: 9c0b61cd3f2279a905152d3b97696ae40931b3ef5eb271200e3230ec835bd967
phase3_fair_comparison_v2.csv                 SHA256: ca29fac3bddf22d652269d9a19a96458459322cd3dbcde3b29578470db5ea17b
phase3_monthly_variables_check.json           SHA256: 011d1f0a0e6bdec98ba71c5ac5a4803971ba66ac5cc027ee8d31198b186764a3
phase3_pre_course_comparison.csv              SHA256: 7048b5488a9fcf00c4e28e41905f9baf6d373236a62c655ad2b855fbba35b988
phase3_retained_structure_v3.csv              SHA256: 546a4f3a755a38d48510e8d74b42a8dc4135fa7d8452a630a5827184cdea49ee
phase3_retained_structure_v4.csv              SHA256: 3e0274b525c2db77ea2747c122e78677562a21f5dfa7e30ef541e80633cd1834
phase3_wilson_intervals.csv                   SHA256: ec33381794ee3b64605f9d84dfab4c38a371ce540f9ba33defed80d4511b2e2e
README_reproduce.txt                          SHA256: 39fafca52a55ce8ad3f3786ec77443d79217acf874e4f19f300b88616538df4f
ROBUSTNESS_FINDINGS.txt                       SHA256: 197ba8ea7531252b53cf710110c7e12d602d52abe253af6567ad26cbd83cffcf
