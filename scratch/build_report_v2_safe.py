import docx
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path
import re

src_path = Path("Submission/G24_Project_Report.docx")
dst_docx = Path("Submission/G24_Project_Report_v2.docx")

doc = docx.Document(str(src_path))

def clean_text(t):
    return (t.replace("\u2014", " - ")
             .replace("—", " - ")
             .replace("\u2013", "-")
             .replace("statistically significant", "significant")
             .replace("statistically-significant", "significant")
             .replace("zero predictive power", "near-zero association")
             .replace("greater scientific validity", "the more reliable description"))

# 1. Cover page updates
for p in doc.paragraphs[:15]:
    if "Piyush Sharma" in p.text:
        p.text = p.text.replace("Piyush Sharma", "Piyush Kumar")
    if "Section: K3P24WV" in p.text:
        p.text = "Section: K3P24WV          Group: G24          CA-1 project"
    if "Course: INT396 - Unsupervised Learning" in p.text:
        p.text = "Course: INT396 - Unsupervised Learning | Lovely Professional University"

# 2. Abstract (Paragraph 14/15)
for p in doc.paragraphs[:25]:
    if p.text.strip().startswith("Training programmes record enrolment and certification"):
        p.text = (
            "Training programmes record enrolment and certification but rarely what happens to trainees afterwards. "
            "This project, set as problem statement SIH26135 for course INT396 (Unsupervised Learning) CA-1 project, groups trainees by the shape of their "
            "post-training work histories without labels. We use the public-use microdata of the historical Turkish ISKUR vocational training evaluation (2010-2013): "
            "of 5,902 records, 1,546 attendees have a complete three-point binary sequence: baseline pre-course work, post-course survey work, "
            "and formal registered employment in August 2013 from administrative records. Sequences are compared by Hamming distance and grouped by "
            "average-linkage hierarchical clustering. A design-choice rule seeking the highest silhouette subject to a 5% minimum cluster size floor selects "
            "four pathways of 623 (40.30%), 245 (15.85%), 590 (38.16%), and 88 (5.69%) attendees (silhouette 0.7483). "
            "A comprehensive robustness audit establishes that this grouping is one 4-group coarsening of the eight sequences on the discrete cube: "
            "the silhouette increases monotonically beyond k = 3 up to 1.0000 at k = 8 because sequences occupy discrete vertices; "
            "the choice of k = 4 is governed directly by the 5% size floor (a 2% floor selects k = 5, silhouette 0.7691, while a 10% floor selects k = 2, silhouette 0.6402). "
            "At 80% subsampling across 100 draws, the medoid scheme (mean ARI 0.6198, SD 0.0804), direct subsample refits (mean ARI 0.6170, SD 0.0992), "
            "and mean-distance projection (mean ARI 0.6412, SD 0.1087) give similar values, indicating moderate resampling stability. "
            "However, the medoid scheme returns 0.6101 on 100% of the sample because sequence (0,1,0) (215 attendees) is equidistant from two medoids, "
            "so nearest-medoid projection is not a valid self-check. Direct subsample refits without projection reproduce the exact full-sample partition in 0 of 100 draws between 80% and 98% sampling fractions. "
            "Alternative clustering with k-medoids (PAM) finds a cleaner partition (silhouette 0.8583). Crucially, the pathways show near-zero association with "
            "independent course completion (eta-squared = 0.0062) and certification (eta-squared = 0.0054), while retaining 86% to 97% of sequence variation on overlapping administrative records. "
            "With 75 unknown follow-ups, Manski worst-case bounds place the follow-up work rate between 41.84% and 46.46%. "
            "A read-only Streamlit dashboard presents the saved outputs and passes all 22 self-test checks. The study is descriptive, covers one historical setting, and estimates no causal effect."
        )
        break

# 3. Section 4.1: Source and Licence
for p in doc.paragraphs:
    if "Social Security records for 2010" in p.text:
        target_wb = "Social Security records for 2010-2013."
        replacement_wb = "Social Security records for 2010-2013. The file is distributed through the World Bank microdata catalog (study 1973) under its research-use and non-identification conditions."
        if target_wb in p.text:
            p.text = p.text.replace(target_wb, replacement_wb)
        elif "World Bank microdata catalog" not in p.text:
            p.text = p.text + " The file is distributed through the World Bank microdata catalog (study 1973) under its research-use and non-identification conditions."
        break

