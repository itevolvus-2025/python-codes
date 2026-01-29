import pandas as pd
import re

# 1. Define the Exact Normalization Function used in the main script
def normalize(s):
    # This function is identical to the one in compare_patents.py
    if pd.isna(s): 
        return ""
    return re.sub(r'[^a-z0-9]', '', str(s).lower())

def verify_normalization():
    print("--- Normalization Verification ---")
    
    # Simulating data
    evolvus_raw = "WO 2024 169908 A1"
    client_raw = "WO-2024-169908-A1" # Same patent, different format
    
    # Apply Normalization
    evolvus_norm = normalize(evolvus_raw)
    client_norm = normalize(client_raw)
    
    print(f"Evolvus Raw: '{evolvus_raw}'")
    print(f"   -> Normalized: '{evolvus_norm}'")
    
    print(f"Client Raw:  '{client_raw}'")
    print(f"   -> Normalized: '{client_norm}'")
    
    # Comparison
    match = (evolvus_norm == client_norm)
    print(f"Match Result: {match}")
    
    print("\n--- Code Inspection ---")
    print("Reading compare_patents.py to verify normalization logic...")
    try:
        with open('compare_patents.py', 'r') as f:
            for line in f:
                if 'def normalize' in line:
                    print(line.strip())
                if 'return' in line and 'lower' in line:
                    print(line.strip())
                    break
    except:
        pass

if __name__ == "__main__":
    verify_normalization()
