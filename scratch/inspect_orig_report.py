import fitz

doc = fitz.open('Submission/G24_Project_Report.pdf')
print(f"Total pages in G24_Project_Report.pdf: {len(doc)}")
for i in range(min(5, len(doc))):
    txt = doc[i].get_text().strip()
    first_line = txt.split('\n')[0] if txt else 'EMPTY'
    print(f"Page {i+1}: {first_line[:80]}")

print("...")
for i in range(max(0, len(doc)-3), len(doc)):
    txt = doc[i].get_text().strip()
    first_line = txt.split('\n')[0] if txt else 'EMPTY'
    print(f"Page {i+1}: {first_line[:80]}")
