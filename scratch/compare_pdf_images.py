import fitz

doc_orig = fitz.open('Submission/G24_Research_Paper.pdf')
doc_v2 = fitz.open('Submission/G24_Research_Paper_v2.pdf')

print("Original PDF images count per page:")
for i, page in enumerate(doc_orig):
    imgs = page.get_images()
    print(f"Page {i+1}: {len(imgs)} images")

print("\nV2 PDF images count per page:")
for i, page in enumerate(doc_v2):
    imgs = page.get_images()
    print(f"Page {i+1}: {len(imgs)} images")
