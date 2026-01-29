
import json
import glob
import os

def search_garbage_in_json():
    input_dir = r"c:\Evolvus\python-programs\Corrected JSON from CM tool-ready for delivery"
    json_files = glob.glob(os.path.join(input_dir, "*.json"))
    
    print(f"Searching {len(json_files)} JSON files for garbage characters...")
    
    garbage_chars = ["Ð", "¡", "ï", "¿", "½"] # Common mojibake chars
    
    found_count = 0
    
    for json_path in json_files:
        filename = os.path.basename(json_path)
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                # Read line by line to locate it easier without parsing huge JSONs if possible, 
                # but parsing ensures we know it's string content.
                # Let's read whole text first for speed.
                text = f.read()
                
            for char in garbage_chars:
                if char in text:
                    print(f"\n[FOUND] {filename} contains '{char}'")
                    # Extract snippet
                    index = text.find(char)
                    start = max(0, index - 50)
                    end = min(len(text), index + 50)
                    snippet = text[start:end]
                    print(f"Snippet: ...{snippet}...")
                    found_count += 1
                    break # Move to next file if found one type
                    
        except Exception as e:
            print(f"Error reading {filename}: {e}")
            
    print(f"\nSearch complete. Found potential issues in {found_count} files.")

if __name__ == "__main__":
    search_garbage_in_json()
