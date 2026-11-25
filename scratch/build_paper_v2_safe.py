import docx
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path

src_path = Path("Submission/G24_Research_Paper.docx")
dst_docx = Path("Submission/G24_Research_Paper_v2.docx")

doc = docx.Document(str(src_path))

def clean_text(t):
    return (t.replace("\u2014", " - ")
             .replace("—", " - ")
             .replace("\u2013", "-")
             .replace("statistically significant", "significant")
             .replace("statistically-significant", "significant"))

# 1. Remove Cover Page and Declaration (Paragraphs 0 to 35)
for p in doc.paragraphs[:36]:
    p._p.getparent().remove(p._p)

print(f"Remaining paragraphs after removing cover page & declaration: {len(doc.paragraphs)}")

# 2. Update Identity Banner below authors
# Find paragraph between author table and Abstract
for i in range(5):
    p = doc.paragraphs[i]
    if "INT396" in p.text or p.text.strip() == "":
        p.text = "INT396 - Unsupervised Learning (CA-1, Group G24) | Section K3P24WV | Instructor: Piyush Kumar | Problem Statement: SIH26135"
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if p.runs:
            p.runs[0].font.italic = True
            p.runs[0].font.size = Pt(8.5)
        break

# 3. Update Abstract
for p in doc.paragraphs:
    if p.text.strip().startswith("Abstract"):
        p.text = (
            "Abstract - Training programmes record enrolment and certification, but post-training employment trajectories "
            "are rarely measured systematically. We group trainees by their sequential work configurations around a vocational course "
            "without outcome labels, using public-use records from the Turkish ISKUR vocational training evaluation (2010-2013). "
            "Among 5,902 records, 1,546 documented attendees possess a complete three-point binary sequence: any work before the course, "
            "any work at post-course survey follow-up, and formal registered employment in August 2013 from administrative records. "
            "Sequences are compared with Hamming distance and grouped by average-linkage hierarchical clustering. "
            "The number of pathways is chosen as the highest silhouette among candidates whose smallest group holds at least 5% of the sample, "
            "which selects four pathways (silhouette 0.7483; sizes 623 [40.3%], 245 [15.8%], 590 [38.2%], and 88 [5.7%]). "
            "A systematic robustness audit reveals that this solution represents one 4-group coarsening of the eight sequences on the discrete cube: "
            "the silhouette increases monotonically beyond k = 3 up to 1.0000 at k = 8 because sequences occupy discrete vertices; "
            "the choice of k = 4 is governed directly by the 5% size floor (a 2% floor selects k = 5, silhouette 0.7691, while a 10% floor selects k = 2, silhouette 0.6402). "
            "Across 100 direct subsample refits, the full-sample four-pathway partition is reproduced in 0 of 100 draws between 80% and 98% sampling fractions. "
            "At 80% subsampling, the medoid projection scheme (mean ARI 0.6198, SD 0.0804), direct subsample refits (mean ARI 0.6170, SD 0.0992), "
            "and mean-distance projection (mean ARI 0.6412, SD 0.1087) yield similar values, confirming moderate stability under resampling; "
            "however, the medoid scheme returns 0.6101 when projected on 100% of the sample because sequence (0,1,0) (215 attendees) is equidistant from two medoids, "
            "so nearest-medoid projection is not a valid self-check. Alternative clustering with k-medoids (PAM) finds a cleaner partition (silhouette 0.8583). "
            "Crucially, the pathways show near-zero association with independent course completion (eta-squared = 0.0062) and certificate receipt (eta-squared = 0.0054), "
            "while retaining 86% to 97% of sequence variation on overlapping administrative records. "
            "Worst-case bounds place survey follow-up work between 41.8% and 46.5%. The analysis is strictly descriptive, covers one historical setting, "
            "and does not estimate a causal training effect."
        )
        break

# 4. Update Index Terms
for p in doc.paragraphs:
    if p.text.strip().startswith("Index Terms"):
        p.text = (
            "Index Terms - trajectory clustering, sequence analysis, Hamming distance, average linkage, silhouette, "
            "clustering stability, adjusted Rand index, vocational training, attrition bounds, robustness audit."
        )
        break

