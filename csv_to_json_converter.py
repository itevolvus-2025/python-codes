import csv
import json
import os

def convert_csv_to_json(csv_file_path, json_file_path):
    data = []
    
    try:
        with open(csv_file_path, mode='r', encoding='utf-8') as csv_file:
            csv_reader = csv.DictReader(csv_file)
            
            for row in csv_reader:
                # specific handling for recordDetails if it's a JSON string
                if 'recordDetails' in row and row['recordDetails']:
                    try:
                        # The csv module automatically handles the double quote escaping ("" -> ")
                        # But we should check if we need to parse it as JSON
                        row['recordDetails'] = json.loads(row['recordDetails'])
                    except json.JSONDecodeError:
                        # If simple load fails, we keep it as string
                        pass
                
                # Handle NULLs
                for key, value in row.items():
                    if value == "NULL":
                        row[key] = None

                data.append(row)
                
        with open(json_file_path, mode='w', encoding='utf-8') as json_file:
            json.dump(data, json_file, indent=4)
            
        print(f"Successfully converted {csv_file_path} to {json_file_path}")
        return True

    except Exception as e:
        print(f"Error converting CSV to JSON: {e}")
        return False

if __name__ == "__main__":
    input_csv = r"C:\Evolvus\CM_Tool\CM_Tool\Backend-CM-App-Server_16-12-2025_after_toolbuffer\CM-App-Server\export_csv\WO2025067351A2.csv"
    
    # Define output path
    output_json = input_csv.replace('.csv', '.json')
    
    # Check if we have write permission to the source directory
    # If not, fallback to current directory
    try:
        with open(output_json, 'a') as f:
            pass
    except PermissionError:
        print(f"No write permission for {output_json}, saving to current directory instead.")
        output_json = os.path.join(r"c:\Evolvus\python-programs", os.path.basename(input_csv).replace('.csv', '.json'))
    
    convert_csv_to_json(input_csv, output_json)
