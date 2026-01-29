import json
import csv
import os
from pathlib import Path

def flatten_record_base(record):
    """Flatten base record (without drugAttribute arrays)"""
    row = {}

    # ---------------- Reference ---------------- 
    ref = record.get('Reference', {})
    row['Source'] = None  # Not in JSON
    row['Location Within Source'] = ref.get('locationWithinSource')
    row['Source Type'] = ref.get('sourceType')

    # ---------------- Drug ---------------- 
    drug = record.get('Drug', {})
    row['Type'] = drug.get('type')
    row['Sub Type'] = drug.get('subType')
    row['HELM'] = None  # Not in JSON
    row['Pairing'] = drug.get('pairing')
    
    # Drug Experimental Values
    exp = drug.get('experimentalValues', {})
    row['TPSA'] = exp.get('TPSA')
    row['cLogP'] = exp.get('cLogP')
    row['Molecular Weight'] = exp.get('molecularWeight')
    
    # Drug Cyclization
    row['Cyclization Type'] = drug.get('cyclizationType')
    row['Cyclization Positions'] = drug.get('cyclizationPositions')

    # ---------------- Target ---------------- 
    target = record.get('Target', {})
    row['Family'] = target.get('family')
    row['Name'] = target.get('name')
    row['Target Organism'] = target.get('targetOrganism')
    row['Domain'] = target.get('domain')
    row['Molecular event'] = target.get('molecularEvent')
    row['Molecular event details'] = target.get('molecularEventDetails')

    # ---------------- Disease ---------------- 
    diseases = record.get('Disease', [])
    if isinstance(diseases, list) and len(diseases) > 0:
        disease_names = [str(d.get('name', '')) for d in diseases if isinstance(d, dict) and d.get('name')]
        row['Name.1'] = ', '.join(disease_names) if disease_names else None
    else:
        row['Name.1'] = None

    # ---------------- BioActivities ---------------- 
    bio = record.get('BioActivities', {})
    row['Model'] = bio.get('model')
    row['Assay'] = bio.get('assay')
    row['Assay Organism'] = bio.get('assayOrganism')

    # Cell Material
    cell = bio.get('cellMaterial', {})
    if isinstance(cell, dict):
        row['Cell line'] = cell.get('cellLine')
        row['Cell Type'] = cell.get('cellType')
        row['Cell Organ'] = cell.get('cellOrgan')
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
    time = bio.get('timeDuration', {})
    if isinstance(time, dict):
        row['Absolute value.1'] = time.get('absoluteValue')
        row['Min Value.1'] = time.get('minValue')
        row['Max Value.1'] = time.get('maxValue')
        row['Unit.1'] = time.get('unit')
    else:
        row['Absolute value.1'] = None
        row['Min Value.1'] = None
        row['Max Value.1'] = None
        row['Unit.1'] = None

    row['Other Assay Conditions'] = bio.get('otherAssayConditions')
    row['Metablolic Enzyme'] = bio.get('metabolicEnzyme')

    # Parameter
    param = bio.get('parameter', {})
    if isinstance(param, dict):
        row['Name.2'] = param.get('name')
        row['Absolute value.2'] = param.get('absoluteValue')
        row['Min value'] = param.get('minValue')
        row['Max value'] = param.get('maxValue')
        row['Unit.2'] = param.get('unit')
        row['Action'] = param.get('action')
        row['Standard Error'] = param.get('standardError')
        row['Standard Deviation'] = param.get('standardDeviation')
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
    downstream = bio.get('downstreamEffects', [])
    if isinstance(downstream, list) and len(downstream) > 0:
        effect = downstream[0] if isinstance(downstream[0], dict) else {}
        row['Effect'] = effect.get('effect')
        row['Effect details'] = effect.get('effectDetails')
    else:
        row['Effect'] = None
        row['Effect details'] = None

    # ---------------- Combination Drugs (if present) ---------------- 
    # Combination Drug 1
    combo1 = record.get('combinationDrug1', {})
    row['Combination Drug 1 Name'] = combo1.get('combinationDrug1Name')
    row['Combination Drug 1 Type'] = combo1.get('combinationDrug1Type')
    row['Combination Drug 1 Sub Type'] = combo1.get('combinationDrug1SubType')
    row['Combination Drug 1 Pairing'] = combo1.get('combinationDrug1Pairing')
    
    combo1_dose = combo1.get('combinationDrug1Dose', {})
    if isinstance(combo1_dose, dict):
        row['Combination Drug 1 Absolute Value'] = combo1_dose.get('combinationDrug1AbsoluteValue')
        row['Combination Drug 1 Min Value'] = combo1_dose.get('combinationDrug1MinValue')
        row['Combination Drug 1 Max Value'] = combo1_dose.get('combinationDrug1MaxValue')
        row['Combination Drug 1 Unit'] = combo1_dose.get('combinationDrug1Unit')
        row['Combination Drug 1 Route'] = combo1_dose.get('combinationDrug1DoseRouteOfAdministration')
    else:
        row['Combination Drug 1 Absolute Value'] = None
        row['Combination Drug 1 Min Value'] = None
        row['Combination Drug 1 Max Value'] = None
        row['Combination Drug 1 Unit'] = None
        row['Combination Drug 1 Route'] = None
    
    combo1_exp = combo1.get('combinationDrug1ExperimentalValues', {})
    if isinstance(combo1_exp, dict):
        row['Combination Drug 1 TPSA'] = combo1_exp.get('combinationDrug1TPSA')
        row['Combination Drug 1 cLogP'] = combo1_exp.get('combinationDrug1CLogP')
        row['Combination Drug 1 Molecular Weight'] = combo1_exp.get('combinationDrug1MolecularWeight')
    else:
        row['Combination Drug 1 TPSA'] = None
        row['Combination Drug 1 cLogP'] = None
        row['Combination Drug 1 Molecular Weight'] = None
    
    row['Combination Drug 1 Cyclization Type'] = combo1.get('combinationDrug1CyclizationType')
    row['Combination Drug 1 Cyclization Positions'] = combo1.get('combinationDrug1CyclizationPositions')
    
    # Combination Drug 2
    combo2 = record.get('combinationDrug2', {})
    row['Combination Drug 2 Name'] = combo2.get('combinationDrug2Name')
    row['Combination Drug 2 Type'] = combo2.get('combinationDrug2Type')
    row['Combination Drug 2 Sub Type'] = combo2.get('combinationDrug2SubType')
    row['Combination Drug 2 Pairing'] = combo2.get('CombinationDrug2Pairing')
    
    combo2_dose = combo2.get('combinationDrug2Dose', {})
    if isinstance(combo2_dose, dict):
        row['Combination Drug 2 Absolute Value'] = combo2_dose.get('combinationDrug2AbsoluteValue')
        row['Combination Drug 2 Min Value'] = combo2_dose.get('combinationDrug2MinValue')
        row['Combination Drug 2 Max Value'] = combo2_dose.get('combinationDrug2MaxValue')
        row['Combination Drug 2 Unit'] = combo2_dose.get('combinationDrug2Unit')
        row['Combination Drug 2 Route'] = combo2_dose.get('combinationDrug2DoseRouteOfAdministration')
    else:
        row['Combination Drug 2 Absolute Value'] = None
        row['Combination Drug 2 Min Value'] = None
        row['Combination Drug 2 Max Value'] = None
        row['Combination Drug 2 Unit'] = None
        row['Combination Drug 2 Route'] = None
    
    combo2_exp = combo2.get('combinationDrug2ExperimentalValues', {})
    if isinstance(combo2_exp, dict):
        row['Combination Drug 2 TPSA'] = combo2_exp.get('TPSA')
        row['Combination Drug 2 cLogP'] = combo2_exp.get('combinationDrug2CLogP')
        row['Combination Drug 2 Molecular Weight'] = combo2_exp.get('combinationDrug2MolecularWeight')
    else:
        row['Combination Drug 2 TPSA'] = None
        row['Combination Drug 2 cLogP'] = None
        row['Combination Drug 2 Molecular Weight'] = None
    
    row['Combination Drug 2 Cyclization Type'] = combo2.get('combinationDrug2CyclizationType')
    row['Combination Drug 2 Cyclization Positions'] = combo2.get('CombinationDrug2CyclizationPositions')

    return row


