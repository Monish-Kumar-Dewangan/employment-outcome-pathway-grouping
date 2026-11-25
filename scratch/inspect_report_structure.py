import docx

doc = docx.Document('Submission/G24_Project_Report.docx')
print(f"Total paragraphs: {len(doc.paragraphs)}, tables: {len(doc.tables)}, sections: {len(doc.sections)}")

for i, p in enumerate(doc.paragraphs):
    txt = p.text.strip()
    if p.style.name.startswith("Heading") or (p.runs and p.runs[0].bold and len(txt) < 80 and not txt.startswith("Table")):
        print(f"P{i} [{p.style.name}]: {txt[:70]}")
