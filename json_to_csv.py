import json
import csv
import re
from pathlib import Path

def flatten_record_base(record):
    """Flatten base record (without drugAttribute) - will be repeated for each drugAttribute item"""
    row = {}
    
    # Reference section
    if 'Reference' in record:
        ref = record['Reference']
        row['Source'] = None  # Not in JSON
        row['Location Within Source'] = ref.get('locationWithinSource')
        row['Source Type'] = ref.get('sourceType')
    
    # Drug section (without drugAttribute - will be added per item)
    if 'Drug' in record:
        drug = record['Drug']
        row['Type'] = drug.get('type')
        row['Sub Type'] = drug.get('subType')
        row['HELM'] = None  # Not in JSON
        row['Pairing'] = drug.get('pairing')
    
    # Target section
    if 'Target' in record:
        target = record['Target']
        row['Family'] = target.get('family')
        row['Name'] = target.get('name')
        row['Target Organism'] = target.get('targetOrganism')
        row['Domain'] = target.get('domain')
        row['Molecular event'] = target.get('molecularEvent')
        row['Molecular event details'] = target.get('molecularEventDetails')
    
    # Target section
    if 'Target' in record:
        target = record['Target']
        row['Family'] = target.get('family')
        row['Name'] = target.get('name')
        row['Target Organism'] = target.get('targetOrganism')
        row['Domain'] = target.get('domain')
        row['Molecular event'] = target.get('molecularEvent')
        row['Molecular event details'] = target.get('molecularEventDetails')
    
    # Disease section
    if 'Disease' in record:
        diseases = record['Disease']
        if isinstance(diseases, list):
            disease_names = [str(d.get('name', '')) for d in diseases if isinstance(d, dict) and 'name' in d]
            disease_str = ', '.join(disease_names) if disease_names else None
            row['Name.1'] = disease_str
        else:
            row['Name.1'] = None
    
    # BioActivity section
    if 'BioActivities' in record:
        bio = record['BioActivities']
        row['Model'] = bio.get('model')
        row['Assay'] = bio.get('assay')
        row['Assay Organism'] = bio.get('assayOrganism')
        
        # Cell Material
        cell_material = bio.get('cellMaterial', {})
        if isinstance(cell_material, dict):
            row['Cell line'] = cell_material.get('cellLine')
            row['Cell Type'] = cell_material.get('cellType')
            row['Cell Organ'] = cell_material.get('cellOrgan')
        else:
            row['Cell line'] = None
            row['Cell Type'] = None
            row['Cell Organ'] = None
        
        # Dose
        dose = bio.get('dose', {})
        if isinstance(dose, dict):
            row['Absolute value'] = dose.get('absoluteValue')
            row['Min Value'] = dose.get('minValue')
            row['Max Value'] = dose.get('maxValue')
            row['Unit'] = dose.get('unit')
            row['Dose Route of Administration'] = dose.get('doseRouteOfAdministration')
        else:
            row['Absolute value'] = None
            row['Min Value'] = None
            row['Max Value'] = None
            row['Unit'] = None
            row['Dose Route of Administration'] = None
        
        # Time Duration
        time_duration = bio.get('timeDuration', {})
        if isinstance(time_duration, dict):
            row['Absolute value.1'] = time_duration.get('absoluteValue')
            row['Min Value.1'] = time_duration.get('minValue')
            row['Max Value.1'] = time_duration.get('maxValue')
            row['Unit.1'] = time_duration.get('unit')
        else:
            row['Absolute value.1'] = None
            row['Min Value.1'] = None
            row['Max Value.1'] = None
            row['Unit.1'] = None
        
        row['Other Assay Conditions'] = bio.get('otherAssayConditions')
        row['Metablolic Enzyme'] = bio.get('metabolicEnzyme')
        
        # Parameter
        parameter = bio.get('parameter', {})
        if isinstance(parameter, dict):
            row['Name.2'] = parameter.get('name')
            row['Absolute value.2'] = parameter.get('absoluteValue')
            row['Min value'] = parameter.get('minValue')
            row['Max value'] = parameter.get('maxValue')
            row['Unit.2'] = parameter.get('unit')
            row['Action'] = parameter.get('action')
            row['Standard Error'] = parameter.get('standardError')
            row['Standard Deviation'] = parameter.get('standardDeviation')
        else:
            row['Name.2'] = None
            row['Absolute value.2'] = None
            row['Min value'] = None
            row['Max value'] = None
            row['Unit.2'] = None
            row['Action'] = None
            row['Standard Error'] = None
            row['Standard Deviation'] = None
        
        # Downstream Effects
        downstream_effects = bio.get('downstreamEffects', [])
        if isinstance(downstream_effects, list) and len(downstream_effects) > 0:
            effect = downstream_effects[0] if isinstance(downstream_effects[0], dict) else {}
            row['Effect'] = effect.get('effect')
            row['Effect details'] = effect.get('effectDetails')
        else:
            row['Effect'] = None
            row['Effect details'] = None
    
    return row

def add_drug_attribute_to_row(row, drug_attr_item, number=''):
    """Add drugAttribute fields to a row with optional number suffix (e.g., '1' for sense or '2' for antisense)"""
    field_map = {
        'sequenceID': 'Sequence ID',
        'moiety': 'Moiety',
        'sequence': 'Sequence',
        'fasta': 'FASTA',
        'modification': 'Modification',
        'smiles': 'SMILES',
        'position': 'Position'
    }
    
    if isinstance(drug_attr_item, dict):
        for field, value in drug_attr_item.items():
            template_name = field_map.get(field, field.capitalize())
            # Add number suffix if provided
            if number:
                column_name = f"{template_name} {number}"
            else:
                column_name = template_name
            row[column_name] = value
    
    return row

