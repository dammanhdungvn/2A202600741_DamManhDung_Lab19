import os
import glob

files = glob.glob("dataset/doc_*.txt")
files.sort(key=lambda x: int(os.path.basename(x).split("_")[1].split(".")[0]))

binary_files = []
clean_files = []

for file_path in files:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    
    # Check if there are indicators of PDF syntax like 'endstream' or 'endobj'
    if "endstream" in content or "endobj" in content or "obj" in content and "stream" in content:
        binary_files.append(file_path)
    else:
        clean_files.append(file_path)

print(f"Total files: {len(files)}")
print(f"Clean files ({len(clean_files)}): {clean_files}")
print(f"Binary files ({len(binary_files)}): {binary_files}")