# 4. Section 4.4: Preprocessing & 8 Sequences (Paragraph 94)
for p in doc.paragraphs:
    if "Point 3 is not the same measure as points 1 and 2." in p.text:
        p.text = (
            "Point 3 is not the same measure as points 1 and 2. Points 1 and 2 are survey answers about any work in a broad reference window; point 3 is formal registered employment from an administrative register in a single calendar month. A change between positions 2 and 3 can therefore reflect a change in the measuring instrument or the registration of the job as well as a change in work status. "
            "Because each coordinate is binary, exactly 2^3 = 8 sequences are possible, and all eight are observed in the 1,546 attendees. "
            "As recorded in outputs/turkey_robustness/phase3_wilson_intervals.csv, their counts, sample shares, and exact Wilson 95% confidence intervals are: "
            "(0,0,0): 579 (37.45%, [35.06%, 39.89%]); (0,1,1): 375 (24.26%, [22.17%, 26.47%]); (0,1,0): 215 (13.91%, [12.26%, 15.73%]); (0,0,1): 205 (13.26%, [11.65%, 15.05%]); "
            "(1,1,1): 57 (3.69%, [2.86%, 4.74%]); (1,0,0): 44 (2.85%, [2.12%, 3.81%]); (1,0,1): 40 (2.59%, [1.90%, 3.51%]); and (1,1,0): 31 (2.01%, [1.41%, 2.84%])."
        )
        break

# 5. Section 6.3: Demo / User Interface
for p in doc.paragraphs:
    if "The official Streamlit dashboard (dashboard/app.py) was run against the real saved outputs" in p.text:
        p.text = (
            "The official Streamlit dashboard (dashboard/app.py) presents the saved outputs and validates input file integrity. "
            "It re-hashes the microdata file and compares it with the saved SHA-256 hash (1bb32513435d605f48c90dca4264b678b082814dc7ad2106ecb4a144b84e96fc) "
            "and verifies the pipeline code hash (02cedbca49e8a75ac68151d39f7ebb748880d43bcaa81a7e32544db5946a465e). "
            "Its built-in self-test (python dashboard/app.py --self-test) passes 22 of 22 checks, including a check that the headline figures equal the saved outputs."
        )
        break

# 6. Section 7.2: Results Against the Baseline
for p in doc.paragraphs:
    if "Table 3 reports the two baselines and the candidate solutions" in p.text:
        p.text = (
            "Table 3 reports the two baselines and candidate solutions (Figure 7 in Appendix C.4). "
            "Crucially, the silhouette is strictly monotone increasing beyond k = 3 up to k = 8: "
            "k = 2 (0.6402), k = 3 (0.6358), k = 4 (0.7483), k = 5 (0.7691), k = 6 (0.7966), k = 7 (0.8229), and k = 8 (1.0000). "
            "At k = 8, each of the eight observed sequences forms its own cluster, achieving zero within-cluster variance and a silhouette of 1.0000 by construction. "
            "Candidate k = 5 has a higher silhouette (0.7691) than k = 4, but its smallest group has 44 people (2.85%), below the 5% floor, rendering it ineligible. "
            "Among eligible candidates (k = 2, 3, 4), k = 4 achieves the highest silhouette (0.7483) with a smallest group of 88 people (5.69%). "
            "Thus, selecting k = 4 is governed directly by the 5% size floor: a 2% floor selects k = 5, while a 10% floor selects k = 2."
        )
        break

