import docx

doc = docx.Document('Submission/G24_Project_Report.docx')
with open(r'C:\Users\monis\.gemini\antigravity\brain\ff5a0160-f418-459a-a102-05c745d74345\scratch\report_text.txt', 'w', encoding='utf-8') as f:
    for i, p in enumerate(doc.paragraphs):
        f.write(f"[{i:03d}] {p.text.strip()}\n")

print(f"Dumped {len(doc.paragraphs)} report paragraphs to report_text.txt")
