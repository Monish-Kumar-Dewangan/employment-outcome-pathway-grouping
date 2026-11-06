# Dataset setup and reproduction

**Project:** Employment Outcome Pathway Grouping After Skilling — INT396 | G24 | CA-1 project.

## Primary CA analysis: Turkey ISKUR

The primary INT396 G24 analysis uses the World Bank public-use microdata for the Turkish Employment Agency (İŞKUR) Vocational Training Program for the Unemployed Impact Evaluation, 2010–2012, with administrative outcomes observed into 2013. The study covers 5,902 applicants to selected courses in Turkey. It is not a Maharashtra or India dataset.

The source file is `data/raw/TurkeyPublicUseData.dta`. It is microdata governed by the World Bank research-use agreement. Obtain it through the [World Bank study catalog](https://microdata.worldbank.org/catalog/1973) (Study ID: `TUR_2010_VTPIE_v01_M`, Catalog 1973), follow the catalog's research-use and non-identification conditions. Download date: not recorded. The current verified source-file SHA-256 is `1bb32513435d605f48c90dca4264b678b082814dc7ad2106ecb4a144b84e96fc`. A different hash stops dashboard display and requires investigation.

Run from the project root:

```powershell
python -B -m src.turkey_pipeline
python dashboard/app.py --self-test
python -B -m pytest -q -p no:cacheprovider tests/test_turkey_pipeline.py
streamlit run dashboard/app.py
```

The official Turkey dashboard is `dashboard/app.py`. The Turkey pipeline is independent of PLFS. It validates assignment consistency and exact interview/course timing; preserves unknown exposure and outcomes; selects 1,546 documented attendees with three valid observations (from 1,623 baseline attendees, of whom 1,548 had verified follow-up and exactly 2 lacked August 2013 formal employment records); and writes `outputs/turkey/summary.json`, cluster-level tables, and reports. The dashboard reads saved outputs and validates the dataset hash.

## Preserved synthetic longitudinal reference pipeline

The synthetic longitudinal pipeline (`run_pipeline.py`, `src/synthetic_data.py`, `config.yaml`, and associated core modules) is preserved separately as reference implementation for sequence distance and clustering methodologies. It operates strictly on synthetic benchmarking data and does not measure real-world employment trajectories.

## Sources and limitations

- [Turkey data dictionary and methods](docs/TURKEY_DATA_DICTIONARY.md)
- [Turkey cluster profile report](outputs/turkey/cluster_profile_report.md)
- [Audit report](FINAL_AUDIT_REPORT.md)
- [Synthetic pipeline interface and data-use history](docs/INTERFACES.md)

Never interpret Turkey findings as Maharashtra, Indian, or current-program employment outcomes. This instructor copy includes data/raw/TurkeyPublicUseData.dta and two respondent-level derived files so the tests and dashboard run offline. They are governed by the World Bank research-use and non-identification conditions: do not redistribute or publish them. A public repository or release must omit them.
