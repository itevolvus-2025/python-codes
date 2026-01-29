import json
import csv
import os

def flatten_record_base(record):
    """Flatten base record (without drugAttribute)"""
    row = {}

    # ---------------- Reference ----------------
    ref = record.get('Reference', {})
    row['Source'] = None
    row['Location Within Source'] = ref.get('locationWithinSource')
    row['Source Type'] = ref.get('sourceType')

    # ---------------- Drug ----------------
    drug = record.get('Drug', {})
    row['Type'] = drug.get('type')
    row['Sub Type'] = drug.get('subType')
    row['HELM'] = None
    row['Pairing'] = drug.get('pairing')

    # Drug Experimental Values (ADDED)
    exp = drug.get('experimentalValues', {})
    row['TPSA'] = exp.get('TPSA')
    row['cLogP'] = exp.get('cLogP')
    row['Molecular Weight'] = exp.get('molecularWeight')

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
    if isinstance(diseases, list):
        row['Name.1'] = ', '.join(d.get('name', '') for d in diseases if isinstance(d, dict))
    else:
        row['Name.1'] = None

    # ---------------- BioActivities ----------------
    bio = record.get('BioActivities', {})
    row['Model'] = bio.get('model')
    row['Assay'] = bio.get('assay')
    row['Assay Organism'] = bio.get('assayOrganism')

    cell = bio.get('cellMaterial', {})
    row['Cell line'] = cell.get('cellLine')
    row['Cell Type'] = cell.get('cellType')
    row['Cell Organ'] = cell.get('cellOrgan')

    dose = bio.get('dose', {})
    row['Absolute value'] = dose.get('absoluteValue')
    row['Min Value'] = dose.get('minValue')
    row['Max Value'] = dose.get('maxValue')
    row['Unit'] = dose.get('unit')
    row['Dose Route of Administration'] = dose.get('doseRouteOfAdministration')

    time = bio.get('timeDuration', {})
    row['Absolute value.1'] = time.get('absoluteValue')
    row['Min Value.1'] = time.get('minValue')
    row['Max Value.1'] = time.get('maxValue')
    row['Unit.1'] = time.get('unit')

    row['Other Assay Conditions'] = bio.get('otherAssayConditions')
    row['Metablolic Enzyme'] = bio.get('metabolicEnzyme')

    param = bio.get('parameter', {})
    row['Name.2'] = param.get('name')
    row['Absolute value.2'] = param.get('absoluteValue')
    row['Min value'] = param.get('minValue')
    row['Max value'] = param.get('maxValue')
    row['Unit.2'] = param.get('unit')
    row['Action'] = param.get('action')
    row['Standard Error'] = param.get('standardError')
    row['Standard Deviation'] = param.get('standardDeviation')

    downstream = bio.get('downstreamEffects', [])
    if downstream:
        row['Effect'] = downstream[0].get('effect')
        row['Effect details'] = downstream[0].get('effectDetails')
    else:
        row['Effect'] = None
        row['Effect details'] = None

    return row


def add_drug_attribute(row, attr, suffix):
    mapping = {
        'sequenceID': 'Sequence ID',
        'moiety': 'Moiety',
        'sequence': 'Sequence',
        'fasta': 'FASTA',
        'modification': 'Modification',
        'smiles': 'SMILES',
        'position': 'Position'
    }
    for key, col in mapping.items():
        row[f'{col} {suffix}'] = attr.get(key)
    return row


def get_column_order():
    return [
        'Source', 'Location Within Source', 'Source Type',
        'Type', 'Sub Type',
        'Sequence ID 1', 'Moiety 1', 'Sequence 1', 'FASTA 1', 'Modification 1', 'SMILES 1', 'Position 1',
        'Sequence ID 2', 'Moiety 2', 'Sequence 2', 'FASTA 2', 'Modification 2', 'SMILES 2', 'Position 2',
        'HELM', 'Pairing',
        'TPSA', 'cLogP', 'Molecular Weight',
        'Family', 'Name', 'Target Organism', 'Domain', 'Molecular event', 'Molecular event details',
        'Name.1',
        'Model', 'Assay', 'Assay Organism',
        'Cell line', 'Cell Type', 'Cell Organ',
        'Absolute value', 'Min Value', 'Max Value', 'Unit', 'Dose Route of Administration',
        'Absolute value.1', 'Min Value.1', 'Max Value.1', 'Unit.1',
        'Other Assay Conditions', 'Metablolic Enzyme',
        'Name.2', 'Absolute value.2', 'Min value', 'Max value', 'Unit.2',
        'Action', 'Standard Error', 'Standard Deviation',
        'Effect', 'Effect details'
    ]


def process_json_to_csv(json_file, csv_file):
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    rows = []

    for record in data:
        base = flatten_record_base(record)
        attrs = record.get('Drug', {}).get('drugAttribute', [])

        sense = [a for a in attrs if a.get('moiety') == 'Sense strand']
        antisense = [a for a in attrs if a.get('moiety') == 'Antisense strand']

        max_len = max(len(sense), len(antisense), 1)

        for i in range(max_len):
            row = base.copy()
            add_drug_attribute(row, sense[i] if i < len(sense) else {}, '1')
            add_drug_attribute(row, antisense[i] if i < len(antisense) else {}, '2')
            rows.append(row)

    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=get_column_order())
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k) for k in get_column_order()})


if __name__ == "__main__":
    json_file = "C:\\Evolvus\\python-programs\\US20130324588A1-updated-data_extracted.json"
    csv_file = "C:\\Evolvus\\python-programs\\US20130324588A1-updated-data_extracted_converted.csv"

    tmp = csv_file + ".tmp"
    process_json_to_csv(json_file, tmp)

    if os.path.exists(csv_file):
        os.remove(csv_file)
    os.rename(tmp, csv_file)

    print("CSV generation completed successfully.")
