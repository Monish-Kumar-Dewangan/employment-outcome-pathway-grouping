# PROJECT_MANIFEST.md

Course: INT396 - Unsupervised Learning | CA-1 project | Group G24 | Section K3P24WV | Instructor: Piyush Kumar | Problem statement: SIH26135
Authors: Aryan Dixit (Reg. 12419885), Monish Kumar Dewangan (Reg. 12412915), Lovely Professional University

## Package scope

The submission deliverable is the finalized in-place project folder itself. All synthetic pipeline reference code, tests, source documentation, viva materials, and aggregate Turkey outputs are preserved in place. This instructor copy includes data/raw/TurkeyPublicUseData.dta and two respondent-level derived files so the tests and dashboard run offline. They are governed by the World Bank research-use and non-identification conditions: do not redistribute or publish them. A public repository or release must omit them.

The required Turkey dataset has SHA-256 `1bb32513435d605f48c90dca4264b678b082814dc7ad2106ecb4a144b84e96fc`. Current validation (Part 6): Turkey pipeline completed (1,546 complete sequences, k=4, silhouette 0.7483, ARI 0.6198); official dashboard self-test (`dashboard/app.py --self-test`) passed 22/22 checks; full test suite passed 153/153 tests across 7 test modules (3 warnings); Rule 5 snapshot comparison confirms src/turkey_pipeline.py, dashboard/app.py, data/raw/TurkeyPublicUseData.dta, and all 12 files in outputs/turkey/ are strictly byte-identical; relative documentation links verified intact.

## Files

