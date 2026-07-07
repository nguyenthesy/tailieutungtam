import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

# Search for any pre-saved text or CSV results in the workspace D:\Cussor\TailieuTT
# The user might have already run some OCR or conversion script, or has files in this folder.
for root, dirs, files in os.walk(r"D:\Cussor\TailieuTT"):
    # Avoid scanning too many subdirs
    if ".git" in root or ".gemini" in root:
        continue
    for f in files:
        if f.endswith((".csv", ".txt", ".xlsx", ".json")):
            print(os.path.join(root, f))
