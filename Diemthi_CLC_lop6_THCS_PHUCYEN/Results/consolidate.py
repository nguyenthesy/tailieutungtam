import os
import glob
import sys
import pandas as pd

# Reconfigure stdout to support UTF-8 on Windows
if sys.version_info >= (3, 7):
    sys.stdout.reconfigure(encoding='utf-8')

def consolidate():
    results_dir = r"D:\Cussor\TailieuTT\Diemthi_CLC_lop6_THCS_PHUCYEN\Results"
    csv_files = glob.glob(os.path.join(results_dir, "anh*.csv"))
    
    all_dfs = []
    for file_path in csv_files:
        print(f"Reading: {file_path}")
        df = pd.read_csv(file_path)
        all_dfs.append(df)
        
    consolidated_df = pd.concat(all_dfs, ignore_index=True)
    
    # Ensure SBD is numeric for proper sorting
    consolidated_df['so_bao_danh'] = consolidated_df['so_bao_danh'].astype(int)
    
    # Check for duplicates
    duplicates = consolidated_df[consolidated_df.duplicated(subset=['so_bao_danh'], keep=False)]
    if not duplicates.empty:
        print("\n--- DUPLICATES DETECTED ---")
        try:
            print(duplicates.sort_values(by='so_bao_danh').to_string())
        except Exception as e:
            # Fallback to simple print if encoding still fails
            for idx, row in duplicates.sort_values(by='so_bao_danh').iterrows():
                print(f"SBD: {row['so_bao_danh']}, Name: {row['ho_ten'].encode('utf-8', errors='ignore').decode('utf-8')}")
        
        # De-duplicate by keeping the first occurrence
        consolidated_df = consolidated_df.drop_duplicates(subset=['so_bao_danh'], keep='first')
        print("Duplicates resolved (kept first).")
        
    # Format floating numbers to standard format (e.g. 6.50)
    score_cols = ['diem_tieng_viet', 'diem_tieng_anh', 'diem_toan', 'tong_diem']
    for col in score_cols:
        consolidated_df[col] = consolidated_df[col].apply(lambda x: f"{float(x):.2f}" if pd.notna(x) and str(x).lower() != 'null' and not pd.isnull(x) else 'null')

    # Format so_bao_danh to 3-digit padded string
    consolidated_df['so_bao_danh'] = consolidated_df['so_bao_danh'].apply(lambda x: f"{x:03d}")
    
    # Sort by so_bao_danh
    consolidated_df = consolidated_df.sort_values(by='so_bao_danh')
    
    # Save consolidated CSV with utf-8-sig to preserve Vietnamese accents in Excel
    output_path = os.path.join(results_dir, "diem_thi_tuyen_sinh_lop_6.csv")
    consolidated_df.to_csv(output_path, index=False, na_rep='null', encoding='utf-8-sig')
    print(f"\nSaved consolidated data to: {output_path}")
    print(f"Total records: {len(consolidated_df)}")

if __name__ == "__main__":
    consolidate()
