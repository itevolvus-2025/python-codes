"""
Extract JSON objects from recordDetails column in CSV or Excel files
and generate a new JSON file.
"""

import json
import csv
import sys
import os
import argparse
from pathlib import Path

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("Warning: pandas not available. Excel support will be limited.")
    print("Install with: pip install pandas openpyxl")

try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


def parse_json_string(json_str):
    """
    Parse a JSON string that may be double-escaped or have encoding issues.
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
            except Exception as e:
                # Last attempt: try to fix common issues
                try:
                    # Remove any leading/trailing whitespace and quotes
                    cleaned = json_str.strip().strip('"').strip("'")
                    return json.loads(cleaned)
                except:
                    pass
                # Only print warning for first few errors to avoid spam
                return None


def extract_from_csv(csv_path, output_path=None):
    """
    Extract JSON objects from recordDetails column in CSV file.
    """
    if output_path is None:
        output_path = csv_path.replace('.csv', '_extracted.json')
    
    print(f"Reading CSV file: {csv_path}")
    
    json_objects = []
    errors = []
    
    try:
        with open(csv_path, 'r', encoding='utf-8-sig', newline='') as f:
            # Try to detect delimiter
            sample = f.read(1024)
            f.seek(0)
            sniffer = csv.Sniffer()
            delimiter = sniffer.sniff(sample).delimiter
            
            reader = csv.DictReader(f, delimiter=delimiter)
            
            # Find the recordDetails column (case-insensitive)
            fieldnames = reader.fieldnames
            if not fieldnames:
                raise ValueError("CSV file has no headers")
            
            record_details_col = None
            for col in fieldnames:
                if col.lower() == 'recorddetails':
                    record_details_col = col
                    break
            
            if not record_details_col:
                raise ValueError(f"Column 'recordDetails' not found. Available columns: {', '.join(fieldnames)}")
            
            print(f"Found column: {record_details_col}")
            print("Processing rows...")
            
            row_count = 0
            for row_num, row in enumerate(reader, start=2):  # Start at 2 because row 1 is header
                row_count += 1
                if row_count % 1000 == 0:
                    print(f"  Processed {row_count} rows...")
                
                record_details = row.get(record_details_col, '')
                
                if record_details:
                    parsed_json = parse_json_string(record_details)
                    if parsed_json is not None:
                        # Add the JSON object directly without wrapper
                        json_objects.append(parsed_json)
                    else:
                        errors.append(f"Row {row_num}: Failed to parse JSON")
                else:
                    errors.append(f"Row {row_num}: Empty recordDetails")
            
            print(f"Total rows processed: {row_count}")
            print(f"Successfully extracted: {len(json_objects)} JSON objects")
            if errors:
                print(f"Errors encountered: {len(errors)}")
    
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return False
    
    # Write to JSON file
    print(f"\nWriting to JSON file: {output_path}")
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_objects, f, indent=2, ensure_ascii=False)
        
        file_size = os.path.getsize(output_path) / (1024 * 1024)
        print(f"Success! Output file size: {file_size:.2f} MB")
        print(f"Total JSON objects: {len(json_objects)}")
        
        if errors and len(errors) <= 10:
            print("\nFirst few errors:")
            for error in errors[:10]:
                print(f"  - {error}")
        elif errors:
            print(f"\nTotal errors: {len(errors)} (showing first 10)")
            for error in errors[:10]:
                print(f"  - {error}")
        
        return True
    
    except Exception as e:
        print(f"Error writing JSON file: {e}")
        return False


def extract_from_excel(excel_path, output_path=None, sheet_name=None):
    """
    Extract JSON objects from recordDetails column in Excel file.
    """
    if not PANDAS_AVAILABLE:
        raise ImportError("pandas is required for Excel support. Install with: pip install pandas openpyxl")
    
    if output_path is None:
        output_path = excel_path.replace('.xlsx', '_extracted.json').replace('.xls', '_extracted.json')
    
    print(f"Reading Excel file: {excel_path}")
    
    try:
        # Read Excel file
        if sheet_name:
            df = pd.read_excel(excel_path, sheet_name=sheet_name)
        else:
            df = pd.read_excel(excel_path)
        
        print(f"Total rows: {len(df)}")
        
        # Find recordDetails column (case-insensitive)
        record_details_col = None
        for col in df.columns:
            if col.lower() == 'recorddetails':
                record_details_col = col
                break
        
        if not record_details_col:
            raise ValueError(f"Column 'recordDetails' not found. Available columns: {', '.join(df.columns.tolist())}")
        
        print(f"Found column: {record_details_col}")
        print("Processing rows...")
        
        json_objects = []
        errors = []
        
        for idx, row in df.iterrows():
            if (idx + 1) % 1000 == 0:
                print(f"  Processed {idx + 1} rows...")
            
            record_details = row[record_details_col]
            
            # Handle NaN/null values
            if pd.isna(record_details):
                errors.append(f"Row {idx + 2}: Empty recordDetails")
                continue
            
            # Convert to string if needed
            record_details = str(record_details)
            
            if record_details.strip():
                parsed_json = parse_json_string(record_details)
                if parsed_json is not None:
                    # Add the JSON object directly without wrapper
                    json_objects.append(parsed_json)
                else:
                    errors.append(f"Row {idx + 2}: Failed to parse JSON")
        
        print(f"Successfully extracted: {len(json_objects)} JSON objects")
        if errors:
            print(f"Errors encountered: {len(errors)}")
        
        # Write to JSON file
        print(f"\nWriting to JSON file: {output_path}")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_objects, f, indent=2, ensure_ascii=False)
        
        file_size = os.path.getsize(output_path) / (1024 * 1024)
        print(f"Success! Output file size: {file_size:.2f} MB")
        print(f"Total JSON objects: {len(json_objects)}")
        
        if errors and len(errors) <= 10:
            print("\nFirst few errors:")
            for error in errors[:10]:
                print(f"  - {error}")
        elif errors:
            print(f"\nTotal errors: {len(errors)} (showing first 10)")
            for error in errors[:10]:
                print(f"  - {error}")
        
        return True
    
    except Exception as e:
        print(f"Error processing Excel file: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Extract JSON objects from recordDetails column in CSV or Excel files'
    )
    parser.add_argument('input_file', help='Path to input CSV or Excel file')
    parser.add_argument('-o', '--output', help='Path to output JSON file (optional)')
    parser.add_argument('-s', '--sheet', help='Sheet name for Excel files (optional)')
    
    args = parser.parse_args()
    
    input_path = args.input_file
    
    if not os.path.exists(input_path):
        print(f"Error: File not found: {input_path}")
        sys.exit(1)
    
    file_ext = Path(input_path).suffix.lower()
    
    if file_ext == '.csv':
        success = extract_from_csv(input_path, args.output)
    elif file_ext in ['.xlsx', '.xls']:
        success = extract_from_excel(input_path, args.output, args.sheet)
    else:
        print(f"Error: Unsupported file format: {file_ext}")
        print("Supported formats: .csv, .xlsx, .xls")
        sys.exit(1)
    
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    # If run without arguments, use the sample file
    if len(sys.argv) == 1:
        sample_file = r"C:\Users\Admin\Documents\CM Tool Records\WO2025103391A1.csv"
        if os.path.exists(sample_file):
            print("Running with sample file...")
            extract_from_csv(sample_file)
        else:
            print("Usage: python extract_json_from_excel.py <input_file> [-o output_file]")
            print("\nExample:")
            print("  python extract_json_from_excel.py data.csv")
            print("  python extract_json_from_excel.py data.csv -o output.json")
            print("  python extract_json_from_excel.py data.xlsx -s Sheet1")
    else:
        main()
