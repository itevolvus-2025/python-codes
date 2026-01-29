
import csv

def verify_fix():
    csv_path = r"c:\Evolvus\python-programs\Output csv\AU2023354015A1.csv"
    
    # The record was around index 151 in JSON.
    # We search for the sequence 'CUGCUGAGA' in the CSV to see how it looks now.
    
    print(f"Checking {csv_path} for corrected value...")
    
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            # Convert row to string to search easily
            row_str = str(row)
            if "CUGCUGAGA" in row_str:
                # We expect the suffix to be Latin AAA... not Cyrillic
                print(f"Found match at row {i+1}:")
                # Find the specific cell with the sequence
                for cell in row:
                    if "CUGCUGAGA" in cell:
                        print(f"  Value: {repr(cell)}")
                        # Print hex to prove it's Latin (0041 etc) not 0410
                        hex_str = ' '.join([f"U+{ord(c):04X}" for c in cell])
                        print(f"  Hex: {hex_str}")

if __name__ == "__main__":
    import sys
    with open('verify_fix_result.txt', 'w', encoding='utf-8') as f:
        sys.stdout = f
        verify_fix()
