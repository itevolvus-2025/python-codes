
import pandas as pd
import openpyxl

file_path = r'c:\Evolvus\python-programs\RNA curation Template_Final.xlsx'

try:
    df = pd.read_excel(file_path, header=None)
    
    with open('header_rows.txt', 'w') as f:
        f.write(df.iloc[0:4].to_string())
    print("Rows written to header_rows.txt")
except Exception as e:
    print(f"Error reading excel: {e}")
