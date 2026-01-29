
import json
import os
import openpyxl
from copy import copy

# Reusing the flatten logic
def flatten_record(record_item, json_filename):
    """
    Flatten a single record item from the JSON list.
    Returns a list of rows (lists of values).
    """
    rows = []
    
    # Access recordDetails
    details = record_item.get('recordDetails', {})
    if not details:
        return rows

    # --- Base Data Extraction ---
    
    # Source (0)
    source = json_filename
    
    # Reference (1-2)
    ref = details.get('Reference', {})
    location_within_source = ref.get('locationWithinSource')
    source_type = ref.get('sourceType')
    
    # Drug Base (3-4, 19-20)
    drug = details.get('Drug', {})
    drug_type = drug.get('type')
    sub_type = drug.get('subType')
    helm = None 
    pairing = drug.get('pairing')
    
    # Target (21-26)
    target = details.get('Target', {})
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
    bio = details.get('BioActivities', {})
    model = bio.get('model')
    assay = bio.get('assay')
    assay_organism = bio.get('assayOrganism')
    
    cell = bio.get('cellMaterial', {})
    cell_line = cell.get('cellLine')
    cell_type = cell.get('cellType')
    cell_organ = cell.get('cellOrgan')
    
    dose = bio.get('dose', {})
    dose_abs = dose.get('absoluteValue')
    dose_min = dose.get('minValue')
    dose_max = dose.get('maxValue')
    dose_unit = dose.get('unit')
    dose_route = dose.get('doseRouteOfAdministration')
    
    time_dur = bio.get('timeDuration', {})
    time_abs = time_dur.get('absoluteValue')
    time_min = time_dur.get('minValue')
    time_max = time_dur.get('maxValue')
    time_unit = time_dur.get('unit')
    
    other_cond = bio.get('otherAssayConditions')
    metabolic_enzyme = bio.get('metabolicEnzyme')
    
    param = bio.get('parameter', {})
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
    
    max_rows = max(len(sense_list), len(antisense_list))
    if max_rows == 0:
        max_rows = 1
        
    for i in range(max_rows):
        s_item = sense_list[i] if i < len(sense_list) else {}
        as_item = antisense_list[i] if i < len(antisense_list) else {}
        
        row = [
            source,                         
            location_within_source,         
            source_type,                    
            drug_type,                      
            sub_type,                       
            
            s_item.get('sequenceID'),       
            s_item.get('moiety'),           
            s_item.get('sequence'),         
            s_item.get('fasta'),            
            s_item.get('modification'),     
            s_item.get('smiles'),           
            s_item.get('position'),         
            
            as_item.get('sequenceID'),      
            as_item.get('moiety'),          
            as_item.get('sequence'),        
            as_item.get('fasta'),           
            as_item.get('modification'),    
            as_item.get('smiles'),          
            as_item.get('position'),        
            
            helm,                           
            pairing,                        
            
            target_family,                  
            target_name,                    
            target_organism,                
            target_domain,                  
            molec_event,                    
            molec_event_details,            
            
            disease_name_str,               
            
            model,                          
            assay,                          
            assay_organism,                 
            
            cell_line,                      
            cell_type,                      
            cell_organ,                     
            
            dose_abs,                       
            dose_min,                       
            dose_max,                       
            dose_unit,                      
            dose_route,                     
            
            time_abs,                       
            time_min,                       
            time_max,                       
            time_unit,                      
            
            other_cond,                     
            metabolic_enzyme,               
            
            param_name,                     
            param_abs,                      
            param_min,                      
            param_max,                      
            param_unit,                     
            param_action,                   
            param_se,                       
            param_sd,                       
            
            ds_effect,                      
            ds_details                      
        ]
        # Replace None with empty string for Excel
        row = [val if val is not None else "" for val in row]
        rows.append(row)
        
    return rows

def main():
    json_path = r"c:\Evolvus\python-programs\Corrected JSON from CM tool-ready for delivery\AU2023353998A1.json"
    template_path = r"c:\Evolvus\python-programs\RNA curation Template_Final.xlsx"
    output_excel_path = r"c:\Evolvus\python-programs\AU2023353998A1_converted.xlsx"
    
    print(f"Reading JSON: {json_path}")
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = [data]
        
    print(f"Processing {len(data)} records...")
    
    # Process into list of lists
    json_filename = os.path.basename(json_path)
    json_filename = os.path.splitext(json_filename)[0]
    
    all_data_rows = []
    for record in data:
        all_data_rows.extend(flatten_record(record, json_filename))
        
    print(f"Generated {len(all_data_rows)} data rows.")
    
    # Load Template
    print(f"Loading template: {template_path}")
    wb = openpyxl.load_workbook(template_path)
    ws = wb.active
    
    # Assume headers are row 1-3. Data starts at row 4.
    start_row = 4
    
    print("Writing data to Excel...")
    for row_idx, data_row in enumerate(all_data_rows, start=start_row):
        for col_idx, value in enumerate(data_row, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            # Optional: Extend border/font style from the row above if needed, 
            # but usually just data dump is fine. 
            # If "color combination" refers strictly to headers, we are good.
            # If it means data rows should be colored, that's unusual, but we assume preserving header color is the request.

    print(f"Saving to: {output_excel_path}")
    wb.save(output_excel_path)
    print("Done.")

if __name__ == "__main__":
    main()
