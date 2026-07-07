import os
import sys
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

# Read and print the sheet names of the Excel file
excel_path = r"D:\Cussor\TailieuTT\results\sync_result_20260611_153838.xlsx"
if os.path.exists(excel_path):
    print("Reading Excel file...")
    xl = pd.ExcelFile(excel_path)
    print("Sheets:", xl.sheet_names)
    for sheet in xl.sheet_names:
        df = xl.parse(sheet)
        print(f"Sheet {sheet} shape: {df.shape}")
        print("Columns:", list(df.columns))
        print(df.head(2))
else:
    print("Excel file not found!")
