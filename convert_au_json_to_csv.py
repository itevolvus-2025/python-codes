
import json
import csv
import os

def flatten_record(record_item, json_filename):
    """
    Flatten a single record item from the JSON list.
    Returns a list of rows (lists of values), because one record might split into multiple rows due to Drug pairs.
    """
    rows = []
    
    def get_dict(obj, key):
        """Helper to safely get a dictionary from a key, handling both dict and list cases."""
        val = obj.get(key, {})
        if isinstance(val, list) and len(val) > 0:
            return val[0] if isinstance(val[0], dict) else {}
        return val if isinstance(val, dict) else {}

    # Access recordDetails
    details = record_item.get('recordDetails', {})
    if not isinstance(details, dict):
        return rows

    # --- Base Data Extraction ---
    
    # Source (0)
    # Source (0)
    source = json_filename
    
    # Record Number
    record_number = str(record_item.get('recordNumber', ''))
    
    # Reference (1-2)
    ref = get_dict(details, 'Reference')
    location_within_source = ref.get('locationWithinSource')
    source_type = ref.get('sourceType')
    
    # Drug Base (3-4, 19-20)
    drug = get_dict(details, 'Drug')
    drug_type = drug.get('type')
    sub_type = drug.get('subType')
    helm = None # Not present in JSON usually
    pairing = drug.get('pairing')
    
    # Target (21-26)
    target = get_dict(details, 'Target')
    target_family = target.get('family')
    target_name = target.get('name')
    target_organism = target.get('targetOrganism')
    target_domain = target.get('domain')
    molec_event = target.get('molecularEvent')
    molec_event_details = target.get('molecularEventDetails')
    
    # Disease (27)
    disease_list = details.get('Disease', [])
    disease_names = []
    if isinstance(disease_list, list):
        for d in disease_list:
            if isinstance(d, dict) and d.get('name'):
                disease_names.append(d.get('name'))
    disease_name_str = ', '.join(disease_names) if disease_names else None
    
    # BioActivity (28-54)
    bio = get_dict(details, 'BioActivities')
    model = bio.get('model')
    assay = bio.get('assay')
    assay_organism = bio.get('assayOrganism')
    
    cell = get_dict(bio, 'cellMaterial')
    cell_line = cell.get('cellLine')
    cell_type = cell.get('cellType')
    cell_organ = cell.get('cellOrgan')
    
    dose = get_dict(bio, 'dose')
    dose_abs = dose.get('absoluteValue')
    dose_min = dose.get('minValue')
    dose_max = dose.get('maxValue')
    dose_unit = dose.get('unit')
    dose_route = dose.get('doseRouteOfAdministration')
    
    time_dur = get_dict(bio, 'timeDuration')
    time_abs = time_dur.get('absoluteValue')
    time_min = time_dur.get('minValue')
    time_max = time_dur.get('maxValue')
    time_unit = time_dur.get('unit')
    
    other_cond = bio.get('otherAssayConditions')
    metabolic_enzyme = bio.get('metabolicEnzyme')
    
    param = get_dict(bio, 'parameter')
    param_name = param.get('name')
    param_abs = param.get('absoluteValue')
    param_min = param.get('minValue')
    param_max = param.get('maxValue')
    param_unit = param.get('unit')
    param_action = param.get('action')
    param_se = param.get('standardError')
    param_sd = param.get('standardDeviation')
    
    downstream = bio.get('downstreamEffects', [])
    ds_effect = None
    ds_details = None
    if isinstance(downstream, list) and len(downstream) > 0:
        ds_item = downstream[0]
        if isinstance(ds_item, dict):
            ds_effect = ds_item.get('effect')
            ds_details = ds_item.get('effectDetails')
            
    # --- Drug Attribute Logic ---
    drug_attrs = drug.get('drugAttribute', [])
    sense_list = [d for d in drug_attrs if d.get('moiety') == 'Sense strand']
    antisense_list = [d for d in drug_attrs if d.get('moiety') == 'Antisense strand']
    
    # Determine number of rows to generate
    # If no attributes, at least 1 row?
    max_rows = max(len(sense_list), len(antisense_list))
    if max_rows == 0:
        max_rows = 1
        
    for i in range(max_rows):
        # Determine Sense (1)
        s_item = sense_list[i] if i < len(sense_list) else {}
        # Determine Antisense (2)
        as_item = antisense_list[i] if i < len(antisense_list) else {}
        
        # Build the row list in exact column order (0-54)
        def clean(val):
            if val is None:
                return ""
            if isinstance(val, str):
                # Check for Cyrillic characters to log
                bad_chars = ['\u0410', '\u0430', '\u0421', '\u0441', '\u0412', '\u0432', 
                             '\u0415', '\u0435', '\u041d', '\u043d', '\u041a', '\u043a', 
                             '\u041c', '\u043c', '\u041e', '\u043e', '\u0420', '\u0440', 
                             '\u0422', '\u0442', '\u0425', '\u0445', '\u0423', '\u0443']
                
                found = [c for c in bad_chars if c in val]
                if found:
                    # Log it
                    try:
                        with open("special_char_replacements.log", "a", encoding="utf-8") as log_f:
                            unique_found = sorted(list(set(found)))
                            chars_desc = ", ".join([f"U+{ord(c):04X}" for c in unique_found])
                            log_f.write(f"FILE: {json_filename} | RECORD: {record_item.get('id', 'N/A')} | FOUND: {chars_desc} | VAL: {val}\n")
                    except Exception as e:
                        print(f"Logging error: {e}")

                # Replace common Cyrillic characters with Latin equivalents
                val = val.replace('\u0410', 'A').replace('\u0430', 'a') \
                         .replace('\u0421', 'C').replace('\u0441', 'c') \
                         .replace('\u0412', 'B').replace('\u0432', 'b') \
                         .replace('\u0415', 'E').replace('\u0435', 'e') \
                         .replace('\u041d', 'H').replace('\u043d', 'h') \
                         .replace('\u041a', 'K').replace('\u043a', 'k') \
                         .replace('\u041c', 'M').replace('\u043c', 'm') \
                         .replace('\u041e', 'O').replace('\u043e', 'o') \
                         .replace('\u0420', 'P').replace('\u0440', 'p') \
                         .replace('\u0422', 'T').replace('\u0442', 't') \
                         .replace('\u0425', 'X').replace('\u0445', 'x') \
                         .replace('\u0423', 'y').replace('\u0443', 'y') 
                val = val.strip()
            return val

        row = [
            clean(record_number),                  # 0: Record Number
            clean(source),                         # 1: Source
            clean(location_within_source),         # 2: Location Within Source
            clean(source_type),                    # 3: Source Type
            clean(drug_type),                      # 4: Type
            clean(sub_type),                       # 5: Sub Type
            
            # Drug 1 (Sense)
            clean(s_item.get('Sequence ID No')),       # 5: Sequence ID_1
            clean(s_item.get('moiety')),           # 6: Moiety_1
            clean(s_item.get('sequence')),         # 7: Sequence_1
            clean(s_item.get('fasta')),            # 8: FASTA_1
            clean(s_item.get('modification')),     # 9: Modification_1
            clean(s_item.get('smiles')),           # 10: SMILES_1
            clean(s_item.get('position')),         # 11: Position_1
            
            # Drug 2 (Antisense)
            clean(as_item.get('Sequence ID No')),      # 12: Sequence ID_2
            clean(as_item.get('moiety')),          # 13: Moiety_2
            clean(as_item.get('sequence')),        # 14: Sequence_2
            clean(as_item.get('fasta')),           # 15: FASTA_2
            clean(as_item.get('modification')),    # 16: Modification_2
            clean(as_item.get('smiles')),          # 17: SMILES_2
            clean(as_item.get('position')),        # 18: Position_2
            
            clean(helm),                           # 19: HELM
            clean(pairing),                        # 20: Pairing
            
            # Target
            clean(target_family),                  # 21: Family
            clean(target_name),                    # 22: Name (Target)
            clean(target_organism),                # 23: Target Organism
            clean(target_domain),                  # 24: Domain
            clean(molec_event),                    # 25: Molecular event
            clean(molec_event_details),            # 26: Molecular event details
            
            # Disease
            clean(disease_name_str),               # 27: Name (Disease)
            
            # BioActivity
            clean(model),                          # 28: Model
            clean(assay),                          # 29: Assay
            clean(assay_organism),                 # 30: Assay Organism
            
            clean(cell_line),                      # 31: Cell line
            clean(cell_type),                      # 32: Cell Type
            clean(cell_organ),                     # 33: Cell Organ
            
            clean(dose_abs),                       # 34: Absolute value (Dose)
            clean(dose_min),                       # 35: Min Value
            clean(dose_max),                       # 36: Max Value
            clean(dose_unit),                      # 37: Unit
            clean(dose_route),                     # 38: Dose Route
            
            clean(time_abs),                       # 39: Absolute value (Time)
            clean(time_min),                       # 40: Min Value
            clean(time_max),                       # 41: Max Value
            clean(time_unit),                      # 42: Unit
            
            clean(other_cond),                     # 43: Other Assay Conditions
            clean(metabolic_enzyme),               # 44: Metabolic Enzyme
            
            clean(param_name),                     # 45: Name (Parameter)
            clean(param_abs),                      # 46: Absolute value
            clean(param_min),                      # 47: Min value
            clean(param_max),                      # 48: Max value
            clean(param_unit),                     # 49: Unit
            clean(param_action),                   # 50: Action
            clean(param_se),                       # 51: Standard Error
            clean(param_sd),                       # 52: Standard Deviation
            
            clean(ds_effect),                      # 53: Effect
            clean(ds_details)                      # 54: Effect details
        ]
        rows.append(row)
        
    return rows

