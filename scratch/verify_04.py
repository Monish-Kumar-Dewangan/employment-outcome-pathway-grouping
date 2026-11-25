import pandas as pd
import numpy as np
from sklearn.metrics import silhouette_score
from sklearn.cluster import AgglomerativeClustering
from scipy.spatial.distance import cdist

raw = pd.read_stata("data/raw/TurkeyPublicUseData.dta", convert_categoricals=False)

def _stata_date(s):
    return pd.to_datetime(s, errors="coerce")

def _binary(s):
    return s.where(s.isin([0, 1]), pd.NA).astype("Int64")

course_start = _stata_date(raw["MIS_EC7"])
course_end = _stata_date(raw["MIS_EC8"])
b_intdate = _stata_date(raw["BB_intdate"])
f_intdate = _stata_date(raw["FF_intdate"])

b_valid = raw["BB_dInterview"].eq(1) & b_intdate.notna()
f_valid = raw["FF_FILTER"].eq(1) & raw["FF_dmiss"].eq(0) & f_intdate.notna()

b_pre = b_valid & course_start.notna() & (b_intdate < course_start)
f_post = f_valid & course_end.notna() & (f_intdate > course_end)

print(f"Pre-course baseline interviews (b_pre): {b_pre.sum()}")
emp_b = _binary(raw["BB_work4wks1"]).where(b_pre, pd.NA).astype("Int64")
b_work = emp_b.eq(1).sum()
b_not_work = emp_b.eq(0).sum()
print(f"Pre-course baseline work: working={b_work}, not={b_not_work}")

dropout = raw["MIS_EC19"].eq("Yes") | raw["MIS_EC21"].eq("Yes")
attend_days = pd.to_numeric(raw["MIS_course_attend_days"], errors="coerce")
actual_attend = (attend_days.gt(0) | dropout).astype("Int64")
actual_attend.loc[attend_days.isna() & ~dropout] = pd.NA

# Baseline attendees: b_pre & actual_attendance_evidence.eq(1)
baseline_attendees = (b_pre & actual_attend.eq(1)).sum()
print(f"Baseline attendees: {baseline_attendees}")

# Usable follow-up among baseline attendees
usable_f = (b_pre & actual_attend.eq(1) & f_post & raw["FF_work4wks1"].isin([0, 1])).sum()
print(f"With usable follow-up: {usable_f}")

emp_f = _binary(raw["FF_work4wks1"]).where(f_post, pd.NA).astype("Int64")
aug13_valid = course_end.notna() & (course_end < pd.Timestamp("2013-08-01"))
emp_aug13 = _binary(raw["formallyemployedAug2013"]).where(aug13_valid, pd.NA).astype("Int64")

complete_seq = b_pre & actual_attend.eq(1) & emp_b.notna() & emp_f.notna() & emp_aug13.notna()
print(f"Complete sequences: {complete_seq.sum()}")

sub = pd.DataFrame({
    's1': emp_b[complete_seq].astype(int),
    's2': emp_f[complete_seq].astype(int),
    's3': emp_aug13[complete_seq].astype(int)
})

seq_counts = sub.groupby(['s1', 's2', 's3']).size().sort_values(ascending=False)
print("Sequence counts:")
for seq, cnt in seq_counts.items():
    print(f"  {seq}: {cnt}")

x = sub[['s1', 's2', 's3']].to_numpy()
dist = cdist(x, x, metric='hamming')

print("Silhouettes and sizes:")
for k in range(2, 6):
    model = AgglomerativeClustering(n_clusters=k, metric='hamming', linkage='average')
    labels = model.fit_predict(x)
    sil = silhouette_score(dist, labels, metric='precomputed')
    sizes = np.bincount(labels)
    print(f"  k={k}: silhouette={sil:.4f}, sizes={sizes}")