<!-- BEGIN FILES -->
| Path | Purpose |
|---|---|
| `DATASET_SETUP.md` | Dataset provenance, access, input hash and run commands. |
| `FINAL_AUDIT_REPORT.md` | Project and Turkey analysis audit. |
| `PROJECT_MANIFEST.md` | This manifest and generated SHA-256 inventory. |
| `README.md` | Project overview, scope, results and reproduction. |
| `VIVA_GUIDE.md` | Turkey analysis viva questions and supported answers. |
| `config.yaml` | Legacy synthetic and longitudinal configuration. |
| `dashboard/app.py` | Official Turkey-only 7-section Streamlit dashboard with dark-theme UI. |
| `data/raw/.gitkeep` | Empty raw-data directory placeholder; no microdata. |
| `docs/INTERFACES.md` | Methods and data-use documentation: INTERFACES. |
| `docs/TURKEY_DATA_DICTIONARY.md` | Methods and data-use documentation: TURKEY_DATA_DICTIONARY. |
| `outputs/turkey/attrition_admin_comparison.csv` | Aggregate Turkey analysis output: attrition_admin_comparison.csv. |
| `outputs/turkey/baseline_employed_comparison.csv` | Aggregate Turkey analysis output: baseline_employed_comparison.csv. |
| `outputs/turkey/baseline_employment_by_cluster.csv` | Aggregate Turkey analysis output: baseline_employment_by_cluster.csv. |
| `outputs/turkey/cluster_admin_profile.csv` | Aggregate Turkey analysis output: cluster_admin_profile.csv. |
| `outputs/turkey/cluster_gender_profile.csv` | Aggregate Turkey analysis output: cluster_gender_profile.csv. |
| `outputs/turkey/cluster_jan2012_state_profile.csv` | Aggregate Turkey analysis output: cluster_jan2012_state_profile.csv. |
| `outputs/turkey/cluster_method_evaluation.csv` | Aggregate Turkey analysis output: cluster_method_evaluation.csv. |
| `outputs/turkey/cluster_prevalence.csv` | Aggregate Turkey analysis output: cluster_prevalence.csv. |
| `outputs/turkey/cluster_profile_report.md` | Aggregate Turkey analysis output: cluster_profile_report.md. |
| `outputs/turkey/summary.json` | Aggregate Turkey analysis output: summary.json. |
| `pytest.ini` | Pytest discovery is limited to the authoritative tests directory. |
| `report/figure/00_primary_dashboard_executive.jpg` | Primary Turkey dashboard screenshot. |
| `report/figure/01_dashboard_overview.png` | Official Turkey dashboard screenshot: Overview. |
| `report/figure/02_dashboard_employment_pathways.png` | Official Turkey dashboard screenshot: Employment Pathways. |
| `report/figure/03_dashboard_baseline_comparison.png` | Official Turkey dashboard screenshot: Baseline Comparison. |
| `report/figure/04_dashboard_training_outcomes.png` | Official Turkey dashboard screenshot: Training Outcomes. |
| `report/figure/05_dashboard_administrative_outcomes.png` | Official Turkey dashboard screenshot: Administrative Outcomes. |
| `report/figure/06_dashboard_attrition_and_stability.png` | Official Turkey dashboard screenshot: Attrition & Stability. |
| `report/figure/07_dashboard_scope_and_provenance.png` | Official Turkey dashboard screenshot: Scope & Provenance. |
| `requirements.lock.txt` | Pinned project Python dependencies. |
| `requirements.txt` | Pinned project Python dependencies. |
| `run_pipeline.py` | Preserved synthetic longitudinal pipeline runner. |
| `scripts/build_release.py` | Reproducible submission builder; excludes microdata. |
| `src/__init__.py` | Project source module: __init__. |
| `src/baseline.py` | Project source module: baseline. |
| `src/clustering.py` | Project source module: clustering. |
| `src/config.py` | Project source module: config. |
| `src/data_audit.py` | Project source module: data_audit. |
| `src/data_loader.py` | Project source module: data_loader. |
| `src/distances.py` | Project source module: distances. |
| `src/evaluation.py` | Project source module: evaluation. |
| `src/missing_data.py` | Project source module: missing_data. |
| `src/preprocessing.py` | Project source module: preprocessing. |
| `src/profiling.py` | Project source module: profiling. |
| `src/report_builder.py` | Project source module: report_builder. |
| `src/stability.py` | Project source module: stability. |
| `src/synthetic_data.py` | Project source module: synthetic_data. |
| `src/trajectories.py` | Project source module: trajectories. |
| `src/turkey_pipeline.py` | Project source module: turkey_pipeline. |
| `src/visualization.py` | Project source module: visualization. |
| `tests/test_dashboard_safety.py` | Regression and methodology tests: test_dashboard_safety. |
| `tests/test_distances.py` | Regression and methodology tests: test_distances. |
| `tests/test_evaluation.py` | Regression and methodology tests: test_evaluation. |
| `tests/test_planted_structure.py` | Regression and methodology tests: test_planted_structure. |
| `tests/test_stability.py` | Regression and methodology tests: test_stability. |
| `tests/test_trajectories.py` | Regression and methodology tests: test_trajectories. |
| `tests/test_turkey_pipeline.py` | Regression and methodology tests: test_turkey_pipeline. |
<!-- END FILES -->

## Deliverable Scope & Build Status

The primary deliverable for submission is the finalized in-place project folder itself. All legacy archives, source code, data dictionaries, reports, and canonical dashboard components are preserved and validated in place without archive creation or extraction.

The deterministic archive packaging script (`scripts/build_release.py`) is preserved intact for offline distribution builds, but is not executed during in-place finalization:

```powershell
# Optional standalone package builder (omitted during in-place finalization):
# python -B scripts/build_release.py
```

## SHA-256 of packaged files