def add_drug_attribute(row, attr, suffix):
    """Add drugAttribute fields to a row with suffix (1 for sense, 2 for antisense)"""
    if not isinstance(attr, dict):
        attr = {}
    
    mapping = {
        'sequenceID': 'Sequence ID',
        'moiety': 'Moiety',
        'sequence': 'Sequence',
        'fasta': 'FASTA',
        'modification': 'Modification',
        'smiles': 'SMILES',
        'position': 'Position'
    }
    
    for key, col_name in mapping.items():
        row[f'{col_name} {suffix}'] = attr.get(key)
    
    return row


def get_column_order():
    """Return the ordered list of column names"""
    return [
        # Reference
        'Source', 'Location Within Source', 'Source Type',
        # Drug
        'Type', 'Sub Type',
        # DrugAttribute - Sense strand (1)
        'Sequence ID 1', 'Moiety 1', 'Sequence 1', 'FASTA 1', 
        'Modification 1', 'SMILES 1', 'Position 1',
        # DrugAttribute - Antisense strand (2)
        'Sequence ID 2', 'Moiety 2', 'Sequence 2', 'FASTA 2', 
        'Modification 2', 'SMILES 2', 'Position 2',
        # Drug continued
        'HELM', 'Pairing', 'TPSA', 'cLogP', 'Molecular Weight',
        'Cyclization Type', 'Cyclization Positions',
        # Target
        'Family', 'Name', 'Target Organism', 'Domain', 
        'Molecular event', 'Molecular event details',
        # Disease
        'Name.1',
        # BioActivity
        'Model', 'Assay', 'Assay Organism',
        'Cell line', 'Cell Type', 'Cell Organ',
        'Absolute value', 'Min Value', 'Max Value', 'Unit', 'Dose Route of Administration',
        'Absolute value.1', 'Min Value.1', 'Max Value.1', 'Unit.1',
        'Other Assay Conditions', 'Metablolic Enzyme',
        'Name.2', 'Absolute value.2', 'Min value', 'Max value', 'Unit.2',
        'Action', 'Standard Error', 'Standard Deviation',
        'Effect', 'Effect details',
        # Combination Drug 1
        'Combination Drug 1 Name', 'Combination Drug 1 Type', 'Combination Drug 1 Sub Type',
        'Combination Drug 1 Pairing', 'Combination Drug 1 Absolute Value',
        'Combination Drug 1 Min Value', 'Combination Drug 1 Max Value',
        'Combination Drug 1 Unit', 'Combination Drug 1 Route',
        'Combination Drug 1 TPSA', 'Combination Drug 1 cLogP', 'Combination Drug 1 Molecular Weight',
        'Combination Drug 1 Cyclization Type', 'Combination Drug 1 Cyclization Positions',
        # Combination Drug 2
        'Combination Drug 2 Name', 'Combination Drug 2 Type', 'Combination Drug 2 Sub Type',
        'Combination Drug 2 Pairing', 'Combination Drug 2 Absolute Value',
        'Combination Drug 2 Min Value', 'Combination Drug 2 Max Value',
        'Combination Drug 2 Unit', 'Combination Drug 2 Route',
        'Combination Drug 2 TPSA', 'Combination Drug 2 cLogP', 'Combination Drug 2 Molecular Weight',
        'Combination Drug 2 Cyclization Type', 'Combination Drug 2 Cyclization Positions'
    ]


