import docx

doc = docx.Document('Submission/G24_Research_Paper.docx')
for i, p in enumerate(doc.paragraphs):
    drawings = p._p.xpath('.//w:drawing')
    if drawings:
        caption_p = doc.paragraphs[i+1].text.strip() if i+1 < len(doc.paragraphs) else ""
        print(f"P{i} DRAWING ({len(drawings)}): next P{i+1}='{caption_p[:60]}'")
