import docx

doc = docx.Document('Submission/G24_Project_Report.docx')
for i, t in enumerate(doc.tables):
    rows = len(t.rows)
    cols = len(t.columns)
    first_text = t.cell(0, 0).text.strip().replace('\n', ' ')[:40] if rows > 0 and cols > 0 else 'EMPTY'
    print(f"Report Table {i}: {rows}x{cols}, first: '{first_text}'")
