Course: INT396 - Unsupervised Learning | CA-1 project | Group G24 | Section K3P24WV | Instructor: Piyush Kumar | Problem statement: SIH26135
Authors: Aryan Dixit (Reg. 12419885), Monish Kumar Dewangan (Reg. 12412915), Lovely Professional University

# Employment Outcome Pathway Grouping After Skilling

## Current CA analysis

The primary completed CA analysis uses the World Bank Turkey Vocational Training Program (ISKUR) public-use dataset. It is a **historical Turkish evaluation from 2010–2013**, not Indian or Maharashtra evidence. The submission and presentation must retain this geographical, population, and historical scope.

The reproducible Turkey pipeline validates exact course start/end and interview dates, gates missing baseline/follow-up outcomes, preserves assignment/selection/attendance/completion/certificate as separate constructs, uses observed administrative employment outcomes, builds three-point employment sequences, evaluates Hamming silhouette and 80% subsample stability, and calculates attrition bounds without imputing unknown states. See the [Turkey methodology and data dictionary](docs/TURKEY_DATA_DICTIONARY.md), [results](outputs/turkey/cluster_profile_report.md), and [audit report](FINAL_AUDIT_REPORT.md).

### Reproduce

```powershell
python -B -m src.turkey_pipeline
python dashboard/app.py --self-test
python -B -m pytest -q -p no:cacheprovider tests/test_turkey_pipeline.py
streamlit run dashboard/app.py
```

The official Turkey dashboard is `dashboard/app.py`. It displays saved Turkey results after validating the source hash. Core results: 5,902 applicants; 3,385 valid pre-course baseline interviews; 1,623 documented course attendees with valid pre-course baseline; 1,548 with verified post-course follow-up; and 1,546 complete three-point sequences. The difference between 1,548 verified follow-ups and 1,546 complete sequences is that exactly 2 attendees have missing administrative Social Security records in August 2013. Selected k=4; individual Hamming silhouette 0.7483; 100-refit subsample stability mean ARI 0.620 (SD 0.080). These are descriptive results, not training effects. The sequence combines survey “worked at all” at baseline/follow-up with August 2013 formal Social Security employment, a narrower final measure.

The deliverable is the finalized in-place project folder itself. The primary official dashboard is `dashboard/app.py` (seven-section dark-theme Streamlit application).

High-resolution Full HD screenshots of the primary dashboard across all seven sections are preserved in [report/figure/](report/figure/).

## Preserved synthetic longitudinal reference pipeline

The synthetic longitudinal pipeline (`run_pipeline.py`, `src/synthetic_data.py`, `config.yaml`, and associated core modules) is preserved separately as reference implementation for sequence distance and clustering methodologies. It operates strictly on synthetic benchmarking data and does not measure real-world employment trajectories. The legacy synthetic pipeline runs, but its report-rendering step is skipped in this release because its template was removed.

## Project limitations and submission language

- Turkey results may be submitted for the CA only when clearly titled and described as a historical Turkish ISKUR evaluation.
- Do not present any Turkey estimate as a Maharashtra, Indian, or current-program employment outcome.
- Clusters summarize observed sequence similarity and do not establish causal program impact or latent natural classes.
- Baseline “not employed” means not working in the source reference period, not necessarily unemployed.
- Missing survey outcomes remain unknown; extreme sensitivity bounds are not recovered outcomes.
- The public-use file does not include the month-by-month job registration/spell dates described in related research.
- Full project pytest suite passes completely (153 passed across 7 test modules).

## Project identity and preserved submission materials

Project identity: Employment Outcome Pathway Grouping After Skilling — INT396 | G24 | CA-1 project. The primary analysis is the historical Turkey ISKUR Vocational Training Evaluation (2010–2013). Reference synthetic materials and viva Q&A are preserved separately and are not evidence for the Turkey analysis. Use [the Turkey viva guide](VIVA_GUIDE.md) for the primary CA.