def get_column_order():
    """Return the column order with numbered columns (1 for sense, 2 for antisense)"""
    return [
        # Reference
        'Source', 'Location Within Source', 'Source Type',
        # Drug
        'Type', 'Sub Type',
        # DrugAttribute - Sense strand (numbered as 1)
        'Sequence ID 1', 'Moiety 1', 'Sequence 1', 'FASTA 1', 
        'Modification 1', 'SMILES 1', 'Position 1',
        # DrugAttribute - Antisense strand (numbered as 2)
        'Sequence ID 2', 'Moiety 2', 'Sequence 2', 'FASTA 2', 
        'Modification 2', 'SMILES 2', 'Position 2',
        'HELM', 'Pairing',
        # Target
        'Family', 'Name', 'Target Organism', 'Domain', 'Molecular event', 'Molecular event details',
        # Disease
        'Name.1',  # Disease Name
        # BioActivity - Model, Assay, Assay Organism
        'Model', 'Assay', 'Assay Organism',
        # BioActivity - Cell Material
        'Cell line', 'Cell Type', 'Cell Organ',
        # Dose
        'Absolute value', 'Min Value', 'Max Value', 'Unit', 'Dose Route of Administration',
        # Time Duration
        'Absolute value.1', 'Min Value.1', 'Max Value.1', 'Unit.1',
        # Other fields
        'Other Assay Conditions', 'Metablolic Enzyme',
        # Parameter
        'Name.2', 'Absolute value.2', 'Min value', 'Max value', 'Unit.2',
        'Action', 'Standard Error', 'Standard Deviation',
        'Effect', 'Effect details'
    ]

def process_json_to_csv(json_file, csv_file):
    """Convert JSON file to CSV matching template structure"""
    print(f"Reading JSON file: {json_file}")
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if not isinstance(data, list):
        data = [data]
    
    print(f"Processing {len(data)} records...")
    
    # Create one row per sense-antisense pair
    all_rows = []
    
    for record in data:
        # Get base record (without drugAttribute)
        base_row = flatten_record_base(record)
        
        # Get drugAttribute items
        drug_attrs = record.get('Drug', {}).get('drugAttribute', [])
        
        # If no drugAttribute, create one row with empty drugAttribute fields
        if not drug_attrs:
            row = base_row.copy()
            # Add empty drugAttribute fields for both sense (1) and antisense (2)
            for number in ['1', '2']:
                row[f'Sequence ID {number}'] = None
                row[f'Moiety {number}'] = None
                row[f'Sequence {number}'] = None
                row[f'FASTA {number}'] = None
                row[f'Modification {number}'] = None
                row[f'SMILES {number}'] = None
                row[f'Position {number}'] = None
            all_rows.append(row)
        else:
            # Separate sense and antisense strands
            sense_strands = [item for item in drug_attrs if item.get('moiety') == 'Sense strand']
            antisense_strands = [item for item in drug_attrs if item.get('moiety') == 'Antisense strand']
            
            # Pair sense and antisense strands by index
            max_pairs = max(len(sense_strands), len(antisense_strands))
            
            for i in range(max_pairs):
                row = base_row.copy()
                
                # Add sense strand data if available (numbered as 1)
                if i < len(sense_strands):
                    row = add_drug_attribute_to_row(row, sense_strands[i], '1')
                else:
                    # Add empty sense fields
                    row['Sequence ID 1'] = None
                    row['Moiety 1'] = None
                    row['Sequence 1'] = None
                    row['FASTA 1'] = None
                    row['Modification 1'] = None
                    row['SMILES 1'] = None
                    row['Position 1'] = None
                
                # Add antisense strand data if available (numbered as 2)
                if i < len(antisense_strands):
                    row = add_drug_attribute_to_row(row, antisense_strands[i], '2')
                else:
                    # Add empty antisense fields
                    row['Sequence ID 2'] = None
                    row['Moiety 2'] = None
                    row['Sequence 2'] = None
                    row['FASTA 2'] = None
                    row['Modification 2'] = None
                    row['SMILES 2'] = None
                    row['Position 2'] = None
                
                all_rows.append(row)
    
    # Get column order
    column_order = get_column_order()
    
    print(f"Found {len(column_order)} columns")
    print(f"Creating {len(all_rows)} rows (one per sense-antisense pair)")
    print(f"Writing to CSV file: {csv_file}")
    
    # Write to CSV
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=column_order)
        writer.writeheader()
        
        for row in all_rows:
            # Fill missing keys with None
            complete_row = {key: row.get(key, None) for key in column_order}
            writer.writerow(complete_row)
    
    print(f"Conversion complete! CSV file saved as: {csv_file}")

if __name__ == "__main__":
    import os
    import tempfile
    
    json_file = "US20130324588A1-updated-data_extracted.json"
    csv_file = "US20130324588A1-updated-data_extracted.csv"
    
    # Write to a temporary file first, then replace the original
    temp_file = csv_file + ".tmp"
    
    try:
        process_json_to_csv(json_file, temp_file)
        # Replace the original file with the new one
        if os.path.exists(csv_file):
            os.remove(csv_file)
        os.rename(temp_file, csv_file)
        print(f"Successfully updated {csv_file}")
    except PermissionError:
        print(f"Error: Cannot write to {csv_file}. Please close it if it's open in Excel or another program.")
        if os.path.exists(temp_file):
            os.remove(temp_file)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        if os.path.exists(temp_file):
            os.remove(temp_file)
