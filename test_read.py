import os
import sys
import glob

sys.stdout.reconfigure(encoding='utf-8')

# Search for tesseract.exe recursively in common areas or check path
import subprocess
try:
    result = subprocess.run(["where", "tesseract"], capture_output=True, text=True)
    if result.returncode == 0:
        print("where tesseract:", result.stdout.strip())
    else:
        print("where tesseract returned exit code:", result.returncode)
except Exception as e:
    print("Error running where:", e)