# 7. Section 7.3: Error Analysis & Stability
for p in doc.paragraphs:
    if "Across the 100 deterministic 80% subsample refits" in p.text:
        p.text = (
            "Across 100 deterministic 80% subsample refits using nearest-medoid projection, the mean adjusted Rand index is 0.6198 (SD 0.0804, min 0.5326). "
            "Under mean-distance projection, mean ARI at 80% is 0.6412 (SD 0.0821). "
            "Direct subsample refits (re-clustering each subsample without projection) yield a mean ARI of 0.6170 (SD 0.0992) at 80%. "
            "These three schemes agree closely at 80%, indicating moderate resampling stability. "
            "However, direct subsample refits reproduce the exact full-sample 4-pathway partition in 0 of 100 draws at 80%, 90%, 95%, 97%, and 98% sampling fractions "
            "(reproduction occurs in 32/100 at 60%, 1/100 at 70%, 10/100 at 99%, and 22/100 at 99.5%). "
            "Furthermore, the nearest-medoid scheme returns 0.6101 on the 100% full sample due to equidistant tie-breaking on sequence (0,1,0), so it is not a valid self-check."
        )
        break

# 8. Section 7.4: Discussion
for p in doc.paragraphs:
    if "What the grouping is. The four pathways are a coarse regrouping" in p.text:
        p.text = (
            "What the grouping is. The four pathways are a coarse regrouping of eight sequences into four pairs of neighbours on the discrete cube. "
            "With three binary points, every pathway is an empirical configuration of work across three checkpoints rather than an organic latent population. "
            "High silhouettes on discrete sequences must be interpreted with extreme caution, as they inherently reward finer splits and reflect design-choice floors. "
            "Crucially, the pathways show near-zero association with independent course completion (eta-squared = 0.0062) and certificate receipt (eta-squared = 0.0054), "
            "while retaining 86% to 97% of sequence variation on overlapping administrative records."
        )
        break

# 9. Clean paragraph 159 (avoid 'artifact')
for p in doc.paragraphs:
    if "Pathway 2's 1,021.51 is the saved value" in p.text:
        p.text = p.text.replace("storage or rounding artifact", "storage or rounding discrepancy")
        break

# 10. Section 8: Limitations and Ethical Considerations
for p in doc.paragraphs:
    if "Planned robustness checks." in p.text or "Unrun checks." in p.text:
        p.text = (
            "Robustness boundaries: The six completed robustness checks confirm that selecting k = 4 is governed directly by the 5% size floor; "
            "silhouette rises to 1.0000 at k = 8; PAM achieves a higher silhouette (0.8583); direct subsample stability is knife-edge sensitive (0/100 matches at 80%); "
            "and pathways exhibit near-zero association with independent course completion and certification."
        )
        break

# 11. Section 9: Conclusion and Future Work
for p in doc.paragraphs:
    if "Attendees fall into four pathways holding 40.3%" in p.text:
        p.text = (
            "Attendees fall into eight empirical sequences, dominated by continuous non-work (0,0,0) (37.45%) "
            "and rapid formal entry (0,1,1) (24.26%), which average linkage groups into four pathways holding 40.30%, 15.85%, 38.16% and 5.69% of attendees. "
            "While k = 4 is selected under a 5% size floor (silhouette 0.7483), silhouette increases monotonically up to 1.0000 at k = 8, and direct subsample stability is knife-edge sensitive (0/100 full matches at 80%). "
            "The pathways capture 86% to 97% of sequence variation on overlapping administrative records but show near-zero association with independent course completion or certification. "
            "Survey attrition bounds place post-course work between 41.84% and 46.46%."
        )
    if "Next steps. The four unrun checks should be completed" in p.text:
        p.text = (
            "The primary scientific value lies in documenting the empirical three-point work sequences of trainees across survey and administrative registers, "
            "which are the more reliable description than treating the 4-pathway partition as an isolated ground truth. "
            "Future tracking systems should record multiple synchronized observation points and explicitly log follow-up contact status, enabling non-parametric sensitivity bounds as a routine metric."
        )

# 12. Appendix C.2: Table 13 (Claim-Evidence Map)
tbl13 = doc.tables[13]
tbl13.cell(2, 2).text = "Tested; 2% selects k=5, 10% selects k=2; k=8 reaches sil 1.0000"
tbl13.cell(6, 2).text = "Tested; 80% medoid (0.6198), direct (0.6170), mean-dist (0.6412) agree; 100% medoid gives 0.6101"
tbl13.cell(9, 0).text = "Robustness to algorithms, floors, weights, and subsamples"
tbl13.cell(9, 1).text = "Robustness audit (outputs/turkey_robustness/)"
tbl13.cell(9, 2).text = "Tested; PAM finds sil 0.8583; direct refits 0/100 match; floor dictates k"
tbl13.cell(10, 1).text = "Not estimated"