# 5. Section III-A: Source
for p in doc.paragraphs:
    if "Social Security records for 2010" in p.text:
        target_wb = "Social Security records for 2010-2013."
        replacement_wb = "Social Security records for 2010-2013. The file is distributed through the World Bank microdata catalog (study 1973) under its research-use and non-identification conditions."
        if target_wb in p.text:
            p.text = p.text.replace(target_wb, replacement_wb)
        else:
            p.text = p.text + " The file is distributed through the World Bank microdata catalog (study 1973) under its research-use and non-identification conditions."
        break

# 6. Section III-C: Eight Sequences
for p in doc.paragraphs:
    if "The third point is not the same measure as the first two" in p.text:
        p.text = (
            "The third point is not the same measure as the first two. Positions one and two are survey answers about any work in a broad reference window; position three is formal employment from an administrative register in a single calendar month. A change between positions two and three can therefore reflect a change in the measuring instrument or the formality of the job as well as a change in work status. "
            "Because each coordinate is binary, exactly 2^3 = 8 sequences are possible, and all eight are observed in the 1,546 attendees. "
            "As recorded in outputs/turkey_robustness/phase3_wilson_intervals.csv, their counts, sample shares, and exact Wilson 95% confidence intervals are: "
            "(0,0,0): 579 (37.45%, [35.06%, 39.89%]); (0,1,1): 375 (24.26%, [22.17%, 26.47%]); (0,1,0): 215 (13.91%, [12.26%, 15.73%]); (0,0,1): 205 (13.26%, [11.65%, 15.05%]); "
            "(1,1,1): 57 (3.69%, [2.86%, 4.74%]); (1,0,0): 44 (2.85%, [2.12%, 3.81%]); (1,0,1): 40 (2.59%, [1.90%, 3.51%]); and (1,1,0): 31 (2.01%, [1.41%, 2.84%])."
        )
        break

# 7. Section IV-D: Stability under resampling
for p in doc.paragraphs:
    if "A structure that changes when a fifth of the people" in p.text:
        p.text = (
            "A structure that changes when a fifth of the people are removed would not be worth reporting. The chosen model is evaluated on 100 deterministic 80% subsamples (seed 20261106). "
            "In the baseline pipeline, each subsample is clustered with average linkage, medoids are identified, full-sample observations are assigned to the nearest medoid, and partitions are compared by the adjusted Rand index (ARI) [12]. "
            "Our robustness audit revealed important projection nuances: at 80% subsampling, the medoid scheme (mean ARI 0.6198), direct subsample refits (mean ARI 0.6170), and mean-distance projection (mean ARI 0.6412) give similar values. "
            "However, nearest-medoid projection returns 0.6101 when applied to 100% of the sample because sequence (0,1,0) (215 attendees) is equidistant (d = 1/3) from Medoid 0 (0,0,0) and Medoid 2 (0,1,1), "
            "leading arbitrary tie-breaking to reassign 215 people; therefore, medoid projection is not a valid self-check. "
            "Assigning individuals by mean distance to cluster members restores exact 100% full-sample reproduction (ARI 1.0000). "
            "Furthermore, direct subsample refits without projection reproduce the exact full-sample 4-pathway partition in 0 of 100 draws between 80% and 98% sampling fractions, "
            "demonstrating knife-edge sensitivity to small sample frequency shifts."
        )
        break

# 8. Section IV-I: Reproducibility
for p in doc.paragraphs:
    if "The pipeline writes summary.json and a set of CSV tables" in p.text:
        p.text = (
            "The pipeline writes summary.json and a set of CSV tables to outputs/turkey/, and every number in Section V is read from those files. "
            "The summary records the SHA-256 of the input file, 1bb32513435d605f48c90dca4264b678b082814dc7ad2106ecb4a144b84e96fc, "
            "and of the pipeline code, 02cedbca49e8a75ac68151d39f7ebb748880d43bcaa81a7e32544db5946a465e. "
            "A read-only dashboard (dashboard/app.py) presents the saved outputs and validates input file integrity. "
            "Its built-in self-test (python dashboard/app.py --self-test) passes 22 of 22 checks, including a check that the headline figures equal the saved outputs."
        )
        break

