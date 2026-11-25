import docx
import zipfile

with zipfile.ZipFile('Submission/G24_Research_Paper.docx') as z:
    media_files = [f for f in z.namelist() if f.startswith('word/media/')]
    print("Media files in G24_Research_Paper.docx:", len(media_files))
    for m in media_files:
        print("  ", m)

with zipfile.ZipFile('Submission/G24_Research_Paper_v2.docx') as z:
    media_files_v2 = [f for f in z.namelist() if f.startswith('word/media/')]
    print("\nMedia files in G24_Research_Paper_v2.docx:", len(media_files_v2))
    for m in media_files_v2:
        print("  ", m)