<!-- BEGIN HASHES -->
| File | SHA-256 |
|---|---|
| `DATASET_SETUP.md` | `de63c5f1a2e88f042a8553738ee058e09e138eb1f6c9b78b30d70f312a062cfc` |
| `FINAL_AUDIT_REPORT.md` | `4a70984926fae9789f55e7e7b6ea4d62b587414caeaa58225a30c98a33de4e7b` |
| `README.md` | `5afccd05303424e5059e138a5f3d78ae140bd53dee619ef35334e2e45bef0d22` |
| `VIVA_GUIDE.md` | `d8968ca3a9f4c644f11f395b98eadc5fd980296637175faee46f5b708e084457` |
| `config.yaml` | `8bdd658ce28601202045e9eefeefa48c70c19eb301ec9138ac85caf9f16522de` |
| `dashboard/app.py` | `11e2ce26e91f108a6b627fd02e4d4d07ee6a62c4890e07aa0fe61a5627e38b03` |
| `data/raw/.gitkeep` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `docs/INTERFACES.md` | `048342a184b9d340c5fb0b1d5bf5185e5c61bfe57d58c2b42d40efc887039807` |
| `docs/TURKEY_DATA_DICTIONARY.md` | `02feb85f1c8b820817cf369ba087dbf90c922c6c78c1041ac00190760c5a041f` |
| `outputs/turkey/attrition_admin_comparison.csv` | `6da0e63ef8251a4dcacc30a56db4ebecec1d3d41c50d2bdf3ae160e9039f89f3` |
| `outputs/turkey/baseline_employed_comparison.csv` | `b603d4b49d16d13b173e06643960f8bf496dd8f358f18208db7674872b0e27ee` |
| `outputs/turkey/baseline_employment_by_cluster.csv` | `69c73409b0caed5856503db4824e876085fcdd620479f1a4d7271042a992cefd` |
| `outputs/turkey/cluster_admin_profile.csv` | `d4037b9cbf89c307ff820863ddf52af3af6f474fb26565f68c69dcd773a16079` |
| `outputs/turkey/cluster_gender_profile.csv` | `bc98b6bbcdc0d81585607f49620eb1bfa4f90a47ceb47f721ad677a769df6713` |
| `outputs/turkey/cluster_jan2012_state_profile.csv` | `e7284f6e4390c7ec3fae9bc78bd1b8ef5078fef2dff5d9907a20434d6c568747` |
| `outputs/turkey/cluster_method_evaluation.csv` | `2dc714506a296b4544b71560da0dd8745c6242f4cbdeebe956e0064e60bd1c74` |
| `outputs/turkey/cluster_prevalence.csv` | `a3637a743baded73f1ca45f442280b38e1285f964fb61f1dd9345e597b7e4089` |
| `outputs/turkey/cluster_profile_report.md` | `090f5235315152ca7e10f76ac87df06b6bae71b853708d1c5bc08c3d4f95d46a` |
| `outputs/turkey/summary.json` | `e6e2a1d0a15908b9c61409056517e346b044c59527aaef8d1c23340aab864594` |
| `pytest.ini` | `6c6ccf864e8f2d2e0223ee8e39bfde660c12435aa37d81e2b14000a6bee15003` |
| `report/figure/00_primary_dashboard_executive.jpg` | `539ea3a0e911c04eebd7022636008ae5ceb750d386666b163ce3fe3d509adcac` |
| `report/figure/01_dashboard_overview.png` | `b14db81e3faa638717450ca6b65eab2dfe3f89879084174527986027a3551fb4` |
| `report/figure/02_dashboard_employment_pathways.png` | `178606f2cd9fce92bdd8242433c289905a889884a52fdd71cb611475458d02a6` |
| `report/figure/03_dashboard_baseline_comparison.png` | `de70d49469f40df7645fa8d573c6724440d87942cbd7cc95a4eb6ab4a0851bc8` |
| `report/figure/04_dashboard_training_outcomes.png` | `a05c8682d962400f7cec47cabebe1d3987665212462f666fdf833bb04ec043de` |
| `report/figure/05_dashboard_administrative_outcomes.png` | `cf9ffc48bb630e7f89f46ee43671066006acece38dc260b8b1652fb50799be3f` |
| `report/figure/06_dashboard_attrition_and_stability.png` | `9d2204331158910f45fe159e938ce1651a75a9e113b586c5d99c06112477df98` |
| `report/figure/07_dashboard_scope_and_provenance.png` | `7776855fd65f3d5c57927332253bf9ce4815bd89800232d97cd97f83e2a0a167` |
| `requirements.lock.txt` | `05c0c30e5eb24adef2f14d479ca90d2a7f86c7b063da6bb18a107f773b883348` |
| `requirements.txt` | `99821878e453ce78c488b41f94009c8a0a4126062637104f06d1dd0320bdc3fe` |
| `run_pipeline.py` | `ef7edb1f4cf3a8ef79198ab0a6280a264a072c484f3eafce95fec498d794d963` |
| `scripts/build_release.py` | `625f2fbc887e591e20fd53438b7eaf03dcbe08a4ef3bde08d102513060c0bc0d` |
| `src/__init__.py` | `a6e3eee45d4f41f7b04f5926c11d3ac45fe83883abd8bbd550704c22cf60a06b` |
| `src/baseline.py` | `0362ac6b2ae65427250affdb2c8a82b0d6407a2007042d7f398776c35bc85b91` |
| `src/clustering.py` | `ac23e2a9392c9eac56d1e76b5bad865231324cfb6fdd4745663411e33ca2e681` |
| `src/config.py` | `200ffbb720df30ee903ca8b8afcced04637b845cb53e1e17165d4543d1e03b57` |
| `src/data_audit.py` | `59d33cda639952f4771cf1487157fdf71774bbd3a14bc607fe01e2d9734d3be2` |
| `src/data_loader.py` | `7be810f95eb18d7e00fe0ae3523a3df108b8f9e8ec9d35bce625272f91ec5e4b` |
| `src/distances.py` | `a842cb0c6721f00d9b8c1c322cf34cff832500bb29aef5db4b0edfa72474dec7` |
| `src/evaluation.py` | `dc5a097558bd63eba4242ff043dafb5321b9cf46da6c55de3223103bfbdbe90e` |
| `src/missing_data.py` | `ddda73565e5f74f94a99c80710de8fe47454a595b16c597aca2bd373ee601b17` |
| `src/preprocessing.py` | `be470faab2f9e7f4620b9b9198ae0e17ff25edd6db2662ef2fcc937043ba1427` |
| `src/profiling.py` | `efc24b2cb4711e6bb33e6afe3de6d6d5c703db3c729c0e7497fec4098dac8820` |
| `src/report_builder.py` | `54bfae5aff54f3c8c4697dafa5290784db4f49ccd8d743d2a79701dde5a5f8f9` |
| `src/stability.py` | `a169f4fcb29d6b14151e6b28dc7bc3fb60084058b021f56b12d2bcb49c65a3ec` |
| `src/synthetic_data.py` | `db1643d44cc23b670dc63e4a5dcbcede179a7ed091c306e44ab60c47d8ebdd8d` |
| `src/trajectories.py` | `9250fb2b2921efce7e97ad7c32a6f51c7f1b8055d651073b10d91c0455889136` |
| `src/turkey_pipeline.py` | `02cedbca49e8a75ac68151d39f7ebb748880d43bcaa81a7e32544db5946a465e` |
| `src/visualization.py` | `0a952b736f0992d88bd946ef1dfb7b6ecc1589634ed4d5751559626543234fc9` |
| `tests/test_dashboard_safety.py` | `e6694a4009ad7365495f28448f112fa50e2ce164a510af916224433f5dcace2a` |
| `tests/test_distances.py` | `cb0291ff0040f4009ab66f926aa9d046944cde92784aa1d0ea65906e2136573f` |
| `tests/test_evaluation.py` | `9c940eff0e745e497ba88b38b08b842d2eb1fc421c8385745a30bba8915323d3` |
| `tests/test_planted_structure.py` | `d7201c0926c6318e417a91cac574f0e9ed6a55a7c1797e842531446b2b8a0f06` |
| `tests/test_stability.py` | `8e3a33d8f4b2fa18bd5c7cdba0b5555921f573f90cf3b8d5e9b1eba5edddfd17` |
| `tests/test_trajectories.py` | `537d798598be86f2a90daf8b19aa8bfda12ff6070f35c50ea9a026bc5d7e27db` |
| `tests/test_turkey_pipeline.py` | `bacfd690d24865bbe15ffc911327461529ecce85002099f5603f171616228053` |
<!-- END HASHES -->
