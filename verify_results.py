import pandas as pd
import os

def check_results():
    path = 'Matched_Unmatched_Results.xlsx'
    if not os.path.exists(path):
        print("Output file not found.")
        return

    try:
        xl = pd.ExcelFile(path)
        print("Sheets:", xl.sheet_names)
        for sheet in xl.sheet_names:
            df = pd.read_excel(path, sheet_name=sheet)
            print(f"Sheet '{sheet}': {len(df)} rows")
            if not df.empty and 'Info' not in df.columns:
                 print(f"Sample data from {sheet}:")
                 print(df.head(2))
    except Exception as e:
        print(f"Error reading result: {e}")

if __name__ == "__main__":
    check_results()
