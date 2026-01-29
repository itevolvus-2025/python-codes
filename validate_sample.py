import pandas as pd
import re

def validate_user_scenario():
    # User provided sample string from Family column
    sample_family_cell = "JP2024528701A; MX2024000863A; TW202325312A; IL309905A; EP4373933A1; KR20240037293A; AU2022316139A1; CA3226878A1; US20240344066A1; CL2024000057A1; CO2024001510A2; US20240254491A1"
    
    print(f"--- Verification of Logic (Lower Case + No Spaces) ---")
    
    def normalize(s):
        return re.sub(r'\s+', '', str(s).lower())

    # Simulate the splitting logic used in the main script
    parts = sample_family_cell.split(';')
    
    cleaned_parts = [normalize(p) for p in parts]
    
    print(f"Sample Client Family Values (Normalized):")
    print(cleaned_parts)
    
    print(f"\n--- Checking overlap with Evolvus List ---")
    try:
        df_e = pd.read_excel('Evolvus list.xlsx')
        evolvus_patents = set(normalize(x) for x in df_e.iloc[:, 0].dropna())
        
        print(f"Loaded {len(evolvus_patents)} patents from Evolvus list.")
        print(f"Sample Evolvus Values (Normalized): {list(evolvus_patents)[:3]}")
        
        matches = []
        for p in cleaned_parts:
            if p in evolvus_patents:
                matches.append(p)
                print(f"  [!] MATCH FOUND: '{p}' exists in Evolvus list!")
                
        if not matches:
            print(f"\nRESULT: 0 matches found for this specific family cell.")
            
    except Exception as e:
        print(f"Error reading Evolvus list: {e}")

if __name__ == "__main__":
    validate_user_scenario()
