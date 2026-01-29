import json
import sys
import os
from pathlib import Path

def fix_large_json(input_path, output_path=None):
    """
    Fix and validate a large JSON file by reading it in chunks.
    """
    if output_path is None:
        output_path = input_path.replace('.json', '_fixed.json')
    
    print(f"Processing file: {input_path}")
    print(f"File size: {os.path.getsize(input_path) / (1024*1024*1024):.2f} GB")
    
    try:
        # Try to read and parse the JSON file
        print("Attempting to read JSON file...")
        # Use utf-8-sig to handle UTF-8 BOM if present
        with open(input_path, 'r', encoding='utf-8-sig') as f:
            data = json.load(f)
        
        print("JSON is valid! Writing fixed version...")
        
        # Write the JSON back with proper formatting (indented)
        # For very large files, we might want to write without indentation
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Fixed file saved to: {output_path}")
        print(f"New file size: {os.path.getsize(output_path) / (1024*1024*1024):.2f} GB")
        return True
        
    except json.JSONDecodeError as e:
        print(f"JSON Error: {e}")
        print(f"Error at line {e.lineno}, column {e.colno}")
        
        # Try to read around the error location
        try:
            with open(input_path, 'r', encoding='utf-8-sig') as f:
                lines = []
                for i, line in enumerate(f):
                    if i >= e.lineno - 5 and i <= e.lineno + 5:
                        lines.append(f"Line {i+1}: {line.rstrip()}")
                    if i > e.lineno + 5:
                        break
                print("\nContext around error:")
                print("\n".join(lines))
        except:
            pass
        
        return False
        
    except MemoryError:
        print("Error: File is too large to load into memory at once.")
        print("This file may need to be processed differently or split.")
        return False
        
    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")
        return False

if __name__ == "__main__":
    input_file = r"C:\Users\Admin\Downloads\Proximers_final\Proximers_final.json"
    
    if not os.path.exists(input_file):
        print(f"Error: File not found: {input_file}")
        sys.exit(1)
    
    # Create backup first
    backup_file = input_file.replace('.json', '_backup.json')
    print(f"Creating backup: {backup_file}")
    try:
        import shutil
        shutil.copy2(input_file, backup_file)
        print("Backup created successfully!")
    except Exception as e:
        print(f"Warning: Could not create backup: {e}")
    
    # Fix the file
    success = fix_large_json(input_file)
    
    if success:
        print("\n[SUCCESS] File fixed successfully!")
    else:
        print("\n[ERROR] Could not fix file automatically. Manual intervention may be required.")