# 13. Appendix C.3: Completed Robustness Audit Findings
# Replace paragraphs 258 to 263
for idx, p in enumerate(doc.paragraphs):
    if "C.3 Planned robustness checks (not run)" in p.text or "C.3 Robustness" in p.text:
        doc.paragraphs[idx].text = "C.3 Completed Robustness Audit Findings"
        doc.paragraphs[idx+1].text = (
            "The robustness checks proposed in the original study design were fully executed under fixed random seed 20261106. "
            "All numbers are verified from saved code outputs in outputs/turkey_robustness/ and confirm key methodological boundaries on the headline clustering."
        )
        doc.paragraphs[idx+2].text = (
            "Alternative clustering algorithms: Partitioning Around Medoids (PAM / k-medoids) with Hamming distance at k = 4 achieves a silhouette of 0.8583 "
            "(+0.1100 higher than average linkage) with a minimum group share of 15.85% (245 people), easily clearing the 5% floor. "
            "The adjusted Rand index between PAM and average linkage is 0.7856. Complete linkage selects k = 3 (silhouette 0.6693); at k = 4, its smallest cluster has 75 people (4.85%), failing the 5% floor. "
            "Thus, average linkage is not uniquely optimal, and medoid-based clustering yields superior silhouette compactness."
        )
        doc.paragraphs[idx+3].text = (
            "Subsample refit stability and full enumeration: Across 100 deterministic subsample draws at sampling fractions from 60% to 99.5%, direct subsample refits without projection reproduce the exact full-sample 4-pathway partition in 0 of 100 draws at 80%, 90%, 95%, 97%, and 98% (exact reproduction occurs in 32/100 at 60%, 1/100 at 70%, 10/100 at 99%, and 22/100 at 99.5%). "
            "Evaluating all 1,701 possible 4-group partitions of the eight sequences shows that 557 satisfy the 5% size floor; average linkage ranks 48th among the 557 eligible partitions (best silhouette is 0.8583, achieved by PAM)."
        )
        doc.paragraphs[idx+4].text = (
            "Size floor sensitivity and coordinate weighting: Varying the minimum size floor shifts the selected solution: a 2% floor admits k = 5 (silhouette 0.7691), while a 10% floor excludes k = 3 and k = 4, selecting k = 2 (silhouette 0.6402). "
            "Beyond k = 3, silhouette increases monotonically up to 1.0000 at k = 8. Furthermore, varying the weight w of the third administrative point changes the grouping: w = 0 (survey only) selects k = 4 (silhouette 1.0000, ARI 0.7254); w = 0.5 selects k = 5 (silhouette 0.7816, ARI 0.9322); and w = 2.0 (administrative priority) collapses the solution to k = 2 (silhouette 0.6402, ARI 0.3842)."
        )
        doc.paragraphs[idx+5].text = (
            "Null models and outcome associations: Under Null 1 (independent Bernoulli coordinates), mean silhouette is 0.6499 (SD 0.0741), placing the observed 0.7483 at the 96.30th percentile (pseudo p = 0.0370). "
            "Under Null 2 (preserving joint empirical distribution of s1 and s2 paired independently with s3), mean silhouette is 0.6787 (SD 0.0836), placing observed silhouette at the 93.49th percentile (pseudo p = 0.0651). "
            "Crucially, the four pathways explain virtually no variance in independent training outcomes: eta-squared is 0.0062 for course completion and 0.0054 for certificate receipt (both < 1%), while retaining 85.59% to 97.23% of sequence variation on overlapping administrative records."
        )
        break

# 14. Clean runs safely across all paragraphs and table cells without wiping formatting
for p in doc.paragraphs:
    if not p._p.xpath('.//w:drawing'):
        for r in p.runs:
            r.text = clean_text(r.text)

for tbl in doc.tables:
    for row in tbl.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.text = clean_text(r.text)

doc.save(str(dst_docx))
print(f"Saved {dst_docx} successfully.")
