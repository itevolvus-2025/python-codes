import csv
import json
import os

def parse_json_string(json_str):
    """
    Parse a JSON string that may be double-escaped or have encoding issues.
    Borrowed logic from extract_json_from_excel.py for robustness.
    """
    if not json_str or (isinstance(json_str, str) and json_str.strip() == '') or str(json_str).upper() == 'NULL':
        return None
    
    # Convert to string if needed
    if not isinstance(json_str, str):
        json_str = str(json_str)
    
    try:
        # First, try to parse directly
        return json.loads(json_str)
    except json.JSONDecodeError:
        try:
            # If that fails, try replacing double quotes (common in CSV exports)
            # Replace "" with " (double-escaped quotes)
            cleaned = json_str.replace('""', '"')
            return json.loads(cleaned)
        except json.JSONDecodeError:
            try:
                # Try with utf-8-sig encoding (handles BOM)
                if isinstance(json_str, bytes):
                    json_str = json_str.decode('utf-8-sig')
                else:
                    json_str = json_str.encode('utf-8').decode('utf-8-sig')
                return json.loads(json_str)
            except Exception:
                # Last attempt: try to fix common issues
                try:
                    # Remove any leading/trailing whitespace and quotes
                    cleaned = json_str.strip().strip('"').strip("'")
                    return json.loads(cleaned)
                except:
                    pass
                return None

def convert_csv_to_json(csv_file_path, json_file_path):
    data = []
    
    try:
        with open(csv_file_path, mode='r', encoding='utf-8-sig', newline='') as csv_file:
            csv_reader = csv.DictReader(csv_file)
            
            for row in csv_reader:
                # specific handling for recordDetails if it's a JSON string
                if 'recordDetails' in row and row['recordDetails']:
                    parsed_json = parse_json_string(row['recordDetails'])
                    if parsed_json is not None:
                        row['recordDetails'] = parsed_json
                    # If parsing fails, we keep the original string or NULL handling below
                
                # Handle NULLs
                for key, value in row.items():
                    if value == "NULL":
                        row[key] = None

                data.append(row)
                
        with open(json_file_path, mode='w', encoding='utf-8') as json_file:
            json.dump(data, json_file, indent=4, ensure_ascii=False)
            
        print(f"Successfully converted {csv_file_path} to {json_file_path}")
        return True

    except Exception as e:
        print(f"Error converting CSV to JSON: {e}")
        return False

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Convert CSV to JSON with robust encoding and JSON parsing.')
    parser.add_argument('input_csv', nargs='?', default=r"C:\Evolvus\export_csv\CM Tool\WO2023034937A1.csv", help='Path to input CSV file')
    parser.add_argument('-o', '--output', help='Path to output JSON file')
    
    args = parser.parse_args()
    input_csv = args.input_csv
    
    if not os.path.exists(input_csv):
        print(f"Error: Input file not found: {input_csv}")
        # If the hardcoded default doesn't exist, we can't do much
        if input_csv == parser.get_default('input_csv'):
           exit(1)

    # Define output path
    if args.output:
        output_json = args.output
    else:
        output_json = input_csv.replace('.csv', '.json')
    
    # Check if we have write permission to the source directory
    # If not, fallback to current directory
    try:
        output_dir = os.path.dirname(output_json) or os.getcwd()
        if os.path.exists(output_dir):
            # Test write access
            test_file = os.path.join(output_dir, '.test_write')
            with open(test_file, 'w') as f:
                pass
            os.remove(test_file)
        else:
            raise PermissionError
    except (PermissionError, FileNotFoundError):
        print(f"No write permission for {output_json} or path doesn't exist, saving to current directory instead.")
        output_json = os.path.join(os.getcwd(), os.path.basename(input_csv).replace('.csv', '.json'))
    
    convert_csv_to_json(input_csv, output_json)
