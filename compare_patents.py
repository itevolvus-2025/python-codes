import pandas as pd
import os
import re

def normalize(s):
    if pd.isna(s): 
        return ""
    # Convert to string, lower case, remove ALL non-alphanumeric characters
    # This removes spaces, dashes, slashes, punctuation, etc.
    return re.sub(r'[^a-z0-9]', '', str(s).lower())

def process_comparison():
    evolvus_path = 'Evolvus list.xlsx'
    client_path = 'Client list.xlsx'
    output_path = 'Matched_Unmatched_Results.xlsx'

    log_file = 'comparison_log.txt'
    
    with open(log_file, 'w', encoding='utf-8') as log:
        def log_msg(msg):
            print(msg)
            log.write(msg + "\n")

        log_msg("--- Starting Detailed Patent Comparison Log ---")

        if not os.path.exists(evolvus_path) or not os.path.exists(client_path):
            log_msg("Error: Input files missing.")
            return

        # 1. Load Files
        try:
            df_e = pd.read_excel(evolvus_path)
            df_c = pd.read_excel(client_path)
            log_msg(f"Loaded {len(df_e)} rows from Evolvus List.")
            log_msg(f"Loaded {len(df_c)} rows from Client List.")
        except Exception as e:
            log_msg(f"Error loading files: {e}")
            return

        # 2. Normalize Headers
        df_c.columns = [str(c).strip().lower() for c in df_c.columns]
        
        # 3. Build Reference Set
        client_patents = set()
        pn_count = 0
        family_count = 0
        
        # Add PN column
        if 'pn' in df_c.columns:
            for val in df_c['pn']:
                norm = normalize(val)
                if norm:
                    client_patents.add(norm)
                    pn_count += 1
        
        # Add Family column
        if 'family' in df_c.columns:
            for val in df_c['family']:
                val_str = str(val) if not pd.isna(val) else ""
                if val_str:
                    # Split by semicolon
                    parts = val_str.split(';')
                    for p in parts:
                        norm = normalize(p)
                        if norm:
                            client_patents.add(norm)
                            family_count += 1
        
        # 4. Compare (Explicit Iteration as requested)
        log_msg(f"\n--- Detailed Comparison: Brute-Force Row-by-Row check ---")
        log_msg(f"Strategy: Taking each Evolvus patent and checking it against EVERY row in the Client list individually.")
        
        e_col_name = df_e.columns[0]
        
        matched_rows = []
        unmatched_rows = []

        total_client_rows = len(df_c)

        for e_idx, e_row in df_e.iterrows():
            raw_e_val = e_row[e_col_name]
            norm_e_val = normalize(raw_e_val)
            
            match_found_in_client = False
            match_details = ""
            
            if not norm_e_val:
                # Empty Evolvus value
                unmatched_rows.append(e_row)
                continue

            # Iterate through EVERY Client row
            for c_idx, c_row in df_c.iterrows():
                # Debug Check for First Row Only
                debug_trace = (e_idx == 0) 
                
                # Check PN column
                if 'pn' in df_c.columns:
                    c_pn_val = c_row['pn']
                    norm_c_pn = normalize(c_pn_val)
                    
                    if debug_trace:
                        log_msg(f"  [TRACE Row {e_idx+1} vs Client {c_idx+2}] Comparing '{norm_e_val}' vs PN '{norm_c_pn}' (Raw: {c_pn_val})")
                        
                    if norm_e_val == norm_c_pn:
                        match_found_in_client = True
                        match_details = f"Matched Client Row {c_idx+2} (Excel Row) Column 'PN': '{c_pn_val}'"
                        break 
                
                # Check Family column
                if 'family' in df_c.columns:
                    c_fam_val = c_row['family']
                    val_str = str(c_fam_val) if not pd.isna(c_fam_val) else ""
                    
                    if val_str:
                        parts = val_str.split(';')
                        for part in parts:
                            norm_part = normalize(part)
                            
                            if debug_trace:
                                log_msg(f"    [TRACE Family] Comparing '{norm_e_val}' vs Family Part '{norm_part}' (Raw: {part})")
                                
                            if norm_e_val == norm_part:
                                match_found_in_client = True
                                match_details = f"Matched Client Row {c_idx+2} (Excel Row) Column 'Family': '{part}' inside '{val_str[:20]}...'"
                                break
                    elif debug_trace:
                         log_msg(f"    [TRACE Family] Client Row {c_idx+2} Family column is empty.")
                         
                    if match_found_in_client:
                        break # Found a match

            if match_found_in_client:
                matched_rows.append(e_row)
                log_msg(f"[MATCH] Evolvus Row {e_idx+2}: '{raw_e_val}' -> {match_details}")
            else:
                unmatched_rows.append(e_row)
                log_msg(f"[NO MATCH] Evolvus Row {e_idx+2}: '{raw_e_val}' (Norm: {norm_e_val}) -> Checked against all {total_client_rows} Client rows. No match.")

        # 5. Output Results
        log_msg(f"\n--- Summary ---")
        log_msg(f"Matched: {len(matched_rows)}")
        log_msg(f"Unmatched: {len(unmatched_rows)}")

        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                empty_df = pd.DataFrame(columns=df_e.columns)
                
                if matched_rows:
                    pd.DataFrame(matched_rows).to_excel(writer, sheet_name='Matched', index=False)
                else:
                    empty_df.to_excel(writer, sheet_name='Matched', index=False)
                
                if unmatched_rows:
                    pd.DataFrame(unmatched_rows).to_excel(writer, sheet_name='Unmatched', index=False)
                else:
                    empty_df.to_excel(writer, sheet_name='Unmatched', index=False)
                    
            log_msg(f"Excel Results saved to {output_path}")
            log_msg(f"Log saved to {log_file}")

        except Exception as e:
            log_msg(f"Error saving output file: {e}")

if __name__ == "__main__":
    process_comparison()
