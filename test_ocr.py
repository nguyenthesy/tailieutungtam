import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

print("Searching for tesseract.exe on C: and D: drives...")
found_paths = []
# Search in common directories to make it fast
search_dirs = [
    r"C:\Program Files",
    r"C:\Program Files (x86)",
    r"C:\Users\ThaoNT\AppData\Local",
    r"D:\Program Files",
    r"D:\Program Files (x86)",
    r"D:\Cussor"
]

for s_dir in search_dirs:
    if not os.path.exists(s_dir):
        continue
    print(f"Searching in {s_dir}...")
    for root, dirs, files in os.walk(s_dir):
        # limit search depth to avoid hanging forever
        if root.count(os.sep) - s_dir.count(os.sep) > 3:
            dirs.clear() # don't go deeper
            continue
        if "tesseract.exe" in files:
            p = os.path.join(root, "tesseract.exe")
            print("FOUND:", p)
            found_paths.append(p)

print("Done. Found paths:", found_paths)
