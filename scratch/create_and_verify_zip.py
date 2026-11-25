import os
import sys
import pathlib
import zipfile
import zlib
import re

# 1. Resolve project folder and verify existence
userprofile = os.environ.get('USERPROFILE')
project_folder_name = "Employment_Outcome_Pathway_Grouping_After_Skilling"

doc_candidates = [
    pathlib.Path(userprofile) / 'OneDrive' / 'Documents' / project_folder_name,
    pathlib.Path(userprofile) / 'Documents' / project_folder_name,
    pathlib.Path.cwd().resolve()
]

source_dir = None
for cand in doc_candidates:
    if cand.exists() and cand.is_dir() and cand.name == project_folder_name:
        source_dir = cand.resolve()
        break

if not source_dir:
    source_dir = pathlib.Path.cwd().resolve()

print(f"Confirmed Source Directory: {source_dir}")
assert source_dir.exists(), f"Source directory does not exist: {source_dir}"

# 2. Resolve Downloads directory
downloads_dir = pathlib.Path(userprofile) / 'Downloads'
print(f"Confirmed Downloads Directory: {downloads_dir}")
assert downloads_dir.exists(), f"Downloads directory does not exist: {downloads_dir}"

# 3. Determine target ZIP path (with number suffix if needed to prevent overwrite)
base_zip_name = f"{project_folder_name}_Project_Context"
target_zip = downloads_dir / f"{base_zip_name}.zip"
counter = 1
while target_zip.exists():
    target_zip = downloads_dir / f"{base_zip_name}_{counter}.zip"
    counter += 1

print(f"Target ZIP file path: {target_zip}")

# 4. Scan files, apply exclusions and secret checks
excluded_dir_names = {'.venv', '__pycache__'}

secret_patterns = [
    re.compile(r'^\.env(\..+)?$', re.IGNORECASE),
    re.compile(r'.*\.(pem|key|pfx|p12)$', re.IGNORECASE),
    re.compile(r'^id_(rsa|dsa|ecdsa|ed25519)$', re.IGNORECASE),
    re.compile(r'.*credential.*', re.IGNORECASE),
    re.compile(r'.*secret.*', re.IGNORECASE),
]

files_to_zip = []
excluded_entries = []
secrets_found = []
skipped_or_failed = []

for root, dirs, files in os.walk(source_dir):
    rel_root = pathlib.Path(root).relative_to(source_dir)
    
    # Check if parent is in excluded dirs
    if any(p in excluded_dir_names for p in rel_root.parts):
        for f in files:
            excluded_entries.append((rel_root / f, "Excluded directory (.venv or __pycache__)"))
        continue
    
    # Prune excluded directories from traversal
    pruned = [d for d in dirs if d in excluded_dir_names]
    for d in pruned:
        excluded_entries.append((rel_root / d, "Excluded directory (.venv or __pycache__)"))
    dirs[:] = [d for d in dirs if d not in excluded_dir_names]
    
    for f in files:
        rel_file = rel_root / f if rel_root != pathlib.Path('.') else pathlib.Path(f)
        full_path = source_dir / rel_file
        
        # Check for secrets
        if any(pat.match(f) for pat in secret_patterns):
            # Check if it's just an example/template
            if not f.endswith('.example') and not f.endswith('.sample'):
                secrets_found.append(rel_file)
                continue
        
        files_to_zip.append(rel_file)

print(f"\nFiles identified to archive: {len(files_to_zip)}")
print(f"Excluded directory entries (.venv, __pycache__): {len(excluded_entries)}")
print(f"Secrets detected and excluded: {len(secrets_found)}")
for s in secrets_found:
    print(f"  Secret excluded: {s}")

total_uncompressed_bytes = sum((source_dir / f).stat().st_size for f in files_to_zip)
print(f"Total uncompressed source size: {total_uncompressed_bytes:,} bytes ({total_uncompressed_bytes / (1024*1024):.2f} MB)")

# 5. Create ZIP Archive
print(f"\nWriting archive to: {target_zip} ...")
with zipfile.ZipFile(target_zip, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for rel_file in files_to_zip:
        abs_path = source_dir / rel_file
        try:
            arcname = rel_file.as_posix()
            zf.write(abs_path, arcname=arcname)
        except Exception as e:
            skipped_or_failed.append((rel_file, str(e)))
            print(f"FAILED to add file {rel_file}: {e}")

zip_size_bytes = target_zip.stat().st_size
print(f"Archive written successfully. Size: {zip_size_bytes:,} bytes ({zip_size_bytes / (1024*1024):.2f} MB)")

# 6. Comprehensive Verification
print("\n--- Performing Verification ---")
verification_passed = True

# A. Open archive and run internal CRC testzip
try:
    with zipfile.ZipFile(target_zip, 'r') as zf:
        corrupted = zf.testzip()
        if corrupted is not None:
            print(f"VERIFICATION FAILED: Corrupted archive member: {corrupted}")
            verification_passed = False
        else:
            print("Archive integrity (CRC check via testzip): PASSED")
            
        # B. Verify file list and relative paths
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
            print(f"File list parity: PASSED (all {len(expected_namelist)} expected relative paths are present)")
            
        if extra_in_zip:
            print(f"WARNING: {len(extra_in_zip)} unexpected files in ZIP:")
            for e in list(extra_in_zip)[:10]:
                print(f"  Extra: {e}")
            verification_passed = False
        else:
            print("Unexpected files check: PASSED (0 extra files)")
            
        # C. Verify file contents: compare size and CRC32 of source against ZipInfo
        content_mismatches = []
        for info in zf.infolist():
            rel_path = pathlib.Path(info.filename)
            source_file = source_dir / rel_path
            
            if not source_file.exists():
                content_mismatches.append((info.filename, "Source file does not exist"))
                continue
                
            src_stat = source_file.stat()
            if src_stat.st_size != info.file_size:
                content_mismatches.append((info.filename, f"Size mismatch: src={src_stat.st_size}, zip={info.file_size}"))
                continue
                
            # Check CRC32
            with open(source_file, 'rb') as sf:
                src_crc = zlib.crc32(sf.read())
            if src_crc != info.CRC:
                content_mismatches.append((info.filename, f"CRC mismatch: src={src_crc}, zip={info.CRC}"))
                
        if content_mismatches:
            print(f"VERIFICATION FAILED: {len(content_mismatches)} content mismatches found:")
            for cm in content_mismatches[:10]:
                print(f"  {cm[0]}: {cm[1]}")
            verification_passed = False
        else:
            print(f"Content byte-level CRC32 match: PASSED (all {len(zf.infolist())} files match source byte-for-byte)")

except Exception as ex:
    print(f"VERIFICATION FAILED with exception: {ex}")
    verification_passed = False

print(f"\nOverall Verification Status: {'SUCCESS (PASSED)' if verification_passed else 'FAILED'}")

# 7. Summary
print("\n=== FINAL SUMMARY ===")
print(f"ZIP Path: {target_zip}")
print(f"ZIP Size: {zip_size_bytes:,} bytes ({zip_size_bytes / (1024*1024):.2f} MB)")
print(f"Total Files Archived: {len(files_to_zip)}")
print(f"Skipped / Failed Files: {len(skipped_or_failed)}")
print(f"Secrets Detected: {len(secrets_found)}")
print(f"Verification: {'PASSED' if verification_passed else 'FAILED'}")
