
import csv
import os
import glob
import re

def check_garbage_values():
    output_dir = r"c:\Evolvus\python-programs\Output csv"
    csv_files = glob.glob(os.path.join(output_dir, "*.csv"))
    
    print(f"Checking {len(csv_files)} CSV files in {output_dir}...")
    
    # Patterns for potential garbage
    # 1. Mojibake: UTF-8 interpreted as Latin-1 often produces sequences starting with Ã (U+00C3), Â (U+00C2), â (U+00E2)
    mojibake_pattern = re.compile(r'[ÂÃâ](?=[€‚ƒ„…†‡ˆ‰Š‹ŒŽ‘’“”•–—˜™š›œžŸ¡¢£¤¥¦§¨©ª«¬®¯°±²³´µ¶·¸¹º»¼½¾¿])')
    
    # 2. Literal 'None' or 'null' which shouldn't be there usually
    none_pattern = re.compile(r'^None$|^null$', re.IGNORECASE)
    
    # 3. weird symbols checking (replacement char)
    replacement_char = '\ufffd'
    
    issues_found = 0
    none_count = 0
    
    for file_path in csv_files:
        filename = os.path.basename(file_path)
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                header1 = next(reader, [])
                header2 = next(reader, [])
                header3 = next(reader, [])
                
                row_num = 3
                for row in reader:
                    row_num += 1
                    for col_idx, cell in enumerate(row):
                        context = f"File: {filename}, Row: {row_num}, Col: {col_idx}"
                        
                        # Check Mojibake
                        if mojibake_pattern.search(cell):
                            print(f"[MOJIBAKE] {context}: {cell}")
                            issues_found += 1
                            
                        # Check Replacement Char
                        if replacement_char in cell:
                            print(f"[REPLACEMENT] {context}: Contains ")
                            issues_found += 1
                            
                        # Check Literal None
                        if none_pattern.match(cell):
                           none_count += 1
                           if none_count <= 5: # Print first few
                               print(f"[LITERAL NONE] {context}: {cell}")

                        # Check for Cyrillic A and C (and others)
                        if '\u0410' in cell or '\u0421' in cell:
                             print(f"[CYRILLIC FOUND] {context}: {cell}")
                             issues_found += 1


        except Exception as e:
            print(f"Error reading {filename}: {e}")
            
    print(f"\nScan complete.")
    print(f"Total Mojibake/Encoding issues: {issues_found}")
    print(f"Total 'None' values found: {none_count}")

if __name__ == "__main__":
    check_garbage_values()
