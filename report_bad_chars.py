
import json
import glob
import os

def report_bad_chars_locations():
    input_dir = r"c:\Evolvus\python-programs\Corrected JSON from CM tool-ready for delivery"
    json_files = glob.glob(os.path.join(input_dir, "*.json"))
    
    # Bad characters (Cyrillic lookalikes)
    bad_chars = {
        '\u0410': 'Cyrillic Capital A',
        '\u0430': 'Cyrillic Small a',
        '\u0421': 'Cyrillic Capital Es',
        '\u0441': 'Cyrillic Small s',
        '\u0412': 'Cyrillic Capital Ve',
        '\u0415': 'Cyrillic Capital Ie',
        '\u041d': 'Cyrillic Capital En',
        '\u041a': 'Cyrillic Capital Ka',
        '\u041c': 'Cyrillic Capital Em',
        '\u041e': 'Cyrillic Capital O',
        '\u0420': 'Cyrillic Capital Er',
        '\u0422': 'Cyrillic Capital Te',
        '\u0425': 'Cyrillic Capital Ha',
        '\u0423': 'Cyrillic Capital U'
    }
    
    print("Scanning for Cyrillic characters mapping to CSV rows/columns...")
    print("-" * 60)
    
    for json_path in json_files:
        filename = os.path.basename(json_path)
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            if isinstance(data, dict):
                data = [data]
                
            # CSV Data starts at row 4 (Header is rows 1-3)
            current_csv_row = 4 
            
            file_has_issues = False
            
            for record_idx, record in enumerate(data):
                details = record.get('recordDetails', {})
                drug = details.get('Drug', {})
                drug_attrs = drug.get('drugAttribute', [])
                
                sense_list = [d for d in drug_attrs if d.get('moiety') == 'Sense strand']
                antisense_list = [d for d in drug_attrs if d.get('moiety') == 'Antisense strand']
                
                max_rows = max(len(sense_list), len(antisense_list))
                if max_rows == 0:
                    max_rows = 1
                
                # Simulate the loop that generates rows
                for i in range(max_rows):
                    s_item = sense_list[i] if i < len(sense_list) else {}
                    as_item = antisense_list[i] if i < len(antisense_list) else {}
                    
                    # Define the columns we want to check (Focusing on ones likely to have sequence data or text)
                    # Mapping based on convert_au_json_to_csv.py structure
                    columns_to_check = [
                        (7, 'Sequence_1', s_item.get('sequence')),
                        (8, 'FASTA_1', s_item.get('fasta')),
                        (14, 'Sequence_2', as_item.get('sequence')),
                        (15, 'FASTA_2', as_item.get('fasta')),
                        # We can check others, but these are the culprits identified
                    ]
                    
                    for col_idx, col_name, val in columns_to_check:
                        if val and isinstance(val, str):
                            found_bad = [c for c in val if c in bad_chars]
                            if found_bad:
                                unique_bad = set(found_bad)
                                bad_desc = ", ".join([f"{c} (U+{ord(c):04X})" for c in unique_bad])
                                print(f"File: {filename}")
                                print(f"  CSV Row: {current_csv_row}")
                                print(f"  Column: {col_name} (Index {col_idx})") # 0-indexed column index
                                print(f"  Record Index (JSON): {record_idx}")
                                print(f"  Value: {val}")
                                print(f"  Issue: Contains {bad_desc}")
                                print("-" * 40)
                                file_has_issues = True
                    
                    current_csv_row += 1
                    
        except Exception as e:
            print(f"Error processing {filename}: {e}")

if __name__ == "__main__":
    import sys
    with open('bad_chars_report_utf8.txt', 'w', encoding='utf-8') as f:
        sys.stdout = f
        report_bad_chars_locations()