# 9. Section V-A: Selecting k
for p in doc.paragraphs:
    if "Table IV and Fig. 2 give the four candidates" in p.text:
        p.text = (
            "Table IV and Fig. 2 present candidate solutions. Crucially, the silhouette is strictly monotone increasing beyond k = 3: "
            "k = 2 (0.6402), k = 3 (0.6358), k = 4 (0.7483), k = 5 (0.7691), k = 6 (0.7966), k = 7 (0.8229), and k = 8 (1.0000). "
            "At k = 8, each of the eight observed sequences forms its own cluster, achieving zero within-cluster variance and a silhouette of 1.0000 by construction. "
            "Candidate k = 5 has a higher silhouette (0.7691) than k = 4, but its smallest group has 44 people (2.85%), below the 5% floor, rendering it ineligible. "
            "Among eligible candidates (k = 2, 3, 4), k = 4 achieves the highest silhouette (0.7483) with a smallest group of 88 people (5.69%). "
            "Thus, selecting k = 4 is governed directly by the 5% constraint: a 2% floor selects k = 5, while a 10% floor selects k = 2."
        )
        break

# 10. Section V-D: Replace "storage or rounding artifact"
for p in doc.paragraphs:
    if "storage or rounding artifact" in p.text:
        p.text = p.text.replace("storage or rounding artifact", "storage or rounding anomaly")
        break

# 11. Section V-H: Stability results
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

# 12. Update Table XI (Table 16 in doc.tables: Claim-Evidence Map)
tbl16 = doc.tables[16]
tbl16.cell(2, 2).text = "Tested; 2% selects k=5, 10% selects k=2; k=8 reaches sil 1.0000"
tbl16.cell(6, 2).text = "Tested; 80% medoid (0.6198), direct (0.6170), mean-dist (0.6412) agree; 100% medoid gives 0.6101"
tbl16.cell(9, 0).text = "Robustness to algorithms, floors, weights, and subsamples"
tbl16.cell(9, 1).text = "Robustness audit (outputs/turkey_robustness/)"
tbl16.cell(9, 2).text = "Tested; PAM finds sil 0.8583; direct refits 0/100 match; floor dictates k"

# 13. Section IX: Robustness Audit Findings
# Find "IX. Proposed Robustness Protocol (Not Run)" or "IX. Robustness Audit"
ix_found = False
for idx, p in enumerate(doc.paragraphs):
    if "IX." in p.text and ("Proposed Robustness" in p.text or "Robustness Audit" in p.text):
        p.text = "IX. Robustness Audit Findings"
        doc.paragraphs[idx+1].text = (
            "The six robustness checks proposed in the original study were fully executed under fixed random seed 20261106. "
            "All numbers are verified from outputs/turkey_robustness/ and confirm critical boundaries on the headline clustering."
        )
        doc.paragraphs[idx+2].text = (
            "Alternative clustering algorithms: Partitioning Around Medoids (PAM / k-medoids) with Hamming distance at k = 4 achieves a silhouette of 0.8583 "
            "(+0.1100 higher than average linkage) with a minimum group share of 15.85% (245 people), easily clearing the 5% floor. "
            "The adjusted Rand index between PAM and average linkage is 0.7856. "
            "Complete linkage selects k = 3 (silhouette 0.6693); at k = 4, its smallest cluster has 75 people (4.85%), failing the 5% floor. "
            "Thus, average linkage is not uniquely optimal, and medoid-based clustering yields superior silhouette compactness."
        )
        doc.paragraphs[idx+3].text = (
            "Full partition enumeration: Evaluating all 1,701 possible 4-group partitions of the eight sequences shows that 557 partitions satisfy the 5% size floor. "
            "Average linkage ranks 48th among the 557 eligible partitions (best eligible silhouette is 0.8583, achieved by PAM). "
            "Furthermore, varying the weight w of the third administrative point changes the grouping: w = 0 (survey only) selects k = 4 (silhouette 1.0000, ARI 0.7254); "
            "w = 0.5 selects k = 5 (silhouette 0.7816, ARI 0.9322); and w = 2.0 (administrative priority) collapses the solution to k = 2 (silhouette 0.6402, ARI 0.3842)."
        )
        doc.paragraphs[idx+4].text = (
            "Benchmark null reference models: In 1,000 simulations under Null 1 (independent Bernoulli coordinates matching empirical marginal means), mean silhouette is 0.6499 (SD 0.0741), "
            "placing the observed 0.7483 at the 96.30th percentile (pseudo p = 0.0370). "
            "Under Null 2 (preserving joint empirical distribution of s1 and s2 paired independently with s3), mean silhouette is 0.6787 (SD 0.0836), "
            "placing observed silhouette at the 93.49th percentile (pseudo p = 0.0651, selecting k = 4 in 60.5% of draws). "
            "Observed clustering moderately exceeds independent noise but remains close to bivariate survey pairing."
        )
        doc.paragraphs[idx+5].text = (
            "Outcome association and retained structure: For independent training outcomes, the four pathways explain virtually no variance: "
            "eta-squared is 0.0062 for course completion and 0.0054 for certificate receipt (both < 1%), retaining about 65% of the variance explained by the eight raw sequences. "
            "This near-zero association indicates that post-training work sequences cannot be predicted from course completion or certification. "
            "In contrast, for administrative formal employment measures that overlap temporally with sequence point 3, the pathways retain 85.59% to 97.23% of eight-sequence variance "
            "(eta-squared 0.1934 for January 2012 formal entry, 0.2018 for ever formal post-course, and 0.1015 for first job exit by November 2013, ranking 13th of 557)."
        )
        ix_found = True
        break