def process_json_to_csv(json_file, csv_file):
    """Convert JSON file to CSV"""
    print(f"Reading JSON file: {json_file}")
    
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format - {e}")
        return False
    except FileNotFoundError:
        print(f"Error: File not found - {json_file}")
        return False
    
    if not isinstance(data, list):
        data = [data]
    
    print(f"Processing {len(data)} records...")
    
    all_rows = []
    column_order = get_column_order()
    
    for idx, record in enumerate(data):
        if idx % 1000 == 0 and idx > 0:
            print(f"  Processed {idx} records...")
        
        # Get base record (without drugAttribute arrays)
        base_row = flatten_record_base(record)
        
        # Get drugAttribute items
        drug_attrs = record.get('Drug', {}).get('drugAttribute', [])
        
        if not drug_attrs:
            # No drug attributes - create one row with empty drugAttribute fields
            row = base_row.copy()
            for suffix in ['1', '2']:
                row[f'Sequence ID {suffix}'] = None
                row[f'Moiety {suffix}'] = None
                row[f'Sequence {suffix}'] = None
                row[f'FASTA {suffix}'] = None
                row[f'Modification {suffix}'] = None
                row[f'SMILES {suffix}'] = None
                row[f'Position {suffix}'] = None
            all_rows.append(row)
        else:
            # Separate sense and antisense strands
            sense_strands = [item for item in drug_attrs 
                           if isinstance(item, dict) and item.get('moiety') == 'Sense strand']
            antisense_strands = [item for item in drug_attrs 
                                if isinstance(item, dict) and item.get('moiety') == 'Antisense strand']
            
            # Create rows pairing sense and antisense strands
            max_pairs = max(len(sense_strands), len(antisense_strands), 1)
            
            for i in range(max_pairs):
                row = base_row.copy()
                
                # Add sense strand data (suffix 1)
                if i < len(sense_strands):
                    row = add_drug_attribute(row, sense_strands[i], '1')
                else:
                    # Add empty sense fields
                    row = add_drug_attribute(row, {}, '1')
                
                # Add antisense strand data (suffix 2)
                if i < len(antisense_strands):
                    row = add_drug_attribute(row, antisense_strands[i], '2')
                else:
                    # Add empty antisense fields
                    row = add_drug_attribute(row, {}, '2')
                
                all_rows.append(row)
    
    print(f"Created {len(all_rows)} rows from {len(data)} records")
    print(f"Writing to CSV file: {csv_file}")
    
    # Write to CSV
    try:
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=column_order)
            writer.writeheader()
            
            for row in all_rows:
                # Ensure all columns are present
                complete_row = {key: row.get(key, None) for key in column_order}
                writer.writerow(complete_row)
        
        print(f"Conversion complete! CSV file saved as: {csv_file}")
        print(f"  Total rows: {len(all_rows)}")
        print(f"  Total columns: {len(column_order)}")
        return True
        
    except PermissionError:
        print(f"Error: Cannot write to {csv_file}. Please close it if it's open in Excel or another program.")
        return False
    except Exception as e:
        print(f"Error writing CSV: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    # Get the directory of this script
    script_dir = Path(__file__).parent
    
    json_file = script_dir / "US20130324588A1-updated-data_extracted.json"
    csv_file = script_dir / "US20130324588A1_converted.csv"
    
    # Use temporary file first
    temp_file = str(csv_file) + ".tmp"
    
    success = process_json_to_csv(str(json_file), temp_file)
    
    if success:
        # Replace the original file with the new one
        try:
            if csv_file.exists():
                csv_file.unlink()
            os.rename(temp_file, str(csv_file))
            print(f"\nSuccessfully created: {csv_file}")
        except Exception as e:
            print(f"Error renaming file: {e}")
            if os.path.exists(temp_file):
                print(f"Temporary file saved as: {temp_file}")
    else:
        if os.path.exists(temp_file):
            os.remove(temp_file)
