import docx

doc = docx.Document('Submission/G24_Research_Paper_v2.docx')
drawings_found = []
for i, p in enumerate(doc.paragraphs):
    d = p._p.xpath('.//w:drawing')
    if d:
        caption = doc.paragraphs[i+1].text[:50] if i+1 < len(doc.paragraphs) else ''
        drawings_found.append((i, len(d), caption))

print(f"Total paragraphs with drawings: {len(drawings_found)}")
for item in drawings_found:
    print(f"P{item[0]}: {item[1]} drawings, next: '{item[2]}'")
