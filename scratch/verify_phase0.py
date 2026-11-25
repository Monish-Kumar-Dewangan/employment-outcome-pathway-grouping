import subprocess
import pandas as pd
import numpy as np
from sklearn.metrics import silhouette_score
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import pdist

# 1. Check VIVA_GUIDE.md in git
out = subprocess.check_output(['git', 'show', 'b033951:VIVA_GUIDE.md'], text=True, encoding='utf-8', errors='ignore')
lines = out.splitlines()
print(f"VIVA_GUIDE.md in b033951: {len(lines)} lines. First line: {lines[0] if lines else ''}")

# 2. Recompute 0.4 from raw .dta without importing src.turkey_pipeline
dta_path = 'data/raw/TurkeyPublicUseData.dta'
df = pd.read_stata(dta_path, convert_categoricals=False)
print(f"Raw shape: {df.shape}")

# Baseline interviews: b_int_status == 1
b_int = df[df['b_int_status'] == 1]
print(f"Baseline interviews: {len(b_int)}")
b_work = (b_int['b_emp_status'] == 1).sum()
b_not_work = (b_int['b_emp_status'] == 0).sum()
print(f"Pre-course work: working={b_work}, not={b_not_work}")

# Baseline attendees: course_attend == 1
attendees = df[df['course_attend'] == 1]
print(f"Baseline attendees: {len(attendees)}")

# With usable follow-up
f_usable = attendees[attendees['f_resp_status'] == 1]
print(f"With usable follow-up (f_resp_status == 1): {len(f_usable)}")

# Look for complete 3-point sequence columns
# Check columns
cols = [c for c in df.columns if 'emp' in c or 'admin' in c or 'work' in c]
print("Matching columns:", [c for c in cols if 'aug' in c or '13' in c or 'f_' in c or 'b_' in c])

# In Turkey study, the 3 points are:
# s1 = b_emp_status
# s2 = f_emp_status
# s3 = formal employment August 2013: let's identify column name
for c in df.columns:
    if '2013' in c or 'aug' in c.lower() or 'admin' in c.lower() or 'sgk' in c.lower():
        print("Candidate point 3:", c)