def main():
    input_dir = r"C:\Evolvus\export_csv\CM Tool\US20160272967A1"
    output_dir = r"C:\Evolvus\export_csv\CM Tool\US20160272967A1"
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Initialize/Clear log file
    with open("special_char_replacements.log", "w", encoding="utf-8") as f:
        f.write("Log of Special Character Replacements\n")
        f.write("=====================================\n")
        
    # =========================================================================
    # OLD HEADER LOGIC (3 Rows) - Commented out for reference
    # =========================================================================
    # header_row_1 = [''] * 56
    # header_row_1[1] = 'REFERENCE'
    # header_row_1[4] = 'DRUG'
    # header_row_1[22] = 'TARGET'
    # header_row_1[28] = 'DISEASE'
    # header_row_1[29] = 'BIOACTIVITY'
    
    # header_row_2 = [''] * 56
    # header_row_2[4] = 'Type'
    # header_row_2[5] = 'Sub Type'
    # header_row_2[6] = 'Sequence ID_1'
    # header_row_2[7] = 'Moiety_1'
    # header_row_2[8] = 'Sequence_1'
    # header_row_2[9] = 'FASTA_1'
    # header_row_2[10] = 'Modification_1'
    # header_row_2[11] = 'SMILES_1'
    # header_row_2[12] = 'Position_1'
    # header_row_2[13] = 'Sequence ID_2'
    # header_row_2[14] = 'Moiety_2'
    # header_row_2[15] = 'Sequence_2'
    # header_row_2[16] = 'FASTA_2'
    # header_row_2[17] = 'Modification_2'
    # header_row_2[18] = 'SMILES_2'
    # header_row_2[19] = 'Position_2'
    # header_row_2[20] = 'HELM'
    # header_row_2[21] = 'Pairing'
    # header_row_2[29] = 'Model'
    # header_row_2[30] = 'Assay'
    # header_row_2[31] = 'Assay Organism'
    
    # header_row_2[32] = 'Cell Material' # Spans 32-34
    # header_row_2[35] = 'Dose'          # Spans 35-39
    # header_row_2[40] = 'Time Duration' # Spans 40-43
    
    # header_row_2[46] = 'Parameter'     # Spans 46-53
    # header_row_2[54] = 'Downstream effect' # Spans 54-55
    
    # header_row_3 = [''] * 56
    # header_row_3[0] = 'Record Number'
    # header_row_3[1] = 'Source'
    # header_row_3[2] = 'Location Within Source'
    # header_row_3[3] = 'Source Type'
    # header_row_3[22] = 'Family'
    # header_row_3[23] = 'Name'
    # header_row_3[24] = 'Target Organism'
    # header_row_3[25] = 'Domain'
    # header_row_3[26] = 'Molecular event'
    # header_row_3[27] = 'Molecular event details'
    # header_row_3[28] = 'Name'
    # header_row_3[32] = 'Cell line'
    # header_row_3[33] = 'Cell Type'
    # header_row_3[34] = 'Cell Organ'
    # header_row_3[35] = 'Absolute value'
    # header_row_3[36] = 'Min Value'
    # header_row_3[37] = 'Max Value'
    # header_row_3[38] = 'Unit'
    # header_row_3[39] = 'Dose Route of Administration'
    # header_row_3[40] = 'Absolute value'
    # header_row_3[41] = 'Min Value'
    # header_row_3[42] = 'Max Value'
    # header_row_3[43] = 'Unit'
    # header_row_3[44] = 'Other Assay Conditions'
    # header_row_3[45] = 'Metablolic Enzyme'
    # header_row_3[46] = 'Name'
    # header_row_3[47] = 'Absolute value'
    # header_row_3[48] = 'Min value'
    # header_row_3[49] = 'Max value'
    # header_row_3[50] = 'Unit'
    # header_row_3[51] = 'Action'
    # header_row_3[52] = 'Standard Error'
    # header_row_3[53] = 'Standard Deviation'
    # header_row_3[54] = 'Effect'
    # header_row_3[55] = 'Effect details'
    # =========================================================================

    # 1. Define Single Header Row
    header_row = [''] * 56
    header_row[0] = 'Record Number'
    header_row[1] = 'Source'
    header_row[2] = 'Location Within Source'
    header_row[3] = 'Source Type'
    header_row[4] = 'Type'
    header_row[5] = 'Sub Type'
    header_row[6] = 'Sequence ID_1'
    header_row[7] = 'Moiety_1'
    header_row[8] = 'Sequence_1'
    header_row[9] = 'FASTA_1'
    header_row[10] = 'Modification_1'
    header_row[11] = 'SMILES_1'
    header_row[12] = 'Position_1'
    header_row[13] = 'Sequence ID_2'
    header_row[14] = 'Moiety_2'
    header_row[15] = 'Sequence_2'
    header_row[16] = 'FASTA_2'
    header_row[17] = 'Modification_2'
    header_row[18] = 'SMILES_2'
    header_row[19] = 'Position_2'
    header_row[20] = 'HELM'
    header_row[21] = 'Pairing'
    header_row[22] = 'Target Family'
    header_row[23] = 'Target Name'
    header_row[24] = 'Target Organism'
    header_row[25] = 'Target Domain'
    header_row[26] = 'Target Molecular event'
    header_row[27] = 'Target Molecular event details'
    header_row[28] = 'Disease Name'
    header_row[29] = 'Model'
    header_row[30] = 'Assay'
    header_row[31] = 'Assay Organism'
    header_row[32] = 'Cell line'
    header_row[33] = 'Cell Type'
    header_row[34] = 'Cell Organ'
    header_row[35] = 'Dose Absolute Value'
    header_row[36] = 'Dose Min Value'
    header_row[37] = 'Dose Max Value'
    header_row[38] = 'Dose Unit'
    header_row[39] = 'Dose Route of Administration'
    header_row[40] = 'Time Duration Absolute Value'
    header_row[41] = 'Time Duration Min Value'
    header_row[42] = 'Time Duration Max Value'
    header_row[43] = 'Time Duration Unit'
    header_row[44] = 'Other Assay Conditions'
    header_row[45] = 'Metablolic Enzyme'
    header_row[46] = 'Parameter Name'
    header_row[47] = 'Parameter Absolute Value'
    header_row[48] = 'Parameter Min Value'
    header_row[49] = 'Parameter Max Value'
    header_row[50] = 'Parameter Unit'
    header_row[51] = 'Parameter Action'
    header_row[52] = 'Parameter Standard Error'
    header_row[53] = 'Parameter Standard Deviation'
    header_row[54] = 'Downstream Effect'
    header_row[55] = 'Downstream Effect Details'
    
    # Process all JSON files
    import glob
    json_files = glob.glob(os.path.join(input_dir, "*.json"))
    print(f"Found {len(json_files)} JSON files in {input_dir}")
    
    for json_path in json_files:
        try:
            # 2. Read JSON
            print(f"Reading {json_path}")
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            if isinstance(data, dict):
                data = [data]
                
            # print(f"Processing {len(data)} records")
            
            # 3. Process Data
            all_rows = []
            json_filename = os.path.basename(json_path)
            json_filename = os.path.splitext(json_filename)[0]
            output_csv_path = os.path.join(output_dir, f"{json_filename}.csv")
            
            for record in data:
                record_rows = flatten_record(record, json_filename)
                all_rows.extend(record_rows)
                
            print(f"Generated {len(all_rows)} CSV rows for {json_filename}")
            
            # 4. Write CSV
            print(f"Writing to {output_csv_path}")
            with open(output_csv_path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(header_row)
                writer.writerows(all_rows)
        except PermissionError:
            print(f"ERROR: Permission denied when writing to {output_csv_path}. File might be open.")
        except Exception as e:
            print(f"ERROR processing {json_path}: {e}")
        
    print("Done processing all files.")

if __name__ == "__main__":
    main()