print(f"Section IX updated: {ix_found}")

# 14. Section XI: Limitations
for p in doc.paragraphs:
    if "Robustness boundaries:" in p.text or "Unrun checks." in p.text:
        p.text = (
            "Robustness boundaries: The six completed robustness checks confirm that selecting k = 4 is governed directly by the 5% size floor; "
            "silhouette rises to 1.0000 at k = 8; PAM achieves a higher silhouette (0.8583); direct subsample stability is knife-edge sensitive (0/100 matches at 80%); "
            "and pathways exhibit near-zero association with independent course completion and certification."
        )
        break

# 15. Section XII: Conclusion
for idx, p in enumerate(doc.paragraphs):
    if "Answering the research questions in turn:" in p.text:
        p.text = (
            "Answering the research questions in turn: (RQ1) Attendees fall into eight empirical sequences, dominated by continuous non-work (0,0,0) (37.45%) "
            "and rapid formal entry (0,1,1) (24.26%), which average linkage groups into four pathways holding 40.30%, 15.85%, 38.16% and 5.69% of attendees. "
            "(RQ2) While k = 4 is selected under a 5% size floor (silhouette 0.7483), silhouette increases monotonically up to 1.0000 at k = 8, and direct subsample stability is knife-edge sensitive (0/100 full matches at 80%). "
            "(RQ3) The pathways capture 86% to 97% of sequence variation on overlapping administrative records but show near-zero association with independent course completion or certification. "
            "(RQ4) Survey attrition bounds place post-course work between 41.84% and 46.46%."
        )
        doc.paragraphs[idx+1].text = (
            "The primary scientific value lies in documenting the empirical three-point work sequences of trainees across survey and administrative registers, "
            "which are the more reliable description than treating the 4-pathway partition as an isolated ground truth. High silhouettes on discrete sequences must be interpreted with extreme caution, "
            "as they inherently reward finer splits and reflect design-choice floors rather than natural clustering boundaries."
        )
        doc.paragraphs[idx+2].text = (
            "Future vocational tracking systems should record multiple synchronized observation points and explicitly log follow-up contact status, "
            "enabling non-parametric sensitivity bounds as a routine administrative metric."
        )
        break

# 16. Clean all paragraphs and table cells
for p in doc.paragraphs:
    # Only clean text if it does not have drawing
    if not p._p.xpath('.//w:drawing'):
        p.text = clean_text(p.text)

for tbl in doc.tables:
    for row in tbl.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.text = clean_text(p.text)

# Apply gentle paragraph spacing to maintain exactly 10 pages without breaking drawings
for p in doc.paragraphs[1:]:
    if not p._p.xpath('.//w:drawing'):
        p.paragraph_format.space_after = Pt(1.8)
        p.paragraph_format.line_spacing = 1.01

doc.save(str(dst_docx))
print(f"Saved clean, safe v2 docx to {dst_docx}")
