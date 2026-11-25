import os
import sys
import pathlib
import zipfile
import re

# 1. Resolve source directory
userprofile = os.environ.get('USERPROFILE')
doc_onedrive = pathlib.Path(userprofile) / 'OneDrive' / 'Documents' / 'Employment_Outcome_Pathway_Grouping_After_Skilling'
doc_normal = pathlib.Path(userprofile) / 'Documents' / 'Employment_Outcome_Pathway_Grouping_After_Skilling'

if doc_onedrive.exists():
    source_dir = doc_onedrive.resolve()
elif doc_normal.exists():
    source_dir = doc_normal.resolve()
else:
    source_dir = pathlib.Path.cwd().resolve()

print(f"Source Directory: {source_dir}")
assert source_dir.exists(), f"Source directory does not exist: {source_dir}"

# 2. Resolve Downloads directory
downloads_dir = pathlib.Path(userprofile) / 'Downloads'
print(f"Downloads Directory: {downloads_dir}")
assert downloads_dir.exists(), f"Downloads directory does not exist: {downloads_dir}"

# 3. Determine target ZIP path (with number suffix if already exists)
base_name = "Employment_Outcome_Pathway_Grouping_After_Skilling_Project_Context"
zip_path = downloads_dir / f"{base_name}.zip"
counter = 1
while zip_path.exists():
    zip_path = downloads_dir / f"{base_name}_{counter}.zip"
    counter += 1

print(f"Target ZIP Path: {zip_path}")

# 4. Scan files and apply exclusions & secret detection
excluded_dir_names = {'.venv', '__pycache__'}

secret_patterns = [
    re.compile(r'^\.env(\..+)?$', re.IGNORECASE),
    re.compile(r'.*\.(pem|key|pfx|p12)$', re.IGNORECASE),
    re.compile(r'^id_(rsa|dsa|ecdsa|ed25519)$', re.IGNORECASE),
    re.compile(r'.*credential.*', re.IGNORECASE),
    re.compile(r'.*secret.*', re.IGNORECASE),
]

files_to_zip = []
excluded_files = []
secrets_found = []
skipped_or_failed = []

for root, dirs, files in os.walk(source_dir):
    rel_root = pathlib.Path(root).relative_to(source_dir)
    
    # Check if any part is in excluded directories
    if any(part in excluded_dir_names for part in rel_root.parts):
        for f in files:
            excluded_files.append((rel_root / f, "Excluded directory rule (.venv or __pycache__)"))
        continue
    
    # Prune excluded directories from walking deeper, and record them
    pruned = [d for d in dirs if d in excluded_dir_names]
    for d in pruned:
        excluded_files.append((rel_root / d, "Excluded directory rule (.venv or __pycache__)"))
    dirs[:] = [d for d in dirs if d not in excluded_dir_names]
    
    for f in files:
        rel_file = rel_root / f if rel_root != pathlib.Path('.') else pathlib.Path(f)
        full_path = source_dir / rel_file
        
        # Check secret patterns
        if any(pat.match(f) for pat in secret_patterns):
            secrets_found.append(rel_file)
            continue
            
        files_to_zip.append(rel_file)

print(f"\nFiles found to archive: {len(files_to_zip)}")
print(f"Excluded entries (.venv, __pycache__): {len(excluded_files)}")
print(f"Secrets detected & excluded: {len(secrets_found)}")
for s in secrets_found:
    print(f"  Secret excluded: {s}")

total_uncompressed_bytes = sum((source_dir / rel_file).stat().st_size for rel_file in files_to_zip)
print(f"Total uncompressed size: {total_uncompressed_bytes:,} bytes ({total_uncompressed_bytes / (1024*1024):.2f} MB)")

# 5. Build ZIP Archive
print(f"\nCreating ZIP archive at: {zip_path} ...")
with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for rel_file in files_to_zip:
        abs_path = source_dir / rel_file
        try:
            # Store with forward slashes for cross-platform archive compatibility
            arcname = rel_file.as_posix()
            zf.write(abs_path, arcname=arcname)
        except Exception as e:
            skipped_or_failed.append((rel_file, str(e)))
            print(f"FAILED to add {rel_file}: {e}")

zip_size_bytes = zip_path.stat().st_size
print(f"ZIP created successfully. Size: {zip_size_bytes:,} bytes ({zip_size_bytes / (1024*1024):.2f} MB)")

# 6. Verification
print("\n--- Running Verification ---")
verification_passed = True
try:
    with zipfile.ZipFile(zip_path, 'r') as zf:
        # testzip returns the name of the first corrupted file, or None
        corrupted = zf.testzip()
        if corrupted is not None:
            print(f"VERIFICATION FAILED: Corrupted file in archive: {corrupted}")
            verification_passed = False
        else:
            print("Archive CRC integrity check passed: No corrupted files found.")
            
        zip_namelist = set(zf.namelist())
        expected_namelist = set(rel.as_posix() for rel in files_to_zip)
        
        missing_in_zip = expected_namelist - zip_namelist
        extra_in_zip = zip_namelist - expected_namelist
        
        if missing_in_zip:
            print(f"VERIFICATION FAILED: {len(missing_in_zip)} expected files missing in ZIP:")
            for m in list(missing_in_zip)[:10]:
                print(f"  Missing: {m}")
            verification_passed = False
        else:
            print(f"All {len(expected_namelist)} expected files are present in the archive.")
            
        if extra_in_zip:
            print(f"WARNING: {len(extra_in_zip)} unexpected files found in ZIP:")
            for extra in list(extra_in_zip)[:10]:
                print(f"  Extra: {extra}")
        else:
            print("No extra unexpected files found in the archive.")
            
        print(f"Verification Result: {'PASSED' if verification_passed else 'FAILED'}")

except Exception as e:
    print(f"VERIFICATION FAILED with exception: {e}")
    verification_passed = False

# Summary output
print(f"\n=== SUMMARY ===")
print(f"ZIP Path: {zip_path}")
print(f"ZIP Size: {zip_size_bytes:,} bytes ({zip_size_bytes / (1024*1024):.2f} MB)")
print(f"Total entries in ZIP: {len(files_to_zip)}")
print(f"Skipped / Failed files: {len(skipped_or_failed)}")
print(f"Secrets detected: {len(secrets_found)}")
print(f"Verification: {'PASSED' if verification_passed else 'FAILED'}")
